"""Print a citable results index or inspect one exact endpoint key."""
import argparse
from decimal import Decimal as D
import sys
from evidence import check, records
from reproduce_tables import PER_FIT, FIXED, OMISSION

SECTIONS = [
    ("Table 1 · Scores averaged over paired fits",
     "All three visual methods used 22 passes. Equal person weights apply within each fit. "
     "A is member MAE and B is MAE after averaging predictions within the family. "
     "See the [worked interaction](interaction.md) and [Figure 3](../print/scoring.svg).",
     list(PER_FIT)),
    ("Table 1 · Fixed ensembles",
     "Average predictions over fits before scoring. The two table rows compare the "
     "frontal M2 ensemble to the direct predictor. Only people are resampled.",
     list(FIXED)),
    ("Matched controls and additional fixed comparisons",
     "The first two rows compare augmentation to repeated originals. The 283-person "
     "restriction retains complete families. The final two comparisons use fixed predictors.",
     [("augmentation300", "Original MAE"),
      ("augmentation_range", "Family range"),
      ("range283", "Range, complete families"),
      ("fixed_visual", "Original MAE, fixed visual"),
      ("fixed_original294", "Original MAE, fixed vs direct")]),
    ("Table 2 · Omission and original error",
     "Ten paired seeds and four fixed operation folds. Each extra shift equals withheld "
     "minus represented shift within the same method. All rows use 5,000 draws here.",
     list(OMISSION)),
    ("Relative reductions and operation effects",
     "The first two estimates use the pooled M1 shift as denominator. Other rows compare "
     "the extra shift from withholding the named operation. Their arithmetic mean is the "
     "pooled change in extra shift.",
     [("withheld_percent", "Withheld reduction"),
      ("represented_percent", "Represented reduction"),
      ("abdominal_projection", "Abdominal projection"),
      ("torso_taper", "Torso taper"),
      ("gluteal_projection", "Gluteal projection"),
      ("upper_lower_distribution", "Upper/lower distribution")]),
    ("Longer omission resampling",
     "The same ten-seed stream restarts for each group. The extension changes interval "
     "precision without changing the observed original MAE differences.",
     [(f"omission{n}_{count}", f"Original MAE, {count:,} draws")
      for n in (300, 283) for count in (50000, 500000)]),
    ("Crossing reduction and waist edits",
     "Range rows compare the same 180 families after and before regional crossing reduction. "
     "Waist responses use the first three omission seeds. The final row restricts the "
     "analysis to families with no increase in crossing count under either edit.",
     [("reduction21", "Change in range contrast"),
      ("reduction10", "Change in range contrast"),
      ("absolute_slope", "Absolute waist slope"),
      ("signed_slope", "Signed waist slope"),
      ("absolute_subset_slope", "Absolute slope, subset")]),
    ("Historical comparison",
     "The multiview M2 ensemble used its earlier selected duration. The comparison "
     "conditions on the lowest observed MAE among twelve visual ensembles. "
     "See the [historical display guide](displays.md).",
     [("historical_multiview", "Original MAE, multiview M2")]),
]


def value(x, digits):
    return format(D(x), f"+.{digits}f").replace("-", "−")


def summary(row):
    digits = 4 if row["key"] == "historical_multiview" else 1 if row["unit"] == "%" else 3
    places = 6 if row["key"] in ("omission300", "omission283") else digits
    low = value(row["lower"], places)
    high = value(row["upper"], digits)
    return f"{value(row['estimate'], digits)} [{low}, {high}]"


def locations():
    locations_by_key = {}
    for number, start, group in ((1, 2, PER_FIT), (1, 12, FIXED), (2, 2, OMISSION)):
        for line, (key, _) in enumerate(group, start):
            locations_by_key[key] = f"Table {number}, CSV line {line}"
    return locations_by_key


