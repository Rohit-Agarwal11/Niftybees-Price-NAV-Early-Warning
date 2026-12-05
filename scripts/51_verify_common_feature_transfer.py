"""Assertions for the common-feature BANKBEES classifier transfer extension."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"outputs"; DATA=ROOT/"data"/"processed"
def req(x,msg):
    if not x: raise AssertionError(msg)
audit=json.loads((OUT/"Common_24_Feature_Panel_Audit.json").read_text())
req(audit["status"]=="PASS" and audit["feature_count"]==24,"common feature audit")
req(audit["excluded_original_feature"]=="X_Delivery_Pct_t","delivery exclusion")
fold=pd.read_csv(OUT/"BANKBEES_Common_Feature_Fold_Audit.csv")
req(fold.Source_Validation_Events.tolist()==[7,49,12],"source validation events")
req(fold.BANKBEES_Test_Events.tolist()==[20,3,33],"BANKBEES test events")
summary=pd.read_csv(OUT/"BANKBEES_Common_Feature_Transfer_Summary.csv").set_index("Model")
for name in ["Current Gap Ratio","Transferred Logistic","Transferred Tree","Transferred Forest","Locked Logistic","Locked Tree","Locked Forest"]:
    req(name in summary.index and np.isfinite(summary.loc[name,"Mean_PR_AUC"]),f"missing {name}")
req((OUT/"BANKBEES_Common_Feature_Paired_Intervals.csv").is_file(),"paired intervals")
paper=(ROOT/"paper"/"phase3_main.tex").read_text()
for phrase in ["Common-feature classifier transfer", "0.213 for the locked forest", "source validation periods contain 7, 49 and 12 events", "reduces the BANKBEES test set from 704 to 702 forecasts", "model minus ratio", "0.170 for the locked tree", "including zero for logistic and forest models"]:
    req(phrase in paper,f"paper missing {phrase}")
for phrase in ["The authors used ChatGPT (OpenAI)", "reviewed and validated the AI-assisted work", "take full responsibility for its accuracy, integrity and originality"]:
    req(phrase in paper,f"AI-use declaration missing required phrase: {phrase}")
for prohibited in ["AI detection score", "similarity score", "AI percentage", "similarity percentage"]:
    req(prohibited.lower() not in paper.lower(),f"paper contains prohibited score language: {prohibited}")
print(json.dumps({"status":"PASS","features":24,"source_validation_events":[7,49,12],"BANKBEES_test_events":[20,3,33],"mean_pr_auc":summary.Mean_PR_AUC.to_dict()},indent=2))
