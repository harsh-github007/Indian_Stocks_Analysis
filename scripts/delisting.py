"""How much do vanished shares matter to the momentum result?

The published backtest values a share that stops trading at its last price. This
script lists those holdings, then applies a loss to every one of them.
Run it once on the default arrays and once on the --join-renames arrays.
Run: python3 scripts/delisting.py   (writes work/delisting.json)
"""
import json

from buf import run3, ALL
from bt4 import *

base = run3(ALL, keep=40)
gone = []
for d, _, hold in base['rets']:
    t = D.index(d)
    x = min(ME[ME.index(t) + 1] + 1, T - 1)
    for j in hold:
        if np.isnan(P[x:, j]).all():
            traded = np.where(~np.isnan(P[:x, j]))[0][-1]
            gone.append(dict(signal=str(d), symbol=str(S[j]), last_trade=str(D[traded]),
                             return_to_last_trade=round(float(Pf[x, j] / Pf[t + 1, j] - 1), 4)))
cases = {}
for h in (0, 0.2, 0.5, 1):
    r = run3(ALL, keep=40, haircut=h)
    cases[f'{h:.0%}'] = dict(cagr=round(float(r['cagr']), 4), worst_fall=round(float(r['dd']), 4))
result = dict(positions=sum(len(h) for _, _, h in base['rets']), months=len(base['rets']), vanished=gone, haircut=cases)
with open(paths.out('delisting.json'), 'w') as target:
    json.dump(result, target, indent=1)
print(result['positions'], 'monthly positions,', len(gone), 'vanished')
for g in gone:
    print('  %(signal)s %(symbol)-12s last trade %(last_trade)s  %(return_to_last_trade)+.1f' % {**g, 'return_to_last_trade': 100 * g['return_to_last_trade']})
for h, c in cases.items():
    print('loss on vanished shares %4s: CAGR %.2f%%, worst fall %.1f%%' % (h, 100 * c['cagr'], 100 * c['worst_fall']))
