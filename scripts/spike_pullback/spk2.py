import pandas as pd,numpy as np,json
px=pd.read_pickle('px.pkl'); dv=pd.read_pickle('deliv.pkl')
etf=set(pd.read_csv('/home/user/indian_stocks_analysis/data/etf.csv').iloc[:,0].astype(str))
_n=json.load(open('/mnt/project-files/trading-journal/data/nifty_daily.json')); nb=pd.Series([x[4] for x in _n],index=pd.to_datetime([x[0][:10] for x in _n]))
px=px.merge(dv,on=['date','symbol'],how='left')
rows=[];watch=[]
def trade(c,o,e,LOW):
    n=len(c);E=o[e];pk=E
    for j in range(e,n):
        pk=max(pk,c[j]); st=max(LOW,pk*0.6)
        if pk>=E*1.2: st=max(st,E)
        if j>e and c[j]<st: return (o[j+1]/E-1 if j+1<n else c[j]/E-1),min(j+1,n-1),False,pk/E
    return c[-1]/E-1,n-1,True,pk/E
for sym,g in px.groupby('symbol',sort=False):
    if sym in etf or sym.endswith('BEES') or len(g)<120: continue
    g=g.sort_values('date').reset_index(drop=True)
    c=g.adj_close.values;h=g.ahigh.values;l=g.alow.values;o=g.aopen.values;q=g.qty.values;n=len(c);d=g.date.values;tv=g.turnover_rs.values
    m50=pd.Series(c).rolling(50).mean().values; m200=pd.Series(c).rolling(200,min_periods=120).mean().values
    qa=pd.Series(q).rolling(50,min_periods=30).mean().shift(1).values
    nxt=0
    for s in range(60,n-15):
        if s<nxt or not(qa[s]>0) or q[s]<5*qa[s] or c[s]<c[s-1]*1.04: continue
        HI=h[s:s+10].max(); spikev=np.nanmean(q[s:s+10]); e=min(n,s+81)
        seg=c[s+1:e]; lo_i=s+1+int(np.argmin(seg)); LO=c[lo_i]
        if lo_i<s+15 or LO>HI*0.85: nxt=s+1; continue
        dry=np.nanmean(q[max(s+1,lo_i-10):lo_i])/spikev
        if not dry<=0.4: nxt=s+1; continue
        ent=None
        for j in range(lo_i+1,min(n,lo_i+31)):
            if c[j]<LO: break
            if c[j]>m50[j] and q[j]>=1.5*qa[j]: ent=j; break
        base=dict(sym=sym,spike=d[s],spike_vm=q[s]/qa[s],spike_ret=c[s]/c[s-1]-1,low_date=d[lo_i],fall=LO/HI-1,dry=dry,
                  above200_spike=c[s]>m200[s] if m200[s]==m200[s] else np.nan, low_vs200=LO/m200[lo_i]-1 if m200[lo_i]==m200[lo_i] else np.nan,
                  tv_cr=np.nanmean(tv[max(0,s-60):s])/1e7)
        if ent is not None:
            if ent+1<n:
                r,xi,op,pk=trade(c,o,ent+1,l[lo_i])
                rows.append(dict(base,sig_date=d[ent],edate=d[ent+1],ret=r,days=xi-ent-1,open=op,peak=pk,risk=l[lo_i]/o[ent+1]-1,
                    ent_vm=q[ent]/qa[ent],ent_above200=c[ent]>m200[ent] if m200[ent]==m200[ent] else np.nan,
                    nifty=nb.asof(pd.Timestamp(d[xi]))/nb.asof(pd.Timestamp(d[ent+1]))-1))
            else: rows.append(dict(base,sig_date=d[ent],edate=None,ret=np.nan))
            nxt=ent+20
        elif n-1-lo_i<=30 and c[-1]>=LO:
            f=g.close.iloc[-1]/c[-1]; watch.append(dict(base,close=g.close.iloc[-1],m50=m50[-1]*f,low_raw=l[lo_i]*f,hi_raw=HI*f,vol_today=q[-1]/qa[-1])); nxt=n
        else: nxt=lo_i
X=pd.DataFrame(rows); X.to_pickle('spk_all.pkl'); pd.DataFrame(watch).to_pickle('spk_watch.pkl'); print(len(X))
