# st_C.py : WALL 1, THE HIDDEN LAYER (geometry). Positions shared with st_C.js (object G there): keep in step.
import math,os
from lib import *
H_=os.path.dirname(os.path.abspath(__file__));FONT=os.path.join(H_,'font.ttf')
X0,XP,Z0,ZP,NX,NZ=-2.84,.297,.85,.27,8,12
YC,RHO,ARM,FALL,RC=-.05,.018,.09,.12,.0026
XA,RA=-3.02,.010
XD,RD,A0,PC=-.52,.1,6.4,.0054
REST=math.radians(35);DOGR,DOGC=.0595,.0105;FW,DP=.0060,.0045;OFF=math.asin(DOGC/DOGR);YMAX=1.76
RS,YS,ZS,YR,ZTOP,ZCW=.0625,.0505,4.2625,-.012,4.10,3.80
BUSY,BUSZ,BUSP=-.12,.22,.04
SPO=math.radians(150);SPR=.058
XL,XR=-3.088,-.622                                  # rail ends
YF=-.034                                            # rail front face
ZBED=.045;ZCOR=4.030                                # bed top, cornice underside
colX=lambda i:X0+XP*i
rowZ=lambda h:Z0+ZP*h
C_,S_=math.cos,math.sin
# --- frames: FR local (x,y,z)->(x, y0-z, z0+y): a drawing on the wall, local z toward the viewer ; AX extrusion along +x of a (y,z) section ; YU axis y pointing back
def FR(x=0,y=0,z=0,a=0):return Matrix.Translation((x,y,z))@Matrix.Rotation(pi/2,4,'X')@Matrix.Rotation(a,4,'Z')
def AX(x=0,y=0,z=0):return Matrix.Translation((x,y,z))@Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
def SD(x=0,y=0,z=0):return Matrix.Translation((x,y,z))@Matrix(((0,0,-1,0),(-1,0,0,0),(0,1,0,0),(0,0,0,1)))   # drawing on a face looking toward -x
def TR(x=0,y=0,z=0):return Matrix.Translation((x,y,z))
def circ(r,n=24,cx=0,cy=0,a0=0):return [(cx+r*C_(a0+2*pi*i/n),cy+r*S_(a0+2*pi*i/n)) for i in range(n)]
def arc(cx,cy,r,a0,a1,n):return [(cx+r*C_(a0+(a1-a0)*i/n),cy+r*S_(a0+(a1-a0)*i/n)) for i in range(n+1)]
def rect(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def rnd(p,r,n=3):
    """round (or chamfer n=1) the corners of a closed polygon; r scalar or list"""
    o=[];N=len(p)
    for i in range(N):
        q=r[i] if isinstance(r,(list,tuple)) else r
        a,b,c=np.array(p[i-1],float),np.array(p[i],float),np.array(p[(i+1)%N],float)
        u=(a-b);v=(c-b);lu,lv=np.linalg.norm(u),np.linalg.norm(v)
        if q<=0 or lu<1e-9 or lv<1e-9:o.append(tuple(b));continue
        q=min(q,.49*lu,.49*lv);s,e=b+u/lu*q,b+v/lv*q
        for k in range(n+1):
            t=k/n;o.append(tuple((1-t)**2*s+2*t*(1-t)*b+t*t*e))
    return o
def sector(r0,r1,a0,a1,n):return arc(0,0,r1,a0,a1,n)+arc(0,0,r0,a1,a0,n)
class K:
    """small part factory on top of lib.B, all returning (mesh,matrix) pairs for join"""
    def __init__(s,b):
        s.b=b;B_=b
        s.hex6=None
    def plate(s,o,yb,yf,m,holes=(),bev=.0008,x=0,z=0,a=0):  # outline in front view, from depth yb (back) to yf (front, more negative)
        return (s.b.extrude(o,yb-yf,m,holes,bev,z0=0),FR(x,yb,z,a))
    def ycyl(s,r,yb,yf,m,x=0,z=0,seg=20,bev=.0006):return (s.b.cyl(r,yb-yf,m,seg,bev,z0=0),FR(x,yb,z))
    def ylathe(s,prof,yb,m,x=0,z=0,seg=24,a=0,ang=35):return (s.b.lathe(prof,m,seg,ang),FR(x,yb,z,a))
    def yring(s,r1,r0,yb,yf,m,x=0,z=0,seg=28,bev=.0006):return (s.b.ring(r1,r0,yb-yf,m,seg,bev),FR(x,(yb+yf)/2,z))
    def zcyl(s,r,z0,z1,m,x=0,y=0,seg=20,bev=.0006):return (s.b.cyl(r,z1-z0,m,seg,bev,z0=z0),TR(x,y,0))
    def xbar(s,sec,x0,x1,m,holes=(),bev=0,y=0,z=0):return (s.b.extrude(sec,x1-x0,m,holes,bev,z0=0),AX(x0,y,z))
    def zbar(s,sec,z0,z1,m,x=0,y=0,bev=0):return (s.b.extrude(sec,z1-z0,m,(),bev,z0=z0),TR(x,y,0))
    def box(s,x0,x1,y0,y1,z0,z1,m,bev=.001):return (s.b.box(abs(x1-x0),abs(y1-y0),abs(z1-z0),m,bev),TR((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
    def knurl(s,r,h,n,m,yb=None,x=0,z=0,M=None):
        o=[]
        for i in range(n):
            a=2*pi*i/n;o+=[(r*C_(a),r*S_(a)),(r*.90*C_(a+pi/n),r*.90*S_(a+pi/n))]
        return (s.b.extrude(o,h,m,(),min(.0006,h*.12),z0=0),M if M is not None else FR(x,yb,z))
    def dome(s,r,h,m,yb=None,x=0,z=0,seg=14,M=None):
        p=[(r,0),(r,h*.35)]+[(r*C_(t),h*.35+h*.65*S_(t)) for t in (pi/5,pi/2.8)]+[(0,h)]
        return (s.b.lathe(p,m,min(seg,14)),M if M is not None else FR(x,yb,z))
    def hexb(s,r,h,m,M):
        o=circ(r,6,a0=.26);return (s.b.extrude(o,h,m,(),min(.0012,h*.2),z0=0),M)
    def quads(s,q,m,M=None):
        """flat unlit details (graduations): list of 4-point quads in local xy"""
        v=[];f=[]
        for k in q:n=len(v);v+=[(p[0],p[1],0) for p in k];f.append(tuple(range(n,n+len(k))))
        return (s.b.raw(v,f,m),M if M is not None else Matrix())
    def text(s,t,size,m,M,depth=0):return (s.b.text(t,size,depth,m,font=FONT if os.path.exists(FONT) else None),M)
def tick(x,y0,y1,w):return [(x-w/2,y0),(x+w/2,y0),(x+w/2,y1),(x-w/2,y1)]
def rtick(a,r0,r1,w):
    c,s=C_(a),S_(a);return [(r0*c+w/2*s,r0*s-w/2*c),(r1*c+w/2*s,r1*s-w/2*c),(r1*c-w/2*s,r1*s+w/2*c),(r0*c-w/2*s,r0*s+w/2*c)]
def lining(x0,z0,x1,z1,r,w):
    """locomotive lining: thin rounded rectangle as quads"""
    a=rnd(rect(x0,z0,x1,z1),r,3);b_=rnd(rect(x0+w,z0+w,x1-w,z1-w),max(1e-5,r-w),3);n=len(a)
    return [[a[i],a[(i+1)%n],b_[(i+1)%n],b_[i]] for i in range(n)]
def kid4(r0,r1,a0,a1,w0,w1):
    d0,d1=math.asin(w0/2/r0),math.asin(w1/2/r1);return arc(0,0,r1,a0+d1,a1-d1,4)+arc(0,0,r0,a1-d0,a0+d0,2)
def kidney(r0,r1,a0,a1,w0,w1,n=8):
    d0,d1=math.asin(min(.9,w0/2/r0)),math.asin(w1/2/r1);o=arc(0,0,r1,a0+d1,a1-d1,n)+arc(0,0,r0,a1-d0,a0+d0,max(2,n//2))
    return rnd(o,[.18*(r1-r0) if i in(0,n,n+1,len(o)-1) else 0 for i in range(len(o))],3)
# ------------------------------------------------------------------------------------------------ the repeated cell parts
def sheave(b,k):
    R=.0218;rg=.00275;t=[(.018-rg*C_(a),rg*S_(a)) for a in (0,pi/4,pi/2)]
    half=[(R,.0037),(R-.0003,.0046),(.0202,.0048),(.0193,.0041),(.0134,.0030)]
    prof=[(r,-y) for r,y in half[::-1]]+[(r,-y) for r,y in t[::-1]]+t[1:]+half+[(.0134,-.0030)]
    rim=b.lathe(prof,'brass',24)
    web=b.extrude(circ(.0138,24),.0034,'brass',[circ(.0050,8)]+[kid4(.0066,.0124,2*pi*j/4,2*pi*(j+1)/4,.0032,.0030) for j in range(4)])
    hub=b.lathe([(.0041,-.0051),(.0058,-.0051),(.0063,-.0045),(.0063,.0045),(.0058,.0051),(.0041,.0051),(.0041,-.0051)],'steel',14)
    dot=b.cyl(.0011,.0010,'ruby',8,.0002,z0=.0016)
    M=FR(0,YC,0)
    return b.join([(rim,M),(web,M),(hub,M),(dot,M@TR(.0095*C_(pi/4*0),0,0))])
def lever(b,k):
    yb,yf=-.0336,-.0392
    e=.1095;re=.0080;hw=.0058;d=math.asin(hw/re)
    o=arc(e,0,re,-pi+d,pi-d,14)+arc(-e,0,re,d,2*pi-d,14)
    p=[k.plate(o,yb,yf,'blued',bev=.0009)]
    # fish-belly backing plate, pierced
    n=12;top=[(-.086+.172*i/n,.0052+.0088*(1-(abs(-1+2*i/n))**1.7)) for i in range(n+1)]
    fb=top[::-1]+[(x,-z) for x,z in top]
    hol=[]
    for sx in(-1,1):
        q=[(.020,.0062),(.058,.0036),(.058,-.0036),(.020,-.0062)];hol.append(rnd([(sx*x,z) for x,z in q],.0025,2))
    p.append(k.plate(fb,yb+.0024,yb-.0002,'brass',bev=.0005))
    # graduation on the front
    p.append(k.quads([rnd(rect(-.0995,-.0043,.0995,.0043),.0040,4)],'enamel',FR(0,yf-.00018,0)))   # enamel strip, graduated in tenths
    t=[]
    for j in range(-10,11):
        if j:x=.009*j;t.append(tick(x,-.0041,-.0041+(.0030 if j%5 else .0058),.0007 if j%5 else .0011))
    p.append(k.quads(t,'black',FR(0,yf-.00034,0)))
    p.append(k.ycyl(.0034,yf+.001,yf-.00040,'brass',seg=12,bev=0))
    p.append(k.ycyl(.0030,yf+.001,yf-.00040,'steel',x=ARM,seg=12,bev=0))
    p.append(k.ylathe([(0,0),(.0098,0),(.0098,.0015),(.0075,.0030),(.0075,.0114),(0,.0114)],-.0222,'brass',seg=18))  # hub
    p.append(k.ycyl(.0042,-.0095,-.0230,'steel',seg=12))                                                               # arbor through the jewel into the drilled post
    p.append(k.ycyl(.0035,-.0206,-.0330,'steel',x=ARM,seg=14,bev=.0004));p.append(k.ycyl(.0056,-.0312,-.0330,'brass',x=ARM,seg=14,bev=.0003))
    return b.join(p)
def rider(b,k):
    sec=[(-.0440,-.0096),(-.0346,-.0096),(-.0346,-.0062),(-.0398,-.0062),(-.0398,.0062),(-.0346,.0062),(-.0346,.0096),(-.0440,.0096)]
    sec=rnd(sec,[.0012,.0008,.0003,.0003,.0003,.0003,.0008,.0012],2)
    p=[k.xbar(sec,-.0125,.0125,'gilt',bev=.0007)]
    p.append(k.ycyl(.0038,-.0430,-.0560,'steel',seg=12));p.append(k.yring(.0068,.0036,-.0436,-.0447,'steel',seg=16,bev=.0002))
    p.append(k.dome(.0062,.0055,'blued',-.0554,seg=14))
    up=TR(0,-.0396,0)
    p.append((b.cyl(.0020,.006,'steel',10,.0003,z0=.0090),up));p.append(k.knurl(.0050,.0062,14,'brass',M=up@TR(0,0,.0136)));p.append((b.cyl(.0038,.0014,'brass',12,.0004,z0=.0194),up))
    return b.join(p)
def saddle(b,k):
    yb,yf=-.0346,-.0440;z=FALL
    p=[]
    # body: two bosses joined by a waisted bar with a centre boss
    rb,rc,w=.0105,.0130,.0062
    d=math.asin(w/rb);dc=math.asin(w/rc);x=.036
    o=arc(x,0,rb,-pi+d,pi-d,12)+arc(0,0,rc,dc,pi-dc,8)+arc(-x,0,rb,d,2*pi-d,12)+arc(0,0,rc,pi+dc,2*pi-dc,8)
    p.append(k.plate(o,yb,yf,'brass',bev=.0009,z=z))
    for s in(-1,1):
        p.append(k.ycyl(.0038,yf+.001,-.0560,'steel',x=s*x,z=z,seg=12));p.append(k.yring(.0068,.0036,-.0436,-.0447,'steel',x=s*x,z=z,seg=16,bev=.0002));p.append(k.dome(.0062,.0055,'blued',-.0554,s*x,z,14))
    p.append(k.ycyl(.0066,yf+.001,-.0470,'brass',z=z,seg=16));p.append(k.knurl(.0098,.0076,20,'brass',-.0466,0,z));p.append(k.dome(.0058,.0022,'gilt',-.0540,0,z,14))
    # pointer
    p.append(k.plate([(-.0062,.0118),(.0062,.0118),(.0022,.0190),(.0003,.0300),(-.0003,.0300),(-.0022,.0190)],-.0362,-.0386,'blued',bev=.0005,z=z))
    # T nut in the rail slot and its bolt
    p.append(k.ycyl(.0040,-.0230,-.0360,'steel',z=z,seg=12));p.append(k.box(-.013,.013,-.0276,-.0214,z-.0105,z+.0105,'steel',.0008))
    return b.join(p)
def rail(b,k):
    """one whole row of fixed parts: T-slotted rail, eight enamel weight scales, eight jewelled bearings. local z = row z"""
    p=[]
    lo=rnd([(-.034,.0990),(-.020,.0990),(-.020,.1085),(-.0282,.1085),(-.0282,.1143),(-.034,.1143)],[.0015,.001,.0006,.0004,.0008,.0012],2)
    hi=rnd([(-.034,.1257),(-.0282,.1257),(-.0282,.1315),(-.020,.1315),(-.020,.1815),(-.034,.1815)],[.0012,.0008,.0004,.0006,.001,.0008],2)
    p.append(k.xbar(lo,XL,XR,'steel',bev=.0008));p.append(k.xbar(hi,XL,XR,'green',bev=.0008))
    crown=[(-.0300,.1800),(-.0366,.1800)]+arc(-.0366,.1826,.0026,-pi/2,-pi*1.5,6)+[(-.0340,.1866),(-.0240,.1866),(-.0240,.1800)]
    p.append(k.xbar(crown[::-1],XL,XR,'brass'))
    # enamel scale
    sc=b.extrude(rnd(rect(-.1065,.1472,.1065,.1792),.003,3),.0014,'enamel',(),.0004,z0=0)
    t=[]
    for j in range(-20,21):
        x=.0045*j;L,w=(.0052,.00055) if j%2 else ((.0078,.0008) if j%10 else (.0105,.0011));t.append(tick(x,.1485,.1485+L,w))
    t.append(tick(0,.1485,.1590,.0016))
    tq,_=k.quads(t,'black');line,_=k.quads([tick(0,.1480,.1485,.181)],'black')
    nums=[]
    for x,s in((-.09,'−1'),(-.045,'−½'),(0,'0'),(.045,'½'),(.09,'1')):nums.append((x,k.text(s,.0150,'black',Matrix())[0]))
    scr=b.lathe([(0,0),(.0030,0),(.0030,.0006),(.0016,.0014),(0,.0016)],'brass',10)
    for i in range(NX):
        x=colX(i);p.append((sc,FR(x,YF+.0001,0)));p.append((tq,FR(x,YF-.00142,0)));p.append((line,FR(x,YF-.00142,0)))
        for dx,me in nums:p.append((me,FR(x+dx-(.0025 if dx<0 else 0),YF-.00145,.1690)))
        for s in(-1,1):p.append((scr,FR(x+s*.1025,YF-.0012,.1635)))
    ln=[]
    for i in range(NX-1):ln+=lining(colX(i)+.1165,.1474,colX(i+1)-.1165,.1782,.006,.0012)
    ln+=lining(-2.9905+.004,.1474,colX(0)-.1125,.1782,.006,.0012)
    p.append(k.quads(ln,'gilt',FR(0,YF-.00012,0)))
    for x in(XL-.003,XR-.001):p.append(k.box(x,x+.004,-.0385,-.0182,.0972,.1876,'brass',.0015))
    # countersunk rail screws in the lower bar
    cs=b.cyl(.0032,.0012,'blued',12,.0003,z0=-.001)
    for i in range(NX):
        for s in(-1,1):p.append((cs,FR(colX(i)+s*.012,YF,.1064)))
    # jewelled lever bearings on the posts
    bz=b.ring(.0158,.0106,.0030,'brass',24,.0006);rj=b.ring(.0110,.0046,.0024,'ruby',20,.0004)
    for i in range(NX):p.append((bz,FR(colX(i),-.0208,0)));p.append((rj,FR(colX(i),-.0208,0)))
    return b.join(p)
def yoke_parts(b,k):
    """Scotch yoke relative to the rod axis (x,z)=(0,0): slot for the lever pin"""
    xl,xr,hs=-.0305,.0030,.00365;ho=.0122
    out=arc(xr,0,ho,-pi/2,pi/2,10)+arc(xl,0,ho,pi/2,3*pi/2,10)
    slot=arc(xr,0,hs,-pi/2,pi/2,6)+arc(xl,0,hs,pi/2,3*pi/2,6)
    pl=k.plate(rnd(out,0),-.0225,-.0303,'brass',[slot],bev=.0007)
    col=b.lathe([(.0064,0),(.0100,0),(.0106,.0006),(.0106,.0084),(.0100,.0090),(.0064,.0090),(.0064,0)],'brass',18)
    sc=b.cyl(.0022,.006,'blued',8,.0003,z0=0)
    return [pl,(col,TR(0,YR,.0078)),(col,TR(0,YR,-.0168)),(sc,Matrix.Translation((0,YR+.009,.0123))@Matrix.Rotation(-pi/2,4,'X')),(sc,Matrix.Translation((0,YR+.009,-.0123))@Matrix.Rotation(-pi/2,4,'X'))]
def build_columns(b,k):
    yk=b.join(yoke_parts(b,k))
    p=[k.zcyl(.0065,.745,ZTOP-.01,'steel',0,YR,16)]
    for h in range(NZ):p.append((yk,TR(0,0,rowZ(h))))
    p.append((b.lathe([(0,0),(.0085,0),(.0095,.001),(.0095,.012),(.006,.018),(.0035,.030),(.0024,.032),(0,.032)],'brass',16),TR(0,YR,ZTOP-.030)))
    rod=b.join(p)
    for i in range(NX):
        zb=BUSZ+BUSP*i-ARM
        b.node(f'C.rod.{i}',rod)
        q=[k.zcyl(.0065,zb-.018,.750,'steel',0,YR,16),(yk,TR(0,0,zb))]
        cf=b.lathe([(.0064,0),(.0088,0),(.0094,.0006),(.0094,.0110),(.0088,.0116),(.0064,.0116),(.0064,0)],'s%d'%i,18)
        for h in range(NZ):q.append((cf,TR(0,YR,rowZ(h)+.0172)))
        q.append((cf,TR(0,YR,zb+.0172)))
        q.append((b.lathe([(.0064,0),(.0098,0),(.0098,.004),(.0064,.004),(.0064,0)],'brass',16),TR(0,YR,.744)))
        b.node(f'C.rt.{i}',b.join(q))
def build_cranks(b,k):
    # bell crank, pivot at origin
    p=[k.ylathe([(0,0),(.0072,0),(.0072,.0110),(.0125,.0125),(.0135,.0140),(.0135,.0178),(.0095,.0195),(.0095,.0745),(.0120,.0765),(.0120,.0838),(.0105,.0845),(.0105,.0870),(.006,.0888),(0,.0892)],-.0222,'bronze',seg=20)]
    p.append(k.ycyl(.005,-.0120,-.0240,'steel',seg=12))
    def arm(dx,dz,yb,yf):
        L=ARM;o=[(0,-.0098),(L,-.0062),(L,.0062),(0,.0098)];th=math.atan2(dz,dx)
        d0,d1=.0135,.0092
        o=arc(L,0,d1,-pi/2,pi/2,8)+arc(0,0,d0,pi/2,3*pi/2,10)
        hol=[rnd([(.024,-.0052),(.070,-.0036),(.070,.0036),(.024,.0052)],.0034,3)]
        return k.plate(o,yb,yf,'blued',hol,.0009,a=th)
    p.append(arm(1,0,-.0336,-.0396));p.append(arm(0,1,-.1045,-.1112))
    p.append(k.ycyl(.0035,-.0206,-.0330,'steel',x=ARM,seg=14,bev=.0004));p.append(k.ycyl(.0056,-.0312,-.0330,'brass',x=ARM,seg=14));p.append(k.dome(.0050,.0022,'brass',-.0394,ARM,0,12))
    p.append(k.ycyl(.0035,-.1100,-.1290,'steel',z=ARM,seg=14));p.append(k.ycyl(.0060,-.1110,-.1142,'brass',z=ARM,seg=14));p.append(k.dome(.0060,.0030,'brass',-.1272,0,ARM,14))
    crk=b.join(p)
    # pedestal head
    for i in range(NX):
        x=colX(i);zb=BUSZ+BUSP*i;zp=zb-ARM
        b.node(f'C.crk.{i}',crk)
        # bearing pedestal
        h=zp-.013-ZBED
        pr=[(0,0),(.026,0),(.026,.004),(.020,.0065),(.0165,.012),(.0115,.020)]
        pr=[(r,z if h>.05 else z*h/.06) for r,z in pr]+[(.0092,h*.55+.01 if h>.05 else h*.6),(.0105,h-.006),(.0125,h),(0,h)]
        ped=[(b.lathe(pr,'green',20),TR(x,-.0725,ZBED))]
        ped.append((b.lathe([(.0097,-.0125),(.0185,-.0125),(.0195,-.0115),(.0195,.0115),(.0185,.0125),(.0097,.0125),(.0097,-.0125)],'green',22),FR(x,-.0725,zp)))
        ped.append((b.ring(.0150,.0097,.029,'bronze',20,.0008),FR(x,-.0725,zp)))
        ped.append((b.lathe([(0,0),(.0035,0),(.0035,.004),(.0062,.006),(.0068,.012),(.0060,.0135),(.0045,.0135),(.0040,.0105),(0,.0105)],'brass',14),TR(x,-.0725,zp+.0188)))
        ped.append(k.hexb(.0045,.004,'steel',TR(x-.0195,-.0725+.0,ZBED+.003)));ped.append(k.hexb(.0045,.004,'steel',TR(x+.0195,-.0725,ZBED+.003)))
        b.put(b.join(ped),name=f'C.ped.{i}')
        # bus rod with vertical yoke at its end
        out=rnd(rect(-.0160,-.0385,.0160,.0175),.0060,3);slot=arc(0,.0035,.00365,0,pi,6)+arc(0,-.0225,.00365,pi,2*pi,6)
        xe=x-.0150
        q=[k.xbar(circ(.007,16),-3.1,xe,'steel',y=BUSY,z=zb,bev=.0006)]
        q.append(k.plate(out,-.1152,-.1248,'brass',[slot],.0010,x=x,z=zb))
        q.append((b.lathe([(.0065,0),(.0108,.0006),(.0115,.0016),(.0115,.0180),(.0085,.0200),(.0085,.0240),(.0065,.0245),(.0065,0)],'brass',18),AX(x-.016-.0245,BUSY,zb)))
        cf=b.lathe([(.0069,0),(.0098,0),(.0105,.0008),(.0105,.0132),(.0098,.0140),(.0069,.0140),(.0069,0)],'s%d'%i,18)
        q.append((cf,AX(x-.058,BUSY,zb)));q.append((cf,AX(-3.052,BUSY,zb)))
        # sleeve coupling to B's rod
        q.append((b.lathe([(.0069,-.030),(.0098,-.030),(.0110,-.0285),(.0110,-.008),(.0094,-.006),(.0094,.006),(.0110,.008),(.0110,.0285),(.0098,.030),(.0069,.030)],'brass',18),AX(-3.1,BUSY,zb)))
        b.node(f'C.bus.{i}',b.join(q))
    # comb posts carrying the bus rods
    post=b.join([k.zbar(rnd(rect(-.010,-.1075,.010,-.0915),.003,2),ZBED,.528,'green',bev=.001),k.box(-.020,.020,-.128,-.062,ZBED,ZBED+.012,'green',.003),(b.lathe([(0,0),(.011,0),(.012,.002),(.006,.006),(.0055,.010),(.0105,.015),(.0115,.021),(.0085,.027),(0,.029)],'brass',16),TR(0,-.0995,.527))]+[k.hexb(.0050,.0045,'steel',TR(0,y,ZBED+.0115)) for y in(-.119,-.071)])
    bush=b.join([(b.lathe([(.0072,-.013),(.0125,-.013),(.0135,-.012),(.0135,-.0095),(.0115,-.0085),(.0115,.0085),(.0135,.0095),(.0135,.012),(.0125,.013),(.0072,.013),(.0072,-.013)],'bronze',20),AX(0,BUSY,0)),k.box(-.0085,.0085,-.1115,-.1060,-.008,.008,'green',.0015)])
    for i in range(NX):
        x=colX(i)-.118;b.put(post,(x,0,0),name=f'C.comb.{i}')
        for j in range(i,NX):b.put(bush,(x,0,BUSZ+BUSP*j),name=f'C.busbush.{i}.{j}')
def build_counter(b,k):
    # brass wheels on the cornice and the counterweights of the column rods
    R=RS;gr=[(R,-.0026),(R-.00184,-.00184),(R-.0026,0),(R-.00184,.00184),(R,.0026)];prof=[(.051,-.0035),(R+.0010,-.0055),(R+.0042,-.0060),(R+.0050,-.0052),(R+.0050,-.0042),*gr,(R+.0050,.0042),(R+.0050,.0052),(R+.0042,.0060),(R+.0010,.0055),(.051,.0035),(.051,-.0035)]
    whe=b.extrude(circ(.0520,44),.005,'brass',[circ(.005,12)]+[kidney(.0135,.0485,2*pi*j/6,2*pi*(j+1)/6,.0065,.0055,6) for j in range(6)],.0006)
    hub=b.lathe([(.0045,-.012),(.0090,-.012),(.0100,-.011),(.0115,-.004),(.0115,.004),(.0100,.011),(.0090,.012),(.0045,.012),(.0045,-.012)],'brass',18)
    sh=b.join([(b.lathe(prof,'brass',44),AX()),(whe,AX()),(hub,AX())])
    base=ZS-4.184
    ck=rnd([(-.030,0),(.030,0),(.030,.006),(.012,.012),(.0095,base-.004),(.0095,base+.006),(-.0095,base+.006),(-.0095,base-.004),(-.012,.012),(-.030,.006)],[.002,.002,.002,.006,.004,.009,.009,.004,.006,.002],3)
    chk=b.extrude(ck,.0045,'green',(),.0007,z0=0)
    br=b.join([(chk,AX(-.0180,0,0)),(chk,AX(.0135,0,0)),k.box(-.020,.020,-.032,.032,-.001,.0035,'green',.0012),(b.cyl(.0044,.044,'steel',12),AX(0,0,base)),(b.lathe([(0,0),(.0062,0),(.0062,.003),(.004,.005),(0,.0055)],'brass',14),AX(.0180,0,base)),(b.lathe([(0,0),(.0062,0),(.0062,.003),(.004,.005),(0,.0055)],'brass',14),Matrix.Translation((-.0180,0,base))@Matrix.Rotation(pi,4,'Z')@AX())])
    for i in range(NX):
        x=colX(i)+ARM;b.node(f'C.csh.{i}',sh);b.put(br,(x,YS,4.184),name=f'C.cheek.{i}')
        w=[(b.lathe([(0,-.060),(.0200,-.060),(.0235,-.0565),(.0245,-.052),(.0245,-.016),(.0220,-.0140),(.0220,.0090),(.0245,.0110),(.0245,.044),(.0225,.0485),(.0120,.054),(.0060,.058),(.0040,.066),(0,.067)],'brass',26),Matrix()),
           (b.lathe([(.0215,-.0135),(.0236,-.0135),(.0236,.0085),(.0215,.0085),(.0215,-.0135)],'s%d'%i,26),Matrix())]
        b.node(f'C.cw.{i}',b.join(w))
# ------------------------------------------------------------------------------------------------ drums
def build_drums(b,k):
    th0=REST-OFF
    p=[]
    prof=[(.0885,0),(.1040,0),(.1050,.0008),(.1050,.0018),(.0981,.0027),(.09735,.0034),(.09735,.0200),(.0981,.0207),(.1050,.0216),(.1050,.0226),(.1040,.0234),(.0885,.0234),(.0885,0)]
    p.append(k.ylathe(prof,-.0383,'brass',seg=72))
    p.append(k.plate(circ(.0892,48),-.0445,-.0530,'brass',[circ(.0063,14)]+[kidney(.0235,.0838,2*pi*j/5+.3,2*pi*(j+1)/5+.3,.0130,.0085,10) for j in range(5)],.0010))
    p.append(k.yring(.0878,.0530,-.0527,-.0566,'brass',seg=56,bev=.0005));p.append(k.yring(.0868,.0648,-.0562,-.0577,'enamel',seg=56,bev=.0003))
    q=[]
    for j in range(-14,15):
        a=th0+AZ_*.25*j;m=4
        if j%4==0:q.append(rtick(a,.0655,.0730,.0016))
        elif j%2==0:q.append(rtick(a,.0655,.0708,.0010))
        else:q.append(rtick(a,.0655,.0695,.0006))
    n=72
    for j in range(n):
        a0,a1=th0-AZ_*3.5+AZ_*7*j/n,th0-AZ_*3.5+AZ_*7*(j+1)/n;q.append([(.0651*C_(a0),.0651*S_(a0)),(.0657*C_(a0),.0657*S_(a0)),(.0657*C_(a1),.0657*S_(a1)),(.0651*C_(a1),.0651*S_(a1))])
    p.append(k.quads(q,'black',FR(0,-.05778,0)))
    for j in range(-3,4):
        a=th0+AZ_*j;p.append(k.text(('−%d'%-j if j<0 else str(j)),.0170,'black',FR(.0800*C_(a),-.0578,.0800*S_(a),a-pi/2)))
    p.append(k.text('BIAS',.0135,'black',FR(.0768*C_(th0+pi),-.0578,.0768*S_(th0+pi),th0+pi/2)))
    # sleeve, spring collet, cord pin
    p.append(k.ylathe([(.0062,0),(.0120,0),(.0130,.001),(.0130,.0080),(.0165,.0090),(.0175,.0100),(.0175,.0140),(.0150,.0160),(.0150,.0290),(.0215,.0310),(.0225,.0320),(.0225,.0375),(.0170,.0390),(.0150,.0450),(.0135,.0465),(.0062,.0465),(.0062,0)],-.0150,'brass',seg=26))
    a=pi/2-A0;p.append((b.cyl(.0024,.0075,'blued',10,.0004,z0=.0965),Matrix.Translation((0,YC+PC*(0-A0)/(2*pi),0))@Matrix.Rotation(-a,4,'Y')@Matrix.Rotation(pi/2,4,'Y')))
    drum=b.join(p)
    # dog, built pointing along +x
    d0=.0535;d1=.0648
    o=sector(d0,.0643,-.235,.105,8)
    dog=[k.plate(o,-.0567,-.0645,'gilt',bev=.0008),k.plate([(d1-.001,-.0030),(.0725,-.0003),(.0725,.0003),(d1-.001,.0030)],-.0581,-.0606,'blued',bev=.0003),
         k.ycyl(DP,-.0635,-.0744,'ruby',x=DOGR,seg=18,bev=.0007),k.ycyl(.0056,-.0635,-.0660,'gilt',x=DOGR,seg=18),k.knurl(.0046,.0034,12,'brass',-.0644,.0588,-.0105),k.dome(.0026,.0012,'blued',-.0677,.0588,-.0105,10)]
    dog=b.join(dog)
    # finger (at rest angle)
    L=.0655;da=math.asin(FW/.0150);o=[(L,-FW),(L+.0030,-FW+.0005),(L+.0085,-.0022),(L+.0110,0),(L+.0085,.0022),(L+.0030,FW-.0005),(L,FW)]+arc(0,0,.0150,da,2*pi-da,22)
    fin=b.join([k.plate(o,-.0690,-.0735,'copper',[circ(.0062,14)],.0007,a=REST)])
    # pinion, arbor, overload barrel and hand
    g=b.gear(.0025,20,.016,'steel',.0058)
    p=[(g,FR(0,0,0)),k.ycyl(.006,.1070,-.0820,'steel',seg=16),k.ycyl(.0110,.0129,.0078,'brass',seg=18),k.ycyl(.0092,-.0619,-.0688,'steel',seg=18),k.ycyl(.0100,-.0078,-.0125,'brass',seg=18)]
    p.append(k.ylathe([(0,0),(.0150,0),(.0160,.0006),(.0160,.0032),(.0150,.0037),(0,.0037)],-.0737,'brass',seg=24))
    up=[(-.0430,0)]+[(-.0345+.0085*C_(t),.0085*S_(t)) for t in np.linspace(pi*.92,.37,7)]+[(-.0185,.0030)]+[(.0135*C_(t),.0135*S_(t)) for t in np.linspace(pi-.23,.24,8)]+[(.0866,.0024)]+[(.0940+.0078*C_(t),.0078*S_(t)) for t in np.linspace(pi-.31,.21,7)]+[(.1035,.0016),(.1150,.0016),(.1188,0)]
    hand=up+[(x,-z) for x,z in up[-2:0:-1]]
    p.append(k.plate(hand[::-1],-.0775,-.0802,'blued',[circ(.0047,14,.0940)],.0007,a=REST))
    p.append(k.dome(.0088,.0062,'brass',-.0800,seg=18))
    p.append(k.ylathe([(.0055,0),(.0085,0),(.0085,.006),(.0055,.006),(.0055,0)],.1045,'brass',seg=14))  # hairspring collet
    pin=b.join(p)
    # static: bracket + sector dial + rear bearing
    s=[]
    P1=(.12*C_(math.radians(40)),.12*S_(math.radians(40)));P2=(.12*C_(math.radians(88)),.12*S_(math.radians(88)));P3=(SPR*C_(SPO),SPR*S_(SPO))
    for P,w,t in((P1,.0150,.0090),(P2,.0150,.0086),(P3,.0140,.0082)):
        L=math.hypot(*P);s.append((b.bar([(P[0]*.0145/L,P[1]*.0145/L),P],w,t,'green',0),FR(0,.0265,0)))
    s.append(k.plate(rnd(rect(-.0315,-.0600,.0315,.0600),.010,4),.0424,.0320,'green',[circ(.0080,18)],.0015))
    s.append(k.plate(rnd([(-.020,-.0560),(.020,-.0560),(.0125,0),(.020,.0560),(-.020,.0560),(-.0125,0)],.006,3),.0325,.0290,'green',[circ(.0070,18)],.0010))
    s.append(k.ylathe([(.0062,0),(.0190,0),(.0200,.001),(.0200,.0110),(.0165,.0140),(.0125,.0180),(.0062,.0180),(.0062,0)],.0322,'green',seg=26));s.append(k.yring(.0110,.0061,.0150,.0133,'ruby',seg=20))
    for x in(-.0220,.0220):
        for z in(-.0480,.0480):s.append(k.hexb(.0062,.0046,'steel',FR(x,.0324,z)))
    for P in(P1,P2):
        s.append(k.ylathe([(0,0),(.0075,0),(.0075,.004),(.0046,.007),(.0042,.0125),(.0042,.0840),(.0060,.0870),(.0060,.0930),(0,.0930)],.0216,'brass',P[0],P[1],16))
        s.append(k.dome(.0042,.0018,'blued',-.0746,P[0],P[1],12))
    s.append(k.ylathe([(0,0),(.0062,0),(.0062,.003),(.0036,.005),(.0036,.0440),(.0055,.0450),(.0055,.0500),(0,.0510)],.0222,'steel',P3[0],P3[1],14))
    a0,a1=REST-.14,REST+YMAX+.14
    s.append(k.plate(sector(.1080,.1318,a0,a1,30),-.0713,-.0734,'brass',bev=.0005));s.append(k.plate(sector(.1092,.1306,a0+.012,a1-.012,30),-.0732,-.0746,'enamel',bev=.0003))
    q=[]
    for j in range(0,23):
        a=REST+1.6*.05*j;L,w=(.0075,.0011) if j%10==0 else ((.0052,.0008) if j%2==0 else (.0036,.0005));q.append(rtick(a,.1100,.1100+L,w))
    s.append(k.quads(q,'black',FR(0,-.07468,0)))
    for y,t in((0,'0'),(.5,'½'),(1,'1')):
        a=REST+1.6*y;s.append(k.text(t,.0165,'black',FR(.1240*C_(a),-.0747,.1240*S_(a),a-pi/2)))
    oh=math.asin((.003+.0016)/.1135)
    for a in(REST-oh,REST+YMAX+oh):s.append(k.ycyl(.0030,-.0740,-.0832,'ruby',x=.1135*C_(a),z=.1135*S_(a),seg=14));
    s.append((b.lathe([(.0062,0),(.0250,0),(.0250,.003),(.0235,.0042),(.0150,.0065),(.0115,.0090),(.0062,.0090),(.0062,0)],'brass',26),Matrix.Translation((0,.0846,0))@Matrix.Rotation(-pi/2,4,'X')))
    for x in(-.0185,.0185):s.append((b.cyl(.0034,.0045,'blued',10,.0006,z0=0),Matrix.Translation((x,.0862,0))@Matrix.Rotation(-pi/2,4,'X')))
    s.append((b.cyl(.0020,.0200,'steel',10,.0003,z0=0),Matrix.Translation((0,.0845,.0265))@Matrix.Rotation(-pi/2,4,'X')))
    st=b.join(s)
    for h in range(NZ):
        zd=rowZ(h)+FALL+RHO-RD
        b.put(st,(XD,0,zd),name=f'C.brk.{h}');b.node(f'C.drum.{h}',drum);b.node(f'C.dog.{h}',dog);b.node(f'C.fin.{h}',fin);b.node(f'C.pin.{h}',pin)
AZ_=.08/RD
# ------------------------------------------------------------------------------------------------ anchors (worm tuners) on the left
def build_tuners(b,k):
    zc=FALL+RHO-RA
    p=[k.plate(rnd(rect(-3.0600,.1010,-2.9940,.1560),.006,3),-.0338,-.0374,'brass',bev=.0008)]
    for x,z in((-3.0545,.1065),(-2.9995,.1065),(-2.9995,.1505),(-3.0545,.1505)):p.append(k.dome(.0030,.0018,'blued',-.0372,x,z,10))
    p.append((b.gear(.0018,20,.0060,'bronze',.004),FR(XA,-.0420,zc)))
    p.append(k.ylathe([(0,0),(.0105,0),(.0105,.0010),(.0078,.0020),(.0074,.0030),(.0074,.0278),(.0106,.0286),(.0122,.0294),(.0122,.0312),(.0070,.0328),(.0040,.0332),(0,.0334)],-.0372,'brass',XA,zc,22))
    p.append(k.box(XA-.0075,XA+.0075,-.0712,-.0700,zc-.0011,zc+.0011,'dark',.0002))
    # worm (axis z) left of the wheel
    xw=XA-.018-.0056
    p.append((b.worm(.0056,pi*.0018,.0300,'steel',1,.0017,14),TR(xw,-.0420,zc)));p.append(k.zcyl(.0026,zc-.0420,zc+.0285,'steel',xw,-.0420,12))
    for z in(zc-.0225,zc+.0205):p.append(k.box(xw-.0062,xw+.0062,-.0480,-.0368,z-.0030,z+.0030,'brass',.0012))
    p.append((b.lathe([(0,-.0230),(.0040,-.0230),(.0078,-.0205),(.0092,-.0150),(.0088,-.0085),(.0060,-.0040),(.0036,-.0015),(.0036,0),(0,0)],'ivory',16),TR(xw,-.0420,zc-.0420+.0005)))
    tun=b.join(p)
    rom=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII']
    disc=b.join([k.ylathe([(0,0),(.0225,0),(.0235,.0012),(.0235,.0030),(.0215,.0042),(.0205,.0036),(.0200,.0026),(0,.0026)],-.0198,'brass',seg=28),k.ycyl(.0203,-.0215,-.0228,'enamel',seg=28,bev=.0003)])
    for h in range(NZ):
        z=rowZ(h);b.put(tun,(0,0,z),name=f'C.tun.{h}');b.put(disc,(-3.045,0,z+.010),name=f'C.disc.{h}')
        b.put(k.text(rom[h],.0205 if len(rom[h])<4 else .0165,'black',Matrix())[0],rot=FR(-3.045,-.02290,z+.010),name=f'C.rom.{h}')
# ------------------------------------------------------------------------------------------------ frame
def build_frame(b,k):
    G='green'
    ztop=4.168
    # --- stiles : shared casting (web, flanges, mouldings, bosses, foot) + one drilled face plate each
    p=[]
    for m in(1,-1):
        q=[(.0150,-.008),(.0150,-.0168),(.0163,-.0168)]+arc(.0190,-.0160,.0026,pi+.35,2*pi,5)+[(.0216,-.0095),(.0190,-.008)]
        p.append(k.zbar([(m*x,y) for x,y in q],ZBED+.04,ztop,G));p.append(k.zbar(circ(.0013,6,m*.0160,-.0178),ZBED+.045,ztop,'gilt'))
    hol=[]
    def ob(y,z0,z1,r):return arc(y,z0+r,r,pi,2*pi,8)+arc(y,z1-r,r,0,pi,8)
    for h in range(NZ-1):hol.append(ob(.0335,rowZ(h)+.030,rowZ(h+1)-.030,.0210))
    hol.append(ob(.0335,.660,rowZ(0)-.030,.0210));hol.append(ob(.0335,.185 if 0 else .470,.600,.0210))
    web=b.extrude(rect(-.0085,ZBED+.02,.076,ztop),.011,G,hol,.0015)
    p.append((web,Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))))
    p.append(k.zbar(rnd(rect(-.017,.0745,.017,.0850),.0025,2),ZBED+.02,ztop,G))
    bo=b.lathe([(0,0),(.0150,0),(.0150,.0700),(.0185,.0735),(.0185,.0832),(0,.0832)],G,18)
    cp=b.lathe([(0,0),(.0095,0),(.0095,.0022),(.0055,.0052),(0,.0056)],'brass',14)
    for h in range(NZ):p.append((bo,FR(0,.0750,rowZ(h))));p.append((cp,Matrix.Translation((0,.0848,rowZ(h)))@Matrix.Rotation(-pi/2,4,'X')))
    p.append(k.box(-.036,.036,-.044,.105,ZBED-.001,ZBED+.020,G,.004));p.append(k.box(-.029,.029,-.034,.097,ZBED+.018,ZBED+.040,G,.006));p.append(k.box(-.0235,.0235,-.0275,.091,ZBED+.038,ZBED+.056,G,.007))
    for y in(-.036,.090):
        for s in(-1,1):p.append(k.hexb(.0052,.0048,'steel',TR(s*.0285,y,ZBED+.0195)))
    p.append(k.box(-.026,.026,-.0255,.090,4.014,4.032,G,.003));p.append(k.box(-.0235,.0235,-.0235,.088,4.006,4.016,'brass',.0025))
    stile=b.join(p)
    for i in range(NX):
        b.put(stile,(colX(i),0,0),name=f'C.stile.{i}')
        zp=BUSZ+BUSP*i-ARM
        pl=k.plate(rect(-.0153,ZBED+.04,.0153,ztop),-.0080,-.0200,G,[circ(.0064,12,0,rowZ(h)) for h in range(NZ)]+[circ(.0066,12,0,zp)],0)
        ln=[]
        for s in(-1,1):ln.append([(s*.0118-.0006,ZBED+.11),(s*.0118+.0006,ZBED+.11),(s*.0118+.0006,4.0),(s*.0118-.0006,4.0)])
        b.put(b.join([pl,k.quads(ln,'gilt',FR(0,-.02012,0))]),(colX(i),0,0),name=f'C.face.{i}')
    cb=b.lathe([(.0066,0),(.0150,0),(.0158,.0008),(.0158,.0016),(.0066,.0016),(.0066,0)],'brass',20);cr=b.ring(.0105,.0052,.0022,'ruby',18,.0004)
    crb=b.join([(cb,FR(0,-.0199,0)),(cr,FR(0,-.0208,0))])
    for i in range(NX):b.put(crb,(colX(i),0,BUSZ+BUSP*i-ARM),name=f'C.crkboss.{i}')
    # --- left standard
    ps=[(-.040,.085),(-.040,-.0150)]+arc(-.0372,-.0172,.0028,pi,pi*1.5,3)+[(-.0325,-.0178),(-.0310,-.0200),(.0310,-.0200),(.0325,-.0178)]+arc(.0372,-.0172,.0028,-pi/2,0,3)+[(.040,-.0150),(.040,.085)]
    L=[k.zbar(ps,ZBED+.03,ztop,G,x=-3.045),k.box(-3.094,-2.992,-.050,.110,ZBED-.001,ZBED+.022,G,.004),k.box(-3.090,-3.000,-.040,.102,ZBED+.020,ZBED+.044,G,.007),k.box(-3.088,-3.002,-.032,.097,ZBED+.042,ZBED+.060,G,.007),k.box(-3.0895,-3.0005,-.0275,.092,4.014,4.032,G,.004),k.box(-3.0875,-3.0025,-.0255,.090,4.006,4.016,'brass',.0025)]
    for s in(-1,1):
        for y in(-.041,.101):L.append(k.hexb(.0060,.0052,'steel',TR(-3.043+s*.041,y,ZBED+.0215)))
    ln=lining(-3.0715,ZBED+.085,-3.0185,.585,.006,.0013)
    L.append(k.quads(ln,'gilt',FR(0,-.02012,0)))
    sd=[]
    for z0,z1 in((.12,.60),(.64,1.62),(1.66,2.64),(2.68,3.66),(3.70,3.99)):sd+=lining(-.070,z0,.004,z1,.010,.0016)
    L.append(k.quads(sd,'gilt',SD(-3.08512,0,0)))
    b.put(b.join(L),name='C.leftpost')
    # --- drum post : twin columns, the arbors run between them
    D=[]
    for m in(-1,1):
        q=[(.0080,.0850),(.0080,.0445),(.0105,.0420),(.0275,.0420),(.0290,.0440)]+arc(.0312,.0452,.0028,-pi/2,0,3)+[(.0340,.0470),(.0340,.0850)]
        D.append(k.zbar([(m*x,y) for x,y in q],ZBED+.03,ztop,G,x=XD))
        D.append(k.quads([[(XD+m*.0190-.0007,.16),(XD+m*.0190+.0007,.16),(XD+m*.0190+.0007,3.99),(XD+m*.0190-.0007,3.99)]],'gilt',FR(0,.04188,0)))
    for h in range(-2,NZ):
        z=rowZ(h)+.038+.135;D.append(k.box(XD-.0090,XD+.0090,.0500,.0780,z-.016,z+.016,G,.004))
    D+=[k.box(XD-.050,XD+.050,.016,.118,ZBED-.001,ZBED+.022,G,.004),k.box(XD-.044,XD+.044,.026,.106,ZBED+.020,ZBED+.044,G,.007),k.box(XD-.039,XD+.039,.033,.099,ZBED+.042,ZBED+.060,G,.007),k.box(XD-.042,XD+.042,.032,.092,4.014,4.032,G,.004),k.box(XD-.040,XD+.040,.034,.090,4.006,4.016,'brass',.0025)]
    for s in(-1,1):
        for y in(.024,.110):D.append(k.hexb(.0060,.0052,'steel',TR(XD+s*.041,y,ZBED+.0215)))
    b.put(b.join(D),name='C.drumpost')
    # --- bed plate
    sec=[(-.205,0),(-.205,.014),(-.201,.018),(-.180,.018)]+arc(-.180,.030,.012,-pi/2,0,1)[:0]+[(-.176,.021),(-.172,.030),(-.171,.039),(-.165,.045),(.128,.045),(.134,.039),(.135,.030),(.139,.021),(.143,.018),(.161,.018),(.165,.014),(.165,0)]
    B_=[k.xbar(sec,-3.098,-.437,G,bev=.003)]
    for i in range(10):
        x=-3.05+.2855*i
        for y in(-.1915,.1525):B_.append(k.hexb(.0085,.0070,'steel',TR(x,y,.0175)));B_.append((b.cyl(.0110,.0018,'steel',18,.0004,z0=0),TR(x,y,.0174)))
    b.put(b.join(B_),name='C.bed')
    # --- transom with name plate
    ts=rnd([(-.034,.600),(-.020,.600),(-.020,.680),(-.034,.680)],.002,2)
    T=[k.xbar(ts,XL,XR,G,bev=.001)]
    for z0,z1 in((.597,.605),(.675,.683)):T.append(k.xbar(rnd(rect(-.0385,z0,-.030,z1),.0030,3),XL,XR,'brass'))
    T.append(k.plate(rnd(rect(-.36,-.0245,.36,.0245),.007,3),-.0335,-.0368,'brass',bev=.0012,x=-1.80,z=.640));T.append(k.plate(rnd(rect(-.352,-.0185,.352,.0185),.004,3),-.0365,-.0378,'enamel',bev=.0004,x=-1.80,z=.640))
    T.append(k.text('THE  HIDDEN  LAYER  ·  96  LEVERS  ·  12  SUMS',.0300,'black',FR(-1.80,-.03795,.6395)))
    ln=[]
    for x0,x1 in((-3.068,-2.190),(-1.410,XR-.018)):ln+=lining(x0,.6130,x1,.6670,.008,.0016)
    T.append(k.quads(ln,'gilt',FR(0,-.03412,0)))
    for x in(XL-.003,XR-.001):T.append(k.box(x,x+.004,-.0395,-.0180,.5965,.6835,'brass',.0015))
    b.put(b.join(T),name='C.transom')
    # --- rod bushes
    bu=[(b.lathe([(.0068,-.015),(.0088,-.015),(.0110,-.0142),(.0110,-.0115),(.0090,-.0105),(.0090,.0105),(.0110,.0115),(.0110,.0142),(.0088,.015),(.0068,.015),(.0068,-.015)],'bronze',18),TR(0,YR,0))]
    for s in(-1,1):bu.append(k.box(s*.0078,s*.0190,-.0203,-.0080,-.0085,.0085,'brass',.0010));bu.append((b.cyl(.0026,.003,'blued',8,.0004,z0=0),Matrix.Translation((s*.0140,-.0082,0))@Matrix.Rotation(-pi/2,4,'X')))
    bu=b.join(bu)
    for i in range(NX):
        x=colX(i)+ARM
        for z in(.640,*(rowZ(h)+.158 for h in(2,5,8,11))):b.put(bu,(x,0,z),name=f'C.rodbush.{i}.{z:.2f}')
    # --- back girts and buttresses
    gs=rnd([(.0848,0),(.0990,0),(.0990,.010),(.0930,.0145),(.0930,.0335),(.0990,.038),(.0990,.048),(.0848,.048)],.0018,2)
    gi=b.join([k.xbar(gs,-3.085,XD+.034,G,bev=.001)])
    for z in(.616,rowZ(2)+.150,rowZ(5)+.150,rowZ(8)+.150):b.put(gi,(0,0,z),name=f'C.girt.{z:.2f}')
    def butt(H_,xs,th):
        bt=[(.0845,ZBED),(.1600,ZBED),(.1600,ZBED+.014),(.1520,ZBED+.030)]+[(.0845+.0600*(1-t)**2.2+.008*(1-t)+.010,ZBED+.04+(H_-.05)*t) for t in np.linspace(.02,1,14)]+[(.0845,ZBED+H_)]
        me=b.extrude(bt,th,G,(),.003)
        for x in xs:b.put(me,rot=Matrix(((0,0,1,x),(1,0,0,0),(0,1,0,0),(0,0,0,1))),name=f'C.but.{x:.2f}')
    butt(1.10,(-3.045,colX(2),colX(5)),.016);butt(.70,(XD-.021,XD+.021),.014)
    # --- arcade under the transom (behind the rods)
    def arch(w):
        z0,z1,zc=.440,.606,.592;n=18;hw=w/2-.006
        o=[(-w/2,z1),(-w/2,z0)]+[(-w/2+.006,z0)]+[(-hw*C_(pi*t/n),z0+(zc-z0)*S_(pi*t/n)**.85) for t in range(1,n)]+[(w/2-.006,z0),(w/2,z0),(w/2,z1)]
        ho=[circ(.0130,14,m*(w/2-.0240),z1-.0300) for m in(-1,1)]+[circ(.0060,10,m*(w/2-.0520),z1-.0195) for m in(-1,1)]
        q=[k.plate(o,.0130,.0045,G,ho,.0012)]
        for m in(-1,1):q.append(k.yring(.0155,.0128,.0046,.0026,'gilt',m*(w/2-.0240),z1-.0300,20,.0006))
        return b.join(q)
    am=arch(XP-.0108)
    for i in range(NX-1):b.put(am,(colX(i)+XP/2,0,0),name=f'C.arch.{i}')
    xa_,xb_=-3.0052,colX(0)-.0054;b.put(arch(xb_-xa_),((xa_+xb_)/2,0,0),name='C.arch.l')
    xa_,xb_=colX(7)+.0054,XD-.0338;b.put(arch(xb_-xa_),((xa_+xb_)/2,0.0,0),name='C.arch.r')
    # --- cornice
    xa,xb=-3.098,-.437
    f=[(-.032,4.030),(-.044,4.030),(-.046,4.032),(-.046,4.041),(-.050,4.0435)]+arc(-.0500,4.0475,.0040,-pi/2,-pi*1.5,5)[1:]+[(-.046,4.054),(-.046,4.130),(-.050,4.132),(-.050,4.137)]+[(-.054,4.1385),(-.0585,4.1425),(-.0615,4.1480),(-.0660,4.1535),(-.0720,4.1570),(-.0785,4.1580),(-.0800,4.1600),(-.0800,4.1680),(-.032,4.168)]
    Cn=[k.xbar(f[::-1],xa,xb,G,bev=.0012)]
    bk=[(.066,4.040),(.098,4.040),(.098,4.052),(.094,4.056),(.094,4.140),(.098,4.146),(.100,4.168),(.066,4.168)]
    Cn.append(k.xbar(bk,xa,xb,G,bev=.0012))
    tp=rect(xa,-.088,xb,.130)
    ho=[]
    for i in range(NX):ho+=[circ(.0085,14,colX(i)+ARM,YR),circ(.0085,14,colX(i)+ARM,YS+RS)]
    Cn.append((b.extrude(tp,.016,G,ho,.004,z0=4.168),Matrix()))
    ey=b.lathe([(.0060,-.018),(.0086,-.018),(.0086,0),(.0130,0),(.0135,.0015),(.0090,.0040),(.0060,.0040),(.0060,-.018)],'brass',16)
    for i in range(NX):
        for y in(YR,YS+RS):Cn.append((ey,TR(colX(i)+ARM,y,4.184)))
    # end caps
    for x in(xa+.0005,xb-.0125):Cn.append(k.box(x,x+.012,-.040,.092,4.034,4.170,G,.002))
    # brass beads along the cornice
    Cn.append(k.xbar(circ(.0034,10),xa,xb,'brass',y=-.0880,z=4.176));Cn.append(k.xbar(circ(.0026,10),xa,xb,'brass',y=-.0500,z=4.0475))
    ln=[[(xa+.02,z),(xb-.02,z),(xb-.02,z+.0013),(xa+.02,z+.0013)] for z in(4.0585,4.1245)]
    Cn.append(k.quads(ln,'gilt',FR(0,-.04612,0)))
    b.put(b.join(Cn),name='C.cornice')
    nm=['x0','x1','x2','x3','R0','R1','R2','R3']          # channel names as engraved on stations A (R0-R3) and B (x0-x3)
    mb=b.join([k.ylathe([(0,0),(.0300,0),(.0310,.0015),(.0310,.0045),(.0285,.0065),(.0268,.0055),(.0262,.0042),(0,.0042)],-.0455,'brass',seg=34)])
    for i in range(NX):
        x=colX(i)+ARM;b.put(mb,(x,0,4.092),name=f'C.medal.{i}');b.put(b.join([k.ycyl(.0265,-.0490,-.0506,'s%d'%i,seg=30,bev=.0004),k.ycyl(.0192,-.0500,-.0512,'enamel',seg=28,bev=.0004),k.text(nm[i],.0215,'black',FR(0,-.0513,-.0005))]),(x,0,4.092),name=f'C.medface.{i}')
    # consoles between the medallions
    cs=[(-.0450,4.151),(-.0700,4.151),(-.0725,4.1450),(-.0700,4.1385),(-.0630,4.1330),(-.0590,4.1250),(-.0580,4.1120),(-.0560,4.1010),(-.0500,4.0930),(-.0450,4.0920)]
    co=b.join([k.xbar(rnd(cs[::-1],.002,2),-.0110,.0110,G,bev=.0012),(b.sphere(.0050,'gilt',12),TR(0,-.0600,4.1100)),k.quads([[(-.0085,4.0960),(.0085,4.0960),(.0085,4.0970),(-.0085,4.0970)]],'gilt',FR(0,-.0555,0))])
    for i in range(NX+1):b.put(co,(colX(i)+ARM-XP/2 if i<NX else -.4595,0,0),name=f'C.console.{i}')
    # cresting along the front of the cornice
    ri=b.ring(.0178,.0128,.0060,G,18,.0010);ba=b.sphere(.0046,'gilt',10);sp=b.lathe([(0,0),(.0034,.001),(.0026,.006),(.0048,.013),(.0034,.020),(0,.030)],'gilt',8)
    cr=[k.xbar(rnd(rect(-.0875,4.1835,-.0795,4.1905),.0015,2),-XP/2,XP/2,G)]
    for j in range(6):
        x=-XP/2+XP/6*(j+.5);cr.append((ri,FR(x,-.0835,4.2075)));cr.append((ba,TR(x,-.0835,4.2300)));cr.append((sp,TR(x+XP/12 if j<5 else -XP/2+.0001,-.0835,4.1895)))
    cr=b.join(cr)
    for i in range(9):b.put(cr,(-3.098+XP/2+.0005+XP*i,0,0),name=f'C.crest.{i}')
    # finials
    fi=b.lathe([(0,0),(.034,0),(.036,.004),(.030,.010),(.016,.016),(.012,.026),(.015,.036),(.031,.052),(.037,.070),(.033,.086),(.018,.098),(.011,.106),(.014,.112),(.010,.122),(.004,.134),(0,.138)],'brass',30)
    for x in(-3.048,-.487):b.put(fi,(x,.004,4.184),name=f'C.finial.{x:.2f}')
def build(b):
    k=K(b)
    sv=sheave(b,k);lv=lever(b,k);rd=rider(b,k);sd=saddle(b,k);rl=rail(b,k)
    for h in range(NZ):
        b.put(rl,(0,0,rowZ(h)),name=f'C.rail.{h}')
        for i in range(NX):
            q=f'{h}.{i}';b.node('C.lev.'+q,lv);b.node('C.rid.'+q,rd);b.node('C.sad.'+q,sd)
            b.node('C.pul.'+q,sv);b.node('C.gl.'+q,sv);b.node('C.gr.'+q,sv)
    build_columns(b,k);build_cranks(b,k);build_counter(b,k);build_drums(b,k);build_tuners(b,k);build_frame(b,k)
    us={o.data.name:len(o.data.vertices) for o in b.col.objects};print('C: objects',len(b.col.objects),'unique verts',sum(us.values()),'top',sorted(us.items(),key=lambda e:-e[1])[:6])
