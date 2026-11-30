import pandas as pd,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT='/mnt/project-files/trading-journal/swing/rounding_retest/strict/'
import os; os.makedirs(OUT,exist_ok=True)
px=pd.read_pickle('px.pkl'); dv=pd.read_pickle('deliv.pkl'); px=px.merge(dv,on=['date','symbol'],how='left')
B=pd.read_pickle('breakouts_d.pkl'); F=pd.read_pickle('forming_d.pkl')
from report import levels
sel=[(r,'breakout') for r in B[B.sym.isin(['NEULANDLAB','IIFL','COFORGE','SONACOMS'])&(B.date>='2026-01-01')].itertuples()]+[(r,'forming') for r in F.itertuples()]
rows=[]
for r,kind in sel:
    g=px[px.symbol==r.sym].sort_values('date').reset_index(drop=True); f=g.close.iloc[-1]/g.adj_close.iloc[-1]
    g['c']=g.adj_close*f; g['high']=g.ahigh*f; g['low']=g.alow*f
    rim=r.rim*f if kind=='breakout' else r.rim; price=g.close.iloc[-1]
    sup,res=levels(g,price,rim); bot=g.c.iloc[r.w0:r.bi].min(); tgt=rim+(rim-bot)
    s=max(0,r.w0-20); k=g.iloc[s:].reset_index(drop=True); x=np.arange(len(k)); w0=r.w0-s; bi=r.bi-s
    fig,(a1,a2)=plt.subplots(2,1,figsize=(11,6.5),sharex=True,gridspec_kw={'height_ratios':[3,1]})
    a1.axvspan(w0,bi,color='#fff3cd',alpha=0.6,label='Rounding base')
    seg=k.c.values[w0:bi]; xx=np.arange(len(seg)); A=np.polyfit(xx,seg,2); a1.plot(xx+w0,np.polyval(A,xx),color='#e67e22',lw=2,ls='--',label='U fit')
    k['open_']=k.aopen*f
    up=k.c>=k.open_; col=np.where(up,'#26a69a','#ef5350')
    a1.vlines(x,k.low,k.high,color=col,lw=0.7)
    a1.bar(x,(k.c-k.open_).abs().clip(lower=k.c*0.001),bottom=np.minimum(k.c,k.open_),color=col,width=0.75,label='Daily candles')
    a1.axhline(rim,color='#d62728',lw=1.6,label=f'Rim / resistance {rim:.0f}')
    if kind=='breakout': a1.axhline(rim*0.93,color='#d62728',lw=0.8,ls=':',label=f'Stop {rim*0.93:.0f}'); a1.scatter([bi],[k.c[bi]],marker='^',color='#d62728',s=70,zorder=5,label=f'Breakout {r.date}')
    for i,v in enumerate(sup): a1.axhline(v,color='#2ca02c',lw=0.8,ls='--'); a1.text(x[-1]+2,v,f'S{i+1} {v:.0f}',color='#2ca02c',fontsize=8,va='center')
    for i,v in enumerate(res): a1.axhline(v,color='#9467bd',lw=0.8,ls='--'); a1.text(x[-1]+2,v,f'R{i+1} {v:.0f}',color='#9467bd',fontsize=8,va='center')
    a1.set_title(f"{r.sym}: {'breakout '+r.date if kind=='breakout' else 'base forming, not broken out'}  close {price:.1f} ({price/rim-1:+.1%} vs rim)",fontsize=11)
    a1.legend(fontsize=7,loc='upper left'); a1.grid(alpha=0.25)
    dq=k.dq.fillna(0); a2.bar(x,dq/1e3,color=col,width=0.9); a2.plot(x,dq.rolling(50).mean()/1e3,color='#e69f00'); a2.set_ylabel('Delivery qty (000)',fontsize=8)
    t=list(range(0,len(k),max(1,len(k)//8))); a2.set_xticks(t); a2.set_xticklabels([k.date[i][2:7] for i in t],fontsize=8)
    plt.tight_layout(); plt.savefig(OUT+f'{r.sym}.png',dpi=110); plt.close()
    dm=np.nan
    if kind=='breakout':
        d=g.dq.values; dm=d[r.bi]/np.nanmean(d[r.bi-50:r.bi])
    rows.append(dict(sym=r.sym,kind=kind,breakout=r.date if kind=='breakout' else '',base_months=round(r.L/21),rim=round(rim,1),close=price,vs_rim=price/rim-1,
        lowest_since=(g.c.iloc[r.bi+1:].min()/rim-1) if kind=='breakout' and len(g)>r.bi+1 else np.nan,deliv_mult=dm,stop=round(rim*0.93,1),target=round(tgt,1),S=' / '.join(f'{v:.0f}' for v in sup),R=' / '.join(f'{v:.0f}' for v in res)))
T=pd.DataFrame(rows); print(T.round(3).to_string()); T.to_csv(OUT+'live_daily_2026-11-27.csv',index=False)
