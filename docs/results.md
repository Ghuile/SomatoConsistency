# Find a result

[Companion](../README.md) · [Supplement](supplement.md) · [Data dictionary](inputs.md) · [Protocol](protocol.md)

For the January paper, use the [revised result index](../revised/docs/results.md). The [December display map](display_map.tsv) links the earlier [Table 1](../print/Table_01.csv), [Table 2](../print/Table_02.csv), [Figure 1](../print/routes.svg) and [Figure 3](../print/scoring.svg). See the [Figure 2 guide](../revised/docs/figure2.md) to check the illustration in the paper. Headings below use historical numbering. Each link opens the available evidence. Several quantities can share a printed row. Counts refer to the population or unit defined for each record.

To inspect the formula, selection rule, exclusions and resampling design for an entry, substitute its ID below. Use `--json` for machine-readable output. The records come from the [endpoint map](endpoints.json).

```sh
python -B -S scripts/find_result.py T1-01
```

## Archived tables and figures

[Table 1](../tables/Table_01.csv) · [Table 2](../tables/Table_02.csv) · [Table 3](../tables/Table_03.csv) · [Table 4](../tables/Table_04.csv) · [Table 5](../tables/Table_05.csv) · [Table 6](../tables/Table_06.csv) · [Table 7](../tables/Table_07.csv)

[Figure 1](../figures/overview.svg) · [Figure 2 protocol](protocol.md) · [Figure 3](../figures/selectivity.svg) · [Figure 4 methods](panel_metrics.md)

## Supplementary tables

[S1 · Within-family averaging](../supplement/S1_aggregation.csv) · [S2 · Operation effects](../supplement/S2_omission.csv) · [S3 · Resampling](../supplement/S3_resampling.csv)

The two [fixed-ensemble prediction standard deviations](../provenance/ensemble_dispersion.csv) describe the distribution of predictions across people. See [the supplement](supplement.md) for the calculation. The omission experiment uses a different measure of dispersion (S6.1-14).

## Evidence by historical location

### [Table 1](../tables/Table_01.csv)

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `T1-01` | Table 1 | Prediction range · range | 294 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv), [accuracy_contrasts.csv](../results/SC-REVISION-EVIDENCE-01-v1/accuracy_contrasts.csv) · range_bf_pp / n=294 / crossed_people_seeds |
| `T1-02` | Table 1 and Figure 3 | Original MAE, all · original | 300 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv), [accuracy_contrasts.csv](../results/SC-REVISION-EVIDENCE-01-v1/accuracy_contrasts.csv) · original_abs_error_bf_pp / n=300 / crossed_people_seeds |
| `T1-03` | Table 1 and Figure 3 | Original MAE, families · original | 294 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv), [accuracy_contrasts.csv](../results/SC-REVISION-EVIDENCE-01-v1/accuracy_contrasts.csv) · original_abs_error_bf_pp / n=294 / crossed_people_seeds |
| `T1-04` | Table 1 and Figure 3 | Mean of member errors · member | 294 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv), [accuracy_contrasts.csv](../results/SC-REVISION-EVIDENCE-01-v1/accuracy_contrasts.csv) · family_mae_bf_pp / n=294 / crossed_people_seeds |
| `T1-05` | Table 1 and Figure 3 | Error of family mean · centre | 294 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv), [accuracy_contrasts.csv](../results/SC-REVISION-EVIDENCE-01-v1/accuracy_contrasts.csv) · centre_mae_bf_pp / n=294 / crossed_people_seeds |
| `T1-06` | Table 1 | MSE of family mean (pp²) · centre mse | 294 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv), [accuracy_contrasts.csv](../results/SC-REVISION-EVIDENCE-01-v1/accuracy_contrasts.csv) · family_centre_mse_bf_pp2 / n=294 / crossed_people_seeds |
| `T1-07` | Table 1 | Within-family variance (pp²) · variance | 294 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv), [accuracy_contrasts.csv](../results/SC-REVISION-EVIDENCE-01-v1/accuracy_contrasts.csv) · within_variance_bf_pp2 / n=294 / crossed_people_seeds |
| `T1-08` | Table 1 | Mean member MSE (pp²) · member mse | 294 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv), [accuracy_contrasts.csv](../results/SC-REVISION-EVIDENCE-01-v1/accuracy_contrasts.csv) · family_mse_bf_pp2 / n=294 / crossed_people_seeds |

