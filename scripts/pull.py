import csv,io,zipfile,subprocess,datetime as dt,json,concurrent.futures as cf,os
from paths import DATA,outdir
M=['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC']
OUT=outdir('days')
def get(u):
    b=subprocess.run(['curl','-s','-m','60','-A','Mozilla/5.0',u],capture_output=True).stdout
    try: z=zipfile.ZipFile(io.BytesIO(b)); return list(csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))))
    except Exception: return None
def one(d):
    f=OUT+'/'+d.isoformat()+'.json'
    if os.path.exists(f): return 1
    res={}
    if d>=dt.date(2024,7,8):
        rows=get('https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_%s_F_0000.csv.zip'%d.strftime('%Y%m%d'))
        if rows is None: return 0
        for r in rows:
            if r['SctySrs'] in ('EQ','BE'):
                try: res[r['TckrSymb']]=[float(r['PrvsClsgPric']),float(r['OpnPric']),float(r['HghPric']),float(r['LwPric']),float(r['ClsPric']),float(r['TtlTrfVal'] or 0)]
                except: pass
    else:
        rows=get('https://nsearchives.nseindia.com/content/historical/EQUITIES/%d/%s/cm%02d%s%dbhav.csv.zip'%(d.year,M[d.month-1],d.day,M[d.month-1],d.year))
        if rows is None: return 0
        for r in rows:
            r={k.strip():(v or '').strip() for k,v in r.items() if k}
            if r.get('SERIES') in ('EQ','BE'):
                try: res[r['SYMBOL']]=[float(r['PREVCLOSE']),float(r['OPEN']),float(r['HIGH']),float(r['LOW']),float(r['CLOSE']),float(r.get('TOTTRDVAL') or 0)]
                except: pass
    json.dump(res,open(f,'w'));return 1
days=[dt.date(2015,1,1)+dt.timedelta(i) for i in range((dt.date(2026,11,27)-dt.date(2015,1,1)).days+1)]
# NSE opens on a few weekends, for example for the Union Budget and for Diwali.
WEEKEND={r['date'] for r in csv.DictReader(open(DATA/'weekend_sessions.csv'))}
days=[d for d in days if d.weekday()<5 or d.isoformat() in WEEKEND]
with cf.ThreadPoolExecutor(10) as ex: n=sum(ex.map(one,days))
print('trading days saved',n)
