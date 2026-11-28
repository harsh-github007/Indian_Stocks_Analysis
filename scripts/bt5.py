import sys;sys.path.insert(0,'/tmp/claude-0/swing/bt')
import bt4
from bt4 import *
P3=[('2019','2027'),('2019','2023'),('2023','2027')]
def rep(name,**kw):
    o=[run2(start=a,end=b,**kw) for a,b in P3]
    print('%-46s'%name+' | '.join('%5.1f%%/%4.0f%%'%(100*r['cagr'],100*r['dd']) for r in o),flush=True);return o
SG=lambda f,a,b,c,d: G(f,'sg3',a)&G(f,'pg3',b)&G(f,'roce',c)&L(f,'de',d)&(np.nan_to_num(f['npos'])>0)
print('%-46s%s'%('','2019-26        | 2019-22       | 2023-26 (CAGR/worst fall)'))
print('NIFTY'.ljust(46)+' | '.join('%5.1f%%/%4.0f%%'%tuple(100*x for x in nifty(a,b)) for a,b in P3))
for minto in (1e7,5e7):
    print('-- min turnover Rs%dCr/day'%(minto/1e7))
    rep('EW all liquid stocks (benchmark)',score=lambda f:np.ones(N),mask=ALL,minto=minto,top=5000,regime=False,cost=0)
    rep('EW stocks passing strict fundamentals',score=lambda f:np.ones(N),mask=FUND,minto=minto,top=5000,regime=False,cost=0)
    rep('momentum only',score=mom,mask=ALL,minto=minto)
    rep('momentum, with-data only',score=mom,mask=HAS,minto=minto)
    for a,b,c,d in [(0.15,0.15,15,1.0),(0.10,0.0,12,1.5),(0.20,0.20,15,1.0),(0.15,0.0,15,1.0),(0.0,0.0,15,1.0),(0.25,0.25,20,0.5)]:
        rep('mom + sales3y>=%d%% profit3y>=%d%% ROCE>=%d D/E<=%.1f'%(a*100,b*100,c,d),score=mom,mask=lambda f,a=a,b=b,c=c,d=d:SG(f,a,b,c,d),minto=minto)
    rep('mom + strict, top 10',score=mom,mask=FUND,minto=minto,top=10)
    rep('mom + strict, top 30',score=mom,mask=FUND,minto=minto,top=30)
    rep('mom + strict, no trend filter',score=mom,mask=FUND,minto=minto,regime=False)
    rep('mom + strict, hold 3 months',score=mom,mask=FUND,minto=minto,hold=3)
    rep('mom + strict, hold 6 months',score=mom,mask=FUND,minto=minto,hold=6)
