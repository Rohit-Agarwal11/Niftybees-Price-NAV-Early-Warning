"""Paired circular moving-block bootstrap for frozen BANKBEES rule scores."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs'; R=5000
d=pd.read_csv(OUT/'BANKBEES_Rule_Walk_Forward_Predictions.csv')
models={'Gap ratio':'Current_Gap_Ratio_Score','Absolute gap':'Current_Absolute_Gap_Score','Persistence':'Previous_Event_Persistence_Score','Prevalence':'Historical_Prevalence_Score'}
folds=[x.reset_index(drop=True) for _,x in d.groupby('Fold',sort=True)]
rows=[]
for L in [5,10]:
 rng=np.random.default_rng(4200+L); samples=[]; attempts=0
 while len(samples)<R and attempts<R*4:
  attempts+=1; aps={k:[] for k in models}; valid=True
  for f in folds:
   starts=rng.integers(0,len(f),size=int(np.ceil(len(f)/L)))
   ids=np.concatenate([(s+np.arange(L))%len(f) for s in starts])[:len(f)]
   z=f.iloc[ids]; y=z.Y_Abnormal_Dislocation_95Q.astype(int)
   if y.sum()==0: valid=False; break
   for k,c in models.items(): aps[k].append(average_precision_score(y,z[c]))
  if valid: samples.append({k:float(np.mean(v)) for k,v in aps.items()})
 b=pd.DataFrame(samples); observed={k:float(np.mean([average_precision_score(f.Y_Abnormal_Dislocation_95Q,f[c]) for f in folds])) for k,c in models.items()}
 for other in ['Absolute gap','Persistence','Prevalence']:
  delta=b['Gap ratio']-b[other]
  rows.append({'Block_Length':L,'Comparison':'Gap ratio minus '+other,'Observed_Difference':observed['Gap ratio']-observed[other],
   'CI_Low':float(delta.quantile(.025)),'CI_High':float(delta.quantile(.975)),'Valid_Resamples':len(b),'Attempts':attempts})
out=pd.DataFrame(rows); out.to_csv(OUT/'BANKBEES_Paired_Block_Bootstrap.csv',index=False,float_format='%.17g')
result={'status':'PASS','resamples':R,'seed_rule':'4200 + block length','comparisons':rows}
(OUT/'bankbees_block_bootstrap_results.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
