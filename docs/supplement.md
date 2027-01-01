# Reading the SomatoConsistency results

> **January revision.** The [revised reader](../revised/README.md) contains the updated displays and [paired scoring analysis](../revised/docs/interaction.md). This page documents the earlier companion.

[Companion](../README.md) · [Study protocol](protocol.md) · [Endpoint map](endpoints.json) · [Worked example](../methods/README.md)

**Choose the prediction rule before comparing errors.** Penalising disagreement between synthetic shapes made body-fat predictions more stable. Whether mean absolute error (MAE) fell depended on which prediction a user received.

The [direct and synthetic routes](../print/routes.svg) start with height, waist and upper-arm girths, and recorded sex. Each reconstruction inherits the person’s measured total body fat percentage from dual-energy X-ray absorptiometry (DXA) by assumption. Errors and prediction changes are in body-fat percentage points (pp).

## Choose the relevant error

M1 trained on original silhouettes and alternative reconstructions. M2 added a disagreement penalty. A family comprises one compatible starting fit (the anchor) and its accepted alternatives. Six of the 300 originals had no compatible family. Two families needed a repaired anchor, so their original and anchor differ.

| Prediction rule | Score within person and run | M2 minus M1 MAE, pp [95% interval] |
|---|---|---:|
| First fit for everyone | Original error on all 300 people | +0.092 [−0.013, +0.197] |
| First fit where a family exists | Original error on the 294 people below | +0.091 [−0.012, +0.194] |
| Uniform choice within a family | Mean of member absolute errors | −0.153 [−0.239, −0.070] |
| Average prediction within a family | Absolute error of the mean | +0.045 [−0.039, +0.129] |

[Table 1](../tables/Table_01.csv) weights people equally. Overestimates and underestimates can cancel when predictions are averaged first. M1 gained 0.266 pp from averaging and M2 gained 0.067 pp, reversing the observed ranking. The interval for the final row spans zero. Contrasts precede rounding.

Squared loss has a separate arithmetic check. The change in mean squared error of the family mean (+0.545 pp²) plus the change in within-family variance (−1.889 pp²) gives the change in mean member squared error (−1.344 pp²).

## Separate the effects of training and averaging

- **Augmentation.** Replacing repeated originals (M0) with the M1 inputs reduced mean family range from 8.540 to 4.106 pp. M0 original MAE was 2.877 pp on 300 people. The M1 minus M0 change was −0.021 [−0.096, +0.051] pp (S5.1-01).
- **Consistency.** Given identical inputs and 704 updates, M2 reduced mean range further to 1.928 pp. Range measures the gap between the highest and lowest predictions in a family. The change was similar for the 283 families with all four alternatives (−2.198 [−2.451, −1.984] pp, S5.1-05). Original MAE rose in all three runs.
- **Averaging fitted models.** [Archived T2](../tables/Table_02.csv) averages three models’ predictions for each input before scoring. The fixed frontal M2 minus M1 MAE difference was +0.081 [+0.004, +0.161] pp. Its interval varies people alone. Table 1 also varies seeds and scores each fitted model separately.

**Prediction dispersion.** For each of the 300 original fits, predictions were averaged over seeds 1729, 2718 and 3141 separately for M1 and M2. The [population standard deviation across people](../provenance/ensemble_dispersion.csv) was 7.722 pp for M1 and 7.709 pp for M2. These figures describe the spread of predictions across people. The omission analysis (S6.1-14) instead calculates the standard deviation for each fit before averaging across fits. Recomputing either measure requires individual predictions, which are excluded.

### Why start with the four inputs?

