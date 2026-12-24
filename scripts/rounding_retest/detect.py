import pandas as pd,numpy as np,sys
import workdir
px=pd.read_pickle('px.pkl')
out=[]
LS=[120,180,250]
for sym,g in px.groupby('symbol',sort=False):
    g=g.sort_values('date')
    if len(g)<130: continue
    c=g.adj_close.values; h=g.ahigh.values; l=g.alow.values; d=g.date.values; tv=g.turnover_rs.values
    cs=pd.Series(c); hs=pd.Series(h)
    tvm=pd.Series(tv).rolling(60,min_periods=20).median().shift(1).values
    found={}
    for L in LS:
        if len(g)<L+5: continue
        r=int(L*0.2)
        rim=hs.rolling(r).max().shift(L-r).values  # high of days t-L..t-L+r-1
        mx=cs.rolling(L-r).max().shift(1).values   # closes t-(L-r)..t-1
        cand=np.where((c>=1.01*rim)&(mx<1.01*rim)&(tvm>=1e7))[0]
        for t in cand[cand>=L]:
            w0=t-L; seg=c[w0:t]; R=rim[t]
            lo=l[w0:t]; im=np.argmin(lo); bot=lo[im]
            depth=1-bot/R
            if not(0.15<=depth<=0.50): continue
            if not(L*0.25<=im<=L*0.75): continue
            x=np.arange(L)/L; A=np.polyfit(x,seg,2)
            if A[0]<=0: continue
            fit=np.polyval(A,x); r2=1-((seg-fit)**2).sum()/((seg-seg.mean())**2).sum()
            if r2<0.6: continue
            # left rim must be a top: window max high in first 20%
            if h[w0:t].max()>R*1.02: continue
            key=t
            if not any(abs(t-k)<=20 for k in found):
                found[t]=dict(sym=sym,bi=t,date=d[t],L=L,rim=R,bottom=bot,depth=depth,r2=r2,rimdate=d[w0+np.argmax(h[w0:w0+r])],botdate=d[w0+im],tv=tvm[t])
            else:
                k=[k for k in found if abs(t-k)<=20][0]
                if L>found[k]['L'] and k==t: found[k].update(L=L,rim=R,bottom=bot,depth=depth,r2=r2)
    out+=found.values()
res=pd.DataFrame(out); res.to_pickle('breakouts.pkl')
print(len(res)); print(res.groupby(res.date.str[:4]).size())
