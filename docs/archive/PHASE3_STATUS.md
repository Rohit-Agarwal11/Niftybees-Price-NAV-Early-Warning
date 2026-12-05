# Phase 3 manuscript and evidence integration

Phase 3 converts the verified Phase 2 evidence into the definitive two-column manuscript. The analytical design remains frozen; no result was selected by editing the label, folds or test years.

## Completed

- Reconciled every central manuscript value with machine-readable output.
- Corrected the stale NIFTYBEES source counts in the previous PDF: 1,456 market rows, 1,451 official NAV rows and 1,446 complete rows.
- Added automated assertions for both ETF sample counts, both headline mean PR-AUC values and the current-information-only queue.
- Added the two-fund paired block-bootstrap table, validation-event counts, corrected delayed-NAV table, ex-ante workload drift, tuning fragility, calibration, explanation, feature ablation and dislocation-magnitude interpretation.
- Replaced the labelled-sample-only 210/142 queue as the primary operational statement with the current-information-only 213/145 replay; the former remains a separately labelled comparison.
- Added explicit boundaries between retrospective ranking, deployable past-only cutoffs and fallback stress testing.
- Added author emails, verified repository URL and first-person responsible-AI declaration.
- Compiled and visually inspected all pages of `paper/main.pdf`.

## Residual limits that must remain in the submission

- Actual observation-level historical NAV release timestamps were not available. The 11 p.m. cutoff is a regulatory operating assumption, and the delay experiment is a scenario test.
- Only two broad-market NIFTY 50 ETFs are studied.
- Some validation/test years contain few events; model tuning and fold comparisons remain uncertain.
- No spreads, executable prices, order book, market impact, taxes, creation-unit constraints or authorised-participant inventory are modelled.
- Source-data redistribution rights require final review. Where permission is absent, publish access instructions, code and aggregate outputs rather than restricted raw files.
- A full fresh-environment retuning run should still be completed before claiming independent clean reproduction.

## Submission files

- `paper/main.pdf` — definitive Phase 3 manuscript.
- `paper/phase3_main.tex` — LaTeX source.
- `outputs/Phase3_Evidence_Audit.json` — central numerical assertions.
- `docs/archive/PHASE3_REVIEW_RESPONSE.md` — point-by-point response.
- `docs/archive/PHASE3_RUBRIC_AUDIT.md` — criterion-level readiness assessment.

