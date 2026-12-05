# Prespecified BANKBEES external validation

The design was committed on 4 December 2026 before BANKBEES results were
generated (commit [`d4ba691`](https://github.com/Rohit-Agarwal11/Niftybees-Price-NAV-Early-Warning/commit/d4ba691)).

The prespecified analysis below concerns the transparent rule. A later,
explicitly post-hoc common 24-feature classifier transfer is documented
separately in `docs/COMMON_FEATURE_CLASSIFIER_TRANSFER.md`.

## Source identity and coverage

- NSE symbol: `BANKBEES`
- Scheme: Nippon India ETF Nifty Bank BeES
- AMFI scheme code: `140087`
- ISIN: `INF204KB15I9`
- Benchmark: NIFTY BANK
- Period: 1 January 2021 to 16 November 2026

Six official NSE security files and six NIFTY BANK files each contain 1,456
unique dates. Exact filtering of 24 AMFI reports yields 1,451 unique scheme NAV
dates. Eight exchange dates lack a same-date NAV. They remain missing and are
excluded by the complete-case rule; no NAV is forward-filled.

The NSE quote export does not include delivery quantity or delivery percentage.
The extension therefore tests the prespecified explainable current-gap rule,
past-only policy, capacity queue and continuous outcome. It does not impute
delivery data or refit the original 25-feature classifiers on a different
feature set.

## Frozen-rule performance

The leakage-safe rule panel has 1,187 forecasts and 68 events. Its untouched
2024–2026 tests contain 704 forecasts and 56 events.

| Score | Mean test PR-AUC |
|---|---:|
| Historical prevalence | 0.083 |
| Current absolute gap | 0.221 |
| Current gap / trailing threshold | **0.226** |
| Previous-event persistence | 0.125 |

The gap-ratio fold values are 0.233, 0.050 and 0.394. The 2025 test contains
only three events, so the low point estimate is explicitly treated as sparse
period evidence.

With five-date circular moving blocks, the gap ratio minus prevalence interval
is 0.072–0.254 and gap ratio minus persistence is 0.053–0.176. The interval
against the absolute gap is −0.023–0.030. Threshold normalization therefore
does not have an established advantage over the simpler absolute gap.

## Deployable policy and three-ETF scope

The BANKBEES adaptive cutoff uses only up to 252 past scores. It produces 104
alerts and captures 22 of 56 events. Annual alert rates range from 5.7% to
20.6%, directly documenting workload drift.

Across NIFTYBEES, SBI ETF and BANKBEES, 314 ETF candidates are compressed to
198 review dates under an at-most-one-review-per-date rule. The queue captures
37 of 183 ETF events (18.7% precision; 20.2% event recall).

Across all 2,108 held-out ETF dates, adaptive alerted outcomes have next-session
absolute gaps 5.05 basis points larger than non-alerted outcomes. The paired
date moving-block interval is 2.01–8.14 basis points. At the assumed 20-bps
screen, 28.3% of alerted outcomes and 11.3% of other outcomes exceed the
threshold. These are sensitivity diagnostics, not costs, returns, or executable
profits.

## Reproduction

Run scripts 41–47 in order, or use `python run_all.py`. The source audit stores
SHA-256 hashes for every supplied file. The committed NAV CSV contains only the
exact scheme rows extracted from the large AMFI reports; users can re-download
the reports and verify them against `data/raw/bankbees_nav/source_audit.json`.
