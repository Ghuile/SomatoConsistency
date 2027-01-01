# Samples, fitting and sensitivity checks

[Reader guide](../README.md) · [Sample summaries](../data/samples.csv) · [Design counts](../data/design.csv) · [Diagnostic contrasts](../data/diagnostics.csv)

## Who contributed to each comparison?

The [2017 survey manual](https://wwwn.cdc.gov/nchs/data/nhanes/public/2017/manuals/2017_Anthropometry_Procedures_Manual.pdf) defines the waist just above the right iliac crest at the midaxillary line and the arm measurement at the right upper-arm midpoint. The fitting procedure approximated the waist by a horizontal plane through the first spine joint. This difference matters when interpreting waist edits.

Of 3,419 age-eligible adults in the 2017–18 survey, 1,169 lacked a dual-energy X-ray absorptiometry (DXA) target, including 514 with completed scans. Among adults with recorded body mass index (BMI), median BMI was 30.4 kg/m² without a target (972/1,169) and 28.0 with a target (2,240/2,250). The comparison precedes tissue and measurement exclusions and cannot identify the missingness mechanism. Tissue criteria excluded 277 of 2,250, and the remaining anthropometric criteria excluded 41. Removing two previous evaluation samples of 300 from 1,932 left 1,332 available for selection. Earlier numerical predictions already covered all 1,932. The remaining 1,032 after selection cannot be assumed untouched.

The initial visual study froze predictions before linkage to test DXA. Both later studies reused the selected 300 after outcomes had been examined. The unweighted medians below describe the study samples. The two validation sets differ. The visual validation set belongs to the refit pool. The numerical validation set comes from 2015–16.

| Group | n | Recorded female | Age (years) | Height (cm) | Weight (kg) | BMI (kg/m²) | Waist (cm) | Arm (cm) | DXA (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Development | 1,000 | 483 | 39 | 168.50 | 78.20 | 27.2 | 94.65 | 33.00 | 32.30 |
| Visual validation | 200 | 97 | 38 | 168.75 | 78.80 | 27.5 | 95.35 | 32.95 | 32.10 |
| Numerical validation | 200 | 99 | 37.5 | 166.60 | 78.60 | 27.7 | 96.00 | 32.90 | 32.30 |
| Evaluation | 300 | 151 | 39 | 165.00 | 74.75 | 27.3 | 94.15 | 32.30 | 32.45 |
| Families | 294 | 146 | 39 | 165.15 | 74.60 | 27.2 | 93.70 | 32.25 | 32.25 |
| Complete | 283 | 139 | 39 | 165.10 | 73.80 | 27.1 | 93.30 | 32.10 | 32.20 |

All eight grade C originals remained in original-fit error. Measurement repairs supplied two compatible anchors. Six people lacked a family. Of 1,200 operation slots, 1,161 yielded alternatives. The 24 slots recorded as optimisation failures lacked an anchor. Another 12 duplicated earlier fits and three failed the descriptor criterion. Family sizes 2, 3, 4 and 5 occurred for 1, 2, 8 and 283 people. Among the 17 without complete operation coverage, median BMI was 41.0 kg/m².

## What changed during fitting?

M0 repeats originals to match the number of input slots. M1 uses the available reconstructions and M2 adds a penalty for disagreement. Initial weights, optimiser and participant order were paired within seed. M1 and M2 had the same ordered inputs. Each refit completed 704 updates and skipped none. The 800-person inner training schedule would give 550 batches at pass 22. The 1,000-person refit supplied 2,545 inputs per pass in 31 batches of 32 people and a final batch of eight. The numerical predictor used 900 people for parameter updates and reserved 100 for early stopping, with a separate validation set of 200.

At seed 1729, validation mean absolute error (MAE) favoured M1 at pass 16 (2.734 against 2.916 percentage points, pp) and M2 at pass 22 (2.987 against 2.719 pp). For weights 0.1, 0.5 and 1 the respective minima were 2.75073, 2.72724 and 2.71882 pp. The corresponding ranges across 98 validation families were 3.543, 2.767 and 2.295 pp at passes 17, 22 and 22. Only the upper boundary qualified. The M0 minimum of 2.71937 pp occurred at the 30-pass cap. A 0.00055 pp margin cannot establish convergence or an optimal weight. The matched comparison conditions on M2’s selected duration.

The supervised term averages smooth L1 within each person and then over people. For standardised residual u the loss is u²/2 below unit magnitude and |u| − 1/2 otherwise. Incompatible originals still receive supervision. The penalty averages population variances over people with at least two compatible members. In training, 389 people had such families and the other 611 supplied one supervised input each. The penalty was active in 2,111 of 2,112 M2 batches and zero for an empty eligible set. Relative to dividing by everyone, the weight changes with batch membership. The historical alternative changed eligibility and numerical precision too.

## What defines an alternative?

Searches increased four descriptors in order. Breadth means the 95th minus fifth percentile of transverse vertex coordinates.

1. Abdominal projection uses the 95th percentile of abdominal z minus root z.
2. Torso taper uses torso breadth minus hip breadth.
3. Gluteal projection uses root z minus the fifth percentile of hip z.
4. Upper/lower distribution uses torso breadth minus lower-limb breadth.

The original mesh fixes the regions. The body excludes the head and hand/wrist neighbourhoods. The abdomen intersects the torso proxy with relative heights [0.50, 0.65). The hip band [0.40, 0.50) excludes the upper-arm proxy. The lower limbs are below 0.40. Permitted measurement faces define torso and upper-arm proxies. These regions are engineering approximations.

A shared limit of 800 evaluations or 300 seconds and the order of searches affect availability. Predecessors include the original, any repaired anchor and retained alternatives. Centring uses the body mask and scale separation divides centred vertices by each fit’s external scale. The minimum whole-body root mean square (RMS) displacement is 3 mm in both representations. A region with at least 500 vertices and 2% of body area must reach area-weighted RMS of 5 mm in physical and scale-separated coordinates. The weighted physical 95th percentile must reach 10 mm and at least 25% of the area must move 5 mm or more. Native checks also require suitable contours and geometry, descriptor gain of at least 1 mm and anchor dimensions matched within 0.03 cm.

The fixed view spans 2.4 m. Box averaging and thresholding at 128 convert 1,024 to 512 to 224 pixels. The frontal network divides by 255. Nominal spacing is 10.7 mm per pixel. An internal crossing can leave the projected outline unchanged. A changed outline need not change the prediction. Display crops cannot establish raw input differences.

## Crossing reduction and waist edits

The regional screen found crossings in 299 originals. Of 181 families with complete geometry status, one was already clean. The other 180 contributed the same 898 members before and after reduction. Coverage by BMI band was 89/100 below 25, 76/100 from 25 to below 30 and 15/100 at or above 30 kg/m². Only 1/49 at or above 35 qualified. The M2 minus M1 range contrast moved from −2.197 to −2.219 pp and M1 minus M0 from −4.352 to −3.912 pp. A whole-mesh screen found new crossing pairs elsewhere in three of 12 screened reductions. Both shape and masks can change during reduction. Counts come from scripted checks.

The waist check used 24 omission fits across the first three seeds, four operations and two methods. Of 294 attempted pairs, 289 met geometry and visibility criteria, 282 also had complete operation coverage, and 65 had no increase in regional crossing counts. In the latter group, 61 and 59 acquired new crossing pairs under the minus and plus edits respectively. Achieved spans ranged from 1.99164 to 2.01157 cm, with median 1.99992. Divide prediction change by achieved span and take absolute values before averaging for the absolute slope. Signed slopes were negative in 559/3,384 M1 cells and 240/3,384 M2 cells. Cells share fits and people. Median operation and waist movements were 197 and 26 pixels and 9.20 and 1.76 mm RMS. Only 2/1,128 operation comparisons agreed within a factor of two on both measures. These edits had no DXA targets and cannot establish physiological selectivity or calibration.

