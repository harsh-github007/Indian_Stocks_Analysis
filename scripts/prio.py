import sys;sys.path.insert(0,'/tmp/claude-0/swing/bt')
from bt import *
lr=np.log(Pf[1:]/Pf[:-1]);lr=np.vstack([np.zeros((1,N)),lr])
cand=set()
for t in ME:
    f=F[t];vol=np.nanstd(lr[t-251:t+1],axis=0)*np.sqrt(252)
    ok=f['ok']&(f['med']>=1e7)
    for sc in (f['m12']/vol,f['m12'],f['m6']):
        sc=np.where(ok&~np.isnan(sc),sc,-np.inf);cand|=set(S[np.argsort(-sc)[:80]])
open('/tmp/claude-0/swing/prio.txt','w').write('\n'.join(sorted(cand)));print(len(cand))
