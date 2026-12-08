import pandas as pd,numpy as np,json,sys
px=pd.read_pickle('px.pkl')
_n=json.load(open('/mnt/project-files/trading-journal/data/nifty_daily.json')); nb=pd.Series([x[4] for x in _n],index=pd.to_datetime([x[0][:10] for x in _n]))
def run(bfile,out):
    B=pd.read_pickle(bfile); rows=[]
    for r in B.itertuples():
        g=px[px.symbol==r.sym].sort_values('date').reset_index(drop=True);c=g.adj_close.values;o=g.aopen.values;h=g.ahigh.values;n=len(g)
        e=int(r.bi)+1
        if e>=n: continue
        E=o[e];R=r.rim;pk=E;res=None
        for j in range(e,n):
            pk=max(pk,c[j]); s=max(R*0.93,pk*0.6)
            if pk>=E*1.2: s=max(s,E)
            if j>e and c[j]<s: res=(o[j+1]/E-1 if j+1<n else c[j]/E-1, min(j+1,n-1), False); break
        if res is None: res=(c[-1]/E-1,n-1,True)
        rows.append(dict(sym=r.sym,bdate=r.date,edate=g.date[e],ret=res[0],days=res[1]-e,open=res[2],peak=pk/E,
            nifty=nb.asof(pd.Timestamp(g.date[res[1]]))/nb.asof(pd.Timestamp(g.date[e]))-1))
    X=pd.DataFrame(rows); X.to_pickle(out); return X
for f,o,lab in [('breakouts_d.pkl','rule_single.pkl','Single rounding bottom'),('dbl.pkl','rule_double.pkl','Double rounding bottom')]:
    X=run(f,o); l=X[X.ret<=0]
    print(f"{lab}: n={len(X)} won={(X.ret>0).sum()} ({(X.ret>0).mean():.0%}) avg={X.ret.mean():+.1%} med={X.ret.median():+.1%} failed avg loss={l.ret.mean():+.1%} days={X.days.mean():.0f} nifty={X.nifty.mean():+.1%} best={X.ret.max():+.0%} ever2x={(X.peak>=2).sum()} 3x={(X.peak>=3).sum()} 5x={(X.peak>=5).sum()} 10x={(X.peak>=10).sum()} open={X.open.sum()}")
    X['yr']=X.edate.str[:4]; print('  ',X.groupby('yr').ret.agg(['size','mean']).round(2).T.to_dict())
