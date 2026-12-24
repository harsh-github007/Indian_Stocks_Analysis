import pandas as pd,numpy as np,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import workdir
px=pd.read_pickle('px.pkl'); B=pd.read_pickle(sys.argv[1]); out=sys.argv[2]; sel=B.sample(min(12,len(B)),random_state=int(sys.argv[3])) if len(sys.argv)>3 else B.tail(12)
fig,axs=plt.subplots(3,4,figsize=(16,9)); axs=axs.ravel()
for a,r in zip(axs,sel.itertuples()):
    g=px[px.symbol==r.sym].sort_values('date').reset_index(drop=True)
    s=max(0,r.w0-60); e=min(len(g),r.bi+60); k=g.iloc[s:e]
    a.plot(range(s,e),k.adj_close,lw=1,color='#1f4e79'); a.axhline(r.rim,color='r',lw=1); a.axvline(r.bi,color='g',lw=0.8); a.axvline(r.w0,color='gray',lw=0.6,ls=':')
    a.set_title(f"{r.sym} {r.date} L{r.L}",fontsize=9); a.tick_params(labelsize=6)
plt.tight_layout(); plt.savefig(out,dpi=80)
