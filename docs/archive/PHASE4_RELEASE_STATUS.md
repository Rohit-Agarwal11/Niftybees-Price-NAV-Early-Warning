# Phase 4 release and clean-clone status

Date: 3 December 2026

## Published

- Pull request #1 merged the verified Phase 2 evidence and Phase 3 manuscript into `main`.
- Merge commit: `7b2fb4ca5068cce7d910805471923016b19e8435`.
- `paper/` contains one submission PDF (`main.pdf`) and its LaTeX source (`phase3_main.tex`).
- The README uses the current-information-only 213-candidate/145-review result and labels the older 210/142 replay separately.

## Clean-clone validation

A new public clone of `main` was created without reusing the working repository.

1. `python run_all.py --verify-only` completed with exit code 0.
2. `python run_all.py` completed the full pipeline with exit code 0.
3. The run rebuilt source merges, leakage-safe labels, fixed holdout models, three-fold walk-forward results, block bootstrap, label sensitivity, alert budgets, feature ablation, temporal shift, dislocation magnitude, gradient boosting, both online policies, the second ETF, paired SBI uncertainty, corrected delayed-NAV evidence, current-only workload replay and all final assertions.
4. Phase 3 evidence assertions remained `PASS`: NIFTYBEES/SBI gap-ratio means 0.233267/0.189016; 1,418 current-only scores, 213 candidates, 145 review dates and 31 captured events.

Logs: `logs/phase4_main_clean_verify.txt` and `logs/phase4_full_clean_run.txt`.

## Scope of the claim

This is a complete clean-checkout reproduction in the available runtime. It is not a separately provisioned operating system with a newly installed dependency environment. Historical observation-level NAV release timestamps also remain unavailable.
