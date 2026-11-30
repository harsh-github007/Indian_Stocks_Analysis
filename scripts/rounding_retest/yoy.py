import pandas as pd,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
X=pd.read_pickle('trades_daily.pkl'); X=X[~X.bad]
fig,axs=plt.subplots(2,1,figsize=(11,8.5))
for ax,(en,tr,title) in zip(axs,[('breakout',.40,'Buy on breakout, 40% trailing stop'),('retest',.30,'Buy after retest, 30% trailing stop')]):
    k=X[(X.entry==en)&(X.trail==tr)].copy(); k['yr']=k.edate.str[:4].astype(int)
    y=k.groupby('yr').agg(n=('ret','size'),avg=('ret','mean'),nif=('nifty','mean'),win=('ret',lambda s:(s>0).mean()))
    y=y.reindex(range(2015,2027)).fillna({'n':0})
    b=ax.bar(y.index,y.n,color='#c9d6e3',label='Shares bought (count)'); ax.set_ylabel('Shares bought'); ax.set_ylim(0,max(y.n)*1.35)
    for xi,n in zip(y.index,y.n): 
        if n: ax.text(xi,n+0.2,int(n),ha='center',fontsize=8,color='#555')
    a2=ax.twinx()
    a2.plot(y.index,y.avg*100,'-o',color='#1f77b4',lw=2,label='Avg return per share (strategy)')
    a2.plot(y.index,y.nif*100,'-s',color='#ff7f0e',lw=2,label='Nifty 50 over same holding days')
    a2.axhline(0,color='k',lw=0.6); a2.set_ylabel('Return %')
    for xi,v in zip(y.index,y.avg):
        if v==v: a2.text(xi,v*100+4,f'{v*100:+.0f}%',ha='center',fontsize=8,color='#1f77b4')
    tot=k.ret.mean()*100; tn=k.nifty.mean()*100
    ax.set_title(f'{title}: {len(k)} trades, avg {tot:+.1f}% vs Nifty {tn:+.1f}%, win {(k.ret>0).mean():.0%}  (by year of purchase)',fontsize=10)
    h1,l1=ax.get_legend_handles_labels(); h2,l2=a2.get_legend_handles_labels(); a2.legend(h1+h2,l1+l2,fontsize=8,loc='upper left')
    ax.set_xticks(range(2015,2027))
fig.suptitle('Rounding bottom (daily candles), all NSE shares 2015-2026. 2025-26 trades partly still open (valued at 27 Nov 2026)',fontsize=10)
plt.tight_layout(); plt.savefig('/mnt/project-files/trading-journal/swing/rounding_retest/strict/yearly_bought_vs_nifty.png',dpi=130)
print(y)
