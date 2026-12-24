"""Nifty 50 daily closes for the trend filter and the benchmark.

The index file is not in this repository. Supply it as work/nifty_daily.json or
point NIFTY_DAILY at it: a JSON list of [date, open, high, low, close, ...].
"""
import json
import os

import numpy as np

from paths import WORK

FILE = os.environ.get('NIFTY_DAILY', str(WORK / 'nifty_daily.json'))


def series():
    """Dates (YYYY-MM-DD) and closing levels, oldest first."""
    if not os.path.exists(FILE):
        raise SystemExit(f'Missing {FILE}\nSet NIFTY_DAILY to a Nifty 50 daily file. See scripts/README.md.')
    with open(FILE) as source:
        rows = sorted((r[0][:10], float(r[4])) for r in json.load(source))
    return [d for d, _ in rows], [c for _, c in rows]


def load(dates):
    """Closes aligned to the given dates, NaN where the file has no value."""
    known = dict(zip(*series()))
    return np.array([known.get(d, np.nan) for d in dates], dtype=float)
