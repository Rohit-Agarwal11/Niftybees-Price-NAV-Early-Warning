"""Build a benchmark-generic 24-feature panel shared by all three ETFs.

The original NIFTYBEES/SBI classifiers use 25 predictors. BANKBEES official
NSE files do not contain delivery percentage, so this robustness extension
removes only that field and renames benchmark-return columns generically.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUT = ROOT / "outputs"

COMMON_FEATURES = [
    "X_Dislocation_Pct_t", "X_Abs_Dislocation_Pct_t",
    "X_Dislocation_Lag_1_Pct", "X_Dislocation_Lag_2_Pct", "X_Dislocation_Lag_5_Pct",
    "X_Premium_Flag_t", "X_Abs_Dislocation_Mean_5D_Pct",
    "X_Abs_Dislocation_Mean_20D_Pct", "X_Abs_Dislocation_Std_20D_Pct",
    "X_Current_Abs_Gap_to_Threshold_Ratio", "X_ETF_Return_1D_Pct",
    "X_NAV_Return_1D_Pct", "X_Benchmark_Return_1D_Pct",
    "X_Tracking_Return_Difference_1D_Pct", "X_ETF_Return_5D_Pct",
    "X_Benchmark_Return_5D_Pct", "X_INDIA_VIX_Close_t",
    "X_INDIA_VIX_Change_1D_Pct", "X_VIX_Change_5D_Pct",
    "X_Log_ETF_Volume_t", "X_Volume_to_20D_Median",
    "X_Log_ETF_Turnover_t", "X_Average_Trade_Value_INR_t",
    "X_Intraday_Range_Pct_t",
]
BASE = [
    "Prediction_Date", "Target_Date", "Prediction_Timestamp_Rule",
    "Forecast_Horizon_Trading_Days", "Chronological_Split",
    "Threshold_Window_Start_Date", "Threshold_Observation_Count",
    "Rolling_Threshold_95Pct",
]
OUTCOME = ["Target_Signed_Dislocation_Pct", "Target_Abs_Dislocation_Pct", "Y_Abnormal_Dislocation_95Q"]


def original_panel(fund: str, filename: str) -> pd.DataFrame:
    d = pd.read_csv(DATA / filename, parse_dates=["Prediction_Date", "Target_Date", "Threshold_Window_Start_Date"])
    d = d.rename(columns={
        "X_NIFTY50_Return_1D_Pct": "X_Benchmark_Return_1D_Pct",
        "X_NIFTY50_Return_5D_Pct": "X_Benchmark_Return_5D_Pct",
    })
    d.insert(0, "Fund", fund)
    if d[BASE + COMMON_FEATURES + OUTCOME].isna().sum().sum():
        raise AssertionError(f"missing common-panel value for {fund}")
    return d[["Fund"] + BASE + COMMON_FEATURES + OUTCOME].copy()


def bankbees_panel() -> pd.DataFrame:
    m = pd.read_csv(DATA / "BANKBEES_Master_Merged_2021_to_2026.csv", parse_dates=["Date", "Next_Market_Date"])
    v = m[m["Complete_Case"].eq(1)].copy().reset_index(drop=True)
    v["Prediction_Date"] = v["Date"]
    v["Target_Date"] = v["Next_Market_Date"]
    v["X_ETF_Return_1D_Pct"] = v["ETF_Close"].pct_change(fill_method=None) * 100
    v["X_NAV_Return_1D_Pct"] = v["NAV"].pct_change(fill_method=None) * 100
    v["X_Benchmark_Return_1D_Pct"] = v["NIFTY_BANK_Close"].pct_change(fill_method=None) * 100
    v["X_Tracking_Return_Difference_1D_Pct"] = v["X_ETF_Return_1D_Pct"] - v["X_Benchmark_Return_1D_Pct"]
    v["X_ETF_Return_5D_Pct"] = (v["ETF_Close"] / v["ETF_Close"].shift(5) - 1) * 100
    v["X_Benchmark_Return_5D_Pct"] = (v["NIFTY_BANK_Close"] / v["NIFTY_BANK_Close"].shift(5) - 1) * 100
    v["X_VIX_Change_5D_Pct"] = (v["INDIA_VIX_Close"] / v["INDIA_VIX_Close"].shift(5) - 1) * 100
    v["X_Dislocation_Pct_t"] = v["Price_NAV_Dislocation_Pct"]
    v["X_Abs_Dislocation_Pct_t"] = v["Abs_Dislocation_Pct"]
    for lag in (1, 2, 5):
        v[f"X_Dislocation_Lag_{lag}_Pct"] = v["Price_NAV_Dislocation_Pct"].shift(lag)
    v["X_Premium_Flag_t"] = (v["Price_NAV_Dislocation_Pct"] > 0).astype(int)
    v["X_Abs_Dislocation_Mean_5D_Pct"] = v["Abs_Dislocation_Pct"].rolling(5).mean()
    v["X_Abs_Dislocation_Mean_20D_Pct"] = v["Abs_Dislocation_Pct"].rolling(20).mean()
    v["X_Abs_Dislocation_Std_20D_Pct"] = v["Abs_Dislocation_Pct"].rolling(20).std(ddof=1)
    v["X_Log_ETF_Volume_t"] = np.log1p(v["ETF_Volume"])
    v["X_Volume_to_20D_Median"] = v["ETF_Volume"] / v["ETF_Volume"].rolling(20).median()
    v["X_Log_ETF_Turnover_t"] = np.log1p(v["ETF_Turnover_INR"])
    v["X_Average_Trade_Value_INR_t"] = v["ETF_Turnover_INR"] / v["ETF_Trades"].replace(0, np.nan)
    v["X_Intraday_Range_Pct_t"] = v["ETF_Intraday_Range_Pct"]
    v["X_INDIA_VIX_Close_t"] = v["INDIA_VIX_Close"]
    v["X_INDIA_VIX_Change_1D_Pct"] = v["INDIA_VIX_Pct_Change"]
    window = 252
    v["Rolling_Threshold_95Pct"] = v["Abs_Dislocation_Pct"].rolling(window, min_periods=window).quantile(.95)
    v["Threshold_Observation_Count"] = v["Abs_Dislocation_Pct"].rolling(window, min_periods=1).count().astype(int)
    v["Threshold_Window_Start_Date"] = v["Prediction_Date"].shift(window - 1)
    v["X_Current_Abs_Gap_to_Threshold_Ratio"] = v["X_Abs_Dislocation_Pct_t"] / v["Rolling_Threshold_95Pct"]
    v["Target_Abs_Dislocation_Pct"] = v["Next_Abs_Dislocation_Pct"]
    v["Target_Signed_Dislocation_Pct"] = v["Next_Signed_Dislocation_Pct"]
    v["Y_Abnormal_Dislocation_95Q"] = (v["Target_Abs_Dislocation_Pct"] > v["Rolling_Threshold_95Pct"]).astype("Int64")
    v["Chronological_Split"] = np.select(
        [v["Target_Date"] <= pd.Timestamp("2024-12-31"), v["Target_Date"] <= pd.Timestamp("2025-12-31")],
        ["Train", "Validation"], default="Test")
    eligible = (v["Rolling_Threshold_95Pct"].notna() & v["Next_Complete_Case"].eq(1)
                & v["Target_Abs_Dislocation_Pct"].notna() & v[COMMON_FEATURES].notna().all(axis=1))
    v = v[eligible].copy()
    # Match the original fixed-boundary purge used to construct the two source panels.
    drop = []
    for prior, following in [("Train", "Validation"), ("Validation", "Test")]:
        nxt = v[v["Chronological_Split"].eq(following)]
        prv = v[v["Chronological_Split"].eq(prior)]
        if len(nxt) and len(prv):
            drop.extend(prv.index[prv["Target_Date"] >= nxt["Prediction_Date"].min()].tolist())
    v = v.drop(index=drop)
    v["Fund"] = "BANKBEES"
    v["Prediction_Timestamp_Rule"] = "After date-t official AMFI NAV publication; all date-t market data known"
    v["Forecast_Horizon_Trading_Days"] = 1
    return v[["Fund"] + BASE + COMMON_FEATURES + OUTCOME].copy()


panels = {
    "NIFTYBEES": original_panel("NIFTYBEES", "ETF_Modeling_Dataset_Leakage_Safe_2021_to_2026.csv"),
    "SBI ETF": original_panel("SBI ETF", "SBINIFTY50_Modeling_Dataset_Leakage_Safe_2021_to_2026.csv"),
    "BANKBEES": bankbees_panel(),
}
audit = {"status": "PASS", "feature_count": len(COMMON_FEATURES), "excluded_original_feature": "X_Delivery_Pct_t", "funds": {}}
for fund, d in panels.items():
    if d[COMMON_FEATURES].isna().any().any():
        raise AssertionError(f"missing common feature for {fund}")
    path = DATA / f"{fund.replace(' ', '_')}_Common_24_Feature_Panel.csv"
    d.to_csv(path, index=False, date_format="%Y-%m-%d", float_format="%.10g")
    audit["funds"][fund] = {
        "rows": len(d), "events": int(d.Y_Abnormal_Dislocation_95Q.sum()),
        "first_target": str(d.Target_Date.min().date()), "last_target": str(d.Target_Date.max().date()),
    }
(OUT / "Common_24_Feature_Panel_Audit.json").write_text(json.dumps(audit, indent=2) + "\n")
print(json.dumps(audit, indent=2))
