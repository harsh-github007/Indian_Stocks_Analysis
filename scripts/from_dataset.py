"""Rebuild the NSE price arrays from the committed daily files.

Replaces pull.py, build.py and prep.py when the raw exchange downloads are absent.
Run: python3 scripts/from_dataset.py
Use both options for the results in results/. Without them, the output matches
results/original/:
  --fix-splits     apply official split and bonus ratios (see splits.py)
  --join-renames   give a renamed share one history under its latest symbol
"""
import csv
import gzip
import sys
from collections import Counter

import numpy as np

import splits
from paths import ARR, DATASET, out



def daily():
    for path in sorted((DATASET / 'nse_daily').glob('*.csv.gz')):
        with gzip.open(path, 'rt') as source:
            for r in csv.DictReader(source):
                if not dates or r['date'] != dates[-1]:
                    dates.append(r['date'])
                yield r


dates, log = [], []
events = splits.load() if '--fix-splits' in sys.argv else {}
rows = [(len(dates) - 1, r['symbol'], adjusted, float(r['close']), float(r['turnover_rs']))
        for r, adjusted in splits.correct(daily(), events, log)]
assert dates == sorted(set(dates))
end = {s: adjusted for _, s, adjusted, _, _ in rows}
if '--join-renames' in sys.argv:
    name, scale = splits.join(end)
else:
    name, scale = {s: s for s in end}, dict.fromkeys(end, 1.0)
S = sorted(set(name.values()))
column = {s: S.index(name[s]) for s in end}
P = np.full((len(dates), len(S)), np.nan, np.float32)
R = P.copy()
V = np.zeros(P.shape, np.float32)
for t, s, adjusted, close, turnover in rows:
    j = column[s]
    P[t, j], R[t, j], V[t, j] = adjusted * scale[s], close, turnover
np.savez(out(*ARR), P=P, R=R, V=V, dates=np.array(dates), S=np.array(S))
print(P.shape, dates[0], dates[-1])
if events:
    with open(out('splits_log.csv'), 'w', newline='') as target:
        w = csv.writer(target)
        w.writerow(['date', 'symbol', 'multiplier', 'status', 'last_close', 'open'])
        w.writerows(log)
    print('split and bonus events:', dict(Counter(r[3] for r in log)))
