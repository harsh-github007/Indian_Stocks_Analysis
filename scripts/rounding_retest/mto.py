import glob,os,pandas as pd
rows=[]
for f in sorted(glob.glob('/tmp/claude-0/rb/mto/*.dat')):
    d=os.path.basename(f)[:10]
    for ln in open(f,errors='ignore'):
        p=ln.strip().split(',')
        if len(p)>=6 and p[0]=='20' and p[3] in('EQ','BE','BZ','SM','ST'):
            try: rows.append((d,p[2],float(p[4]),float(p[5])))
            except: pass
m=pd.DataFrame(rows,columns=['date','symbol','qty','dq']).drop_duplicates(['date','symbol'])
m.to_pickle('deliv.pkl'); print(m.shape,m.date.min(),m.date.max())
