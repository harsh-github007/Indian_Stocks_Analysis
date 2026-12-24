import json,glob,os,numpy as np
from paths import ARR,BSE,find,need,out
F=sorted(glob.glob(need('bse','days',made_by='python3 scripts/bsepull.py')+'/*.json'));dates=[os.path.basename(f)[:10] for f in F]
z=np.load(need(*ARR,made_by='python3 scripts/from_dataset.py'));ND=list(z['dates']);NS=list(z['S']);NR=z['R']
assert ND==dates
nidx={s:j for j,s in enumerate(NS)}
i2s=json.load(open(find('isin2sym.json')))
import csv
for r in csv.DictReader(open(find('EQUITY_L.csv'))): i2s[r[' ISIN NUMBER'].strip()]=r['SYMBOL']
days=[json.load(open(f)) for f in F]
c2i={};name={}
for d in days:
    for c,v in d.items():
        if v[0]: c2i[c]=v[0]
        name[c]=v[1]
codes=sorted(name);T=len(dates);n=len(codes);ci={c:j for j,c in enumerate(codes)}
P=np.full((T,n),np.nan,np.float32);R=P.copy();V=np.zeros((T,n),np.float32);ONLY=np.zeros((T,n),bool)
last={}
for t,d in enumerate(days):
    for c,v in d.items():
        _,_,_,pc,o,cl,tv=v
        if pc<=0 or cl<=0: continue
        j=ci[c];a=last[c]*cl/pc if c in last else cl
        P[t,j]=a;R[t,j]=cl;V[t,j]=tv;last[c]=a
        s=i2s.get(c2i.get(c,''))
        ONLY[t,j]=not (s in nidx and not np.isnan(NR[t,nidx[s]]))
np.savez(out(*BSE),P=P,R=R,V=V,ONLY=ONLY,codes=np.array(codes),names=np.array([name[c] for c in codes]),isin=np.array([c2i.get(c,'') for c in codes]))
print(n,'codes; BSE-only traded last day',int((ONLY[-1]&~np.isnan(P[-1])).sum()),'NSE-too',int((~ONLY[-1]&~np.isnan(P[-1])).sum()),'no isin',sum(1 for c in codes if c not in c2i))
for lim in (1e6,5e6,1e7):
    med=np.median(V[-60:],0);print('BSE-only with 60d median turnover >= Rs%.1fCr:'%(lim/1e7),int((ONLY[-1]&(med>=lim)).sum()))
