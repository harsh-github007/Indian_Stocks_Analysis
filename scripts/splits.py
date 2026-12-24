"""Correct the daily NSE prices for events that the exchange files leave unadjusted.

correct()   Splits and bonus issues. The file's previous close ignores them, so the
            adj_close column in dataset/ shows a 1-for-10 split as a 90% loss.
            data/splits_bonuses.csv holds the ratio from each NSE notice.
complete()  Weekend sessions that the download skipped, and demergers, rights issues
            and special dividends. See data/weekend_sessions.csv and data/other_events.csv.
join()      Renamed shares.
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


def correct(rows, events, log):
    """Yield each priced daily row with its split-corrected close. Rows must be in date order."""
    closes, multiple = {}, {}
    for r in rows:
        if not r['adj_close']:
            continue
        s, close = r['symbol'], float(r['close'])
        # A share can miss its ex-date, so the ratio waits for the next trade.
        due = events.get(s, [])
        factors = [due.pop(0)[1] for _ in range(sum(d <= r['date'] for d, _ in due))]
        if factors and s in closes:
            f, status = choose(factors, closes[s], float(r['prev_close']), float(r['open']) or close)
            multiple[s] = multiple.get(s, 1.0) * f
            log.append((r['date'], s, f, status, closes[s], float(r['open'])))
        closes[s] = close
        yield r, float(r['adj_close']) * multiple.get(s, 1.0)


def weekend_sessions():
    """Weekend sessions that dataset/ does not contain, by the date of the next session."""
    with open(paths.DATA / 'weekend_sessions.csv') as source:
        return {r['next_session']: r['date'] for r in csv.DictReader(source)}


def other_events():
    """Ex-dates of demergers, rights issues and special dividends."""
    with open(paths.DATA / 'other_events.csv') as source:
        return {(r['symbol'], r['ex_date']) for r in csv.DictReader(source)}


def complete(rows, weekends, others):
    """Yield (date, symbol, corrected close, close, turnover) from the output of correct().

    A skipped session closed at the previous close that NSE printed on the next session.
    Its turnover is unknown, so the value of the day before is repeated.

    On an ex-date in others, the return starts from the opening price. The fall from the
    previous close to the open is the value that left the share, not a loss.
    """
    last, level, today, previous = {}, {}, '', ''
    for r, adjusted in rows:
        s, d, close, turnover = r['symbol'], r['date'], float(r['close']), float(r['turnover_rs'])
        prev_close = float(r['prev_close'])
        if d != today:
            previous, today = today, d
        scale = level.get(s, 1.0)
        skipped = weekends.get(d, '')
        if previous < skipped and prev_close > 0 and s in last and last[s][0] == previous:
            _, old_close, old_adjusted, old_turnover = last[s]
            move = prev_close / old_close
            yield skipped, s, old_adjusted * scale * move, prev_close, old_turnover
            scale *= move
        if (s, d) in others:
            scale *= prev_close / float(r['open'])
        level[s] = scale
        last[s] = d, close, adjusted, turnover
        yield d, s, adjusted * scale, close, turnover


def join(end):
    """Final symbol and price scale for every symbol, given each symbol's last corrected close."""
    name, scale = {s: s for s in end}, dict.fromkeys(end, 1.0)
    with open(paths.find('renames.csv')) as source:
        links = sorted(csv.DictReader(source), key=lambda r: r['last_date'], reverse=True)
    for r in links:   # latest first, so a chain of renames resolves to the final symbol
        old, new = r['old_symbol'], r['new_symbol']
        if old in end and new in end:
            name[old] = name[new]
            # The new series starts at its raw close, so its previous close sets the level.
            scale[old] = scale[new] * float(r['join_close']) / end[old]
    return name, scale
