"""Build the paper-facing Phase 3 evidence tables, figures and consistency audit."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT, FIG = ROOT / "outputs", ROOT / "figures"
FIG.mkdir(exist_ok=True)

FUNDS = {
    "NIFTYBEES": OUT / "ETF_Walk_Forward_Metrics.csv",
    "SBI ETF": OUT / "SBINIFTY50_Walk_Forward_Metrics.csv",
}
MODELS = ["Historical Prevalence", "Current Absolute Gap", "Current Gap Ratio",
          "Previous Event Persistence", "Logistic Regression", "Decision Tree", "Random Forest"]

means = []
folds = []
for fund, path in FUNDS.items():
    df = pd.read_csv(path)
    test = df[df.Split.eq("Test")]
    for model in MODELS:
        means.append({"Fund": fund, "Model": model,
                      "Mean_PR_AUC": test.loc[test.Model.eq(model), "PR_AUC"].mean()})
    for fold, g in df.groupby("Fold"):
        va = g[g.Split.eq("Validation")].iloc[0]
        te = g[g.Split.eq("Test")].iloc[0]
        folds.append({"Fund": fund, "Fold": fold, "Test_Year": int(te.Fold[-1]) if False else int({"Fold 1":2024,"Fold 2":2025,"Fold 3":2026}[fold]),
                      "Validation_Rows": int(va.Observations), "Validation_Events": int(va.Events),
                      "Test_Rows": int(te.Observations), "Test_Events": int(te.Events)})

means = pd.DataFrame(means)
folds = pd.DataFrame(folds)
means.to_csv(OUT / "Phase3_Mean_PR_AUC.csv", index=False)
folds.to_csv(OUT / "Phase3_Fold_Audit.csv", index=False)

# Normal and corrected delayed-NAV comparison.
normal = means[means.Model.isin(["Current Gap Ratio", "Logistic Regression", "Decision Tree", "Random Forest"])].copy()
normal["Fund"] = normal.Fund.map({"NIFTYBEES":"ETF", "SBI ETF":"SBINIFTY50"})
delayed = pd.read_csv(OUT / "Corrected_NAV_Delay_Summary.csv")
delay = normal.rename(columns={"Mean_PR_AUC":"Normal_PR_AUC"}).merge(
    delayed[["ETF","Model","Mean_PR_AUC"]].rename(columns={"Mean_PR_AUC":"Delayed_PR_AUC"}),
    left_on=["Fund","Model"], right_on=["ETF","Model"], validate="one_to_one")
delay = delay[["Fund","Model","Normal_PR_AUC","Delayed_PR_AUC"]]
delay.to_csv(OUT / "Phase3_NAV_Delay_Comparison.csv", index=False)

work = pd.read_csv(OUT / "Current_Only_Workload_Summary.csv")
work.to_csv(OUT / "Phase3_Operational_Workload.csv", index=False)

plt.style.use("seaborn-v0_8-whitegrid")
plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7})
colors = {"NIFTYBEES":"#1f4e79", "SBI ETF":"#70ad47"}
plot_models = ["Current Gap Ratio", "Logistic Regression", "Decision Tree", "Random Forest"]
# Figures are created at their final single-column physical width.  The previous
# 7--8 inch canvases were later shrunk to one column, reducing chart text to
# roughly 3--5 points in the PDF.
fig, ax = plt.subplots(figsize=(3.35, 2.35))
x = np.arange(len(plot_models)); width=.34
for i, fund in enumerate(["NIFTYBEES","SBI ETF"]):
    vals = means[(means.Fund.eq(fund)) & means.Model.isin(plot_models)].set_index("Model").loc[plot_models,"Mean_PR_AUC"]
    bars=ax.bar(x+(i-.5)*width, vals, width, label=fund, color=colors[fund])
    ax.bar_label(bars, fmt="%.3f", fontsize=7, padding=2)
ax.set_xticks(x, ["Gap ratio","Logistic","Tree","Forest"]); ax.set_ylabel("Mean test PR-AUC")
ax.set_ylim(0,.27); ax.legend(frameon=False, ncol=2); fig.tight_layout(pad=.6)
for ext in ("png","pdf"): fig.savefig(FIG/f"Phase3_Two_ETF_PR_AUC.{ext}", dpi=220, bbox_inches="tight")
plt.close(fig)

# Stack the two funds vertically so neither panel is compressed inside one
# manuscript column.
fig, axes = plt.subplots(2,1,figsize=(3.35,4.15),sharex=True,sharey=True)
for ax,(fund,title) in zip(axes,[("ETF","NIFTYBEES"),("SBINIFTY50","SBI ETF")]):
    d=delay[delay.Fund.eq(fund)].set_index("Model").loc[plot_models]
    xx=np.arange(len(plot_models)); b1=ax.bar(xx-.18,d.Normal_PR_AUC,.36,label="Current NAV",color="#1f4e79")
    b2=ax.bar(xx+.18,d.Delayed_PR_AUC,.36,label="Delayed NAV",color="#c55a11")
    ax.set_title(title); ax.set_xticks(xx,["Gap","LR","Tree","RF"]); ax.set_ylim(0,.27)
    ax.bar_label(b1,fmt="%.3f",fontsize=7,padding=2); ax.bar_label(b2,fmt="%.3f",fontsize=7,padding=2)
axes[0].set_ylabel("Mean test PR-AUC"); axes[1].set_ylabel("Mean test PR-AUC")
axes[0].legend(frameon=False,ncol=2,fontsize=7); fig.tight_layout(pad=.6)
for ext in ("png","pdf"): fig.savefig(FIG/f"Phase3_NAV_Delay_Stress.{ext}",dpi=220,bbox_inches="tight")
plt.close(fig)

yr=work[work.Test_Year.astype(str).ne("All")].copy(); x=np.arange(len(yr))
fig,ax=plt.subplots(figsize=(3.35,2.25)); b1=ax.bar(x-.18,yr.Candidates,.36,label="ETF candidates",color="#5b9bd5")
b2=ax.bar(x+.18,yr.Review_Dates,.36,label="Review dates",color="#70ad47")
ax.set_xticks(x,yr.Test_Year.astype(str)); ax.set_ylabel("Count"); ax.set_xlabel("Test year")
ax.bar_label(b1,fontsize=7); ax.bar_label(b2,fontsize=7); ax.legend(frameon=False); fig.tight_layout(pad=.6)
for ext in ("png","pdf"): fig.savefig(FIG/f"Phase3_Current_Only_Workload.{ext}",dpi=220,bbox_inches="tight")
plt.close(fig)

expected = {
    "NIFTYBEES_gap_ratio_mean": 0.233267,
    "SBI_gap_ratio_mean": 0.189016,
    "current_only_scores": 1418,
    "current_only_candidates": 213,
    "current_only_reviews": 145,
    "current_only_captured": 31,
    "NIFTYBEES_market_rows": 1456,
    "NIFTYBEES_nav_rows": 1451,
    "NIFTYBEES_complete_rows": 1446,
    "NIFTYBEES_model_rows": 1185,
    "SBI_market_rows": 1456,
    "SBI_nav_rows": 1461,
    "SBI_complete_rows": 1446,
    "SBI_model_rows": 1185,
}
sbi_audit = json.loads((OUT / "SBINIFTY50_Data_Preparation_Audit.json").read_text())
actual = {
    "NIFTYBEES_gap_ratio_mean": float(means.query("Fund=='NIFTYBEES' and Model=='Current Gap Ratio'").Mean_PR_AUC.iloc[0]),
    "SBI_gap_ratio_mean": float(means.query("Fund=='SBI ETF' and Model=='Current Gap Ratio'").Mean_PR_AUC.iloc[0]),
    "current_only_scores": int(work[work.Test_Year.astype(str).eq("All")].ETF_Date_Scores.iloc[0]),
    "current_only_candidates": int(work[work.Test_Year.astype(str).eq("All")].Candidates.iloc[0]),
    "current_only_reviews": int(work[work.Test_Year.astype(str).eq("All")].Review_Dates.iloc[0]),
    "current_only_captured": int(work[work.Test_Year.astype(str).eq("All")].Captured_Known_Events.iloc[0]),
    "NIFTYBEES_market_rows": len(pd.read_csv(ROOT / "data/processed/NIFTYBEES_EQ_Market_Data_2021_to_2026_Clean.csv")),
    "NIFTYBEES_nav_rows": len(pd.read_csv(ROOT / "data/processed/NIFTYBEES_NAV_AMFI_official_2021_to_2026_Updated.csv")),
    "NIFTYBEES_complete_rows": len(pd.read_csv(ROOT / "data/processed/ETF_Analysis_Ready_2021_to_2026.csv")),
    "NIFTYBEES_model_rows": len(pd.read_csv(ROOT / "data/processed/ETF_Modeling_Dataset_Leakage_Safe_2021_to_2026.csv")),
    "SBI_market_rows": int(sbi_audit["market_rows"]),
    "SBI_nav_rows": int(sbi_audit["nav_rows"]),
    "SBI_complete_rows": int(sbi_audit["complete_cases"]),
    "SBI_model_rows": int(sbi_audit["model_rows"]),
}
for k,v in expected.items():
    if isinstance(v,float): assert abs(actual[k]-v)<5e-6,(k,actual[k],v)
    else: assert actual[k]==v,(k,actual[k],v)

audit={"status":"PASS","expected":expected,"actual":actual,
       "source_files":[str(p.relative_to(ROOT)) for p in FUNDS.values()] + [
           "outputs/Corrected_NAV_Delay_Summary.csv","outputs/Current_Only_Workload_Summary.csv",
           "outputs/SBI_Paired_Bootstrap_Results.csv"]}
(OUT/"Phase3_Evidence_Audit.json").write_text(json.dumps(audit,indent=2)+"\n")
print(json.dumps(audit,indent=2))
