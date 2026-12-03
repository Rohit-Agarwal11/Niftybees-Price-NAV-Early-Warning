"""Reconstruct normal-model features, labels and transparent alert cutoffs from saved inputs."""
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
for fund in ['ETF','SBINIFTY50']:
    data=ROOT/'data'/'processed'; m=pd.read_csv(data/f'{fund}_Master_Merged_2021_to_2026.csv',parse_dates=['Date']).sort_values('Date'); d=pd.read_csv(data/f'{fund}_Modeling_Dataset_Leakage_Safe_2021_to_2026.csv',parse_dates=['Prediction_Date','Target_Date','Feature_Cutoff_Date','Threshold_Window_Start_Date'])
    assert len(m)==1456 and m.Date.is_unique and len(d)==1185
    m['Next_Date']=m.Date.shift(-1); m['Next_Gap']=m.Abs_Dislocation_Pct.shift(-1); m['Next_Complete']=m.Complete_Case.shift(-1)
    v=m.loc[m.Complete_Case.eq(1)].copy(); assert len(v)==1446
    a=v.Abs_Dislocation_Pct; g=v.Price_NAV_Dislocation_Pct; q=a.rolling(252).quantile(.95)
    et=v.ETF_Close.pct_change(fill_method=None)*100; ix=v.NIFTY50_Close.pct_change(fill_method=None)*100
    f=pd.DataFrame({'Prediction_Date':v.Date,'X_Dislocation_Pct_t':g,'X_Abs_Dislocation_Pct_t':a,'X_Premium_Flag_t':g.gt(0).astype(int),'X_Abs_Dislocation_Mean_5D_Pct':a.rolling(5).mean(),'X_Abs_Dislocation_Mean_20D_Pct':a.rolling(20).mean(),'X_Abs_Dislocation_Std_20D_Pct':a.rolling(20).std(),'X_Current_Abs_Gap_to_Threshold_Ratio':a/q,'X_ETF_Return_1D_Pct':et,'X_NAV_Return_1D_Pct':v.NAV.pct_change(fill_method=None)*100,'X_NIFTY50_Return_1D_Pct':ix,'X_Tracking_Return_Difference_1D_Pct':et-ix,'X_ETF_Return_5D_Pct':(v.ETF_Close/v.ETF_Close.shift(5)-1)*100,'X_NIFTY50_Return_5D_Pct':(v.NIFTY50_Close/v.NIFTY50_Close.shift(5)-1)*100,'X_INDIA_VIX_Close_t':v.INDIA_VIX_Close,'X_INDIA_VIX_Change_1D_Pct':v.INDIA_VIX_Pct_Change,'X_VIX_Change_5D_Pct':(v.INDIA_VIX_Close/v.INDIA_VIX_Close.shift(5)-1)*100,'X_Log_ETF_Volume_t':np.log1p(v.ETF_Volume),'X_Volume_to_20D_Median':v.ETF_Volume/v.ETF_Volume.rolling(20).median(),'X_Log_ETF_Turnover_t':np.log1p(v.ETF_Turnover_INR),'X_Average_Trade_Value_INR_t':v.ETF_Turnover_INR/v.ETF_Trades,'X_Delivery_Pct_t':v.ETF_Delivery_Pct,'X_Intraday_Range_Pct_t':v.ETF_Intraday_Range_Pct,'q':q,'start':v.Date.shift(251),'next_date':v.Next_Date,'next_gap':v.Next_Gap,'next_complete':v.Next_Complete})
    for lag in [1,2,5]: f[f'X_Dislocation_Lag_{lag}_Pct']=g.shift(lag)
    compare=d.merge(f,on='Prediction_Date',validate='one_to_one',suffixes=('_stored','_rebuilt')); assert len(compare)==len(d)
    cols=[c for c in d if c.startswith('X_')]; assert len(cols)==25
    for c in cols: np.testing.assert_allclose(compare[c+'_stored'],compare[c+'_rebuilt'],rtol=1e-8,atol=1e-5)
    np.testing.assert_allclose(compare.Rolling_Threshold_95Pct,compare.q,atol=1e-6,rtol=0); np.testing.assert_allclose(compare.Target_Abs_Dislocation_Pct,compare.next_gap,atol=1e-6,rtol=0)
    assert compare.Target_Date.eq(compare.next_date).all() and compare.next_complete.eq(1).all() and compare.Threshold_Window_Start_Date.eq(compare.start).all() and compare.Threshold_Observation_Count.eq(252).all() and compare.Feature_Cutoff_Date.eq(compare.Prediction_Date).all()
    assert compare.Y_Abnormal_Dislocation_95Q.eq(compare.Target_Abs_Dislocation_Pct.gt(compare.Rolling_Threshold_95Pct)).all()
    daily=pd.read_csv(ROOT/'outputs'/f'{fund}_Online_Alert_Daily.csv',parse_dates=['Prediction_Date','Target_Date']); assert daily.Alert.eq(daily.Score.gt(daily.Online_Cutoff)).all()
    n=0
    for year in [2024,2025,2026]:
        test=d[d.Target_Date.dt.year.eq(year)].sort_values('Prediction_Date'); val=d[d.Target_Date.dt.year.eq(year-1)&d.Target_Date.lt(test.Prediction_Date.min())].sort_values('Prediction_Date'); train=d[d.Target_Date.dt.year.le(year-2)&d.Target_Date.lt(val.Prediction_Date.min())]; assert train.Target_Date.max()<val.Prediction_Date.min() and val.Target_Date.max()<test.Prediction_Date.min()
        for name,col in [('Current Absolute Gap','X_Abs_Dislocation_Pct_t'),('Current Gap Ratio','X_Current_Abs_Gap_to_Threshold_Ratio')]:
            hist=list(val[col]); locked=np.quantile(hist,.9,method='higher'); saved=daily[daily.Test_Year.eq(year)&daily.Model.eq(name)]
            for (_,x),(_,y),(_,z) in zip(test.iterrows(),saved[saved.Policy.eq('Adaptive rolling-252')].sort_values('Prediction_Date').iterrows(),saved[saved.Policy.eq('Validation-locked')].sort_values('Prediction_Date').iterrows()):
                assert x.Prediction_Date==y.Prediction_Date==z.Prediction_Date
                np.testing.assert_allclose([x[col],x[col],np.quantile(hist[-252:],.9,method='higher'),locked],[y.Score,z.Score,y.Online_Cutoff,z.Online_Cutoff],atol=1e-9,rtol=0)
                assert y.Available_Past_Scores==min(252,len(hist)) and z.Available_Past_Scores==len(val)
                hist.append(x[col]); n+=2
    assert n==2808
    print(f'PASS {fund}: {len(d)} labels, {len(d)*25} predictors, {n} independently recalculated transparent-rule cutoffs, {len(daily)} alert decisions.')
