# An Explainable Early-Warning System for ETF Price–NAV Dislocations

## A Leakage-Controlled Three-ETF Study

This repository reproduces the final paper on next-trading-day warnings of
unusually large differences between an ETF closing price and its official net
asset value (NAV). NIFTYBEES is the development fund, SBI ETF Nifty 50 is a
separately sourced same-benchmark replication, and BANKBEES is the
prespecified sector-index external validation. Every NSE and AMFI identity is
reconciled before analysis.

The project is an **early-warning and risk-monitoring study**. It does not claim a risk-free arbitrage opportunity and is not an investment recommendation.

## Primary research question

Do complex machine-learning models provide more reliable next-trading-day
warnings of abnormal ETF price–NAV dislocations than a transparent current-gap
rule, and does the transparent result transfer across issuers and to a
different benchmark under a frozen design?

### Correlated two-ETF replication finding

The complete NIFTYBEES design was frozen and applied to separately sourced SBI
ETF Nifty 50 files. This is not independent evidence: across 702 shared test
dates, absolute next-day gaps have Pearson correlation **0.800** and Spearman
correlation **0.642**; **40 of 65** NIFTYBEES events coincide with SBI events,
versus **5.74** expected under independence. The
second panel contains **1,185** leakage-safe observations and **75** events.
Across the same 2024–2026 folds, the current gap-to-threshold ratio again has
the highest mean PR-AUC: **0.189**, versus **0.129** logistic regression,
**0.106** decision tree and **0.128** random forest. The corresponding
NIFTYBEES means are **0.233**, **0.169**, **0.156** and **0.184**.

The SBI ETF NSE symbol changed from `SETFNIF50` to `SBINIFTY50` on the supplied
history. Script 22 retains both source symbols and maps them to the verified
AMFI identity: scheme code `135106`, ISIN `INF200KA1FS1`.

### Prespecified third-ETF external-validation finding

