# Point-by-point response to the second review

| Reviewer priority | Phase 3 response | Paper location | Reproduction evidence | Status |
|---|---|---|---|---|
| Implement an ex-ante alert policy using past score distributions or contemporaneous multi-ETF candidates. | The adaptive rule uses the preceding up-to-252 scores only. Each ETF applies its own cutoff; a same-date queue selects at most one candidate using current score divided by its past cutoff. | Sec. V.C; Table V; Fig. 2 | `scripts/20_online_alert_policy.py`, `scripts/24_second_etf_online_policy.py`, `scripts/25_multi_etf_capacity_policy.py`, `scripts/32_current_only_workload_audit.py` | Complete |
| Distinguish the deployable policy from ranking all future test-year dates. | The paper labels the completed-fold top-decile result as a retrospective common-capacity diagnostic and never calls it deployable. | Sec. IV.C and V.C | `docs/ONLINE_ALERT_POLICY.md` | Complete |
| Report realized workload drift. | Annual NIFTYBEES adaptive alert rates (20.7%, 3.7%, 22.9%) and queue counts (72, 15, 58 review dates) are reported. | Sec. V.C; Table V; Fig. 2 | `outputs/ETF_Online_Alert_Fold_Summary.csv`, `outputs/Current_Only_Workload_Summary.csv` | Complete |
| Document NAV availability and fallback cutoffs. | The paper defines retrieval logging, identity checks, current-NAV use, verified fallback, stale-NAV flag, suppression and later audit recomputation. | Sec. III.B | `docs/NAV_AVAILABILITY_AND_FALLBACK.md`, `data/raw/NAV_Availability_Log_Template.csv` | Complete prospectively |
| Repeat the delay test with actual release records where feasible. | Actual historical publication timestamps were not available. Phase 3 states this directly and reports a corrected preceding-complete-NAV scenario without estimating historical delay frequency. | Sec. III.B and V.D; Table VI; Fig. 3 | `scripts/31_corrected_nav_delay_stress.py`, `outputs/Corrected_NAV_Delay_*` | Scenario complete; historical timestamp reconstruction unavailable |
| Expand the ETF universe only after source identities are reconciled. | SBI ETF Nifty 50 is added after matching AMFI scheme 135106 and ISIN INF200KA1FS1 across the `SETFNIF50`/`SBINIFTY50` symbol change. | Sec. III.A; Table I | `scripts/22_prepare_second_etf_data.py`, `outputs/SBINIFTY50_Data_Preparation_Audit.json` | Complete |
| Preserve paired dependent-data uncertainty. | Both funds use 2,000 paired circular moving-block resamples at block lengths 5 and 10. Only ratio-versus-tree excludes zero for both funds. | Sec. IV.C and V.B; Table IV | `outputs/ETF_Paired_PR_AUC_Differences.csv`, `outputs/SBI_Paired_Bootstrap_Results.csv` | Complete |
| Report sensitivity of tuning to very few positives. | Validation rows/events are printed for all folds. The paper reports near-ties for the two-event and five-event NIFTYBEES validation years and treats selected settings as procedural rather than precise optima. | Table II; Sec. V.E | `outputs/ETF_Tuning_Sensitivity.csv` | Complete |
| Avoid presenting threshold exceedances or basis-point differences as executable profits. | The objective, abstract, magnitude analysis, discussion and conclusion state that outputs are monitoring priorities; 6.00 bps is an absolute-gap difference without spreads, direction or execution costs. | Abstract; Sec. I, V.F, VI and VIII | `outputs/ETF_Dislocation_Size_*` | Complete |

## Additional inconsistencies closed

- Explainability is defined through the auditable gap-to-threshold ratio; fold-specific logistic coefficients are interpreted with regularisation and ablation caveats.
- The 2026 fold is explicitly identified as the original fixed holdout, not a fourth independent test.
- The 97.5th-percentile one-event statement is qualified as applying under that alternative label.
- The all-model comparison and both ETF rankings appear in the paper.
- References have consistent type and page ranges, including Tripathi and Sethi, pp. 339–350.
- Exact runtime and pinned-version requirements appear in the paper and README.

