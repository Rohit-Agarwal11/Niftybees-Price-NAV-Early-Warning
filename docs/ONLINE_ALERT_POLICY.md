# Ex-Ante Online Alert Policy

## Purpose

The retrospective fixed-budget analysis ranks every date after a test fold is
complete. It remains a useful diagnostic of ranking quality, but it is not a
deployable daily alert rule because a monitoring desk cannot know the future
test-year score distribution.

The online analysis therefore evaluates two policies that use no future test
scores and no test labels when setting a cutoff.

## Policies

### Validation-locked cutoff

Before a test year begins, the cutoff is fixed at the empirical 90th percentile
of scores in the immediately preceding validation year. A date is alerted only
when its score strictly exceeds the cutoff. The strict rule avoids treating all
tied scores as alerts for discrete tree models.

### Adaptive rolling-252 cutoff

For each test date, the cutoff is the empirical 90th percentile of the most
recent up to 252 scores available before that decision. The history begins with the
validation year and is then updated using earlier test-date scores. Outcomes
are never used to update the cutoff.

## Gap-ratio results

| Test year | Policy | Alerts | Alert rate | Drift from 10% | Events found | Precision | Recall |
|---|---|---:|---:|---:|---:|---:|---:|
| 2024 | Validation-locked | 68 | 28.1% | +18.1 pp | 16 of 26 | 23.5% | 61.5% |
| 2025 | Validation-locked | 4 | 1.6% | -8.4 pp | 1 of 5 | 25.0% | 20.0% |
| 2026 | Validation-locked | 84 | 39.3% | +29.3 pp | 18 of 34 | 21.4% | 52.9% |
| 2024 | Adaptive rolling-252 | 50 | 20.7% | +10.7 pp | 14 of 26 | 28.0% | 53.8% |
| 2025 | Adaptive rolling-252 | 9 | 3.7% | -6.3 pp | 1 of 5 | 11.1% | 20.0% |
| 2026 | Adaptive rolling-252 | 49 | 22.9% | +12.9 pp | 14 of 34 | 28.6% | 41.2% |

Pooled across the held-out folds, the adaptive gap-ratio policy issues 108
alerts (15.4% of dates), detects 29 of 65 events, and records 26.9% precision
and 44.6% recall. Alerted dates have a mean next-session absolute dislocation
of 17.42 basis points.

## Interpretation

The adaptive policy reduces the maximum absolute annual workload drift from
29.3 percentage points to 12.9 percentage points, but it does not hold the
alert rate at exactly 10%. This is evidence of material score-distribution
shift, especially in 2025 and 2026. The online policy is operationally valid;
the retrospective top-10% analysis is retained only as a common-capacity
ranking diagnostic.

## Reproducible files

- `scripts/20_online_alert_policy.py`
- `outputs/ETF_Online_Alert_Daily.csv`
- `outputs/ETF_Online_Alert_Fold_Summary.csv`
- `outputs/ETF_Online_Alert_Model_Summary.csv`
- `outputs/online_alert_policy_results.json`
- `figures/ETF_Online_Alert_Workload.png`

The three folds initialize with 243, 242 and 246 validation scores respectively. Script 32 adds a current-only continuous-history replay: 145 reviews, two unknown reviewed outcomes, 31/143 known precision and 31/127 known recall. The original 142-review labelled-sample replay remains a separate comparison.
