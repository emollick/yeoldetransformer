# st_R.py : the setting tablets. While the machine is trained, one brass plate for each of the 24 words hangs at the foot of its column of the first bank.
# Thirteen steps slide in it, six at the upper edge and seven at the lower one, one for each screw of the column, in the order in which the rows go round the tablet.
# A step stands as high as its screw (CUT metres a unit), so the plate always has the outline of the tablet that would be cut now.
from W_lib import *
import tablet as TAB
YR=-9.5135                                                        # middle of the steps
GAPX=.0007
def build(b):
    S=lambda:Asm(b);ZR=G.RACK['z']
    # ---------------------------------------------------------------- the 13 steps. origin: middle of the tablet; its upper edge stands at +.100, its lower one at -.100 for the number 0
    def step(w,up):
        a=S();x=w/2-GAPX;s=1 if up else -1;z0,z1=sorted((s*.0365,s*.100));a.box(-x,x,-.0052,.0052,z0,z1,'brass',.0009)
        z=s*.0688;a.add(b.raw([(-x+.0006,-.00525,z-.0005),(x-.0006,-.00525,z-.0005),(x-.0006,-.00525,z+.0005),(-x+.0006,-.00525,z+.0005)],[(0,1,2,3)],'black'))
        a.box(-.0022,.0022,.0050,.1330,s*.050-.0035,s*.050+.0035,'steel',.0006)                      # its arm goes through a slot into the bank
        return a.mesh()
    up,lo=step(.035,1),step(.030,0)
    for v in range(24):
        for i in range(6):b.node(f'R.t.{v}.{i}',up)
        for i in range(6,13):b.node(f'R.t.{v}.{i}',lo)
    # ---------------------------------------------------------------- plate in front with the numbers 1 to 13, plate behind, arms to the board. The same for every word
    a=S();P=rrect(-.1062,.1062,-.0678,.0678,.0045,3);a.fp(P,-.0112,-.0058,'brass',(),.0010);a.line(P,'f',-.0112,-1,d=.0030,w=.0010,m='black')
    a.ring((0,-.0112,.045),'-y',.0150,.0118,.0014,'gilt',26,.0005);a.cyl((0,-.0112,.045),'-y',.0118,.0003,'dark',24,0)
    for s in(-1,1):a.screw((s*.0990,-.0112,.0250),'-y',.0034,'blued')
    for i in range(6):a.add(txt(b,str(i+1),.0088,'black'),front(-.105+.035*(i+.5),-.01135,.0612))
    for i in range(7):a.add(txt(b,str(13-i),.0088,'black'),front(-.105+.030*(i+.5),-.01135,-.0614))
    a.fp(rrect(-.1000,.1000,-.0620,.0620,.004,2),.0058,.0090,'green',(),.0008)
    for s in(-1,1):a.cyl((s*.0905,.0088,0),'+y',.0060,.1225,'steel',14,.0006);a.ring((s*.0905,.1190,0),'+y',.0120,.0060,.0110,'bronze',16,.001)
    R=RX(pi/2);body=b.join([(a.mesh(),Matrix()),(b.box(.19,.07,.003,'enamel',.002),T(0,-.0112-.0009,0)@R@T(0,-.02,0))])
    # ---------------------------------------------------------------- the words, and dark slots in the board behind
    a=S();yb=gy(0)-.0825-.0004
    for v in range(24):
        x=colX(v);w=TAB.VOC[v];sz=.052 if len(w)<6 else(.042 if len(w)<7 else .034)
        if len(w)==1:sz=.085
        b.put(body,(x,YR,ZR),name=f'R.b.{v}');b.put(b.text(w,sz,.0016,'black',font=TAB.FONT),rot=T(x,YR-.0112-.0024,ZR)@R@T(0,-.02,0),name=f'R.w.{v}')
        for i in range(13):
            xc=x+(-.105+.035*(i+.5) if i<6 else -.105+.030*(12-i+.5));zc=ZR+(.050 if i<6 else -.050);a.add(b.raw([(xc-.0034,yb,zc-.034),(xc+.0034,yb,zc-.034),(xc+.0034,yb,zc+.034),(xc-.0034,yb,zc+.034)],[(0,1,2,3)],'black'))
    a.put('R.slots')
