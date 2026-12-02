# probe.py : what a scene does in time, without drawing it, for the sound: the machine time of every frame, and how busy the pen is.
#   cd /home/user/w/mk && LD_LIBRARY_PATH=/home/user/w/mk/stub nice -n 10 /home/user/w/ve2/bin/python probe.py s05 [s06 ...]
#   writes snd/probe_sNN.json: fps, dur, lines (start, end, file of each narration line), mt (per frame: list of [machine time, session or null]),
#   pen (per frame: how many strokes or letters are being drawn on), cards (per frame: text written that frame, for the record)
import sys,os,json,numpy as np
sys.path.insert(0,'/home/user/w/mk')
import sheet,ink
class NoDraw:
    def __init__(s,threads=None):pass
    def paper(s,img):pass
    def dyn(s,ms):pass
    def render(s,cam,A,C=(),pts=(),w=1920,h=1080,ids=False,depth=False,**k):
        o=[np.full((h,w,3),235,np.uint8)]
        if ids:o.append(np.zeros((h,w),'<u4'))
        if depth:o.append(np.ones((h,w),'<f4'))
        return o if len(o)>1 else o[0]
sheet.Draw=NoDraw
from kit import *
REC=dict(mt=[],pen=0.)
_state=sheet.Stage.state
def state(s,mt,ft=0.,st='ABCDEF',**kw):
    ses={k:v for k,v in kw.items()} or None
    REC['mt'].append([float(mt),ses]);return _state(s,mt,ft,st,**kw)
sheet.Stage.state=state
_rev=sheet.Stage.reveal
def reveal(s,q,k,kw,lo,hi):
    if 0<k<1:REC['pen']+=1.5          # parts being drawn on
    return _rev(s,q,k,kw,lo,hi)
sheet.Stage.reveal=reveal
def wrap(name,kpos,wt):
    f=getattr(ink.Ink,name)
    def g(self,*a,**kw):
        k=kw.get('k',a[kpos] if len(a)>kpos else 1.)
        try:
            if 0<float(k)<1:REC['pen']+=wt
        except Exception:pass
        return f(self,*a,**kw)
    setattr(ink.Ink,name,g)
# positional index of k in each method (after self)
for n,kp,wt in(('text',8,1.),('line',4,.6),('ring',5,.6),('arrow',5,.6),('leader',6,.8),('dim',6,.6)):wrap(n,kp,wt)
for ID in sys.argv[1:]:
    m=load(ID);x=Ctx(m,480,270,1,1)
    if hasattr(m,'setup'):m.setup(x)
    MT=[];PEN=[]
    for i in range(x.nf):
        REC['mt']=[];REC['pen']=0.
        m.frame(x,i/FPS);MT.append(REC['mt']);PEN.append(round(REC['pen'],2))
    L={n:dict(t0=round(x.L[n]['t0'],3),t1=round(x.L[n]['t1'],3),file=x.L[n].get('file')) for n in x.order}
    o=f'{H}/snd/probe_{m.ID}.json';os.makedirs(H+'/snd',exist_ok=True)
    json.dump(dict(id=m.ID,fps=FPS,dur=x.dur,nf=x.nf,lines=L,order=x.order,mt=MT,pen=PEN),open(o,'w'))
    act=[i for i,p in enumerate(PEN) if p>0];mts=[q[0][0] for q in MT if q]
    print(m.ID,'%.2f s'%x.dur,'frames',x.nf,'machine time %.2f to %.2f'%(min(mts),max(mts)) if mts else 'no machine','pen frames',len(act),o,flush=True)
