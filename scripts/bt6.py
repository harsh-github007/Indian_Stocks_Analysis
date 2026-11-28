import sys;sys.path.insert(0,'/tmp/claude-0/swing/bt')
from bt5 import rep,G,L,mom,ALL,FUND,HAS,N,np,nifty,P3,run2
NP=lambda f: np.nan_to_num(f['npos'])>0
masks={
 'turnaround/improving: sales1y>=20%, profit up, ROCE up':lambda f:G(f,'sg1',0.20)&G(f,'pg1',0.0)&G(f,'droce',0)&NP(f)&L(f,'de',1.5),
 'improving + ROCE>=12':lambda f:G(f,'sg1',0.20)&G(f,'pg1',0.0)&G(f,'droce',0)&NP(f)&L(f,'de',1.0)&G(f,'roce',12),
 'sales1y>=15% & profit positive':lambda f:G(f,'sg1',0.15)&NP(f),
 'profit positive & D/E<=1':lambda f:NP(f)&L(f,'de',1.0),
 'avoid only junk: loss or D/E>2':lambda f:NP(f)&L(f,'de',2.0),
 'margins up & sales1y>=10%':lambda f:G(f,'dopm',0)&G(f,'sg1',0.10)&NP(f),
}
for minto in (1e7,5e7):
    print('-- min turnover Rs%dCr/day'%(minto/1e7))
    rep('EW all liquid stocks (benchmark)',score=lambda f:np.ones(N),mask=ALL,minto=minto,top=5000,regime=False,cost=0)
    rep('EW strict-fundamentals stocks',score=lambda f:np.ones(N),mask=FUND,minto=minto,top=5000,regime=False,cost=0)
    rep('momentum only',score=mom,mask=ALL,minto=minto)
    for k,m in masks.items(): rep('mom + '+k,score=mom,mask=m,minto=minto)
