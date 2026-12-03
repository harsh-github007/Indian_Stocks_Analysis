import pandas as pd,numpy as np
px=pd.read_pickle('px.pkl'); last=px.date.max()
etf=set(pd.read_csv('/home/user/indian_stocks_analysis/data/etf.csv').iloc[:,0].astype(str))
out=[]
for sym,g in px.groupby('symbol',sort=False):
    if sym in etf or sym.endswith('BEES'): continue
    g=g.sort_values('date')
    if g.date.iloc[-1]!=last or len(g)<140: continue
    c=g.adj_close.values;h=g.ahigh.values;n=len(c)
    if np.median(g.turnover_rs.values[-60:])<1e7: continue
    for L in [130,190,250,320,380]:
        if n<L+1: continue
        w0=n-L; r=int(L*0.15); R=h[w0:w0+r].max()
        if h[w0+r:].max()>R*1.02 or c[w0+r:].max()>=R*1.01: continue
        cur=c[-1]/R
        if not 0.90<=cur<1.01: continue
        wk=c[w0:][::-1][::5][::-1]; m=len(wk); im=int(np.argmin(wk)); bot=wk[im]; D=R-bot; depth=1-bot/R
        if not(0.18<=depth<=0.55) or not(0.30*m<=im<=0.75*m): continue
        x=np.arange(m)/m; A=np.polyfit(x,wk,2)
        if A[0]<=0: continue
        fit=np.polyval(A,x); res=wk-fit; r2=1-(res**2).sum()/((wk-wk.mean())**2).sum()
        if r2<0.75 or res.std()/D>0.17 or (wk<=bot+0.25*D).mean()<0.15: continue
        ch4=wk[4:]-wk[:-4]
        if ch4.max()>0.6*D or ch4.min()<-0.6*D: continue
        f=g.close.iloc[-1]/c[-1]
        out.append(dict(sym=sym,L=L,rim=R*f,close=g.close.iloc[-1],below_rim=cur-1,depth=depth,r2=r2,w0=w0,bi=n-1,date=last,rim_adj=R,tv=np.median(g.turnover_rs.values[-60:])/1e7)); break
F=pd.DataFrame(out).sort_values('below_rim',ascending=False); F.to_pickle('forming.pkl')
print(F.round(3).to_string())
