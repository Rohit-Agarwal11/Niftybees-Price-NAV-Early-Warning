"""Evaluate deployable ex-ante alert policies without future test-year ranking.

The retrospective top-10% diagnostic in the original report is useful for
comparing ranking quality, but a live desk cannot know a test year's future
score distribution.  This script implements two policies that use only
information available at each decision date:

1. Locked: a strict exceedance of the validation-year 90th-percentile score.
2. Adaptive: a strict exceedance of the 90th percentile of the most recent
   252 validation/test scores observed strictly before the decision date.

Neither policy uses test labels to set or update its cutoff.
"""
from __future__ import annotations

from pathlib import Path
import json
import re
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier


warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
DATA, OUT, FIG = ROOT / "data" / "processed", ROOT / "outputs", ROOT / "figures"
OUT.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)

INPUT = DATA / "SBINIFTY50_Modeling_Dataset_Leakage_Safe_2021_to_2026.csv"
TUNING = OUT / "SBINIFTY50_Walk_Forward_Tuning.csv"
WALK_FORWARD_PREDICTIONS = OUT / "SBINIFTY50_Walk_Forward_Predictions.csv"
TARGET = "Y_Abnormal_Dislocation_95Q"
TARGET_ALERT_RATE = 0.10

DAILY_CSV = OUT / "SBINIFTY50_Online_Alert_Daily.csv"
FOLD_CSV = OUT / "SBINIFTY50_Online_Alert_Fold_Summary.csv"
MODEL_CSV = OUT / "SBINIFTY50_Online_Alert_Model_Summary.csv"
RESULTS_JSON = OUT / "sbinifty50_online_alert_policy_results.json"

MODEL_ORDER = [
    "Current Absolute Gap",
    "Current Gap Ratio",
    "Logistic Regression",
    "Decision Tree",
    "Random Forest",
]
FOLDS = [
    {"Fold": "Fold 1", "Train_End": "2022-12-31", "Validation_Year": 2023, "Test_Year": 2024},
    {"Fold": "Fold 2", "Train_End": "2023-12-31", "Validation_Year": 2024, "Test_Year": 2025},
    {"Fold": "Fold 3", "Train_End": "2024-12-31", "Validation_Year": 2025, "Test_Year": 2026},
]


def purge_prior(prior: pd.DataFrame, following: pd.DataFrame) -> pd.DataFrame:
    """Remove labels that overlap the following partition's feature date."""
    if prior.empty or following.empty:
        return prior.copy()
    return prior.loc[prior["Target_Date"] < following["Prediction_Date"].min()].copy()


def selected_parameter(tuning: pd.DataFrame, fold: str, model: str) -> str:
    rows = tuning[(tuning["Fold"] == fold) & (tuning["Model"] == model)].copy()
    if rows.empty:
        raise ValueError(f"No tuning rows for {fold}, {model}")
    return str(rows.sort_values(
        ["Validation_PR_AUC", "Validation_Brier"], ascending=[False, True]
    ).iloc[0]["Parameters"])


def make_model(name: str, parameters: str):
    if name == "Logistic Regression":
        c = float(parameters.split("=")[1])
        return Pipeline([
            ("scale", StandardScaler()),
            ("model", LogisticRegression(
                C=c, penalty="l2", solver="liblinear", max_iter=5000, random_state=42
            )),
        ])
    fields = dict(part.split("=", 1) for part in parameters.split("; "))
    depth = None if fields["depth"] == "None" else int(fields["depth"])
    weight = None if fields["weight"] == "None" else fields["weight"]
    if name == "Decision Tree":
        return DecisionTreeClassifier(
            max_depth=depth,
            min_samples_leaf=int(fields["leaf"]),
            class_weight=weight,
            random_state=42,
        )
    max_features = fields["max_features"]
    if re.fullmatch(r"\d+(\.\d+)?", max_features):
        max_features = float(max_features)
    return RandomForestClassifier(
        n_estimators=400,
        max_depth=depth,
        min_samples_leaf=int(fields["leaf"]),
        max_features=max_features,
        class_weight=weight,
        random_state=42,
        n_jobs=-1,
    )


