# Result index

[Companion and citation](../README.md) · [Table 1](../print/Table_01.csv) · [Table 2](../print/Table_02.csv) · [Figure 1](../print/routes.svg) · [Figure 3](../print/scoring.svg) · [Figure 2 provenance](figure2.md)

Cite the [software](../CITATION.cff) with the exact key in the first column. For example, cite **Nikolaou, Chen and Xiao (2027), result “interaction”, Table 1, CSV line 7**. Each key links to its aggregate input. Search the same key in the [protocol map](endpoints.csv) for the analysis, population, order, training fits, random stream and draw count.

The 37 contrasts use unweighted samples. M0 repeats original inputs, M1 adds reconstructions and M2 adds the variance penalty. MAE means mean absolute error and MSE means mean squared error. Body-fat percentage points are abbreviated pp. Limits are pointwise 95% bootstrap percentiles. The [scoring guide](protocol.md) explains the paired draws. The [sample guide](design.md) describes exclusions.

To display one result with its original precision, run the following from the reader root and substitute any result key.

~~~sh
python -B -S scripts/result_index.py interaction
~~~

## Table 1 · Scores averaged over paired fits

All three visual methods used 22 passes. Equal person weights apply within each fit. A is member MAE and B is MAE after averaging predictions within the family. See the [worked interaction](interaction.md) and [Figure 3](../print/scoring.svg).

| Result key | Quantity | People | Direction | Estimate [95% interval] | Unit |
|---|---|---:|---|---:|---|
| [`range`](../data/estimates.csv) | Prediction range | 294 | M2 minus M1 | −2.178 [−2.424, −1.969] | pp |
| [`original300`](../data/estimates.csv) | Original fit MAE | 300 | M2 minus M1 | +0.092 [−0.013, +0.197] | pp |
| [`original294`](../data/estimates.csv) | Original fit MAE | 294 | M2 minus M1 | +0.091 [−0.012, +0.194] | pp |
| [`member`](../data/estimates.csv) | Member MAE (A) | 294 | M2 minus M1 | −0.153 [−0.239, −0.070] | pp |
| [`centre`](../data/estimates.csv) | MAE of mean (B) | 294 | M2 minus M1 | +0.045 [−0.039, +0.129] | pp |
| [`interaction`](../data/interaction.csv) | Averaging gain (A − B) | 294 | M2 minus M1 | −0.199 [−0.242, −0.158] | pp |
| [`centre_mse`](../data/estimates.csv) | MSE of mean (pp²) | 294 | M2 minus M1 | +0.545 [−0.179, +1.280] | pp² |
| [`variance`](../data/estimates.csv) | Family variance (pp²) | 294 | M2 minus M1 | −1.889 [−2.290, −1.576] | pp² |
| [`member_mse`](../data/estimates.csv) | Member MSE (pp²) | 294 | M2 minus M1 | −1.344 [−2.080, −0.662] | pp² |

## Table 1 · Fixed ensembles

Average predictions over fits before scoring. The two table rows compare the frontal M2 ensemble to the direct predictor. Only people are resampled.

| Result key | Quantity | People | Direction | Estimate [95% interval] | Unit |
|---|---|---:|---|---:|---|
| [`fixed_original`](../data/estimates.csv) | Original fit MAE | 300 | M2 minus direct | +0.176 [+0.056, +0.296] | pp |
| [`fixed_member`](../data/estimates.csv) | Member MAE (A) | 294 | M2 minus direct | +0.262 [+0.144, +0.382] | pp |

## Matched controls and additional fixed comparisons

The first two rows compare augmentation to repeated originals. The 283-person restriction retains complete families. The final two comparisons use fixed predictors.

| Result key | Quantity | People | Direction | Estimate [95% interval] | Unit |
|---|---|---:|---|---:|---|
| [`augmentation300`](../data/estimates.csv) | Original MAE | 300 | M1 minus M0 | −0.021 [−0.096, +0.051] | pp |
| [`augmentation_range`](../data/estimates.csv) | Family range | 294 | M1 minus M0 | −4.434 [−4.811, −4.088] | pp |
| [`range283`](../data/estimates.csv) | Range, complete families | 283 | M2 minus M1 | −2.198 [−2.451, −1.984] | pp |
| [`fixed_visual`](../data/estimates.csv) | Original MAE, fixed visual | 300 | M2 minus M1 | +0.081 [+0.004, +0.161] | pp |
| [`fixed_original294`](../data/estimates.csv) | Original MAE, fixed vs direct | 294 | M2 minus direct | +0.173 [+0.050, +0.296] | pp |

## Table 2 · Omission and original error

Ten paired seeds and four fixed operation folds. Each extra shift equals withheld minus represented shift within the same method. All rows use 5,000 draws here.

