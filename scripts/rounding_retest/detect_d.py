import pandas as pd,numpy as np
px=pd.read_pickle('px.pkl')
etf=set(pd.read_csv('/home/user/indian_stocks_analysis/data/etf.csv').iloc[:,0].astype(str))
out=[]
LS=[60,90,130,190,250,320,380]
for sym,g in px.groupby('symbol',sort=False):
    if sym in etf or sym.endswith('BEES'): continue
    g=g.sort_values('date')
    if len(g)<140: continue
    c=g.adj_close.values;h=g.ahigh.values;l=g.alow.values;d=g.date.values;tv=g.turnover_rs.values
    cs=pd.Series(c);hs=pd.Series(h)
    tvm=pd.Series(tv).rolling(60,min_periods=20).median().shift(1).values
    found=[]
    for L in LS:
        if len(g)<L+5: continue
        r=int(L*0.15)
        rim=hs.rolling(r).max().shift(L-r).values
        mx=cs.rolling(L-r).max().shift(1).values
        cand=np.where((c>=1.01*rim)&(mx<1.01*rim)&(tvm>=1e7))[0]
        for t in cand[cand>=L]:
            if any(abs(t-f['bi'])<=20 for f in found): continue
            w0=t-L;R=rim[t]
            if h[w0:t].max()>R*1.02: continue
            wk=c[w0:t]  # daily closes
            n=len(wk); im=int(np.argmin(wk)); bot=wk[im]; depth=1-bot/R; D=R-bot
            if not((0.12 if L<=90 else 0.18)<=depth<=0.55): continue
            if not(0.30*n<=im<=0.70*n): continue
            x=np.arange(n)/n; A=np.polyfit(x,wk,2)
            if A[0]<=0: continue
            fit=np.polyval(A,x); res=wk-fit; r2=1-(res**2).sum()/((wk-wk.mean())**2).sum()
            if r2<0.70: continue
            if res.std()/D>0.19: continue
            if (wk<=bot+0.25*D).mean()<0.15: continue
            ch4=wk[20:]-wk[:-20]
            if ch4.max()>0.6*D or ch4.min()<-0.6*D: continue
            if wk[-max(2,n//10):].min()<R-0.30*D: continue
            vx=-A[1]/(2*A[0])
            if not(0.3<=vx<=0.7): continue
            found.append(dict(sym=sym,bi=t,date=d[t],L=L,rim=R,bottom=bot,depth=depth,r2=r2,smooth=res.std()/D,flat=(wk<=bot+0.25*D).mean(),w0=w0,tv=tvm[t]))
    out+=found
res=pd.DataFrame(out); res.to_pickle('breakouts_d.pkl')
print(len(res)); print(res.groupby(res.date.str[:4]).size().to_dict())
print(res[res.date>='2026-06-01'][['sym','date','L','depth','r2','smooth','flat']].round(2).to_string())