def index(scores):
    lines = [
        "# Result index",
        "",
        "[Companion and citation](../README.md) · [Table 1](../print/Table_01.csv) · "
        "[Table 2](../print/Table_02.csv) · [Figure 1](../print/routes.svg) · "
        "[Figure 3](../print/scoring.svg) · [Figure 2 provenance](figure2.md)",
        "",
        "Cite the [software](../CITATION.cff) with the exact key in the first column. "
        "For example, cite **Nikolaou, Chen and Xiao (2027), result “interaction”, "
        "Table 1, CSV line 7**. Each key links to its aggregate input. Search the same key "
        "in the [protocol map](endpoints.csv) for the analysis, population, order, "
        "training fits, random stream and draw count.",
        "",
        "The 37 contrasts use unweighted samples. M0 repeats original inputs, M1 adds "
        "reconstructions and M2 adds the variance penalty. MAE means mean absolute error "
        "and MSE means mean squared error. Body-fat percentage points are abbreviated pp. "
        "Limits are pointwise 95% bootstrap percentiles. The [scoring guide](protocol.md) "
        "explains the paired draws. The [sample guide](design.md) describes exclusions.",
        "",
        "To display one result with its original precision, run the following from the "
        "reader root and substitute any result key.",
        "",
        "~~~sh", "python -B -S scripts/result_index.py interaction", "~~~", "",
    ]
    seen = set()
    sources = {r["key"]: r for r in records("docs/endpoints.csv")}
    for title, detail, group in SECTIONS:
        lines += ["## " + title, "", detail, "",
                  "| Result key | Quantity | People | Direction | Estimate [95% interval] | Unit |",
                  "|---|---|---:|---|---:|---|"]
        for key, label in group:
            if key in seen:
                raise ValueError("Duplicate result key")
            seen.add(key)
            row, meta = scores[key], sources[key]
            direction = row["contrast"].replace("100 (1 - M2 / M1)", "100 × (1 − M2/M1)")
            lines.append(f"| [\x60{key}\x60](../{meta['input']}) | {label} | {row['people']} | "
                         f"{direction} | {summary(row)} | {row['unit']} |")
        lines.append("")
    if seen != scores.keys() or seen != sources.keys():
        raise ValueError("Missing or extra result key")
    return "\n".join(lines)


def describe(key, scores):
    row = scores[key]
    meta, = (r for r in records("docs/endpoints.csv") if r["key"] == key)
    label, = (text for _, _, group in SECTIONS for k, text in group if k == key)
    fields = [("Result", key), ("Quantity", label),
              ("Location", locations().get(key, meta["destination"])),
              ("Analysis", meta["analysis_id"]), ("Input", meta["input"]),
              ("People", row["people"]), ("Unit", row["unit"])]
    for name in ("direct", "M0", "M1", "M2", "first", "second"):
        if row.get(name):
            what = name
            if name in ("first", "second"):
                what = (("Before", "After") if key.startswith("reduction") else
                        ("M1", "M2"))[name == "second"]
            fields.append((what, row[name]))
    fields += [("Direction", row["contrast"]), ("Estimate", row["estimate"]),
               ("Stored 95% limits", f"{row['lower']} to {row['upper']}"),
               ("Order", meta["order"]), ("Pairing", meta["pairing"]),
               ("Fits per method", meta["fits_per_method"]),
               ("Draws", f"{meta['draws']} with {meta['rng']} stream {meta['stream']}"),
               ("Quantiles", meta["quantile"]), ("Evidence", meta["status"])]
    return "\n".join(f"{name:18} {text}" for name, text in fields)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", nargs="?", help="Exact key, e.g. interaction. Omit for the full index.")
    args = parser.parse_args()
    scores = check()
    if args.key is not None and args.key not in scores:
        parser.error("Unknown result. Consult docs/results.md for keys.")
    sys.stdout.reconfigure(encoding="utf-8")
    if args.key is None:
        print(index(scores), end="")
    else:
        print(describe(args.key, scores))
