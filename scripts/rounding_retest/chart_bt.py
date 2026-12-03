import pandas as pd,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
T=pd.read_pickle('trades2.pkl'); k=T.copy(); k['yr']=k.edate.str[:4]
y=k.groupby('yr').agg(n=('hold250','size'),win=('hold250',lambda x:(x>0).mean()),avg=('hold250','mean'),med=('hold250','median'))
fig,ax=plt.subplots(figsize=(10,4.5))
cols=['#2e7d32' if v>0 else '#c62828' for v in y.avg]
ax.bar(y.index,y.avg*100,color=cols)
for i,(a,n,w) in enumerate(zip(y.avg,y.n,y.win)): ax.text(i,a*100+(1.5 if a>0 else -4),f'{n} trades\n{w:.0%} win',ha='center',fontsize=8)
ax.axhline(0,color='k',lw=0.8); ax.set_ylabel('Average return per trade, %')
ax.set_title('Rounding-bottom breakout, buy after retest, hold up to 1 year, stop close <7% under rim\nAll NSE shares (>=Rs1 Cr/day), by year of entry. Trades still open are valued at 27 Nov 2026 close',fontsize=10)
ax.grid(axis='y',alpha=0.3); plt.tight_layout(); plt.savefig('/mnt/project-files/trading-journal/swing/rounding_retest/backtest_by_year.png',dpi=120)
print(y.round(3)); print('1L per trade total profit', (k.hold250*1e5).sum().round(), 'trades',len(k))
o=T[T.hold250_x=='open']; print('open now',len(o), o.hold250.mean())
