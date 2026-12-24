import json,os,glob,pickle
from paths import need,out
F=sorted(glob.glob(need('days',made_by='python3 scripts/pull.py')+'/*.json'));dates=[os.path.basename(f)[:10] for f in F]
adj={};to={};last={};raw={}
for i,f in enumerate(F):
    d=json.load(open(f))
    for s,(pc,o,h,l,c,tv) in d.items():
        if pc<=0 or c<=0: continue
        if s not in adj: adj[s]=[None]*len(F);to[s]=[0.0]*len(F);raw[s]=[None]*len(F);a=c
        else:
            prev=last.get(s)
            a=(prev*c/pc) if prev else c
            # guard: if gap in trading (stock suspended), prevclose still adjusted
        adj[s][i]=a;to[s][i]=tv;raw[s][i]=c;last[s]=a
pickle.dump((dates,adj,to,raw),open(out('panel.pkl'),'wb'))
print(len(dates),len(adj))
# sanity: PRICOLLTD and ACE
for s in ('PRICOLLTD','ACE','RELIANCE'):
    if s in adj:
        v=[(dates[i],round(x,1)) for i,x in enumerate(adj[s]) if x]; print(s,v[0],v[-1],'x%.1f'%(v[-1][1]/v[0][1]))
