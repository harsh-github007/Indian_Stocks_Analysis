import numpy as np,sys;sys.path.insert(0,'/tmp/claude-0/swing/bt')
z=np.load('/tmp/claude-0/swing/bt/arr.npz');V,D,S,R=z['V'],list(z['dates']),z['S'],z['R']
T=len(D);ME=[t for t in range(260,T-1) if D[t][5:7]!=D[t+1][5:7]]
keep=set()
for t in ME:
    med=np.median(V[t-59:t+1],axis=0); ok=(med>=1e7)&(R[t]>=20)
    keep|=set(S[ok])
open('/tmp/claude-0/swing/univ.txt','w').write('\n'.join(sorted(keep)))
print(len(keep))
