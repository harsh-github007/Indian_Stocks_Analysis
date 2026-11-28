import sys,json;sys.path.insert(0,'/tmp/claude-0/swing/bt')
from buf import run3,ALL,NP,G,L
from bt4 import *
A=run3(ALL,keep=40,minto=5e7,start='2016')
B=run3(lambda f:G(f,'sg1',0.15)&NP(f)&L(f,'de',1.5),keep=40,minto=1e7,start='2016')
ew=run2(score=lambda f:np.ones(N),mask=ALL,minto=5e7,top=5000,regime=False,cost=0,start='2016')
dates=[d for d,_,_ in A['rets']]
def curve(r): 
    e=1;o=[]
    for x in r['rets']: e*=1+x[1];o.append(round(e,4))
    return o
idx=[t for t in ME if D[t] in dates];n0=NI[idx[0]]
# nifty curve aligned: value at next month end
nc=[round(NI[ME[ME.index(t)+1]]/n0,4) for t in idx]
# date labels = month end following
lab=[D[ME[ME.index(t)+1]] for t in idx]
yrs={}
for k,(d,pr,p) in enumerate(A['rets']):
    y=lab[k][:4];yrs.setdefault(y,[1,1,1]);yrs[y][0]*=1+pr;yrs[y][1]*=1+B['rets'][k][1]
for y in yrs:
    ii=[k for k in range(len(lab)) if lab[k][:4]==y];prev=nc[ii[0]-1] if ii[0]>0 else 1;yrs[y][2]=nc[ii[-1]]/prev
out=dict(labels=lab,A=curve(A),B=curve(B),EW=curve(ew),NIFTY=nc,
 years={y:[round(v[0]-1,4),round(v[1]-1,4),round(v[2]-1,4)] for y,v in sorted(yrs.items())},
 stats=dict(A=[A['cagr'],A['dd'],A['avg_hold']],B=[B['cagr'],B['dd'],B['avg_hold']],EW=[ew['cagr'],ew['dd']]))
json.dump(out,open('/tmp/claude-0/swing/curves.json','w'),default=float)
print(out['stats'],list(out['years'].items())[-3:],out['NIFTY'][-1],out['A'][-1])
