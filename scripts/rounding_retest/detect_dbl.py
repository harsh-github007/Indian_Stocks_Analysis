import pandas as pd,numpy as np,sys
px=pd.read_pickle('px.pkl')
etf=set(pd.read_csv('/home/user/indian_stocks_analysis/data/etf.csv').iloc[:,0].astype(str))
LIVE=len(sys.argv)>1
def fitr2(seg):
    x=np.arange(len(seg))/len(seg); A=np.polyfit(x,seg,2); f=np.polyval(A,x)
    v=((seg-seg.mean())**2).sum(); return (1-((seg-f)**2).sum()/v if v>0 else 0), A[0], -A[1]/(2*A[0]) if A[0]!=0 else -1
def shape(c,h,w0,t,R):
    seg=c[w0:t]; L=len(seg); r=int(L*0.15)
    m0=r; m1=L
    lo=int(L*0.3); hi=int(L*0.7)
    mp=lo+int(np.argmax(seg[lo:hi])); MP=seg[mp]
    s1=seg[r:mp]; s2=seg[mp:]
    if len(s1)<30 or len(s2)<30: return None
    i1=int(np.argmin(s1)); i2=int(np.argmin(s2)); t1=s1[i1]; t2=s2[i2]
    bot=min(t1,t2); D=R-bot; depth=D/R
    if not(0.18<=depth<=0.55): return None
    if abs(t1-t2)/bot>0.08: return None
    if (MP-max(t1,t2))<0.35*D or MP>R*0.97: return None
    if not(0.2<=i1/len(s1)<=0.8 and 0.2<=i2/len(s2)<=0.85): return None
    a1=fitr2(seg[:mp]); a2=fitr2(s2)
    if a1[1]<=0 or a2[1]<=0 or a1[0]<0.6 or a2[0]<0.6: return None
    ch=seg[20:]-seg[:-20]
    if ch.max()>0.6*D or ch.min()<-0.6*D: return None
    return dict(bottom=bot,depth=depth,mid=MP,r2a=a1[0],r2b=a2[0],t1=t1,t2=t2)
out=[]
for sym,g in px.groupby('symbol',sort=False):
    if sym in etf or sym.endswith('BEES'): continue
    g=g.sort_values('date')
    if len(g)<140: continue
    c=g.adj_close.values;h=g.ahigh.values;d=g.date.values;tv=g.turnover_rs.values
    tvm=pd.Series(tv).rolling(60,min_periods=20).median().shift(1).values
    found=[]
    for L in [130,190,250,320,380]:
        if len(g)<L+5: continue
        r=int(L*0.15)
        if LIVE:
            t=len(g)-1; w0=t-L+1; R=h[w0:w0+r].max()
            if h[w0+r:].max()>R*1.02 or c[w0+r:].max()>=R*1.01 or not(0.90<=c[-1]/R) or tvm[t]<1e7: continue
            s=shape(c,h,w0,t+1,R)
            if s: found.append(dict(sym=sym,bi=t,date=d[t],L=L,rim=R,w0=w0,tv=tvm[t],**s)); break
            continue
        rim=pd.Series(h).rolling(r).max().shift(L-r).values
        mx=pd.Series(c).rolling(L-r).max().shift(1).values
        cand=np.where((c>=1.01*rim)&(mx<1.01*rim)&(tvm>=1e7))[0]
        for t in cand[cand>=L]:
            if any(abs(t-f['bi'])<=20 for f in found): continue
            w0=t-L;R=rim[t]
            if h[w0:t].max()>R*1.02: continue
            s=shape(c,h,w0,t,R)
            if s: found.append(dict(sym=sym,bi=t,date=d[t],L=L,rim=R,w0=w0,tv=tvm[t],**s))
    out+=found
res=pd.DataFrame(out); res.to_pickle('dbl_live.pkl' if LIVE else 'dbl.pkl')
print(len(res)); 
if len(res): print(res.groupby(res.date.str[:4]).size().to_dict() if not LIVE else res[['sym','L','rim','depth']].to_string())
