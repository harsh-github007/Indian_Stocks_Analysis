import json,os,csv
from paths import find,fund_dir,out
FUND=fund_dir()
SI=json.load(open(find('sym2isin.json')));IS=json.load(open(find('isin2sym.json')))
for r in csv.DictReader(open(find('EQUITY_L.csv'))): IS[r[' ISIN NUMBER'].strip()]=r['SYMBOL']
univ=open(find('univ.txt')).read().split()
etf=set();alias={};need=set()
def has(s):
    f=FUND+'/%s.json'%s
    return os.path.exists(f) and bool(json.load(open(f)))
for s in univ:
    isins=SI.get(s,[])
    if isins and all(i.startswith('INF') for i in isins): etf.add(s);continue
    if has(s): continue
    for i in isins:
        c=IS.get(i)
        if c and c!=s:
            alias[s]=c
            if not os.path.exists(FUND+'/%s.json'%c): need.add(c)
json.dump({'etf':sorted(etf),'alias':alias},open(out('alias.json'),'w'))
open(out('need.txt'),'w').write('\n'.join(sorted(need)))
nod=[s for s in univ if s not in etf and not has(s) and s not in alias]
print('etf',len(etf),'alias',len(alias),'need fetch',len(need),'still no data',len(nod),nod[:30])
print(list(alias.items())[:15])
