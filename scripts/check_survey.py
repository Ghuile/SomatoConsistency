"""Check the sixteen public survey input files by SHA-256, without reading participant columns."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "methods"))
from eligibility import CYCLES, NEEDED, component_path


def reference():
    records = json.loads((ROOT / "provenance/survey.json").read_bytes())
    pins = {(r["cycle"], r["file"]): r["sha256"] for r in records}
    keys = {(cycle, f"{name}_{suffix}.xpt") for cycle, suffix, _, _ in CYCLES for name in NEEDED}
    if len(records) != 16 or set(pins) != keys or len(set(pins.values())) != 16:
        raise ValueError("Expected one reference per cycle and component.")
    for value in pins.values():
        if len(value) != 64 or bytes.fromhex(value).hex() != value:
            raise ValueError("Invalid survey file fingerprint.")
    return pins


def verify(folder):
    pins = reference()
    for cycle, suffix, _, _ in CYCLES:
        for name in NEEDED:
            path = component_path(folder, cycle, suffix, name)
            key = (cycle, f"{name}_{suffix}.xpt")
            with path.open("rb") as f:
                if file_digest(f, "sha256").hexdigest() != pins[key]:
                    raise ValueError(f"Different survey release or changed file: {key[1]}")
    print("PASS: all 16 public survey files match the study inputs.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, required=True, help="Directory containing local XPT files")
    try:
        verify(parser.parse_args().raw)
    except ValueError as e:
        parser.error(str(e))
    except OSError:
        parser.error("Check the local directory and file permissions.")