### [Table 2](../tables/Table_02.csv)

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `T2-01` | Archive only | Sex-group mean · accuracy | 300 | [VALIDATION11_BASELINES.csv](../results/aggregate/VALIDATION11_BASELINES.csv) · recorded_sex_mean_1000 |
| `T2-02` | Archive only | Relative fat mass · accuracy | 300 | [VALIDATION11_BASELINES.csv](../results/aggregate/VALIDATION11_BASELINES.csv) · RFM_published |
| `T2-03` | Archive only | Lee, Eq. 2 · accuracy | 300 | [VALIDATION11_BASELINES.csv](../results/aggregate/VALIDATION11_BASELINES.csv) · Lee2017_equation2_direct_percent_additional_information |
| `T2-04` | Archive only | Deurenberg · accuracy | 300 | [VALIDATION11_BASELINES.csv](../results/aggregate/VALIDATION11_BASELINES.csv) · Deurenberg1991_additional_information |
| `T2-05` | Archive only | Boosted trees · accuracy | 300 | [VALIDATION11_BASELINES.csv](../results/aggregate/VALIDATION11_BASELINES.csv) · F2_HGB_1000_fixed_historical_grid_setting |
| `T2-06` | §5 fixed ensembles, MAE only | Numerical MLP · accuracy | 300 | [VALIDATION11_BASELINES.csv](../results/aggregate/VALIDATION11_BASELINES.csv) · F2_MLP_1000_frozen_ensemble |
| `T2-07` | Archive only | Frontal M0 · accuracy | 300 | [AUDIT3_STATS_ENSEMBLES.csv](../results/aggregate/AUDIT3_STATS_ENSEMBLES.csv) · M0_exposure |
| `T2-08` | §5 fixed ensembles, MAE only | Frontal M1 · accuracy | 300 | [AUDIT3_STATS_ENSEMBLES.csv](../results/aggregate/AUDIT3_STATS_ENSEMBLES.csv) · M1 |
| `T2-09` | §5 fixed ensembles, MAE only | Frontal M2 · accuracy | 300 | [AUDIT3_STATS_ENSEMBLES.csv](../results/aggregate/AUDIT3_STATS_ENSEMBLES.csv) · M2 |

### [Table 3](../tables/Table_03.csv)

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `T3-01` | Archive only | Frontal CNN · passes | 200 | [visual_selection.csv](../results/SC-REVISION-EVIDENCE-01-v1/visual_selection.csv) · cnn_frontal / M0, M1, M2 |
| `T3-02` | Archive only | Frontal CNN · original | 300 | [robustness07_ensemble.csv](../results/aggregate/robustness07_ensemble.csv) · cnn_frontal / M0, M1, M2 |
| `T3-03` | Archive only | Frontal CNN · historical range | 294 | [robustness07_ensemble.csv](../results/aggregate/robustness07_ensemble.csv), [SAVED_DISTRIBUTION_SUBGROUP_AGGREGATES.csv](../results/aggregate/SAVED_DISTRIBUTION_SUBGROUP_AGGREGATES.csv) · cnn_frontal / max_range for visual_robustness, all, M2 |
| `T3-04` | Archive only | Multiview CNN · passes | 200 | [visual_selection.csv](../results/SC-REVISION-EVIDENCE-01-v1/visual_selection.csv) · cnn_multiview / M0, M1, M2 |
| `T3-05` | §5 historical multiview M2, MAE only | Multiview CNN · original | 300 | [robustness07_ensemble.csv](../results/aggregate/robustness07_ensemble.csv) · cnn_multiview / M0, M1, M2 |
| `T3-06` | Archive only | Multiview CNN · historical range | 294 | [robustness07_ensemble.csv](../results/aggregate/robustness07_ensemble.csv), [SAVED_DISTRIBUTION_SUBGROUP_AGGREGATES.csv](../results/aggregate/SAVED_DISTRIBUTION_SUBGROUP_AGGREGATES.csv) · cnn_multiview / max_range for visual_robustness, all, M2 |
| `T3-07` | Archive only | Frontal DeiT · passes | 200 | [visual_selection.csv](../results/SC-REVISION-EVIDENCE-01-v1/visual_selection.csv) · deit_frontal / M0, M1, M2 |
| `T3-08` | Archive only | Frontal DeiT · original | 300 | [robustness07_ensemble.csv](../results/aggregate/robustness07_ensemble.csv) · deit_frontal / M0, M1, M2 |
| `T3-09` | Archive only | Frontal DeiT · historical range | 294 | [robustness07_ensemble.csv](../results/aggregate/robustness07_ensemble.csv), [SAVED_DISTRIBUTION_SUBGROUP_AGGREGATES.csv](../results/aggregate/SAVED_DISTRIBUTION_SUBGROUP_AGGREGATES.csv) · deit_frontal / max_range for visual_robustness, all, M2 |
| `T3-10` | Archive only | Multiview DeiT · passes | 200 | [visual_selection.csv](../results/SC-REVISION-EVIDENCE-01-v1/visual_selection.csv) · deit_multiview / M0, M1, M2 |
| `T3-11` | Archive only | Multiview DeiT · original | 300 | [robustness07_ensemble.csv](../results/aggregate/robustness07_ensemble.csv) · deit_multiview / M0, M1, M2 |
| `T3-12` | Archive only | Multiview DeiT · historical range | 294 | [robustness07_ensemble.csv](../results/aggregate/robustness07_ensemble.csv), [SAVED_DISTRIBUTION_SUBGROUP_AGGREGATES.csv](../results/aggregate/SAVED_DISTRIBUTION_SUBGROUP_AGGREGATES.csv) · deit_multiview / max_range for visual_robustness, all, M2 |

