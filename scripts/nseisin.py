import glob,os,io,zipfile,csv,subprocess,json
from paths import need,out
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
dates=[os.path.basename(f)[:10] for f in sorted(glob.glob(need('days',made_by='python3 scripts/pull.py')+'/*.json'))]
pick=[];seen=set()
for d in dates:
    k=d[:7]
    if k not in seen and int(d[5:7])%2==1: seen.add(k);pick.append(d)
M={};SI={}
MON='JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
for d in pick:
    y,m,dd=d.split('-')
    if d>='2024-07-08': url='https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_%s%s%s_F_0000.csv.zip'%(y,m,dd)
    else: url='https://nsearchives.nseindia.com/content/historical/EQUITIES/%s/%s/cm%s%s%sbhav.csv.zip'%(y,MON[int(m)-1],dd,MON[int(m)-1],y)
    b=subprocess.run(['curl','-s','-m','60','-A',UA,url],capture_output=True).stdout
    try: z=zipfile.ZipFile(io.BytesIO(b));t=z.read(z.namelist()[0]).decode('latin1')
    except: print('miss',d);continue
    for r in csv.DictReader(io.StringIO(t)):
        s=(r.get('SYMBOL') or r.get('TckrSymb') or '').strip();i=(r.get('ISIN') or '').strip()
        if s and i: M[i]=s; SI.setdefault(s,set()).add(i)
if not M: raise SystemExit('Nothing downloaded, so the existing ISIN lists stay in use')
json.dump(M,open(out('isin2sym.json'),'w'));json.dump({k:sorted(v) for k,v in SI.items()},open(out('sym2isin.json'),'w'));print(len(M),len(SI))
