"""Corrected delayed-NAV stress test on both ETFs.
Run in the repository root with pinned requirements. No normal outputs are overwritten.
Scenario: preceding complete observation's official NAV; dates for which this is
older than the previous market session are flagged. Labels remain retrospective
normal-NAV outcomes, not features. Benchmark tracking difference stays unchanged.
"""
import argparse, math
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score,brier_score_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

TARGET='Y_Abnormal_Dislocation_95Q'
def grid():
 for c in [.01,.1,1.,10.]:
  yield 'Logistic Regression',f'C={c}',make_pipeline(StandardScaler(),LogisticRegression(C=c,penalty='l2',solver='liblinear',max_iter=5000,random_state=42))
 for depth in [2,3,4,5]:
  for leaf in [10,25,50]:
   for weight in [None,'balanced']:
    yield 'Decision Tree',f'{depth}/{leaf}/{weight}',DecisionTreeClassifier(max_depth=depth,min_samples_leaf=leaf,class_weight=weight,random_state=42)
 for depth in [3,5,None]:
  for leaf in [5,10,20]:
   for mf in ['sqrt',.5]:
    for weight in [None,'balanced_subsample']:
     yield 'Random Forest',f'{depth}/{leaf}/{mf}/{weight}',RandomForestClassifier(n_estimators=400,max_depth=depth,min_samples_leaf=leaf,max_features=mf,class_weight=weight,random_state=42,n_jobs=-1)

def prepare(root,fund):
 data=root/'data'/'processed'; m=pd.read_csv(data/f'{fund}_Master_Merged_2021_to_2026.csv',parse_dates=['Date']).sort_values('Date').reset_index(drop=True)
 d=pd.read_csv(data/f'{fund}_Modeling_Dataset_Leakage_Safe_2021_to_2026.csv',parse_dates=['Prediction_Date','Target_Date']).sort_values('Prediction_Date')
 m['Previous_Market_Date']=m.Date.shift(); v=m[m.Complete_Case.eq(1)].copy().reset_index(drop=True)
 v['Previous_Complete_Date']=v.Date.shift(); v['Older_Than_Previous_Session']=v.Previous_Complete_Date.ne(v.Previous_Market_Date)
 old=v.NAV.shift(); gap=100*(v.ETF_Close-old)/old; abs_gap=gap.abs(); threshold=abs_gap.rolling(252,min_periods=252).quantile(.95)
 # Do not replace the tracking-return difference: the original is ETF minus NIFTY50 return, not ETF minus NAV return.
 f=pd.DataFrame({'Prediction_Date':v.Date,'Older_Than_Previous_Session':v.Older_Than_Previous_Session,'Previous_Complete_Date':v.Previous_Complete_Date,
 'X_Dislocation_Pct_t':gap,'X_Abs_Dislocation_Pct_t':abs_gap,'X_Dislocation_Lag_1_Pct':gap.shift(1),'X_Dislocation_Lag_2_Pct':gap.shift(2),'X_Dislocation_Lag_5_Pct':gap.shift(5),
 'X_Premium_Flag_t':gap.gt(0).astype(int),'X_Abs_Dislocation_Mean_5D_Pct':abs_gap.rolling(5).mean(),'X_Abs_Dislocation_Mean_20D_Pct':abs_gap.rolling(20).mean(),'X_Abs_Dislocation_Std_20D_Pct':abs_gap.rolling(20).std(),
 'X_Current_Abs_Gap_to_Threshold_Ratio':abs_gap/threshold,'X_NAV_Return_1D_Pct':old.pct_change(fill_method=None)*100})
 replace=[c for c in f if c.startswith('X_')]; features=[c for c in d if c.startswith('X_')]; assert len(features)==25
 out=d.drop(columns=replace).merge(f,on='Prediction_Date',how='left',validate='one_to_one').dropna(subset=features+[TARGET]); return out,features

def run(root,fund):
 d,features=prepare(root,fund); rows=[]; pred=[]
 for year in [2024,2025,2026]:
  test=d[d.Target_Date.dt.year.eq(year)]; valid=d[d.Target_Date.dt.year.eq(year-1)&(d.Target_Date<test.Prediction_Date.min())]; train=d[(d.Target_Date.dt.year<=year-2)&(d.Target_Date<valid.Prediction_Date.min())]
  assert train.Target_Date.max()<valid.Prediction_Date.min() and valid.Target_Date.max()<test.Prediction_Date.min()
  selected={}
  for name,params,m in grid():
   m.fit(train[features],train[TARGET]); p=m.predict_proba(valid[features])[:,1]; key=(average_precision_score(valid[TARGET],p),-brier_score_loss(valid[TARGET],p))
   if name not in selected or key>selected[name][0]: selected[name]=(key,params,m)
  scores={'Current Gap Ratio':('rule',test.X_Current_Abs_Gap_to_Threshold_Ratio.to_numpy())}; scores.update({k:(v[1],v[2].predict_proba(test[features])[:,1]) for k,v in selected.items()})
  for name,(params,score) in scores.items():
   y=test[TARGET].to_numpy(int); k=math.ceil(len(y)*.1); idx=np.argsort(-score,kind='stable')[:k]; tp=int(y[idx].sum()); row={'ETF':fund,'Test_Year':year,'Model':name,'Selected_Parameters':params,'Observations':len(y),'Events':int(y.sum()),'PR_AUC':average_precision_score(y,score),'Retrospective_Alerts':k,'True_Positives':tp,'Precision':tp/k,'Recall':tp/int(y.sum()),'Older_NAV_Than_Previous_Session_Rows':int(test.Older_Than_Previous_Session.sum())}; rows.append(row); print(row,flush=True)
   for date,target,older,navdate,label,s in zip(test.Prediction_Date,test.Target_Date,test.Older_Than_Previous_Session,test.Previous_Complete_Date,y,score): pred.append({'ETF':fund,'Test_Year':year,'Model':name,'Prediction_Date':date,'Target_Date':target,'Older_NAV_Than_Previous_Session':older,'NAV_Date':navdate,'Label':label,'Score':s})
 return pd.DataFrame(rows),pd.DataFrame(pred)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path.cwd());p.add_argument('--fund',choices=['ETF','SBINIFTY50','both'],default='both');a=p.parse_args(); funds=['ETF','SBINIFTY50'] if a.fund=='both' else [a.fund]; result=[run(a.root,f) for f in funds]; metrics=pd.concat([x[0] for x in result]); preds=pd.concat([x[1] for x in result]); out=a.root/'outputs';out.mkdir(exist_ok=True); metrics.to_csv(out/'Corrected_NAV_Delay_Metrics.csv',index=False); preds.to_csv(out/'Corrected_NAV_Delay_Predictions.csv',index=False); metrics.groupby(['ETF','Model'],as_index=False).agg(Folds=('Test_Year','nunique'),Mean_PR_AUC=('PR_AUC','mean')).to_csv(out/'Corrected_NAV_Delay_Summary.csv',index=False)
