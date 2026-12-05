"""Prepare the prespecified BANKBEES external-validation panel.

Official identities are frozen as NSE symbol BANKBEES, AMFI scheme 140087,
ISIN INF204KB15I9, and benchmark NIFTY BANK.  Missing same-date NAVs are not
filled.  NSE quote exports do not contain delivery quantity, so this extension
validates the explainable gap rule rather than changing the classifier design.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, DATA, OUT = ROOT/'data'/'raw', ROOT/'data'/'processed', ROOT/'outputs'
DATA.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)

# Market and benchmark: retain official immutable exports in data/raw.
parts=[]
for p in sorted((RAW/'bankbees_market').glob('Quote-Equity-BANKBEES-*.csv')):
    x=pd.read_csv(p); x.columns=x.columns.str.strip(); x['Source_File']=p.name; parts.append(x)
if len(parts)!=6: raise FileNotFoundError('Expected six BANKBEES market files')
m=pd.concat(parts,ignore_index=True)
m=m.rename(columns={'DATE':'Date','SERIES':'Series','OPEN':'ETF_Open','HIGH':'ETF_High','LOW':'ETF_Low',
 'PREV. CLOSE':'ETF_Prev_Close','LTP':'ETF_Last','CLOSE':'ETF_Close','VWAP':'ETF_Average_Price',
 'VOLUME':'ETF_Volume','VALUE':'ETF_Turnover_INR','NO. OF  TRADES':'ETF_Trades'})
m['Date']=pd.to_datetime(m.Date,format='%d-%b-%Y')
for c in ['ETF_Open','ETF_High','ETF_Low','ETF_Prev_Close','ETF_Last','ETF_Close','ETF_Average_Price','ETF_Volume','ETF_Turnover_INR','ETF_Trades']:
    m[c]=pd.to_numeric(m[c].astype(str).str.replace(',','',regex=False),errors='raise')
m=m.sort_values('Date').reset_index(drop=True)
assert len(m)==1456 and not m.Date.duplicated().any() and set(m.Series)=={'EQ'}
m.insert(1,'ETF_Symbol','BANKBEES')
m['ETF_Intraday_Range_Pct']=(m.ETF_High-m.ETF_Low)/m.ETF_Close*100
m.to_csv(DATA/'BANKBEES_EQ_Market_Data_2021_to_2026_Clean.csv',index=False,date_format='%Y-%m-%d')

iparts=[]
for p in sorted((RAW/'nifty_bank').glob('NIFTY BANK_*.csv')):
    x=pd.read_csv(p); x.columns=x.columns.str.strip(); x['Source_File']=p.name; iparts.append(x)
if len(iparts)!=6: raise FileNotFoundError('Expected six NIFTY BANK files')
idx=pd.concat(iparts,ignore_index=True); idx['Date']=pd.to_datetime(idx.Date,format='%d %b %Y')
idx=idx.sort_values('Date').reset_index(drop=True)
assert len(idx)==1456 and not idx.Date.duplicated().any() and set(idx['Index Name'])=={'NIFTY BANK'}
idx=idx.rename(columns={'Open':'NIFTY_BANK_Open','High':'NIFTY_BANK_High','Low':'NIFTY_BANK_Low','Close':'NIFTY_BANK_Close'})
idx.to_csv(DATA/'NIFTY_BANK_Historical_2021_to_2026_Clean.csv',index=False,date_format='%Y-%m-%d')

# Exact rows extracted from the official AMFI text exports; source_audit.json
# records SHA-256 for every supplied report.
nav=pd.read_csv(RAW/'bankbees_nav'/'BANKBEES_NAV_140087_Combined_Raw.csv')
nav.columns=nav.columns.str.strip()
nav['Date']=pd.to_datetime(nav['Date'],dayfirst=True)
nav['NAV']=pd.to_numeric(nav['NAV'],errors='raise')
assert set(nav['Scheme_Code'].astype(str))=={'140087'}
assert set(nav['NAV_Name'])=={'Nippon India ETF Nifty Bank BeES'}
isin_col='ISIN_Growth'
assert set(nav[isin_col])=={'INF204KB15I9'}
nav=nav.sort_values('Date').drop_duplicates('Date')
assert len(nav)==1451 and nav.Date.min()==pd.Timestamp('2021-01-01') and nav.Date.max()==pd.Timestamp('2026-11-16')
nav_out=nav[['Date','Scheme_Code','NAV_Name',isin_col,'NAV']].rename(columns={'Scheme_Code':'Scheme Code','NAV_Name':'NAV Name',isin_col:'ISIN'})
nav_out.to_csv(DATA/'BANKBEES_NAV_AMFI_official_2021_to_2026.csv',index=False,date_format='%Y-%m-%d')

vix=pd.read_csv(DATA/'INDIA_VIX_Historical_2021_to_2026_Clean.csv',parse_dates=['Date'])
vix=vix.rename(columns={'Close':'INDIA_VIX_Close','% Change':'INDIA_VIX_Pct_Change','Data Quality Flag':'VIX_Quality_Flag'})
master=m.merge(nav_out[['Date','NAV']],on='Date',how='left',validate='one_to_one')
master=master.merge(idx[['Date','NIFTY_BANK_Open','NIFTY_BANK_High','NIFTY_BANK_Low','NIFTY_BANK_Close']],on='Date',how='left',validate='one_to_one')
master=master.merge(vix[['Date','INDIA_VIX_Close','INDIA_VIX_Pct_Change','VIX_Quality_Flag']],on='Date',how='left',validate='one_to_one')
master['Price_NAV_Dislocation_Pct']=(master.ETF_Close-master.NAV)/master.NAV*100
master['Abs_Dislocation_Pct']=master.Price_NAV_Dislocation_Pct.abs()
master['Complete_Case']=(master.NAV.notna()&master.NIFTY_BANK_Close.notna()&master.INDIA_VIX_Close.notna()&master.VIX_Quality_Flag.eq('OK')).astype(int)
master['Next_Market_Date']=master.Date.shift(-1); master['Next_Complete_Case']=master.Complete_Case.shift(-1)
master['Next_Abs_Dislocation_Pct']=master.Abs_Dislocation_Pct.shift(-1)
master['Next_Signed_Dislocation_Pct']=master.Price_NAV_Dislocation_Pct.shift(-1)
master.to_csv(DATA/'BANKBEES_Master_Merged_2021_to_2026.csv',index=False,date_format='%Y-%m-%d')

x=master[master.Complete_Case.eq(1)].copy().reset_index(drop=True)
x['Prediction_Date']=x.Date; x['Target_Date']=x.Next_Market_Date
x['X_Dislocation_Pct_t']=x.Price_NAV_Dislocation_Pct
x['X_Abs_Dislocation_Pct_t']=x.Abs_Dislocation_Pct
x['Rolling_Threshold_95Pct']=x.Abs_Dislocation_Pct.rolling(252,min_periods=252).quantile(.95)
x['Threshold_Observation_Count']=x.Abs_Dislocation_Pct.rolling(252,min_periods=1).count().astype(int)
x['Threshold_Window_Start_Date']=x.Prediction_Date.shift(251)
x['X_Current_Abs_Gap_to_Threshold_Ratio']=x.X_Abs_Dislocation_Pct_t/x.Rolling_Threshold_95Pct
x['Target_Abs_Dislocation_Pct']=x.Next_Abs_Dislocation_Pct
x['Target_Signed_Dislocation_Pct']=x.Next_Signed_Dislocation_Pct
x['Y_Abnormal_Dislocation_95Q']=(x.Target_Abs_Dislocation_Pct>x.Rolling_Threshold_95Pct).astype('Int64')
x['Previous_Event_Persistence']=(x.X_Abs_Dislocation_Pct_t>x.Rolling_Threshold_95Pct).astype(int)
eligible=x.Rolling_Threshold_95Pct.notna()&x.Next_Complete_Case.eq(1)&x.Target_Abs_Dislocation_Pct.notna()
x=x[eligible].copy()
x['Prediction_Timestamp_Rule']='After date-t official AMFI NAV publication; all date-t market data known'
x['Forecast_Horizon_Trading_Days']=1
cols=['Prediction_Date','Target_Date','Prediction_Timestamp_Rule','Forecast_Horizon_Trading_Days',
 'Threshold_Window_Start_Date','Threshold_Observation_Count','Rolling_Threshold_95Pct','X_Dislocation_Pct_t',
 'X_Abs_Dislocation_Pct_t','X_Current_Abs_Gap_to_Threshold_Ratio','Previous_Event_Persistence',
 'Target_Signed_Dislocation_Pct','Target_Abs_Dislocation_Pct','Y_Abnormal_Dislocation_95Q']
x[cols].to_csv(DATA/'BANKBEES_Rule_Validation_Dataset_2021_to_2026.csv',index=False,date_format='%Y-%m-%d')

audit={'status':'PASS','market_rows':len(m),'index_rows':len(idx),'nav_rows':len(nav),'same_date_nav_missing':int(master.NAV.isna().sum()),
 'complete_cases':int(master.Complete_Case.sum()),'rule_dataset_rows':len(x),'events':int(x.Y_Abnormal_Dislocation_95Q.sum()),
 'scheme_code':140087,'isin':'INF204KB15I9','delivery_fields_available':False,
 'scope':'Prespecified external validation of explainable gap rule; classifier feature set unchanged'}
(OUT/'BANKBEES_Data_Preparation_Audit.json').write_text(json.dumps(audit,indent=2)+'\n')
print(json.dumps(audit,indent=2))
