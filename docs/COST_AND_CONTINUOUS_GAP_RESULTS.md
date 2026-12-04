# Assumed-friction stress and continuous-gap analysis

This secondary analysis uses all 1,404 untouched 2024–2026 ETF test observations from the deployable, past-only adaptive Current Gap Ratio policy. It does not change the primary 95th-percentile event label or tune any model on test outcomes.

## Continuous outcome results

| Scope | Observations | Alerts | Alerted minus non-alerted mean gap | 95% moving-block interval | Spearman score–gap correlation |
|---|---:|---:|---:|---:|---:|
| NIFTYBEES | 702 | 108 | 5.09 bps | 2.12–8.13 | 0.254 |
| SBI ETF Nifty 50 | 702 | 102 | 6.35 bps | 2.26–10.94 | 0.253 |
| Pooled, date-clustered | 1,404 | 210 | 5.69 bps | 2.48–9.22 | 0.253 |

The pooled bootstrap resamples five-date circular blocks and keeps the two same-date ETF observations together. This preserves short-run dependence and avoids treating correlated same-date observations as independent.

## Assumed-friction screen

| Assumed threshold | NIFTYBEES alerted outcomes above threshold | SBI ETF alerted outcomes above threshold | Pooled alerted | Pooled non-alerted |
|---:|---:|---:|---:|---:|
| 5 bps | 86.1% | 88.2% | 87.1% | 78.6% |
| 10 bps | 67.6% | 74.5% | 71.0% | 57.0% |
| 20 bps | 29.6% | 33.3% | 31.4% | 12.8% |
| 30 bps | 12.0% | 11.8% | 11.9% | 3.7% |

These thresholds are hypothetical friction screens. Exceeding one means only that the next-session absolute price–NAV dislocation was larger than the assumed number of basis points. It is not a net return, arbitrage profit or proof of executable capacity because trade direction, bid–ask spread, order-book depth, latency, taxes and realized execution prices are not observed.

Reproduce with:

```bash
python scripts/39_cost_and_continuous_gap_analysis.py
python scripts/40_verify_cost_continuous_gap.py
```

Machine-readable evidence:

- `outputs/Continuous_Gap_Alert_Summary.csv`
- `outputs/Continuous_Gap_Effects.csv`
- `outputs/Continuous_Gap_Yearly_Correlations.csv`
- `outputs/Assumed_Friction_Stress.csv`
- `outputs/Continuous_Gap_Block_Bootstrap.csv.gz`
- `outputs/Cost_Continuous_Gap_Results.json`

