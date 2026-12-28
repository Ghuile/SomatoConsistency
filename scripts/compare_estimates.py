"""Compare reader-reanalysis CSVs with study estimates at display precision. No study inputs required by this verifier."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from evidence import read, validate, one
from reproduce_tables import REVIEW as M, REPLICATION as O, AGG


def expected_rows():
    """Key each contrast by group, population, reference method and endpoint."""
    lookup = {}
    def expect(group, pop, name, ref, n, record, names, stream, draws=5000):
        key = (group, pop, name, ref, draws)
        if key in lookup:
            raise ValueError("Duplicate reference row")
        lookup[key] = (int(n), stream, [record[f] for f in names.split()], record.get("lo_direction"))
    labels = dict(original_abs_error_bf_pp="original_mae", range_bf_pp="range",
                  family_mae_bf_pp="member_mae", centre_mae_bf_pp="centre_mae",
                  family_centre_mse_bf_pp2="centre_mse", within_variance_bf_pp2="variance",
                  family_mse_bf_pp2="member_mse")
    for f in ("overall", "exposure_control", "fixed_numerical"):
        for z in read(M / (f + ".csv")):
            if z["roster"] == "five_member_families":
                continue
            pop = "all" if z["roster"] == "all_accuracy" else "families"
            label = labels[z["endpoint"]]
            if f == "exposure_control":
                expect("matched", pop, label, "M0", z["people"], z, "estimate low high", 2026110111)
            elif f == "fixed_numerical":
                expect("fixed", pop, label, "direct", z["n"], z, "delta low high", 2026110111 if pop == "all" else 2026121201)
            else:
                fixed = z["inference"] == "fixed_people_only"
                expect("fixed" if fixed else "matched", pop, label, "M1", z["n"], z,
                       "delta low high", 2026121203 if fixed else 2026110111)
    for r in read(O / "main_outcomes.csv"):
        g = {"historical":"first3", "additional":"added7", "pooled":"all10"}[r["group"]]
        pop = {"I4":"complete", "all":"all", "available":"available"}[r["roster"]]
        label = "original_mae" if r["endpoint"] == "original_MAE" else "omitted_shift"
        expect(g, pop, label, "M1", r["participants"], r, "delta lo hi", 2026121201)
    for z in read(O / "contrasts.csv"):
        name = {"matrix":"omitted", "seen_shift":"represented", "excluded_minus_seen":"extra"}[z["endpoint"]]
        expect("all10", "complete", name + "_" + (z["evaluated"] or "shift"), "M1",
               z["participants"], z, "delta lo hi", 2026121201)
    ref = one(read(O / "percentage_reduction.csv"),group="pooled")
    expect("all10", "complete", "shift_reduction", "M1", 283, ref, "reduction_pct lo hi", 2026121201)
    for z in read(AGG / "omission_sensitivity.csv"):
        label = {"original_MAE_all":"original_mae", "original_MAE_I4":"original_mae",
                 "reduction_pct":"shift_reduction", "excluded_shift_I4":"omitted_shift"}[z["endpoint"]]
        pop = "all" if z["people"] == "300" else "complete"
        expect("sensitivity", pop, label, "M1", z["people"], z, "low high", 2026121201, int(z["draws"]))
    for z in read(AGG / "other_contrasts.csv"):
        stream = 2026121203 if z["group"] == "fixed" else 2026121201
        expect(z["group"], z["population"], z["endpoint"], "M1", z["people"], z,
               "effect lower upper", stream)
    if len(lookup) != 59:
        raise ValueError("Missing contrast references")
    return lookup


def compare(records, mode, *, direct=False, control=False, extended=False):
    if (mode == "omission" and (direct or control)) or (mode == "matched" and extended):
        raise ValueError("Check the mode and optional switches")
    groups = {"fixed", "matched"} if mode == "matched" else {"first3","added7","all10"}
    if extended:
        groups.add("sensitivity")
    expected = {k:v for k,v in expected_rows().items() if k[0] in groups
                and (direct or k[3] != "direct") and (control or k[3] != "M0")}
    all_rows = expected_rows()
    matched = 0
    observed = set()
    for r in records:
        key = (r["group"], r["population"], r["endpoint"], r["reference"], int(r["draws"]))
        if key in observed:
            raise ValueError("Repeated analysis row")
        observed.add(key)
        if key not in all_rows or (key[0] in {"matched", "fixed"}) != (mode == "matched"):
            raise ValueError("Unexpected study row")
        if key not in expected:
            continue
        unit = "percent" if key[2] == "shift_reduction" else "pp^2" if key[2] in (
            "member_mse", "centre_mse", "variance") else "pp"
        if r["unit"] != unit or None in r:
            raise ValueError("Unexpected measurement unit or extra fields")
        n, stream, numbers, direction = expected[key]
        if (int(r["people"]) != n or int(r["stream"]) != stream or
                r["comparison"] != ("M1" if key[3]=="M0" else "M2")):
            raise ValueError("Roster, stream or comparator differs")
        if int(r["fits"]) != {"added7":7,"all10":10,"sensitivity":10}.get(key[0],3):
            raise ValueError("Fit count differs")
        if key[0] == "sensitivity":
            regular = ("all10", *key[1:4], 5000)
            numbers = [all_rows[regular][2][0], *numbers]
        fields = ("effect", "lower", "upper")
        for name, target in zip(fields,numbers):
            value = Decimal(str(r[name]))
            correct = Decimal(target)
            if not value.is_finite() or value.quantize(correct) != correct:
                raise ValueError(f"Display precision mismatch for {key[0]} {key[2]} {name}")
        if direction:
            lower = Decimal(str(r["lower"]))
            if not (lower > 0 if direction == "positive" else lower < 0):
                raise ValueError("Near-zero bound sign changed")
        matched += 1
    if not expected or matched != len(expected):
        raise ValueError("Missing required study estimates. Check the mode, seeds and draw count.")
    return matched


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("matched","omission"))
    p.add_argument("file",type=Path)
    p.add_argument("--direct", action="store_true", help="Require fixed numerical comparisons")
    p.add_argument("--control", action="store_true", help="Require M0 comparisons")
    p.add_argument("--extended", action="store_true", help="Require both longer resampling runs")
    args = p.parse_args()
    validate()
    try:
        with args.file.open(encoding="utf-8-sig",newline="") as f:
            reader = csv.DictReader(f, strict=True)
            if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
                raise ValueError("Expected unique columns")
            n = compare(reader,args.mode,direct=args.direct,
                        control=args.control,extended=args.extended)
    except (KeyError,TypeError,ValueError,OSError,csv.Error,InvalidOperation) as exc:
        p.error("Input did not match the reference. Check the study roster, CSV schema and selected mode.")
    print(f"PASS: {n} reference contrasts or sensitivity intervals agree at reader precision.")


if __name__ == "__main__":
    main()
