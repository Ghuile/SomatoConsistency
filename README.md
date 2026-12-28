# SomatoConsistency

**How much can a body-fat estimate change when several 3D body shapes fit the same measurements?**

**[Vasileios Nikolaou](https://orcid.org/0009-0004-9436-2789)**, **[Daqing Chen](https://orcid.org/0000-0003-0030-1199)**, **[Perry Xiao](https://orcid.org/0000-0002-9036-3061)**

London South Bank University · [Corresponding author](mailto:nikolaov@lsbu.ac.uk)

[Read the supplement](docs/supplement.md) · [Find a result](docs/results.md) · [Rebuild the figures and tables](#quick-start) · [Cite the study](#cite-the-study)

![Across 294 people, the mean prediction range fell from 4.106 percentage points with augmentation to 1.928 with consistency training, a 53.0% reduction.](docs/prediction-range.svg)

For each person, we took the highest and lowest predictions across compatible shapes and measured the gap. Adding a consistency penalty cut the average gap by **53.0%**. On the original shapes for all 300 people, we found **no clear improvement in accuracy**. [See the measurements in Table 1](print/Table_01.csv).

## Quick start

**Just reading?** [Start with a worked example](methods/README.md) or [browse the 136 results](docs/results.md). You can follow each estimate back to its definition and source without installing anything.

**To check the results on your computer**, you need Python 3.12. The check runs offline with the standard library and the saved summaries. You do not need a GPU, model weights or participant records.

1. Choose **Code → Download ZIP** and extract the folder, or clone this repository. Keep the hidden files.
2. Open a terminal in the folder containing `MANIFEST.sha256` and `README.md`. [Check the manifest](docs/reproducibility.md) against a trusted copy before running code.
3. Run this command from that folder.

```sh
python -B -S scripts/verify_package.py
```

Look for **PASS**. The command rebuilds 16 files in a temporary folder and compares each one byte for byte with the saved version. To keep the outputs, add `--output ../reader-output` and choose a folder that does not yet exist. For an extracted ZIP, you can also add `--strict`.

**Try one result.** This command shows where the range in the chart comes from, who was included and how the interval was calculated.

```sh
python -B -S scripts/find_result.py T1-01
```

## About the study

Two people can have the same waist measurement and different shapes. Even for one person, a set of measurements can fit several synthetic bodies. We call a compatible starting shape and its alternatives a *family*.

Both models saw the same silhouettes. **M1** learned from the original shapes and their alternatives. **M2** also learned to keep predictions close within each family. Of 300 people, 294 had a compatible family and 283 had all four alternatives.

<img src="print/routes.svg" width="720" alt="Figure 1. The numerical model uses four recorded inputs directly. The visual model uses silhouettes rendered from synthetic shapes and recorded sex. Both use DXA body-fat measurements as targets.">

*Figure 1.* Only the initial visual study froze predictions before linking them to test DXA measurements. The matched comparisons and omission analyses reused the same 300 people retrospectively. [Study design and protocol](docs/protocol.md)

### Does a steadier estimate mean a more accurate one?

On the original shapes, mean absolute error (MAE) was 2.856 percentage points for M1 and 2.948 for M2. The estimated difference was +0.092, with a 95% interval from −0.013 to +0.197.

<img src="print/scoring.svg" width="720" alt="Figure 3. Four differences in mean absolute error for M2 minus M1. Only the interval for scoring each family member first lies entirely below zero.">

*Figure 3.* Values to the left of zero favour M2. The bars show pointwise 95% bootstrap intervals. All changes are in body-fat percentage points.

- **Score each shape first.** Averaging those errors favoured M2 by 0.153 percentage points.
- **Average the predictions first.** Scoring that single estimate favoured M1 by 0.045 percentage points, with an interval spanning zero.

Overestimates and underestimates can cancel when you average predictions. The intervals above do not test the difference between the two scoring rules. [See the arithmetic](docs/supplement.md) · [Compare the averaging gains](supplement/S1_aggregation.csv)

### What happens when one operation is left out of training?

For the 283 people with all four alternatives, training with consistency reduced the average shift for a withheld operation by 26.7% across ten seeds. The reduction was similar when the operation was included. The extra shift associated with omission changed by +0.010 percentage points (95% interval −0.040 to +0.061). These comparisons used a single synthetic generator. They do not establish performance on real photographs.

[Table 2](print/Table_02.csv) · [Results by operation](supplement/S2_omission.csv) · [Longer resampling checks](supplement/S3_resampling.csv)

## Find the files you need

| If you want to… | Start here |
|---|---|
| Check a number in the paper | [Table 1](print/Table_01.csv), [Table 2](print/Table_02.csv) or the [result index](docs/results.md) |
| Open a diagram at full size | [Figure 1](print/routes.svg) or [Figure 3](print/scoring.svg). The diagnostic images in Figure 2 are excluded. |
| Compare the paper with the archived analyses | [Display map](docs/display_map.tsv), [archived tables](tables/) and [archived diagrams](figures/) |
| Run examples with artificial data | [Methods](methods/README.md), [geometry examples](docs/panel_metrics.md) and [optional dependencies](environment/README.md) |
| Understand the data and exclusions | [Survey eligibility](docs/eligibility.md), [input definitions](docs/inputs.md) and [access terms](LICENSE_STATUS.md) |
| Reanalyse authorised predictions | [Reanalysis guide](docs/reanalysis.md) and [reproduction instructions](docs/reproducibility.md) |

For the paper’s Table 2, run `python -B -S scripts/find_result.py "print Table 2"`. The shorter query `"Table 2"` selects the archived ensemble comparison.

The offline check uses aggregate results. It does not retrain models or repeat the participant-level analysis. Individual records, scans, raw masks, model weights, the manuscript and its editable source are excluded. The companion grants no new redistribution licence.

## Cite the study

Vasileios Nikolaou, Daqing Chen and Perry Xiao (2026). *SomatoConsistency: Reconstruction Sensitivity and Consistency Training in Synthetic Body-Fat Regression*. Unpublished manuscript.

Use **Cite this repository** on GitHub or download the [BibTeX entry](SomatoConsistency.bib). The [citation metadata](CITATION.cff) distinguishes the paper from the historical software baseline (v0.5.4). The methods snapshot is 0.4.1. To identify the files you used, record the commit and the SHA-256 of [MANIFEST.sha256](MANIFEST.sha256). [Version details](provenance/revision.json)

For access questions, [email Vasileios Nikolaou](mailto:nikolaov@lsbu.ac.uk). For help reproducing a result, include the command, Python version, operating system and result ID. Use an artificial example and keep personal data, credentials and restricted files out of reports.

OpenAI Codex assisted with code, verification, plotting and documentation. Earlier tool-version records are incomplete.
