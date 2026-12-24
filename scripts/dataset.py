import json,glob,os,gzip,csv,re,numpy as np
import fund as FM
from paths import ARR,BSE,find,fund_dir,need,outdir
OUT=outdir('dataset');outdir('dataset','nse_daily');outdir('dataset','bse_daily')
DAYS=need('days',made_by='python3 scripts/pull.py');BDAYS=need('bse','days',made_by='python3 scripts/bsepull.py');FUND=fund_dir()
S2I=json.load(open(find('sym2isin.json')))
AL=json.load(open(find('alias.json')));ETF=set(AL['etf'])
# NSE daily with adj close
z=np.load(need(*ARR,made_by='python3 scripts/from_dataset.py'));P=z['P'];S=list(z['S']);D=list(z['dates']);si={s:j for j,s in enumerate(S)}
cur=None;w=None
for t,d in enumerate(D):
    y=d[:4]
    if y!=cur:
        if w: f.close()
        f=gzip.open('%s/nse_daily/%s.csv.gz'%(OUT,y),'wt',newline='');w=csv.writer(f);w.writerow(['date','symbol','prev_close','open','high','low','close','turnover_rs','adj_close']);cur=y
    for s,(pc,o,h,l,c,tv) in sorted(json.load(open(DAYS+'/%s.json'%d)).items()):
        j=si.get(s);a=P[t,j] if j is not None else np.nan
        w.writerow([d,s,pc,o,h,l,c,'%.0f'%tv,'' if np.isnan(a) else '%.4f'%a])
f.close();print('nse done',flush=True)
# BSE daily
b=np.load(need(*BSE,made_by='python3 scripts/bse_from_dataset.py'));BP=b['P'];ONLY=b['ONLY'];codes=list(b['codes']);ci={c:j for j,c in enumerate(codes)}
cur=None;w=None
for t,d in enumerate(D):
    y=d[:4]
    if y!=cur:
        if w: f.close()
        f=gzip.open('%s/bse_daily/%s.csv.gz'%(OUT,y),'wt',newline='');w=csv.writer(f);w.writerow(['date','bse_code','isin','name','group','prev_close','open','close','turnover_rs','adj_close','bse_only']);cur=y
    for c,(isin,name,grp,pc,o,cl,tv) in sorted(json.load(open(BDAYS+'/%s.json'%d)).items()):
        j=ci.get(c);a=BP[t,j] if j is not None else np.nan
        w.writerow([d,c,isin or b['isin'][j] if j is not None else isin,name,grp,pc,o,cl,'%.0f'%tv,'' if np.isnan(a) else '%.4f'%a,int(ONLY[t,j]) if j is not None else ''])
f.close();print('bse done',flush=True)
# fundamentals annual + quarterly
fa=csv.writer(open(OUT+'/annual_results.csv','w',newline=''));fa.writerow(['id','exchange','basis','period','public_from_est','sales_cr','net_profit_cr','eps','opm_pct','roce_pct','equity_cr','borrowings_cr','bank_or_nbfc'])
fq=csv.writer(open(OUT+'/quarterly_results.csv','w',newline=''));fq.writerow(['id','exchange','basis','quarter','sales_cr','operating_profit_cr','opm_pct','net_profit_cr','eps'])
nse=set(open(find('univ.txt')).read().split())
for fn in sorted(glob.glob(FUND+'/*.json')):
    s=os.path.basename(fn)[:-5];d=json.load(open(fn))
    if not d: continue
    ex='BSE' if s.isdigit() else 'NSE'
    for r in FM.parse(d):
        fa.writerow([s,ex,d['kind'],'%d-%02d'%r['p'],r['avail'],r['sales'],r['np'],r['eps'],r['opm'],r['roce'],r['eq'],r['debt'],int(r['bank'])])
    q=d.get('q')
    if q:
        C=FM.cols(q);sa=FM.row(q,'sales','revenue');op=FM.row(q,'operating profit','financing profit');om=FM.row(q,'opm','financing margin');npr=FM.row(q,'net profit');ep=FM.row(q,'eps')
        for i,c in enumerate(C):
            if c: fq.writerow([s,ex,d['kind'],'%d-%02d'%c]+[FM.num(x[i+1]) if x else None for x in (sa,op,om,npr,ep)])
# company master
mc=csv.writer(open(OUT+'/companies.csv','w',newline=''));mc.writerow(['nse_symbol','isins','current_symbol','is_etf','first_date','last_date','has_results'])
R=z['R']
for j,s in enumerate(S):
    v=np.where(~np.isnan(R[:,j]))[0]
    if not len(v): continue
    mc.writerow([s,'|'.join(S2I.get(s,[])),AL['alias'].get(s,s),int(s in ETF),D[v[0]],D[v[-1]],int(os.path.exists(FUND+'/%s.json'%s) and os.path.getsize(FUND+'/%s.json'%s)>5)])
print('all done')
