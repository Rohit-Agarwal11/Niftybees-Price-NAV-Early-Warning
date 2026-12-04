"""Continuous-gap and assumed-friction stress tests on deployable alerts.

The analysis uses every untouched 2024--2026 test observation for the
past-only adaptive Current Gap Ratio policy.  Assumed friction thresholds are
screening scenarios: an absolute price--NAV gap above a threshold is not a
return or executable profit because direction, spread, depth, latency and
realized execution prices are not observed.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT, FIG = ROOT / "outputs", ROOT / "figures"
FILES = {
    "NIFTYBEES": OUT / "ETF_Online_Alert_Daily.csv",
    "SBI ETF": OUT / "SBINIFTY50_Online_Alert_Daily.csv",
}
COSTS = [5, 10, 20, 30]
BLOCK_LENGTH = 5
RESAMPLES = 5000
SEED = 42


def load_panel() -> pd.DataFrame:
    parts = []
    for fund, path in FILES.items():
        frame = pd.read_csv(path, parse_dates=["Prediction_Date", "Target_Date"])
        frame = frame[
            frame["Model"].eq("Current Gap Ratio")
            & frame["Policy"].eq("Adaptive rolling-252")
        ].copy()
        frame.insert(0, "Fund", fund)
        frame["Target_Abs_Dislocation_bps"] = frame["Target_Abs_Dislocation_Pct"] * 100
        parts.append(frame)
    panel = pd.concat(parts, ignore_index=True).sort_values(["Target_Date", "Fund"])
    assert panel.groupby("Fund").size().to_dict() == {"NIFTYBEES": 702, "SBI ETF": 702}
    assert panel.groupby("Fund").Alert.sum().to_dict() == {"NIFTYBEES": 108, "SBI ETF": 102}
    assert panel[["Score", "Alert", "Target_Abs_Dislocation_bps"]].notna().all().all()
    return panel


def continuous_summary(scope: str, frame: pd.DataFrame) -> list[dict]:
    rows = []
    for alert, part in frame.groupby("Alert"):
        values = part["Target_Abs_Dislocation_bps"].to_numpy(float)
        rows.append({
            "Scope": scope,
            "Group": "Alerted" if alert else "Not alerted",
            "Observations": int(len(part)),
            "Mean_bps": float(values.mean()),
            "Median_bps": float(np.median(values)),
            "P75_bps": float(np.quantile(values, .75)),
            "P90_bps": float(np.quantile(values, .90)),
            "P95_bps": float(np.quantile(values, .95)),
        })
    return rows


def block_sample_positions(n: int, rng: np.random.Generator) -> np.ndarray:
    starts = rng.integers(0, n, size=int(np.ceil(n / BLOCK_LENGTH)))
    positions = np.concatenate([(start + np.arange(BLOCK_LENGTH)) % n for start in starts])[:n]
    return positions


def scope_results(scope: str, frame: pd.DataFrame, seed_offset: int) -> tuple[dict, list[dict], list[dict]]:
    frame = frame.sort_values(["Target_Date", "Fund"]).reset_index(drop=True)
    dates = frame.Target_Date.drop_duplicates().to_numpy()
    date_groups = [indices.to_numpy(int) for _, indices in frame.groupby("Target_Date", sort=False).groups.items()]
    alerted = frame[frame.Alert.eq(1)].Target_Abs_Dislocation_bps
    other = frame[frame.Alert.eq(0)].Target_Abs_Dislocation_bps
    observed = {
        "Scope": scope,
        "Observations": int(len(frame)),
        "Dates": int(len(dates)),
        "Alerts": int(frame.Alert.sum()),
        "Mean_Difference_bps": float(alerted.mean() - other.mean()),
        "Median_Difference_bps": float(alerted.median() - other.median()),
        "Spearman_Score_Gap": float(frame.Score.corr(frame.Target_Abs_Dislocation_bps, method="spearman")),
    }
    stress = []
    for cost in COSTS:
        a = alerted.gt(cost)
        n = other.gt(cost)
        stress.append({
            "Scope": scope,
            "Assumed_Friction_bps": cost,
            "Alerted_N": int(len(a)),
            "Alerted_Exceeds_N": int(a.sum()),
            "Alerted_Exceeds_Rate": float(a.mean()),
            "Not_Alerted_N": int(len(n)),
            "Not_Alerted_Exceeds_N": int(n.sum()),
            "Not_Alerted_Exceeds_Rate": float(n.mean()),
            "Rate_Difference": float(a.mean() - n.mean()),
        })

    rng = np.random.default_rng(SEED + seed_offset)
    boot = []
    for replicate in range(1, RESAMPLES + 1):
        sampled_positions = block_sample_positions(len(dates), rng)
        sampled_rows = np.concatenate([date_groups[position] for position in sampled_positions])
        sample = frame.iloc[sampled_rows]
        aa = sample[sample.Alert.eq(1)].Target_Abs_Dislocation_bps
        nn = sample[sample.Alert.eq(0)].Target_Abs_Dislocation_bps
        if aa.empty or nn.empty:
            continue
        row = {
            "Scope": scope,
            "Replicate": replicate,
            "Mean_Difference_bps": float(aa.mean() - nn.mean()),
            "Median_Difference_bps": float(aa.median() - nn.median()),
        }
        for cost in COSTS:
            row[f"Exceedance_Rate_Difference_{cost}bps"] = float(aa.gt(cost).mean() - nn.gt(cost).mean())
        boot.append(row)
    boot_frame = pd.DataFrame(boot)
    observed["Valid_Block_Resamples"] = int(len(boot_frame))
    for metric in ["Mean_Difference_bps", "Median_Difference_bps"]:
        observed[f"{metric}_CI_Low"] = float(boot_frame[metric].quantile(.025))
        observed[f"{metric}_CI_High"] = float(boot_frame[metric].quantile(.975))
    for row in stress:
        metric = f"Exceedance_Rate_Difference_{row['Assumed_Friction_bps']}bps"
        row["Rate_Difference_CI_Low"] = float(boot_frame[metric].quantile(.025))
        row["Rate_Difference_CI_High"] = float(boot_frame[metric].quantile(.975))
    return observed, stress, boot


panel = load_panel()
continuous_rows, effect_rows, stress_rows, bootstrap_rows = [], [], [], []
scopes = [(fund, panel[panel.Fund.eq(fund)].copy()) for fund in FILES]
scopes.append(("Pooled two-ETF", panel.copy()))
for offset, (scope, frame) in enumerate(scopes):
    continuous_rows.extend(continuous_summary(scope, frame))
    effect, stress, bootstrap = scope_results(scope, frame, offset * 1000)
    effect_rows.append(effect)
    stress_rows.extend(stress)
    bootstrap_rows.extend(bootstrap)

# Fold-level rank association uses every held-out observation and exposes year variation.
correlation_rows = []
for (fund, year), part in panel.groupby(["Fund", "Test_Year"]):
    correlation_rows.append({
        "Fund": fund,
        "Test_Year": int(year),
        "Observations": int(len(part)),
        "Spearman_Score_Gap": float(part.Score.corr(part.Target_Abs_Dislocation_bps, method="spearman")),
    })

continuous = pd.DataFrame(continuous_rows)
effects = pd.DataFrame(effect_rows)
stress = pd.DataFrame(stress_rows)
bootstrap = pd.DataFrame(bootstrap_rows)
correlations = pd.DataFrame(correlation_rows)
continuous.to_csv(OUT / "Continuous_Gap_Alert_Summary.csv", index=False)
effects.to_csv(OUT / "Continuous_Gap_Effects.csv", index=False)
stress.to_csv(OUT / "Assumed_Friction_Stress.csv", index=False)
bootstrap.to_csv(
    OUT / "Continuous_Gap_Block_Bootstrap.csv.gz",
    index=False,
    compression={"method": "gzip", "compresslevel": 9, "mtime": 0},
)
correlations.to_csv(OUT / "Continuous_Gap_Yearly_Correlations.csv", index=False)

result = {
    "status": "PASS",
    "design": "adaptive past-only Current Gap Ratio alerts; untouched 2024-2026 tests",
    "warning": "friction exceedance is a screening diagnostic, not a return or executable profit",
    "block_bootstrap": {"resamples": RESAMPLES, "block_length_dates": BLOCK_LENGTH, "seed": SEED},
    "effects": effect_rows,
    "friction_stress": stress_rows,
}
(OUT / "Cost_Continuous_Gap_Results.json").write_text(json.dumps(result, indent=2) + "\n")

plt.style.use("seaborn-v0_8-whitegrid")
fig, axes = plt.subplots(2, 1, figsize=(3.35, 4.4))
summary_plot = continuous[continuous.Scope.ne("Pooled two-ETF")].pivot(index="Scope", columns="Group", values="Mean_bps")
summary_plot = summary_plot.loc[["NIFTYBEES", "SBI ETF"], ["Not alerted", "Alerted"]]
summary_plot.plot.bar(ax=axes[0], color=["#A5A5A5", "#1f4e79"], width=.72)
for container in axes[0].containers:
    axes[0].bar_label(container, fmt="%.1f", fontsize=7, padding=2)
axes[0].set_ylabel("Mean next gap (bps)", fontsize=8)
axes[0].set_xlabel("")
axes[0].set_ylim(0, 23.5)
axes[0].tick_params(axis="x", rotation=0, labelsize=7)
axes[0].tick_params(axis="y", labelsize=7)
axes[0].legend(fontsize=7, frameon=False)

stress_plot = stress[stress.Scope.ne("Pooled two-ETF")]
for scope, part in stress_plot.groupby("Scope", sort=False):
    axes[1].plot(part.Assumed_Friction_bps, 100 * part.Alerted_Exceeds_Rate, marker="o", label=scope)
axes[1].set_xlabel("Assumed friction threshold (bps)", fontsize=8)
axes[1].set_ylabel("Alerted outcomes exceeding threshold (%)", fontsize=8)
axes[1].set_xticks(COSTS)
axes[1].tick_params(labelsize=7)
axes[1].legend(fontsize=7, frameon=False)
fig.tight_layout(pad=.6)
for ext in ("png", "pdf"):
    fig.savefig(FIG / f"Cost_Continuous_Gap_Analysis.{ext}", dpi=240, bbox_inches="tight")
plt.close(fig)

print(json.dumps(result, indent=2))
