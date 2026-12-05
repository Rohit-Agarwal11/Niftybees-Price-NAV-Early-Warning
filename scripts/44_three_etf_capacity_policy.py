"""Past-only three-ETF queue with at most one review per date."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs'
files={'NIFTYBEES':OUT/'ETF_Online_Alert_Daily.csv','SBI ETF':OUT/'SBINIFTY50_Online_Alert_Daily.csv','BANKBEES':OUT/'BANKBEES_Online_Alert_Daily.csv'}
parts=[]
for fund,path in files.items():
 x=pd.read_csv(path,parse_dates=['Prediction_Date','Target_Date'])
 x=x[x.Model.eq('Current Gap Ratio')&x.Policy.eq('Adaptive rolling-252')].copy()
 x['Fund']=fund; x['Priority_Score']=x.Score/x.Online_Cutoff.replace(0,np.nan); x['Candidate']=x.Alert.astype(int); parts.append(x)
panel=pd.concat(parts,ignore_index=True).sort_values(['Prediction_Date','Fund']); panel['Selected_For_Review']=0
for _,ids in panel[panel.Candidate.eq(1)].groupby('Prediction_Date').groups.items():
 win=panel.loc[list(ids)].sort_values(['Priority_Score','Fund'],ascending=[False,True]).index[0]; panel.loc[win,'Selected_For_Review']=1
panel['Captured_Event']=panel.Selected_For_Review*panel.Y_Abnormal_Dislocation_95Q
queue=panel[panel.Selected_For_Review.eq(1)].copy()
rows=[]
for year,p in panel.groupby('Test_Year'):
 q=p[p.Selected_For_Review.eq(1)]; candidates=p[p.Candidate.eq(1)].groupby('Prediction_Date').size()
 rows.append({'Test_Year':int(year),'ETF_Date_Observations':len(p),'Candidate_ETF_Alerts':int(p.Candidate.sum()),
  'Distinct_Review_Dates':q.Prediction_Date.nunique(),'Dates_With_Multiple_Candidates':int((candidates>1).sum()),
  'ETF_Events':int(p.Y_Abnormal_Dislocation_95Q.sum()),'Captured_ETF_Events':int(q.Captured_Event.sum()),
  'Queue_Precision':float(q.Captured_Event.mean()) if len(q) else None,
  'ETF_Event_Recall':float(q.Captured_Event.sum()/p.Y_Abnormal_Dislocation_95Q.sum())})
summary=pd.DataFrame(rows)
for c in ['Prediction_Date','Target_Date']:
 panel[c]=panel[c].dt.strftime('%Y-%m-%d'); queue[c]=queue[c].dt.strftime('%Y-%m-%d')
panel.to_csv(OUT/'Three_ETF_Online_Candidate_Panel.csv',index=False,float_format='%.17g')
queue.to_csv(OUT/'Three_ETF_One_Review_Per_Day_Queue.csv',index=False,float_format='%.17g')
summary.to_csv(OUT/'Three_ETF_Capacity_Policy_Yearly.csv',index=False,float_format='%.17g')
overall={'ETF_Date_Observations':len(panel),'Candidate_ETF_Alerts':int(panel.Candidate.sum()),'Distinct_Review_Dates':queue.Prediction_Date.nunique(),
 'ETF_Events':int(panel.Y_Abnormal_Dislocation_95Q.sum()),'Captured_ETF_Events':int(queue.Captured_Event.sum()),
 'Queue_Precision':float(queue.Captured_Event.mean()),'ETF_Event_Recall':float(queue.Captured_Event.sum()/panel.Y_Abnormal_Dislocation_95Q.sum())}
(OUT/'three_etf_capacity_policy_results.json').write_text(json.dumps({'status':'PASS','policy':'Per-ETF past-only cutoff; at most one review per date by current score/cutoff','overall':overall,'yearly':rows},indent=2)+'\n')
print(json.dumps(overall,indent=2))
