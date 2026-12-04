# Sparse-event stability diagnostic

This diagnostic decomposes the already untouched 2024–2026 annual test predictions. It does not retune models by quarter, create additional independent test folds, or alter the primary label.

## Results

| Fund | Quarters | Zero-event quarters | One-event quarters | Quarters with at least two events | Flagged unstable | Gap ratio first in leave-one-year-out checks |
|---|---:|---:|---:|---:|---:|---:|
| NIFTYBEES | 12 | 3 | 0 | 9 | 3 | 3/3 |
| SBI ETF Nifty 50 | 12 | 1 | 2 | 9 | 3 | 3/3 |

A quarter is flagged unstable when it contains at most one event or at most one non-event. Quarterly PR-AUC values are retained for audit where both classes exist, but they are not presented as precise independent estimates.

When each test year is omitted in turn and the remaining two annual PR-AUC values are averaged, the current gap ratio ranks first in all six fund-by-omitted-year comparisons. This supports ranking stability across annual samples. It does not eliminate the wide paired uncertainty or prove universal superiority over logistic regression and random forest.

Reproduce with:

```bash
python scripts/37_sparse_event_stability.py
```

Machine-readable evidence:

- `outputs/Sparse_Event_Quarterly_Audit.csv`
- `outputs/Sparse_Event_Leave_One_Year_Out.csv`
- `outputs/Sparse_Event_Stability_Summary.json`
- `figures/Sparse_Event_Quarterly_Audit.pdf`