def empirical_cutoff(scores: list[float] | np.ndarray) -> float:
    """Past-score 90th percentile; 'higher' avoids interpolation artifacts."""
    values = np.asarray(scores, dtype=float)
    if not len(values):
        raise ValueError("A cutoff requires at least one historical score")
    return float(np.quantile(values, 1 - TARGET_ALERT_RATE, method="higher"))


def scores_for(part: pd.DataFrame, models: dict[str, object], features: list[str]) -> dict[str, np.ndarray]:
    scores = {
        "Current Absolute Gap": part["X_Abs_Dislocation_Pct_t"].to_numpy(float),
        "Current Gap Ratio": part["X_Current_Abs_Gap_to_Threshold_Ratio"].to_numpy(float),
    }
    for name, model in models.items():
        scores[name] = model.predict_proba(part[features])[:, 1]
    return scores


def metric_row(part: pd.DataFrame) -> dict:
    alerts = int(part["Alert"].sum())
    events = int(part[TARGET].sum())
    true_positives = int(((part["Alert"] == 1) & (part[TARGET] == 1)).sum())
    return {
        "Observations": int(len(part)),
        "Events": events,
        "Alerts": alerts,
        "Realized_Alert_Rate": float(alerts / len(part)),
        "Alert_Rate_Drift_from_10Pct": float(alerts / len(part) - TARGET_ALERT_RATE),
        "True_Positives": true_positives,
        "Precision": float(true_positives / alerts) if alerts else None,
        "Recall": float(true_positives / events) if events else None,
        "Lift_over_Prevalence": (
            float((true_positives / alerts) / (events / len(part))) if alerts and events else None
        ),
        "Mean_Alerted_Next_Gap_bps": (
            float(100 * part.loc[part["Alert"].eq(1), "Target_Abs_Dislocation_Pct"].mean())
            if alerts else None
        ),
    }


df = pd.read_csv(INPUT, parse_dates=["Prediction_Date", "Target_Date"])
tuning = pd.read_csv(TUNING)
features = [column for column in df.columns if column.startswith("X_")]
daily_parts: list[pd.DataFrame] = []

for spec in FOLDS:
    fold = spec["Fold"]
    train = df[df["Target_Date"] <= pd.Timestamp(spec["Train_End"])].copy()
    validation = df[df["Target_Date"].dt.year.eq(spec["Validation_Year"])].copy()
    test = df[df["Target_Date"].dt.year.eq(spec["Test_Year"])].copy()
    train = purge_prior(train, validation)
    validation = purge_prior(validation, test)
    validation = validation.sort_values("Prediction_Date").reset_index(drop=True)
    test = test.sort_values("Prediction_Date").reset_index(drop=True)

    models = {}
    for name in ["Logistic Regression", "Decision Tree", "Random Forest"]:
        model = make_model(name, selected_parameter(tuning, fold, name))
        models[name] = model.fit(train[features], train[TARGET].astype(int))

    validation_scores = scores_for(validation, models, features)
    test_scores = scores_for(test, models, features)

    # Guard against accidental divergence from the already-audited walk-forward predictions.
    existing = pd.read_csv(WALK_FORWARD_PREDICTIONS)
    existing = existing[existing["Fold"].eq(fold)].sort_values("Prediction_Date").reset_index(drop=True)
    existing_columns = {
        "Current Absolute Gap": "Current_Absolute_Gap_Score",
        "Current Gap Ratio": "Current_Gap_Ratio_Score",
        "Logistic Regression": "Logistic_Regression_Score",
        "Decision Tree": "Decision_Tree_Score",
        "Random Forest": "Random_Forest_Score",
    }
    for name, column in existing_columns.items():
        if not np.allclose(test_scores[name], existing[column].to_numpy(float), rtol=1e-10, atol=1e-12):
            raise AssertionError(f"Rebuilt {name} scores differ from walk-forward output in {fold}")

    for name in MODEL_ORDER:
        validation_history = list(np.asarray(validation_scores[name], dtype=float))
        locked_cutoff = empirical_cutoff(validation_history)
        adaptive_history = validation_history.copy()
        for position, (_, row) in enumerate(test.iterrows()):
            score = float(test_scores[name][position])
            adaptive_cutoff = empirical_cutoff(adaptive_history[-252:])
            base = {
                "Fold": fold,
                "Validation_Year": spec["Validation_Year"],
                "Test_Year": spec["Test_Year"],
                "Prediction_Date": row["Prediction_Date"],
                "Target_Date": row["Target_Date"],
                "Model": name,
                "Score": score,
                TARGET: int(row[TARGET]),
                "Target_Abs_Dislocation_Pct": float(row["Target_Abs_Dislocation_Pct"]),
            }
            daily_parts.append(pd.DataFrame([{
                **base,
                "Policy": "Validation-locked",
                "Available_Past_Scores": len(validation_history),
                "Online_Cutoff": locked_cutoff,
                "Alert": int(score > locked_cutoff),
            }]))
            daily_parts.append(pd.DataFrame([{
                **base,
                "Policy": "Adaptive rolling-252",
                "Available_Past_Scores": min(252, len(adaptive_history)),
                "Online_Cutoff": adaptive_cutoff,
                "Alert": int(score > adaptive_cutoff),
            }]))
            # Today's score becomes available for tomorrow's cutoff; its label never enters the history.
            adaptive_history.append(score)

