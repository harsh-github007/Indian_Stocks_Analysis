import pandas as pd,numpy as np
import workdir
px=pd.read_pickle('px.pkl')
nb=px[px.symbol=='NIFTYBEES'].set_index('date').adj_close.sort_index()
nb.index=pd.to_datetime(nb.index)
T=pd.read_pickle('trades.pkl')
def nf(a,b): return nb.asof(pd.Timestamp(b))/nb.asof(pd.Timestamp(a))-1
# market trend: niftybees vs 200dma at entry
ma=nb.rolling(200).mean()
T['mkt_up']=[nb.asof(pd.Timestamp(d))>ma.asof(pd.Timestamp(d)) for d in T.edate]
def rep(k,col,lab):
    k=k[k[col+'_x']!='open']
    if len(k)==0: return
    n=[nf(a,b) for a,b in zip(k.edate,k[col+'_xd'])]
    print(f"{lab:28s} {col:9s} n={len(k):4d} win={(k[col]>0).mean():4.0%} avg={k[col].mean():+6.1%} med={k[col].median():+6.1%} days={k[col+'_days'].mean():4.0f} nifty={np.nanmean(n):+5.1%} edge={k[col].mean()-np.nanmean(n):+5.1%}")
for col in ['target250','trail500','hold250']:
    rep(T,col,'all')
    rep(T[T.dm>=2],col,'deliv>=2x')
    rep(T[T.dm>=3],col,'deliv>=3x')
    rep(T[T.dm<1.5],col,'deliv<1.5x')
    rep(T[T.mkt_up],col,'nifty>200dma')
    rep(T[(T.dm>=2)&T.mkt_up],col,'deliv2x & nifty up')
    rep(T[T.L>=180],col,'base>=180d')
    rep(T[T.depth>=0.25],col,'depth>=25%')
    print()
T.to_pickle('trades2.pkl')
