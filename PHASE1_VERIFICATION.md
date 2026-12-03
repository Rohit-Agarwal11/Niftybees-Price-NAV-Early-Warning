# Phase 1 independent verification — research submission 17A-V2

## Provenance
Input: uploaded GitHub archive, commit `b29cbf9df452861e3da114d271764fabad9185c6`. All 178 entries in the input MANIFEST_SHA256.txt matched before supplementary changes (the original manifest does not cover these new files). Existing scripts 05 and 27 passed on the archived outputs. The execution environment matched the pinned numerical dependencies (NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0); PyMuPDF was 1.26.7 instead of 1.26.6 and was not used for these computations. This is not a clean-environment rerun of the full original run_all.py workflow.

## Completed checks
* Both ETFs: 1,185 modelling rows each, 25 features each, 59,250 reconstructed predictor values, correct rolling label thresholds and target alignment, purged fold boundaries. 5,616 transparent-rule policy rows independently recalculated; 8,424 classifier-policy rows independently recreated by fitting all 18 selected classifier/fold combinations; all saved score/cutoff comparisons passed at rtol=1e-10, atol=1e-12. All 14,040 policy decisions agree with strict cutoff exceedance. The policy uses up to 252 prior scores, starting with 243/242/246 validation scores.
* Both ETF queue and SBI tuning sensitivity checks passed; SBI paired block-bootstrap output reproduced using the deterministic supplemental LCG sampler (distinct random-number implementation from the original NIFTYBEES NumPy sampler). 2,000 valid samples at each block length; intervals exclude zero only for the gap-ratio vs tree comparison (individual, not simultaneous, 95% intervals).
* Corrected delayed-NAV stress test: 6 ETF/fold runs, 64 configurations per run (384 configurations across both ETFs), 24 fold/model metrics including transparent baselines. Rebuild the NAV-dependent features using preceding complete observation's NAV, preserve ETF-minus-NIFTY50 return feature, preserve normal target labels for evaluation, and choose all hyperparameters on validation only. Five test rows per fund use NAV older than the immediately previous market session; these are flagged in the prediction outputs. Precision/recall in the stress-test CSV use stable ranked top-decile tie ordering and are retrospective, not a live capacity policy. Mean PR-AUC is the primary comparison. NIFTYBEES normal/delayed: gap ratio .233267/.160004, logistic .169257/.146337, tree .155539/.110183, forest .184283/.153535. SBI normal/delayed: gap ratio .189016/.115911, logistic .128465/.130635, tree .105776/.097758, forest .128084/.122451. Do not claim significant dominance in delayed regime. The old script 16 classifier stress results are superseded by the corrected script 31 results; normal-model outputs are not changed.
* Current-only queue sensitivity: all available current complete observations with a full trailing history of past scores where available, rather than using the future-labelled model dataset to decide alert eligibility. 1,418 scored ETF-dates (709 dates), 213 candidates, 145 reviews, 2 reviewed dates with missing outcomes, 31 captured events of 127 known events, precision 31/143=21.68%, recall 31/127=24.41%. This alternate policy also differs from the original in using continuous past history rather than fold-reset validation history. It does not imply a causal attribution of the difference to one design change. The original labelled-sample queue remains a comparison (142 reviews, 31 captures). Both are conditional historical replays, not evidence that all current inputs actually arrived on time. Dates without current inputs are not scored. No outcomes were imputed.

## Unavailable historical publication timestamps
The two official NAV extracts have applicable dates and NAV values but no historical publication timestamps; the availability-log template is header-only. Consulted the following official sources:
- SEBI Master Circular for Mutual Funds, 20 March 2026, p. 162, paragraphs 9.3.4–9.3.6: https://www.sebi.gov.in/sebi_data/attachdocs/mar-2026/1774024028162.pdf#page=162
- AMFI historical NAV: https://www.amfiindia.com/net-asset-value/nav-download and https://www.amfiindia.com/net-asset-value/nav-history
- SBI Mutual Fund: https://www.sbimf.com/mutual-fund-nav
- Nippon India Mutual Fund: https://mf.nipponindiaim.com/investor-services/navs
No verified observation-level publication-time series was located. The 11 p.m. IST cutoff is a regulatory-based operational assumption for applicable domestic schemes, not a historical availability guarantee. Historical release logs from AMFI/AMCs would be needed for an actual-release replay. Record retrieval time, scheme, applicable NAV date, fallback status, later arrival and original alert; suppress alerts when verified fallback inputs are unavailable. For older NAV observations, flag staleness and require review. Simulated delay is not actual delay frequency.

## Reproduce the supplement
Extract this package into the original repository root, preserving paths. Run the following from the root with numerical dependencies pinned as in requirements.txt:

```bash
python scripts/28_sbi_paired_bootstrap.py outputs/SBINIFTY50_Walk_Forward_Predictions.csv --output outputs/SBI_Paired_Bootstrap_Results.csv
python scripts/29_verify_review_supplement.py .
python scripts/30_verify_classifier_cutoffs.py --fund ETF
python scripts/30_verify_classifier_cutoffs.py --fund SBINIFTY50
python scripts/31_corrected_nav_delay_stress.py --fund both
python scripts/32_current_only_workload_audit.py
python scripts/33_verify_features_and_rules.py
```

## Remaining submission work
Historical timestamps remain unverified; the two outstanding computational tasks passed. Before final submission, integrate the new outputs and scripts into the repository documentation and final reproduction entry point, verify signed-out accessibility and a fresh full pipeline run, cross-check references, and update the final Overleaf-style manuscript and reviewer response using the corrected values. The remote GitHub repository and final PDF have not been changed by this supplement.
