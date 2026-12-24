import json,os,sys,time
from paths import find,fund_dir,outdir
from fetch_lib import get,table
syms=open(os.environ.get('UNIV',find('univ.txt'))).read().split()
if len(sys.argv)>1: syms=syms[int(sys.argv[1])::int(sys.argv[2])]
FUND,FUND2=fund_dir(),outdir('fund2')
for s in syms:
    src=FUND+'/%s.json'%s;out=FUND2+'/%s.json'%s
    if os.path.exists(out) or not os.path.exists(src): continue
    d=json.load(open(src))
    if not d: continue
    u='https://www.screener.in/company/%s/%s'%(s,'consolidated/' if d['kind']=='cons' else '')
    h=get(u)
    if h: json.dump({'kind':d['kind'],'cf':table(h,'cash-flow'),'sh':table(h,'shareholding')},open(out,'w'))
    time.sleep(1.2)
print('done')
