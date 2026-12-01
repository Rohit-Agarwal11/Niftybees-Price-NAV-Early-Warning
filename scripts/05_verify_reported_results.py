"""Fail loudly if a reproduced value differs from the second-review report."""
from pathlib import Path
import json

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUT = ROOT / "outputs"

market = pd.read_csv(DATA / "NIFTYBEES_EQ_Market_Data_2021_to_2026_Clean.csv")
nav = pd.read_csv(DATA / "NIFTYBEES_NAV_AMFI_official_2021_to_2026_Updated.csv")
master = pd.read_csv(DATA / "ETF_Master_Merged_2021_to_2026.csv")
analysis = pd.read_csv(DATA / "ETF_Analysis_Ready_2021_to_2026.csv")
model = pd.read_csv(DATA / "ETF_Modeling_Dataset_Leakage_Safe_2021_to_2026.csv")
results = json.loads((OUT / "model_results.json").read_text(encoding="utf-8"))

assert len(market) == 1456
assert len(nav) == 1451
assert len(master) == 1456
assert len(analysis) == 1446
assert len(model) == 1185
assert int(model["Y_Abnormal_Dislocation_95Q"].sum()) == 80

expected_splits = {"Train": (725, 41), "Validation": (246, 5), "Test": (214, 34)}
for split, (rows, events) in expected_splits.items():
    part = model[model["Chronological_Split"].eq(split)]
    assert len(part) == rows
    assert int(part["Y_Abnormal_Dislocation_95Q"].sum()) == events

test = {r["Model"]: r for r in results["metrics"] if r["Split"] == "Test"}
expected_pr_auc = {
    "Historical Prevalence": 0.159,
    "Current Gap Rule": 0.290,
    "Logistic Regression": 0.267,
    "Decision Tree": 0.206,
    "Random Forest": 0.202,
}
for name, expected in expected_pr_auc.items():
    # The report presents model metrics to three decimals. Rebuilding the merged
    # CSV can alter later floating-point digits without altering a reported value.
    assert round(test[name]["PR_AUC"], 3) == expected, (name, test[name]["PR_AUC"], expected)

assert round(test["Logistic Regression"]["Brier_Score"], 3) == 0.134
assert round(test["Decision Tree"]["Brier_Score"], 3) == 0.152
assert round(test["Random Forest"]["Brier_Score"], 3) == 0.162

budget = {r["Model"]: r for r in results["budget_metrics"] if r["Split"] == "Test"}
assert budget["Current Gap Rule"]["Alerts"] == 22
assert budget["Current Gap Rule"]["True_Positives"] == 8
assert abs(budget["Current Gap Rule"]["Precision_at_Budget"] - 8 / 22) < 1e-12
assert results["selected_model"] == "Random Forest"

# Additional final-paper robustness evidence.
size = pd.read_csv(OUT / "ETF_Dislocation_Size_by_Alert.csv").set_index("Group")
assert int(size.loc["Alerted", "Observations"]) == 72
assert int(size.loc["Alerted", "Events"]) == 19
assert round(size.loc["Alerted", "Mean_Abs_Dislocation_bps"], 2) == 18.49
assert round(size.loc["Not alerted", "Mean_Abs_Dislocation_bps"], 2) == 12.49
size_json = json.loads((OUT / "dislocation_size_results.json").read_text(encoding="utf-8"))
assert round(size_json["effect"]["Mean_Difference_bps"], 2) == 6.00
assert [round(x, 2) for x in size_json["effect"]["Mean_Difference_95Pct_CI"]] == [2.84, 9.45]

nav_stress = pd.read_csv(OUT / "ETF_NAV_Timing_Stress_Summary.csv").set_index("Model")
assert round(nav_stress.loc["Current Gap Ratio", "Mean_PR_AUC"], 3) == 0.160
assert round(nav_stress.loc["Random Forest", "Mean_PR_AUC"], 3) == 0.161
boost = json.loads((OUT / "gradient_boosting_results.json").read_text(encoding="utf-8"))
assert round(boost["summary"]["Mean_PR_AUC"], 3) == 0.145

# Deployable ex-ante alert policies added after the second review.
online = pd.read_csv(OUT / "ETF_Online_Alert_Model_Summary.csv")
adaptive_gap = online[(online["Model"] == "Current Gap Ratio") &
                      (online["Policy"] == "Adaptive rolling-252")].iloc[0]
locked_gap = online[(online["Model"] == "Current Gap Ratio") &
                    (online["Policy"] == "Validation-locked")].iloc[0]
assert int(adaptive_gap["Alerts"]) == 108
assert int(adaptive_gap["True_Positives"]) == 29
assert abs(adaptive_gap["Precision"] - 29 / 108) < 1e-12
assert abs(adaptive_gap["Recall"] - 29 / 65) < 1e-12
assert int(locked_gap["Alerts"]) == 156
assert int(locked_gap["True_Positives"]) == 35

online_folds = pd.read_csv(OUT / "ETF_Online_Alert_Fold_Summary.csv")
gap_adaptive_folds = online_folds[(online_folds["Model"] == "Current Gap Ratio") &
                                  (online_folds["Policy"] == "Adaptive rolling-252")]
assert dict(zip(gap_adaptive_folds["Test_Year"], gap_adaptive_folds["Alerts"])) == {
    2024: 50, 2025: 9, 2026: 49
}

# Sparse-validation tuning sensitivity.
tuning_sensitivity = pd.read_csv(OUT / "ETF_Tuning_Sensitivity.csv")
assert dict(tuning_sensitivity.groupby("Fold")["Validation_Events"].first()) == {
    "Fold 1": 2, "Fold 2": 26, "Fold 3": 5
}
f1_rf = tuning_sensitivity[(tuning_sensitivity["Fold"] == "Fold 1") &
                           (tuning_sensitivity["Model"] == "Random Forest")].iloc[0]
assert int(f1_rf["Configurations_Tied_for_Best"]) == 3
assert int(f1_rf["Configurations_Within_0_01_of_Best"]) == 12

print("PASS: all data counts, split counts, reported metrics, ex-ante alert policies and robustness results match the final paper.")