BANKBEES is reconciled as NSE symbol `BANKBEES`, AMFI scheme `140087`, ISIN
`INF204KB15I9`, and NIFTY BANK benchmark. The leakage-safe rule panel contains
1,187 forecasts and 68 events; the untouched 2024–2026 tests contain 704
forecasts and 56 events. The current gap ratio records mean PR-AUC **0.226**,
versus **0.083** prevalence, **0.221** absolute gap and **0.125** persistence.
Paired moving-block intervals separate the ratio from prevalence and
persistence but include zero against the absolute-gap rule. The NSE quote
exports omit delivery fields, so BANKBEES is used for frozen-rule validation;
classifier delivery inputs are neither imputed nor silently removed. Complete
results are in `docs/THIRD_ETF_RESULTS.md`. The protocol was committed on
4 December 2026, before results, in commit [`d4ba691`](https://github.com/Rohit-Agarwal11/Niftybees-Price-NAV-Early-Warning/commit/d4ba691).

### Common-feature classifier transfer

A separate post-hoc robustness extension removes only the unavailable delivery
percentage and constructs the same 24 benchmark-generic predictors for all
three funds. Classifiers are trained and tuned only on earlier NIFTYBEES and
SBI ETF observations, then frozen and tested on BANKBEES. Source validation
contains 7, 49 and 12 events across the three folds. Common-schema filtering
reduces the BANKBEES test set from 704 to 702 forecasts, explaining why the
ratio's rounded mean changes from **0.226** to **0.227**. Mean BANKBEES PR-AUC is
**0.227** for the gap ratio, **0.213** for the tuning-free locked forest and
**0.201** for transferred logistic regression. Paired intervals for logistic
and forest comparisons against the ratio include zero. See
`docs/COMMON_FEATURE_CLASSIFIER_TRANSFER.md` and scripts 49–51.

### Three-ETF capacity and magnitude finding

The past-only three-ETF replay produces **314 candidates on 198 review dates**
under a one-review-per-date cap and captures 37 of 183 ETF events. Across all
**2,108** held-out ETF dates, adaptive alerted outcomes have next-session
absolute gaps **5.05 basis points** larger than non-alerted outcomes (95%
moving-block interval **2.01–8.14**). Assumed-friction exceedance remains a
screening sensitivity, not cost, return, or executable profit.

### Contemporaneous capacity-policy finding

Each ETF first applies its own cutoff using up to 252 past scores only. If
both funds qualify on a date, a one-review-per-day queue selects the larger
score relative to its own cutoff. The strict current-information replay creates
**213 ETF candidates on 145 review dates**, including two reviewed outcomes
that are still unknown at the data boundary. It captures 31 of 127 known
ETF-events, with **21.7% known-outcome precision** and **24.4% event recall**.
The earlier labelled-sample replay (210 candidates/142 dates) is retained only
as a distinct historical comparison. These are monitoring outcomes, not
executable trading profits.

The second-review extension evaluates prediction, model complexity, calibration, operational alert utility and temporal stability. The additional analyses are governed by `docs/ANALYSIS_PLAN_V2.md` and are reported whether or not they improve the headline result.

### Walk-forward finding

Across three purged, subsequent-year test folds, the current gap-to-threshold ratio records the highest mean PR-AUC of **0.233**, wins two folds and produces mean alert precision of **26.8%** under a 10% review budget. Random forest is validation-selected in all three folds but wins no subsequent test fold. Complete results are in `docs/WALK_FORWARD_RESULTS.md`.

### Uncertainty finding

A paired moving-block bootstrap with 2,000 valid resamples gives the gap ratio a mean PR-AUC interval of **0.160–0.349**. Its paired advantage over the decision tree is **0.078** with a 95% interval of **0.019–0.168**. Paired intervals against logistic regression and random forest include zero, so superiority over those classifiers is not established at the 95% level. The conclusion is unchanged with 10-observation blocks. Complete results are in `docs/BOOTSTRAP_UNCERTAINTY_RESULTS.md`.

### Label-sensitivity finding

The exact PR-AUC winner changes with the rolling event threshold: random forest leads at the 90th percentile by **0.010**, the gap ratio leads at the primary 95th percentile, and random forest leads the sparse 97.5th-percentile case by **0.002**. That final margin should be treated as noise because the 2025 test fold contains only one positive event under the 97.5th-percentile label. The gap ratio nevertheless has higher mean precision, recall and lift at the 10% alert budget under all three rolling definitions. Fixed 0.50% and 1.00% labels contain only 12 and 2 events and are infeasible for the prespecified walk-forward comparison. Complete results are in `docs/LABEL_SENSITIVITY_RESULTS.md`.

### Alert-budget finding

The current gap ratio has the highest pooled precision at every prespecified
retrospective review capacity. Precision is **29.7%**, **26.4%** and **19.0%**
at 5%, 10% and 20% budgets, while recall rises from **16.9%** to **29.2%**
and **41.5%**. This completed-fold ranking remains a common-capacity diagnostic;
it is not the deployed daily alert policy. Tied scores are handled through
expected selection within the tie rather than arbitrary row order. Complete
results are in `docs/ALERT_BUDGET_RESULTS.md`.

### Ex-ante online-policy finding

Two deployable policies use no future test scores or labels. A
validation-locked gap-ratio cutoff produces 156 alerts and detects 35 of 65
events, but its annual workload ranges from 1.6% to 39.3%. An adaptive cutoff
based on up to the most recent 252 past scores reduces the maximum absolute annual
workload drift from 29.3 to 12.9 percentage points. It issues 108 alerts
(15.4% of held-out dates), detects 29 events, and records 26.9% precision and
44.6% recall. Complete results are in `docs/ONLINE_ALERT_POLICY.md`.

### Tuning-sensitivity finding

Hyperparameter selection is fragile when validation contains only two or five
events. In the two-event fold, 12 of 36 random-forest configurations lie within
0.01 PR-AUC of the selected configuration and three tie for the best value. In
the five-event fold, three of four logistic specifications lie within 0.01 of
the best. Complete results are in `docs/TUNING_SENSITIVITY_RESULTS.md`.

### Feature-ablation finding

Adding NIFTY 50 and India VIX variables raises logistic-regression mean walk-forward PR-AUC from **0.153 to 0.195**, with improvement in all three test folds. Liquidity variables do not provide consistent incremental gains across classifiers. The best random-forest specification uses all 25 predictors and reaches **0.184**, while the transparent current gap-ratio reference remains higher at **0.233**. Complete results are in `docs/FEATURE_ABLATION_RESULTS.md`.

### Temporal-shift finding

Abnormal-event prevalence changes from **10.7% in 2024 to 2.0% in 2025 and 15.9% in 2026**. Median validation-to-test predictor PSI is 0.141, 0.191 and 0.222, while validation-locked 10% cutoffs produce only 0.0%–5.3% alerts in 2025 but 22.9%–39.3% in 2026. Model ranking and probability calibration change materially with these regimes, supporting H4 and favouring capacity-based ranking with ongoing drift monitoring. Complete results are in `docs/TEMPORAL_SHIFT_RESULTS.md`.

### Operational magnitude and robustness findings

At the primary 10% gap-ratio budget, alerted dates have a mean next-session
absolute dislocation of **18.49 bps**, compared with **12.49 bps** on
non-alerted dates. The difference is **6.00 bps** with a stratified-bootstrap
95% interval of **2.84–9.45 bps**. In the corrected previous-complete-NAV stress test, NIFTYBEES mean PR-AUC is 0.160 (gap ratio), 0.146 (logistic), 0.110 (tree), and 0.154 (forest). SBI means are 0.116, 0.131, 0.098, and 0.122 respectively. Timely NAV availability matters; the SBI logistic point ranking leads under delay, but delayed-regime superiority has not been established. Script 31 supersedes script 16 for substantive delayed-NAV interpretation. A validation-tuned histogram gradient-boosting
model reaches only **0.145 mean PR-AUC**, below the original gap ratio's
**0.233**. Complete results are in `docs/ROBUSTNESS_AND_OPERATIONAL_RESULTS.md`.

## Phase 1/2 verified evidence (supersedes older delayed-NAV interpretation)

- Both ETFs: 2,370 modelling rows, 59,250 reconstructed features, 5,616 transparent-rule cutoff checks and 8,424 classifier-policy rows; all passed.
- SBI paired block bootstrap (2,000 valid draws at each of five and ten observations): individual 95% intervals exclude zero only for gap-ratio versus decision tree. See `outputs/SBI_Paired_Bootstrap_Results.csv`.
- Current-information-only continuous-history replay: 1,418 ETF-date scores, 213 candidates, 145 review dates, two reviewed unknown outcomes, 31/143 known-outcome precision (21.68%), 31/127 known-event recall (24.41%). This differs from the original labelled-sample queue (142 reviews) in both eligibility and history policy. Neither is a live deployment.
- Actual historical NAV publication timestamps are unavailable; the 11 p.m. IST cutoff remains a regulatory-based operating assumption. Script 31 is a scenario test, not a measured delay frequency.
- `python run_all.py --verify-only` checks saved evidence; `python run_all.py --supplement-only` regenerates the supplement. The full command performs analytical reproduction, not PDF generation. See `docs/archive/PHASE1_VERIFICATION.md` and `REPRODUCIBILITY.md`.
- `paper/main.pdf` is the Phase 3 manuscript; `paper/phase3_main.tex` is its Overleaf-ready source.

## Phase 4 release verification

The manuscript release is published on `main`. A public single-branch clone of the merged commit completed both `python run_all.py --verify-only` and the unqualified full retuning workflow with exit code 0. The full run rebuilt the datasets, all primary and robustness analyses, the ETF pipelines, corrected delayed-NAV evidence and final assertions. See `docs/archive/PHASE4_RELEASE_STATUS.md` and `logs/phase4_full_clean_run.txt`. This verifies a clean checkout in the available runtime; it does not claim an independently installed operating system or package environment.

## Phase 6 limitation reduction

Phase 6 adds evidence and operating controls without changing the frozen primary models or labels:

- `scripts/36_record_nav_availability.py` prospectively records actual NAV retrieval time, current/fallback/missing status, scheme identity and source-file hash. It is intentionally not run by `run_all.py` because it requires a real contemporaneous observation.
- The git-ignored `data/operational/NAV_Availability_Log.csv` was initialized on 5 December 2026 with zero completed trading-day observations. Only contemporaneously observed retrievals may be appended; the empty file is not presented as availability evidence. The public activation boundary is recorded in `docs/NAV_RELEASE_LOGGING_STATUS.md`.
- `scripts/37_sparse_event_stability.py` decomposes the untouched annual predictions by quarter and tests leave-one-test-year-out ranking stability. Three of twelve quarters per fund have at most one event; the gap ratio remains the mean PR-AUC leader in all six leave-one-year-out comparisons.
- `scripts/38_verify_phase6_improvements.py` checks those outputs, the NAV log contract, manuscript metadata, required protocols and placeholders.
- The manuscript figures are generated at the actual IEEE single-column width, and the paper includes the sparse-event interpretation and prospective NAV-logging boundary.
- `docs/THIRD_ETF_EXTENSION_PROTOCOL.md` pre-specified BANKBEES as the preferred next benchmark extension. The subsequently obtained official files were identity-reconciled before the frozen rule and operating policy were evaluated; results are documented in `docs/THIRD_ETF_RESULTS.md`.

See `docs/archive/PHASE6_LIMITATION_REDUCTION.md` for the limitation-to-evidence map. Exact archived results require the pinned versions in `requirements.txt`; a complete retuning run can take tens of minutes on a typical laptop.

### Continuous-gap and assumed-friction robustness

Script 39 evaluates the deployable adaptive Current Gap Ratio policy on all 1,404 untouched 2024–2026 ETF test observations. Alerted dates have mean next-session absolute gaps 5.09 bps larger than non-alerted dates for NIFTYBEES (95% moving-block interval 2.12–8.13) and 6.35 bps larger for SBI ETF (2.26–10.94). The date-clustered moving-block pooled difference is 5.69 bps (2.48–9.22), with a pooled score–gap Spearman correlation of 0.253.

At an assumed 20-bps friction screen, 31.4% of adaptive alerted outcomes exceed the threshold versus 12.8% of non-alerted outcomes. This is a screening diagnostic, not an observed transaction cost, return or executable profit; trade direction, spreads, depth, latency, taxes and realized execution prices are unavailable. See `docs/COST_AND_CONTINUOUS_GAP_RESULTS.md` and run `python scripts/40_verify_cost_continuous_gap.py`.

## Final sample

| Stage | Observations |
|---|---:|
| NIFTYBEES market rows | 1,456 |
| Official AMFI NAV rows | 1,451 |
| Complete merged observations | 1,446 |
| Leakage-safe modelling observations | 1,185 |
| Abnormal next-day events | 80 |
| SBI ETF market rows | 1,456 |
| SBI ETF official AMFI NAV rows | 1,461 |
| SBI ETF complete merged observations | 1,446 |
| SBI ETF leakage-safe modelling observations | 1,185 |
| SBI ETF abnormal next-day events | 75 |
| BANKBEES market rows | 1,456 |
| BANKBEES official AMFI NAV rows | 1,451 |
| BANKBEES complete merged observations | 1,446 |
| BANKBEES rule-validation observations | 1,187 |
| BANKBEES abnormal next-day events | 68 |

Study period: **1 January 2021 to 16 November 2026**.

## Models and headline results

The primary code compares a transparent current-gap rule with logistic
regression, a bounded decision tree and a random forest. A supplementary,
validation-tuned histogram gradient-boosting model closes the original
proposal comparison without changing the frozen label or folds. Hyperparameters
are selected using prior-year validation data; each subsequent test fold remains
untouched until selection is complete.

| Model | Test PR-AUC | Test ROC-AUC | Test Brier score |
|---|---:|---:|---:|
| Historical prevalence | 0.159 | 0.500 | 0.144 |
| Current-gap rule | **0.290** | **0.642** | Not applicable |
| Logistic regression | 0.267 | 0.543 | **0.134** |
| Decision tree | 0.206 | 0.605 | 0.152 |
| Random forest | 0.202 | 0.599 | 0.162 |

Random forest achieved the highest validation PR-AUC and was therefore the validation-selected classifier, but it did not retain that advantage in the untouched test period. Under a 10% test alert budget, the current-gap rule issued 22 alerts and identified 8 of 34 abnormal events (36.4% precision; 23.5% recall).

## Repository structure

```text
config/                 Project parameters and split dates
data/processed/         Official cleaned inputs and reproducible analytical datasets
data/raw/README.md      Exact download instructions for the original official sources
docs/                   Methodology, source register, data dictionary and model card
figures/                Figures used in the report
outputs/                Audit workbooks, row-level predictions and model results
paper/                  Submitted PDF
scripts/                Numbered end-to-end analysis scripts
notebooks/              Complete Steps 1–8 Jupyter workflow
```

## Quick reproduction

Python 3.11 or 3.12 is recommended.

Exact numerical reproduction requires the package versions pinned in
`requirements.txt`; newer library versions can change floating-point results,
tie handling or model defaults. The full `run_all.py` workflow retunes all
models across the walk-forward, label-sensitivity and feature-ablation grids,
so expect a runtime of tens of minutes on a typical laptop. Runtime varies with
CPU core count and available memory.

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python run_all.py
```

The final command executes these steps:

1. Merge and audit the four cleaned official inputs.
2. Construct the rolling 252-observation label and leakage-safe features.
3. Tune and compare the three primary classifiers using chronological validation.
4. Recreate the report figures.
5. Run the prespecified walk-forward and paired block-bootstrap analyses.
6. Test label sensitivity, alert budgets, feature groups and temporal shift.
7. Test dislocation magnitude, delayed-NAV timing and gradient boosting.
8. Evaluate validation-locked and rolling past-score online alert policies.
9. Quantify tuning sensitivity under sparse validation events.
10. Rebuild the SBI ETF panel and repeat the frozen walk-forward evaluation.
11. Run both past-only alert policies and the one-review-per-day two-ETF queue.
12. Reconcile BANKBEES, validate the frozen explainable rule, run its past-only
    policy, and build the one-review-per-day three-ETF queue.
13. Reproduce BANKBEES paired uncertainty and the three-ETF continuous-gap and
    assumed-friction diagnostics.
14. Build the common 24-feature panels, run source-only classifier transfer to
    BANKBEES and evaluate locked tuning-free models.
15. Reproduce SBI paired uncertainty, both classifier cutoff audits, corrected delayed-NAV stress and current-information-only workload replay.
16. Build and verify the paper-facing tables, charts and JSON assertions.
17. Verify the original and supplemental evidence. The manuscript is compiled separately; legacy paper builders are not executed.

The same workflow is available as
`notebooks/ETF_Project_Complete_Steps_1_to_8.ipynb`. The historical filename is
retained for stable links; its final sections now include the second ETF,
capacity queue and original verification; the new supplement is executed through run_all.py.

A successful run ends with:

```text
Requested reproduction checks completed successfully.
```

## Prediction and label design

For prediction date *t*:

```text
signed dislocation_t = 100 × (ETF close_t − NAV_t) / NAV_t
absolute dislocation_t = |signed dislocation_t|
```

An abnormal event equals 1 when the next actual NSE trading day's absolute dislocation exceeds the rolling 95th percentile of the 252 complete observations available through date *t*.

All predictor names start with `X_`; future labels start with `Y_`. Features use date *t* or earlier only. One overlapping label interval is purged at each train/validation and validation/test boundary.

## Chronological design

| Partition | Target period | Rows | Events |
|---|---|---:|---:|
| Training | 12 Jan 2022–30 Dec 2024 | 725 | 41 |
| Validation | 1 Jan–30 Dec 2025 | 246 | 5 |
| Testing | 1 Jan–16 Nov 2026 | 214 | 34 |

PR-AUC is the primary ranking metric because abnormal events are uncommon. ROC-AUC, Brier score, log loss, calibration measures and 10% alert-budget performance are reported as supporting diagnostics.

## Official data sources

- [NSE security-wise price, volume and delivery data](https://www.nseindia.com/report-detail/eq_security)
- [AMFI historical NAV download](https://www.amfiindia.com/net-asset-value/nav-download)
- [NSE Indices historical index reports](https://www.niftyindices.com/reports)
- [NSE historical index data](https://www.nseindia.com/reports-indices-historical-index-data)

The exact files, fields, identifiers and download instructions are recorded in `docs/SOURCES_AND_REFERENCES.md`, `docs/source_register.csv` and `data/raw/README.md`.

## Important data-quality decisions

- Eight special/Muhurat market sessions had an exchange record but no matching AMFI NAV.
- India VIX values for 12 February 2021 and 30 March 2021 were source-zero anomalies and were excluded from complete cases.
- The maximum retained absolute price–NAV dislocation was 3.010% on 4 June 2024.
- Scheme identity was checked using AMFI scheme code `140084`, scheme name and ISIN.
- Random seed `42` is fixed for all stochastic models.

## Interpretation

The strongest retrospective test ranking on both ETFs came from the simple
current-gap ratio. Logistic regression produced the best probability estimates
on the NIFTYBEES holdout. The second fund supports transfer across two large,
liquid NIFTY 50 ETFs; it does not establish universality across ETF categories.
The ex-ante queue shows that a live policy must tolerate and report workload
drift rather than rank a completed future period.

## Paper and supporting evidence

- [`paper/main.pdf`](paper/main.pdf): submitted paper.
- [`CHANGELOG.md`](CHANGELOG.md): dated record of repository and paper revisions.
- [`notebooks/ETF_Project_Complete_Steps_1_to_8.ipynb`](notebooks/ETF_Project_Complete_Steps_1_to_8.ipynb): complete executed workflow with saved outputs.
- [`logs/verification_summary.txt`](logs/verification_summary.txt): successful reproduction summary.
- [`outputs/ETF_Model_Comparison_Predictions_2022_to_2026.csv`](outputs/ETF_Model_Comparison_Predictions_2022_to_2026.csv): row-level holdout scores and alert flags.
- [`outputs/ETF_Walk_Forward_Predictions.csv`](outputs/ETF_Walk_Forward_Predictions.csv): row-level walk-forward predictions.
- [`outputs/ETF_Logistic_Standardized_Coefficients.csv`](outputs/ETF_Logistic_Standardized_Coefficients.csv): fold-specific standardized coefficients from each selected logistic model.
- [`docs/EXPLAINABILITY_RESULTS.md`](docs/EXPLAINABILITY_RESULTS.md): interpretation limits and the paper's coefficient-table audit trail.
- [`docs/SECOND_ETF_EXTERNAL_VALIDATION.md`](docs/SECOND_ETF_EXTERNAL_VALIDATION.md): second-fund identity, frozen-design results and joint queue audit trail.
- [`outputs/ETF_Block_Bootstrap_Intervals.csv`](outputs/ETF_Block_Bootstrap_Intervals.csv): block-bootstrap uncertainty intervals.
- [`outputs/ETF_Paired_PR_AUC_Differences.csv`](outputs/ETF_Paired_PR_AUC_Differences.csv): paired model-comparison intervals.
- [`outputs/ETF_Label_Sensitivity_Metrics.csv`](outputs/ETF_Label_Sensitivity_Metrics.csv): fold-level label-sensitivity results.
- [`outputs/ETF_Alert_Budget_Fold_Metrics.csv`](outputs/ETF_Alert_Budget_Fold_Metrics.csv): fold-level 5%, 10% and 20% alert results.
- [`outputs/ETF_Feature_Ablation_Deltas.csv`](outputs/ETF_Feature_Ablation_Deltas.csv): PR-AUC, Brier-score and alert-precision changes relative to gap history.
- [`outputs/ETF_Temporal_Shift_Calibration.csv`](outputs/ETF_Temporal_Shift_Calibration.csv): Brier score, calibration intercept/slope and five-bin ECE.
- [`outputs/ETF_Temporal_Shift_Locked_Alerts.csv`](outputs/ETF_Temporal_Shift_Locked_Alerts.csv): validation-locked cutoff performance and test alert rates.
- [`outputs/ETF_Dislocation_Size_by_Alert.csv`](outputs/ETF_Dislocation_Size_by_Alert.csv): next-session gap magnitude on alerted and non-alerted dates.
- [`outputs/ETF_NAV_Timing_Stress_Summary.csv`](outputs/ETF_NAV_Timing_Stress_Summary.csv): walk-forward results when only the preceding trading date's NAV is available.
- [`outputs/ETF_Gradient_Boosting_Metrics.csv`](outputs/ETF_Gradient_Boosting_Metrics.csv): validation-tuned histogram gradient-boosting results.
- [`outputs/ETF_Online_Alert_Daily.csv`](outputs/ETF_Online_Alert_Daily.csv): date-level locked and adaptive ex-ante decisions and cutoffs.
- [`outputs/ETF_Online_Alert_Fold_Summary.csv`](outputs/ETF_Online_Alert_Fold_Summary.csv): realized workload drift, precision and recall by fold.
- [`outputs/ETF_Tuning_Sensitivity.csv`](outputs/ETF_Tuning_Sensitivity.csv): validation event counts, near-best configurations and reference comparisons.
- [`outputs/model_results.json`](outputs/model_results.json): machine-readable metrics, tuning results, calibration and feature explanations.

### Final paper-table reproduction map

| Paper table | Reproducible repository evidence |
|---|---|
| Table 1 — reconciled samples | `outputs/modeling_dataset_summary.json` and `outputs/SBINIFTY50_Data_Preparation_Audit.json` |
| Table 2 — purged fold event counts | `outputs/ETF_Walk_Forward_Metrics.csv` and `outputs/SBINIFTY50_Walk_Forward_Metrics.csv` |
| Table 3 — mean test PR-AUC | the two `*_Walk_Forward_Metrics.csv` files |
| Table 4 — past-only adaptive policy | `outputs/ETF_Online_Alert_Model_Summary.csv` and `outputs/SBINIFTY50_Online_Alert_Model_Summary.csv` |

The paragraph below Table 4 maps to
`outputs/Multi_ETF_Capacity_Policy_Yearly.csv` and
`outputs/multi_etf_capacity_policy_results.json`.

## AI-use disclosure

The authors used ChatGPT (OpenAI) to assist with research design, methodological development, literature discovery, mathematical verification, code drafting, data-analysis checks, interpretation of results, language editing and manuscript formatting. The authors independently reviewed the cited sources, verified fund identities, executed the code, reconciled reported values with saved outputs and approved the final interpretation. The authors reviewed and validated the AI-assisted work and take full responsibility for its accuracy, integrity and originality. No confidential personal data were supplied to the tool.

## Authors

- Ansh Kotwal — B2026006
- Anish Mayya — B2026005
- Rohit Agarwal — B2026037

Goa Institute of Management, PGDM Big Data Analytics.

## Licence and data terms

The analysis code is released under the MIT License. The included source-derived datasets remain subject to the terms of their respective publishers (NSE, NSE Indices and AMFI) and are not relicensed by this repository.


## Submitted paper and audit entry points

- Paper: [`paper/main.pdf`](paper/main.pdf)
- Complete notebook: [`notebooks/ETF_Project_Complete_Steps_1_to_8.ipynb`](notebooks/ETF_Project_Complete_Steps_1_to_8.ipynb)
- Reproduction instructions: [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md)
- Data provenance: [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md)
