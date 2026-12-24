import pandas as pd,numpy as np,sys
import workdir
px=pd.read_pickle('px.pkl')
nb=px[px.symbol=='NIFTYBEES'].set_index('date').adj_close.sort_index(); nb.index=pd.to_datetime(nb.index)
def targets(h,t,R,bot):
    s=max(0,t-750); W=10; piv=[]
    for i in range(s+W,t-W):
        if h[i]==h[i-W:i+W+1].max() and R*1.03<h[i]<R*1.8: piv.append(h[i])
    piv=sorted(piv); cl=[]
    for p in piv:
        if cl and p/cl[-1][-1]-1<0.03: cl[-1].append(p)
        else: cl.append([p])
    lv=[np.mean(c) for c in cl][:3]
    D=R-bot; extra=[R+D,R+2*D,R+3*D]
    for e in extra:
        if len(lv)>=3: break
        if not lv or e>lv[-1]*1.03: lv.append(e)
    return lv[:3]
def run(bfile,label,entry_mode):
    br=pd.read_pickle(bfile); rows=[]
    for r in br.itertuples():
        g=px[px.symbol==r.sym].sort_values('date').reset_index(drop=True)
        c=g.adj_close.values;h=g.ahigh.values;l=g.alow.values;o=g.aopen.values;n=len(g);t=r.bi;R=r.rim
        if any(c[j]/c[j-1]<0.6 for j in range(t+1,n)): continue  # split errors
        T=targets(h,t,R,r.bottom)
        e=t+1
        if entry_mode=='retest':
            from bt3 import retest
        if e>=n: continue
        E=o[e]; T=[x for x in T if x>E*1.02] or [E*(1+ (R-r.bottom)/R)]
        while len(T)<3: T.append(T[-1]*1.15)
        part=1/3; left=1.0; got=0.0; hit=0; stop=R*0.93
        for j in range(e,n):
            while hit<3 and h[j]>=T[hit]:
                got+=part*max(T[hit],o[j]) /E; left-=part; hit+=1
                if hit==1: stop=max(stop,E)        # T1 hit -> stop to cost
                if hit==2: stop=max(stop,T[0])     # T2 hit -> stop to T1
            if left<=1e-9: xd=j; break
            if j>e and c[j]<stop:
                x=o[j+1] if j+1<n else c[j]; got+=left*x/E; left=0; xd=min(j+1,n-1); break
        else:
            got+=left*c[-1]/E; xd=n-1
        rows.append(dict(sym=r.sym,bdate=r.date,ret=got-1,hits=hit,days=xd-e,T1=T[0]/E-1,T2=T[1]/E-1,T3=T[2]/E-1,
             nifty=nb.asof(pd.Timestamp(g.date[xd]))/nb.asof(pd.Timestamp(g.date[e]))-1,open=(xd==n-1)))
    X=pd.DataFrame(rows)
    print(f"{label}: n={len(X)} win={(X.ret>0).mean():.0%} avg={X.ret.mean():+.1%} med={X.ret.median():+.1%} days={X.days.mean():.0f} nifty={X.nifty.mean():+.1%} | hit T1 {(X.hits>=1).mean():.0%} T2 {(X.hits>=2).mean():.0%} T3 {(X.hits>=3).mean():.0%} | median target dist T1 {X.T1.median():+.0%} T2 {X.T2.median():+.0%} T3 {X.T3.median():+.0%}")
    X['yr']=X.bdate.str[:4]; print('   by yr avg:',X.groupby('yr').ret.mean().round(2).to_dict())
    return X
A=run('breakouts_d.pkl','daily-shape, buy at breakout','bo')
B=run('breakouts3.pkl','weekly-shape, buy at breakout','bo')
A.to_pickle('tgt_daily.pkl'); B.to_pickle('tgt_weekly.pkl')
