"""Replay transparent alert queue without conditioning alert eligibility on future data.
This sensitivity uses all current complete cases and a full 252 past-score history,
including dates not used in the original labelled evaluation. Outcome attachment
is performed only after alert decisions. This is a historical replay, not a live test.
"""
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs'
parts=[]
for fund in ['ETF','SBINIFTY50']:
    raw=pd.read_csv(ROOT/'data'/'processed'/f'{fund}_Master_Merged_2021_to_2026.csv',parse_dates=['Date']).sort_values('Date')
    # Next outcome is separate from features and cannot affect score eligibility.
    outcome=raw[['Date']].copy(); outcome['Target_Date']=raw.Date.shift(-1); outcome['Target_Gap']=raw.Abs_Dislocation_Pct.shift(-1).where(raw.Complete_Case.shift(-1).eq(1))
    v=raw.loc[raw.Complete_Case.eq(1),['Date','Abs_Dislocation_Pct']].copy()
    v['Label_Threshold']=v.Abs_Dislocation_Pct.rolling(252,min_periods=252).quantile(.95)
    v['Score']=v.Abs_Dislocation_Pct/v.Label_Threshold
    v['Cutoff']=v.Score.shift().rolling(252,min_periods=1).apply(lambda a: np.quantile(a[np.isfinite(a)],.9,method='higher') if np.isfinite(a).any() else np.nan,raw=True)
    v['Past_Score_Count']=v.Score.shift().rolling(252,min_periods=1).count()
    v=v.loc[v.Date.between('2023-12-29','2026-11-13')].dropna(subset=['Score','Cutoff']).copy()
    v['ETF']=fund; v['Candidate']=v.Score.gt(v.Cutoff); v['Priority']=v.Score/v.Cutoff
    v['Test_Year']=np.select([v.Date.lt('2024-12-31'),v.Date.lt('2025-12-31')],[2024,2025],default=2026)
    # Attach outcome only after computing the score/candidate.
    v=v.merge(outcome,on='Date',validate='one_to_one'); v['Label']=v.Target_Gap.gt(v.Label_Threshold).where(v.Target_Gap.notna()).astype('Int64')
    parts.append(v)
panel=pd.concat(parts,ignore_index=True).sort_values(['Date','ETF']); panel['Selected']=False
winners=panel.loc[panel.Candidate].sort_values(['Date','Priority','ETF'],ascending=[True,False,True]).drop_duplicates('Date').index
panel.loc[winners,'Selected']=True
assert panel.loc[panel.Selected].Date.is_unique
summary=[]
for year,p in list(panel.groupby('Test_Year'))+[('All',panel)]:
    known=p.Label.notna(); selected=p.Selected; events=p.loc[known,'Label'].sum(); captured=p.loc[selected & known,'Label'].sum()
    summary.append(dict(Test_Year=year,ETF_Date_Scores=len(p),Dates=p.Date.nunique(),Unknown_Outcome_ETF_Dates=int((~known).sum()),Candidates=int(p.Candidate.sum()),Review_Dates=int(selected.sum()),Reviewed_Unknown=int((selected&~known).sum()),Reviewed_Known=int((selected&known).sum()),Captured_Known_Events=int(captured),Known_Events=int(events),Precision_Known=captured/max(1,(selected&known).sum()),Recall_Known=captured/max(1,events)))
panel.to_csv(OUT/'Current_Only_Workload_Panel.csv',index=False); pd.DataFrame(summary).to_csv(OUT/'Current_Only_Workload_Summary.csv',index=False); print(pd.DataFrame(summary).to_string(index=False))
