"every piece of writing of the film with the time at which it first stands there"
import sys,re
sys.path.insert(0,'/home/user/w/ex')
import numpy as np
import over
_text=over.text;REC=[]
def text(parts,*p,**k):
    r=_text(parts,*p,**k);r.str=parts if isinstance(parts,str) else ''.join(q[0] for q in parts);return r
def put(F,s,x,y,al=1.,ax=0.,k=1.):
    if al>.5:REC.append(getattr(s,'str','?').strip())
over.text=text;over.put=put
for f in('line','ring','dot','box','shade','shape','blit','panel','arrow'):setattr(over,f,lambda *a,**k:None)
O=over.Over();seen={}
F=np.zeros((over.H,over.W,3),np.float32)
for q in O.S.L:
    t=q['t0']+.1
    while t<q['t1']:
        REC.clear();O.draw(F,t)
        for s in REC:
            if re.search('[A-Za-z]{2}',s) and s not in seen:seen[s]=t;print(f'{int(t//60)}:{t%60:05.2f} {q["id"]:5s} {s}',flush=True)
        t+=.25
O.S.K.p.kill()
