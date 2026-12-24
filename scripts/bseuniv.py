import numpy as np
from paths import ARR,BSE,need,out
z=np.load(need(*BSE,made_by='python3 scripts/bse_from_dataset.py'));V,R,ONLY,codes=z['V'],z['R'],z['ONLY'],z['codes']
D=list(np.load(need(*ARR,made_by='python3 scripts/from_dataset.py'))['dates']);T=len(D)
ME=[t for t in range(260,T-1) if D[t][5:7]!=D[t+1][5:7]]
keep=set()
for t in ME:
    med=np.median(V[t-59:t+1],0);keep|=set(codes[ONLY[t]&(med>=1e6)&(R[t]>=20)])
open(out('bseuniv.txt'),'w').write('\n'.join(sorted(keep)));print(len(keep))
