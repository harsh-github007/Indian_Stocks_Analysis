"""Build static research files from the historical snapshot."""
import csv
import gzip
import json
from pathlib import Path
from shutil import copyfile

root = Path(__file__).resolve().parent
for name in ('curves.json', 'shortlist.json'):
    copyfile(root / 'results' / name, root / 'dashboard' / name)

# Use observed prices only. An absent close must never become a zero return.

snapshot = json.loads((root / 'results/shortlist.json').read_text())
prices = {r['sym']: {} for r in snapshot['list']}
dates = set()
for year in (2025, 2026):
    with gzip.open(root / f'dataset/nse_daily/{year}.csv.gz', 'rt') as source:
        rows = csv.reader(source)
        next(rows)
        for row in rows:
            date, symbol = row[:2]
            if date > snapshot['date']:
                continue
            dates.add(date)
            if symbol in prices and row[-1] and float(row[-1]) > 0:
                prices[symbol][date] = float(row[-1])

dates = sorted(dates)[-253:]
assert len(dates) == 253 and dates[-1] == snapshot['date']
records = {s: {'closes': [v.get(d) for d in dates], 'annual': [], 'owners': []}
           for s, v in prices.items()}
for filename, field, period, keys in [
    ('annual_results', 'annual', 'period', ['sales_cr', 'net_profit_cr', 'roce_pct', 'borrowings_cr']),
    ('shareholding_quarterly', 'owners', 'quarter', ['promoters_pct', 'fii_pct', 'dii_pct'])
]:
    with (root / f'dataset/{filename}.csv').open() as source:
        for r in csv.DictReader(source):
            if r['exchange'] != 'NSE' or r['id'] not in records:
                continue
            if (r.get('public_from_est') or r[period]) > snapshot['date']:
                continue
            records[r['id']][field].append([r[period]] + [float(r[k]) if r[k] else None for k in keys])
for record in records.values():
    for field in ('annual', 'owners'):
        record[field] = sorted(record[field], key=lambda x: x[0])[-5:]
(root / 'dashboard/research.json').write_text(json.dumps(
    {'dates': dates, 'records': records}, separators=(',', ':'), allow_nan=False) + '\n')
