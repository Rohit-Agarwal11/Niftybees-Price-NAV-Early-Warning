#!/usr/bin/env python3
"""Supplemental SBI paired circular moving-block bootstrap on fixed predictions.
Usage: python 28_sbi_paired_bootstrap.py path/to/outputs/SBINIFTY50_Walk_Forward_Predictions.csv
Optional: --output SBI_Paired_Bootstrap_Results.csv
Pure Python, no additional dependencies. Reproduces the audit's deterministic
LCG resampling and tied-score average precision, without retuning classifiers.
"""
import argparse
import csv
import math
from pathlib import Path

NAMES = ('Current Gap Ratio', 'Logistic Regression', 'Decision Tree', 'Random Forest')
COLS = tuple(n.replace(' ', '_') + '_Score' for n in NAMES)

def load(path):
    folds = {f'Fold {i}': [] for i in (1, 2, 3)}
    with open(path, newline='', encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            folds[row['Fold']].append((row['Prediction_Date'], int(row['Y_Abnormal_Dislocation_95Q']), *(float(row[k]) for k in COLS)))
    out = [[r[1:] for r in sorted(folds[key], key=lambda r:r[0])] for key in folds]
    assert [len(f) for f in out] == [242, 246, 214], 'Unexpected fold sizes'
    assert [sum(r[0] for r in f) for f in out] == [23, 7, 32], 'Unexpected event counts'
    return out

def ap(rows, j):
    v = sorted(rows, key=lambda x: -x[j])
    total = sum(x[0] for x in v)
    if not total:
        return math.nan
    p = value = 0
    i = 0
    while i < len(v):
        k = i
        t = 0
        while k < len(v) and v[k][j] == v[i][j]:
            t += v[k][0]
            k += 1
        p += t
        value += (t / total) * (p / k)
        i = k
    return value

def quantile(values, p):
    a = sorted(values)
    i = (len(a) - 1) * p
    lo = math.floor(i)
    return a[lo] + (i - lo) * (a[math.ceil(i)] - a[lo])

def bootstrap(folds, L):
    seed = 42 + L
    def rng():
        nonlocal seed
        seed = (1664525 * seed + 1013904223) & 0xFFFFFFFF
        return seed / 4294967296
    def sample_fold(f):
        a = []
        while len(a) < len(f):
            st = int(rng() * len(f))
            for j in range(L):
                if len(a) == len(f):
                    break
                a.append(f[(st + j) % len(f)])
        return a
    vals = [[], [], [], []]
    attempts = 0
    while len(vals[0]) < 2000 and attempts < 10000:
        attempts += 1
        sample = [sample_fold(f) for f in folds]
        if any(not any(x[0] for x in f) for f in sample):
            continue
        m = [sum(ap(f, j) for f in sample) / 3 for j in range(1, 5)]
        vals[0].append(m[0])
        for j in range(1, 4):
            vals[j].append(m[0] - m[j])
    assert len(vals[0]) == 2000
    means = [sum(ap(f, j) for f in folds) / 3 for j in range(1, 5)]
    expected = [0.18901635963483207, 0.12846467888044266, 0.10577613740087537, 0.12808444873882865]
    assert all(abs(a-b)<1e-12 for a,b in zip(means,expected)), 'Unexpected test AP'
    for j, a in enumerate(vals):
        yield {'block_length':L,'comparison':'Gap ratio mean AP' if j==0 else 'Gap ratio minus '+NAMES[j], 'observed': means[0] if j==0 else means[0]-means[j], 'lower_95':quantile(a,.025),'upper_95':quantile(a,.975),'valid_resamples':len(a),'attempts':attempts}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('predictions', type=Path)
    parser.add_argument('--output', type=Path, default=Path('SBI_Paired_Bootstrap_Results.csv'))
    args = parser.parse_args()
    folds = load(args.predictions)
    result = [r for L in (5,10) for r in bootstrap(folds,L)]
    with args.output.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(result[0])); w.writeheader(); w.writerows(result)
    for row in result:
        print(row)

if __name__ == '__main__':
    main()
