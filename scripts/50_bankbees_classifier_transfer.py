"""Common-feature classifier transfer and tuning-free robustness on BANKBEES.

Classifiers are trained only on NIFTYBEES and SBI ETF. Hyperparameters for the
tuned variants use source-fund validation only; BANKBEES labels are untouched
until the next-year external test. Locked variants use one fixed configuration
in every fold and therefore do not depend on sparse validation tuning.
"""
from pathlib import Path
import json, math
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parents[1]; DATA = ROOT / "data" / "processed"; OUT = ROOT / "outputs"
TARGET = "Y_Abnormal_Dislocation_95Q"
FILES = {"NIFTYBEES": "NIFTYBEES_Common_24_Feature_Panel.csv", "SBI ETF": "SBI_ETF_Common_24_Feature_Panel.csv", "BANKBEES": "BANKBEES_Common_24_Feature_Panel.csv"}
panels = {k: pd.read_csv(DATA / v, parse_dates=["Prediction_Date", "Target_Date"]) for k, v in FILES.items()}
features = [c for c in panels["BANKBEES"].columns if c.startswith("X_")]
assert len(features) == 24 and "X_Delivery_Pct_t" not in features
folds = [
    {"Fold": "Fold 1", "Train_End": "2022-12-31", "Validation_Year": 2023, "Test_Year": 2024},
    {"Fold": "Fold 2", "Train_End": "2023-12-31", "Validation_Year": 2024, "Test_Year": 2025},
    {"Fold": "Fold 3", "Train_End": "2024-12-31", "Validation_Year": 2025, "Test_Year": 2026},
]

def purge(prior, following):
    if prior.empty or following.empty: return prior.copy()
    return prior[prior.Target_Date < following.Prediction_Date.min()].copy()

def logit(c):
    return Pipeline([("scale", StandardScaler()), ("model", LogisticRegression(C=c, penalty="l2", solver="liblinear", max_iter=5000, random_state=42))])

def tree(depth, leaf, weight):
    return DecisionTreeClassifier(max_depth=depth, min_samples_leaf=leaf, class_weight=weight, random_state=42)

def forest(depth, leaf, max_features, weight):
    return RandomForestClassifier(n_estimators=400, max_depth=depth, min_samples_leaf=leaf, max_features=max_features, class_weight=weight, random_state=42, n_jobs=-1)

LOCKED = {
    "Locked Logistic": (lambda: logit(1.0), "C=1.0"),
    "Locked Tree": (lambda: tree(3, 25, None), "depth=3; leaf=25; weight=None"),
    "Locked Forest": (lambda: forest(5, 10, "sqrt", None), "depth=5; leaf=10; max_features=sqrt; weight=None"),
}
metrics=[]; tuning=[]; audits=[]; prediction_parts=[]
for spec in folds:
    source_train=[]; source_valid=[]
    for fund in ["NIFTYBEES", "SBI ETF"]:
        d=panels[fund]
        tr=d[d.Target_Date <= pd.Timestamp(spec["Train_End"])].copy(); va=d[d.Target_Date.dt.year.eq(spec["Validation_Year"])].copy()
        tr=purge(tr, va); tr["Source_Fund"]=fund; va["Source_Fund"]=fund
        source_train.append(tr); source_valid.append(va)
    train=pd.concat(source_train,ignore_index=True); valid=pd.concat(source_valid,ignore_index=True)
    test=panels["BANKBEES"][panels["BANKBEES"].Target_Date.dt.year.eq(spec["Test_Year"])].copy()
    Xtr=train[features]; ytr=train[TARGET].astype(int); Xva=valid[features]; yva=valid[TARGET].astype(int); Xte=test[features]; yte=test[TARGET].astype(int)
    audits.append({"Fold":spec["Fold"],"Validation_Year":spec["Validation_Year"],"BANKBEES_Test_Year":spec["Test_Year"],
                   "Source_Train_Rows":len(train),"Source_Train_Events":int(ytr.sum()),"Source_Validation_Rows":len(valid),
                   "Source_Validation_Events":int(yva.sum()),"BANKBEES_Test_Rows":len(test),"BANKBEES_Test_Events":int(yte.sum())})
    candidates={"Transferred Logistic":[],"Transferred Tree":[],"Transferred Forest":[]}
    for c in [.01,.1,1.,10.]: candidates["Transferred Logistic"].append((f"C={c}",logit(c)))
    for depth in [2,3,4,5]:
        for leaf in [10,25,50]:
            for weight in [None,"balanced"]: candidates["Transferred Tree"].append((f"depth={depth}; leaf={leaf}; weight={weight}",tree(depth,leaf,weight)))
    for depth in [3,5,None]:
        for leaf in [5,10,20]:
            for mf in ["sqrt",.5]:
                for weight in [None,"balanced_subsample"]: candidates["Transferred Forest"].append((f"depth={depth}; leaf={leaf}; max_features={mf}; weight={weight}",forest(depth,leaf,mf,weight)))
    selected={}
    for name, choices in candidates.items():
        scored=[]
        for params, model in choices:
            model.fit(Xtr,ytr); pv=model.predict_proba(Xva)[:,1]
            per_fund=[]
            for fund in ["NIFTYBEES","SBI ETF"]:
                mask=valid.Source_Fund.eq(fund); per_fund.append(average_precision_score(yva[mask],pv[mask]))
            score=float(np.mean(per_fund)); brier=float(brier_score_loss(yva,pv))
            tuning.append({"Fold":spec["Fold"],"Model":name,"Parameters":params,"Mean_Source_Fund_Validation_PR_AUC":score,"Pooled_Source_Validation_Brier":brier})
            scored.append((score,-brier,params,model))
        _,_,params,model=max(scored,key=lambda z:(z[0],z[1])); selected[name]=(model,params)
    models={name:model for name,(model,_) in selected.items()}
    for name,(factory,params) in LOCKED.items():
        model=factory(); model.fit(Xtr,ytr); models[name]=model
    scores={
        "Historical Prevalence":np.repeat(float(ytr.mean()),len(test)),
        "Current Absolute Gap":test.X_Abs_Dislocation_Pct_t.to_numpy(float),
        "Current Gap Ratio":test.X_Current_Abs_Gap_to_Threshold_Ratio.to_numpy(float),
        "Previous Event Persistence":(test.X_Abs_Dislocation_Pct_t>test.Rolling_Threshold_95Pct).astype(float).to_numpy(),
    }
    for name,model in models.items(): scores[name]=model.predict_proba(Xte)[:,1]
    pred=test[["Prediction_Date","Target_Date",TARGET,"Target_Abs_Dislocation_Pct"]].copy(); pred.insert(0,"Fold",spec["Fold"])
    for name,score in scores.items():
        k=max(1,math.ceil(.1*len(test))); order=np.argsort(-score,kind="stable")[:k]; tp=int(yte.iloc[order].sum())
        prob=name in models or name=="Historical Prevalence"
        metrics.append({"Fold":spec["Fold"],"Test_Year":spec["Test_Year"],"Model":name,"Observations":len(test),"Events":int(yte.sum()),
                        "PR_AUC":float(average_precision_score(yte,score)),"ROC_AUC":float(roc_auc_score(yte,score)),
                        "Brier_Score":float(brier_score_loss(yte,np.clip(score,1e-6,1-1e-6))) if prob else None,
                        "Top10_Alerts":k,"Top10_True_Positives":tp,"Top10_Precision":tp/k,"Top10_Recall":tp/max(1,int(yte.sum())),
                        "Parameters":selected[name][1] if name in selected else LOCKED[name][1] if name in LOCKED else "rule"})
        pred[name.replace(" ","_")+"_Score"]=score
    prediction_parts.append(pred)

