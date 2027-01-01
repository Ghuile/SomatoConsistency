# Reproduce and check the results

> **January revision.** The [revised reader](../revised/README.md) contains the updated displays and [paired scoring analysis](../revised/docs/interaction.md). This page documents the earlier companion.

[Companion](../README.md) · [Environments](../environment/README.md) · [Data dictionary](inputs.md) · [Supplement](supplement.md)

## 1. Rebuild the 16 earlier files

The root verifier also runs the revised checks in memory. Use the [revised commands](../revised/README.md) to save the four new display files separately.

Before running any scripts, compare the SHA-256 of `MANIFEST.sha256` with a value obtained independently from the authors or a trusted record. For example, from the folder containing the manifest run

```sh
python -B -I -S -c "import hashlib, pathlib; print(hashlib.sha256(pathlib.Path('MANIFEST.sha256').read_bytes()).hexdigest())"
```

The manifest lists every distributed file except itself. A matching local inventory checks file integrity. Establishing the origin of the copy requires a trusted reference. Repackaging can change the ZIP checksum even when the files match.

Use **Python 3.12** in the folder containing `MANIFEST.sha256`. Choose one command below. Both use only the standard library and work offline. Keep all files, including hidden ones, with their original names and line endings.

**Git clone** · In a clean checkout, the verifier permits Git’s own `.git` entry at the root.

```sh
python -B -S scripts/verify_package.py --output ../reader-output
```

**Downloaded ZIP** · Extract to a new folder. Strict mode also rejects Git metadata.

```sh
python -B -S scripts/verify_package.py --strict --output ../reader-output
```

The command rebuilds 16 files and compares their bytes with the saved copies. The sibling folder `reader-output` must be new. Omit `--output ../reader-output` to run in temporary space instead.

Use normal Python with assertions enabled. The `-B` flag prevents bytecode caches. Keep environments, local data and outputs outside the checkout. If verification reports an unexpected file, start with a clean checkout or extraction. Do not regenerate the checksums to silence a warning.

| Output | Contents | Reference |
|---|---|---|
| `print/` | Two current tables, 11 body rows, plus route and scoring SVGs | [Current files](../print/) | 
| `tables/` | Seven archived CSVs, 40 body rows | [Tables 1–7](../tables/) |
| `figures/` | Archived design and waist response, both SVG | [Figures 1 and 3](../figures/) |
| `supplement/` | Two aggregation rows, five omission rows and twelve interval rows | [S1–S3](../supplement/) |

The verifier checks file contents against the [manifest](../MANIFEST.sha256), tests the protocol and [input fingerprints](../provenance/inputs.json), regenerates the outputs and compares the bytes. The manifest excludes itself. A trusted archive digest or Git commit is needed to authenticate a copy. [Provenance metadata](../provenance/revision.json) separates the current display scope from the archived references and software baseline. Figure 3 uses estimates and pointwise limits stored to three decimals. Its SVG matches the print source exactly. Historical Figure 3 depicted waist responses and used rounded data. Neither the current diagnostic image nor historical Figure 4 is included. The [display map](display_map.tsv) identifies each destination.

Use the full command above for current displays. To generate archived sets or the supplement separately, choose a new path for each command.

```sh
python -B -S scripts/reproduce_tables.py --output ../tables-check
python -B -S scripts/reproduce_figures.py --output ../figures-check
python -B -S scripts/supplement.py --output ../supplement-check
```

These commands use existing summaries. For example, S3 retrieves previously calculated interval endpoints. It performs no bootstrap resampling.

### Trace a claim

The [result index](results.md) links to the local evidence. The same records are searchable offline. The first example shows why the main range analysis includes 294 people. The second locates the pooled omission result. The last exports all ten records for archived Table 5 to the terminal.

```sh
python -B -S scripts/find_result.py T1-01
python -B -S scripts/find_result.py T5-07
python -B -S scripts/find_result.py "print Table 2"
python -B -S scripts/find_result.py "Table 5" --json
```

