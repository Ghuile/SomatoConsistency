"""Compute only four NHANES eligibility rows from local public XPORT files."""

import argparse
import csv
import io
import math
import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "results" / "aggregate" / "eligibility.csv"
CYCLES = (
    ("2011-2012", "G", 7, "development"),
    ("2013-2014", "H", 8, "development"),
    ("2015-2016", "I", 9, "validation"),
    ("2017-2018", "J", 10, "test"),
)
MEASURES = ("BMXHT", "BMXWT", "BMXWAIST", "BMXARMC", "BMXARML", "BMXLEG")
COMMENTS = tuple("BMI" + field[3:] for field in MEASURES)
TISSUE = ("DXAHETV", "DXALATV", "DXALLTV", "DXARATV", "DXARLTV", "DXATRTV")
NEEDED = {
    "DEMO": ("SEQN", "SDDSRVYR", "RIAGENDR", "RIDAGEYR"),
    "BMX": ("SEQN", "BMDSTATS", *MEASURES),
    "DXX": ("SEQN", "DXDTOPF", "DXAEXSTS", *TISSUE),
    "DXXAG": ("SEQN",),  # Linkage validation only.
}
HEADER = (
    "cycle", "split", "source_participants", "eligible_age", "observed_DXA",
    "valid_DXA", "common_anthropometry", "qualified", "excluded_age",
    "excluded_target", "excluded_scan", "excluded_anthropometry",
)


def component_path(folder, cycle, suffix, component):
    """Accept catalogue names and the year-prefixed demographic filename."""
    expected = f"{component}_{suffix}.xpt"
    names = {expected.lower()}
    if component == "DEMO":
        names.add(f"{cycle}_{expected}".lower())
    matches = [p for p in folder.iterdir() if p.name.lower() in names and p.is_file()]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one copy of {expected} in the input folder.")
    return matches[0]


def read_component(path, component, reader):
    """ReadStat handles SAS numeric zero and missing-value codes separately."""
    try:
        _, description = reader(path, metadataonly=True, output_format="dict")
        names = set(description.column_names)
        fields = list(NEEDED[component])
        if len(names) != len(description.column_names) or not names.issuperset(fields):
            raise ValueError
        if component == "DXX":
            tissue = {n for n in names if n.startswith("DXA") and n.endswith("TV")}
            if tissue != set(TISSUE):
                raise ValueError
        if component == "BMX":
            fields.extend(field for field in COMMENTS if field in names)
        relevant = set(COMMENTS).union(*NEEDED.values())
        if names & relevant != set(fields):
            raise ValueError
        if any(description.readstat_variable_types[f] != "double" for f in fields):
            raise ValueError
        data, _ = reader(path, usecols=fields, output_format="dict",
                         disable_datetime_conversion=True)
        if set(data) != set(fields):
            raise ValueError
        return data
    except Exception:
        # Do not echo parser diagnostics, filenames supplied by the user or row values.
        raise ValueError(f"Cannot decode the expected {component} XPT fields.") from None


def index_rows(columns, component, base=None):
    """Build an in-memory one-to-one lookup. Nothing here is written out."""
    if not set(NEEDED[component]).issubset(columns):
        raise ValueError(f"Required {component} field missing.")
    keys = columns["SEQN"]
    if not keys or any(len(values) != len(keys) for values in columns.values()):
        raise ValueError(f"Invalid {component} table dimensions.")
    index = {}
    for pos, key in enumerate(keys):
        if key is None or not math.isfinite(key) or not float(key).is_integer():
            raise ValueError(f"Invalid {component} linkage key.")
        if key in index or (base is not None and key not in base):
            raise ValueError(f"Duplicate or unlinked {component} record.")
        index[key] = pos
    return index


def in_range(value, low, high):
    return value is not None and low <= value <= high


def anthropometry_ok(table, pos):
    if pos is None or table["BMDSTATS"][pos] != 1:
        return False
    for field in MEASURES:
        value = table[field][pos]
        if value is None or not math.isfinite(value) or value <= 0:
            return False
    for field in COMMENTS:
        if field in table:
            comment = table[field][pos]
            if comment is not None and not math.isnan(comment) and comment != 0:
                return False
    return True


def cycle_counts(cycle, tables, seen):
    """Walk the demographic base once. Count each failure at its first stage."""
    years, _, code, split = cycle
    demo, body, dxa = (tables[name] for name in ("DEMO", "BMX", "DXX"))
    base = index_rows(demo, "DEMO")
    body_pos = index_rows(body, "BMX", base)
    scan_pos = index_rows(dxa, "DXX", base)
    index_rows(tables["DXXAG"], "DXXAG", base)
    age = target = scan = common = final = 0
    for key, pos in base.items():
        if demo["SDDSRVYR"][pos] != code:
            raise ValueError("Unexpected survey cycle code.")
        if not in_range(demo["RIDAGEYR"][pos], 20, 59):
            continue
        age += 1
        usable = anthropometry_ok(body, body_pos.get(key))
        common += int(usable)  # Parallel count before either DXA check.
        j = scan_pos.get(key)
        if j is None or not in_range(dxa["DXDTOPF"][j], 0, 100):
            continue
        target += 1
        if dxa["DXAEXSTS"][j] != 1 or any(dxa[flag][j] != 0 for flag in TISSUE):
            continue
        scan += 1
        if not usable:
            continue
        if demo["RIAGENDR"][pos] not in (1, 2):
            raise ValueError("Invalid recorded sex among eligible records.")
        if key in seen:
            raise ValueError("An eligible record appears in multiple cycles.")
        seen.add(key)
        final += 1
    return (years, split, len(base), age, target, scan, common, final,
            len(base) - age, age - target, target - scan, scan - final)


def calculate(folder):
    try:
        from pyreadstat import read_xport
    except ImportError:
        raise ValueError("Install the packages in environment/cohort.txt first.") from None
    seen, rows = set(), []
    for cycle in CYCLES:
        years, suffix, _, _ = cycle
        tables = {}
        for component in NEEDED:
            path = component_path(folder, years, suffix, component)
            tables[component] = read_component(path, component, read_xport)
        rows.append(cycle_counts(cycle, tables, seen))
    return rows


def report(rows, raw, output=None, check=False):
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(rows)
    text = buffer.getvalue()
    if check and text != REFERENCE.read_text(encoding="utf-8"):
        raise ValueError("Cycle counts differ from the reference. Check the survey releases.")
    if output is None:
        sys.stdout.write(text)
        return
    if output.is_symlink():
        raise FileExistsError
    # On Windows, resolving a missing parent can leave literal ".." segments.
    dest = Path(os.path.normpath(output.resolve())).resolve()
    if (dest.suffix.lower() != ".csv" or dest.is_relative_to(ROOT)
            or dest.is_relative_to(raw.resolve())):
        raise ValueError("Choose a new CSV outside the input directory and checkout.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("x", encoding="utf-8", newline="") as stream:
        stream.write(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, required=True, help="Local folder with 16 XPT files")
    parser.add_argument("--check", action="store_true", help="Require exact reference counts")
    parser.add_argument("--output", type=Path, help="New external CSV (default stdout)")
    args = parser.parse_args()
    try:
        report(calculate(args.raw), args.raw, args.output, args.check)
    except FileExistsError:
        parser.error("Output already exists. Choose a new destination.")
    except OSError:
        parser.error("Check local input files, reference and output permissions.")
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
