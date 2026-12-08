import pandas as pd,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
px=pd.read_pickle('px.pkl'); B=pd.read_pickle('breakouts_d.pkl').sort_values('date').reset_index(drop=True)
X=pd.read_pickle('trades_daily.pkl'); X=X[(X.entry=='breakout')&(X.trail==.4)].set_index(['sym','bdate']).ret
OUT='/mnt/project-files/trading-journal/swing/rounding_retest/strict/'
per=20
for p in range(0,len(B),per):
    sub=B.iloc[p:p+per]; fig,axs=plt.subplots(5,4,figsize=(18,17)); axs=axs.ravel()
    for a in axs[len(sub):]: a.axis('off')
    for a,r in zip(axs,sub.itertuples()):
        g=px[px.symbol==r.sym].sort_values('date').reset_index(drop=True)
        s=max(0,r.w0-15); e=min(len(g),r.bi+40); k=g.iloc[s:e]; x=np.arange(s,e)
        up=k.adj_close>=k.aopen; col=np.where(up,'#26a69a','#ef5350')
        a.axvspan(r.w0,r.bi,color='#fff3cd',alpha=0.6)
        a.vlines(x,k.alow,k.ahigh,color=col,lw=0.5)
        a.bar(x,(k.adj_close-k.aopen).abs().clip(lower=k.adj_close*0.002),bottom=np.minimum(k.adj_close,k.aopen),color=col,width=0.8)
        a.axhline(r.rim,color='#d62728',lw=1); a.axvline(r.bi,color='#1565c0',lw=0.8,ls='--')
        ret=X.get((r.sym,r.date),np.nan)
        a.set_title(f"{r.sym}  breakout {r.date}  base {round(r.L/21)}m  result {ret*100:+.0f}%",fontsize=9,color=('#2e7d32' if ret>0 else '#c62828'))
        a.set_xticks([]); a.tick_params(labelsize=6)
    fig.suptitle(f'Rounding bottoms found on daily candles ({p+1}-{p+len(sub)} of {len(B)}). Shaded = base, red line = rim, dashed = breakout day. Result = buy on breakout, 40% trailing stop',fontsize=11)
    plt.tight_layout(rect=[0,0,1,0.97]); plt.savefig(OUT+f'all_bottoms_{p//per+1}.png',dpi=85); plt.close()
print(len(B))
