import numpy as np
from paths import ARR,need,out
z=np.load(need(*ARR,made_by='python3 scripts/from_dataset.py'));V,D,S,R=z['V'],list(z['dates']),z['S'],z['R']
T=len(D);ME=[t for t in range(260,T-1) if D[t][5:7]!=D[t+1][5:7]]
keep=set()
for t in ME:
    med=np.median(V[t-59:t+1],axis=0); ok=(med>=1e7)&(R[t]>=20)
    keep|=set(S[ok])
open(out('univ.txt'),'w').write('\n'.join(sorted(keep)))
print(len(keep))
