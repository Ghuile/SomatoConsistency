# Reproduce the NHANES eligibility counts

This [offline reader](../methods/eligibility.py) applies the SomatoConsistency eligibility rules to four survey cycles. It produces [one row per cycle](../results/aggregate/eligibility.csv). The source population totals 39,156 people, of whom 9,953 qualified. The counts are unweighted, with no imputation. The reader stops before [sample selection and reconstruction](protocol.md).

## Local inputs

Use the original public-use SAS transport files from the US National Center for Health Statistics [NHANES catalogue](https://wwwn.cdc.gov/nchs/nhanes/). Choose the two-year releases under Demographics and Examination. Place these 16 files together in one local folder outside the repository. Keep the original bytes.

| Cycle | Demographics | Body measures | Whole-body DXA | Linkage only |
|---|---|---|---|---|
| 2011–12 | DEMO_G.xpt | BMX_G.xpt | DXX_G.xpt | DXXAG_G.xpt |
| 2013–14 | DEMO_H.xpt | BMX_H.xpt | DXX_H.xpt | DXXAG_H.xpt |
| 2015–16 | DEMO_I.xpt | BMX_I.xpt | DXX_I.xpt | DXXAG_I.xpt |
| 2017–18 | DEMO_J.xpt | BMX_J.xpt | DXX_J.xpt | DXXAG_J.xpt |

File matching ignores case. For DEMO the reader also recognises a cycle prefix such as `2011-2012_DEMO_G.xpt`. Supply exactly one copy of each file.

## Run from the repository root

The [artificial tests](../methods/test_eligibility.py) need only Python. The survey reader uses [these dependencies](../environment/cohort.txt), tested with CPython 3.11.17. Install them in a separate environment. For offline installation, point `--find-links` at a local folder containing the matching wheels.

~~~sh
python -B methods/test_eligibility.py
python -m pip install --no-index --find-links ../wheels -r environment/cohort.txt
python -B methods/eligibility.py --raw ../nhanes --check --output ../reader-output/eligibility.csv
~~~

Replace `../nhanes` with the input folder. The reader uses ReadStat through pyreadstat to distinguish numeric zero from missing values in XPT files. It reads local files only. It never writes linked records. Without `--output`, it prints the CSV. A file destination must be new and outside both the input folder and the checkout.

`--check` compares the calculated rows with the reference before writing. A mismatch stops the command. Check the release and file names first. Omit `--check` to inspect the independently calculated counts. Matching counts alone cannot establish identical source files or membership.

## How to read the columns

DEMO defines the denominator. The reader verifies cycle codes, unique linkage keys within each file and membership of component records in DEMO. DXXAG contributes no eligibility condition. Each exclusion counts the first failed stage.

1. **Age.** Keep `RIDAGEYR` from 20 through 59.
2. **Target.** Among those passing age, require total body fat percentage `DXDTOPF` from 0 through 100, inclusive.
3. **Scan.** Require `DXAEXSTS` = 1 and each tissue flag equal to zero, including `DXAHETV`, `DXALATV`, `DXALLTV`, `DXARATV`, `DXARLTV` and `DXATRTV`. Missing flags fail. See the [whole-body DXA codebook](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DXX_J.htm).
4. **Anthropometry.** Require `BMDSTATS` = 1 and finite, positive values for `BMXHT`, `BMXWT`, `BMXWAIST`, `BMXARMC`, `BMXARML` and `BMXLEG`. Where present, `BMIHT`, `BMIWT`, `BMIWAIST`, `BMIARMC`, `BMIARML` and `BMILEG` must be missing or zero. See the [body measures codebook](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/BMX_J.htm).

`common_anthropometry` counts everyone passing age and anthropometry regardless of DXA. It is a parallel count. `qualified` requires all four stages. The reader stops if a qualifying record has a recorded sex code outside 1 or 2 or if a qualified key recurs across cycles.

The survey inputs come from NCHS. This companion reader independently implements the historical study rules and checks against the archived cycle summaries. See the [software and study credits](../CITATION.cff).
