# Changelog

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
