import sys;sys.path.insert(0,'/tmp/claude-0/swing/bt')
from bt4 import *
NP=lambda f: np.nan_to_num(f['npos'])>0
SG=lambda f,a,b,c,d: G(f,'sg3',a)&G(f,'pg3',b)&G(f,'roce',c)&L(f,'de',d)&NP(f)
M={
 'momentum only':ALL,
 'mom, stocks with results data':HAS,
 'mom + no loss, D/E<=2 (avoid junk)':lambda f:NP(f)&L(f,'de',2.0),
 'mom + sales1y>=15%, profit>0':lambda f:G(f,'sg1',0.15)&NP(f),
 'mom + margins up, sales1y>=10%':lambda f:G(f,'dopm',0)&G(f,'sg1',0.10)&NP(f),
 'mom + improving (sales1y20,profit up,ROCE up)':lambda f:G(f,'sg1',0.20)&G(f,'pg1',0.0)&G(f,'droce',0)&NP(f)&L(f,'de',1.5),
 'mom + strict (3y sales&profit15,ROCE15,D/E1)':FUND,
 'mom + 3y sales15, ROCE15, D/E1':lambda f:SG(f,0.15,-9,15,1.0),
}
per=[('2019','2027'),('2019','2023'),('2023','2027'),('2016','2027')]
print('%-48s%s'%('','2019-26       | 2019-22       | 2023-26       | 2016-26 (CAGR/worst fall)'))
print('NIFTY'.ljust(48)+' | '.join('%5.1f%%/%4.0f%%'%tuple(100*x for x in nifty(a,b)) for a,b in per))
for minto in (1e7,5e7):
    print('-- min turnover Rs%dCr/day, top 20, monthly, cash when Nifty<200DMA'%(minto/1e7))
    o=[run2(score=lambda f:np.ones(N),mask=ALL,minto=minto,top=5000,regime=False,cost=0,start=a,end=b) for a,b in per]
    print('EW all liquid stocks'.ljust(48)+' | '.join('%5.1f%%/%4.0f%%'%(100*r['cagr'],100*r['dd']) for r in o))
    for k,m in M.items():
        o=[run2(score=mom,mask=m,minto=minto,start=a,end=b) for a,b in per]
        print(k.ljust(48)+' | '.join('%5.1f%%/%4.0f%%'%(100*r['cagr'],100*r['dd']) for r in o),flush=True)
