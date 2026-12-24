import pandas as pd,numpy as np
import workdir
px=pd.read_pickle('px.pkl'); br=pd.read_pickle('breakouts.pkl')
nb=px[px.symbol=='NIFTYBEES'].set_index('date').adj_close.sort_index(); nb.index=pd.to_datetime(nb.index)
G={s:g.sort_values('date').reset_index(drop=True) for s,g in px.groupby('symbol')}
res=[]
for r in br.itertuples():
    g=G[r.sym]; c=g.adj_close.values;o=g.aopen.values;d=g.date.values;n=len(g); e=r.bi+1
    if e+250>=n: continue
    E=o[e]; R=r.rim
    for j in range(e,e+250):
        if c[j]<R*0.93: x=o[j+1]/E-1; break
    else: x=c[e+249]/E-1
    res.append((d[e],x,nb.asof(pd.Timestamp(d[j]))/nb.asof(pd.Timestamp(d[e]))-1))
B=pd.DataFrame(res,columns=['d','r','n'])
print('breakout-day entry, same stop, hold250: n',len(B),'win',(B.r>0).mean().round(2),'avg',B.r.mean().round(3),'med',B.r.median().round(3),'nifty',B.n.mean().round(3))
