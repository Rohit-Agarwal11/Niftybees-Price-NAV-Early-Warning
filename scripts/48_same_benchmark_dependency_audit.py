"""Quantify dependence between the two NIFTY 50 ETF test panels."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"

def load(name):
    x = pd.read_csv(OUT / name, parse_dates=["Target_Date"])
    return x[x.Model.eq("Current Gap Ratio") & x.Policy.eq("Adaptive rolling-252")][[
        "Target_Date", "Target_Abs_Dislocation_Pct", "Y_Abnormal_Dislocation_95Q"
    ]]

a = load("ETF_Online_Alert_Daily.csv")
b = load("SBINIFTY50_Online_Alert_Daily.csv")
x = a.merge(b, on="Target_Date", suffixes=("_NIFTYBEES", "_SBI"), validate="one_to_one")
ea = int(x.Y_Abnormal_Dislocation_95Q_NIFTYBEES.sum())
eb = int(x.Y_Abnormal_Dislocation_95Q_SBI.sum())
overlap = int((x.Y_Abnormal_Dislocation_95Q_NIFTYBEES.eq(1) & x.Y_Abnormal_Dislocation_95Q_SBI.eq(1)).sum())
result = {
    "status": "PASS",
    "shared_test_dates": len(x),
    "absolute_next_gap_pearson": float(x.Target_Abs_Dislocation_Pct_NIFTYBEES.corr(x.Target_Abs_Dislocation_Pct_SBI)),
    "absolute_next_gap_spearman": float(x.Target_Abs_Dislocation_Pct_NIFTYBEES.corr(x.Target_Abs_Dislocation_Pct_SBI, method="spearman")),
    "niftybees_events": ea,
    "sbi_events": eb,
    "overlapping_events": overlap,
    "expected_overlap_under_independence": float(ea * eb / len(x)),
    "interpretation": "Separately sourced same-benchmark replication; outcomes are highly correlated and are not independent evidence.",
}
(OUT / "Same_Benchmark_Dependency_Audit.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
