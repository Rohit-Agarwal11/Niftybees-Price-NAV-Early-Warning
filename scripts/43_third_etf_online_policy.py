"""Past-score-only BANKBEES adaptive alert policy."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data'/'processed'; OUT=ROOT/'outputs'
d=pd.read_csv(DATA/'BANKBEES_Rule_Validation_Dataset_2021_to_2026.csv',parse_dates=['Prediction_Date','Target_Date'])
parts=[]
for i,year in enumerate([2024,2025,2026],1):
 valid=d[d.Target_Date.dt.year.eq(year-1)].sort_values('Prediction_Date')
 test=d[d.Target_Date.dt.year.eq(year)].sort_values('Prediction_Date')
 history=valid.X_Current_Abs_Gap_to_Threshold_Ratio.astype(float).tolist()
 for _,r in test.iterrows():
  cutoff=float(np.quantile(history[-252:],.9,method='higher')); score=float(r.X_Current_Abs_Gap_to_Threshold_Ratio)
  parts.append({'ETF':'BANKBEES','Fold':f'Fold {i}','Validation_Year':year-1,'Test_Year':year,
   'Prediction_Date':r.Prediction_Date,'Target_Date':r.Target_Date,'Model':'Current Gap Ratio','Policy':'Adaptive rolling-252',
   'Score':score,'Available_Past_Scores':min(252,len(history)),'Online_Cutoff':cutoff,'Alert':int(score>cutoff),
   'Y_Abnormal_Dislocation_95Q':int(r.Y_Abnormal_Dislocation_95Q),'Target_Abs_Dislocation_Pct':float(r.Target_Abs_Dislocation_Pct)})
  history.append(score)
daily=pd.DataFrame(parts)
daily.to_csv(OUT/'BANKBEES_Online_Alert_Daily.csv',index=False,date_format='%Y-%m-%d',float_format='%.17g')
rows=[]
for year,p in daily.groupby('Test_Year'):
 a=p[p.Alert.eq(1)]; tp=int(a.Y_Abnormal_Dislocation_95Q.sum()); ev=int(p.Y_Abnormal_Dislocation_95Q.sum())
 rows.append({'Test_Year':int(year),'Observations':len(p),'Events':ev,'Alerts':len(a),'Realized_Alert_Rate':len(a)/len(p),
  'True_Positives':tp,'Precision':tp/len(a) if len(a) else None,'Recall':tp/ev if ev else None,
  'Mean_Alerted_Next_Gap_bps':a.Target_Abs_Dislocation_Pct.mean()*100 if len(a) else None})
summary=pd.DataFrame(rows); summary.to_csv(OUT/'BANKBEES_Online_Alert_Yearly.csv',index=False)
result={'status':'PASS','policy':'Strict exceedance of past-only rolling-252 90th-percentile score cutoff','yearly':rows,
 'overall':{'observations':len(daily),'events':int(daily.Y_Abnormal_Dislocation_95Q.sum()),'alerts':int(daily.Alert.sum()),
 'true_positives':int((daily.Alert*daily.Y_Abnormal_Dislocation_95Q).sum())}}
(OUT/'bankbees_online_alert_policy_results.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
