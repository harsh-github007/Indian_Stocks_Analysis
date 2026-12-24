"""Rebuild the NSE price arrays from the committed daily files.

Replaces pull.py, build.py and prep.py when the raw exchange downloads are absent.
Run: python3 scripts/from_dataset.py
Use every option for the results in results/. Without them, the output matches
results/original/ (see splits.py for the corrections):
  --fix-splits      apply official split and bonus ratios
  --join-renames    give a renamed share one history under its latest symbol
  --add-weekends    restore the weekend sessions that the download skipped
  --fix-demergers   adjust for demergers, rights issues and special dividends
"""
import csv
import gzip
import sys
from collections import Counter

import numpy as np

import splits
from paths import ARR, DATASET, out


OPTIONS = {'--fix-splits', '--join-renames', '--add-weekends', '--fix-demergers'}
unknown = set(sys.argv[1:]) - OPTIONS
if unknown:
    raise SystemExit(f'Unknown option: {" ".join(sorted(unknown))}')


def daily():
    for path in sorted((DATASET / 'nse_daily').glob('*.csv.gz')):
        with gzip.open(path, 'rt') as source:
            for r in csv.DictReader(source):
                seen.add(r['date'])
                yield r


seen, log = set(), []
events = splits.load() if '--fix-splits' in sys.argv else {}
weekends = splits.weekend_sessions() if '--add-weekends' in sys.argv else {}
others = splits.other_events() if '--fix-demergers' in sys.argv else set()
rows = list(splits.complete(splits.correct(daily(), events, log), weekends, others))
dates = sorted(seen | {r[0] for r in rows})
day = {d: t for t, d in enumerate(dates)}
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
for d, s, adjusted, close, turnover in rows:
    t, j = day[d], column[s]
    P[t, j], R[t, j], V[t, j] = adjusted * scale[s], close, turnover
np.savez(out(*ARR), P=P, R=R, V=V, dates=np.array(dates), S=np.array(S))
print(P.shape, dates[0], dates[-1])
if events:
    with open(out('splits_log.csv'), 'w', newline='') as target:
        w = csv.writer(target)
        w.writerow(['date', 'symbol', 'multiplier', 'status', 'last_close', 'open'])
        w.writerows(log)
    print('split and bonus events:', dict(Counter(r[3] for r in log)))
if weekends:
    print('weekend sessions restored:', len(set(weekends.values()) - seen))
if others:
    print('demergers, rights issues and special dividends:', len(others & {(s, d) for d, s, *_ in rows}))
