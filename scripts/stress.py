import sys;sys.path.insert(0,'/tmp/claude-0/swing/bt')
from bt4 import *
import random
NP=lambda f: np.nan_to_num(f['npos'])>0
GROW=lambda f:G(f,'sg1',0.15)&NP(f)
def fmt(r): return '%5.1f%%/%4.0f%%'%(100*r['cagr'],100*r['dd'])
for name,m,minto in [('A momentum only, Rs5Cr',ALL,5e7),('B momentum + sales1y>=15% & profit, Rs1Cr',GROW,1e7)]:
    print('==',name)
    base=run2(score=mom,mask=m,minto=minto,start='2016')
    print('base 2016-26',fmt(base))
    print('cost 1.2%% round trip',fmt(run2(score=mom,mask=m,minto=minto,cost=0.012,start='2016')))
    print('cost 2%% round trip',fmt(run2(score=mom,mask=m,minto=minto,cost=0.02,start='2016')))
    # yearly returns
    yr={}
    for (d,pr,p) in base['rets']: yr[d[:4]]=yr.get(d[:4],1)*(1+pr)
    ny={}
    for y in sorted(yr):
        idx=[t for t in ME if D[t][:4]==y];ny[y]=NI[idx[-1]]/NI[[t for t in ME if D[t][:4]<y][-1]]-1 if y>'2016' else NI[idx[-1]]/NI[idx[0]]-1
    print('year: model vs nifty',' '.join('%s %+.0f%%/%+.0f%%'%(y[2:],100*(v-1),100*ny[y]) for y,v in sorted(yr.items())))
    # remove best 10 months
    rs=sorted(base['rets'],key=lambda x:-x[1]);eq=np.prod([1+x[1] for x in rs[10:]]);print('without best 10 months: CAGR %.1f%%'%(100*(eq**(12/len(rs))-1)))
    # random half of picks (bootstrap 200)
    cg=[]
    for k in range(200):
        random.seed(k);eq=1
        for (d,pr,p) in base['rets']:
            if not p: continue
            t=[x for x in ME if D[x]==d][0];u=ME[ME.index(t)+1];q=random.sample(p,max(1,len(p)//2))
            eq*=1+np.nanmean(Pf[min(u+1,T-1),q]/Pf[t+1,q]-1)-0.006*0.4
        cg.append(eq**(12/len(base['rets']))-1)
    cg=np.array(cg);print('random half of picks x200: CAGR median %.1f%%, 5th pct %.1f%%, worst %.1f%%'%(100*np.median(cg),100*np.percentile(cg,5),100*cg.min()))
    # top-ranked 21-40 instead of 1-20 (is rank meaningful?)
    sc2=lambda f: np.where(np.argsort(np.argsort(-np.nan_to_num(np.where(f['ok']&(f['med']>=minto)&m(f),f['m12r'],-np.inf),nan=-np.inf)))>=20,f['m12r'],-np.inf)
    print('ranks 21-40 instead',fmt(run2(score=sc2,mask=m,minto=minto,start='2016')))
