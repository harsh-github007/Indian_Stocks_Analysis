import pandas as pd,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
X=pd.read_pickle('trades_daily.pkl')
fig,axs=plt.subplots(2,1,figsize=(12,10))
for ax,(en,tr,title) in zip(axs,[('breakout',.40,'Buy on breakout, 40% trailing stop'),('retest',.30,'Buy after retest, 30% trailing stop')]):
    k=X[(X.entry==en)&(X.trail==tr)].copy(); k['yr']=k.edate.str[:4].astype(int)
    yrs=range(2016,2027)
    y=pd.DataFrame(index=yrs)
    y['win']=k[k.ret>0].groupby('yr').size(); y['lose']=k[k.ret<=0].groupby('yr').size()
    y['avg']=k.groupby('yr').ret.mean(); y['nif']=k.groupby('yr').nifty.mean(); y['loss']=k[k.ret<=0].groupby('yr').ret.mean(); y['gain']=k[k.ret>0].groupby('yr').ret.mean()
    y[['win','lose']]=y[['win','lose']].fillna(0)
    ax.bar(y.index,y.win,color='#66bb6a',label='Shares that made money (count)')
    ax.bar(y.index,-y.lose,color='#ef5350',label='Failed shares (count, shown below 0)')
    for xi,w,l in zip(y.index,y.win,y.lose):
        if w: ax.text(xi,w+0.15,int(w),ha='center',fontsize=8,color='#2e7d32')
        if l: ax.text(xi,-l-0.7,int(l),ha='center',fontsize=8,color='#c62828')
    m=max(y.win.max(),y.lose.max())+2; ax.set_ylim(-m,m); ax.set_ylabel('Number of shares bought'); ax.axhline(0,color='k',lw=0.6)
    a2=ax.twinx(); lim=max(100,np.nanmax(np.abs(y[['avg','nif','loss']].values))*100*1.1); a2.set_ylim(-lim,lim)
    a2.plot(y.index,y.avg*100,'-o',color='#1565c0',lw=2,label='Avg return, all shares bought')
    a2.plot(y.index,y.nif*100,'-s',color='#ff8f00',lw=2,label='Nifty 50 over same holding days')
    a2.plot(y.index,y.loss*100,'--v',color='#b71c1c',lw=1.5,label='Avg loss of failed shares')
    for xi,v in zip(y.index,y.avg):
        if v==v: a2.text(xi+0.12,v*100+5,f'{v*100:+.0f}%',fontsize=8,color='#1565c0')
    for xi,v in zip(y.index,y.loss):
        if v==v: a2.text(xi+0.12,v*100-9,f'{v*100:.0f}%',fontsize=8,color='#b71c1c')
    a2.set_ylabel('Return %')
    los=k[k.ret<=0]
    ax.set_title(f'{title}: {len(k)} bought, {(k.ret>0).sum()} made money, {len(los)} failed (avg loss {los.ret.mean()*100:.0f}%). All trades avg {k.ret.mean()*100:+.1f}% vs Nifty {k.nifty.mean()*100:+.1f}%',fontsize=10)
    h1,l1=ax.get_legend_handles_labels(); h2,l2=a2.get_legend_handles_labels(); a2.legend(h1+h2,l1+l2,fontsize=8,loc='upper left',ncol=2)
    ax.set_xticks(list(yrs))
fig.suptitle('Rounding bottom on daily candles, all NSE shares, by year of purchase. Trades still open are valued at 27 Nov 2026 close',fontsize=10)
plt.tight_layout(); plt.savefig('/mnt/project-files/trading-journal/swing/rounding_retest/strict/yearly_bought_vs_nifty.png',dpi=130)