### [Table 4](../tables/Table_04.csv)

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `T4-01` | Archive only | Frontal CNN · budget | 1000 | [equation3_corrected.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_corrected.csv) · cnn_frontal / updates and lambda_M2 |
| `T4-02` | §5 alternative loss, interval interpretation only | Frontal CNN · original | 300 | [equation3_aggregate.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_aggregate.csv), [equation3_corrected.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_corrected.csv) · cnn_frontal / original_body_MAE |
| `T4-03` | Archive only | Frontal CNN · range | 294 | [equation3_aggregate.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_aggregate.csv), [equation3_corrected.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_corrected.csv) · cnn_frontal / qualified_family_mean_range |
| `T4-04` | Archive only | Multiview CNN · budget | 1000 | [equation3_corrected.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_corrected.csv) · cnn_multiview / updates and lambda_M2 |
| `T4-05` | §5 alternative loss, interval interpretation only | Multiview CNN · original | 300 | [equation3_aggregate.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_aggregate.csv), [equation3_corrected.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_corrected.csv) · cnn_multiview / original_body_MAE |
| `T4-06` | Archive only | Multiview CNN · range | 294 | [equation3_aggregate.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_aggregate.csv), [equation3_corrected.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_corrected.csv) · cnn_multiview / qualified_family_mean_range |
| `T4-07` | Archive only | Frontal DeiT · budget | 1000 | [equation3_corrected.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_corrected.csv) · deit_frontal / updates and lambda_M2 |
| `T4-08` | §5 alternative loss, interval interpretation only | Frontal DeiT · original | 300 | [equation3_aggregate.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_aggregate.csv), [equation3_corrected.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_corrected.csv) · deit_frontal / original_body_MAE |
| `T4-09` | Archive only | Frontal DeiT · range | 294 | [equation3_aggregate.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_aggregate.csv), [equation3_corrected.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_corrected.csv) · deit_frontal / qualified_family_mean_range |
| `T4-10` | Archive only | Multiview DeiT · budget | 1000 | [equation3_corrected.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_corrected.csv) · deit_multiview / updates and lambda_M2 |
| `T4-11` | §5 alternative loss, interval interpretation only | Multiview DeiT · original | 300 | [equation3_aggregate.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_aggregate.csv), [equation3_corrected.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_corrected.csv) · deit_multiview / original_body_MAE |
| `T4-12` | Archive only | Multiview DeiT · range | 294 | [equation3_aggregate.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_aggregate.csv), [equation3_corrected.csv](../results/SC-REVISION-EVIDENCE-01-v1/equation3_corrected.csv) · deit_multiview / qualified_family_mean_range |

