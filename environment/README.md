# Environments

[Companion](../README.md) · [Reproduction guide](../docs/reproducibility.md)

Use a fresh checkout or unpack outside any environment. The integrity checker treats new directories as changes. Run commands from the companion root with assertions enabled. Use Python 3.12 for the default build. The tests used 64-bit Python 3.12.14 on Windows.

| Task | Required software | Verification |
|---|---|---|
| Table, diagram and supplement build | Python standard library | `python -B -S scripts/verify_package.py` |
| Scoring, keyed CSV reanalysis, geometry examples | Python 3.12 and NumPy 2.3.5 | [NumPy requirements](requirements.txt) |
| Loss and gradient fixture | Python 3.11, PyTorch 2.8.0 CPU and NumPy 2.4.6 | [CPU requirements](cpu.txt) |
| Survey eligibility with local XPT files | Python 3.11 and pyreadstat 1.3.6 | [Requirements](cohort.txt) and [instructions](../docs/eligibility.md) |
| Historical study | Python 3.11.17, PyTorch 2.8.0 with CUDA 12.8 | [Recorded execution settings](../configs/SC-DIRECTION-REPLICATION-01-v1.json) |

## Optional NumPy setup

Start with Python 3.12, then use the new environment's Python for all NumPy commands. Package installation needs a suitable package index or local wheels. Computation itself works offline.

```sh
python -m venv ../sc-numpy
```

On Windows PowerShell run the commands below.

```powershell
..\sc-numpy\Scripts\python.exe -m pip install -r environment/requirements.txt
..\sc-numpy\Scripts\python.exe -B methods/test_reanalyse.py
```

On Linux or macOS use the equivalent paths below.

```sh
../sc-numpy/bin/python -m pip install -r environment/requirements.txt
../sc-numpy/bin/python -B methods/test_reanalyse.py
```

## Optional loss fixture

Start with a separate, compatible Python 3.11 environment. From that environment run the following.

```sh
python -m pip install -r environment/cpu.txt
python -B methods/check_loss.py
```

The reference fixture used Python 3.11.17 and torch 2.8.0+cpu. The tensor operations run on CPU. Use an existing compatible installation where the pinned wheels are unavailable. The optional historical DeiT constructor requires Transformers 4.57.1 and locally authorised model files. It is never called by the reader checks.

These are the direct dependencies used for the tested tasks. The study's execution environment, data access, GPU state, initialisations and training assets are separate. No automatic installation or model download occurs in the scripts.
