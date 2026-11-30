import pandas as pd,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT='/mnt/project-files/trading-journal/swing/rounding_retest/'
px=pd.read_pickle('px.pkl'); dv=pd.read_pickle('deliv.pkl'); px=px.merge(dv,on=['date','symbol'],how='left')
L=pd.read_pickle('live.pkl'); I=pd.read_pickle('idx.pkl')
SECT={'KRONOX':('Specialty chemicals','Nifty Chemicals'),'IGPL':('Commodity chemicals','Nifty Chemicals'),'JGCHEM':('Commodity chemicals','Nifty Chemicals'),
'GMMPFAUDLR':('Industrial products','Nifty Capital Goods'),'ALICON':('Auto components','Nifty Auto'),'ANTHEM':('Pharma CRDMO','Nifty Pharma'),
'UFLEX':('Packaging films','Nifty Smallcap 250'),'ISGEC':('Heavy engineering','Nifty Capital Goods'),'GLAXO':('Pharma','Nifty Pharma'),'INDGN':('Healthcare services','Nifty Healthcare Index')}
def sect(n):
    s=I[n].dropna(); c=s.iloc[-1]; m50=s.rolling(50).mean().iloc[-1]; m200=s.rolling(200).mean().iloc[-1] if len(s)>=200 else np.nan
    sl=s.rolling(50).mean(); slope=sl.iloc[-1]/sl.iloc[-21]-1
    up=(c>m50)+(slope>0)+((c>m200) if m200==m200 else 0)
    lab='Up' if (c>m50 and slope>0) else ('Falling' if (c<m50 and slope<0) else 'Sideways')
    return lab,c/m50-1,(c/m200-1 if m200==m200 else np.nan),c/s.iloc[-64]-1
def levels(g,price,rim):
    h=g.high.values[-500:]; l=g.low.values[-500:]; n=len(h); W=10; piv=[]
    for i in range(W,n-W):
        if h[i]==h[i-W:i+W+1].max(): piv.append(h[i])
        if l[i]==l[i-W:i+W+1].min(): piv.append(l[i])
    piv.append(rim); piv=sorted(piv); cl=[]
    for p in piv:
        if cl and p/cl[-1][-1]-1<0.025: cl[-1].append(p)
        else: cl.append([p])
    lv=[np.mean(c) for c in cl if 0.5*price<np.mean(c)<2*price]
    sup=sorted([x for x in lv if x<price*0.995],reverse=True)[:3]
    res=sorted([x for x in lv if x>price*1.005])[:3]
    return sup,res
if __name__=="__main__":
    sel=L[(L.minclose>=-0.07)&(L.peak_pct>=0.05)&(L.dist.between(-0.05,0.10))&(L.low10<=0.05)].copy()
    watch=L[(L.sym=='ISGEC')]
    rows=[]
    for r in pd.concat([sel,watch]).itertuples():
        g=px[px.symbol==r.sym].sort_values('date').reset_index(drop=True)
        g['high']=g.ahigh*r.f; g['low']=g.alow*r.f; g['c']=g.adj_close*r.f
        price=g.close.iloc[-1]; rim=r.rim
        sup,res=levels(g,price,rim)
        bottom=rim*(1-r.depth); tgt=rim+(rim-bottom)
        nm,idx=SECT.get(r.sym,('?','Nifty Smallcap 250')); st=sect(idx)
        m200=g.c.rolling(200).mean(); s200=m200.iloc[-1]/m200.iloc[-21]-1
        dvq=g.dq.iloc[-20:].mean()/g.dq.iloc[-70:-20].mean()
        rows.append(dict(sym=r.sym,industry=nm,breakout=r.bdate,base_days=r.L,resistance_now_support=round(rim,1),close_27nov=price,
          dist_from_level=r.dist,lowest_close_since=r.minclose,peak_after=r.peak_pct,deliv_mult_breakout=r.dm,vol_mult_breakout=r.vm,
          depth=r.depth,u_fit=r.r2,sector_index=idx,sector_trend=st[0],sector_vs50=st[1],sector_3m=st[3],stock_200dma_slope_1m=s200,
          stock_vs200=price/(m200.iloc[-1])-1,deliv_20d_vs_prior=dvq,stop_close_below=round(rim*0.93,1),target_measured=round(tgt,1),
          S1_S2_S3=' / '.join(f'{x:.0f}' for x in sup),R1_R2_R3=' / '.join(f'{x:.0f}' for x in res) or 'none (at highs)',tv_cr=r.tv,state=('fresh breakout, no retest yet' if r.sym=='ISGEC' else 'retesting')))
        # chart
        k=g.iloc[-320:].reset_index(drop=True); x=np.arange(len(k))
        fig,(a1,a2)=plt.subplots(2,1,figsize=(11,6.5),sharex=True,gridspec_kw={'height_ratios':[3,1]})
        a1.vlines(x,k.low,k.high,color='#9aa5b1',lw=0.8); a1.plot(x,k.c,color='#1f4e79',lw=1.3,label='Close')
        a1.plot(x,k.c.rolling(50).mean(),color='#e69f00',lw=1,label='50 DMA')
        a1.axhline(rim,color='#d62728',lw=1.6,ls='-',label=f'Rim / old resistance {rim:.0f}')
        a1.axhline(rim*0.93,color='#d62728',lw=0.8,ls=':',label=f'Stop (close below) {rim*0.93:.0f}')
        for i,s in enumerate(sup): a1.axhline(s,color='#2ca02c',lw=0.8,ls='--'); a1.text(x[-1]+2,s,f'S{i+1} {s:.0f}',color='#2ca02c',fontsize=8,va='center')
        for i,s in enumerate(res): a1.axhline(s,color='#9467bd',lw=0.8,ls='--'); a1.text(x[-1]+2,s,f'R{i+1} {s:.0f}',color='#9467bd',fontsize=8,va='center')
        bi=list(k.date).index(r.bdate) if r.bdate in list(k.date) else None
        if bi is not None: a1.scatter([bi],[k.c[bi]],marker='^',color='#d62728',s=60,zorder=5,label=f'Breakout {r.bdate}')
        a1.set_title(f"{r.sym}  ({nm}; sector {idx}: {st[0]})  close {price:.1f}, {r.dist:+.1%} from rim",fontsize=11)
        a1.legend(fontsize=7,loc='upper left'); a1.grid(alpha=0.25)
        dq=k.dq.fillna(0); a2.bar(x,dq/1e3,color=['#d62728' if (bi is not None and i==bi) else '#7f8c8d' for i in x],width=0.9)
        a2.plot(x,dq.rolling(50).mean()/1e3,color='#e69f00',lw=1); a2.set_ylabel('Delivery qty (000)',fontsize=8); a2.grid(alpha=0.25)
        t=list(range(0,len(k),40)); a2.set_xticks(t); a2.set_xticklabels([k.date[i][2:7] for i in t],fontsize=8)
        plt.tight_layout(); plt.savefig(OUT+f'{r.sym}.png',dpi=110); plt.close()
    R=pd.DataFrame(rows)
    pd.set_option('display.width',300); print(R.round(3).T.to_string())
    R.to_csv(OUT+'live_retest_2026-11-27.csv',index=False)
    