### [Table 5](../tables/Table_05.csv)

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `T5-01` | §6 withheld shifts by seed set or available cases | First 3 / Omitted shift / 283 · shift | 283 | [main_outcomes.csv](../results/SC-DIRECTION-REPLICATION-01-v1/main_outcomes.csv) · historical / excluded_shift / I4 |
| `T5-02` | Archive only | First 3 / Original MAE / 300 · original | 300 | [main_outcomes.csv](../results/SC-DIRECTION-REPLICATION-01-v1/main_outcomes.csv) · historical / original_MAE / all |
| `T5-03` | Archive only | First 3 / Original MAE / 283 · original | 283 | [main_outcomes.csv](../results/SC-DIRECTION-REPLICATION-01-v1/main_outcomes.csv) · historical / original_MAE / I4 |
| `T5-04` | §6 withheld shifts by seed set or available cases | Added 7 / Omitted shift / 283 · shift | 283 | [main_outcomes.csv](../results/SC-DIRECTION-REPLICATION-01-v1/main_outcomes.csv) · additional / excluded_shift / I4 |
| `T5-05` | Archive only | Added 7 / Original MAE / 300 · original | 300 | [main_outcomes.csv](../results/SC-DIRECTION-REPLICATION-01-v1/main_outcomes.csv) · additional / original_MAE / all |
| `T5-06` | Archive only | Added 7 / Original MAE / 283 · original | 283 | [main_outcomes.csv](../results/SC-DIRECTION-REPLICATION-01-v1/main_outcomes.csv) · additional / original_MAE / I4 |
| `T5-07` | Table 2 | All 10 / Omitted shift / 283 · shift | 283 | [main_outcomes.csv](../results/SC-DIRECTION-REPLICATION-01-v1/main_outcomes.csv) · pooled / excluded_shift / I4 |
| `T5-08` | §6 original error and resampling | All 10 / Original MAE / 300 · original | 300 | [main_outcomes.csv](../results/SC-DIRECTION-REPLICATION-01-v1/main_outcomes.csv) · pooled / original_MAE / all |
| `T5-09` | §6 original error and resampling | All 10 / Original MAE / 283 · original | 283 | [main_outcomes.csv](../results/SC-DIRECTION-REPLICATION-01-v1/main_outcomes.csv) · pooled / original_MAE / I4 |
| `T5-10` | §6 withheld shifts by seed set or available cases | All 10 / Available shift / 294 · shift | 294 | [main_outcomes.csv](../results/SC-DIRECTION-REPLICATION-01-v1/main_outcomes.csv) · pooled / excluded_shift / available |

### [Table 6](../tables/Table_06.csv)

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `T6-01` | Archive only | &lt;25 · original | 100 | [bmi_contrasts.csv](../results/SC-REVIEW-REANALYSIS-01-v1/bmi_contrasts.csv) · all_accuracy / crossed_people_seeds |
| `T6-02` | Archive only | &lt;25 · original | 100 | [bmi_contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/bmi_contrasts.csv) · pooled / mean_individual_fit_loss / all / original_MAE |
| `T6-03` | Archive only | &lt;25 · shift | 97 | [bmi_contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/bmi_contrasts.csv) · pooled / mean_individual_fit_loss / I4 / excluded_shift |
| `T6-04` | §7 families meeting all regional crossing-reduction criteria | &lt;25 · coverage | 100 | [availability.csv](../results/SC-REVIEW-REANALYSIS-01-v1/availability.csv) · bmi3 / four_operations, any_family, complete_repair |
| `T6-05` | Archive only | 25–&lt;30 · original | 100 | [bmi_contrasts.csv](../results/SC-REVIEW-REANALYSIS-01-v1/bmi_contrasts.csv) · all_accuracy / crossed_people_seeds |
| `T6-06` | Archive only | 25–&lt;30 · original | 100 | [bmi_contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/bmi_contrasts.csv) · pooled / mean_individual_fit_loss / all / original_MAE |
| `T6-07` | Archive only | 25–&lt;30 · shift | 100 | [bmi_contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/bmi_contrasts.csv) · pooled / mean_individual_fit_loss / I4 / excluded_shift |
| `T6-08` | §7 families meeting all regional crossing-reduction criteria | 25–&lt;30 · coverage | 100 | [availability.csv](../results/SC-REVIEW-REANALYSIS-01-v1/availability.csv) · bmi3 / four_operations, any_family, complete_repair |
| `T6-09` | Archive only | ≥30 · original | 100 | [bmi_contrasts.csv](../results/SC-REVIEW-REANALYSIS-01-v1/bmi_contrasts.csv) · all_accuracy / crossed_people_seeds |
| `T6-10` | Archive only | ≥30 · original | 100 | [bmi_contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/bmi_contrasts.csv) · pooled / mean_individual_fit_loss / all / original_MAE |
| `T6-11` | Archive only | ≥30 · shift | 86 | [bmi_contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/bmi_contrasts.csv) · pooled / mean_individual_fit_loss / I4 / excluded_shift |
| `T6-12` | §7 families meeting all regional crossing-reduction criteria | ≥30 · coverage | 100 | [availability.csv](../results/SC-REVIEW-REANALYSIS-01-v1/availability.csv) · bmi3 / four_operations, any_family, complete_repair |

