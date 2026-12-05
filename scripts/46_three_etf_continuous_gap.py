"""Continuous next-gap and assumed-friction screening diagnostics for 3 ETFs."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs'; COSTS=[5,10,20,30]; R=5000; L=5
files={'NIFTYBEES':OUT/'ETF_Online_Alert_Daily.csv','SBI ETF':OUT/'SBINIFTY50_Online_Alert_Daily.csv','BANKBEES':OUT/'BANKBEES_Online_Alert_Daily.csv'}
parts=[]
for fund,path in files.items():
 x=pd.read_csv(path,parse_dates=['Target_Date']); x=x[x.Model.eq('Current Gap Ratio')&x.Policy.eq('Adaptive rolling-252')].copy()
 x['Fund']=fund; x['Target_Abs_Dislocation_bps']=100*x.Target_Abs_Dislocation_Pct; parts.append(x)
panel=pd.concat(parts,ignore_index=True).sort_values(['Target_Date','Fund'])
scopes=[(f,p.copy()) for f,p in panel.groupby('Fund',sort=False)]+[('Pooled three-ETF',panel.copy())]
effects=[]; stress=[]; rng=np.random.default_rng(46)
for scope,p in scopes:
 a=p[p.Alert.eq(1)].Target_Abs_Dislocation_bps; n=p[p.Alert.eq(0)].Target_Abs_Dislocation_bps
 dates=list(p.Target_Date.drop_duplicates()); groups={d:p.index[p.Target_Date.eq(d)].tolist() for d in dates}
 vals=[]
 for _ in range(R):
  starts=rng.integers(0,len(dates),size=int(np.ceil(len(dates)/L)))
  pos=np.concatenate([(s+np.arange(L))%len(dates) for s in starts])[:len(dates)]
  ids=[i for j in pos for i in groups[dates[j]]]; z=p.loc[ids]; aa=z[z.Alert.eq(1)].Target_Abs_Dislocation_bps; nn=z[z.Alert.eq(0)].Target_Abs_Dislocation_bps
  if len(aa) and len(nn): vals.append([aa.mean()-nn.mean(),*[aa.gt(c).mean()-nn.gt(c).mean() for c in COSTS]])
 b=np.asarray(vals)
 effects.append({'Scope':scope,'Observations':len(p),'Alerts':int(p.Alert.sum()),'Mean_Alerted_bps':float(a.mean()),'Mean_Not_Alerted_bps':float(n.mean()),
  'Mean_Difference_bps':float(a.mean()-n.mean()),'CI_Low':float(np.quantile(b[:,0],.025)),'CI_High':float(np.quantile(b[:,0],.975)),'Valid_Resamples':len(b)})
 for j,c in enumerate(COSTS,1):
  stress.append({'Scope':scope,'Assumed_Friction_bps':c,'Alerted_N':len(a),'Alerted_Exceeds_N':int(a.gt(c).sum()),'Alerted_Exceeds_Rate':float(a.gt(c).mean()),
   'Not_Alerted_N':len(n),'Not_Alerted_Exceeds_N':int(n.gt(c).sum()),'Not_Alerted_Exceeds_Rate':float(n.gt(c).mean()),
   'Rate_Difference':float(a.gt(c).mean()-n.gt(c).mean()),'CI_Low':float(np.quantile(b[:,j],.025)),'CI_High':float(np.quantile(b[:,j],.975))})
pd.DataFrame(effects).to_csv(OUT/'Three_ETF_Continuous_Gap_Effects.csv',index=False)
pd.DataFrame(stress).to_csv(OUT/'Three_ETF_Assumed_Friction_Stress.csv',index=False)
result={'status':'PASS','warning':'Assumed-friction exceedance is a screening sensitivity, not observed cost, return, or executable profit','effects':effects,'stress':stress}
(OUT/'three_etf_continuous_gap_results.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
