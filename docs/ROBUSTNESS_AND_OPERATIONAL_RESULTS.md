# Additional robustness and monitoring evidence

These analyses were added after the primary design and therefore supplement,
rather than replace, the frozen walk-forward results. The event definition,
fold boundaries, purging rule and random seed remain unchanged.

## Size of next-session dislocations

The retrospective primary gap-ratio diagnostic flags the highest-ranked 10% of
dates separately within each completed untouched test fold. This holds review
capacity constant for comparison but is not the deployed daily alert rule. The
table measures the next-session absolute price–NAV dislocation in basis points.

| Group | Dates | Events | Mean | Median | 90th percentile | 95th percentile |
|---|---:|---:|---:|---:|---:|---:|
| Not alerted | 630 | 46 | 12.49 bps | 11.33 bps | 21.18 bps | 26.61 bps |
| Alerted | 72 | 19 | 18.49 bps | 17.20 bps | 36.56 bps | 43.34 bps |

The mean difference is **6.00 bps**. A 5,000-resample stratified
nonparametric bootstrap gives a 95% interval of **2.84 to 9.45 bps**. The
median difference is **5.87 bps**, with a 95% interval of **1.83 to 8.06 bps**.
This shows that the screen identifies larger dislocations, not merely a higher
share of binary events. The 6.00-bps estimate is a difference in the absolute
price–NAV gap. It is not a return, alpha estimate or executable profit. The
analysis does not model direction, spreads, execution prices, market impact,
taxes or creation/redemption costs.

## Corrected previous-complete-NAV stress test

The date-t ETF close and other market data are known, but NAV-dependent inputs use the preceding complete observation's official NAV. The original ETF-minus-NIFTY50 tracking-return feature is preserved. Five test rows per ETF use NAV older than the preceding market session and are flagged. Labels remain the normal-NAV retrospective outcomes. Hyperparameters are retuned on validation only.

| Model | NIFTYBEES mean PR-AUC | SBI mean PR-AUC |
|---|---:|---:|
| Current gap ratio | 0.1600 | 0.1159 |
| Logistic regression | 0.1463 | 0.1306 |
| Decision tree | 0.1102 | 0.0978 |
| Random forest | 0.1535 | 0.1225 |

Gap-ratio performance falls on both funds; logistic regression leads the SBI delayed point ranking. No delayed-regime statistical dominance or actual historical delay frequency is established. Use script 31 and `Corrected_NAV_Delay_*.csv`; script 16 and its figures are retained only as superseded legacy evidence.

## Histogram gradient boosting

A supplementary `HistGradientBoostingClassifier` was tuned on validation
PR-AUC with Brier score as the tie-breaker. The grid covers learning rates
0.05/0.10, 7/15 leaf nodes and L2 penalties 0/1.

| Test year | PR-AUC | 10% precision | Events found |
|---|---:|---:|---:|
| 2024 | 0.185 | 12.0% | 3 of 26 |
| 2025 | 0.037 | 0.0% | 0 of 5 |
| 2026 | 0.212 | 27.3% | 6 of 34 |
| **Mean** | **0.145** | **13.1%** | — |

Gradient boosting does not improve on the transparent current gap ratio's
0.233 mean PR-AUC. This closes the original proposal's model-comparison gap
without changing the central conclusion.

## Reproducible files

- `scripts/15_dislocation_size_analysis.py`
- `scripts/16_nav_timing_stress_test.py`
- `scripts/17_operational_timeline_figure.py`
- `scripts/18_gradient_boosting_comparison.py`
- `scripts/20_online_alert_policy.py`
- `scripts/21_tuning_sensitivity.py`
- `outputs/ETF_Dislocation_Size_by_Alert.csv`
- `outputs/ETF_Dislocation_Size_Bootstrap.csv`
- `outputs/ETF_NAV_Timing_Stress_Metrics.csv`
- `outputs/ETF_NAV_Timing_Stress_Summary.csv`
- `outputs/ETF_Gradient_Boosting_Metrics.csv`
- `outputs/ETF_Gradient_Boosting_Tuning.csv`
- `outputs/ETF_Online_Alert_Fold_Summary.csv`
- `outputs/ETF_Tuning_Sensitivity.csv`
- `figures/ETF_Dislocation_Size_by_Alert.png`
- `figures/ETF_NAV_Timing_Stress_PR_AUC.png`
- `figures/ETF_Operational_Timeline.png`
