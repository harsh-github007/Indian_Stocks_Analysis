import pandas as pd,numpy as np,glob
px=pd.read_pickle('px.pkl'); dv=pd.read_pickle('deliv.pkl')
last=px.sort_values('date').groupby('symbol').tail(1).set_index('symbol')
fac={s:r.adj_close/r.close for s,r in last.iterrows()}; lastc={s:r.close for s,r in last.iterrows()}
newp=[];newd=[]
for d in ['30112026','01122026','02122026','03122026']:
    x=pd.read_csv(f'/tmp/claude-0/rb/bhav/sec_{d}.csv'); x.columns=[c.strip() for c in x.columns]
    for c in x.columns:
        if not pd.api.types.is_numeric_dtype(x[c]): x[c]=x[c].astype(str).str.strip()
    x=x[x.SERIES.isin(['EQ','BE','BZ','SM','ST'])]
    date=pd.to_datetime(d,format='%d%m%Y').strftime('%Y-%m-%d')
    for r in x.itertuples():
        s=r.SYMBOL
        try: c=float(r.CLOSE_PRICE); pc=float(r.PREV_CLOSE); o=float(r.OPEN_PRICE); h=float(r.HIGH_PRICE); l=float(r.LOW_PRICE)
        except: continue
        f=fac.get(s,1.0)
        if s in lastc and pc>0 and abs(pc/lastc[s]-1)>0.02: f=f*lastc[s]/pc  # corporate action adj
        fac[s]=f; lastc[s]=c
        newp.append((date,s,o*f,h*f,l*f,c*f,c,float(r.TURNOVER_LACS)*1e5))
        try: newd.append((date,s,float(r.TTL_TRD_QNTY),float(r.DELIV_QTY)))
        except: newd.append((date,s,float(r.TTL_TRD_QNTY),np.nan))
P=pd.DataFrame(newp,columns=['date','symbol','aopen','ahigh','alow','adj_close','close','turnover_rs'])
D=pd.DataFrame(newd,columns=['date','symbol','qty','dq'])
px=pd.concat([px[~px.date.isin(P.date.unique())],P]); dv=pd.concat([dv[~dv.date.isin(D.date.unique())],D])
px.to_pickle('px.pkl'); dv.to_pickle('deliv.pkl'); print(px.date.max(),len(P),len(D))
