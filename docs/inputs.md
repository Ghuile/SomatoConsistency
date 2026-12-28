# Find the evidence for an estimate

The [display map](display_map.tsv) links the archived tables and figures to their locations in the paper. External surface comparisons appear only in the archive.

[Companion](../README.md) · [Result index](results.md) · [Study protocol](protocol.md) · [Supplement](supplement.md) · [Commands](reproducibility.md)

## Follow a result

For the first error row in [Table 1](../tables/Table_01.csv), open [endpoints.json](endpoints.json) and find `Table 1` with `Original MAE, all`. Its analysis is `matched`, its population is `all` and its score is `original`. In [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv) select `original_abs_error_bf_pp`, 300 people and `crossed_people_seeds`. The +0.092 pp change is the mean difference in original absolute error across paired individual fits. Do not substitute the row for the fixed average of three predictions.

The map covers 136 rows and supporting quantities across 41 analyses. Read the following keys together.

| Record field | Where to look |
|---|---|
| `display`, `row` | Locate a table, figure or section. Several records may describe one printed row. |
| `analysis_id` | `analyses` gives the contrast, pairing, order of averaging, design, status and access boundary. Look up its `operation_policy` in `operations` and its `uncertainty` in `uncertainty` for the resampling unit, order, stream, draw count and quantiles. |
| `population`, `score` | `populations` gives denominators and exclusions. `scores` gives formulas and units. |
| `sources`, `select` | Resolve the file keys through the top-level `sources` object and filter on the stated labels. These are human-readable selection instructions. |
| `coverage`, `outside_package` | 113 records have the listed evidence in the package, 10 have partial evidence and 13 give the protocol alone. An included group estimate still needs individual inputs for a fresh statistical fit. |

## Files and conventions

All CSVs use a header, comma separator and decimal point. Read as UTF-8. A blank field indicates an inapplicable or unavailable value. Retain it as missing. Counts refer to distinct people unless the field identifies fits, pairs, operations, batches or other units. A percentage point (pp) is one unit of the body-fat percentage scale. The relative change in shift is reported as a percent.

| Folder | What the reader can check |
|---|---|
| [Summary results](../results/aggregate/) | [Eligibility counts](eligibility.md), baseline and fixed-ensemble comparisons, historical maxima and the extended bootstrap limits |
| [Matched analysis](../results/SC-REVIEW-REANALYSIS-01-v1/) | Individual and fixed contrasts, numerical benchmark, equal-exposure control, validation checkpoints and operation availability |
| [Other analyses](../results/SC-REVISION-EVIDENCE-01-v1/) | Optimisation budgets, alternative objective, historical selection, repair contrasts and withheld surface errors |
| [Operation transfer](../results/SC-DIRECTION-TRANSFER-01-v1/) | Overlap in silhouette changes across operations |
| [Repeated omissions](../results/SC-DIRECTION-REPLICATION-01-v1/) | Seed protocol, 80 fitted models, 160 operation exposure records, group contrasts, sign counts and changes by BMI |
| [Waist edits](../results/SC-SELECTIVITY-01-v1/) | Coverage, signed and absolute slopes, nuisance shifts, edit size and crossings |
| [Configurations](../configs/) | Separate protocols for the first omissions, additional seeds and waist edits |

- `M0` repeats originals, `M1` includes alternatives and `M2` adds consistency regularisation. For `delta`, `estimate` or `mean`, check the contrast in the endpoint map. Lower absolute error and lower prediction spread answer different questions.
- `I4` requires all four operations. `available` averages observed alternatives within each person. `historical`, `additional` and `pooled` use the first three, next seven and all ten seeds. A zero count of uses for the withheld operation is intentional.
- `low` and `high` or `lo` and `hi` are paired interval limits where applicable. Most values use display precision. Compute contrasts before rounding. Differences of displayed levels can disagree in the last digit. In archived T5, `lo_direction` preserves the signs of two bounds that round to zero.
- [S1](../supplement/S1_aggregation.csv) gives the effect of averaging predictions within each family, calculated from displayed levels. [S2](../supplement/S2_omission.csv) compares M2 minus M1 under omitted and represented operations. The extra effect is the difference between those changes. [S3](../supplement/S3_resampling.csv) separates the archived 5,000 draws from two longer runs with the same stream. The longer runs reuse the same people and fits.

## Supporting contrasts for the reanalysis

The [eleven additional contrasts](../results/aggregate/other_contrasts.csv) complete the reference set for the [prediction reader](reanalysis.md). Each row reports a group estimate and its unadjusted pointwise 95% percentile limits over 5,000 draws. Fixed ensembles resample people only with stream 2026121203. The omission rows cross people and paired seeds with stream 2026121201. No extra fits were trained.

- `fixed` averages predictions across fitted models before scoring. The three rows cover original, member and family-mean errors for the same 294 people.
- `first3` and `added7` index disjoint seed groups on the same study people. `complete` requires all four operations. `available` uses any family. See the [analysis guide](reanalysis.md) for the paired scores.
- Effects use M2 minus M1, except `shift_reduction`, which uses 100 × (1 − mean M2 shift / mean M1 shift). Percentages have one decimal. Absolute contrasts have three. These supporting rows are separate from the primary table estimates.

## Fixed-ensemble dispersion

The [two-row summary](../provenance/ensemble_dispersion.csv) reports the spread of original-fit predictions from the matched frontal models. It contains one group estimate per model, rounded to three decimal places. Each person's ensemble prediction is the mean over the three seed columns. For each model, subtract the mean of the 300 ensemble predictions, square the differences, average over all 300 people and take the square root. The denominator is 300 (ddof = 0). The unit is body-fat percentage points. The stored estimates can be checked offline. Recalculation requires separately authorised individual predictions.

## Access for further work

Use the [data providers and permissions guide](../LICENSE_STATUS.md) before obtaining or using external materials. The [eligibility check](eligibility.md) covers four public survey cycles. The [expected counts](../provenance/cohort_expected.json) contain no participant list. Reconstructing the exact study samples also requires historical exclusions, ordering and split records.

The [prediction schema](reanalysis.md) describes the linked outcomes, memberships and predictions needed for a fresh calculation of paired effects and intervals. The [panel methods](panel_metrics.md) require aligned masks or surfaces and face assignments. The renderings and masks needed to reproduce archived Figures 2 and 4 are outside this distribution. The separate scan comparisons are summarised in the supplement.

A full experimental replay needs the original inputs and splits, authorised model assets, reconstruction and rendering pipelines, qualified alternatives, checkpoint selection records and training environment. The package contains method implementations, design records and aggregate results. It does not distribute individual measurements, images of study participants, meshes, model assets, checkpoints, historical joins or the manuscript. See [asset fingerprints](../provenance/mhr_assets.json) and [method fingerprints](../provenance/methods.json). Contact the [corresponding author](mailto:nikolaov@lsbu.ac.uk) for study-specific access enquiries. Provider access is separate.
