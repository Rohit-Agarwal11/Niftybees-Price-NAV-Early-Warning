"""Diagnose how sparse events affect subperiod metrics and annual conclusions.

This is a decomposition of already untouched annual test predictions.  It does
not create extra independent test folds or retune on quarterly outcomes.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score


ROOT = Path(__file__).resolve().parents[1]
OUT, FIG = ROOT / "outputs", ROOT / "figures"
TARGET = "Y_Abnormal_Dislocation_95Q"
FILES = {
    "NIFTYBEES": OUT / "ETF_Walk_Forward_Predictions.csv",
    "SBI ETF": OUT / "SBINIFTY50_Walk_Forward_Predictions.csv",
}
MODELS = {
    "Gap ratio": "Current_Gap_Ratio_Score",
    "Logistic": "Logistic_Regression_Score",
    "Tree": "Decision_Tree_Score",
    "Forest": "Random_Forest_Score",
}


quarter_rows = []
year_model_rows = []
for fund, path in FILES.items():
    frame = pd.read_csv(path, parse_dates=["Target_Date"])
    frame["Year"] = frame.Target_Date.dt.year
    frame["Quarter"] = frame.Target_Date.dt.to_period("Q").astype(str)
    for quarter, part in frame.groupby("Quarter", sort=True):
        y = part[TARGET].to_numpy(int)
        row = {
            "Fund": fund,
            "Quarter": quarter,
            "Observations": len(part),
            "Events": int(y.sum()),
            "Non_Events": int((1 - y).sum()),
            "Event_Rate": float(y.mean()),
            "Stable_Subperiod_Interpretation": bool(y.sum() >= 2 and (1 - y).sum() >= 2),
        }
        for model, column in MODELS.items():
            row[f"{model.replace(' ', '_')}_PR_AUC"] = (
                float(average_precision_score(y, part[column])) if y.sum() and (1 - y).sum() else None
            )
        quarter_rows.append(row)
    for year, part in frame.groupby("Year"):
        y = part[TARGET].to_numpy(int)
        for model, column in MODELS.items():
            year_model_rows.append({
                "Fund": fund, "Test_Year": int(year), "Model": model,
                "Observations": len(part), "Events": int(y.sum()),
                "PR_AUC": float(average_precision_score(y, part[column])),
            })

quarters = pd.DataFrame(quarter_rows)
annual = pd.DataFrame(year_model_rows)
quarters.to_csv(OUT / "Sparse_Event_Quarterly_Audit.csv", index=False)

loo_rows = []
for fund, group in annual.groupby("Fund"):
    for omitted in sorted(group.Test_Year.unique()):
        kept = group[group.Test_Year.ne(omitted)]
        means = kept.groupby("Model", as_index=False).PR_AUC.mean().sort_values("PR_AUC", ascending=False)
        means["Rank"] = np.arange(1, len(means) + 1)
        means.insert(0, "Fund", fund)
        means.insert(1, "Omitted_Test_Year", int(omitted))
        means.insert(2, "Remaining_Test_Years", ",".join(map(str, sorted(kept.Test_Year.unique()))))
        loo_rows.extend(means.to_dict("records"))
loo = pd.DataFrame(loo_rows)
loo.to_csv(OUT / "Sparse_Event_Leave_One_Year_Out.csv", index=False)

summary = {"status": "PASS", "interpretation": "descriptive decomposition; no quarterly retuning"}
for fund, group in quarters.groupby("Fund"):
    leaders = loo[(loo.Fund.eq(fund)) & (loo.Rank.eq(1))].Model.value_counts().to_dict()
    summary[fund] = {
        "quarters": int(len(group)),
        "quarters_zero_events": int(group.Events.eq(0).sum()),
        "quarters_one_event": int(group.Events.eq(1).sum()),
        "quarters_two_or_more_events": int(group.Events.ge(2).sum()),
        "quarters_flagged_unstable": int((~group.Stable_Subperiod_Interpretation).sum()),
        "leave_one_year_out_leaders": leaders,
    }
(OUT / "Sparse_Event_Stability_Summary.json").write_text(json.dumps(summary, indent=2) + "\n")

plt.style.use("seaborn-v0_8-whitegrid")
fig, axes = plt.subplots(2, 1, figsize=(3.35, 4.2), sharex=True)
for ax, fund, color in zip(axes, FILES, ["#1f4e79", "#70ad47"]):
    data = quarters[quarters.Fund.eq(fund)]
    bars = ax.bar(np.arange(len(data)), data.Events, color=color)
    ax.bar_label(bars, fontsize=7, padding=1)
    ax.set_title(fund, fontsize=8)
    ax.set_ylabel("Events", fontsize=8)
    ax.tick_params(labelsize=7)
axes[-1].set_xticks(np.arange(len(data)), data.Quarter, rotation=45, ha="right", fontsize=6.5)
fig.tight_layout(pad=.6)
for ext in ("png", "pdf"):
    fig.savefig(FIG / f"Sparse_Event_Quarterly_Audit.{ext}", dpi=240, bbox_inches="tight")
plt.close(fig)

print(json.dumps(summary, indent=2))
