import pandas as pd,numpy as np,matplotlib,sys; matplotlib.use('Agg'); import matplotlib.pyplot as plt
px=pd.read_pickle('px.pkl'); dv=pd.read_pickle('deliv.pkl')
X=pd.read_pickle('spk_all.pkl'); W=pd.read_pickle('spk_watch.pkl')
def sheet(items,title,out):
    fig,axs=plt.subplots(3,4,figsize=(18,11)); axs=axs.ravel()
    for a in axs[len(items):]: a.axis('off')
    for a,(sym,spike,low,sig) in zip(axs,items):
        g=px[px.symbol==sym].sort_values('date').merge(dv,on=['date','symbol'],how='left').reset_index(drop=True)
        f=g.close.iloc[-1]/g.adj_close.iloc[-1]
        for c in ['aopen','ahigh','alow','adj_close']: g[c]=g[c]*f
        g['m50']=g.adj_close.rolling(50).mean(); g['m200']=g.adj_close.rolling(200).mean()
        k=g.iloc[-170:].reset_index(drop=True); x=np.arange(len(k)); col=np.where(k.adj_close>=k.aopen,'#26a69a','#ef5350')
        a.vlines(x,k.alow,k.ahigh,color=col,lw=.6); a.bar(x,(k.adj_close-k.aopen).abs().clip(lower=k.adj_close*.002),bottom=np.minimum(k.adj_close,k.aopen),color=col,width=.8)
        a.plot(x,k.m50,color='#e69f00',lw=1); a.plot(x,k.m200,color='#1565c0',lw=1)
        dl=list(k.date)
        for dd,cc,mk in [(spike,'#1565c0','v'),(low,'k','^'),(sig,'#d62728','^')]:
            if dd in dl: i=dl.index(dd); a.scatter([i],[k.alow[i]*0.97 if mk=='^' else k.ahigh[i]*1.03],marker=mk,color=cc,s=40,zorder=5)
        b=a.twinx(); b.bar(x,k.qty,color='#9e9e9e',alpha=.35,width=.8); b.set_ylim(0,k.qty.max()*4); b.set_yticks([])
        a.set_title(f"{sym}  close {g.close.iloc[-1]:.1f}",fontsize=9); a.set_xticks([]); a.tick_params(labelsize=6)
    fig.suptitle(title,fontsize=11); plt.tight_layout(rect=[0,0,1,.96]); plt.savefig(out,dpi=85); plt.close()
sig=['LTFOODS','BALRAMCHIN','KITEX','LIBERTSHOE','FOSECOIND','ANDHRSUGAR','TINNARUBR','VADILALIND','DELTACORP','MASTERTR']
it=[]
for s in sig:
    r=X[(X.sym==s)].sort_values('sig_date').iloc[-1]; it.append((s,r.spike,r.low_date,r.sig_date))
sheet(it,'RALLY STARTED (signal 19 Nov - 3 Dec): blue v = volume spike, black ^ = pullback low, red ^ = signal day. Orange 50 DMA, blue 200 DMA, grey = volume','/mnt/project-files/trading-journal/swing/rounding_retest/spike_signals_2026-12-03.png')
wl=['NEULANDLAB','PINELABS','DIFFNKG','NPST','ARTEMISMED','RAYMONDREL','VTL','NRBBEARING','ELGIEQUIP','AEROFLEX','PURVA','BALAMINES']
it=[]
for s in wl:
    r=W[W.sym==s].iloc[-1]; it.append((s,r.spike,r.low_date,None))
sheet(it,'WATCH (spike + quiet pullback done, near 50 DMA, waiting for a volume rally day): blue v = spike, black ^ = pullback low','/mnt/project-files/trading-journal/swing/rounding_retest/spike_watch_2026-12-03.png')
