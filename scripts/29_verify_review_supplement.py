#!/usr/bin/env python3
"""Verify saved candidate/queue decisions and SBI tuning sensitivity.
Usage: python 29_verify_review_supplement.py /path/to/repository
This checks saved output consistency; it does not train models or reconstruct
historical source availability.
"""
import csv
from collections import defaultdict
from pathlib import Path
import sys

root = Path(sys.argv[1]) / 'outputs'
def read(name):
    with (root / name).open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

panel = read('Multi_ETF_Online_Candidate_Panel.csv')
queue = read('Multi_ETF_One_Review_Per_Day_Queue.csv')
by_date = defaultdict(list)
for row in panel:
    score, cutoff = float(row['Score']), float(row['Online_Cutoff'])
    candidate = int(row['Candidate'])
    assert candidate == int(score > cutoff)
    if candidate:
        assert cutoff > 0
        assert abs(float(row['Priority_Score']) - score / cutoff) < 1e-9
        by_date[row['Prediction_Date']].append(row)
selected = [min(rows, key=lambda x:(-float(x['Priority_Score']), x['ETF'])) for rows in by_date.values()]
actual = {(r['Prediction_Date'], r['ETF']) for r in queue}
expected = {(r['Prediction_Date'], r['ETF']) for r in selected}
assert len(queue) == len(actual) == len(expected) and actual == expected
counts = (len(panel), sum(map(len, by_date.values())), len(by_date), sum(len(rows)==2 for rows in by_date.values()), sum(int(r['Y_Abnormal_Dislocation_95Q']) for r in panel), sum(int(r['Y_Abnormal_Dislocation_95Q']) for r in selected))
assert counts == (1404,210,142,68,127,31), counts
print('PASS: candidate flags, queue selections and counts', counts)

scores = defaultdict(list)
for row in read('SBINIFTY50_Walk_Forward_Tuning.csv'):
    scores[(row['Fold'], row['Model'])].append(float(row['Validation_PR_AUC']))
expected_near = [(1,1,3),(1,13,2),(1,4,4)]
for i, expected in enumerate(expected_near,1):
    found=[]
    for name in ['Logistic Regression','Decision Tree','Random Forest']:
        group=scores[f'Fold {i}',name]; best=max(group)
        near=sum(best-v <= 0.01+1e-13 for v in group)
        ties=sum(abs(best-v)<1e-12 for v in group)
        found.append(near)
        print(f'Fold {i}, {name}: {near}/{len(group)} near-best; {ties} tied')
    assert tuple(found)==expected, (i,found,expected)
print('PASS: SBI tuning-grid sensitivity')