### [Table 7](../tables/Table_07.csv)

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `T7-01` | Archive only | NOMO (24) · first | 24 | [model_space_comparisons.csv](../results/SC-REVISION-EVIDENCE-01-v1/model_space_comparisons.csv) · nomo / first_retained |
| `T7-02` | Archive only | NOMO (24) · mean surface | 24 | [model_space_comparisons.csv](../results/SC-REVISION-EVIDENCE-01-v1/model_space_comparisons.csv) · nomo / coverage_full_mean_mean_mm |
| `T7-03` | Archive only | NOMO (24) · oracle | 24 | [model_space_comparisons.csv](../results/SC-REVISION-EVIDENCE-01-v1/model_space_comparisons.csv) · nomo / coverage_full_mean_best_mm |
| `T7-04` | Archive only | HBW (9) · first | 9 | [model_space_comparisons.csv](../results/SC-REVISION-EVIDENCE-01-v1/model_space_comparisons.csv) · hbw / first_retained |
| `T7-05` | Archive only | HBW (9) · mean surface | 9 | [model_space_comparisons.csv](../results/SC-REVISION-EVIDENCE-01-v1/model_space_comparisons.csv) · hbw / coverage_full_mean_mean_mm |
| `T7-06` | Archive only | HBW (9) · oracle | 9 | [model_space_comparisons.csv](../results/SC-REVISION-EVIDENCE-01-v1/model_space_comparisons.csv) · hbw / coverage_full_mean_best_mm |

### [Figure 1](../figures/overview.svg)

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `F1-01` | Figure 1, prediction routes | Inputs and two prediction routes · schematic | 1000 | [plot_svg.py](../scripts/plot_svg.py), [cohort_expected.json](../provenance/cohort_expected.json) · overview / 1,000 development and 300 evaluation |

### Figure 2

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `F2-01` | Figure 2, panel excluded | Original and alternative · panel | — | **Protocol only**. Original rendered panels and display inputs |

### [Figure 3](../figures/selectivity.svg)

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `F3-01` | §7 waist response, contrasts only | R visible · shift | 282 | [profiles.csv](../results/SC-SELECTIVITY-01-v1/profiles.csv), [plot_svg.py](../scripts/plot_svg.py) · R_visible / nuisance / values at three decimal places |
| `F3-02` | §7 waist response, contrasts only | R visible · magnitude | 282 | [profiles.csv](../results/SC-SELECTIVITY-01-v1/profiles.csv), [plot_svg.py](../scripts/plot_svg.py) · R_visible / absolute_slope / values at three decimal places |
| `F3-03` | §7 waist response, contrasts only | R nonincreasing · shift | 65 | [profiles.csv](../results/SC-SELECTIVITY-01-v1/profiles.csv), [plot_svg.py](../scripts/plot_svg.py) · R_nonincreasing / nuisance / values at three decimal places |
| `F3-04` | §7 waist response, contrasts only | R nonincreasing · magnitude | 65 | [profiles.csv](../results/SC-SELECTIVITY-01-v1/profiles.csv), [plot_svg.py](../scripts/plot_svg.py) · R_nonincreasing / absolute_slope / values at three decimal places |

### Figure 4

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `F4-01` | Archive only | Frontal change examples · panel | — | [repair_distributions.csv](../results/SC-REVISION-EVIDENCE-01-v1/repair_distributions.csv) · frontal / xor counts only · **Partial**. Original rendered panels and display inputs |

