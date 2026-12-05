"""Independent assertions for the committed BANKBEES/three-ETF extension."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'outputs'
def req(x,msg):
    if not x: raise AssertionError(msg)

a=json.loads((OUT/'BANKBEES_Data_Preparation_Audit.json').read_text())
req(a['status']=='PASS' and a['market_rows']==1456 and a['index_rows']==1456,'source audit')
req(a['nav_rows']==1451 and a['same_date_nav_missing']==8 and a['rule_dataset_rows']==1187,'BANKBEES counts')
m=pd.read_csv(OUT/'BANKBEES_Rule_Walk_Forward_Metrics.csv')
mean=m.groupby('Model').PR_AUC.mean()
req(np.isclose(mean['Current Gap Ratio'],0.22566708396749102),'BANKBEES gap-ratio AP')
req(np.isclose(mean['Historical Prevalence'],0.08288529440448698),'BANKBEES prevalence AP')
b=pd.read_csv(OUT/'BANKBEES_Paired_Block_Bootstrap.csv')
row=b[(b.Block_Length==5)&b.Comparison.eq('Gap ratio minus Prevalence')].iloc[0]
req(row.CI_Low>0 and row.Valid_Resamples==5000,'paired uncertainty')
q=json.loads((OUT/'three_etf_capacity_policy_results.json').read_text())['overall']
req(q['ETF_Date_Observations']==2108 and q['Candidate_ETF_Alerts']==314 and q['Distinct_Review_Dates']==198,'queue counts')
req(q['ETF_Events']==183 and q['Captured_ETF_Events']==37,'queue outcomes')
e=pd.read_csv(OUT/'Three_ETF_Continuous_Gap_Effects.csv').set_index('Scope').loc['Pooled three-ETF']
req(int(e.Observations)==2108 and int(e.Alerts)==314,'continuous counts')
req(np.isclose(e.Mean_Difference_bps,5.046252854281889) and e.CI_Low>0,'continuous effect')
dependency=json.loads((OUT/'Same_Benchmark_Dependency_Audit.json').read_text())
req(dependency['shared_test_dates']==702 and dependency['overlapping_events']==40,'same-benchmark overlap')
req(np.isclose(dependency['absolute_next_gap_pearson'],0.7995002557751352),'same-benchmark Pearson correlation')
req(np.isclose(dependency['absolute_next_gap_spearman'],0.641884499156066),'same-benchmark Spearman correlation')
text=' '.join(' '.join(page.get_text().split()) for page in __import__('fitz').open(ROOT/'paper'/'main.pdf')).replace('- ', '-')
for phrase in ['Leakage-Controlled Three-ETF Study','BANKBEES','2,108 held-out ETF dates','5.05 basis points']:
    req(phrase in text,f'paper missing {phrase}')
source=(ROOT/'paper'/'phase3_main.tex').read_text()
for phrase in ['A = alerted, N = non-alerted','+17.1 [9.9, 24.3]','1774024028162.pdf',
               'zero completed trading-day observations']:
    req(phrase in source,f'paper source missing {phrase}')
print(json.dumps({'status':'PASS','bankbees_mean_pr_auc':float(mean['Current Gap Ratio']),
 'three_etf_observations':2108,'three_etf_queue_reviews':198,'pooled_mean_difference_bps':float(e.Mean_Difference_bps)},indent=2))
