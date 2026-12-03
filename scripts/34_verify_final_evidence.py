"""Check corrected delay, paired uncertainty and current-only queue outputs."""
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]; O=ROOT/'outputs'
s=pd.read_csv(O/'Corrected_NAV_Delay_Summary.csv').set_index(['ETF','Model'])
m=pd.read_csv(O/'Corrected_NAV_Delay_Metrics.csv')
expected={'ETF':[.1600043703,.146337,.110183,.153535], 'SBINIFTY50':[.1159106509,.130635,.097758,.122451]}
models=['Current Gap Ratio','Logistic Regression','Decision Tree','Random Forest']
assert len(m)==24 and len(s)==8
for fund, vals in expected.items():
 for model, val in zip(models,vals):
  got=s.loc[(fund,model),'Mean_PR_AUC']; assert abs(got-val)<5e-6,(fund,model,got,val)
  assert abs(got-m.loc[(m.ETF==fund)&(m.Model==model),'PR_AUC'].mean())<1e-12
p=pd.read_csv(O/'Corrected_NAV_Delay_Predictions.csv'); assert len(p)==5616
from sklearn.metrics import average_precision_score
for (fund,year,model),g in p.groupby(['ETF','Test_Year','Model']):
 row=m.loc[(m.ETF==fund)&(m.Test_Year==year)&(m.Model==model)].iloc[0]
 assert len(g)==row.Observations and g.Label.sum()==row.Events
 assert abs(average_precision_score(g.Label,g.Score)-row.PR_AUC)<1e-12
 assert (pd.to_datetime(g.NAV_Date)<pd.to_datetime(g.Prediction_Date)).all()
q=pd.read_csv(O/'Current_Only_Workload_Summary.csv'); a=q.loc[q.Test_Year.astype(str)=='All'].iloc[0]
assert tuple(a[k] for k in ['ETF_Date_Scores','Dates','Candidates','Review_Dates','Reviewed_Unknown','Reviewed_Known','Captured_Known_Events','Known_Events'])==(1418,709,213,145,2,143,31,127)
assert abs(a.Precision_Known-31/143)<1e-12 and abs(a.Recall_Known-31/127)<1e-12
panel=pd.read_csv(O/'Current_Only_Workload_Panel.csv'); assert len(panel)==1418 and panel.loc[panel.Selected].Date.is_unique
assert panel.Selected.sum()==145 and panel.Candidate.sum()==213
b=pd.read_csv(O/'SBI_Paired_Bootstrap_Results.csv'); print(b.to_string(index=False)); print('PASS: corrected delay predictions and PR-AUC, current-only queue counts and rates; SBI bootstrap table loaded.')
