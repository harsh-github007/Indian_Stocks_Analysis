import numpy as np
z=np.load('/tmp/claude-0/swing/bt/bse.npz');V,R,ONLY,codes=z['V'],z['R'],z['ONLY'],z['codes']
D=list(np.load('/tmp/claude-0/swing/bt/arr.npz')['dates']);T=len(D)
ME=[t for t in range(260,T-1) if D[t][5:7]!=D[t+1][5:7]]
keep=set()
for t in ME:
    med=np.median(V[t-59:t+1],0);keep|=set(codes[ONLY[t]&(med>=1e6)&(R[t]>=20)])
open('/tmp/claude-0/swing/bseuniv.txt','w').write('\n'.join(sorted(keep)));print(len(keep))
