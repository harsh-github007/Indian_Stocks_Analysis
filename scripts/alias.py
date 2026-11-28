import json,os,csv
SI=json.load(open('/tmp/claude-0/swing/nselist/sym2isin.json'));IS=json.load(open('/tmp/claude-0/swing/nselist/isin2sym.json'))
for r in csv.DictReader(open('/tmp/claude-0/swing/nselist/EQUITY_L.csv')): IS[r[' ISIN NUMBER'].strip()]=r['SYMBOL']
univ=open('/tmp/claude-0/swing/univ.txt').read().split()
etf=set();alias={};need=set()
def has(s):
    f='/tmp/claude-0/swing/fund/%s.json'%s
    return os.path.exists(f) and bool(json.load(open(f)))
for s in univ:
    isins=SI.get(s,[])
    if isins and all(i.startswith('INF') for i in isins): etf.add(s);continue
    if has(s): continue
    for i in isins:
        c=IS.get(i)
        if c and c!=s:
            alias[s]=c
            if not os.path.exists('/tmp/claude-0/swing/fund/%s.json'%c): need.add(c)
json.dump({'etf':sorted(etf),'alias':alias},open('/tmp/claude-0/swing/alias.json','w'))
open('/tmp/claude-0/swing/need.txt','w').write('\n'.join(sorted(need)))
nod=[s for s in univ if s not in etf and not has(s) and s not in alias]
print('etf',len(etf),'alias',len(alias),'need fetch',len(need),'still no data',len(nod),nod[:30])
print(list(alias.items())[:15])
