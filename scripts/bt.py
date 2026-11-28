import numpy as np,json,sys,warnings;warnings.filterwarnings('ignore')
z=np.load('/tmp/claude-0/swing/bt/arr.npz');P,R,V,D,S=z['P'],z['R'],z['V'],list(z['dates']),z['S']
T,N=P.shape
# forward-fill prices for holding (suspension); delisted -> last price
Pf=P.copy()
for t in range(1,T):
    m=np.isnan(Pf[t]);Pf[t,m]=Pf[t-1,m]
nf=json.load(open('/mnt/project-files/trading-journal/data/nifty_daily.json'))
nd={r[0][:10]:r[4] for r in nf}
NI=np.array([nd.get(d,np.nan) for d in D],dtype=float)
for t in range(1,T):
    if np.isnan(NI[t]): NI[t]=NI[t-1]
ma200=np.array([np.nanmean(NI[max(0,t-199):t+1]) for t in range(T)])
# month-end indices
ME=[t for t in range(T-1) if D[t][5:7]!=D[t+1][5:7]]
ME=[t for t in ME if t>=260]
# rolling stats
cnt=np.cumsum(~np.isnan(P),axis=0)
def feats(t):
    c=Pf[t];hist=cnt[t]-cnt[t-252]
    med=np.median(V[t-59:t+1],axis=0)
    hi=np.nanmax(P[t-251:t+1],axis=0)
    f=dict(m12=Pf[t-21]/Pf[t-252]-1,m6=c/Pf[t-126]-1,m3=c/Pf[t-63]-1,nh=c/hi,
           vr=V[t-59:t+1].mean(0)/(V[t-251:t+1].mean(0)+1),med=med,ok=(hist>=240)&~np.isnan(P[t])&(R[t]>=20))
    return f
F={t:feats(t) for t in ME}
def run(sig='m12',top=15,minto=5e7,nh=0.0,vr=0.0,regime=False,cost=0.006,start='2016',end='2027',maxto=1e30,excl_best=0,haircut_delist=False):
    eq=1.0;curve=[];hold=None;rets=[]
    for k in range(len(ME)-1):
        t,u=ME[k],ME[k+1]
        if D[t][:4]<start or D[t][:4]>=end: continue
        f=F[t];ok=f['ok']&(f['med']>=minto)&(f['med']<maxto)&(f['nh']>=nh)&(f['vr']>=vr)
        sc=np.where(ok,f[sig],-np.inf);sc[np.isnan(sc)]=-np.inf
        pick=[j for j in np.argsort(-sc)[:top] if sc[j]>-np.inf]
        if regime and NI[t]<ma200[t]: pick=[]
        # entry next day close t+1, exit u+1
        if pick:
            r=Pf[min(u+1,T-1),pick]/Pf[t+1,pick]-1
            if haircut_delist:
                dead=np.isnan(P[min(u+1,T-1),pick])&np.isnan(P[min(u+1,T-1)-5,pick]); r=np.where(dead,-0.5,r)
            pr=np.nanmean(r)
        else: pr=0.0
        newset=set(pick);old=hold or set()
        turn=(len(newset-old)+len(old-newset))/max(top,1)/2 if (pick or old) else 0
        pr-=turn*cost
        rets.append((D[t],pr,pick));eq*=1+pr;curve.append(eq);hold=newset
    if not curve: return None
    yrs=len(curve)/12;cagr=eq**(1/yrs)-1
    c=np.array(curve);dd=(c/np.maximum.accumulate(c)-1).min()
    return dict(cagr=cagr,dd=dd,eq=eq,n=len(curve),rets=rets)
def nifty(start='2016',end='2027'):
    idx=[t for t in ME if start<=D[t][:4]<end];a,b=idx[0],idx[-1]
    c=NI[idx];dd=(c/np.maximum.accumulate(c)-1).min()
    return (NI[b]/NI[a])**(12/(len(idx)-1))-1,dd
if __name__=='__main__':
    for p in [('2016','2027'),('2016','2021'),('2021','2027')]:
        print('NIFTY %s-%s cagr %.1f%% dd %.0f%%'%(p[0],p[1],*[100*x for x in nifty(*p)]))
    for sig in ('m12','m6','m3'):
      for minto in (1e7,5e7,2e8):
        for nh in (0,0.85):
          for reg in (False,True):
            out=[]
            for p in [('2016','2027'),('2016','2021'),('2021','2027')]:
                r=run(sig=sig,top=15,minto=minto,nh=nh,regime=reg,start=p[0],end=p[1]);out.append('%5.1f%%/%4.0f%%'%(100*r['cagr'],100*r['dd']))
            print('%-3s to>=%4.0fCr nh>=%.2f reg=%d | all %s | 16-20 %s | 21-26 %s'%(sig,minto/1e7,nh,reg,*out))
