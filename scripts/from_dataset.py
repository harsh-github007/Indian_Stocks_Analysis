"""Rebuild the NSE price arrays from the committed daily files.

Replaces pull.py, build.py and prep.py when the raw exchange downloads are absent.
Run: python3 scripts/from_dataset.py
Options, both off by default so that the published results can be reproduced:
  --fix-splits     apply official split and bonus ratios (see splits.py)
  --join-renames   give a renamed share one history under its latest symbol
"""
import csv
import gzip
import sys
from collections import Counter

import numpy as np

import splits
from paths import ARR, DATASET, find, out

rows, dates, symbols = [], [], set()
events = splits.load() if '--fix-splits' in sys.argv else {}
closes, multiple, log = {}, {}, []
for path in sorted((DATASET / 'nse_daily').glob('*.csv.gz')):
    with gzip.open(path, 'rt') as source:
        for r in csv.DictReader(source):
            if not dates or r['date'] != dates[-1]:
                dates.append(r['date'])
            if r['adj_close']:
                s, close = r['symbol'], float(r['close'])
                symbols.add(s)
                # A share can miss its ex-date, so the ratio waits for the next trade.
                due = events.get(s, [])
                factors = [due.pop(0)[1] for _ in range(sum(d <= r['date'] for d, _ in due))]
                if factors and s in closes:
                    f, status = splits.choose(factors, closes[s], float(r['prev_close']), float(r['open']) or close)
                    multiple[s] = multiple.get(s, 1.0) * f
                    log.append((r['date'], s, f, status, closes[s], float(r['open'])))
                closes[s] = close
                rows.append((len(dates) - 1, s, float(r['adj_close']) * multiple.get(s, 1.0),
                             close, float(r['turnover_rs'])))
assert dates == sorted(set(dates))
name, scale = {s: s for s in symbols}, dict.fromkeys(symbols, 1.0)
if '--join-renames' in sys.argv:
    end = {s: adjusted for _, s, adjusted, _, _ in rows}
    with open(find('renames.csv')) as source:
        links = sorted(csv.DictReader(source), key=lambda r: r['last_date'], reverse=True)
    for r in links:   # latest first, so a chain of renames resolves to the final symbol
        old, new = r['old_symbol'], r['new_symbol']
        name[old] = name[new]
        # The new series starts at its raw close, so its previous close sets the level.
        scale[old] = scale[new] * float(r['join_close']) / end[old]
S = sorted(set(name.values()))
column = {s: S.index(name[s]) for s in symbols}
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