### §3.3

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `S3.3-01` | §3.3 family coverage | Operation availability · slots | 300 | [slots.csv](../results/SC-REVIEW-REANALYSIS-01-v1/slots.csv) · overall / evaluated_operations and missing_operations · **Partial**. Original qualification records for missingness reasons |
| `S3.3-02` | Archive only | Caliper matching · pair median | 4219 | **Protocol only**. Original pair membership and reference values |

### §4.2

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `S4.2-01` | §4.2 training and selection | Matched exposure · schedule | 1000 | [training_passes.csv](../results/SC-REVISION-EVIDENCE-01-v1/training_passes.csv) · 66 passes across three seeds |
| `S4.2-02` | §4.2 training and selection | Checkpoint comparison · original | 200 | [selection.csv](../results/SC-REVIEW-REANALYSIS-01-v1/selection.csv) · validation passes 16 and 22 |
| `S4.2-03` | §4.2 training and selection | Checkpoint comparison · range | 98 | [selection.csv](../results/SC-REVIEW-REANALYSIS-01-v1/selection.csv) · validation passes 16 and 22 |

### §5.1

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `S5.1-01` | §5 M0 original MAE and M1 minus M0 | Exposure control · original | 300 | [exposure_control.csv](../results/SC-REVIEW-REANALYSIS-01-v1/exposure_control.csv) · M1 minus M0_exposure / original |
| `S5.1-02` | §5 contextual M0 level | Exposure control · range | 294 | [exposure_control.csv](../results/SC-REVIEW-REANALYSIS-01-v1/exposure_control.csv) · M1 minus M0_exposure / range |
| `S5.1-03` | §5 averaging and range | Family averaging · gain | 294 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv) · family_mae_bf_pp minus centre_mae_bf_pp / crossed_people_seeds |
| `S5.1-04` | §5 averaging and range | Percentage reduction · relative range | 294 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv) · range_bf_pp / eligible_families / crossed_people_seeds |
| `S5.1-05` | §5 range on five-member families | Five members · range | 283 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv) · five_member_families / crossed_people_seeds |

### §5.2

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `S5.2-01` | §5 fixed ensembles, MAE only | Visual versus direct · original | 300 | [fixed_numerical.csv](../results/SC-REVIEW-REANALYSIS-01-v1/fixed_numerical.csv) · M2-F2 / original_abs_error_bf_pp |
| `S5.2-02` | Archive only | Visual versus direct · original | 294 | [fixed_numerical.csv](../results/SC-REVIEW-REANALYSIS-01-v1/fixed_numerical.csv) · M2-F2 / original_abs_error_bf_pp |
| `S5.2-03` | Archive only | Visual versus direct · member | 294 | [fixed_numerical.csv](../results/SC-REVIEW-REANALYSIS-01-v1/fixed_numerical.csv) · M2-F2 / family_mae_bf_pp |
| `S5.2-04` | §5 fixed ensembles, MAE only | Fixed visual · original | 300 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv) · fixed_people_only / all_accuracy |
| `S5.2-05` | Archive only | Fixed visual · range | 294 | [overall.csv](../results/SC-REVIEW-REANALYSIS-01-v1/overall.csv) · fixed_people_only / eligible_families |
| `S5.2-06` | Archive only | Lee weight split · original | 298 | **Protocol only**. Original subgroup outcomes |
| `S5.2-07` | Archive only | Lee weight split · original | 2 | **Protocol only**. Original subgroup outcomes |
| `S5.2-08` | Archive only | Expanded inputs · original | 300 | **Protocol only**. Original expanded input benchmarks |

### §5.3

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `S5.3-01` | §5 historical multiview M2, MAE only | Retrospective minimum · original | 300 | [robustness07_ensemble.csv](../results/aggregate/robustness07_ensemble.csv), [VALIDATION11_BASELINES.csv](../results/aggregate/VALIDATION11_BASELINES.csv) · levels only · **Partial**. Original paired predictions for uncertainty |

