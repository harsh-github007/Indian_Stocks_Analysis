import sys;sys.path.insert(0,'/tmp/claude-0/swing/bt')
from bt import *
# add vol-adjusted momentum and stock-level 200dma
lr=np.log(Pf[1:]/Pf[:-1]);lr=np.vstack([np.zeros((1,N)),lr])
for t in ME:
    f=F[t];vol=np.nanstd(lr[t-251:t+1],axis=0)*np.sqrt(252)
    f['vol']=vol;f['ram']=(0.5*f['m12']+0.5*f['m6'])/vol
    f['m12r']=f['m12']/vol
    f['ma']=Pf[t]/np.nanmean(Pf[t-199:t+1],axis=0)
    f['ew']=1.0
# equal-weight universe benchmark
def ew(minto,start,end):
    return run(sig='ew',top=100000,minto=minto,start=start,end=end,cost=0.0)
for minto in (1e7,5e7,2e8):
    o=[ew(minto,*p) for p in [('2016','2027'),('2016','2021'),('2021','2027')]]
    print('EW universe to>=%dCr'%(minto/1e7),' | '.join('%5.1f%%/%4.0f%%'%(100*r['cagr'],100*r['dd']) for r in o))
for sig in ('ram','m12r'):
  for minto in (1e7,5e7,2e8):
    for top in (10,20,30):
      for reg in (False,True):
        o=[run(sig=sig,top=top,minto=minto,regime=reg,start=p[0],end=p[1]) for p in [('2016','2027'),('2016','2021'),('2021','2027')]]
        print('%-4s to>=%2dCr top%2d reg%d | '%(sig,minto/1e7,top,reg)+' | '.join('%5.1f%%/%4.0f%%'%(100*r['cagr'],100*r['dd']) for r in o))
# outlier check: biggest monthly single-stock returns in m12 5Cr
r=run(sig='m12',top=15,minto=5e7)
big=sorted(r['rets'],key=lambda x:-x[1])[:5];print('best months',[(d,round(p*100,1)) for d,p,_ in big])