With no query, `--json` returns all 136 entries. Each record joins the score definition, unit, population, exclusions, aggregation order, uncertainty protocol and source paths. To regenerate the linked index, run `python -B -S scripts/find_result.py --build-index ../index-check`. The main verifier checks this page against the machine-readable map.

## 2. Verify the public survey inputs

Obtain the 16 [NCHS files](eligibility.md) directly from the provider, then put them in a folder called `nhanes` alongside the checkout. The first command compares their bytes with the [SHA-256 fingerprints](../provenance/survey.json) using Python 3.12. It accepts catalogue filenames and the year-prefixed demographic filenames. If the provider has updated a file, check the release before interpreting any discrepancy.

```sh
python -B -S scripts/check_survey.py --raw ../nhanes
```

For the second command, use the separate [ReadStat environment](../environment/cohort.txt).

```sh
python -B methods/eligibility.py --raw ../nhanes --check --output ../reader-output/eligibility.csv
```

The result should match the [cycle counts](../results/aggregate/eligibility.csv) exactly. Of 39,156 records, 9,953 qualified. The historical exclusions and memberships required to reproduce the final split are separate.

## 3. Test the methods without study records

Follow the [environment instructions](../environment/README.md) for NumPy. Then run the following.

```sh
python -B methods/test_paired.py
python -B methods/test_reanalyse.py
python -B methods/test_panel_metrics.py
python -B methods/worked_example.py
python -B methods/panel_metrics.py
python -B methods/reanalyse.py demo
```

The [worked example](../methods/README.md) shows how changing the order of averaging and scoring changes the ranking. The [panel example](panel_metrics.md) uses invented masks and triangles. The four-person [reanalysis demo](reanalysis.md) writes 51 rows to the terminal. Follow that guide to generate toy CSVs and rerun both modes through the file reader. These outputs deliberately differ from the study.

The [loss and gradient test](../methods/check_loss.py) needs the separate CPU environment. The [eligibility tests](eligibility.md) run on artificial rows with standard Python. A check of the actual survey counts needs local XPT files and the indicated ReadStat environment.

```sh
python -B methods/check_loss.py
python -B methods/test_eligibility.py
```

## 4. Compare estimates from authorised predictions

This step requires the [study input schema](reanalysis.md) and the original eligible people and paired predictions. Preserve the ordering described there. Keep inputs and output files in an appropriately protected location. The examples below assume a sibling folder called `study-inputs`. Select unused filenames. Shell redirection can replace existing files. Use UTF-8 output, for example `| Set-Content -Encoding utf8 ../matched-results.csv` in Windows PowerShell.

```sh
python -B methods/reanalyse.py matched ../study-inputs --direct > ../matched-results.csv
python -B -S scripts/compare_estimates.py matched ../matched-results.csv --control --direct
python -B methods/reanalyse.py omission ../study-inputs --extend > ../omission-results.csv
python -B -S scripts/compare_estimates.py omission ../omission-results.csv --extended
```

- Matched mode checks 13 reference contrasts. The `--control` switch requires two more from the optional M0 column. The `--direct` switch requires three fixed numerical comparisons and the corresponding analysis option.
- Omission mode checks 33 reference contrasts. The optional `--extend` analysis repeats the 5,000-draw protocol through 500,000 draws. Use `--extended` on the comparator to check eight additional interval rows. Omit both switches for the shorter run.
- With all options, the comparator checks all 59 analysis rows at reader precision. It checks the two near-zero lower-limit signs, counts, comparator, fit count and stream. The [additional group contrasts](../results/aggregate/other_contrasts.csv) complete the references for three fixed-ensemble effects and eight omission estimates. The checks compare effects and interval limits. Method means and the identities of individual records are outside this comparison. Passing this check cannot establish that an external dataset is the original one.

For each result, consult the [endpoint map](endpoints.json) and [access boundaries](inputs.md). Training, reconstruction and historical individual-level verification require additional authorised assets.
