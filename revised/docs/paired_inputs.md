# Rechecking the paired contrast from authorised records

[Companion](../README.md) · [Scoring definitions](protocol.md) · [Full-precision result](../data/interaction.csv) · [Input checker](../methods/check_predictions.py)

**With the files in this companion**, the [seed-level calculation](../scripts/score_interaction.py) checks the estimate from the three paired fits. It uses the data before rounding. The accompanying [estimator](../methods/interaction.py) and synthetic tests demonstrate how to preserve pairing within families and seeds. The saved marginal intervals alone cannot reconstruct the paired interval.

**With separate authorised study records**, the input checker reads two files locally. It does not update inputs, fit a model, generate a prediction, write records or contact a service. Keep private inputs outside the repository. The example names below are placeholders for two existing files. From the `revised/` directory, use Python 3.12 and NumPy 2.3.5.

~~~sh
python -B methods/check_predictions.py ../../MATCHED_PREDICTIONS.csv ../../RESAMPLING_ORDER.json
~~~

| Source | Required content |
|---|---|
| Matched prediction table | UTF-8 CSV with protocol, method condition, paired seed, person key, member key, compatible-member indicator, prediction and measured body-fat percentage. The exact column names are specified by the input checker. |
| Resampling record | JSON with the eligible-family population, ordered person and seed lists and the PCG64 states immediately before and after the 5,000 draws. |

Each retained person contributes one family. Two repaired anchors replace incompatible originals for these scores. The component matrices must match across both methods and all three fits. There are 1,455 members in 294 families and 8,730 retained method–fit–member predictions. The checker validates keys, uniqueness, group sizes, target consistency and the generator states, then compares all nine aggregate values with the saved summaries. Matching generator states checks the draw sequence length. The authorised roster and order establish which records each draw selects.

| Table 1 comparison | M2 minus M1, points | Exploratory 95% interval |
|---|---:|---:|
| Mean member absolute error, A | −0.153450 | −0.239108 to −0.070163 |
| Absolute error of the family mean, B | +0.045280 | −0.039016 to +0.128976 |
| Difference in averaging gains, A minus B | −0.198730 | −0.242430 to −0.158043 |

The last row is a new retrospective calculation on the same outcomes. The lower and upper limits come from the paired difference in each draw. The direction of the error difference for averaged predictions remains uncertain. No identifying values, predictions or resampling rosters accompany this code.
