"""Prepare a separately sourced, same-benchmark SBI Nifty 50 ETF panel.

The market files are the six user-downloaded NSE security archives.  The NAV
files are the two official AMFI Excel exports for scheme 135106 / ISIN
INF200KA1FS1.  Historical NSE ticker SETFNIF50 and the replacement ticker
SBINIFTY50 are retained in ``Source_Symbol`` and mapped to one canonical ETF.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DATA = ROOT / "data" / "processed"
OUT = ROOT / "outputs"
DATA.mkdir(parents=True, exist_ok=True)
OUT.mkdir(exist_ok=True)

MARKET_OUT = DATA / "SBINIFTY50_EQ_Market_Data_2021_to_2026_Clean.csv"
NAV_OUT = DATA / "SBINIFTY50_NAV_AMFI_official_2021_to_2026.csv"
MASTER_OUT = DATA / "SBINIFTY50_Master_Merged_2021_to_2026.csv"
MODEL_OUT = DATA / "SBINIFTY50_Modeling_Dataset_Leakage_Safe_2021_to_2026.csv"
AUDIT_OUT = OUT / "SBINIFTY50_Data_Preparation_Audit.json"


def unique_dates(frame, name):
    if frame["Date"].duplicated().any():
        raise ValueError(f"{name} contains duplicate dates")


# 1. Normalize and concatenate immutable NSE downloads.
parts = []
for path in sorted((RAW / "sbinifty50_market").glob("SBINIFTY50_*.csv.csv")):
    frame = pd.read_csv(path)
    frame.columns = frame.columns.str.strip()
    frame["Source_File"] = path.name
    parts.append(frame)
if len(parts) != 6:
    raise FileNotFoundError("Expected six yearly SBI ETF market CSV files")
market = pd.concat(parts, ignore_index=True)
market["Date"] = pd.to_datetime(market["Date"], errors="raise")
market = market.sort_values("Date").reset_index(drop=True)
assert len(market) == 1456
assert set(market["Symbol"].str.strip()) == {"SETFNIF50", "SBINIFTY50"}
assert set(market["Series"].str.strip()) == {"EQ"}
unique_dates(market, "SBI market")
numeric_market = [c for c in market.columns if c not in {"Symbol", "Series", "Date", "Source_File"}]
for col in numeric_market:
    market[col] = pd.to_numeric(market[col].astype(str).str.replace(",", "", regex=False), errors="raise")
market.to_csv(MARKET_OUT, index=False, date_format="%Y-%m-%d", float_format="%.8f")

# 2. Normalize official AMFI exports.
nav_parts = []
for path in sorted((RAW / "sbinifty50_nav").glob("AMFI_SBINIFTY50_NAV_*.xlsx")):
    frame = pd.read_excel(path, sheet_name="Historical NAV Data", header=4)
    frame = frame.rename(columns={"Net Asset Value": "NAV"})
    frame = frame[["Date", "NAV", "Plan", "Option"]].copy()
    frame["Date"] = pd.to_datetime(frame["Date"], errors="raise")
    frame["NAV"] = pd.to_numeric(frame["NAV"], errors="raise")
    frame["SOURCE_FILE"] = path.name
    nav_parts.append(frame)
if len(nav_parts) != 2:
    raise FileNotFoundError("Expected two official AMFI SBI ETF Excel files")
nav = pd.concat(nav_parts, ignore_index=True).sort_values("Date").drop_duplicates("Date", keep="last")
nav.insert(0, "AUDIT_DATE", nav["Date"].dt.strftime("%Y-%m-%d"))
nav.insert(2, "Scheme Code", 135106)
nav.insert(3, "NAV Name", "SBI Nifty 50 ETF")
nav.insert(5, "ISIN", "INF200KA1FS1")
nav["SOURCE_URL"] = "https://www.amfiindia.com/net-asset-value/nav-history"
unique_dates(nav, "SBI NAV")
assert nav["Date"].min() == pd.Timestamp("2021-01-01")
assert nav["Date"].max() == pd.Timestamp("2026-11-16")
nav[["AUDIT_DATE", "Date", "Scheme Code", "NAV Name", "Plan", "Option", "ISIN", "NAV", "SOURCE_FILE", "SOURCE_URL"]].to_csv(
    NAV_OUT, index=False, date_format="%Y-%m-%d", float_format="%.8f"
)

# 3. Merge with the already-audited common Nifty 50 and India VIX controls.
m = market.rename(columns={
    "Symbol": "Source_Symbol", "Series": "ETF_Series", "Prev Close": "ETF_Prev_Close",
    "Open Price": "ETF_Open", "High Price": "ETF_High", "Low Price": "ETF_Low",
    "Last Price": "ETF_Last", "Close Price": "ETF_Close", "Average Price": "ETF_Average_Price",
    "Total Traded Quantity": "ETF_Volume", "Turnover ₹": "ETF_Turnover_INR",
    "No. of Trades": "ETF_Trades", "Deliverable Qty": "ETF_Deliverable_Qty",
    "% Dly Qt to Traded Qty": "ETF_Delivery_Pct",
})
m["ETF_Symbol"] = "SBINIFTY50"
m["ETF_Intraday_Range_Pct"] = (m["ETF_High"] - m["ETF_Low"]) / m["ETF_Close"] * 100
m["ETF_Extreme_Range_Flag"] = (m["ETF_Intraday_Range_Pct"] > 5).astype(int)
delivery_calc = m["ETF_Deliverable_Qty"] / m["ETF_Volume"] * 100
m["ETF_Delivery_Audit_Flag"] = np.where((delivery_calc - m["ETF_Delivery_Pct"]).abs() <= .10, "OK", "CHECK_SOURCE")

nifty = pd.read_csv(DATA / "NIFTY50_Historical_2021_to_2026_Clean.csv", parse_dates=["Date"]).rename(columns={
    "Open": "NIFTY50_Open", "High": "NIFTY50_High", "Low": "NIFTY50_Low", "Close": "NIFTY50_Close"
})
vix = pd.read_csv(DATA / "INDIA_VIX_Historical_2021_to_2026_Clean.csv", parse_dates=["Date"]).rename(columns={
    "Open": "INDIA_VIX_Open", "High": "INDIA_VIX_High", "Low": "INDIA_VIX_Low",
    "Close": "INDIA_VIX_Close", "% Change": "INDIA_VIX_Pct_Change", "Data Quality Flag": "VIX_Quality_Flag"
})

keep = ["Date", "Source_Symbol", "ETF_Symbol", "ETF_Series", "ETF_Prev_Close", "ETF_Open", "ETF_High",
        "ETF_Low", "ETF_Last", "ETF_Close", "ETF_Average_Price", "ETF_Volume", "ETF_Turnover_INR",
        "ETF_Trades", "ETF_Deliverable_Qty", "ETF_Delivery_Pct", "ETF_Intraday_Range_Pct",
        "ETF_Extreme_Range_Flag", "ETF_Delivery_Audit_Flag", "Source_File"]
master = m[keep].merge(nav[["Date", "NAV"]], on="Date", how="left", validate="one_to_one")
master["Price_NAV_Dislocation_Pct"] = (master["ETF_Close"] - master["NAV"]) / master["NAV"] * 100
master["Abs_Dislocation_Pct"] = master["Price_NAV_Dislocation_Pct"].abs()
master = master.merge(nifty[["Date", "NIFTY50_Open", "NIFTY50_High", "NIFTY50_Low", "NIFTY50_Close"]], on="Date", how="left", validate="one_to_one")
master = master.merge(vix[["Date", "INDIA_VIX_Open", "INDIA_VIX_High", "INDIA_VIX_Low", "INDIA_VIX_Close", "INDIA_VIX_Pct_Change", "VIX_Quality_Flag"]], on="Date", how="left", validate="one_to_one")
master["VIX_Quality_Flag"] = master["VIX_Quality_Flag"].fillna("MISSING")
master["NAV_Available"] = master["NAV"].notna().astype(int)
master["VIX_Available"] = master["INDIA_VIX_Close"].notna().astype(int)
master["Complete_Case"] = (master["NAV_Available"].eq(1) & master["NIFTY50_Close"].notna() &
                           master["VIX_Available"].eq(1) & master["VIX_Quality_Flag"].eq("OK")).astype(int)
master.to_csv(MASTER_OUT, index=False, date_format="%Y-%m-%d", float_format="%.8f")

# 4. Reproduce the same frozen feature and label definitions used for NIFTYBEES.
master["Next_Market_Date"] = master["Date"].shift(-1)
master["Next_Complete_Case"] = master["Complete_Case"].shift(-1)
master["Next_Abs_Dislocation_Pct"] = master["Abs_Dislocation_Pct"].shift(-1)
master["Next_Signed_Dislocation_Pct"] = master["Price_NAV_Dislocation_Pct"].shift(-1)
v = master.loc[master["Complete_Case"].eq(1)].copy().reset_index(drop=True)
v["Prediction_Date"] = v["Date"]
v["Target_Date"] = v["Next_Market_Date"]
v["X_ETF_Return_1D_Pct"] = v["ETF_Close"].pct_change(fill_method=None) * 100
v["X_NAV_Return_1D_Pct"] = v["NAV"].pct_change(fill_method=None) * 100
v["X_NIFTY50_Return_1D_Pct"] = v["NIFTY50_Close"].pct_change(fill_method=None) * 100
v["X_Tracking_Return_Difference_1D_Pct"] = v["X_ETF_Return_1D_Pct"] - v["X_NIFTY50_Return_1D_Pct"]
v["X_ETF_Return_5D_Pct"] = (v["ETF_Close"] / v["ETF_Close"].shift(5) - 1) * 100
v["X_NIFTY50_Return_5D_Pct"] = (v["NIFTY50_Close"] / v["NIFTY50_Close"].shift(5) - 1) * 100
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
v["X_Delivery_Pct_t"] = v["ETF_Delivery_Pct"]
v["X_Intraday_Range_Pct_t"] = v["ETF_Intraday_Range_Pct"]
v["X_NIFTY50_Close_t"] = v["NIFTY50_Close"]
v["X_INDIA_VIX_Close_t"] = v["INDIA_VIX_Close"]
v["X_INDIA_VIX_Change_1D_Pct"] = v["INDIA_VIX_Pct_Change"]
v["Rolling_Threshold_95Pct"] = v["Abs_Dislocation_Pct"].rolling(252, min_periods=252).quantile(.95)
v["Threshold_Observation_Count"] = v["Abs_Dislocation_Pct"].rolling(252, min_periods=1).count().astype(int)
v["Threshold_Window_Start_Date"] = v["Prediction_Date"].shift(251)
v["X_Current_Abs_Gap_to_Threshold_Ratio"] = v["X_Abs_Dislocation_Pct_t"] / v["Rolling_Threshold_95Pct"]
v["Target_Abs_Dislocation_Pct"] = v["Next_Abs_Dislocation_Pct"]
v["Target_Signed_Dislocation_Pct"] = v["Next_Signed_Dislocation_Pct"]
v["Y_Abnormal_Dislocation_95Q"] = (v["Target_Abs_Dislocation_Pct"] > v["Rolling_Threshold_95Pct"]).astype("Int64")
v["Y_Above_0_50_Pct"] = (v["Target_Abs_Dislocation_Pct"] > .50).astype("Int64")
v["Y_Above_1_00_Pct"] = (v["Target_Abs_Dislocation_Pct"] > 1).astype("Int64")

features = [
    "X_Dislocation_Pct_t", "X_Abs_Dislocation_Pct_t", "X_Dislocation_Lag_1_Pct", "X_Dislocation_Lag_2_Pct",
    "X_Dislocation_Lag_5_Pct", "X_Premium_Flag_t", "X_Abs_Dislocation_Mean_5D_Pct",
    "X_Abs_Dislocation_Mean_20D_Pct", "X_Abs_Dislocation_Std_20D_Pct", "X_Current_Abs_Gap_to_Threshold_Ratio",
    "X_ETF_Return_1D_Pct", "X_NAV_Return_1D_Pct", "X_NIFTY50_Return_1D_Pct",
    "X_Tracking_Return_Difference_1D_Pct", "X_ETF_Return_5D_Pct", "X_NIFTY50_Return_5D_Pct",
    "X_INDIA_VIX_Close_t", "X_INDIA_VIX_Change_1D_Pct", "X_VIX_Change_5D_Pct", "X_Log_ETF_Volume_t",
    "X_Volume_to_20D_Median", "X_Log_ETF_Turnover_t", "X_Average_Trade_Value_INR_t", "X_Delivery_Pct_t",
    "X_Intraday_Range_Pct_t",
]
eligible = (v["Rolling_Threshold_95Pct"].notna() & v["Next_Complete_Case"].eq(1) &
            v[features].notna().all(axis=1) & v["Target_Abs_Dislocation_Pct"].notna())
v = v.loc[eligible].copy()
v["Chronological_Split"] = np.select(
    [v["Target_Date"] <= pd.Timestamp("2024-12-31"), v["Target_Date"] <= pd.Timestamp("2025-12-31")],
    ["Train", "Validation"], default="Test"
)
v["Purged_Boundary_Overlap"] = 0
for prior, following in [("Train", "Validation"), ("Validation", "Test")]:
    first_prediction = v.loc[v["Chronological_Split"].eq(following), "Prediction_Date"].min()
    mask = v["Chronological_Split"].eq(prior) & v["Target_Date"].ge(first_prediction)
    v.loc[mask, "Purged_Boundary_Overlap"] = 1
v = v.loc[v["Purged_Boundary_Overlap"].eq(0)].copy()
v["Prediction_Timestamp_Rule"] = "After date-t official AMFI NAV publication; all date-t market data known"
v["Forecast_Horizon_Trading_Days"] = 1
v["Feature_Cutoff_Date"] = v["Prediction_Date"]
model_cols = ["Prediction_Date", "Target_Date", "Prediction_Timestamp_Rule", "Forecast_Horizon_Trading_Days",
              "Chronological_Split", "Feature_Cutoff_Date", "Threshold_Window_Start_Date",
              "Threshold_Observation_Count", "Rolling_Threshold_95Pct"] + features + [
              "Target_Signed_Dislocation_Pct", "Target_Abs_Dislocation_Pct", "Y_Abnormal_Dislocation_95Q",
              "Y_Above_0_50_Pct", "Y_Above_1_00_Pct"]
v[model_cols].to_csv(MODEL_OUT, index=False, date_format="%Y-%m-%d", float_format="%.8f")

audit = {
    "market_rows": len(market), "market_first": str(market.Date.min().date()), "market_last": str(market.Date.max().date()),
    "source_symbol_counts": market["Symbol"].value_counts().to_dict(), "nav_rows": len(nav),
    "nav_first": str(nav.Date.min().date()), "nav_last": str(nav.Date.max().date()),
    "master_rows": len(master), "complete_cases": int(master["Complete_Case"].sum()),
    "model_rows": len(v), "events": int(v["Y_Abnormal_Dislocation_95Q"].sum()),
    "event_rate": float(v["Y_Abnormal_Dislocation_95Q"].mean()),
    "scheme_code": 135106, "isin": "INF200KA1FS1",
}
AUDIT_OUT.write_text(json.dumps(audit, indent=2), encoding="utf-8")
print(json.dumps(audit, indent=2))
