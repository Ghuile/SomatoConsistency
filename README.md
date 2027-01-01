# SomatoConsistency

**How much can a body-fat estimate change when several 3D body shapes fit the same measurements?**

**[Vasileios Nikolaou](https://orcid.org/0009-0004-9436-2789)**, **[Daqing Chen](https://orcid.org/0000-0003-0030-1199)**, **[Perry Xiao](https://orcid.org/0000-0002-9036-3061)**

London South Bank University · [Corresponding author](mailto:nikolaov@lsbu.ac.uk)

[Revised results](revised/docs/results.md) · [Figures and tables](revised/docs/displays.md) · [Reproduce the analysis](#quick-start) · [Cite the software and study](#cite-the-study)

![Across 294 people, the mean prediction range fell from 4.106 percentage points with augmentation to 1.928 with consistency training, a 53.0% reduction.](docs/prediction-range.svg)

For each person, we took the highest and lowest predictions across compatible shapes and measured the gap. Adding a consistency penalty cut the average gap by **53.0%**. On the original shapes for all 300 people, we found **no clear improvement in accuracy**. [See the measurements in Table 1](revised/print/Table_01.csv).

## Revised analysis · 1 January 2027

Averaging predictions across compatible reconstructions reduced mean absolute error by 0.266 percentage points for M1 and 0.067 for M2. The **paired difference in gains was −0.199 points** (M2 minus M1, exploratory 95% interval −0.242 to −0.158). Which method was more accurate after averaging remains uncertain.

[Worked calculation](revised/docs/interaction.md) · [Seed means](revised/data/seed_means.csv) · [Table 1](revised/print/Table_01.csv) · [Table 2](revised/print/Table_02.csv) · [Training protocol](revised/docs/training.md)

## Quick start

Use Python 3.12 in a clean checkout or a fresh extraction of the repository ZIP. Keep the hidden files. [Check the manifest](docs/reproducibility.md) before running code. From the repository root, these standard-library commands verify the package, show the paired calculation and locate its data.

~~~sh
python -B -S scripts/verify_package.py
python -B -S revised/scripts/score_interaction.py
python -B -S revised/scripts/result_index.py interaction
~~~

The first command checks both editions. It regenerates four revised displays and 16 earlier outputs and compares their bytes. The paired estimate uses the unrounded seed means. Recalculating its interval requires [separately authorised individual records](revised/docs/paired_inputs.md).

The [January reader](revised/README.md) contains 37 indexed results and instructions for checking the training objectives and Figure 2. The earlier [136-result index](docs/results.md), [supplement](docs/supplement.md) and [reproduction guide](docs/reproducibility.md) document the historical analysis. Use the files under `revised/` for the revised paper.

## About the study

Two people can have the same waist measurement and different shapes. Even for one person, a set of measurements can fit several synthetic bodies. We call a compatible starting shape and its alternatives a *family*.

Both models saw the same silhouettes. **M1** learned from the original shapes and their alternatives. **M2** also learned to keep predictions close within each family. Of 300 people, 294 had a compatible family and 283 had all four alternatives.

<img src="revised/print/routes.svg" width="720" alt="Figure 1. The numerical model uses four recorded inputs directly. The visual model uses silhouettes rendered from synthetic shapes and recorded sex. Both use DXA body-fat measurements as targets.">

*Figure 1.* Only the initial visual study froze predictions before linking them to test DXA measurements. The matched comparisons and omission analyses reused the same 300 people retrospectively. [Study design and protocol](docs/protocol.md)

### Does a steadier estimate mean a more accurate one?

On the original shapes, mean absolute error (MAE) was 2.856 percentage points for M1 and 2.948 for M2. The estimated difference was +0.092, with a 95% interval from −0.013 to +0.197.

<img src="revised/print/scoring.svg" width="720" alt="Figure 3. Four differences in mean absolute error for M2 minus M1. Only the interval for scoring each family member first lies entirely below zero.">

*Figure 3.* Values to the left of zero favour M2. The bars show pointwise 95% bootstrap intervals. All changes are in body-fat percentage points.

- **Score each shape first.** Averaging those errors favoured M2 by 0.153 percentage points.
- **Average the predictions first.** Scoring that single estimate favoured M1 by 0.045 percentage points, with an interval spanning zero.

Overestimates and underestimates can cancel when you average predictions. The [paired calculation](revised/docs/interaction.md) compares gains using the same people and fitted models under both scoring rules. The earlier [supplement](docs/supplement.md) gives the component scores.

### What happens when one operation is left out of training?

For the 283 people with all four alternatives, training with consistency reduced the average shift for a withheld operation by 26.7% across ten seeds. The reduction was 43.7% for represented operations. The absolute reductions were 0.604 and 0.614 percentage points respectively. The extra shift associated with omission changed by +0.010 percentage points (95% interval −0.040 to +0.061). These comparisons used a single synthetic generator. They do not establish performance on real photographs.

[Table 2](revised/print/Table_02.csv) · [Results by operation](supplement/S2_omission.csv) · [Longer resampling checks](supplement/S3_resampling.csv)

## Find the files you need

| If you want to… | Start here |
|---|---|
| Check a number in the paper | [Table 1](revised/print/Table_01.csv), [Table 2](revised/print/Table_02.csv) or the [revised result index](revised/docs/results.md) |
| Open a diagram at full size | [Figure 1](revised/print/routes.svg) or [Figure 3](revised/print/scoring.svg). [Check Figure 2](revised/docs/figure2.md) in an authorised copy of the paper. |
| Compare the paper with the archived analyses | [Display map](docs/display_map.tsv), [archived tables](tables/) and [archived diagrams](figures/) |
| Run examples with artificial data | [Methods](methods/README.md), [geometry examples](docs/panel_metrics.md) and [optional dependencies](environment/README.md) |
| Understand the data and exclusions | [Survey eligibility](docs/eligibility.md), [input definitions](docs/inputs.md) and [access terms](LICENSE_STATUS.md) |
| Reanalyse authorised predictions | [Reanalysis guide](docs/reanalysis.md) and [reproduction instructions](docs/reproducibility.md) |

For the December Table 2, run `python -B -S scripts/find_result.py "print Table 2"`. The shorter query `"Table 2"` selects the archived ensemble comparison.

The standard offline check uses aggregate results. It does not retrain models or repeat the participant-level analysis. Individual records, scans, raw masks, model weights, the manuscript and its editable source are excluded. The companion grants no new redistribution licence.

## Cite the study

**Revised software and aggregate data**

Nikolaou, V., Chen, D., Xiao, P. SomatoConsistency: revised displays and paired scoring analysis. Research software and aggregate data, 1 January 2027. GitHub, Ghuile/SomatoConsistency, revised directory.

[Software BibTeX](revised/CITATION.bib) · [Software citation metadata](revised/CITATION.cff). Record the Git commit for the exact copy used.

**Original study**

Vasileios Nikolaou, Daqing Chen and Perry Xiao (2026). *SomatoConsistency: Reconstruction Sensitivity and Consistency Training in Synthetic Body-Fat Regression*. Unpublished manuscript.

For the original study, use **Cite this repository** on GitHub or download the [BibTeX entry](SomatoConsistency.bib). The [citation metadata](CITATION.cff) distinguishes the paper from the historical software baseline (v0.5.4). The methods snapshot is 0.4.1. To identify the files you used, record the commit and the SHA-256 of [MANIFEST.sha256](MANIFEST.sha256). [Version details](provenance/revision.json)

For access questions, [email Vasileios Nikolaou](mailto:nikolaov@lsbu.ac.uk). For help reproducing a result, include the command, Python version, operating system and result ID. Use an artificial example and keep personal data, credentials and restricted files out of reports.

OpenAI Codex assisted with code, verification, plotting and documentation. Earlier tool-version records are incomplete.
