# Tuning Sensitivity Under Sparse Validation Events

## Purpose

The 2023 and 2025 validation periods contain only two and five abnormal events.
The selected hyperparameters can therefore be sensitive to a small number of
observations. This analysis describes that fragility without using test
outcomes to change any model.

## Findings

| Test year | Validation events | Model | Configurations | Selected parameters | Best PR-AUC | Best-second gap | Within 0.01 of best |
|---|---:|---|---:|---|---:|---:|---:|
| 2024 | 2 | Logistic | 4 | C=0.01 | 0.041 | 0.014 | 1 |
| 2024 | 2 | Decision tree | 24 | depth=3; leaf=10; balanced | 0.076 | 0.009 | 4 |
| 2024 | 2 | Random forest | 36 | depth=5; leaf=20; sqrt; unweighted | 0.079 | 0.000 | 12 |
| 2025 | 26 | Logistic | 4 | C=10 | 0.267 | 0.055 | 1 |
| 2025 | 26 | Decision tree | 24 | depth=3; leaf=50; balanced | 0.201 | 0.000 | 12 |
| 2025 | 26 | Random forest | 36 | depth=3; leaf=5; sqrt; balanced subsample | 0.280 | 0.002 | 3 |
| 2026 | 5 | Logistic | 4 | C=0.1 | 0.134 | 0.007 | 3 |
| 2026 | 5 | Decision tree | 24 | depth=5; leaf=25; unweighted | 0.134 | 0.011 | 1 |
| 2026 | 5 | Random forest | 36 | depth=5; leaf=5; 0.5 features; balanced subsample | 0.276 | 0.000 | 2 |

The two-event 2024 validation fold produces twelve random-forest
configurations within 0.01 PR-AUC of the selected configuration, including
three exact ties for the best result. The five-event 2026 fold places three of
four logistic specifications within 0.01 of the best. These patterns show that
the selected settings are not precisely identified in sparse validation
periods.

## Interpretation

The tuning results are retained because they were prespecified, but the paper
does not present the selected parameters as stable optima. The transparent gap
ratio remains important because it has no classifier hyperparameter grid and
therefore avoids this source of selection instability.

## Reproducible files

- `scripts/21_tuning_sensitivity.py`
- `outputs/ETF_Tuning_Sensitivity.csv`
- `outputs/ETF_Tuning_Configuration_Ranks.csv`
- `outputs/tuning_sensitivity_results.json`
