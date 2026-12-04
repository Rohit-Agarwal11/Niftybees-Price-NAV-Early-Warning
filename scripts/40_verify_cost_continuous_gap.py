"""Verify continuous-gap and assumed-friction stress evidence."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


result = json.loads((OUT / "Cost_Continuous_Gap_Results.json").read_text())
require(result["status"] == "PASS", "analysis status is not PASS")
require("not a return or executable profit" in result["warning"], "profit warning missing")

effects = pd.read_csv(OUT / "Continuous_Gap_Effects.csv").set_index("Scope")
expected = {
    "NIFTYBEES": (702, 108, 5.094304882154882, 2.1247059456792035, 8.128481499470258),
    "SBI ETF": (702, 102, 6.352894749803923, 2.2574858625261234, 10.937147853382642),
    "Pooled two-ETF": (1404, 210, 5.691715819693709, 2.4810291084980816, 9.22104118152331),
}
for scope, (observations, alerts, difference, low, high) in expected.items():
    row = effects.loc[scope]
    require(int(row.Observations) == observations and int(row.Alerts) == alerts, f"count mismatch: {scope}")
    require(np.isclose(row.Mean_Difference_bps, difference), f"mean difference mismatch: {scope}")
    require(np.isclose(row.Mean_Difference_bps_CI_Low, low), f"lower interval mismatch: {scope}")
    require(np.isclose(row.Mean_Difference_bps_CI_High, high), f"upper interval mismatch: {scope}")
    require(int(row.Valid_Block_Resamples) == 5000, f"bootstrap count mismatch: {scope}")

stress = pd.read_csv(OUT / "Assumed_Friction_Stress.csv")
pooled20 = stress[(stress.Scope.eq("Pooled two-ETF")) & stress.Assumed_Friction_bps.eq(20)].iloc[0]
require(int(pooled20.Alerted_Exceeds_N) == 66, "pooled 20-bps alerted count mismatch")
require(int(pooled20.Not_Alerted_Exceeds_N) == 153, "pooled 20-bps non-alerted count mismatch")
require(np.isclose(pooled20.Alerted_Exceeds_Rate, 0.3142857142857143), "pooled 20-bps rate mismatch")
require(pooled20.Rate_Difference_CI_Low > 0, "pooled 20-bps interval should exclude zero")

for path in [
    OUT / "Continuous_Gap_Alert_Summary.csv",
    OUT / "Continuous_Gap_Block_Bootstrap.csv.gz",
    OUT / "Continuous_Gap_Yearly_Correlations.csv",
    ROOT / "figures" / "Cost_Continuous_Gap_Analysis.pdf",
    ROOT / "docs" / "COST_AND_CONTINUOUS_GAP_RESULTS.md",
]:
    require(path.is_file() and path.stat().st_size > 0, f"missing evidence: {path}")

paper_text = "\n".join(page.get_text() for page in __import__("fitz").open(ROOT / "paper" / "main.pdf"))
require("5.69-basis-point" in paper_text, "paper omits pooled continuous-gap effect")
require("not an observed transaction cost" in paper_text, "paper omits friction warning")

print(json.dumps({
    "status": "PASS",
    "observations": 1404,
    "adaptive_alerts": 210,
    "pooled_mean_gap_difference_bps": expected["Pooled two-ETF"][2],
    "pooled_20bps_alerted_exceedance_rate": float(pooled20.Alerted_Exceeds_Rate),
}, indent=2))