| Result key | Quantity | People | Direction | Estimate [95% interval] | Unit |
|---|---|---:|---|---:|---|
| [`withheld`](../data/estimates.csv) | Shift, operation withheld | 283 | M2 minus M1 | −0.604 [−0.680, −0.532] | pp |
| [`represented`](../data/estimates.csv) | Shift, operation represented | 283 | M2 minus M1 | −0.614 [−0.668, −0.563] | pp |
| [`extra`](../data/estimates.csv) | Extra shift with omission | 283 | M2 minus M1 | +0.010 [−0.040, +0.061] | pp |
| [`omission300`](../data/estimates.csv) | Original fit MAE, all | 300 | M2 minus M1 | +0.059 [+0.000135, +0.118] | pp |
| [`omission283`](../data/estimates.csv) | Original fit MAE, complete | 283 | M2 minus M1 | +0.063 [−0.000136, +0.122] | pp |

## Relative reductions and operation effects

The first two estimates use the pooled M1 shift as denominator. Other rows compare the extra shift from withholding the named operation. Their arithmetic mean is the pooled change in extra shift.

| Result key | Quantity | People | Direction | Estimate [95% interval] | Unit |
|---|---|---:|---|---:|---|
| [`withheld_percent`](../data/estimates.csv) | Withheld reduction | 283 | 100 × (1 − M2/M1) | +26.7 [+24.4, +29.0] | % |
| [`represented_percent`](../data/estimates.csv) | Represented reduction | 283 | 100 × (1 − M2/M1) | +43.7 [+41.6, +45.6] | % |
| [`abdominal_projection`](../data/estimates.csv) | Abdominal projection | 283 | M2 minus M1 | +0.328 [+0.262, +0.392] | pp |
| [`torso_taper`](../data/estimates.csv) | Torso taper | 283 | M2 minus M1 | −0.011 [−0.073, +0.052] | pp |
| [`gluteal_projection`](../data/estimates.csv) | Gluteal projection | 283 | M2 minus M1 | +0.209 [+0.159, +0.263] | pp |
| [`upper_lower_distribution`](../data/estimates.csv) | Upper/lower distribution | 283 | M2 minus M1 | −0.487 [−0.637, −0.323] | pp |

## Longer omission resampling

The same ten-seed stream restarts for each group. The extension changes interval precision without changing the observed original MAE differences.

| Result key | Quantity | People | Direction | Estimate [95% interval] | Unit |
|---|---|---:|---|---:|---|
| [`omission300_50000`](../data/estimates.csv) | Original MAE, 50,000 draws | 300 | M2 minus M1 | +0.059 [−0.002, +0.119] | pp |
| [`omission300_500000`](../data/estimates.csv) | Original MAE, 500,000 draws | 300 | M2 minus M1 | +0.059 [−0.002, +0.119] | pp |
| [`omission283_50000`](../data/estimates.csv) | Original MAE, 50,000 draws | 283 | M2 minus M1 | +0.063 [+0.001, +0.124] | pp |
| [`omission283_500000`](../data/estimates.csv) | Original MAE, 500,000 draws | 283 | M2 minus M1 | +0.063 [+0.002, +0.124] | pp |

## Crossing reduction and waist edits

Range rows compare the same 180 families after and before regional crossing reduction. Waist responses use the first three omission seeds. The final row restricts the analysis to families with no increase in crossing count under either edit.

| Result key | Quantity | People | Direction | Estimate [95% interval] | Unit |
|---|---|---:|---|---:|---|
| [`reduction21`](../data/diagnostics.csv) | Change in range contrast | 180 | post minus pre for M2 minus M1 | −0.022 [−0.098, +0.053] | pp |
| [`reduction10`](../data/diagnostics.csv) | Change in range contrast | 180 | post minus pre for M1 minus M0 | +0.440 [+0.341, +0.544] | pp |
| [`absolute_slope`](../data/diagnostics.csv) | Absolute waist slope | 282 | M2 minus M1 | +0.030 [+0.018, +0.043] | pp/cm |
| [`signed_slope`](../data/diagnostics.csv) | Signed waist slope | 282 | M2 minus M1 | +0.061 [+0.042, +0.081] | pp/cm |
| [`absolute_subset_slope`](../data/diagnostics.csv) | Absolute slope, subset | 65 | M2 minus M1 | +0.007 [−0.013, +0.028] | pp/cm |

## Historical comparison

The multiview M2 ensemble used its earlier selected duration. The comparison conditions on the lowest observed MAE among twelve visual ensembles. See the [historical display guide](displays.md).

| Result key | Quantity | People | Direction | Estimate [95% interval] | Unit |
|---|---|---:|---|---:|---|
| [`historical_multiview`](../data/historical.csv) | Original MAE, multiview M2 | 300 | M2 minus direct | −0.0007 [−0.0814, +0.0801] | pp |
