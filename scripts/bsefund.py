import sys,json,os;sys.path.insert(0,'/tmp/claude-0/swing/bt')
import bsebt as B, fund as FM, numpy as np
codes=list(B.codes);FD={}
for j,c in enumerate(codes):
    f='/tmp/claude-0/swing/fund/%s.json'%c
    if os.path.exists(f):
        try: FD[j]=FM.parse(json.load(open(f)))
        except Exception: pass
print('BSE codes with results',sum(1 for v in FD.values() if v))
for t in B.ME:
    d=B.D[t];m=np.zeros(B.N,bool);has=np.zeros(B.N,bool)
    for j,L in FD.items():
        L=[x for x in L if x['avail']<=d and x['sales'] is not None]
        if len(L)<2: continue
        has[j]=True;a,b=L[-1],L[-2]
        de=(a['debt']/a['eq']) if a['eq'] and a['eq']>0 and a['debt'] is not None else 0
        m[j]=(a['np'] or 0)>0 and b['sales'] and b['sales']>0 and a['sales']/b['sales']-1>=0.15 and de<=1.5
    B.FE[t]['fund']=m;B.FE[t]['has']=has
orig=B.FE
def runm(key,minto,start,end):
    save={t:B.FE[t]['ok'].copy() for t in B.ME}
    for t in B.ME: B.FE[t]['ok']=save[t]&B.FE[t][key]
    r=B.run(minto,start=start,end=end)
    for t in B.ME: B.FE[t]['ok']=save[t]
    return r
per=[('2016','2027'),('2016','2021'),('2021','2027'),('2019','2027')]
print('BSE-only, top 20 keep<40, Nifty filter, 2% cost | 2016-26 | 2016-20 | 2021-26 | 2019-26')
for minto in (1e6,5e6):
    for key,name in (('has','momentum, with results data'),('fund','momentum + sales15/profit/D-E1.5')):
        o=[runm(key,minto,a,b) for a,b in per]
        print('Rs%.0f lakh %-34s'%(minto/1e5,name)+' | '.join('%5.1f%%/%4.0f%%'%(100*x[0],100*x[1]) for x in o))
