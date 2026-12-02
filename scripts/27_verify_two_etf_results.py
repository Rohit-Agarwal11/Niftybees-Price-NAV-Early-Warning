"""Verify the second-ETF and joint-capacity results cited in the final paper."""
from pathlib import Path
import json
import math
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def close(actual, expected, tolerance=5e-4):
    if not math.isclose(float(actual), float(expected), abs_tol=tolerance):
        raise AssertionError(f"expected {expected}, found {actual}")


audit = json.loads((OUT / "SBINIFTY50_Data_Preparation_Audit.json").read_text())
expected_counts = {
    "market_rows": 1456,
    "nav_rows": 1461,
    "complete_cases": 1446,
    "model_rows": 1185,
    "events": 75,
    "scheme_code": 135106,
    "isin": "INF200KA1FS1",
}
for key, expected in expected_counts.items():
    if audit[key] != expected:
        raise AssertionError(f"{key}: expected {expected}, found {audit[key]}")
if audit["source_symbol_counts"] != {"SETFNIF50": 1444, "SBINIFTY50": 12}:
    raise AssertionError("unexpected SBI ETF source-symbol reconciliation")

metrics = pd.read_csv(OUT / "SBINIFTY50_Walk_Forward_Metrics.csv")
test = metrics.loc[metrics["Split"].eq("Test")]
means = test.groupby("Model")["PR_AUC"].mean()
expected_pr_auc = {
    "Historical Prevalence": 0.0910,
    "Current Absolute Gap": 0.1799,
    "Current Gap Ratio": 0.1890,
    "Previous Event Persistence": 0.1165,
    "Logistic Regression": 0.1285,
    "Decision Tree": 0.1058,
    "Random Forest": 0.1281,
}
for model, expected in expected_pr_auc.items():
    close(means[model], expected)
if means.idxmax() != "Current Gap Ratio":
    raise AssertionError("current gap ratio is not the SBI ETF mean PR-AUC leader")

policy = pd.read_csv(OUT / "SBINIFTY50_Online_Alert_Model_Summary.csv")
row = policy.loc[
    policy["Model"].eq("Current Gap Ratio")
    & policy["Policy"].eq("Adaptive rolling-252")
].iloc[0]
for key, expected in {"Alerts": 102, "True_Positives": 21}.items():
    if int(row[key]) != expected:
        raise AssertionError(f"SBI policy {key}: expected {expected}, found {row[key]}")
close(row["Precision"], 0.20588)
close(row["Recall"], 0.33871)

joint = json.loads((OUT / "multi_etf_capacity_policy_results.json").read_text())["overall"]
for key, expected in {
    "ETF_Date_Observations": 1404,
    "Candidate_ETF_Alerts": 210,
    "Distinct_Review_Dates": 142,
    "Dates_With_Two_Candidates": 68,
    "ETF_Events": 127,
    "Captured_ETF_Events": 31,
}.items():
    if int(joint[key]) != expected:
        raise AssertionError(f"joint policy {key}: expected {expected}, found {joint[key]}")
close(joint["Queue_Precision"], 0.21831)
close(joint["ETF_Event_Recall"], 0.24409)

print("PASS: second-ETF identity, sample, walk-forward metrics and two-ETF queue match the final paper.")
