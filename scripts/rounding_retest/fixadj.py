import pandas as pd,numpy as np
import workdir
px=pd.read_pickle('px.pkl').sort_values(['symbol','date']).reset_index(drop=True)
r=px.adj_close/px.groupby('symbol').adj_close.shift(1)
art=(r<0.70)|(r>1.45)
print('artifact days:',art.sum())
fac=np.where(art,r,1.0)
# cumulative factor from each day forward: divide prices BEFORE an artifact by ratio -> equivalently multiply prices from artifact on by 1/r
px['k']=pd.Series(1/fac).groupby(px.symbol).cumprod().values
for col in ['aopen','ahigh','alow','adj_close']: px[col]=px[col]*px['k']
# also fix gap in open on artifact day is handled since whole day scaled
px.drop(columns='k').to_pickle('px.pkl.fixed'); print('ok')
