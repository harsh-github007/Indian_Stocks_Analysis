import json,os,sys,time
from paths import find
from fetch_lib import fund_out,get,table

univ=open(find('univ.txt')).read().split()
n=0;FUND=fund_out()
for s in univ:
    f=FUND+'/%s.json'%s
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
