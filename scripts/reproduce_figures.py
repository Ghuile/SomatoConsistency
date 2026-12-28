"""Draw the study design and waist-response plots as portable SVGs."""

import argparse
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from evidence import output_dir
from reproduce_tables import ROOT, WAIST, digest, read, validate


def figures(output):
    validate()
    output = output_dir(output)
    output.mkdir(parents=True, exist_ok=True)
    release = json.loads((ROOT / "provenance/revision.json").read_bytes())
    import plot_svg as plot
    with TemporaryDirectory(dir=output) as work:
        source = read(WAIST / "profiles.csv")
        data = [
            r
            for r in source
            if r["roster"] in ("R_visible", "R_nonincreasing")
            and r["endpoint"] in ("signed_slope", "absolute_slope", "nuisance")
        ]
        profile = Path(work) / "joint_profile.csv"
        with profile.open("w", encoding="utf8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(source[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
        if digest(profile) != release["joint_profile_sha256"]:
            raise ValueError("Selectivity estimates or roster order changed.")
        plot.overview(output)
        plot.joint(output, profile)
    for name, expected in release["archive_paper_figures"].items():
        if digest(output / name) != expected:
            raise ValueError(f"Figure bytes differ for {name}. Check input estimates and plotting coordinates.")
    print("Redrew archived Figures 1 and 3. Both SVGs match the reference files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT.parent / "reader-output/figures")
    figures(parser.parse_args().output)
