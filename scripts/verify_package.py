"""Offline reader checks and one-command reconstruction of all included displays."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import tempfile
import subprocess
import sys
from xml.etree import ElementTree as ET
from evidence import ROOT, digest, validate, read
from reproduce_tables import tables
from reproduce_figures import figures
from verify_protocols import check_protocols
from supplement import build, check_evidence
from find_result import check_index, records
from current import PRINT, check_records, rebuild
from check_survey import reference
from compare_estimates import expected_rows


def inventory(root, *, strict=False):
    """Use strict mode on an unmodified distribution. Root .git is checkout metadata."""
    expected = {}
    manifest = root / "MANIFEST.sha256"
    if manifest.is_symlink() or not manifest.is_file():
        raise ValueError("Expected a regular manifest file")
    for line in manifest.read_text(encoding="utf8").splitlines():
        value, name = line.split("  ", 1)
        path = PurePosixPath(name)
        if (not re.fullmatch("[a-f0-9]{64}", value) or name != path.as_posix()
                or path.is_absolute() or not path.parts or ".." in path.parts or ".git" in path.parts or "\\" in name or ":" in name
                or name.casefold() in {s.casefold() for s in expected} or name == "MANIFEST.sha256"):
            raise ValueError("Malformed manifest or duplicate path")
        expected[name] = value
    dirs = {str(p) for k in expected for p in PurePosixPath(k).parents if str(p) != "."}
    pending = [root]
    actual = {}
    while pending:
        parent = pending.pop()
        for p in parent.iterdir():
            key = p.relative_to(root).as_posix()
            if p.is_symlink() or getattr(p, "is_junction", lambda: False)():
                raise ValueError("Unexpected link or junction")
            if key == ".git" and not strict:
                continue
            if p.is_dir():
                if key not in dirs:
                    raise ValueError("Unexpected directory. Use a clean checkout and keep outputs outside it.")
                pending.append(p)
            elif not p.is_file():
                raise ValueError("Unexpected directory entry")
            elif key != "MANIFEST.sha256":
                actual[key] = digest(p)
    if not expected or expected != actual:
        raise ValueError("Unexpected, missing or modified file. Check the distribution against a trusted copy.")
    return len(actual)


def verify_artifacts(out):
    names = {f"tables/Table_{n:02}.csv" for n in range(1,8)}
    names.update(("figures/overview.svg","figures/selectivity.svg","supplement/S1_aggregation.csv",
                  "supplement/S2_omission.csv","supplement/S3_resampling.csv"))
    names.update("print/" + name for name in PRINT)
    assert names == {f.relative_to(out).as_posix() for f in out.rglob("*") if f.is_file()}
    for k in sorted(names):
        if (out / k).read_bytes() != (ROOT / k).read_bytes():
            raise ValueError("Display bytes differ: " + k)
        if k.endswith(".svg"):
            doc = ET.parse(out / k)
            assert doc.getroot().tag.endswith("}svg")
            assert all(e.tag.rsplit("}",1)[-1] in {"svg","text","rect","circle","line","polygon","polyline","path"} for e in doc.iter())
    assert sum(len(read(p)) for p in (out / "tables").glob("*.csv")) == 40
    assert [len(read(out / k)) for k in sorted(names) if k.startswith("supplement/")] == [2,5,12]
    return names


def run(target=None, strict=False):
    if not __debug__:
        raise RuntimeError("Use normal Python without -O or -OO.")
    count = inventory(ROOT, strict=strict)
    # The two editions have separate modules and display inputs.
    subprocess.run(
        [sys.executable, "-E", "-B", "-S", "-X", "utf8", "scripts/verify_package.py"],
        cwd=ROOT / "revised", check=True
    )
    validate()
    check_protocols(json.loads((ROOT/"provenance/revision.json").read_bytes()))
    check_evidence()
    check_records(list(records()))
    check_index()
    reference()
    keys = expected_rows()
    assert sum(k[0] in {"fixed", "matched"} for k in keys) == 18
    assert sum(k[0] == "sensitivity" for k in keys) == 8
    print("Verified the result index, 59 reanalysis references and 16 survey file descriptors.")
    if target is not None:
        target = Path(os.path.abspath(target)).resolve()
        if target.exists() or target.is_relative_to(ROOT):
            raise ValueError("Choose a new directory outside the checkout to preserve all existing work.")
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        tables(tmp / "tables")
        figures(tmp / "figures")
        build(tmp / "supplement")
        rebuild(tmp)
        names = verify_artifacts(tmp)
        if target is not None:
            target.mkdir(parents=True, exist_ok=False)
            for name in sorted(names):
                path = target / name
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as out:
                    out.write((tmp/name).read_bytes())
            verify_artifacts(target)
            print("Wrote the sixteen checked outputs to", target)
    print(f"PASS: {count} files plus manifest. The revised reader passed. Four earlier print files, seven archived tables, two archived diagrams and three supplementary tables match.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,help="New directory outside this checkout")
    parser.add_argument("--strict",action="store_true",help="For an extracted archive, reject even root .git metadata. Omit for a clone.")
    a = parser.parse_args()
    run(a.output, a.strict)

