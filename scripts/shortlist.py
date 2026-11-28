import sys,json,os;sys.path.insert(0,'/tmp/claude-0/swing/bt')
from bt import *
import fund as FM
AL=json.load(open('/tmp/claude-0/swing/alias.json'));ETF=np.isin(S,AL['etf'])
t=T-1;f=feats(t)
lr=np.vstack([np.zeros((1,N)),np.log(Pf[1:]/Pf[:-1])]);vol=np.nanstd(lr[t-251:t+1],0)*np.sqrt(252)
m12r=f['m12']/vol
ok=f['ok']&(f['med']>=5e7)&~ETF
sc=np.where(ok&~np.isnan(m12r),m12r,-np.inf);order=[j for j in np.argsort(-sc) if sc[j]>-np.inf][:40]
nifty_now=25607.2
nis=list(NI[-200+9:])+[25349.65,25819.25,25884.5,25607.2]  # approx 200 closes incl. last week
ma=np.mean(nis[-200:])
out=[]
for rk,j in enumerate(order,1):
    s=str(S[j]);fn='/tmp/claude-0/swing/fund/%s.json'%(AL['alias'].get(s,s) if not os.path.exists('/tmp/claude-0/swing/fund/%s.json'%s) else s)
    L=[x for x in FM.parse(json.load(open(fn))) if x['avail']<=D[t]] if os.path.exists(fn) else []
    a=L[-1] if L else {};b=L[-2] if len(L)>1 else {};c=L[-4] if len(L)>3 else {}
    g=lambda x,y: (x/y-1) if x and y and y>0 else None
    out.append(dict(rank=rk,sym=s,price=float(R[t,j]),m12=float(f['m12'][j]),m6=float(f['m6'][j]),off_high=float(f['nh'][j]-1),vol=float(vol[j]),turnover_cr=float(f['med'][j]/1e7),
        fy=('%s-%02d'%a['p']) if a else None,sales_g1=g(a.get('sales'),b.get('sales')),sales_g3=((a['sales']/c['sales'])**(1/3)-1) if a and c and c.get('sales') and c['sales']>0 and a['sales']>0 else None,
        profit=a.get('np'),profit_prev=b.get('np'),roce=a.get('roce'),de=(a['debt']/a['eq']) if a and a.get('eq') and a.get('debt') is not None else None,opm=a.get('opm')))
json.dump(dict(date=D[t],nifty=nifty_now,nifty_200dma=ma,list=out),open('/tmp/claude-0/swing/shortlist.json','w'),indent=1)
print(D[t],'Nifty',nifty_now,'200DMA %.0f'%ma)
for o in out[:25]:
    p=lambda x,fmt='%+.0f%%': (fmt%(100*x)) if x is not None else '-'
    print('%2d %-11s %8.1f 12m %s 6m %s hi %s | FY%s sales1y %s 3y %s profit %s->%s ROCE %s D/E %s'%(o['rank'],o['sym'],o['price'],p(o['m12']),p(o['m6']),p(o['off_high']),o['fy'],p(o['sales_g1']),p(o['sales_g3']),o['profit_prev'],o['profit'],o['roce'],'%.2f'%o['de'] if o['de'] is not None else '-'))
