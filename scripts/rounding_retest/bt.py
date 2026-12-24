import pandas as pd,numpy as np,itertools
import workdir
px=pd.read_pickle('px.pkl'); br=pd.read_pickle('breakouts.pkl')
dv=pd.read_pickle('deliv.pkl')
px=px.merge(dv,on=['date','symbol'],how='left')
G={s:g.sort_values('date').reset_index(drop=True) for s,g in px.groupby('symbol')}
nb=G['NIFTYBEES'].set_index('date').adj_close
ZONE=1.03; FAIL=0.95
def delivmult(g,t):
    dq=g.dq.values; qty=g.qty.values
    base=np.nanmean(dq[max(0,t-50):t]); bq=np.nanmean(qty[max(0,t-50):t])
    return dq[t]/base if base>0 else np.nan, qty[t]/bq if bq>0 else np.nan
recs=[]
for r in br.itertuples():
    g=G[r.sym]; c=g.adj_close.values; h=g.ahigh.values; l=g.alow.values; o=g.aopen.values; d=g.date.values; n=len(g)
    R=r.rim; t=r.bi
    dm,vm=delivmult(g,t)
    rec=dict(sym=r.sym,bdate=r.date,L=r.L,rim=R,bottom=r.bottom,depth=r.depth,r2=r.r2,dm=dm,vm=vm,state='open',ent=None)
    peak=c[t]; ranup=False; touch=None; i=t+1
    while i<n and i<=t+60:
        if c[i]<R*FAIL: rec['state']='failed'; rec['faildate']=d[i]; break
        if h[i]>=R*1.05: ranup=True
        if ranup and touch is None and l[i]<=R*ZONE: touch=i; rec['touchdate']=d[i]
        if touch is not None and i>touch-1 and c[i]>h[i-1] and c[i]>=R*0.99 and i<=touch+10:
            rec['state']='retest_confirmed'; rec['ci']=i; rec['cdate']=d[i]; break
        if touch is not None and i>touch+10: rec['state']='touch_no_bounce'; break
        i+=1
    else:
        if i>t+60: rec['state']='no_retest'
    if rec['state']=='retest_confirmed':
        e=rec['ci']+1
        if e<n:
            rec['ent']=e; rec['edate']=d[e]; rec['epx']=o[e]
    recs.append(rec)
X=pd.DataFrame(recs); X.to_pickle('events.pkl')
print(X.state.value_counts())
def sim(row,mode,maxh):
    g=G[row.sym]; c=g.adj_close.values; h=g.ahigh.values;o=g.aopen.values;d=g.date.values;n=len(g)
    e=int(row.ent); E=row.epx; R=row.rim; tgt=R+(R-row.bottom); pk=E
    for j in range(e,min(n,e+maxh)):
        if mode=='target' and h[j]>=tgt: return max(tgt,o[j])/E-1,j-e,d[j],'target'
        pk=max(pk,c[j])
        if c[j]<R*0.93: x=o[j+1] if j+1<n else c[j]; return x/E-1,j-e,d[min(j+1,n-1)],'stop'
        if mode=='trail' and c[j]<0.8*pk and j>e: x=o[j+1] if j+1<n else c[j]; return x/E-1,j-e,d[min(j+1,n-1)],'trail'
    j=min(n,e+maxh)-1
    return c[j]/E-1,j-e,d[j],('time' if j<n-1 else 'open')
E2=X[X.ent.notna()].copy()
for mode,maxh in [('target',250),('trail',500),('hold',120),('hold',250)]:
    out=[sim(r,mode,maxh) for r in E2.itertuples()]
    E2[f'{mode}{maxh}']=[o[0] for o in out]; E2[f'{mode}{maxh}_days']=[o[1] for o in out]; E2[f'{mode}{maxh}_x']=[o[3] for o in out]
    E2[f'{mode}{maxh}_xd']=[o[2] for o in out]
E2.to_pickle('trades.pkl')
def nifty(a,b):
    try: return nb.asof(b)/nb.asof(a)-1
    except: return np.nan
for col in ['target250','trail500','hold120','hold250']:
    k=E2[E2[col+'_x']!='open']
    nf=[nifty(a,b) for a,b in zip(k.edate,k[col+'_xd'])]
    print(f"{col}: n={len(k)} win={ (k[col]>0).mean():.0%} avg={k[col].mean():+.1%} med={k[col].median():+.1%} days={k[col+'_days'].mean():.0f} nifty_same={np.nanmean(nf):+.1%}")
