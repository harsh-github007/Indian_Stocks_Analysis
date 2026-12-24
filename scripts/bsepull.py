import os,glob,csv,io,zipfile,json,subprocess,time,datetime as dt
from paths import need,outdir
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
OUT=outdir('bse','days')
dates=[os.path.basename(f)[:10] for f in sorted(glob.glob(need('days',made_by='python3 scripts/pull.py')+'/*.json'))]
def get(url):
    for k in range(3):
        r=subprocess.run(['curl','-s','-m','60','-A',UA,'-H','Referer: https://www.bseindia.com/','-w','\n%{http_code}',url],capture_output=True)
        body,_,code=r.stdout.rpartition(b'\n')
        if code==b'200' and len(body)>1000: return body
        time.sleep(3*(k+1))
    return None
for d in dates:
    f=os.path.join(OUT,d+'.json')
    if os.path.exists(f) and os.path.getsize(f)>10: continue
    y,m,dd=d.split('-');res={}
    b=get('https://www.bseindia.com/download/BhavCopy/Equity/BhavCopy_BSE_CM_0_0_0_%s%s%s_F_0000.CSV'%(y,m,dd)) if d>='2024-01-01' else None
    if b:
        for r in csv.DictReader(io.StringIO(b.decode('latin1'))):
            if r.get('FinInstrmTp')!='STK': continue
            try: res[r['FinInstrmId']]=[r['ISIN'],r['TckrSymb'],r['SctySrs'],float(r['PrvsClsgPric']),float(r['OpnPric']),float(r['ClsPric']),float(r['TtlTrfVal'] or 0)]
            except: pass
    else:
        b=get('https://www.bseindia.com/download/BhavCopy/Equity/EQ_ISINCODE_%s%s%s.zip'%(dd,m,y[2:]))
        if b and not b.startswith(b'PK'): b=None
        if not b: b=get('https://www.bseindia.com/download/BhavCopy/Equity/EQ%s%s%s_CSV.ZIP'%(dd,m,y[2:]))
        if b:
            try:
                z=zipfile.ZipFile(io.BytesIO(b));txt=z.read(z.namelist()[0]).decode('latin1')
                for r in csv.DictReader(io.StringIO(txt)):
                    if r['SC_TYPE'].strip()!='Q': continue
                    res[r['SC_CODE'].strip()]=[r.get('ISIN_CODE','').strip(),r['SC_NAME'].strip(),r['SC_GROUP'].strip(),float(r['PREVCLOSE']),float(r['OPEN']),float(r['CLOSE']),float(r['NET_TURNOV'] or 0)]
            except Exception as e: print('bad',d,e)
    if not res: print('miss',d,flush=True)
    json.dump(res,open(f,'w'))
print('done')
