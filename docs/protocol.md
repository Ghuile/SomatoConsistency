# SomatoConsistency study protocol

> **January revision.** The [revised reader](../revised/README.md) contains the updated displays and [paired scoring analysis](../revised/docs/interaction.md). This page documents the earlier companion.

The [display map](display_map.tsv) links the archived tables and figures to their locations in the paper. External surface comparisons appear only in the archive.

[Companion](../README.md) · [Results and interpretation](supplement.md) · [Endpoint map](endpoints.json) · [Model and loss checks](../methods/README.md)

The [two prediction routes](../figures/overview.svg) use height, waist and upper-arm girths, and recorded sex to predict total body fat percentage measured by dual-energy X-ray absorptiometry (DXA). One model uses the numbers directly. The other receives silhouettes reconstructed from the three dimensions, plus sex.

This protocol describes the completed studies, including retrospective checks. The companion supports aggregate reproduction. Exact replay also needs private ordering, exclusions, reconstructions and model records.

## Assemble the sample

Link [NHANES](https://wwwn.cdc.gov/nchs/nhanes/) demographics, [body measures](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/BMX_J.htm) and [DXA](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DXX_J.htm) by person within cycle. Use complete records without survey weights or imputation.

- Require age 20–59, recorded sex, total fat (`DXDTOPF`) in 0–100%, completed scan (`DXAEXSTS` = 1) and zero tissue flags for all six regions.
- Require `BMDSTATS` = 1, no flagged measurement comments and finite, positive values for weight, height, arm and waist girths and the lengths of the upper arm and upper leg.

| Survey years | Eligible | Use |
|---|---:|---|
| 2011–14 | 5,445 | Select 1,000 for development and final visual refits. Use the same pool for the numerical model. |
| 2015–16 | 2,576 | Use a separate 200 to choose the numerical model. |
| 2017–18 | 1,932 | Exclude two earlier visual samples of 300 each. Select 300 of the remaining 1,332 for evaluation. |

The 800 historical exclusions spanned two cycles. Only 600 reduced the 2017–18 pool. The other 200 were 2015–16 validation records. All 1,932 temporal candidates had prior numerical predictions. Eligibility required an available DXA target. The initial visual study froze predictions before linking them to test DXA. The matched refits and omission analyses reused the 300 evaluated people retrospectively.

### Draw and allocate

1. Keep 24 earlier development fits, six per cycle and sex. Their selection used height, waist, arm girth and recorded body mass index (BMI), subtracting each group median and dividing by its interquartile range. Start nearest the centre in each occupied BMI band. Fill remaining places by maximising minimum Euclidean distance to selected profiles.
2. Within cycle and sex, select the minimum then maximum for age, BMI, height, waist and arm girth, in that order. Count overlaps once. Break ties by lowest seeded SHA-256 rank. The outer draws hash the UTF-8 text `seed|key`, where `key` is the participant key.
3. Cross cycle, sex, age decade and BMI bands split at 18.5, 25 and 30 kg/m². Give each place to the non-exhausted cell maximising `sample size × cell proportion in the eligible draw pool − number already chosen`, counting forced selections. Resolve ties by ascending cell order and then lowest unused hash. Development added 30 extremes and 946 others (seed 20261021). Evaluation used seed 2026102210 for 20 extremes and 280 quota places.
4. Grade the development fits. Reserve 200 for inner visual validation, then assign reconstruction searches to 300 of the other 800 and 100 of the inner 200. Use seeds 2026102207, 2026102208 and 2026102209 respectively. For each draw, rank waist-to-height ratios afresh within the pool. Apply largest-remainder quotas to cells defined by quartile of rank, sex and fit grade. Use ascending seeded SHA-256 rank within each cell. These inner draws hash the UTF-8 text `seed:id`, where `id` is the record identifier for that draw. Searches yielded alternatives for 291 training and 98 validation records.

## Construct the model inputs

Fit [Momentum Human Rig](https://doi.org/10.48550/arXiv.2511.15586) with 20 identity coefficients in ±3 and scale in 0.7–1.4, fixing pose, head and hand identity. Use Huber residuals (1 cm threshold) and a half-quadratic identity penalty weighted by 1/900.

Measure height from head to foot extremes. Measure waist around the first spine joint in a horizontal plane. At the midpoint of the right upper arm, measure girth perpendicular to the joint segment. These sites approximate [survey measurements](https://wwwn.cdc.gov/nchs/data/nhanes/public/2017/manuals/2017_Anthropometry_Procedures_Manual.pdf).

| Term | Rule |
|---|---|
| Original | First fit, retained for original-fit error even if incompatible. |
| Grade | A permits absolute errors up to 0.5 cm for height and 1 cm for each girth. B permits 1 and 2 cm respectively if A fails. Larger errors give C. Track failed extractions separately. |
| Anchor | A or B original, or a measurement repair reaching A or B. |
| Family | Anchor plus at least one accepted alternative. Every member inherits the same observed DXA value by assumption. |

### Search and qualify alternatives

Start each search from the anchor. In order, increase abdominal projection, torso minus hip width, gluteal projection and torso minus lower-body width. Share 800 evaluations or 300 seconds per person, accounting separately for Jacobian, repair and verification calls. Take four ascent steps using finite differences and backtracking. Use Broyden updates, limit the step norm to 1.5 and allow four corrections at most (radius 0.75).

- Require at least 1 mm descriptor gain, valid contours, no new degenerate faces and grade A or B. Preserve **achieved anchor dimensions** within 0.03 cm.
- Against each retained predecessor, including original and any repaired anchor, require 3 mm root-mean-square (RMS) displacement after translation adjustment both with and without scale separation.
- In a region with at least 500 vertices and 2% of area, require 5 mm area-weighted and scale-separated RMS, a 10 mm 95th percentile and at least 25% of the area moving 5 mm or more. These are minimum thresholds.

Retain passing candidates in generation order, independently of predictions and reference errors. Render an uncropped orthographic view with centre height 1.1 m and span 2.4 m. Box-average square masks from 1,024 to 512 to 224 pixels per side, thresholding at 128 after each resize. Divide by 255.

## Fit and select the regressors

**Numerical baseline.** Code sex as male 0 and female 1. Standardise predictors and target using training data. Select between two multilayer perceptrons by mean validation absolute error across three seeds. Retain the winning fits without retraining. They used 32 ReLU units, L2 weight 0.1, initial learning rate 0.001 and batches of 128. Hold back 10% internally for early stopping with patience 25 and a 450-epoch cap.

**Visual models.** Use three stride-two convolutions (channels 12/24/48, square kernel widths 5/3/3, padding 2/1/1) and 2 × 2 max pooling after the first. Flatten 48 × 14 × 14 maps and project to 96 features per view. Combine frontal and optional lateral features with sex in a 64-unit head. Use GELU activations. For [DeiT-Tiny](https://proceedings.mlr.press/v139/touvron21a.html), triplicate the mask, normalise each channel with mean and standard deviation 0.5 and use 16-pixel patches, 12 blocks and 192 features per view.

**Objective.** M0 uses originals. M1 adds measurement repairs and alternatives. Both average smooth L1 loss (threshold one, training-standardised targets) within person, then across the batch. M2 adds a [conditional variance penalty](https://doi.org/10.1007/s10994-020-05924-1) to M1.

Compute the population variance of standardised predictions within each compatible family of at least two. Average over eligible people and multiply by λ. An empty eligible set contributes zero. Incompatible originals remain supervised. Keep both denominators fixed across microbatches. [Archived T4](../tables/Table_04.csv) instead includes all supervised inputs and averages across everyone, assigning singletons zero variance. It also changes precision to unscaled bfloat16.

**Selection.** For each network and view, minimise original-fit mean absolute error (MAE) on the inner 200 at seed 1729 (patience seven, maximum 30 passes). Test λ in {0.1, 0.5, 1}. Require MAE at least as good as both M0 and M1 minima, positive R² and at least 75% of M0’s between-person prediction standard deviation. Minimise family range, then MAE, then λ.

**Refits.** For seeds 1729, 2718 and 3141, the pool comprised the 1,000 originals plus 1,544 alternatives and one repaired anchor. Use AdamW with gradient norm clipping at one, weight decay 0.01 and scaled half precision. Set the learning rate to 0.001 for convolutional models or 0.0001 for DeiT. [Archived T3](../tables/Table_03.csv) gives the historical schedules.

## Compare under equal exposure

The retrospective comparison used frontal convolutional networks. Each model trained for 22 passes, with λ = 1 for M2. Match initialisation, optimiser and participant order within seed. Repeat originals in M0’s slots. Give M1 and M2 identical ordered inputs. Batch by person (31 × 32, then eight), yielding 704 updates per fit. Of 2,112 M2 batches across seeds, 2,111 had families eligible for the penalty.

For each omission fold, withhold one operation’s alternatives from the M1 and M2 training sets and retain 704 updates. The ten-seed analysis combined 24 existing fits with 56 additional fits. Qualification, shared budgets and model choices still reflect the full pool. For each operation, measure the absolute prediction difference between the anchor and the first retained alternative. Average over the four operations within each person and seed.

## Check geometry separately

**Waist edits.** Reuse the first three seeds’ 24 omission models. Both ±1 and ±2 cm produced visible, qualified pairs throughout the pilot. The tie-break rule selected ±1 cm. Minimise squared coefficient steps under linearised contour constraints, fixing scale and pose. Reject open or invalid contours, degenerate faces and any failure of exact native replay. Apply a 0.03 cm tolerance on edited waist and unchanged height and arm. Require both edits, all operations and at least one changed preprocessed frontal pixel. Divide prediction difference by achieved waist difference. For absolute response take magnitudes before averaging. No DXA targets exist for edits.

**Regional crossings.** Test arm triangles against the combined torso mask. Count mutual plane straddling only when the intersection beyond any shared edge or vertex exceeds 10⁻⁸ m. For a separate repair test, keep scale and pose fixed and adjust identity within radius 0.55. Both affected area and crossing length must fall by at least 5%. Reject increased counts or measurement changes over 0.03 cm. Leave clean members unchanged. Complete repair requires every eligible member, at least one reduction and at least 80% of pairwise diversity per informative region.

**Withheld surfaces.** Omit sex. Condition on height and the waist and right-arm girths. Compare descriptor searches from a neutral fit with fitting from up to five nearest donors in standardised measurement space, penalising area-weighted displacement from each donor. Give each method five slots per family, stopping at 300 native evaluations or 300 seconds. Keep distinct candidates that match measurements, replay exactly and either pass crossing reduction or have a clean surface. Split the [NOMO v3 registrations](https://doi.org/10.5281/zenodo.5172126) from the [measurement benchmark](https://doi.org/10.1109/ICPR48806.2021.9412708) by salted hash into 126 donors and 24 holdouts. Reuse the donors for ten [Human Bodies in the Wild](https://doi.org/10.1109/CVPR52688.2022.00274) validation subjects. Compare withheld rig fits in a shared pose without individual alignment or rescaling.

**External scans.** [Texel Part 1](https://github.com/m-krivov/Texel-BodyScan-Dataset) provided four scans for development and six for Portal MX evaluation. Align to ground, then translate without scaling using torso cuts at 55% and 60% of stature. Measure height from crown to base and waist at 61% of stature. In the upper third of the right arm, choose the most proximal stable section. The offset check adds about 5.50 cm to the scan arm input using a development estimate. For the common-site pilot, move from an elbow constriction towards the shoulder by 2.75% of stature, then cut perpendicular to the arm axis.

**Distance.** Within person use the first K retained candidates per method, with K the smallest count across compared conditions. For each sampled point find the closest valid triangle over the destination surface. Average the two directional means, sampling by area in each direction (16,384 points for whole surfaces, 4,096 for scan patches). Average candidates within person before averaging people. Only the closest-candidate score selects against the reference. See [Archived T7](../tables/Table_07.csv).