### §6.1

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `S6.1-01` | §6 relative reduction and directions | Relative reduction · relative shift | 283 | [percentage_reduction.csv](../results/SC-DIRECTION-REPLICATION-01-v1/percentage_reduction.csv) · pooled |
| `S6.1-02` | Table 2 | Represented · seen | 283 | [levels.csv](../results/SC-DIRECTION-REPLICATION-01-v1/levels.csv) · seen_shift |
| `S6.1-03` | Table 2 | Omission increment · gap | 283 | [levels.csv](../results/SC-DIRECTION-REPLICATION-01-v1/levels.csv) · excluded_minus_seen |
| `S6.1-04` | Archive only | Abdominal projection · shift | 283 | [contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/contrasts.csv) · pooled / I4 / matrix / evaluated=abdominal_projection / omitted=abdominal_projection |
| `S6.1-05` | §6 extra shifts by operation | Abdominal projection · gap | 283 | [contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/contrasts.csv) · pooled / I4 / excluded_minus_seen / evaluated=abdominal_projection |
| `S6.1-06` | Archive only | Torso minus hip width · shift | 283 | [contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/contrasts.csv) · pooled / I4 / matrix / evaluated=torso_taper / omitted=torso_taper |
| `S6.1-07` | §6 extra shifts by operation | Torso minus hip width · gap | 283 | [contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/contrasts.csv) · pooled / I4 / excluded_minus_seen / evaluated=torso_taper |
| `S6.1-08` | Archive only | Gluteal projection · shift | 283 | [contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/contrasts.csv) · pooled / I4 / matrix / evaluated=gluteal_projection / omitted=gluteal_projection |
| `S6.1-09` | §6 extra shifts by operation | Gluteal projection · gap | 283 | [contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/contrasts.csv) · pooled / I4 / excluded_minus_seen / evaluated=gluteal_projection |
| `S6.1-10` | Archive only | Torso minus lower-body width · shift | 283 | [contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/contrasts.csv) · pooled / I4 / matrix / evaluated=upper_lower_distribution / omitted=upper_lower_distribution |
| `S6.1-11` | §6 extra shifts by operation | Torso minus lower-body width · gap | 283 | [contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/contrasts.csv) · pooled / I4 / excluded_minus_seen / evaluated=upper_lower_distribution |
| `S6.1-12` | §6 relative reduction and directions | Shift directions · cell count | 283 | [directions.csv](../results/SC-DIRECTION-REPLICATION-01-v1/directions.csv) · omitted_shift |
| `S6.1-13` | §6 relative reduction and directions | MAE directions · cell count | 300 | [directions.csv](../results/SC-DIRECTION-REPLICATION-01-v1/directions.csv) · original_MAE |
| `S6.1-14` | Archive only | Dispersion · sd | 300 | **Protocol only**. Original predictions |
| `S6.1-15` | §6 overlap and incomplete cases | Pixel overlap · overlap | 283 | [input_summary.csv](../results/SC-DIRECTION-TRANSFER-01-v1/input_summary.csv) · I4 / all |
| `S6.1-16` | §6 overlap and incomplete cases | Incomplete pairs · attrition | 17 | [slots.csv](../results/SC-REVIEW-REANALYSIS-01-v1/slots.csv) · intended minus four_operations · **Partial**. Grade, body-size and missing-pair associations |
| `S6.1-17` | Archive only | &lt;25 · shift | 97 | [bmi_contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/bmi_contrasts.csv) · historical / mean_individual_fit_loss / I4 / excluded_shift |
| `S6.1-18` | Archive only | 25–&lt;30 · shift | 100 | [bmi_contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/bmi_contrasts.csv) · historical / mean_individual_fit_loss / I4 / excluded_shift |
| `S6.1-19` | Archive only | ≥30 · shift | 86 | [bmi_contrasts.csv](../results/SC-DIRECTION-REPLICATION-01-v1/bmi_contrasts.csv) · historical / mean_individual_fit_loss / I4 / excluded_shift |

### [§6.1 sensitivity](../supplement/S3_resampling.csv)

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `S6.1x-01` | §6 original error and resampling | original MAE all · original | 300 | [omission_sensitivity.csv](../results/aggregate/omission_sensitivity.csv) · 50,000 and 500,000 draws |
| `S6.1x-02` | §6 original error and resampling | original MAE I4 · original | 283 | [omission_sensitivity.csv](../results/aggregate/omission_sensitivity.csv) · 50,000 and 500,000 draws |
| `S6.1x-03` | Archive only | excluded shift I4 · shift | 283 | [omission_sensitivity.csv](../results/aggregate/omission_sensitivity.csv) · 50,000 and 500,000 draws |
| `S6.1x-04` | Archive only | reduction pct · relative shift | 283 | [omission_sensitivity.csv](../results/aggregate/omission_sensitivity.csv) · 50,000 and 500,000 draws |

