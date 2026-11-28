import json,os,sys,time
sys.path.insert(0,'/tmp/claude-0/swing/bt')
from fetch_lib import get,table

univ=open('/tmp/claude-0/swing/univ.txt').read().split()
n=0
for s in univ:
    f='/tmp/claude-0/swing/fund/%s.json'%s
    if not os.path.exists(f): continue
    d=json.load(open(f))
    if not d or d.get('kind')!='cons' or len(d['pl'][0])>=11: continue
    h=get('https://www.screener.in/company/%s/'%s)
    if h:
        pl=table(h,'profit-loss')
        if pl and len(pl[0])>len(d['pl'][0]):
            json.dump({'kind':'sa','pl':pl,'bs':table(h,'balance-sheet'),'ratios':table(h,'ratios'),'q':table(h,'quarters')},open(f,'w'));n+=1
    time.sleep(1.2)
print('replaced',n)