A direct predictor is invariant to the choice of reconstruction. Suppose the generated views provide no further target information conditional on the four inputs. By [conditional Jensen’s inequality](https://doi.org/10.1017/9781108591034), averaging a fixed visual predictor over its possible views at those inputs cannot increase expected absolute error. A fitted numerical network may fail to learn this average. Real images could provide extra information.

On all 300 originals the fixed numerical ensemble scored 2.687 pp and frontal M2 scored 2.863 pp, a visual minus numerical difference of +0.176 [+0.056, +0.296] pp. The best of 12 [historical ensembles](../tables/Table_03.csv), a multiview convolutional model, scored 2.686 pp. Selection and differing training durations limit interpretation of that near tie.

### Why does the checkpoint matter?

On 200 inner-validation originals at seed 1729, M1 had lower MAE than M2 at pass 16 (2.734 versus 2.916 pp) and higher MAE at pass 22 (2.987 versus 2.719 pp). M2 had smaller ranges at both passes. Using M2’s 22 passes for both frontal models fixes the training exposure. Performance after separate tuning remains open.

The [alternative penalty](../tables/Table_04.csv) changed eligibility, weighting and numerical precision together. All four original MAE intervals included zero. Frontal transformer range changes varied in sign across seeds.

## What survived withholding an operation?

[Archived T5](../tables/Table_05.csv) measures absolute prediction change from anchor to alternative after withholding one operation from training. Mean shift fell from 2.261 to 1.657 pp across 283 people and ten paired seeds. This 26.7% reduction concerns a specified pair. Table 1’s 53.0% reduction concerns the whole family under different training. Averaging available shifts within each of 294 people gave a change of −0.606 pp. The analysis excluded missing pairs without assigning a zero shift.

[December Table 2](../print/Table_02.csv) shows the pooled levels and contrasts. Compare each omitted fold with the three folds retaining the operation, each omitting another one. Omission added 0.855 pp under M1 and 0.865 pp under M2. The difference of +0.010 [−0.040, +0.061] pp offers little support for a specific reduction in the added effect of omission. Across pairs, the median share of altered pixels affected by at least one other operation was 68.1%. Smoothing responses to related silhouette changes could explain part of the result.

Original MAE rose by 0.059 pp on 300 and 0.063 pp on 283. The pooled lower limits at 5,000 draws rounded to zero from above and below respectively. At 500,000 draws the intervals were [−0.002, +0.119] and [+0.002, +0.124] pp. The extension reduces simulation noise alone. The practical cost remains uncertain.

## What do the geometry checks establish?

**Waist response.** On 282 people the first three seeds’ omission models showed a smaller reconstruction shift (−0.635 pp) and a larger [absolute waist response](../figures/selectivity.svg) (+0.030 pp/cm). The models still responded to waist edits. In only 2 of 1,128 comparisons did both pixel changes and surface displacements agree within a factor of two. Among the 65 people whose crossing count never rose, 61 acquired new crossing face pairs in at least one direction. The joint diagnostic summary gives this count. The [directional counts](../results/SC-SELECTIVITY-01-v1/crossing_summary.csv) alone cannot establish the overlap. The absolute slope change there was +0.007 [−0.013, +0.028] pp/cm. These unlabelled edits cannot establish calibration.

**Selection for repair.** Regional arm–torso crossings affected 299 of 300 originals. A separate targeted audit of 41 people, including 29 grade C fits, found crossings in 194 of 235 saved records under the historical screen and 229 under a broader one. Those repeated records deliberately overrepresent fitting failures.

Residual crossings were permitted. Only 180 of 294 families met all criteria for regional crossing reduction, all with grade A originals. Repair changed the M2 minus M1 range contrast by −0.022 [−0.098, +0.053] pp. Other local shape changes accompanied crossing reductions. Three of 12 screened reductions introduced new crossing pairs elsewhere. [Archived T6](../tables/Table_06.csv) shows declining repair coverage with higher body mass index (BMI). Only one of 49 people with BMI at least 35 kg/m² qualified. No BMI interaction follows.

## Archived geometry only

The archived surface comparisons below have no DXA evaluation.

**Withheld geometry.** In [Archived T7](../tables/Table_07.csv) the first retained source-informed reconstruction was closer to the reference than the descriptor fit on NOMO (−2.44 mm) and farther on Human Bodies in the Wild (+1.02 mm). One of ten in the latter group lacked a source-informed family. Five-candidate coverage on NOMO fell from 18/24 to 5/24. Crossings remained in 276 of 277 meshes. The oracle column requires the withheld reference. Some shapes exceeded the generator bounds.

**Arm measurement site.** The exploratory Texel comparison was sensitive to the choice of arm measurement site. In the common-site pilot, mean torso error fell while mean upper-arm error rose. Measurement, retrieval and fitting changed together, so the pilot cannot isolate the effect of the measurement site. The [protocol](protocol.md) describes the procedure. The pilot outcomes are not included in the reproducible tables.

## Limits on inference

Intervals are pointwise, unadjusted 95% bootstrap percentiles. The usual 5,000 draws cross independent resamples of people and paired seeds, keeping operations fixed. Fixed ensembles and surface comparisons resample people alone. Three seeds allow ten unordered seed samples. Intervals omit uncertainty from survey design, eligibility, model selection, splits and sample reuse.

These results concern selected, unweighted records and one synthetic generator. Overlap with the rig’s training data and scan calibration remain uncertain. Evaluating actual photographs or scans for body-fat prediction would require independent observations paired with measurements and DXA.
