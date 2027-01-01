"""Compute the paired scoring contrast from seed means, or run a synthetic demo."""
import argparse
import csv
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SEEDS = ("1729", "2718", "3141")


def read(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def mean(values):
    numbers = list(values)
    return sum(numbers, D(0)) / len(numbers)


def reconstruct(rows):
    """Use only the two marginal contrasts for each matched seed."""
    if tuple(r["seed"] for r in rows) != SEEDS:
        raise ValueError("Expected exactly three distinct paired fits in study order")
    cells = []
    for row in rows:
        a, b = D(row["member"]), D(row["centre"])
        if not (a.is_finite() and b.is_finite()):
            raise ValueError("Non-finite seed contrast")
        cells.append((a, b, a - b))
    return cells, tuple(mean(column) for column in zip(*cells, strict=True))


def check_equal(computed, archived):
    # The source means were independently accumulated in binary floating point.
    if not archived.is_finite() or abs(computed - archived) > D("2e-15"):
        raise ValueError("Seed reconstruction disagrees with stored aggregates")


def calculate():
    rows = read("seed_means.csv")
    cells, result = reconstruct(rows)
    # Read reference values only after computing each difference and its mean.
    for row, (_, _, delta) in zip(rows, cells, strict=True):
        check_equal(delta, D(row["interaction"]))
    levels = {r["key"]: r for r in read("estimates.csv")}
    ref, = read("interaction.csv")
    for value, row in zip(result, (levels["member"], levels["centre"], ref), strict=True):
        if (row["people"], row["unit"], row["contrast"]) != ("294", "pp", "M2 minus M1"):
            raise ValueError("Wrong population, unit or direction")
        check_equal(value, D(row["estimate"]))
    check_equal(result[2], D(ref["M2"]) - D(ref["M1"]))
    if not D(ref["lower"]) <= result[2] <= D(ref["upper"]):
        raise ValueError("Invalid stored interval")
    return cells, result, ref


def worked_report():
    cells, (a, b, delta), ref = calculate()
    lines = [
        "# Paired scoring interaction",
        "",
        "[Result index](results.md) · [Seed means](../data/seed_means.csv) · "
        "[Aggregate comparison](../data/interaction.csv) · [Calculation](../scripts/score_interaction.py)",
        "",
        "## What changed when predictions were averaged?",
        "",
        "For each of 294 people, A averages the absolute errors of the compatible "
        "predictions. B takes the absolute error of their mean. Both use the same "
        "measured target. The gain from averaging is A − B. Negative differences "
        "in either error favour M2.",
        "",
        "For each seed, subtract the B contrast from the A contrast. The table "
        "uses M2 minus M1 in body-fat percentage points (pp). The calculation reads "
        "the unrounded member and centre columns, then checks the stored gains.",
        "",
        "| Paired seed | Change in A | Change in B | Change in gain |",
        "|---|---:|---:|---:|",
    ]
    for seed, (x, y, z) in zip(SEEDS, cells, strict=True):
        lines.append(f"| {seed} | {x:+.9f} | {y:+.9f} | {z:+.9f} |")
    lines += [
        f"| **Equal-weight mean** | **{a:+.9f}** | **{b:+.9f}** | **{delta:+.9f}** |",
        "",
        f"The interaction is **{delta:+.3f} pp**. Averaging predictions reduced "
        f"absolute error by {D(ref['M1']):.3f} pp for M1 and {D(ref['M2']):.3f} pp for M2. "
        "These are within-method gains. The negative interaction means M1 gained "
        "more from averaging. The interval for the error change under B includes zero.",
        "",
        f"Rounding the two marginal contrasts first gives {a:+.3f} − ({b:+.3f}) = "
        f"{round(a, 3)-round(b, 3):+.3f} pp. [Table 1](../print/Table_01.csv) "
        "uses the contrast calculated before rounding.",
        "",
        "## What the seed summaries cannot recover",
        "",
        f"The stored pointwise 95% interval is **[{D(ref['lower']):+.3f}, "
        f"{D(ref['upper']):+.3f}] pp**. The seed calculation recomputes the point "
        "estimate and reads these limits. The means omit how the two scores covary "
        "across people. Subtracting marginal limits or resampling three means cannot "
        "reconstruct the interval.",
        "",
        "The retrospective analysis used NumPy PCG64 stream 2026110111. For each "
        "of 5,000 draws, sample 294 people and then three paired fits with replacement. "
        "Average the full Cartesian product, retaining multiplicities and sharing "
        "the draw across both methods and scores. Take linear quantiles at 0.025 and "
        "0.975 of the resulting gain differences. Three fits permit only ten unordered "
        "triplets. The pointwise interval excludes uncertainty about sample reuse, "
        "model selection and the choice of training duration.",
        "",
        "The [authorised-input procedure](paired_inputs.md) describes the individual "
        "predictions needed to repeat that calculation. The [synthetic demonstration]"
        "(../scripts/score_interaction.py) illustrates the scoring order without study records.",
        "",
        "~~~sh",
        "python -B -S scripts/score_interaction.py",
        "python -B -S scripts/score_interaction.py --demo",
        "~~~",
        "",
    ]
    return "\n".join(lines).replace("-0.", "−0.")


def demo():
    """Enumerate every crossed draw for two artificial people and two fits."""
    # Same invented residuals as the optional NumPy fixture. People have 2 and 3 members.
    first = (((-4, 4), (2, -2)), ((-1, 1, 1), (3, -3, -3)))
    second = (((1, 1), (2, 2)), ((1, 1, 1), (1, 1, 1)))
    def score(person_fit):
        return mean(map(abs, person_fit)), abs(mean(person_fit))
    def levels(method):
        return tuple(mean(v) for v in zip(*(score(r) for person in method for r in person)))
    a1, b1 = levels(first)
    a2, b2 = levels(second)
    cells = {}
    for i, j in product(range(2), repeat=2):
        ax, bx = score(first[i][j])
        ay, by = score(second[i][j])
        cells[i, j] = (ay - ax) - (by - bx)
    samples = list(product(range(2), repeat=2))
    draws = [mean(cells[i, j] for i in people for j in fits)
             for people, fits in product(samples, repeat=2)]
    delta = (a2 - a1) - (b2 - b1)
    for x, y in ((a1, D("2.5")), (b1, D(1)/3), (a2, D("1.25")), (b2, a2),
                 (delta, -D(13)/6), (mean(draws), delta)):
        check_equal(x, y)
    return (
        "Synthetic demonstration only. Targets are zero. Two people, two paired fits.\n"
        "First family, M1 fit 1: (-4, +4). Mean absolute error 4. Error of mean 0.\n"
        "Families have two and three members. Each person has equal weight.\n"
        f"Member error A: M1 {a1:.6f}, M2 {a2:.6f}.\n"
        f"Error of the mean B: M1 {b1:.6f}, M2 {b2:.6f}.\n"
        f"Change in gain: {delta:+.6f}.\n"
        f"Mean across all {len(draws)} ordered crossed samples: {mean(draws):+.6f}.\n"
        "This exercise uses no study inputs or study interval."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Use only invented residuals")
    args = parser.parse_args()
    if args.demo:
        print(demo())
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(worked_report(), end="")
