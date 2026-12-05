## Phase 6 — limitation reduction (2026-12-03)

- Added prospective NAV availability logging with explicit fallback and suppression states; historical release times are not inferred.
- Added quarterly sparse-event auditing and leave-one-test-year-out ranking stability using the frozen held-out predictions.
- Regenerated manuscript figures at the final column width and expanded the paper with the new diagnostics and operating boundary.
- Added data licensing/redistribution guidance and a pre-specified BANKBEES extension protocol without claiming uncollected results.
- Added a single Phase 6 verifier and integrated it, plus the sparse-event analysis, into `run_all.py`.

## Phase 2 integration (2026-12-03)

- Added scripts 28–34, corrected two-ETF delay evidence, paired SBI uncertainty and current-only workload sensitivity.
- Introduced separate analytical rebuild, supplement and fast verification modes; legacy paper generators no longer overwrite the submission.
- Updated reproducibility and fallback documentation; final paper replacement pending.

# Changelog

## 2026-12-05 — BANKBEES reporting reconciliation

- Explained why the prespecified 704-forecast BANKBEES panel reports 0.226 while the 702-forecast common-feature panel reports 0.227.
- Standardized the classifier-transfer interval direction as model minus gap ratio and reported all six paired intervals and model means.
- Scoped the abstract's interval statement to the logistic and forest comparisons for which zero is included.

## 2026-12-05 — Course AI-use declaration

- Replaced the generic generative-AI note with the course-required disclosure naming ChatGPT (OpenAI), describing its actual uses and recording the authors' independent validation and responsibility.
- Added automated checks for the required responsibility wording and for the absence of similarity or AI-detection scores from the manuscript.

## 2026-12-05 — Reviewer consistency correction

- Reclassified SBI ETF as a separately sourced but highly correlated same-benchmark replication; BANKBEES now carries the benchmark-transfer external-validation claim.
- Added a reproducible shared-date dependence audit: 0.800 Pearson and 0.642 Spearman absolute-gap correlation, with 40 shared events versus 5.74 expected under independence.
- Added non-alerted comparators to the illustrative 5/10/20/30-bps friction screens.
- Cited the pre-results BANKBEES protocol commit, restored verified DOI/official reference records, and replaced wildcard reproduction paths with exact filenames.
- Archived intermediate status documents so the repository root emphasizes the README, executable workflow, data documentation and final paper.
- Defined the Table VII alert abbreviations, added pooled alerted-minus-non-alerted rate differences with dependent-data intervals, and restored the official SEBI circular URL.
- Initialized the prospective NAV-availability log with an explicit zero-observation evidence boundary; no historical release time was imputed.
- Archived the remaining Phase 1 verification note and legacy Phase 3 deliverable checksum so the repository root opens on the README, reproduction instructions and submission files.
- Added a post-hoc 24-feature classifier transfer to BANKBEES, using source-only training/tuning and locked tuning-free models; the gap ratio remains the highest observed mean ranker while paired logistic and forest differences include zero.

## Continuous-gap and assumed-friction robustness (2026-12-04)

- Added a deployable-policy continuous outcome analysis using every untouched two-ETF test observation.
- Added five-date moving-block and same-date clustered uncertainty for alert versus non-alert gap differences.
- Added hypothetical 5, 10, 20 and 30 bps friction screens with an explicit prohibition on profit interpretation.
- Added scripts 39–40, machine-readable outputs, a report figure and manuscript evidence.

## 17A-V2 format alignment (2026-12-04)

- Rebuilt `paper/main.pdf` in the supplied 17A-V2 Overleaf style without changing the study data, results or interpretation.
- Moved the abstract and index terms into the left column below the full-width title and author block.
- Matched the reference layout's US Letter page, Times typography, centered Roman-numeral sections, italic lettered subsections, Roman table numbering and `Fig.` captions.
- Added automated checks for the Letter page size and column-wise abstract placement.

## 2026-12-02 — Two-ETF same-benchmark replication and capacity policy

- Added SBI ETF Nifty 50 as a separately sourced same-benchmark replication fund,
  reconciling the NSE rename from `SETFNIF50` to `SBINIFTY50` against AMFI
  scheme code 135106 and ISIN INF200KA1FS1.
- Applied the frozen NIFTYBEES features, rolling label, purge boundaries,
  chronological folds and model grids without redesigning them for SBI ETF.
- Added past-only adaptive alerts for the second ETF and a contemporaneous
  two-ETF queue limited to one review per market date.
- Rebuilt the final paper as a clean two-column PDF and added direct mappings
  from its tables to repository outputs.

## 2026-11-30 — Ex-ante alert policy and sparse-tuning audit

- Separated the retrospective fixed-capacity ranking diagnostic from the
  deployable daily alert policy.
- Added validation-locked and adaptive rolling-252 cutoffs that use no future
  test scores or labels.
- Reported realized alert workload drift, precision and recall by test year.
- Added a tuning-sensitivity audit for the two- and five-event validation
  periods, including near-best configurations and prespecified references.
- Added a documented NAV-availability fallback and prospective timestamp-log
  template without inventing historical release records.
- Strengthened the basis-point interpretation to exclude return or profit
  claims and extended automated verification to the new results.

## 2026-11-20 — Operational value and timing robustness

- Added a next-session dislocation-size comparison for alerted and non-alerted
  dates with 5,000-resample bootstrap intervals.
- Added a one-trading-day delayed-NAV stress test that rebuilds NAV-dependent
  features and retunes models within the frozen walk-forward design.
- Added an operational information-timeline figure and annual workload
  interpretation.
- Added a validation-tuned histogram gradient-boosting comparator to close the
  original proposal's planned-model gap.

## 2026-11-20 — Explainability and audit revision

- Defined the current gap-to-threshold ratio as the primary explainable warning
  score.
- Added fold-specific standardized logistic coefficients and their generating
  code.
- Exposed validation event counts in the walk-forward fold table.
- Expanded the paper's alert-budget comparison to every tested approach.
- Qualified the one-event 97.5th-percentile result as noise.
- Added Indian ETF-pricing references and reordered citations by first
  appearance.
- Added pinned-version, runtime and paper-table reproduction notes.
- Repositioned the coefficient table before reproducibility and conclusion.
- Clarified that the 2026 fold is the fixed holdout rather than an additional
  experiment.
- Scoped temporal alert-rate ranges to the gap score and three classifiers.
- Added the missing page range for Tripathi and Sethi (2022).

## 2026-11-19 — Reproducible final-draft package

- Added the complete 14-script workflow, executed notebook, cleaned data,
  figures, model outputs and verification logs.
- Added the final two-column paper, verified author emails and public repository
  URL.
# 2026-12-03 — Phase 3 manuscript integration

- Replaced the pre-supplement paper with a four-page, two-column manuscript using the verified two-ETF, paired-bootstrap, corrected NAV-delay and current-only workload evidence.
- Added script 35 and paper-facing CSV/chart/JSON outputs with assertions for sample counts, headline PR-AUC values and operational queue counts.
- Corrected stale NIFTYBEES source counts from the earlier PDF.
- Added point-by-point reviewer response, rubric readiness audit and Phase 3 status document.
- Added script 35 to every `run_all.py` mode; `--verify-only` passes all archived checks.

