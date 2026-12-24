import json,glob,os,re,datetime as dt,pickle
from paths import fund_dir,out
MON={m:i for i,m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(),1)}
def num(x):
    x=x.replace(',','').replace('%','').strip()
    try: return float(x)
    except: return None
def row(tab,*names):
    for r in tab or []:
        n=r[0].replace('+','').strip().lower()
        for nm in names:
            if n.startswith(nm): return r
    return None
def cols(tab):
    out=[]
    for c in tab[0][1:]:
        m=re.match(r'(\w{3}) (\d{4})',c)
        out.append((int(m.group(2)),MON[m.group(1)]) if m and m.group(1) in MON else None)
    return out
def parse(d):
    pl=d.get('pl');
    if not pl: return []
    C=cols(pl);sales=row(pl,'sales','revenue');np_=row(pl,'net profit');eps=row(pl,'eps')
    opm=row(pl,'opm');fin=row(pl,'financing profit')
    bs=d.get('bs');rat=d.get('ratios')
    bsd={};
    if bs:
        BC=cols(bs);eq=row(bs,'equity capital');rs=row(bs,'reserves');bo=row(bs,'borrowings')
        for i,c in enumerate(BC):
            if c and eq and rs and bo: bsd[c]=(num(eq[i+1]) or 0)+(num(rs[i+1]) or 0),num(bo[i+1])
    rd={}
    if rat:
        RC=cols(rat);ro=row(rat,'roce','roe')
        if ro:
            for i,c in enumerate(RC):
                if c: rd[c]=num(ro[i+1])
    out=[]
    for i,c in enumerate(C):
        if not c or not sales: continue
        y,m=c;end=dt.date(y,m,28)
        avail=(end+dt.timedelta(days=95)).isoformat()   # annual results due 60 days after year end; use ~3 months
        e,b=bsd.get(c,(None,None))
        out.append(dict(p=c,avail=avail,sales=num(sales[i+1]),np=num(np_[i+1]) if np_ else None,eps=num(eps[i+1]) if eps else None,
                        opm=num(opm[i+1]) if opm else None,roce=rd.get(c),eq=e,debt=b,bank=fin is not None))
    return out
if __name__=='__main__':
    F={}
    for f in glob.glob(fund_dir()+'/*.json'):
        d=json.load(open(f));F[os.path.basename(f)[:-5]]=parse(d)
    pickle.dump(F,open(out('fund.pkl'),'wb'))
    print(len(F),sum(1 for v in F.values() if v));print(F.get('PRICOLLTD',[])[-3:] if 'PRICOLLTD' in F else F[sorted(F)[3]][-2:])
