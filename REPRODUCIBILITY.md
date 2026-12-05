# Reproducibility

## Install pinned dependencies and run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python run_all.py --verify-only  # saved-output checks
python run_all.py --supplement-only  # rerun the new analyses
python run_all.py  # complete analytical rebuild
```

The complete rebuild also regenerates the sparse-event stability outputs with script 37. Script 36 is excluded by design: it records a real NAV retrieval observation at the time an operator runs it and must never be populated with invented historical timestamps. Script 38 runs in every mode and verifies the Phase 6 outputs, operational log schema and manuscript metadata.

| Phase 6 claim or control | Reproduction evidence |
|---|---|
| Quarterly event sparsity | `outputs/Sparse_Event_Quarterly_Audit.csv` |
| Leave-one-test-year-out rank stability | `outputs/Sparse_Event_Leave_One_Year_Out.csv` |
| Prospective NAV availability | `scripts/36_record_nav_availability.py`, `data/raw/NAV_Availability_Log_Template.csv` |
| Third-ETF pre-specification | `docs/THIRD_ETF_EXTENSION_PROTOCOL.md` |
| Phase 6 assertions | `scripts/38_verify_phase6_improvements.py` |
| Continuous-gap effects | `outputs/Continuous_Gap_Effects.csv` |
| Assumed-friction screens | `outputs/Assumed_Friction_Stress.csv` |
| Continuous-gap assertions | `scripts/40_verify_cost_continuous_gap.py` |
| Common-feature classifier transfer | `scripts/49_build_common_feature_panels.py`, `scripts/50_bankbees_classifier_transfer.py` |
| Transfer assertions | `scripts/51_verify_common_feature_transfer.py` |

The workflow rebuilds the merged panel, constructs leakage-safe next-day
labels, trains the baseline and classifier models, runs purged walk-forward
validation, moving-block bootstrap uncertainty, label sensitivity,
alert-budget evaluation, feature ablation, temporal-shift diagnostics,
dislocation-size analysis, delayed-NAV timing stress and supplementary gradient
boosting, validation-locked and rolling-252 online alert policies, sparse-event
tuning sensitivity, and regenerates report figures.
It then normalizes the separately downloaded SBI ETF market and AMFI NAV
records, applies the frozen design, evaluates its past-only alert policy, builds
the contemporaneous one-review-per-day queue, reproduces BANKBEES rule and
common-feature classifier transfer evidence, and runs all checks. The old PDF
generators are intentionally excluded; `paper/main.pdf` is the final compiled
manuscript and `paper/phase3_main.tex` is its Overleaf source.

## Notebook route

Open `notebooks/ETF_Project_Complete_Steps_1_to_8.ipynb` from the repository root and run all cells in order. The notebook contains the complete analysis for inspection.

## Expected core checks

- Market rows: 1,456
- NAV rows: 1,451
- Complete analysis rows: 1,446
- Leakage-safe modeling rows: 1,185
- Total abnormal events: 80
- Frozen 2026 test events: 34
- 2026 PR-AUC: current gap ratio 0.290; logistic regression 0.267; decision tree 0.206; random forest 0.202; historical prevalence 0.159
- Alerted versus non-alerted mean next-session gap: 18.49 versus 12.49 bps
- Corrected delayed-NAV mean PR-AUC (gap ratio / logistic / tree / forest): NIFTYBEES 0.1600 / 0.1463 / 0.1102 / 0.1535; SBI 0.1159 / 0.1306 / 0.0978 / 0.1225. Script 31 supersedes the legacy script 16 scenario.
- Gradient-boosting mean PR-AUC: 0.145
- Adaptive rolling-252 gap-ratio policy: 108 alerts, 29 events found, 26.9% precision and 44.6% recall
- Validation-locked gap-ratio policy: 156 alerts and 35 events found
- Two-event validation fold: 12 random-forest configurations within 0.01 PR-AUC of the best
- SBI ETF raw market rows: 1,456; official NAV rows: 1,461
- SBI ETF complete/model rows: 1,446/1,185; primary events: 75
- SBI ETF mean PR-AUC: gap ratio 0.189; logistic 0.129; tree 0.106; forest 0.128
- Two-ETF queue: 142 review dates, 31 captured events, 21.8% precision and 24.4% event recall
- Common-feature panels: 1,185 observations for each ETF and 24 shared predictors
- BANKBEES external-transfer mean PR-AUC: gap ratio 0.227; locked forest 0.213; transferred logistic regression 0.201
- Source-only transfer validation events: 7, 49 and 12

All dates are chronological. Features use information available at date *t* or earlier; the outcome is defined for the next market date. Fixed seeds and tuning grids are stored in `config/project_config.json` and the numbered scripts.

The completed-fold 5%, 10% and 20% budgets are retrospective ranking
diagnostics. Deployable daily decisions are reproduced by
`scripts/20_online_alert_policy.py`, which uses validation scores or the most
recent up to 252 past scores and never uses future test scores or labels to set a
cutoff.

Historical NAV publication timestamps are unavailable in the supplied source
data. `docs/NAV_AVAILABILITY_AND_FALLBACK.md` defines the operational cutoff,
fallback behavior and prospective retrieval log without inventing historical
timestamps.

## Final paper evidence map

| Paper item | Output |
|---|---|
| Table 1 | `outputs/modeling_dataset_summary.json`; `outputs/SBINIFTY50_Data_Preparation_Audit.json` |
| Table 2 | `outputs/ETF_Walk_Forward_Metrics.csv`; `outputs/SBINIFTY50_Walk_Forward_Metrics.csv` |
| Table 3 | the same two walk-forward metric files |
| Table 4 | `outputs/ETF_Online_Alert_Model_Summary.csv`; `outputs/SBINIFTY50_Online_Alert_Model_Summary.csv` |
| Two-ETF queue paragraph | `outputs/multi_etf_capacity_policy_results.json`; `outputs/Multi_ETF_Capacity_Policy_Yearly.csv` |
| BANKBEES common-feature transfer | `outputs/BANKBEES_Common_Feature_Transfer_Summary.csv`; `outputs/BANKBEES_Common_Feature_Paired_Intervals.csv` |

Exact numerical reproduction requires the versions pinned in
`requirements.txt`. A full clean run retunes all original robustness grids and
both ETF walk-forward analyses; expect tens of minutes on a typical laptop.

## Supplementary evidence map

| Evidence | Script / output |
|---|---|
| SBI paired uncertainty | 28 / `SBI_Paired_Bootstrap_Results.csv` |
| Queue selection and SBI tuning | 29 / original queue and tuning CSVs |
| Both classifier cutoff replays | 30 / both daily policy CSVs |
| Corrected delayed-NAV scenario | 31 / `Corrected_NAV_Delay_{Metrics,Predictions,Summary}.csv` |
| Current-only workload sensitivity | 32 / `Current_Only_Workload_{Panel,Summary}.csv` |
| Features, targets and rules | 33 / both model and master CSVs |
| Supplementary output consistency | 34 / corrected results and queue |

The legacy script 16 and its outputs remain for historical reproducibility of script 05, not as the current substantive delay result. The notebook retains the historical analysis. The current-only replay does not impute missing target outcomes. Numerical dependencies matched the supplied runtime; PyMuPDF was 1.26.7 rather than 1.26.6 (not used in the supplemental numerical experiments). A new package installation and a signed-out clone are not established by these checks.

## Phase 4 clean-clone execution

On 3 December 2026, the public merged `main` branch was cloned into a new directory. Both `python run_all.py --verify-only` and the unqualified full pipeline completed with exit code 0. The full log is `logs/phase4_full_clean_run.txt`. This was a clean repository checkout using the available Python runtime; dependencies were not newly installed into a separately provisioned operating-system environment.
