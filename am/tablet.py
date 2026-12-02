# The token tablet (shared). Local frame: plate in xz-plane, readable face toward -y, +x = radially outward on the carousel, origin at centre.
import json,os,math
from lib import *
VOC="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split()
TW,TH,TT,CUT=.21,.20,.012,.025
FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'font.ttf')
def tablet(b,v,m=None):
    m=m or json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'model.json')))
    top=[*m['K'][v],*m['V'][v]];bot=[*m['Q'][v],*m['R'][v]]
    o=[]
    for i,x in enumerate(top):
        z=TH/2+CUT*x;l=-.105+.035*i;o+=[(l,z),(l+.035,z)]
    for i in range(6,-1,-1):
        z=-TH/2+CUT*bot[i];l=-.105+.03*i;o+=[(l+.03,z),(l,z)]
    q=[]
    for p in o:
        if not q or math.dist(p,q[-1])>1e-5:q.append(p)
    hole=[(.012*math.cos(2*pi*i/20),.045+.012*math.sin(2*pi*i/20)) for i in range(20)]
    pl=b.extrude(q,TT,'brass',[hole],bevel=.0012)
    w=VOC[v];sz=.052 if len(w)<6 else (.042 if len(w)<7 else .034)
    if len(w)==1:sz=.085
    R=xf((0,0,0),(pi/2,0,0)) # local xy -> xz, +z -> -y
    parts=[(pl,R)]
    plq=b.box(.19,.07,.003,'enamel',.002);tx=b.text(w,sz,.0016,'black',font=FONT if os.path.exists(FONT) else None)
    for s in (0,1):
        F=xf((0,0,0),(0,0,pi*s))@R
        parts+=[(plq,F@xf((0,-.02,TT/2+.001))),(tx,F@xf((0,-.02,TT/2+.003)))]
    return b.join(parts)
