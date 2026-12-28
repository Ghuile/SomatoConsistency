# Reanalyse saved predictions

The [display map](display_map.tsv) links the archived tables and figures to their locations in the paper. External surface comparisons appear only in the archive.

The reader calculates paired changes and pointwise percentile intervals from scores. Run it locally with Python 3.10 or later and NumPy 1.22 or later. It has no network or model dependencies.

## Try the artificial data

From the repository root, run these commands.

```sh
python -B methods/reanalyse.py demo
python -B methods/test_reanalyse.py
```

The demo uses four invented records, including a repaired anchor, a partial family and a person without alternatives. The matched range falls from 6 to 3 percentage points. In the two complete families the omitted shift falls from 4.75 to 2.875 points. Both methods have 1 point of extra shift under omission. These numbers illustrate the calculation only.

To inspect every input and exercise the CSV reader, choose a new directory for the artificial files.

```sh
python -B methods/reanalyse.py example ../toy-inputs
python -B methods/reanalyse.py matched ../toy-inputs --direct
python -B methods/reanalyse.py omission ../toy-inputs
```

The example command refuses to replace a directory. The analysis commands write aggregate CSV to standard output. Use shell redirection to save it if needed. With the supplied artificial data the matched command with `--direct` returns 18 rows and omission returns 33. The tests check missing and duplicate records, unequal families, method reversal, fixed prediction averaging, crossed draws and CSV handling.

## Prepare authorised local inputs

Use deidentified data you are permitted to process. Keep the inputs and any sensitive outputs outside the repository. The study's record-level data are unavailable here. The reader does not select eligible records, identify the first qualifying alternative or verify the source of a prediction. Those decisions must already be recorded before conversion.

Use comma-separated UTF-8 files with one header line. Column order and row order are immaterial. Keep keys as strings without outer whitespace. Use finite decimal numbers in percentage points for predictions and targets. Use a single target between 0 and 100 per person. Only the explicitly optional entries may be empty.

### people.csv

```csv
person,target,anchor,abdominal_projection,torso_taper,gluteal_projection,upper_lower_distribution
```

One row per person, including everyone without a usable family. The unique `person` key links every file. The reserved candidate `original` is always scored for original accuracy. If the original is a qualified family anchor, enter `original` in `anchor`. If a repair replaced the anchor, enter a distinct candidate key there. The original then contributes only to original accuracy.

In each operation column enter the local candidate key of its first retained alternative or leave the field empty if unavailable. All retained candidate keys within a person must be distinct. If there are no alternatives, leave all four operation columns and `anchor` empty. An unavailable operation is never a zero change.

### matched.csv and optional direct.csv

```csv
person,seed,candidate,M1,M2
```

Provide one paired row for each person, each of the first three seeds and each distinct input comprising the original, any repaired anchor and all retained alternatives. M1 uses augmentation, M2 adds the agreement penalty. To include the repeated-original comparison, add an `M0` column on every row. Its entries are M0 predictions for the indicated evaluation inputs.

For `--direct`, supply `direct.csv` with these columns.

```csv
person,seed,prediction
```

Supply one numerical prediction per person and first-three seed. The predictor uses the recorded inputs shared across a person's family.

### omission.csv

```csv
person,seed,omitted,candidate,M1,M2
```

Provide the same input set for each of the ten seeds and **each of the four training folds**. The `omitted` field is the exact operation column name from `people.csv`. Include scores for every available candidate in each fold, even if its operation was withheld. People without families still require four original scores per method and seed. The program rejects an unknown key, duplicate, incomplete pair or absent required prediction.

### Ordering

The seed order is fixed. Use the first row below for matched fits, then both rows in sequence for omission.

```text
1729 2718 3141
4240682528 3528801933 2101532905 1443386875 3529192575 1095227767 386463878
```

The program sorts person keys lexically without numeric conversion. To reproduce a particular bootstrap stream after deidentification, preserve the original lexical order, for example with opaque, zero-padded ranks assigned before removing the original keys. A different order preserves point estimates but can change finite-sample bootstrap limits.

## Read the output

`reference_mean` and `comparison_mean` are unrounded levels. `effect` subtracts the reference from the comparison. The exception is `shift_reduction`, which reports 100 × (1 − mean M2 shift / mean M1 shift) in percent and leaves both level fields empty. It uses the ratio of group means within each resample. A zero reference shift makes the ratio undefined and stops the calculation. Error and shift units are percentage points (pp), squared loss and variance use pp². `people` counts distinct people contributing to the row. `fits` counts paired seeds, including the constituent fits of fixed ensembles.

| Reader selection | Quantity |
|---|---|
| `matched`, M1 to M2 | Table 1. Original MAE over all people and again among families, plus six family outcomes. |
| `matched`, M0 to M1 | Change in original MAE over all people and range over families if M0 is provided. |
| `fixed` | Average the three predictions for each input before calculating losses or ranges. The optional direct contrast uses the direct ensemble as reference. |
| `first3`, `added7`, `all10` | Archived T5 and supporting contrasts. Use `complete` for people with four alternatives, `all` for original accuracy on everyone and `available` for shifts over people with any alternatives. |
| `sensitivity` | Optional longer resampling runs on the pooled original MAEs, complete-panel omitted shift and percentage reduction. |

Family metrics give each person one vote. `range` is maximum minus minimum. `member_mae` averages absolute errors across a person's family. `centre_mae` takes the absolute error of the mean prediction. For squared loss, `member_mse` equals `centre_mse` plus population `variance` within the family. The non-fixed analyses average the resulting scores across paired fits.

An operation's shift is the absolute prediction difference between the anchor and the retained alternative. `omitted_shift` uses the fold that excluded that operation. `represented_shift` averages its shifts over the other three folds. `extra_shift` subtracts that represented value from the omitted value separately for each method. Its `effect` is the difference between methods in the extra shift. The operation-specific rows replace the suffix `shift` with an operation name. Complete-panel estimates average four operations per person and seed. Available-panel estimates average observed operations within each person and seed. Original omission MAE averages the four original-fit losses even for people without a family.

## Resampling

The default is 5,000 paired draws. Use `--draws 100` for a short software check. Each analysis restarts NumPy PCG64 for its roster, samples people with replacement, then samples the paired seeds with replacement. The Cartesian product retains repeats, with operations and family membership fixed. Fixed ensembles resample people alone. The output records the stream seed and draw count. The 95% limits are linear 2.5th and 97.5th percentiles of paired effects. These are unadjusted pointwise intervals conditional on the selected sample and design.

| Stream | Use |
|---|---|
| 2026110111 | Matched individual fits and the fixed direct comparison on all originals |
| 2026121201 | Omission analyses and fixed direct comparisons among families |
| 2026121203 | Fixed M2 minus M1 |

For the optional retrospective continuation, use the standard draw count and add `--extend`.

```sh
python -B methods/reanalyse.py omission ../toy-inputs --extend
```

The pooled stream repeats from the same seed to 500,000 draws. The first 50,000 form the shorter sensitivity run. The program retains endpoint draws for quantiles and processes index arrays in bounded chunks. More draws reduce Monte Carlo noise. They add no participants or independent fits. Keep the default estimates distinct from the sensitivity rows. The reader cannot establish that substituted records match an external archive.
