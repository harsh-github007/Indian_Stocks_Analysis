import pandas as pd,numpy as np
px=pd.read_pickle('px.pkl'); br=pd.read_pickle('breakouts3.pkl'); dv=pd.read_pickle('deliv.pkl')
px=px.merge(dv,on=['date','symbol'],how='left')
import json; _n=json.load(open('/mnt/project-files/trading-journal/data/nifty_daily.json')); nb=pd.Series([x[4] for x in _n],index=pd.to_datetime([x[0][:10] for x in _n]))
G={s:px[px.symbol==s].sort_values('date').reset_index(drop=True) for s in br.sym.unique()}
def retest(g,t,R):
    c=g.adj_close.values;h=g.ahigh.values;l=g.alow.values;n=len(g);ranup=False;touch=None
    for i in range(t+1,min(n,t+61)):
        if c[i]<R*0.95: return 'failed',None
        if h[i]>=R*1.05: ranup=True
        if ranup and touch is None and l[i]<=R*1.03: touch=i
        if touch is not None and c[i]>h[i-1] and c[i]>=R*0.99 and i<=touch+10: return 'retest',i+1 if i+1<n else None
        if touch is not None and i>touch+10: return 'no_bounce',None
    return ('no_retest' if n>t+61 else 'pending'),None
def sim(g,e,R,trail):
    c=g.adj_close.values;o=g.aopen.values;n=len(g);E=o[e];pk=E;bad=False
    for j in range(e,n):
        if j>0 and c[j]/c[j-1]<0.6: bad=True
        pk=max(pk,c[j])
        if j>e and (c[j]<R*0.93 or c[j]<pk*(1-trail)):
            x=o[j+1] if j+1<n else c[j]; return x/E-1,j-e,g.date[min(j+1,n-1)],False,bad,pk/E
    return c[-1]/E-1,n-1-e,g.date.iloc[-1],True,bad,pk/E
rows=[]
for r in br.itertuples():
    g=G[r.sym]; t=r.bi; R=r.rim
    dq=g.dq.values; dm=dq[t]/np.nanmean(dq[max(0,t-50):t]) if np.nanmean(dq[max(0,t-50):t])>0 else np.nan
    st,re_e=retest(g,t,R)
    for entry,e in [('breakout',t+1 if t+1<len(g) else None),('retest',re_e)]:
        if e is None: continue
        for tr in [.25,.30,.40]:
            ret,days,xd,op,bad,mx=sim(g,e,R,tr)
            rows.append(dict(sym=r.sym,bdate=r.date,entry=entry,trail=tr,edate=g.date[e],ret=ret,days=days,open=op,bad=bad,maxmult=mx,dm=dm,state=st,
                 nifty=nb.asof(pd.Timestamp(xd))/nb.asof(pd.Timestamp(g.date[e]))-1))
X=pd.DataFrame(rows); X.to_pickle('trades_strict.pkl')
print('retest states:',br.shape[0], pd.Series([retest(G[r.sym],r.bi,r.rim)[0] for r in br.itertuples()]).value_counts().to_dict())
Y=X[~X.bad]
print('dropped (split errors):',X[X.bad].sym.unique())
for (en,tr),k in Y.groupby(['entry','trail']):
    print(f"{en:8s} trail {tr:.0%}: n={len(k)} open={k.open.sum()} win={(k.ret>0).mean():.0%} avg={k.ret.mean():+.1%} med={k.ret.median():+.1%} days={k.days.mean():.0f} nifty={k.nifty.mean():+.1%} exits>=2x={((k.ret+1)>=2).sum()} >=3x={((k.ret+1)>=3).sum()} | ever hit 2x/3x/5x/10x: {[(k.maxmult>=m).sum() for m in [2,3,5,10]]}")
k=Y[(Y.entry=='breakout')&(Y.trail==.30)].copy(); k['yr']=k.edate.str[:4]
print(k.groupby('yr').ret.agg(['size','mean','median',lambda x:(x>0).mean()]).round(2).to_string())
print(k.nlargest(8,'ret')[['sym','edate','ret','days']].to_string())
for lab,m in [('deliv>=2x',k.dm>=2),('deliv<2x',k.dm<2)]: print(lab,len(k[m]),round(k[m].ret.mean(),3),round((k[m].ret>0).mean(),2))
