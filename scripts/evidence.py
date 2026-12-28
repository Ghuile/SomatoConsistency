"""Aggregate readers and fixed-protocol checks for the SomatoConsistency paper."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import os


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
EV = RESULTS / "SC-REVISION-EVIDENCE-01-v1"
DIRECTION = RESULTS / "SC-DIRECTION-TRANSFER-01-v1"
AGG = RESULTS / "aggregate"


def digest(p):
    return sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def one(rows, **fields):
    chosen = [r for r in rows if all(r[k] == v for k,v in fields.items())]
    if len(chosen) != 1:
        raise ValueError((fields, len(chosen)))
    return chosen[0]
def fmt(x, digits=3, signed=False):
    return format(float(x), ("+" if signed else "")+f".{digits}f").replace("-", "−")



def output_dir(path):
    """Keep generated files outside the distribution."""
    p = Path(os.path.abspath(path)).resolve()
    if p.is_relative_to(ROOT):
        raise ValueError("Use a clean output directory outside the source tree")
    if p.exists() and any(p.iterdir()):
        raise ValueError("Output directory must be new or empty")
    return p


def validate():
    if not __debug__:
        raise RuntimeError("Run without -O. This package uses assertions.")
    index = json.loads((ROOT / "provenance/inputs.json").read_bytes())
    actual = {x.relative_to(ROOT).as_posix(): digest(x)
              for folder in (RESULTS, ROOT / "configs") for x in folder.rglob("*") if x.is_file()}
    if not index or index != actual:
        raise ValueError("Unexpected, missing or altered reader input")

