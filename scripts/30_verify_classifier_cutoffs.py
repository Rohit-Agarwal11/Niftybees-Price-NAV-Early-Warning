"""Independent alert replay. Run from the repository root, or pass a model CSV.
The fingerprints are of sorted daily records from the repository at audit time,
quantized to 7 decimal places. When the daily CSV is present, also compare each row.
"""
import argparse, hashlib, json, math
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

NAMES=['Logistic Regression','Decision Tree','Random Forest']
PARAMS={
 'ETF':[(.01,3,10,'balanced',5,20,'sqrt',None),(10.,3,50,'balanced',3,5,'sqrt','balanced_subsample'),(.1,5,25,None,5,5,.5,'balanced_subsample')],
 'SBINIFTY50':[(.01,3,10,'balanced',5,20,'sqrt',None),(10.,2,25,'balanced',5,20,'sqrt',None),(.01,4,50,None,5,5,'sqrt','balanced_subsample')]}
FINGERPRINTS={
 'ETF':['01179d35','6cdc6fa4','83221ede','137da41a','b02d0dad','4c4ceaa8','8af6b861','d0bda907','134a01e1'],
 'SBINIFTY50':['1e58af0c','b009299d','488119c4','e6eac16f','218032ba','164876b9','5b242393','3aa33aa2','0691f026']}
TARGET='Y_Abnormal_Dislocation_95Q'
def models(p):
 c,dt_d,dt_l,dt_w,rf_d,rf_l,rf_f,rf_w=p
 return [make_pipeline(StandardScaler(),LogisticRegression(C=c,penalty='l2',solver='liblinear',max_iter=5000,random_state=42)),DecisionTreeClassifier(max_depth=dt_d,min_samples_leaf=dt_l,class_weight=dt_w,random_state=42),RandomForestClassifier(n_estimators=400,max_depth=rf_d,min_samples_leaf=rf_l,max_features=rf_f,class_weight=rf_w,random_state=42,n_jobs=-1)]
def cutoff(h):
 return float(np.quantile(h,.9,method='higher'))
def quant(x): return math.floor(x*1e7+.5)
def fingerprint(rows):
 h=2166136261
 for date,policy,score,threshold,n,alert in rows:
  s=f'{date}|{policy}|{quant(score)}|{quant(threshold)}|{n}|{alert}\n'
  for b in s.encode(): h=((h^b)*16777619)&0xffffffff
 return f'{h:08x}'
def replay(model_path,fund,daily_path=None):
 df=pd.read_csv(model_path,parse_dates=['Prediction_Date','Target_Date']).sort_values('Prediction_Date')
 features=[c for c in df if c.startswith('X_')]; assert len(features)==25
 daily=pd.read_csv(daily_path) if daily_path and daily_path.exists() else None
 results=[]
 for i,year in enumerate([2024,2025,2026]):
  test=df[df.Target_Date.dt.year.eq(year)]; val=df[df.Target_Date.dt.year.eq(year-1)&(df.Target_Date<test.Prediction_Date.min())]; train=df[(df.Target_Date.dt.year<=year-2)&(df.Target_Date<val.Prediction_Date.min())]
  assert train.Target_Date.max()<val.Prediction_Date.min() and val.Target_Date.max()<test.Prediction_Date.min()
  for j,(name,model) in enumerate(zip(NAMES,models(PARAMS[fund][i]))):
   model.fit(train[features],train[TARGET]); hist=list(model.predict_proba(val[features])[:,1]); locked=cutoff(hist); start=len(hist); scores=model.predict_proba(test[features])[:,1]; rows=[]
   for date,score in zip(test.Prediction_Date,scores):
    date=date.strftime('%Y-%m-%d'); window=hist[-252:]; adaptive=cutoff(window)
    rows.extend([(date,'Adaptive rolling-252',float(score),adaptive,len(window),int(score>adaptive)),(date,'Validation-locked',float(score),locked,start,int(score>locked))]); hist.append(score)
   fp=fingerprint(rows); expected=FINGERPRINTS[fund][i*3+j]; row={'fund':fund,'fold':i+1,'model':name,'rows':len(rows),'fingerprint':fp,'expected':expected,'fingerprint_match':fp==expected}
   if daily is not None:
    saved=daily[(daily.Fold==f'Fold {i+1}')&(daily.Model==name)].sort_values(['Prediction_Date','Policy']); got=pd.DataFrame(rows,columns=['Prediction_Date','Policy','Score','Online_Cutoff','Available_Past_Scores','Alert'])
    assert len(saved)==len(got)
    assert (saved[['Prediction_Date','Policy','Available_Past_Scores','Alert']].to_numpy()==got[['Prediction_Date','Policy','Available_Past_Scores','Alert']].to_numpy()).all()
    for c in ['Score','Online_Cutoff']: np.testing.assert_allclose(saved[c],got[c],rtol=1e-10,atol=1e-12)
    row['direct_row_comparison']='PASS'
   results.append(row); print(json.dumps(row),flush=True)
 return results
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path.cwd());p.add_argument('--fund',choices=['ETF','SBINIFTY50'],default='ETF');p.add_argument('--model',type=Path);p.add_argument('--daily',type=Path);a=p.parse_args()
 model=a.model or a.root/'data'/'processed'/f'{a.fund}_Modeling_Dataset_Leakage_Safe_2021_to_2026.csv'; daily=a.daily or a.root/'outputs'/f'{a.fund}_Online_Alert_Daily.csv'
 result=replay(model,a.fund,daily); assert all(x['fingerprint_match'] or x.get('direct_row_comparison')=='PASS' for x in result),'Fingerprint mismatch: compare full precision rows before concluding failure.'
