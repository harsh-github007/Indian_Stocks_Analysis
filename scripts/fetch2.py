import json,os,sys,time
sys.path.insert(0,'/tmp/claude-0/swing/bt')
from fetch_lib import get,table
syms=open(os.environ.get('UNIV','/tmp/claude-0/swing/univ.txt')).read().split()
if len(sys.argv)>1: syms=syms[int(sys.argv[1])::int(sys.argv[2])]
for s in syms:
    src='/tmp/claude-0/swing/fund/%s.json'%s;out='/tmp/claude-0/swing/fund2/%s.json'%s
    if os.path.exists(out) or not os.path.exists(src): continue
    d=json.load(open(src))
    if not d: continue
    u='https://www.screener.in/company/%s/%s'%(s,'consolidated/' if d['kind']=='cons' else '')
    h=get(u)
    if h: json.dump({'kind':d['kind'],'cf':table(h,'cash-flow'),'sh':table(h,'shareholding')},open(out,'w'))
    time.sleep(1.2)
print('done')
