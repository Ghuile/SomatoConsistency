# Training protocol for SomatoConsistency

[Reader guide](../README.md) · [Scoring and uncertainty](../docs/protocol.md) · [Objective check](../methods/check_objectives.py)

The matched experiment asks how adding a variance penalty changes a frontal convolutional neural network (CNN) at fixed training exposure. Section 4 of the manuscript defines the objectives and selection rule. Table 1 reports the matched comparison and the direct benchmark. Table 2 reports a separate operation omission test. Both comparisons reused the same 300 adults after the initial visual results were known.

## Inputs and predictors

Each person supplied one body fat percentage measured by dual-energy X-ray absorptiometry (DXA). Every synthetic reconstruction inherited that label. Height, waist girth and upper-arm girth constrained the fitted shape. The CNN took an uncropped 224 × 224 frontal silhouette divided by 255 and combined the visual features with recorded sex. Label inheritance is a modelling assumption. Agreement with the three dimensions cannot establish equal body composition.

Three stride-two convolutions used 12, 24 and 48 channels, kernel widths 5, 3 and 3, and padding 2, 1 and 1. A 2 × 2 max pool followed the first convolution. The network flattened the 48 × 14 × 14 feature map and projected it to 96 features. A 64-unit head combined these features with sex. Hidden layers used Gaussian error linear units.

The direct multilayer perceptron used the three recorded measurements and sex (male 0, female 1). It standardised predictors and target on the 1,000-person development pool, reserving 10% internally for early stopping. The other 900 supplied parameter updates. The stopping patience was 25 epochs and the cap was 450. Selection compared two settings by mean absolute error (MAE) averaged over three seeds on 200 separate adults from 2015–16. The retained fits used 32 rectified linear units, L2 penalty 0.1, initial learning rate 0.001 and batches of 128. There was no refit after selection. Different validation cohorts and schedules limit comparisons with the CNN.

## What the three matched methods shared

For each seed (1729, 2718, 3141), the three CNNs started with the same weights and used the same optimiser settings and participant order. Each pass shuffled people with a PyTorch data loader seeded by the fit seed plus the zero-based pass index. Each person's slots remained together. A slot holds one input and shares the person's target.

| Method | Inputs in a pass over 1,000 people | Training loss |
|---|---|---|
| M0 | The original fit repeated to fill each person's slots | Equation 1 |
| M1 | 1,000 original fits, one repaired anchor and 1,544 alternatives | Equation 1 |
| M2 | The same 2,545 inputs as M1, in the same order | Equation 1 plus λ times Equation 2, with λ = 1 |

AdamW used learning rate 0.001, weight decay 0.01 and gradient norm clipping at one. The forward pass used float16 mixed precision. Loss computation used float32 predictions. Gradient scaling started at 1,024. Each pass comprised 31 batches of 32 people and a final batch of eight. All nine fits completed 22 × 32 = 704 updates without skips.

## Which observations enter each term?

The visual models standardised the target using the training mean and population standard deviation. The following terms use standardised units. Section 4.3 and Table 1 use errors on the original percentage-point scale.

1. **Supervision (Equation 1).** For a residual of magnitude d, smooth L1 is d²/2 below one and d − 1/2 otherwise. Average over all slots of each person, then over people. An incompatible original still contributes. Repeating an identical prediction in every slot leaves its person's mean unchanged.
2. **Matched consistency penalty (Equation 2).** Retain only compatible slots for each person. With at least two retained slots, compute the mean squared deviation from their mean prediction, dividing by the number retained. Average these population variances over eligible people. An empty eligible set contributes zero. The 389 eligible families contributed to the penalty in 2,111 of 2,112 M2 batches across the three seeds. The other 611 people each supplied one supervised input.
3. **Separate historical penalty (Equation 3).** Use all supervised slots, including incompatible originals. Average over everyone, assigning zero variance to singletons. The historical experiment also switched to unscaled bfloat16. Eligibility, weighting and arithmetic precision changed together.

