# Phase 6 limitation-reduction audit

Phase 6 addresses limitations that can be reduced without collecting new market history or changing the frozen primary design.

| Review limitation | Action completed | Evidence | Residual limitation |
|---|---|---|---|
| Historical NAV publication times unavailable | Added a prospective, append-only logger with IST timestamps, status, source identity and file hash | `scripts/36_record_nav_availability.py`; `docs/NAV_RELEASE_LOGGING_PROTOCOL.md` | It cannot reconstruct timestamps that were never recorded |
| Very few positives in some validation/test periods | Added quarterly event-count audit and leave-one-test-year-out ranking stability | `scripts/37_sparse_event_stability.py`; `docs/SPARSE_EVENT_STABILITY_RESULTS.md` | Sparse periods still limit precision; diagnostics are not extra independent tests |
| Small figure text | Regenerated all three manuscript figures at their actual IEEE column width | `figures/Phase3_*` | Readers still need normal PDF zoom for dense two-column text |
| Source redistribution ambiguity | Added file-level provenance and licensing rules | `docs/DATA_LICENSING_AND_REDISTRIBUTION.md` | Users must follow current source terms and may need to download official files themselves |
| Same-index two-fund universe | Pre-specified BANKBEES as the preferred next benchmark extension and froze the identity checks and analysis order | `docs/THIRD_ETF_EXTENSION_PROTOCOL.md` | No third-ETF result is claimed until official NSE, AMFI and index files are collected and reconciled |
| Execution-cost and binary-event dependence | Added deployable-policy continuous-gap effects and 5–30 bps assumed-friction screens with date-block uncertainty | `scripts/39_cost_and_continuous_gap_analysis.py`; `docs/COST_AND_CONTINUOUS_GAP_RESULTS.md` | Screens are not observed spreads, order-book depth or executable profits |
| Reproduction claims spread across files | Added one Phase 6 verifier and manuscript-to-output mapping | `scripts/38_verify_phase6_improvements.py`; Table VII | Clean-machine runtime still depends on the pinned Python environment |

The paper continues to avoid profit claims. Dislocation magnitude, PR-AUC, calibration and review workload are evidence about monitoring performance, not executable returns.

