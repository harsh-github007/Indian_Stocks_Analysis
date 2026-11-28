import sys;sys.path.insert(0,'/tmp/claude-0/swing/bt')
from bt4 import *
r=run2(score=mom,mask=ALL,minto=5e7,start='2016')
for s in ['PRICOLLTD','ACE','WEBELSOLAR','CGPOWER','TANLA','MAZDOCK','KPITTECH','APARINDS']:
    j=list(S).index(s);m=[d for d,pr,p in r['rets'] if j in p]
    print(s,len(m),'months held;',m[:1],'...',m[-1:] if m else '')
# held winners: how much of the multibagger moves captured
