# SomatoConsistency: revised displays and paired scoring analysis

**Vasileios Nikolaou, Daqing Chen and Perry Xiao**  
London South Bank University · 1 January 2027

[Repository home](../README.md) · [Study supplement](../docs/supplement.md)

[Result index](docs/results.md) · [Paired scoring calculation](docs/interaction.md) · [Table 1](print/Table_01.csv) · [Table 2](print/Table_02.csv) · [Figure 1](print/routes.svg) · [Figure 2 check](docs/figure2.md) · [Figure 3](print/scoring.svg)

This software accompanies *SomatoConsistency: Reconstruction Sensitivity and Consistency Training in Synthetic Body-Fat Regression*. It rebuilds the revised displays from the study design and aggregate results. It also calculates how the training comparison changes when predictions are averaged before scoring.

On the same 294 families, consistency training reduced mean member absolute error by 0.153 percentage points. Scoring the family mean gave an estimated increase of 0.045 points, with an interval spanning zero. The [paired difference in averaging gains](docs/interaction.md) was **−0.199 percentage points**. The three seed means recover this estimate. The stored 95% interval of −0.242 to −0.158 comes from 5,000 crossed draws on individual records.

## Cite this companion

> Nikolaou, V., Chen, D., Xiao, P. SomatoConsistency: revised displays and paired scoring analysis. Research software and aggregate data, 1 January 2027. GitHub, Ghuile/SomatoConsistency, revised directory.

[Citation File Format](CITATION.cff) · [BibTeX](CITATION.bib) · [Terms and attribution](LICENSE_STATUS.md)

For a specific finding, append its key from the [37-result index](docs/results.md), for example `interaction` for Table 1, CSV line 7. On GitHub, press `y` on this page to get a permanent link to the current commit. Record the commit and link alongside the citation. Record the SHA-256 of [MANIFEST.sha256](MANIFEST.sha256) to distinguish exact copies.

## Reproduce the main results offline

Download the repository ZIP and extract it to an empty folder, or use a clean checkout. Start in the repository root. Use Python 3.12 with assertions enabled. The following commands use only the standard library. The first command changes to the directory containing this README. Stay in that directory for the remaining examples. Compare the manifest digest with a trusted copy before running the reader. Keep inputs, environments and output folders outside the repository.

~~~sh
cd revised
python -B -I -S -c "from pathlib import Path; from hashlib import sha256; print(sha256(Path('MANIFEST.sha256').read_bytes()).hexdigest())"
python -B -S scripts/verify_package.py --output ../../reader-output
python -B -S scripts/score_interaction.py
python -B -S scripts/result_index.py interaction
~~~

Choose a new output folder. Omit `--output ../../reader-output` to verify in memory. The verifier checks the inventory, aggregate arithmetic and worked reports. It regenerates two CSV tables and two SVG diagrams, checks the figure chronology and plotted intervals, and prints **PASS** after matching all four files byte for byte. The SVGs specify Arial. Their appearance can vary with local fonts.

The scoring script derives the per-seed differences from [seed means](data/seed_means.csv) before checking the [stored result](data/interaction.csv). The [worked report](docs/interaction.md) shows every step. The result lookup accepts any key from [endpoints.csv](docs/endpoints.csv). Omit the key to print the full index.

## Explore the methods

| Task | Where to start |
|---|---|
| Read the scoring rules and denominators | [Scoring and uncertainty](docs/protocol.md), [study design](docs/design.md) and [sample summaries](data/samples.csv) |
| Inspect table rows and plot coordinates | [Display guide](docs/displays.md), [table code](scripts/reproduce_tables.py) and [figure code](scripts/print_displays.py) |
| Compare the objectives on synthetic examples | [Training protocol](docs/training.md) and [objective check](methods/check_objectives.py) |
| Check Figure 2 in an authorised copy of the paper | [Illustration provenance](docs/figure2.md) and [image checker](methods/check_figure2.py) |
| Recalculate the paired interval using separate authorised inputs | [Input requirements](docs/paired_inputs.md), [input checker](methods/check_predictions.py) and [paired estimator](methods/interaction.py) |

Two standard-library demonstrations use invented values. Neither changes the study files.

~~~sh
python -B -S scripts/score_interaction.py --demo
python -B -S methods/check_objectives.py
~~~

For the optional [paired sampling tests](methods/test_interaction.py), use Python 3.12 with NumPy 2.3.5.

~~~sh
python -B methods/test_interaction.py
~~~

Checking the completed Figure 2 requires an authorised external document. Recalculating the study interval requires individual predictions, targets and saved resampling order. The two linked guides give the commands and dependencies. This package contains no individual records, manuscript, separate Figure 2 image, masks, meshes or trained models. It does not run model training.

## Earlier material

The [December snapshot at f4c0017](https://github.com/Ghuile/SomatoConsistency/tree/f4c001720f7b470fc0eb4df82a4341af3eaf1d5b), checked on 1 January 2027, preserves the earlier reader, numbering and displays. The [historical comparison guide](docs/displays.md) links the archived tables and range summaries. The citation above identifies the software and aggregate data in this directory.

OpenAI Codex assisted with code, plotting, verification and documentation.
