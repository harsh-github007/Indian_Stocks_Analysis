import pandas as pd,glob,numpy as np
from workdir import DATASET
fs=sorted(glob.glob(str(DATASET/'nse_daily'/'*.csv.gz')))
df=pd.concat([pd.read_csv(f) for f in fs])
df['f']=df.adj_close/df.close
for c in ['open','high','low']: df['a'+c]=df[c]*df.f
df=df[['date','symbol','aopen','ahigh','alow','adj_close','close','turnover_rs']]
df.to_pickle('px.pkl'); print(df.shape, df.symbol.nunique())
