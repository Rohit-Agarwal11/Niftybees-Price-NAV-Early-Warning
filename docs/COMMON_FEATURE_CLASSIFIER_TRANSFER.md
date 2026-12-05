# BANKBEES common-feature classifier transfer

## Purpose

The prespecified BANKBEES extension evaluated the transparent rule because the
official NSE export did not contain delivery percentage, one of the original
25 classifier predictors. This subsequent robustness experiment tests the
classifiers without imputing that field and is explicitly post hoc.

## Leakage-controlled design

- Remove only `X_Delivery_Pct_t` from all three funds.
- Rename benchmark-return fields generically; NIFTYBEES and SBI ETF use NIFTY
  50, while BANKBEES uses NIFTY BANK.
- Retain the original rolling label, 252-observation history, chronological
  folds, boundary purge, seed and classifier grids.
- Train classifiers only on earlier NIFTYBEES and SBI ETF observations.
- Select tuned configurations using the mean validation PR-AUC across the two
  source funds. BANKBEES labels never enter training or tuning.
- Evaluate the frozen classifiers on the next BANKBEES test year.
- In parallel, fit locked logistic, tree and forest configurations that never
  use validation outcomes for parameter selection.

The source validation periods contain 7, 49 and 12 events. The BANKBEES test
periods contain 20, 3 and 33 events.

The common-schema filter removes two BANKBEES test forecasts that do not have
the shared predictor schema, reducing the test set from 704 to 702 forecasts.
This changes the gap ratio's rounded mean PR-AUC from 0.226 in the prespecified
rule panel to 0.227 in this common-feature panel.

## Results

| Model | Mean BANKBEES PR-AUC |
|---|---:|
| Current gap ratio | **0.227** |
| Locked forest | 0.213 |
| Transferred logistic regression | 0.201 |
| Locked logistic regression | 0.190 |
| Transferred random forest | 0.185 |
| Transferred decision tree | 0.177 |
| Locked decision tree | 0.170 |
| Historical prevalence | 0.083 |

Five-date paired moving-block intervals are reported as model minus gap ratio,
so negative differences favour the ratio: transferred logistic regression
[-0.131, 0.164], transferred tree [-0.134, 0.007], transferred random forest
[-0.117, 0.168], locked logistic regression [-0.150, 0.136], locked tree
[-0.137, -0.003], and locked forest [-0.079, 0.072]. All include zero except
the locked-tree interval. The result therefore
supports classifier transfer as a completed external test while preserving the
paper's restrained conclusion: the transparent ratio has the highest observed
mean ranking, but universal superiority over logistic or forest models is not
established.

## Reproduction files

- `scripts/49_build_common_feature_panels.py`
- `scripts/50_bankbees_classifier_transfer.py`
- `scripts/51_verify_common_feature_transfer.py`
- `outputs/Common_24_Feature_Panel_Audit.json`
- `outputs/BANKBEES_Common_Feature_Fold_Audit.csv`
- `outputs/BANKBEES_Common_Feature_Transfer_Metrics.csv`
- `outputs/BANKBEES_Common_Feature_Transfer_Summary.csv`
- `outputs/BANKBEES_Common_Feature_Paired_Intervals.csv`

This extension does not make the two source funds independent and does not
create additional BANKBEES events. Its contribution is to test the classifiers
on a different benchmark and remove dependence on sparse fold-specific tuning
through locked reference models.
