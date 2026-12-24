"""Build static research files from the historical snapshot."""
import csv
import gzip
import json
import sys
from pathlib import Path
from shutil import copyfile

root = Path(__file__).resolve().parent
sys.path.append(str(root / 'scripts'))
import splits  # noqa: E402
for name in ('curves.json', 'shortlist.json'):
    copyfile(root / 'results' / name, root / 'dashboard' / name)

# Use observed prices only. An absent close must never become a zero return.

snapshot = json.loads((root / 'results/shortlist.json').read_text())
dates, series = set(), {}


def daily():
    for year in (2025, 2026):
        with gzip.open(root / f'dataset/nse_daily/{year}.csv.gz', 'rt') as source:
            for row in csv.DictReader(source):
                if row['date'] <= snapshot['date']:
                    dates.add(row['date'])
                    yield row


# Apply the corrections of scripts/from_dataset.py, then join each share to its earlier symbols.
rows = splits.correct(daily(), splits.load(), [])
for date, symbol, close, *_ in splits.complete(rows, splits.weekend_sessions(), splits.other_events()):
    dates.add(date)
    if close > 0:
        series.setdefault(symbol, {})[date] = close
name, scale = splits.join({s: list(v.values())[-1] for s, v in series.items()})
prices = {r['sym']: {} for r in snapshot['list']}
for symbol, values in series.items():
    if name[symbol] in prices:
        prices[name[symbol]].update({d: round(v * scale[symbol], 4) for d, v in values.items()})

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
