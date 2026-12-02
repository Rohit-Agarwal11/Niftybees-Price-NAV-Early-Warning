"""Evaluate a past-only two-ETF alert queue with at most one review per date.

Each ETF first applies its own adaptive rolling-252 cutoff.  If both are
candidates on the same date, the desk reviews the larger score/cutoff ratio.
The rule uses only the contemporaneous score and each ETF's past-only cutoff;
future test-year scores and all outcome labels are excluded from selection.
"""
from pathlib import Path
import json
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"

files = {
    "NIFTYBEES": OUT / "ETF_Online_Alert_Daily.csv",
    "SBINIFTY50": OUT / "SBINIFTY50_Online_Alert_Daily.csv",
}
parts = []
for etf, path in files.items():
    x = pd.read_csv(path, parse_dates=["Prediction_Date", "Target_Date"])
    x = x[(x["Model"] == "Current Gap Ratio") & (x["Policy"] == "Adaptive rolling-252")].copy()
    x.insert(0, "ETF", etf)
    x["Priority_Score"] = x["Score"] / x["Online_Cutoff"].replace(0, np.nan)
    x["Candidate"] = x["Alert"].astype(int)
    parts.append(x)
panel = pd.concat(parts, ignore_index=True).sort_values(["Prediction_Date", "ETF"])

panel["Selected_For_Review"] = 0
for _, idx in panel[panel["Candidate"].eq(1)].groupby("Prediction_Date").groups.items():
    choices = panel.loc[list(idx)]
    winner = choices.sort_values(["Priority_Score", "ETF"], ascending=[False, True]).index[0]
    panel.loc[winner, "Selected_For_Review"] = 1

panel["Captured_Event"] = panel["Selected_For_Review"] * panel["Y_Abnormal_Dislocation_95Q"]
daily_queue = panel.loc[panel["Selected_For_Review"].eq(1), [
    "Prediction_Date", "Target_Date", "ETF", "Fold", "Test_Year", "Score", "Online_Cutoff",
    "Priority_Score", "Y_Abnormal_Dislocation_95Q", "Target_Abs_Dislocation_Pct", "Captured_Event"
]].copy()

rows = []
for year, p in panel.groupby("Test_Year"):
    q = p[p["Selected_For_Review"].eq(1)]
    rows.append({
        "Test_Year": int(year),
        "Candidate_ETF_Alerts": int(p["Candidate"].sum()),
        "Distinct_Review_Dates": int(q["Prediction_Date"].nunique()),
        "Dates_With_Two_Candidates": int((p[p["Candidate"].eq(1)].groupby("Prediction_Date").size() > 1).sum()),
        "ETF_Events": int(p["Y_Abnormal_Dislocation_95Q"].sum()),
        "Captured_ETF_Events": int(q["Captured_Event"].sum()),
        "Queue_Precision": float(q["Captured_Event"].mean()) if len(q) else None,
        "ETF_Event_Recall": float(q["Captured_Event"].sum() / p["Y_Abnormal_Dislocation_95Q"].sum()) if p["Y_Abnormal_Dislocation_95Q"].sum() else None,
        "Mean_Alerted_Next_Gap_bps": float(q["Target_Abs_Dislocation_Pct"].mean() * 100) if len(q) else None,
    })
summary = pd.DataFrame(rows)
overall = {
    "Test_Years": "2024-2026",
    "ETF_Date_Observations": int(len(panel)),
    "Candidate_ETF_Alerts": int(panel["Candidate"].sum()),
    "Distinct_Review_Dates": int(daily_queue["Prediction_Date"].nunique()),
    "Dates_With_Two_Candidates": int((panel[panel["Candidate"].eq(1)].groupby("Prediction_Date").size() > 1).sum()),
    "ETF_Events": int(panel["Y_Abnormal_Dislocation_95Q"].sum()),
    "Captured_ETF_Events": int(daily_queue["Captured_Event"].sum()),
    "Queue_Precision": float(daily_queue["Captured_Event"].mean()),
    "ETF_Event_Recall": float(daily_queue["Captured_Event"].sum() / panel["Y_Abnormal_Dislocation_95Q"].sum()),
    "Mean_Alerted_Next_Gap_bps": float(daily_queue["Target_Abs_Dislocation_Pct"].mean() * 100),
}

for c in ["Prediction_Date", "Target_Date"]:
    panel[c] = panel[c].dt.strftime("%Y-%m-%d")
    daily_queue[c] = daily_queue[c].dt.strftime("%Y-%m-%d")
panel.to_csv(OUT / "Multi_ETF_Online_Candidate_Panel.csv", index=False, float_format="%.17g")
daily_queue.to_csv(OUT / "Multi_ETF_One_Review_Per_Day_Queue.csv", index=False, float_format="%.17g")
summary.to_csv(OUT / "Multi_ETF_Capacity_Policy_Yearly.csv", index=False, float_format="%.17g")
(OUT / "multi_etf_capacity_policy_results.json").write_text(json.dumps({
    "policy": "Per-ETF past-only adaptive 90th-percentile candidate; at most one daily review selected by current score / past cutoff",
    "overall": overall,
    "yearly": summary.replace({np.nan: None}).to_dict("records"),
}, indent=2), encoding="utf-8")
print(json.dumps({"overall": overall, "yearly": summary.to_dict("records")}, indent=2))