### §6.2

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `S6.2-01` | Archive only | Signed waist slope · slope | 282 | [signed_slope.csv](../results/SC-SELECTIVITY-01-v1/signed_slope.csv) · R_visible / signed_slope |
| `S6.2-02` | Archive only | Direct slope · magnitude | 282 | **Protocol only**. Original numerical predictions for the edits |
| `S6.2-03` | Archive only | Regional crossing counts · crossings | 282 | [crossing_summary.csv](../results/SC-SELECTIVITY-01-v1/crossing_summary.csv), [coverage.csv](../results/SC-SELECTIVITY-01-v1/coverage.csv) · R_visible · **Partial**. Original joint geometry checks and face assignments |
| `S6.2-04` | §7 waist and crossing diagnostics, selected summaries | Regional crossing counts · crossings | 65 | [crossing_summary.csv](../results/SC-SELECTIVITY-01-v1/crossing_summary.csv), [coverage.csv](../results/SC-SELECTIVITY-01-v1/coverage.csv) · R_nonincreasing · **Partial**. Original joint geometry checks and face assignments |
| `S6.2-05` | §7 waist and crossing diagnostics, selected summaries | Magnitude matching · displacement | 282 | [magnitude_summary.csv](../results/SC-SELECTIVITY-01-v1/magnitude_summary.csv), [SC-SELECTIVITY-01-v1.json](../configs/SC-SELECTIVITY-01-v1.json) · R_visible, 1,128 operation contrasts and 282 spans · **Partial**. Original joint geometry checks and face assignments |

### §7.1

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `S7.1-01` | §7 waist and crossing diagnostics, selected summaries | Regional screen · regional | 1463 | **Protocol only**. Original triangle and mask evidence |
| `S7.1-02` | Archive only | Repair mask change · xor | 898 | [repair_distributions.csv](../results/SC-REVISION-EVIDENCE-01-v1/repair_distributions.csv) · member / xor, counts only · **Partial**. Original triangle and mask evidence |
| `S7.1-03` | §7 waist and crossing diagnostics, selected summaries | Coverage gradient · coverage | 49 | [availability.csv](../results/SC-REVIEW-REANALYSIS-01-v1/availability.csv) · Three BMI strata only. Higher cutoffs require separate evidence. · **Partial**. Original higher-threshold coverage records |
| `S7.1-04` | Archive only | Coverage gradient · coverage | 25 | [availability.csv](../results/SC-REVIEW-REANALYSIS-01-v1/availability.csv) · Three BMI strata only. Higher cutoffs require separate evidence. · **Partial**. Original higher-threshold coverage records |
| `S7.1-05` | §7 waist and crossing diagnostics, selected summaries | complete reduced families · range | 180 | [repair_contrasts.csv](../results/SC-REVISION-EVIDENCE-01-v1/repair_contrasts.csv) · complete_reduced_families / change in M2-M1 |
| `S7.1-06` | Archive only | complete reduced families · variance | 180 | [repair_contrasts.csv](../results/SC-REVISION-EVIDENCE-01-v1/repair_contrasts.csv) · complete_reduced_families / change in M2-M1 |
| `S7.1-07` | Archive only | complete reduced families · range | 180 | [repair_contrasts.csv](../results/SC-REVISION-EVIDENCE-01-v1/repair_contrasts.csv) · complete_reduced_families / change in M1-M0_exposure |
| `S7.1-08` | Archive only | partial reduced common members · variance | 78 | [repair_contrasts.csv](../results/SC-REVISION-EVIDENCE-01-v1/repair_contrasts.csv) · partial_reduced_common_members / change in M2-M1 |
| `S7.1-09` | Archive only | matched deformation control families · variance | 9 | **Protocol only**. Movement-control prediction summaries |

### §7.3

| ID | Current destination | Quantity | n | Source and selection |
|---|---|---|---:|---|
| `S7.3-01` | Archive only | Direct conditioning · mean surface | 6 | **Protocol only**. Original external scan evidence |
| `S7.3-02` | Archive only | Direct and adjusted on common support · mean surface | 5 | **Protocol only**. Original external scan evidence |
| `S7.3-03` | Archive only | Common arm site · arm | 3 | **Protocol only**. Original external scan evidence |
| `S7.3-04` | Archive only | Girth residual · arm residual | 3 | **Protocol only**. Original external scan evidence |
