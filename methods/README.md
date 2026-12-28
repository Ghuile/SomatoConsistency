# Model and statistical methods

[model.py](model.py) contains the study regressor and the training losses. The matched frontal CNN takes a 224 × 224 silhouette and one recorded-sex scalar. The [training protocol](../configs/SC-DIRECTION-TRANSFER-01-v1.json) records the preprocessing, schedule and paired design. The [ten-seed design](../configs/SC-DIRECTION-REPLICATION-01-v1.json) extends the same four omissions. [Study settings](../configs/SC-SELECTIVITY-01-v1.json) document the separate waist experiment.

## Consistency loss

The supervised term averages regression losses within each person before averaging across people. The penalty uses the population variance of predictions in each family with at least two qualified members. An original outside its qualified family still contributes to the supervised term. The microbatch calculation preserves both full-batch denominators.

Run the deterministic CPU check from the repository root with PyTorch installed. It checks hand-calculated loss values, gradients, batch splitting and a batch with no eligible families. No model assets are needed.

```sh
python -B methods/check_loss.py
```

The CPU check used Python 3.11.17, NumPy 2.4.6 and PyTorch 2.8.0+cpu. It uses only tensor arithmetic. Training used PyTorch 2.8.0 with CUDA 12.8 and Python 3.11.17. The optional DeiT constructor needs Transformers 4.57.1 and a separately obtained matching pretrained model. It reads local files only.

## Scoring and paired uncertainty

[sc_reanalysis01_metrics.py](sc_reanalysis01_metrics.py) computes family metrics and paired resampling indices. [paired.py](paired.py) applies identical draws to both methods. For a fixed ensemble, average predictions before scoring. For the mean individual-fit score, compute each fit’s loss before averaging. The family-centre squared error plus within-family variance equals the mean member squared error. The equality does not extend to absolute error.

Run the five deterministic tests with Python 3.12 and NumPy 2.3.5. They cover paired draws, fixed ensembles, unequal operation availability, invalid shifts and duplicate identifiers. All inputs are artificial.

```sh
python -B methods/test_paired.py
```

## Worked example

Run [worked_example.py](worked_example.py) with the same NumPy environment. It creates two invented families of sizes two and three and two paired fits. Each family’s first member represents the original. The two targets are zero so the displayed inputs are also residuals.

~~~sh
python -B methods/worked_example.py
~~~

Expected output follows, with M1 on the left and M2 on the right.

~~~text
Member MAE, equal people  2.500 -> 1.250
Member MAE, pooled M1     2.400
MAE of family mean       0.333 -> 1.250
Fixed original MAE       1.000 -> 1.250
100 crossed and 100 people-only draws agree. Incomplete pair rejected.
~~~

Pooling five members gives the larger family more influence. Equal person weights give M1 a mean error of 2.500. Averaging predictions within each family before scoring allows opposite errors to cancel, reversing the ranking. For the last comparison, predictions of the original are averaged over fits first. The example checks each resampling rule against explicit indexing and rejects a missing person in one method. Its stream and draw counts are for illustration only.

## Reanalysis and geometry

[Reanalysis guide](../docs/reanalysis.md) gives input schemas, seed handling and commands for a complete invented example and authorised predictions. [Panel metrics](../docs/panel_metrics.md) describes a reference calculation on supplied arrays. Run both [sets of checks](../docs/reproducibility.md). Use the recorded method code only in an appropriate local environment.

The [method fingerprints](../provenance/methods.json) identify the original methods at version 0.4.1. The [endpoint map](../docs/endpoints.json) records the study protocols. Training, inference and recalculation of participant-level uncertainty require separately authorised inputs.
