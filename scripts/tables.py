"""Strategy comparison and calendar-year tables.

The BSE row is copied from results/original/tests.json because BSE prices have no
split correction. Run: python3 scripts/tables.py   (after export.py)
"""
import json

from bt import nifty
from buf import run3, ALL, FUND, G, L, NP
from bt4 import *

PERIODS = (('2016', '2027'), ('2016', '2021'), ('2021', '2027'))
growth = lambda f: G(f, 'sg1', 0.15) & NP(f) & L(f, 'de', 1.5)
RUNS = [
    lambda **k: run3(ALL, keep=40, **k),
    lambda **k: run3(ALL, keep=20, **k),
    lambda **k: run3(growth, keep=40, minto=1e7, **k),
    lambda **k: run2(score=mom, mask=FUND, minto=5e7, **k),
    None,
    lambda **k: run2(score=lambda f: np.ones(N), mask=ALL, minto=5e7, top=5000, regime=False, cost=0, **k),
]
rows = json.load(open(paths.RESULTS / 'original' / 'tests.json'))
for row, run in zip(rows, RUNS + [None]):
    if run:
        r = [run(start=a, end=b) for a, b in PERIODS]
        row['worst_fall'] = round(float(r[0]['dd']), 2)
        for key, x in zip(('cagr_2016_26', 'cagr_2016_20', 'cagr_2021_26'), r):
            row[key] = round(float(x['cagr']), 3)
    row['split_corrected'] = None if 'Nifty' in row['strategy'] else 'BSE' not in row['strategy']
with open(paths.out('tests.json'), 'w') as target:
    json.dump(rows, target, ensure_ascii=False, indent=1)
years = json.load(open(paths.need('curves.json', made_by='python3 scripts/export.py')))['years']
with open(paths.out('years.json'), 'w') as target:
    json.dump([dict(year=y, momentum=v[0], momentum_growth=v[1], nifty=v[2]) for y, v in years.items()], target, indent=1)
for r in rows:
    print(r)