metrics=pd.DataFrame(metrics); tuning=pd.DataFrame(tuning); audit=pd.DataFrame(audits); predictions=pd.concat(prediction_parts,ignore_index=True)
summary=metrics.groupby("Model",as_index=False).agg(Mean_PR_AUC=("PR_AUC","mean"),Min_PR_AUC=("PR_AUC","min"),Max_PR_AUC=("PR_AUC","max"),Mean_Brier=("Brier_Score","mean"),Total_Events=("Events","sum"))
metrics.to_csv(OUT/"BANKBEES_Common_Feature_Transfer_Metrics.csv",index=False,float_format="%.10g")
summary.to_csv(OUT/"BANKBEES_Common_Feature_Transfer_Summary.csv",index=False,float_format="%.10g")
tuning.to_csv(OUT/"BANKBEES_Common_Feature_Source_Tuning.csv",index=False,float_format="%.10g")
audit.to_csv(OUT/"BANKBEES_Common_Feature_Fold_Audit.csv",index=False)
predictions.to_csv(OUT/"BANKBEES_Common_Feature_Transfer_Predictions.csv",index=False,date_format="%Y-%m-%d",float_format="%.10g")

# Paired circular moving-block intervals for BANKBEES test-score differences.
models_for_ci=["Transferred Logistic","Transferred Tree","Transferred Forest","Locked Logistic","Locked Tree","Locked Forest"]
fold_parts=[x.reset_index(drop=True) for _,x in predictions.groupby("Fold",sort=True)]; rows=[]; rng=np.random.default_rng(5050); R=2000; L=5
for model in models_for_ci:
    vals=[]; attempts=0
    while len(vals)<R and attempts<R*5:
        attempts+=1; diffs=[]; valid=True
        for f in fold_parts:
            starts=rng.integers(0,len(f),size=int(np.ceil(len(f)/L))); ids=np.concatenate([(s+np.arange(L))%len(f) for s in starts])[:len(f)]
            z=f.iloc[ids]; y=z[TARGET].astype(int)
            if y.sum()==0: valid=False; break
            diffs.append(average_precision_score(y,z[model.replace(" ","_")+"_Score"])-average_precision_score(y,z["Current_Gap_Ratio_Score"]))
        if valid: vals.append(float(np.mean(diffs)))
    observed=float(summary.set_index("Model").loc[model,"Mean_PR_AUC"]-summary.set_index("Model").loc["Current Gap Ratio","Mean_PR_AUC"])
    rows.append({"Model_Minus_Gap_Ratio":model,"Observed_Mean_PR_AUC_Difference":observed,"CI_Low":float(np.quantile(vals,.025)),"CI_High":float(np.quantile(vals,.975)),"Valid_Resamples":len(vals)})
ci=pd.DataFrame(rows); ci.to_csv(OUT/"BANKBEES_Common_Feature_Paired_Intervals.csv",index=False,float_format="%.10g")
def clean_records(frame):
    return [{k:(None if pd.isna(v) else v.item() if isinstance(v,np.generic) else v) for k,v in row.items()} for row in frame.to_dict("records")]

result={"status":"PASS","design":"24 common features; source-only training/tuning; BANKBEES external tests; locked tuning-free variants",
        "features":len(features),"source_validation_events":audit.Source_Validation_Events.tolist(),"bankbees_test_events":audit.BANKBEES_Test_Events.tolist(),
        "summary":clean_records(summary),"paired_intervals":clean_records(ci)}
(OUT/"bankbees_common_feature_transfer_results.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
