import pandas as pd,numpy as np
import workdir
px=pd.read_pickle('px.pkl'); T=pd.read_pickle('trades3.pkl')
G={s:px[px.symbol==s].sort_values('date').reset_index(drop=True) for s in T.sym.unique()}
def sim(r,trail,targets):
    g=G[r.sym]; c=g.adj_close.values;o=g.aopen.values;h=g.ahigh.values;n=len(g)
    e=int(r.ent);E=r.epx;R=r.rim;pk=E;left=1.0;got=0.0;ti=0
    share=1.0/(len(targets)+1)
    for j in range(e,n):
        while ti<len(targets) and h[j]>=E*targets[ti]: got+=share*targets[ti]; left-=share; ti+=1
        pk=max(pk,c[j])
        if j>e and (c[j]<R*0.93 or c[j]<pk*(1-trail)):
            x=o[j+1] if j+1<n else c[j]; return got+left*x/E-1
    return got+left*c[-1]/E-1
for tr in [.25,.30,.40]:
  for tg in [[2,3,5,10],[2,3],[1.5,2,3]]:
    ret=np.array([sim(r,tr,tg) for r in T.itertuples()])
    print(f"trail {tr:.0%} sell equal parts at {tg}x: win {(ret>0).mean():.0%} avg {ret.mean():+.1%} median {np.median(ret):+.1%} total on 1L each {ret.sum():.1f}L")
w=T.nsmallest(3,'t30')[['sym','edate','t30']]; print(w)
