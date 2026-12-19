"""Can every label be read?   EX_NODE=node python readtime.py [WORDS A SECOND] [SHOT,SHOT,...]      about 5 minutes for the film
Somebody reads the labels in the order in which they come, 3.5 words a second, and starts .15 s after a label has come. Printed is what is gone before that person is through with it.
Numbers and the words of the machine (all capitals) are not counted. Before this check about 40 labels of 240 were gone too soon; two models that watched the film had only said of one place that there was too much at once."""
import sys,re
import numpy as np
import over
WPS=float(sys.argv[1]) if len(sys.argv)>1 else 3.5;WANT=sys.argv[2].split(',') if len(sys.argv)>2 else []
_text=over.text;REC=[]
def text(parts,*p,**k):
    r=_text(parts,*p,**k);r.str=parts if isinstance(parts,str) else ''.join(q[0] for q in parts);return r
def put(F,s,x,y,al=1.,ax=0.,k=1.):
    if al>.5:REC.append(getattr(s,'str','?').strip())
over.text=text;over.put=put
for f in('line','ring','dot','box','shade','shape','blit','panel','arrow'):setattr(over,f,lambda *a,**k:None)      # only the words count: nothing is drawn
O=over.Over();DT=1/12;RUN={};OUT=[]
for q in O.S.L:
    if WANT and q['id'] not in WANT:continue
    t=q['t0']+DT/2
    while t<q['t1']:
        REC.clear();O.draw(np.zeros((over.H,over.W,3),np.float32),t)
        for s in REC:
            if not re.search('[A-Za-z]{2}',s) or s.upper()==s or re.fullmatch(r'\W?\d+ (mm|of \d+)',s):continue
            if s in RUN and t-RUN[s][1]<.35:RUN[s][1]=t
            else:
                if s in RUN:OUT.append((s,*RUN[s]))
                RUN[s]=[t,t]
        t+=DT
OUT+=[(s,*v) for s,v in RUN.items()];O.S.K.p.kill();OUT.sort(key=lambda e:e[1]);clock=0.;bad=0;ms=lambda t:f'{int(t//60)}:{t%60:05.2f}'
for s,a,b in OUT:
    n=len(s.split());en=max(clock,a+.15)+n/WPS
    if en>b+DT+.12:bad+=1;clock=max(clock,min(en,b));print(f'{ms(a)} to {ms(b)}  {b-a+DT:.2f} s for {n} words; needed {n/WPS+.15:.1f} s alone, {en-a:.1f} s with those that came before it: {s}')
    else:clock=en
print('labels',len(OUT),'not read in time',bad)
