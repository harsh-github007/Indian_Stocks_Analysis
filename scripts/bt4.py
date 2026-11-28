import sys,pickle;sys.path.insert(0,'/tmp/claude-0/swing/bt')
from bt import *
FF=pickle.load(open('/tmp/claude-0/swing/ffeat.pkl','rb'))
ETF=np.isin(S,json.load(open('/tmp/claude-0/swing/alias.json'))['etf'])
for t in ME: F[t].update(FF[t]); F[t]['ok']=F[t]['ok']&~ETF
def run2(score,mask,top=20,minto=5e7,regime=True,cost=0.006,start='2016',end='2027',hold=1,ret_picks=False):
    eq=1.0;curve=[];rets=[];hold_set=set();k0=0
    idx=[k for k in range(len(ME)-1) if start<=D[ME[k]][:4]<end]
    for n,k in enumerate(idx):
        t,u=ME[k],ME[k+1];f=F[t]
        if n%hold==0:
            ok=f['ok']&(f['med']>=minto)&mask(f)
            sc=np.where(ok,score(f),-np.inf);sc[np.isnan(sc)]=-np.inf
            pick=[j for j in np.argsort(-sc)[:top] if sc[j]>-np.inf]
            if regime and NI[t]<ma200[t]: pick=[]
            new=set(pick);turn=len(new^hold_set)/max(top,1)/2;hold_set=new
        else: turn=0
        p=list(hold_set)
        pr=np.nanmean(Pf[min(u+1,T-1),p]/Pf[t+1,p]-1) if p else 0.0
        if p and len(p)<top and top<1000: pr=pr*len(p)/top   # unfilled slots stay in cash
        pr-=turn*cost;eq*=1+pr;curve.append(eq);rets.append((D[t],pr,p))
    c=np.array(curve);yrs=len(c)/12
    return dict(cagr=eq**(1/yrs)-1,dd=(c/np.maximum.accumulate(c)-1).min(),rets=rets,curve=c)
G=lambda f,k,v: np.nan_to_num(f[k],nan=-9)>=v
L=lambda f,k,v: np.nan_to_num(f[k],nan=99)<=v
HAS=lambda f: ~np.isnan(f['sg1'])
FUND=lambda f: G(f,'sg3',0.15)&G(f,'pg3',0.15)&G(f,'roce',15)&L(f,'de',1.0)&(np.nan_to_num(f['npos'])>0)
FUNDL=lambda f: G(f,'sg3',0.10)&G(f,'roce',12)&L(f,'de',1.5)&(np.nan_to_num(f['npos'])>0)
QUAL=lambda f: G(f,'roce',20)&L(f,'de',0.5)&G(f,'sg3',0.10)
ALL=lambda f: np.ones(N,bool)
mom=lambda f: f['m12r']
def rep(name,**kw):
    o=[run2(start=a,end=b,**kw) for a,b in [('2016','2027'),('2016','2021'),('2021','2027')]]
    print('%-44s'%name+' | '.join('%5.1f%%/%4.0f%%'%(100*r['cagr'],100*r['dd']) for r in o),flush=True)
    return o
if __name__=='__main__':
    print('%-44s%s'%('', 'all 2016-26     | 2016-20       | 2021-26  (CAGR/worst fall)'))
    print('NIFTY'.ljust(44)+' | '.join('%5.1f%%/%4.0f%%'%tuple(100*x for x in nifty(a,b)) for a,b in [('2016','2027'),('2016','2021'),('2021','2027')]))
    for minto in (1e7,5e7):
        print('-- min turnover Rs%dCr/day'%(minto/1e7))
        rep('momentum only, all stocks',score=mom,mask=ALL,minto=minto)
        rep('momentum only, stocks with results data',score=mom,mask=HAS,minto=minto)
        rep('momentum + growth/ROCE/debt (strict)',score=mom,mask=FUND,minto=minto)
        rep('momentum + growth/ROCE/debt (loose)',score=mom,mask=FUNDL,minto=minto)
        rep('momentum + quality (ROCE20, low debt)',score=mom,mask=QUAL,minto=minto)
        rep('fundamentals only: top sales growth (strict)',score=lambda f:f['sg3'],mask=FUND,minto=minto,regime=False)
        rep('fundamentals only + trend filter',score=lambda f:f['sg3'],mask=FUND,minto=minto)
        rep('mom + strict, top 10',score=mom,mask=FUND,minto=minto,top=10)
        rep('mom + strict, quarterly rebalance',score=mom,mask=FUND,minto=minto,hold=3)
        rep('mom + strict, no trend filter',score=mom,mask=FUND,minto=minto,regime=False)
