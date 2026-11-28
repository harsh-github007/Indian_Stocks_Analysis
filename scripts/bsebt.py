import numpy as np,json,warnings;warnings.filterwarnings('ignore')
z=np.load('/tmp/claude-0/swing/bt/bse.npz');P,R,V,ONLY,codes=z['P'],z['R'],z['V'],z['ONLY'],z['codes']
a=np.load('/tmp/claude-0/swing/bt/arr.npz');D=list(a['dates']);T,N=P.shape
Pf=P.copy()
for t in range(1,T):
    m=np.isnan(Pf[t]);Pf[t,m]=Pf[t-1,m]
nf=json.load(open('/mnt/project-files/trading-journal/data/nifty_daily.json'));nd={r[0][:10]:r[4] for r in nf}
NI=np.array([nd.get(d,np.nan) for d in D],float)
for t in range(1,T):
    if np.isnan(NI[t]): NI[t]=NI[t-1]
ma200=np.array([np.nanmean(NI[max(0,t-199):t+1]) for t in range(T)])
ME=[t for t in range(260,T-1) if D[t][5:7]!=D[t+1][5:7]]
cnt=np.cumsum(~np.isnan(P),axis=0)
lr=np.vstack([np.zeros((1,N)),np.log(Pf[1:]/Pf[:-1])])
FE={}
for t in ME:
    vol=np.nanstd(lr[t-251:t+1],0)*np.sqrt(252)
    days=cnt[t]-cnt[t-252]
    FE[t]=dict(m12r=(Pf[t-21]/Pf[t-252]-1)/vol,med=np.median(V[t-59:t+1],0),ok=(days>=200)&~np.isnan(P[t])&(R[t]>=20)&ONLY[t],traded=(cnt[t]-cnt[t-21]))
def run(minto,top=20,keep=40,cost=0.02,start='2016',end='2027',mindays=15):
    eq=1;c=[];hold=[];rets=[]
    for k in range(len(ME)-1):
        t,u=ME[k],ME[k+1]
        if not(start<=D[t][:4]<end): continue
        f=FE[t];ok=f['ok']&(f['med']>=minto)&(f['traded']>=mindays)
        sc=np.where(ok,f['m12r'],-np.inf);sc[np.isnan(sc)]=-np.inf
        order=[j for j in np.argsort(-sc) if sc[j]>-np.inf];rk={j:i for i,j in enumerate(order)}
        if NI[t]<ma200[t]: new=[]
        else:
            new=[j for j in hold if rk.get(j,9999)<keep]
            for j in order:
                if len(new)>=top: break
                if j not in new: new.append(j)
        turn=len(set(new)^set(hold))/top/2;hold=new
        r=Pf[min(u+1,T-1),hold]/Pf[t+1,hold]-1 if hold else np.array([0.0])
        r=np.clip(r,-0.95,5)
        pr=np.nanmean(r)*(len(hold)/top if hold else 0)-turn*cost
        eq*=1+pr;c.append(eq);rets.append((D[t],pr,len(hold)))
    c=np.array(c);return eq**(12/len(c))-1,(c/np.maximum.accumulate(c)-1).min(),np.mean([x[2] for x in rets])
per=[('2016','2027'),('2016','2021'),('2021','2027')]
print('BSE-only shares, momentum top 20 keep<40, cash when Nifty<200DMA, 2% round-trip cost (wide spreads)')
for minto in (1e6,5e6,1e7):
    o=[run(minto,start=a,end=b) for a,b in per]
    print('min turnover Rs%4.1f lakh/day: '%(minto/1e5)+' | '.join('%5.1f%%/%4.0f%% (avg %.0f stocks)'%(100*x[0],100*x[1],x[2]) for x in o))
o=[run(1e6,cost=0.04,start=a,end=b) for a,b in per];print('Rs10 lakh, 4% cost: '+' | '.join('%5.1f%%/%4.0f%%'%(100*x[0],100*x[1]) for x in o))
