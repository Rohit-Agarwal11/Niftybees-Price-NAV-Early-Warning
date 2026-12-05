"""Frozen-rule annual external validation for BANKBEES (2024--2026)."""
from pathlib import Path
import json, math
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data'/'processed'; OUT=ROOT/'outputs'
d=pd.read_csv(DATA/'BANKBEES_Rule_Validation_Dataset_2021_to_2026.csv',parse_dates=['Prediction_Date','Target_Date'])
rows=[]; preds=[]
for i,year in enumerate([2024,2025,2026],1):
 p=d[d.Target_Date.dt.year.eq(year)].copy().sort_values('Prediction_Date')
 y=p.Y_Abnormal_Dislocation_95Q.astype(int).to_numpy()
 scores={'Historical Prevalence':np.full(len(p),d[d.Target_Date.dt.year.lt(year)].Y_Abnormal_Dislocation_95Q.mean()),
         'Current Absolute Gap':p.X_Abs_Dislocation_Pct_t.to_numpy(),
         'Current Gap Ratio':p.X_Current_Abs_Gap_to_Threshold_Ratio.to_numpy(),
         'Previous Event Persistence':p.Previous_Event_Persistence.to_numpy()}
 q=p[['Prediction_Date','Target_Date','Y_Abnormal_Dislocation_95Q','Target_Abs_Dislocation_Pct']].copy(); q.insert(0,'Fold',f'Fold {i}')
 for name,s in scores.items():
  k=max(1,math.ceil(.1*len(p))); alert=np.zeros(len(p),int); alert[np.argsort(-s,kind='stable')[:k]]=1
  tp=int(((alert==1)&(y==1)).sum())
  rows.append({'Fold':f'Fold {i}','Test_Year':year,'Model':name,'Observations':len(p),'Events':int(y.sum()),
   'Event_Rate':float(y.mean()),'PR_AUC':float(average_precision_score(y,s)),
   'ROC_AUC':float(roc_auc_score(y,s)) if len(set(y))>1 else None,'Top10_Alerts':k,'Top10_TP':tp,
   'Top10_Precision':tp/k,'Top10_Recall':tp/max(1,int(y.sum()))})
  q[name.replace(' ','_')+'_Score']=s
 preds.append(q)
metrics=pd.DataFrame(rows); predictions=pd.concat(preds,ignore_index=True)
metrics.to_csv(OUT/'BANKBEES_Rule_Walk_Forward_Metrics.csv',index=False,float_format='%.17g')
predictions.to_csv(OUT/'BANKBEES_Rule_Walk_Forward_Predictions.csv',index=False,date_format='%Y-%m-%d',float_format='%.17g')
summary=metrics.groupby('Model',as_index=False).agg(Folds=('Fold','nunique'),Mean_PR_AUC=('PR_AUC','mean'),Min_PR_AUC=('PR_AUC','min'),Max_PR_AUC=('PR_AUC','max'),Total_Events=('Events','sum'))
result={'status':'PASS','design':'Prespecified current-gap rule external validation; annual untouched 2024-2026 tests',
 'folds':metrics.to_dict('records'),'summary':summary.to_dict('records')}
(OUT/'bankbees_rule_validation_results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
