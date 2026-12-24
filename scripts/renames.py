"""Find shares that kept trading under a new NSE symbol.

A pair qualifies only if the new symbol starts within two sessions of the old one's
last trade, its first previous close equals the old last close, and both symbols
share an ISIN or the same current symbol. Funds are excluded.
Run: python3 scripts/renames.py   (writes work/renames.csv, published as data/renames.csv)
"""
import csv
import gzip
import json
from collections import defaultdict

import paths

companies = {r['nse_symbol']: r for r in csv.DictReader(open(paths.DATASET / 'companies.csv'))}
isins = {s: set(v) for s, v in json.load(open(paths.find('sym2isin.json'))).items()}
dates, first, last = [], {}, {}
for path in sorted((paths.DATASET / 'nse_daily').glob('*.csv.gz')):
    with gzip.open(path, 'rt') as source:
        for r in csv.DictReader(source):
            if not dates or r['date'] != dates[-1]:
                dates.append(r['date'])
            if r['adj_close']:
                first.setdefault(r['symbol'], (len(dates) - 1, float(r['prev_close'])))
                last[r['symbol']] = (len(dates) - 1, float(r['close']))


def fund(symbol):
    return companies[symbol]['is_etf'] == '1' or any(i.startswith('INF') for i in isins.get(symbol, ()))


starts = defaultdict(list)
for s, (t, _) in first.items():
    starts[t].append(s)
pairs = []
for old, (t, close) in last.items():
    if fund(old):
        continue
    current = companies[old]['current_symbol']
    for new in starts[t + 1] + starts[t + 2]:
        linked = isins.get(old, set()) & isins.get(new, set()) or current == companies[new]['current_symbol']
        if linked and not fund(new) and abs(first[new][1] / close - 1) < 1e-4:
            pairs.append((old, dates[t], new, dates[first[new][0]], close))
assert len({p[0] for p in pairs}) == len({p[2] for p in pairs}) == len(pairs), 'ambiguous successor'
with open(paths.out('renames.csv'), 'w', newline='') as target:
    w = csv.writer(target)
    w.writerow(['old_symbol', 'last_date', 'new_symbol', 'first_date', 'join_close'])
    w.writerows(sorted(pairs, key=lambda p: (p[1], p[0])))
print(len(pairs), 'renames')
