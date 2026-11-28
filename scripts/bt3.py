import sys,pickle;sys.path.insert(0,'/tmp/claude-0/swing/bt')
from bt import *
import fund as FM,glob,json,os
FD={}
for f in glob.glob('/tmp/claude-0/swing/fund/*.json'):
    s=os.path.basename(f)[:-5]
    try: FD[s]=FM.parse(json.load(open(f)))
    except Exception as e: FD[s]=[]
AL=json.load(open('/tmp/claude-0/swing/alias.json'))['alias']
for s,c in AL.items():
    if not FD.get(s) and FD.get(c): FD[s]=FD[c]
has=np.array([bool(FD.get(s)) for s in S])
lr=np.log(Pf[1:]/Pf[:-1]);lr=np.vstack([np.zeros((1,N)),lr])
KEYS=['sg1','sg3','pg3','roce','de','npos','opm','epsg','pg1','droce','dopm']
for t in ME:
    f=F[t];vol=np.nanstd(lr[t-251:t+1],axis=0)*np.sqrt(252);f['vol']=vol;f['m12r']=f['m12']/vol
    for k in KEYS: f[k]=np.full(N,np.nan)
    d=D[t]
    for j,s in enumerate(S):
        L=[x for x in FD.get(s,[]) if x['avail']<=d and x['sales'] is not None]
        if len(L)<2: continue
        a=L[-1];b=L[-2];c3=L[-4] if len(L)>=4 else None
        if b['sales'] and b['sales']>0: f['sg1'][j]=a['sales']/b['sales']-1
        if c3 and c3['sales'] and c3['sales']>0 and a['sales']>0: f['sg3'][j]=(a['sales']/c3['sales'])**(1/3)-1
        if c3 and a['np'] and c3['np'] and a['np']>0 and c3['np']>0: f['pg3'][j]=(a['np']/c3['np'])**(1/3)-1
        f['roce'][j]=a['roce'] if a['roce'] is not None else np.nan
        if a['eq'] and a['eq']>0 and a['debt'] is not None: f['de'][j]=a['debt']/a['eq']
        f['npos'][j]=1.0 if (a['np'] or 0)>0 else 0.0
        f['opm'][j]=a['opm'] if a['opm'] is not None else np.nan
        if a['np'] is not None and b['np'] is not None: f['pg1'][j]=(a['np']-b['np'])/max(abs(b['np']),1e-9) if b['np']!=0 else np.nan
        if a['roce'] is not None and b['roce'] is not None: f['droce'][j]=a['roce']-b['roce']
        if a['opm'] is not None and b['opm'] is not None: f['dopm'][j]=a['opm']-b['opm']
        if a['eps'] and b['eps'] and b['eps']>0: f['epsg'][j]=a['eps']/b['eps']-1
pickle.dump({t:{k:F[t][k] for k in KEYS+['vol','m12r']} for t in ME},open('/tmp/claude-0/swing/ffeat.pkl','wb'))
print('done; stocks with fundamentals',has.sum())
