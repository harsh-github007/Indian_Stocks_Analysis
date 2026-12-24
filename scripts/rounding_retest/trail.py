import pandas as pd,numpy as np
import workdir
px=pd.read_pickle('px.pkl'); T=pd.read_pickle('trades2.pkl')
nb=px[px.symbol=='NIFTYBEES'].set_index('date').adj_close.sort_index(); nb.index=pd.to_datetime(nb.index)
G={s:g.sort_values('date').reset_index(drop=True) for s in T.sym.unique() for g in [px[px.symbol==s]]}
def sim(r,trail,step=False):
    g=G[r.sym]; c=g.adj_close.values;o=g.aopen.values;h=g.ahigh.values;d=g.date.values;n=len(g)
    e=int(r.ent);E=r.epx;R=r.rim;pk=E;mx=E
    for j in range(e,n):
        pk=max(pk,c[j]); mx=max(mx,h[j])
        tr=trail
        if step:  # tighten nothing early; lock gains in steps
            m=pk/E
            stop=R*0.93
            if m>=1.5: stop=max(stop,E*1.0)
            if m>=2: stop=max(stop,pk*(1-trail))
            hit=c[j]<stop
        else:
            hit=c[j]<R*0.93 or (c[j]<pk*(1-trail))
        if hit and j>e:
            x=o[j+1] if j+1<n else c[j]; return x/E-1,j-e,d[min(j+1,n-1)],mx/E,False
    return c[-1]/E-1,n-1-e,d[-1],mx/E,True
rows=[]
for lab,tr,st in [('trail 15%',.15,0),('trail 20%',.20,0),('trail 25%',.25,0),('trail 30%',.30,0),('trail 40%',.40,0),('step: stop to cost at +50%, trail 30% after 2x',.30,1)]:
    o=[sim(r,tr,st) for r in T.itertuples()]
    ret=np.array([x[0] for x in o]); days=np.array([x[1] for x in o]); ed=[x[2] for x in o]; op=np.array([x[4] for x in o])
    nf=np.array([nb.asof(pd.Timestamp(b))/nb.asof(pd.Timestamp(a))-1 for a,b in zip(T.edate,ed)])
    mult=ret+1
    rows.append(dict(rule=lab,trades=len(ret),still_open=op.sum(),win=(ret>0).mean(),avg=ret.mean(),median=np.median(ret),avg_days=days.mean(),
      nifty_same=nf.mean(),**{f'>={k}x':(mult>=k).sum() for k in [2,3,5,10]},profit_1L_each_lakh=ret.sum(),worst=ret.min()))
    if lab=='trail 30%': T['t30']=ret; T['t30d']=days; T['t30mx']=[x[3] for x in o]
R=pd.DataFrame(rows); pd.set_option('display.width',250); print(R.round(3).to_string())
T['yr']=T.edate.str[:4]; print(T.groupby('yr').t30.agg(['size','mean','median',lambda x:(x>0).mean()]).round(3))
print(T.nlargest(12,'t30')[['sym','edate','t30','t30d']])
print('max-ever multiple reached (high/entry):',[(T.t30mx>=k).sum() for k in [2,3,5,10]])
T.to_pickle('trades3.pkl')
