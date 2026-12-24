import pandas as pd,numpy as np
import workdir
from pathlib import Path
exec(Path(__file__).with_name('rulebt.py').read_text().split('for f,o,lab')[0])
dv=pd.read_pickle('deliv.pkl')
for f,o,lab in [('breakouts_d_all.pkl','rule_single_all.pkl','Single'),('dbl_all.pkl','rule_double_all.pkl','Double')]:
    X=run(f,o); B=pd.read_pickle(f); m=[]
    for r in B.itertuples():
        g=px[px.symbol==r.sym].sort_values('date')
        d=dv[dv.symbol==r.sym].set_index('date').reindex(g.date.values); q=d.qty.values; dq=d.dq.values; t=int(r.bi)
        pct=dq/q; base=np.nanmean(pct[t-50:t])
        m.append((r.sym,r.date,q[t]/np.nanmean(q[t-50:t]),pct[t]*100,base*100,g.turnover_rs.values[t-60:t].mean()/1e7))
    M=pd.DataFrame(m,columns=['sym','bdate','vm','dp','dp_avg','tv_cr']); X=X.merge(M,on=['sym','bdate']); X['dp_up']=X.dp-X.dp_avg
    X.to_pickle(o)
    def p(l,k): print(f"{lab:6s} {l:42s} n={len(k):3d} win={(k.ret>0).mean():4.0%} avg={k.ret.mean():+6.1%} med={k.ret.median():+6.1%}")
    p('all (no liquidity floor)',X)
    p('tiny (<₹1 Cr/day) only',X[X.tv_cr<1])
    for v in [1.5,2,3]:
        p(f'volume >= {v}x',X[X.vm>=v])
    for dd in [5,10,15]:
        p(f'delivery % >= avg +{dd} pts',X[X.dp_up>=dd])
    for v,dd in [(1.5,10),(2,10),(2,15),(3,10)]:
        p(f'volume >= {v}x AND delivery% >= avg+{dd}',X[(X.vm>=v)&(X.dp_up>=dd)])
    p('NOT (volume>=2x and deliv%+10)',X[~((X.vm>=2)&(X.dp_up>=10))])
