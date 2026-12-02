# Phase 2 staging — not the final submission

This branch stages the corrected two-ETF analysis. The original main branch and PDF are unchanged. Scripts 28–34 and a revised analytical runner are included. Run `python run_all.py --supplement-only` with pinned requirements to regenerate the supplemental row-level predictions and then run `python run_all.py --verify-only`. The full command retunes the original grids and regenerates all analytical evidence; legacy PDF builders are intentionally excluded. The base manifest describes the original snapshot, not the new branch contents. The original notebook and paper are pre-supplement snapshots.

## Verified findings
- Both ETFs: 2,370 model rows, 59,250 reconstructed predictors, 5,616 transparent-rule cutoff checks and 8,424 classifier-policy rows checked in the local Phase 1 audit. The policy uses up to 252 previous scores, initially 243/242/246.
- Corrected NAV delay mean PR-AUC (gap ratio / logistic / tree / forest): NIFTYBEES 0.1600 / 0.1463 / 0.1102 / 0.1535; SBI 0.1159 / 0.1306 / 0.0978 / 0.1225. Preserve the ETF-minus-index return feature; five test rows per fund use NAV older than the preceding session. Script 31 supersedes script 16 for interpretation; the old script remains for historical verification.
- Current-information-only replay: 1,418 ETF-date scores, 213 candidates, 145 reviews, two unknown reviewed outcomes, 31/143 known precision and 31/127 known recall. The original 142-review queue uses a different eligibility and fold-reset history design. Neither is a live deployment.
- SBI paired bootstrap: 2,000 valid resamples per block length (5 and 10). Only gap ratio versus tree excludes zero in both individual 95% intervals. No universal superiority claim.
- NAV publication timestamps remain unavailable. The 11 p.m. IST cutoff is a regulatory-based assumption; delayed stress is not an actual-time backtest. Suppress alert if no verified fallback inputs exist; flag older NAV.

## Pending
Full independent installation and pipeline completion, anonymous repository access, final paper replacement, review of all references, and integration of regenerated row-level files/manifest into main. The compact summaries are committed here; the larger supplementary files must be regenerated. This staging branch is not a final-submission package.
