import pickle,numpy as np,json
from paths import ARR,need,out
dates,adj,to,raw=pickle.load(open(need('panel.pkl',made_by='python3 scripts/build.py'),'rb'))
S=sorted(adj);T=len(dates)
P=np.full((T,len(S)),np.nan,dtype=np.float32);R=P.copy();V=np.zeros((T,len(S)),dtype=np.float32)
for j,s in enumerate(S):
    a=adj[s];r=raw[s];v=to[s]
    P[:,j]=[x if x else np.nan for x in a];R[:,j]=[x if x else np.nan for x in r];V[:,j]=v
np.savez(out(*ARR),P=P,R=R,V=V,dates=np.array(dates),S=np.array(S))
print(P.shape, np.nanmedian(V[-1][V[-1]>0]))
