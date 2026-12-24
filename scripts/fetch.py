import re,html,json,os,subprocess,time,sys
from paths import find
from fetch_lib import fund_out
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
def table(h,sid):
    if 'id="%s"'%sid not in h: return None
    sec=h[h.index('id="%s"'%sid):];sec=sec[:sec.index('</table>')]
    out=[]
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>',sec,re.S):
        out.append([re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',c))).strip() for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',r,re.S)])
    return out
def get(url):
    for k in range(4):
        p=subprocess.run(['curl','-s','-L','-m','40','-A',UA,'-w','\n%{http_code}',url],capture_output=True,text=True).stdout
        body,_,code=p.rpartition('\n')
        if code=='200': return body
        if code=='404': return None
        time.sleep(10*(k+1))
    return None
syms=open(os.environ.get("UNIV",find("univ.txt"))).read().split()
if len(sys.argv)>1: syms=syms[int(sys.argv[1])::int(sys.argv[2])]
FUND=fund_out()
for s in syms:
    f=FUND+'/%s.json'%s
    if os.path.exists(f):
        try: json.load(open(f)); continue
        except Exception: pass
    res={}
    for kind,u in (('cons','https://www.screener.in/company/%s/consolidated/'),('sa','https://www.screener.in/company/%s/')):
        h=get(u%s)
        if h is None: continue
        pl=table(h,'profit-loss')
        if pl and len(pl)>1 and any(c for c in pl[1][1:]):
            res={'kind':kind,'pl':pl,'bs':table(h,'balance-sheet'),'ratios':table(h,'ratios'),'q':table(h,'quarters')};break
        time.sleep(1)
    json.dump(res,open(f,'w'));time.sleep(1.2)
print('done')