Gradient accumulation processed four people at a time. Each group contributed its sum of person-level supervised losses divided by the full batch size. Its sum of eligible variances used the eligible count in the full batch. Giving each group equal weight regardless of eligibility would change Equation 2. With identical variance terms, the ratio of the two denominator weights varies by batch. The pooled ratio 1,000/389 cannot describe every update.

## How the 22 passes were chosen

The visual selection split used 800 people for training and 200 for validation within the 2011–14 pool. Searches for alternatives covered 300 and 100 respectively, yielding 291 and 98 families. At seed 1729, selection minimised original-fit MAE for each architecture and view with patience seven and a cap of 30 passes. The table shows frontal CNN checkpoints. Both MAE and range use body fat percentage points (pp).

| Setting | Pass at minimum MAE | MAE on 200 | Mean range on 98 families |
|---|---:|---:|---:|
| M0 | 30 | 2.71937 | 8.226 |
| M1 | 16 | 2.73440 | 4.815 |
| M2, λ = 0.1 | 17 | 2.75073 | 3.543 |
| M2, λ = 0.5 | 22 | 2.72724 | 2.767 |
| M2, λ = 1 | 22 | 2.71882 | 2.295 |

M2 had to match or improve both control minima, achieve positive R² and retain at least 75% of M0's between-person prediction standard deviation. The ranking minimised family range, then MAE, then λ. Only λ = 1 qualified, by 0.00055 pp over M0 at the cap.

Validation favoured M1 at pass 16 (2.734 versus 2.916 pp) and M2 at pass 22 (2.987 versus 2.719 pp). Pass 22 meant 550 batches during selection and 704 during refitting. Matching at M2's selected duration leaves separately tuned performance unresolved. The upper grid boundary and single selection seed also limit conclusions about the best weight.

## Operation omission folds

Section 6 compares M1 and M2 after removing one operation's alternatives from training. Each fold retained the original fits and the repaired anchor. The methods shared initialisation, permitted inputs, ordering and 704 updates within each seed and fold. M2 used Equation 2 with λ = 1. The per-pass counts below describe training. Table 2 evaluates shifts on 283 complete families.

| Operation withheld | Alternatives removed | Supervised slots retained | People eligible for Equation 2 |
|---|---:|---:|---:|
| Abdominal projection | 389 | 2,156 | 388 |
| Torso taper | 382 | 2,163 | 389 |
| Gluteal projection | 388 | 2,157 | 389 |
| Torso minus lower-body width | 385 | 2,160 | 389 |

The first three paired seeds gave 24 fits. Seven further seeds gave 56 fits, in order 4240682528, 3528801933, 2101532905, 1443386875, 3529192575, 1095227767 and 386463878. The extension fixed these values before fitting. NumPy PCG64 used the SHA-256 digest of the UTF-8 identifier `SC-DIRECTION-REPLICATION-01-v1` interpreted as an unsigned big-endian integer. Each call drew one unsigned 64-bit integer in [0, 2³²), discarding duplicates including the first three seeds.

No withheld alternative entered its fold's training inputs. All folds inherited the original generation order, search budget, filtering and schedule selection. Fold comparisons therefore share information as well as people. The [scoring guide](../docs/protocol.md) explains the withheld and represented shifts, original-fit errors and resampling.

## Check the objective arithmetic

From the reader root, run the standard-library check.

~~~sh
python -B -S methods/check_objectives.py
~~~

The [script](../methods/check_objectives.py) uses an invented batch with three, two and one slots per person. It checks equal weighting of people, the compatibility mask, the empty eligible set, full-batch denominators and M0 repetition. Expected values are 7/9 for supervision, 13/8 for Equation 2 and 137/108 for Equation 3. These fractions refer only to the example.

The check evaluates formulas without fitting a model. Replaying the study requires authorised data and split records, the original reconstruction and training software, masks, ordered input assignments, model states and the training environment. The reader supplies aggregate evidence and arithmetic checks.
