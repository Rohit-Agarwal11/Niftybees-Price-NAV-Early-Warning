# Phase 5 final-submission audit

Date: 3 December 2026

## Release identity

- Repository: https://github.com/Rohit-Agarwal11/Niftybees-Price-NAV-Early-Warning
- Audited base commit: `e1aeb5328d47789feb6afc2dbff2b5947d87f13c`
- Submission file: `paper/main.pdf`
- SHA-256: `61075d5b2a92fdeb06d49aceb31db8b130f351552caa571c2325a3c1f514a291`
- PDF format: A4, four pages, two columns, 10-point main text.
- The `paper/` directory contains one submission PDF and one matching LaTeX source file.

## Checks passed

1. The PDF contains the final two-ETF title, all three verified GIM email addresses and the live GitHub URL.
2. No placeholder text, draft instructions or unfilled repository/email fields remain.
3. The GitHub URL is an active PDF hyperlink.
4. The main paper values agree with `outputs/Phase3_Evidence_Audit.json`: NIFTYBEES/SBI mean gap-ratio PR-AUC 0.233267/0.189016; 1,418 current-only scores; 213 candidates; 145 review dates; 31 captured known events.
5. The manuscript distinguishes retrospective top-budget ranking from past-only alert cutoffs and the current-information-only capacity queue.
6. It states that the delayed-NAV analysis is a fallback stress test because observation-level historical release timestamps were unavailable.
7. It reports paired moving-block uncertainty, sparse validation-event counts, calibration and the one-event limitation under the 97.5th-percentile sensitivity label.
8. It avoids describing basis-point dislocation differences as returns or executable profits.
9. The public clean clone passed both `python run_all.py --verify-only` and the complete `python run_all.py` pipeline.
10. The SEBI master-circular date, SBI AMFI scheme code/ISIN and cited Indian ETF page ranges were checked against publisher records.

## Corrections made in Phase 5

- Updated `CITATION.cff` from the obsolete single-ETF title to the exact final two-ETF title and release metadata.
- Expanded `docs/source_register.csv` to include the SBI market series, SBI NAV, SBI Scheme Summary Document and SEBI timing reference.
- Added `.github/workflows/reproducibility.yml` so a clean GitHub runner installs the pinned dependencies and executes `python run_all.py --verify-only`.
- Updated the final submission checklist with the exact PDF checksum and Phase 5 checks.

## Remaining limitations to state honestly

- Historical observation-level NAV publication timestamps were not obtained. The paper correctly treats the 11 p.m. rule as an operating assumption and the preceding-NAV analysis as a stress scenario.
- Both ETFs track the NIFTY 50 TRI. The second issuer tests fund-level transfer but does not establish transfer to another asset class or benchmark.
- Several validation/test folds contain few events, so tuned hyperparameters and small model differences remain uncertain.
- Bid-ask spreads, transaction costs, creation-unit constraints and authorized-participant inventory are unavailable; no profit or arbitrage claim is supported.
- The four-page layout is readable at normal zoom, but chart annotations are smaller than the 10-point body text. This is a cosmetic risk rather than a claim or reproduction defect.
- Redistribution rights for official raw source files should remain under review. The repository provides official access instructions and warns users to follow NSE/AMFI terms.

## Submission decision

The paper and repository are internally aligned and ready for final submission after the Phase 5 pull request is merged and its GitHub Actions verification is green. A score of 29/30 cannot be promised; the remaining deductions are driven mainly by unavailable historical timestamps, same-index external validation and sparse events rather than missing implementation.
