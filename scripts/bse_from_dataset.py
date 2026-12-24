"""Rebuild the BSE price arrays from the committed daily files.

Replaces bsepull.py and bsebuild.py when the raw exchange downloads are absent.
Run from_dataset.py first: both exchanges share its dates.
Run: python3 scripts/bse_from_dataset.py
"""
import csv
import gzip
from array import array

import numpy as np

from paths import ARR, BSE, DATASET, need, out

HEADER = ['date', 'bse_code', 'isin', 'name', 'group', 'prev_close', 'open', 'close',
          'turnover_rs', 'adj_close', 'bse_only']
dates = np.load(need(*ARR, made_by='python3 scripts/from_dataset.py'))['dates']
day = {d: t for t, d in enumerate(dates.tolist())}
number, name, isin = {}, {}, {}
T, C = array('i'), array('i')
adjusted, close, turnover, only = array('f'), array('f'), array('f'), array('b')
for path in sorted((DATASET / 'bse_daily').glob('*.csv.gz')):
    with gzip.open(path, 'rt', newline='') as source:
        rows = csv.reader(source)
        assert next(rows) == HEADER, path
        for d, code, i, label, _, _, _, c, v, a, o in rows:
            j = number.setdefault(code, len(number))
            name[code] = label
            if i:
                isin[code] = i
            if a:
                T.append(day[d])
                C.append(j)
                adjusted.append(float(a))
                close.append(float(c))
                turnover.append(float(v))
                only.append(o == '1')
codes = sorted(number)
column = np.empty(len(codes), np.intp)
column[[number[c] for c in codes]] = np.arange(len(codes))
at = np.frombuffer(T, np.intc), column[np.frombuffer(C, np.intc)]
P = np.full((len(dates), len(codes)), np.nan, np.float32)
R = P.copy()
V = np.zeros(P.shape, np.float32)
ONLY = np.zeros(P.shape, bool)
P[at], R[at], V[at], ONLY[at] = adjusted, close, turnover, only
np.savez(out(*BSE), P=P, R=R, V=V, ONLY=ONLY, codes=np.array(codes),
         names=np.array([name[c] for c in codes]), isin=np.array([isin.get(c, '') for c in codes]))
print(P.shape, dates[0], dates[-1], 'sessions without BSE prices', int(np.isnan(P).all(axis=1).sum()))
