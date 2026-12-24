"""Match official NSE splits and bonus issues to the daily price files.

The exchange file's previous close is not adjusted for these events, so the
published adj_close shows a 1-for-10 split as a 90% loss. data/splits_bonuses.csv
holds the ratio from each NSE corporate action notice.
"""
import csv
import json
from collections import defaultdict
from math import log, prod

import paths


def load():
    """Dated share multipliers for every symbol the share has used, oldest first."""
    isins = json.load(open(paths.find('sym2isin.json')))
    holders = defaultdict(set)
    for symbol, codes in isins.items():
        for code in codes:
            holders[code].add(symbol)
    older = defaultdict(set)
    for r in csv.DictReader(open(paths.find('renames.csv'))):
        older[r['new_symbol']].add(r['old_symbol'])
    events = defaultdict(list)
    for r in csv.DictReader(open(paths.DATA / 'splits_bonuses.csv')):
        names, queue = set(), [r['symbol'], *holders[r['isin']]]
        while queue:
            s = queue.pop()
            if s not in names:
                names.add(s)
                queue.extend(older[s])
        for s in names:
            events[s].append((r['ex_date'], float(r['share_factor'])))
    return {s: sorted(v) for s, v in events.items()}


def choose(factors, last_close, prev_close, open_):
    """Multiplier to apply, or 1 if the file already adjusted its previous close.

    A split and a bonus on one day can arrive as separate notices, so try each
    ratio and their product and keep the one closest to the opening price.
    """
    options = {*factors, prod(factors)}
    best = min(options, key=lambda f: abs(log(open_ * f / last_close)))
    if abs(log(prev_close * best / last_close)) < 0.016 or abs(log(prev_close / last_close)) > 0.025:
        return 1.0, 'already adjusted'
    if abs(log(open_ * best / last_close)) > log(1.35) and best > 1.35:
        return 1.0, 'price disagrees'
    return best, 'applied'
