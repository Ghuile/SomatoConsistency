# Paired scoring interaction

[Result index](results.md) · [Seed means](../data/seed_means.csv) · [Aggregate comparison](../data/interaction.csv) · [Calculation](../scripts/score_interaction.py)

## What changed when predictions were averaged?

For each of 294 people, A averages the absolute errors of the compatible predictions. B takes the absolute error of their mean. Both use the same measured target. The gain from averaging is A − B. Negative differences in either error favour M2.

For each seed, subtract the B contrast from the A contrast. The table uses M2 minus M1 in body-fat percentage points (pp). The calculation reads the unrounded member and centre columns, then checks the stored gains.

| Paired seed | Change in A | Change in B | Change in gain |
|---|---:|---:|---:|
| 1729 | −0.133753709 | +0.091930011 | −0.225683720 |
| 2718 | −0.115074800 | +0.061473472 | −0.176548271 |
| 3141 | −0.211521003 | −0.017564278 | −0.193956725 |
| **Equal-weight mean** | **−0.153449837** | **+0.045279735** | **−0.198729572** |

The interaction is **−0.199 pp**. Averaging predictions reduced absolute error by 0.266 pp for M1 and 0.067 pp for M2. These are within-method gains. The negative interaction means M1 gained more from averaging. The interval for the error change under B includes zero.

Rounding the two marginal contrasts first gives −0.153 − (+0.045) = −0.198 pp. [Table 1](../print/Table_01.csv) uses the contrast calculated before rounding.

## What the seed summaries cannot recover

The stored pointwise 95% interval is **[−0.242, −0.158] pp**. The seed calculation recomputes the point estimate and reads these limits. The means omit how the two scores covary across people. Subtracting marginal limits or resampling three means cannot reconstruct the interval.

The retrospective analysis used NumPy PCG64 stream 2026110111. For each of 5,000 draws, sample 294 people and then three paired fits with replacement. Average the full Cartesian product, retaining multiplicities and sharing the draw across both methods and scores. Take linear quantiles at 0.025 and 0.975 of the resulting gain differences. Three fits permit only ten unordered triplets. The pointwise interval excludes uncertainty about sample reuse, model selection and the choice of training duration.

The [authorised-input procedure](paired_inputs.md) describes the individual predictions needed to repeat that calculation. The [synthetic demonstration](../scripts/score_interaction.py) illustrates the scoring order without study records.

~~~sh
python -B -S scripts/score_interaction.py
python -B -S scripts/score_interaction.py --demo
~~~
