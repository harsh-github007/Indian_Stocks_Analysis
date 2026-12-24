import pandas as pd,numpy as np
import workdir
px=pd.read_pickle('px.pkl'); X=pd.read_pickle('events.pkl'); br=pd.read_pickle('breakouts.pkl')
dv=pd.read_pickle('deliv.pkl'); px=px.merge(dv,on=['date','symbol'],how='left')
last=px.date.max(); dates=sorted(px.date.unique()); cut=dates[-91]
X=X.merge(br[['sym','date','bi']].rename(columns={'date':'bdate'}),on=['sym','bdate'])
C=X[(X.bdate>=cut)]
rows=[]
for r in C.itertuples():
    g=px[px.symbol==r.sym].sort_values('date').reset_index(drop=True)
    if g.date.iloc[-1]!=last: continue
    c=g.adj_close.values;h=g.ahigh.values;l=g.alow.values;t=r.bi;R=r.rim
    post=slice(t+1,len(g))
    pk=h[t:].max(); lc=c[-1]; minpost=c[t+1:].min() if len(g)>t+1 else lc
    dist=lc/R-1; low10=l[-10:].min()/R-1
    rows.append(dict(sym=r.sym,bdate=r.bdate,L=r.L,rim_adj=R,depth=r.depth,r2=r.r2,dm=r.dm,vm=r.vm,state=r.state,
       peak_pct=pk/R-1,last=lc,dist=dist,low10=low10,minclose=minpost/R-1,sess=len(g)-1-t,
       close_raw=g.close.iloc[-1],f=g.close.iloc[-1]/lc, tv=g.turnover_rs.iloc[-60:].median()/1e7))
L=pd.DataFrame(rows); L['rim']=L.rim_adj*L.f
pd.set_option('display.width',250)
print(L.sort_values('dist')[['sym','bdate','sess','L','rim','close_raw','dist','low10','peak_pct','minclose','dm','vm','depth','r2','state','tv']].round(3).to_string())
L.to_pickle('live.pkl')
