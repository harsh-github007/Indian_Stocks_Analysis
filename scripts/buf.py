from bt4 import *
NP=lambda f: np.nan_to_num(f['npos'])>0
def run3(mask,top=20,keep=60,minto=5e7,cost=0.006,start='2016',end='2027',regime=True,stop=None,haircut=0):
    eq=1;curve=[];hold=[];rets=[];hm=[]
    idx=[k for k in range(len(ME)-1) if start<=D[ME[k]][:4]<end];held={}
    for k in idx:
        t,u=ME[k],ME[k+1];f=F[t]
        ok=f['ok']&(f['med']>=minto)&mask(f)
        sc=np.where(ok,f['m12r'],-np.inf);sc[np.isnan(sc)]=-np.inf
        order=[j for j in np.argsort(-sc) if sc[j]>-np.inf];rank={j:i for i,j in enumerate(order)}
        if regime and NI[t]<ma200[t]: new=[]
        else:
            new=[j for j in hold if rank.get(j,9999)<keep]
            for j in order:
                if len(new)>=top: break
                if j not in new: new.append(j)
        turn=len(set(new)^set(hold))/top/2
        for j in new: held[j]=held.get(j,0)+1
        for j in set(hold)-set(new): hm.append(held.pop(j,0))
        hold=new
        x=min(u+1,T-1);r=Pf[x,hold]/Pf[t+1,hold]-1 if hold else np.zeros(1)
        if hold and haircut: r=np.where(np.isnan(P[x:,hold]).all(0),(1+r)*(1-haircut)-1,r)   # no trade from the exit date on
        pr=np.nanmean(r) if hold else 0
        pr-=turn*cost;eq*=1+pr;curve.append(eq);rets.append((D[t],pr,list(hold)))
    c=np.array(curve);return dict(cagr=eq**(12/len(c))-1,dd=(c/np.maximum.accumulate(c)-1).min(),avg_hold=np.mean(hm) if hm else 0,rets=rets)
if __name__=='__main__':
  per=[('2016','2027'),('2016','2021'),('2021','2027'),('2019','2027')]
  for name,m,minto in [('momentum only Rs5Cr',ALL,5e7),('momentum only Rs1Cr',ALL,1e7),('mom + sales1y15 & profit Rs1Cr',lambda f:G(f,'sg1',0.15)&NP(f),1e7)]:
      for keep in (20,40,60,100):
          o=[run3(m,keep=keep,minto=minto,start=a,end=b) for a,b in per]
          print('%-32s keep while rank<%3d | avg hold %4.1f mo | '%(name,keep,o[0]['avg_hold'])+' | '.join('%5.1f%%/%4.0f%%'%(100*r['cagr'],100*r['dd']) for r in o),flush=True)