daily = pd.concat(daily_parts, ignore_index=True)
fold_rows = []
for keys, part in daily.groupby(["Fold", "Test_Year", "Model", "Policy"], sort=False):
    fold, test_year, model, policy = keys
    fold_rows.append({"Fold": fold, "Test_Year": int(test_year), "Model": model,
                      "Policy": policy, **metric_row(part)})
fold_summary = pd.DataFrame(fold_rows)

model_rows = []
for (model, policy), part in daily.groupby(["Model", "Policy"], sort=False):
    row = {"Model": model, "Policy": policy, **metric_row(part)}
    yearly = fold_summary[(fold_summary["Model"] == model) & (fold_summary["Policy"] == policy)]
    row["Mean_Yearly_Alert_Rate"] = float(yearly["Realized_Alert_Rate"].mean())
    row["Maximum_Absolute_Yearly_Drift"] = float(yearly["Alert_Rate_Drift_from_10Pct"].abs().max())
    model_rows.append(row)
model_summary = pd.DataFrame(model_rows)

for column in ["Prediction_Date", "Target_Date"]:
    daily[column] = pd.to_datetime(daily[column]).dt.strftime("%Y-%m-%d")
daily.to_csv(DAILY_CSV, index=False, float_format="%.17g")
fold_summary.to_csv(FOLD_CSV, index=False, float_format="%.17g")
model_summary.to_csv(MODEL_CSV, index=False, float_format="%.17g")

result = {
    "analysis": "Ex-ante alert policies using no future test-year scores or labels",
    "target_alert_rate": TARGET_ALERT_RATE,
    "cutoff_rule": "Strict score exceedance of empirical past-score 90th percentile",
    "policies": {
        "Validation-locked": "Validation-year score distribution fixed before test begins",
        "Adaptive rolling-252": "Most recent 252 validation/test scores observed strictly before date t",
    },
    "fold_summary": fold_summary.replace({np.nan: None}).to_dict("records"),
    "model_summary": model_summary.replace({np.nan: None}).to_dict("records"),
}
RESULTS_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")

sns.set_theme(style="whitegrid")
plot_data = fold_summary[fold_summary["Model"].isin([
    "Current Gap Ratio", "Logistic Regression", "Decision Tree", "Random Forest"
])].copy()
g = sns.relplot(
    data=plot_data,
    x="Test_Year",
    y="Realized_Alert_Rate",
    hue="Model",
    style="Model",
    col="Policy",
    kind="line",
    marker="o",
    height=4.2,
    aspect=1.05,
    facet_kws={"sharey": True},
)
for ax in g.axes.flat:
    ax.axhline(TARGET_ALERT_RATE, color="#555555", linestyle="--", linewidth=1)
    ax.set_xticks([2024, 2025, 2026])
    ax.yaxis.set_major_formatter(lambda value, _: f"{value:.0%}")
    ax.set_xlabel("Untouched test year")
    ax.set_ylabel("Realized alert rate")
g.set_titles("{col_name}")
g.figure.suptitle("Ex-ante policies reveal realized workload drift", y=1.04)
g.figure.savefig(FIG / "SBINIFTY50_Online_Alert_Workload.png", dpi=220, bbox_inches="tight")
plt.close(g.figure)

print(model_summary.to_string(index=False))
