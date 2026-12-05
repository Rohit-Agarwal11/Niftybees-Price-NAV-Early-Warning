# Separately sourced same-benchmark replication

## Purpose

SBI ETF Nifty 50 tests whether the NIFTYBEES result transfers to a separately
sourced fund without changing the feature set, label, folds, purge rule, tuning
grids or random seed. It is replication across issuers using separately sourced
files, but it is not independent external evidence because both ETFs track the
same benchmark and their held-out outcomes are highly correlated. It supports
transfer across issuers tracking the NIFTY 50 TRI, not across ETF categories.
BANKBEES provides the benchmark-transfer external validation.

## Identity and source audit

| Item | Verified value |
|---|---|
| Scheme | SBI ETF Nifty 50 |
| AMFI scheme code | 135106 |
| ISIN | INF200KA1FS1 |
| Historical NSE symbol | SETFNIF50 through 29-Oct-2026 |
| Current NSE symbol in supplied history | SBINIFTY50 from 30-Oct-2026 |
| Study period | 01-Jan-2021 to 16-Nov-2026 |
| Market/NAV/complete/model rows | 1,456 / 1,461 / 1,446 / 1,185 |
| Primary events | 75 |

Script 22 retains the original source symbol and adds a canonical fund identity.
Raw annual NSE CSVs and the two original AMFI Excel downloads are immutable in
`data/raw/sbinifty50_market/` and `data/raw/sbinifty50_nav/`.

## Frozen walk-forward result

| Model | Mean test PR-AUC |
|---|---:|
| Historical prevalence | 0.091 |
| Current absolute gap | 0.180 |
| Current gap ratio | **0.189** |
| Event persistence | 0.117 |
| Logistic regression | 0.128 |
| Decision tree | 0.106 |
| Random forest | 0.128 |

The current gap ratio wins the 2024 and 2026 SBI folds. The weak 2025 fold has
seven events. This replicates the NIFTYBEES mean ranking but does not establish
universal classifier inferiority.

## Past-only capacity policy

The adaptive policy uses the empirical 90th percentile of each ETF's up to 252 most
recent scores observed before the prediction date. SBI ETF produces 102 alerts,
21 true positives, 20.6% precision and 33.9% recall.

For the joint queue, each fund first applies its own past-only cutoff. When both
qualify on a date, the fund with the larger current-score-to-past-cutoff ratio is
reviewed. This reduces 210 ETF candidates to 142 review dates, captures 31 of
127 ETF-events, and records 21.8% precision and 24.4% event recall. Workload
still varies substantially by year, so the queue is a monitoring policy rather
than a fixed-capacity guarantee.

## Reproduction map

- `scripts/22_prepare_second_etf_data.py`: identity reconciliation and panel.
- `scripts/23_second_etf_external_validation.py`: frozen purged folds.
- `scripts/24_second_etf_online_policy.py`: SBI past-only alert decisions.
- `scripts/25_multi_etf_capacity_policy.py`: contemporaneous daily queue.
- `scripts/27_verify_two_etf_results.py`: paper-value assertions.
- `outputs/SBINIFTY50_Data_Preparation_Audit.json`: row and identity audit.
- `outputs/SBINIFTY50_Walk_Forward_Metrics.csv`: fold-level results.
- `outputs/Multi_ETF_One_Review_Per_Day_Queue.csv`: auditable selected dates.

Supplementary SBI paired uncertainty uses 2,000 valid circular-block resamples per block length (5 and 10); only gap ratio versus decision tree excludes zero in both individual 95% intervals. Corrected delayed-NAV means are 0.1159 gap ratio, 0.1306 logistic, 0.0978 tree and 0.1225 forest. See scripts 28 and 31.
