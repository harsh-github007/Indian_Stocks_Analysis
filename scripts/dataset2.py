import json,glob,os,csv,sys
sys.path.insert(0,'/tmp/claude-0/swing/bt');import fund as FM
OUT='/home/user/indian_stocks_analysis/dataset'
cw=csv.writer(open(OUT+'/cashflow_annual.csv','w',newline=''));cw.writerow(['id','exchange','basis','period','cfo_cr','cfi_cr','cff_cr','net_cash_flow_cr','free_cash_flow_cr','cfo_to_ebitda_pct'])
sw=csv.writer(open(OUT+'/shareholding_quarterly.csv','w',newline=''));sw.writerow(['id','exchange','quarter','promoters_pct','fii_pct','dii_pct','government_pct','public_pct','shareholders'])
for fn in sorted(glob.glob('/tmp/claude-0/swing/fund2/*.json')):
    s=os.path.basename(fn)[:-5];d=json.load(open(fn));ex='BSE' if s.isdigit() else 'NSE'
    cf=d.get('cf')
    if cf:
        C=FM.cols(cf);rows=[FM.row(cf,k) for k in ('cash from operating','cash from investing','cash from financing','net cash flow','free cash flow','cfo/ebitda')]
        for i,c in enumerate(C):
            if c: cw.writerow([s,ex,d['kind'],'%d-%02d'%c]+[FM.num(r[i+1]) if r and i+1<len(r) else None for r in rows])
    sh=d.get('sh')
    if sh:
        C=FM.cols(sh);rows=[FM.row(sh,k) for k in ('promoters','fiis','diis','government','public','no. of shareholders')]
        for i,c in enumerate(C):
            if c: sw.writerow([s,ex,'%d-%02d'%c]+[FM.num(r[i+1]) if r and i+1<len(r) else None for r in rows])
