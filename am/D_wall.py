# D_wall.py : the weight wall of station D : levers, clamps, pulleys, carriages, columns (mullion, rail, scale), bars and their rollers.
from D_util import *
import os
MB,MR,MS,MT,MK=os.environ.get('DMAT','blued,dark,green,gilt,green').split(',')
def lever(b,G):
    hw,re,e=.0085,.0105,.106;d=math.asin(hw/re)
    o=[(re*math.sin(-d+(2*d)*0+a)+0,e+re*math.cos(a)) for a in ()]
    o=[(re*math.cos(a),e+re*math.sin(a)) for a in [(-pi/2+d)+(pi+pi-2*d)*i/14 for i in range(15)]]
    o+=[(re*math.cos(a),-e+re*math.sin(a)) for a in [(pi/2+d)+(2*pi-2*d)*i/14 for i in range(15)]]
    P=[XZ(b,o,.006,'blued',bevel=.0008)]
    for s in(-1,1):P.append(bx(b,-.0043,.0043,-.0033,-.0026,s*.0108,s*.0972,'enamel',.0002))
    t=[]
    for k in range(2,12):
        z=.0085*k
        for s in(-1,1):
            if k<=11:w=.0040 if k in(5,10) else .0026;h=.00075 if k in(5,10) else .0005;t.append((-.0043,-.0043+2*w if k in(5,10) else -.0010,s*z-h,s*z+h))
    P.append(tabs(b,t,-.0034,-.0033,'black'))
    P+=[ringy(b,.0078,.0052,-.0035,-.0028,'brass',seg=20,bevel=.0002),cy(b,.0054,-.0034,-.0028,'ruby',seg=18,bevel=.0003)]
    for s in(-1,1):P.append(ly(b,[(0,-.0042),(.0038,-.0042),(.0050,-.0034),(.0056,-.0029),(0,-.0029)],'brass',z=s*.1065,seg=16))
    P+=[ly(b,[(0,.0028),(.0068,.0028),(.0064,.0046),(.0064,.0105),(.003,.0105),(.003,.0105)],'brass',seg=18),cy(b,.0030,.0100,.0280,'steel',seg=12)]
    P+=[cy(b,.0035,.0028,.0225,'steel',z=G.ARM,seg=14,bevel=.0005),cy(b,.0055,.0028,.0050,'brass',z=G.ARM,seg=14,bevel=.0004)]
    return b.join(P)
def clamp(b,G):
    X,Yf,Yb,x,yf,yb,l=.0125,-.0075,.0055,.0088,-.0036,.0033,.0072
    o=[(-X,Yf),(X,Yf),(X,Yb),(l,Yb),(l,yb),(x,yb),(x,yf),(-x,yf),(-x,yb),(-l,yb),(-l,Yb),(-X,Yb)]
    P=[(b.extrude(o,.021,'brass',bevel=.0007),Matrix())]
    P+=[cx(b,.0024,.0120,.0158,'steel',seg=10),(knob(b,.0056,.0058,'brass',12),xf((.0152,0,0),ZtoX)),lx(b,[(0,.0210),(.0040,.0210),(.0030,.0222),(0,.0226)],'brass',seg=12)]
    P+=[cy(b,.0028,-.0245,-.0070,'steel',seg=12),ly(b,[(0,-.0110),(.0046,-.0110),(.0060,-.0100),(.0070,-.0074),(0,-.0074)],'brass',seg=16),
        ly(b,[(0,-.0262),(.0020,-.0260),(.0038,-.0250),(.0046,-.0236),(.0048,-.0213),(0,-.0213)],'blued',seg=14)]
    return b.join(P)
def moving(b,G):
    P=sheave(b,G.RHO,G.RC,.009,'gilt',.0212,.0030,5,.0056,.0032,seg=30,hubw=.0046)
    P.append((b.cyl(.0010,.0006,'ruby',8,.0002),xf((.0134,-.0037,0),ZtoY)))
    return b.join(P)
def guide(b,G):
    P=sheave(b,G.RG,G.RC,.009,'steel',.0152,.0027,0,.0046,seg=26,hubw=.0046)
    P.append(ringy(b,.0046,.0027,-.0047,.0047,'brass',seg=14,bevel=.0003))
    P.append((b.cyl(.0011,.0008,'ruby',8,.0002),xf((.0088,-.0043,0),ZtoY)))
    return b.join(P)
def carriage(b,G):
    z=G.OG;w,rb,rc=.0060,.0090,.0118;d=math.asin(w/rb);dc=math.asin(w/rc)
    ar=lambda cx_,cz_,r,a0,a1,n:[(cx_+r*math.cos(a0+(a1-a0)*i/n),cz_+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
    o=ar(0,z,rb,-pi/2+d,1.5*pi-d,14)+ar(0,0,rc,pi/2+dc,1.5*pi-dc,8)+ar(0,-z,rb,pi/2+d,2.5*pi-d,14)+ar(0,0,rc,-pi/2+dc,pi/2-dc,8)
    P=[XZ(b,o,.0070,'brass',y=-.0210,bevel=.0009)]
    X,x,l=.0098,.0065,.0046
    c=[(-X,-.0180),(X,-.0180),(X,-.0094),(l,-.0094),(l,-.0119),(x,-.0119),(x,-.0171),(-x,-.0171),(-x,-.0119),(-l,-.0119),(-l,-.0094),(-X,-.0094)]
    P.append((b.extrude(c,.040,'brass',bevel=.0006),Matrix()))
    for s in(-1,1):
        P+=[cy(b,.0026,-.0420,-.0240,'steel',z=s*z,seg=12),ly(b,[(0,-.0290),(.0042,-.0290),(.0050,-.0280),(.0066,-.0243),(0,-.0243)],'brass',z=s*z,seg=14),
            ly(b,[(0,-.0438),(.0020,-.0436),(.0036,-.0426),(.0042,-.0414),(.0043,-.0392),(0,-.0392)],'blued',z=s*z,seg=14)]
    P+=[cy(b,.0032,-.0285,-.0243,'steel',seg=10),(knob(b,.0092,.0056,'brass',18),xf((0,-.0276,0),(pi/2,0,0))),ly(b,[(0,-.0352),(.0040,-.0348),(.0060,-.0336),(.0062,-.0330),(0,-.0330)],'gilt',seg=16)]
    P.append(XZ(b,[(.0085,-.0048),(.0125,-.0020),(.0215,-.0003),(.0215,.0003),(.0125,.0020),(.0085,.0048)],.0018,'blued',y=-.0186,bevel=.0003))
    return b.join(P)
ROWZ=lambda G,h:G.Z0+G.ZP*h
def column(b,G):
    """long fixed parts of one column, x relative to XV: mullion, carriage rail, backing strip of the scales. shared by the 24"""
    P=[];gx=-G.FALL;zt=3.932;zb=.628
    P.append(bx(b,-.012,.012,.018,.024,zb,zt,'green',.0016))
    P+=[bx(b,s*.0122-.0012,s*.0122+.0012,.0164,.0186,zb+.004,zt-.004,'brass',.0009) for s in(-1,1)]
    hol=[]
    for h in range(G.NH-1):
        z=ROWZ(G,h)-G.ARM;hol.append(caps((.035,z+.030),(.035,z+G.ZP-.030),.0130,5))
    P.append(YZ(b,rect(.0236,zb,.0462,zt),.008,'green',0,hol,.001))
    P.append(bx(b,gx-.006,gx+.006,-.0165,-.0125,zb+.004,zt-.02,MR,.0008))
    P.append(bx(b,gx+.0118,gx+.0252,-.0148,-.0124,zb+.010,zt-.03,MK,.0006))
    P.append(bx(b,gx-.0212,gx-.0108,-.0160,-.0124,zb+.010,zt-.03,'green',.0008))
    P+=shifted(arm(b,G),dz=.640)
    return b.join(P)
def arm(b,G):
    gx=-G.FALL
    return [XZ(b,taper((0,0),(gx-.0130,0),.0118,.0086),.0072,'green',y=.0144,bevel=.0012,holes=[caps((-.030,0),(-.060,0),.0085,6)]),
         ly(b,[(0,-.0127),(.0062,-.0127),(.0062,.0090),(.0082,.0110),(0,.0110)],'brass',x=gx,seg=16),ly(b,[(0,-.0126),(.0042,-.0126),(.0042,.0090),(.0060,.0110),(0,.0110)],'brass',x=gx+.0185,seg=14),ly(b,[(0,-.0126),(.0040,-.0126),(.0040,.0090),(.0054,.0110),(0,.0110)],'brass',x=gx-.0158,seg=14),cy(b,.0026,-.0166,-.0156,'blued',x=gx-.0130,seg=10),
         cy(b,.0034,-.0173,-.0160,'blued',x=gx,seg=12),cy(b,.0030,-.0156,-.0145,'blued',x=gx+.0185,seg=12),hexy(b,.0052,.0110,.0042,'blued')]
def cell(b,G):
    """fixed parts of one crossing, origin at the lever pivot: pivot post with its jewel, rail arm, weight scale. shared by the 288"""
    gx=-G.FALL
    P=[ly(b,[(.0032,-.0062),(.0070,-.0062),(.0077,-.0055),(.0077,.0120),(.0095,.0150),(.0118,.0165),(.0118,.0182),(.0032,.0182),(.0032,-.0062)],'green',seg=22),ringy(b,.0072,.0050,-.0069,-.0060,'brass',seg=20,bevel=.0003),ringy(b,.0052,.0031,-.0071,-.0060,'ruby',seg=18,bevel=.0003)]
    P+=shifted(arm(b,G),dz=.135)
    tk=[]
    for k in range(-10,11):
        z=.0085*k;w=.0052 if k%5==0 else .0030;hh=.0007 if k%5==0 else .0004;tk.append((gx+.0130,gx+.0130+w,z-hh,z+hh))
    tk.append((gx+.0128,gx+.0132,-.0853,.0853))
    P+=[bx(b,gx+.0126,gx+.0244,-.0169,-.0149,-.095,.095,MS,.0006),tabs(b,tk,-.01712,-.01695,MT)]
    for dz,s in((.0808,'1'),(.0425,'½'),(0,'0'),(-.0425,'½'),(-.0808,'1')):P.append(txt(b,s,.0078,MT,gx+.0216+(.0006 if dz<0 else 0),-.0170,dz))
    for dz in(-.0425,-.0808):P.append(tabs(b,[(gx+.0180,gx+.0196,dz-.0003,dz+.0003)],-.0171,-.0170,MT))
    return b.join(P)
def bar(b,G,XV):
    """one sliding bar (shared by the 12): skeletonised steel rail with bronze-lined slots, rack at the left, tail rod at the right. origin: x world, z row"""
    p=pi*G.RKM;xr0=G.RKX-10.5*p;xrl=xr0-.5*p;T=26;xrr=xr0+(T-.5)*p;top,bot=G.BTOP,G.BBOT
    o=[(xrl,-.018),(-.412,-.018),(-.404,bot),(G.BXR,bot),(G.BXR,top),(xrr+.003,top),(xrr+.001,-.0035),(xrl,-.0035)]
    hol=[]
    for v in range(G.NV):
        x=XV(v);hol.append(caps((x,-.0165+.0038),(x,.0042-.0038),.0076,6))
        x1=x+G.XP/2
        if v<G.NV-1:hol.append(caps((x1-.066,-.0068),(x1+.066,-.0068),.0150,7))
    hol.append(caps((-.375,-.0068),(-.150+.0,-.0068),.0150,7))
    P=[XZ(b,o,G.BT,MB,holes=hol,bevel=.0007)]
    lin=[XZ(b,rrect(-.0082,-.0205,.0082,.0079,.003,3),.0012,'brass',y=-.0056,holes=[caps((0,-.0165+.0038),(0,.0042-.0038),.0076,6)],bevel=.0003)]
    for dz in(-.0187,.0061):lin.append(cy(b,.0011,-.0067,-.0060,'blued',z=dz,seg=8,bevel=.0002))
    for v in range(G.NV):P+=shifted(lin,dx=XV(v))
    P.append((b.rack(G.RKM,T,.016,G.RKP+.0035,'steel'),xf((xr0,0,G.RKP),RXZ)))
    for x in(-.585,-.52,-.455,-.425):P.append(cy(b,.0030,-.0056,-.0046,'blued',x=x,z=-.0105,seg=10,bevel=.0003))
    P+=[lx(b,[(0,G.BXR-.012),(.0110,G.BXR-.012),(.0110,G.BXR+.002),(.0085,G.BXR+.0052),(.0060,G.BXR+.0052),(.0060,G.TAIL-.002),(.0045,G.TAIL),(0,G.TAIL)],'steel',z=-.0065,seg=16),
        lx(b,[(.0102,G.BXR-.011),(.0118,G.BXR-.010),(.0118,G.BXR-.002),(.0102,G.BXR-.001)],'brass',z=-.0065,seg=16)]
    return b.join(P)
def roller(b,G,r=None,fl=.0030,half=.0053):
    r=(r or G.RR)-.00006
    P=[ly(b,[(.0032,-half-.0020),(r+fl-.0006,-half-.0020),(r+fl,-half-.0012),(r+fl,-half-.0004),(r+.0008,-half),(r,-half+.0006),(r,half-.0006),(r+.0008,half),(r+fl,half+.0004),(r+fl,half+.0012),(r+fl-.0006,half+.0020),(.0032,half+.0020),(.0032,-half-.0020)],'bronze',seg=24)]
    for k in range(3):P.append((b.cyl(.0011,.0006,'dark',8,.0001),xf((r*.68*math.cos(2*pi*k/3),-half-.0021,r*.68*math.sin(2*pi*k/3)),ZtoY)))
    P.append((b.cyl(.0011,.0006,'ruby',8,.0001),xf((0,-half-.0021,r*.68),ZtoY)))
    return b.join(P)
def build_wall(b,G):
    XV=lambda v:G.X0+G.XP*v
    lv,cl_,mv,gd,ca,col,ce=lever(b,G),clamp(b,G),moving(b,G),guide(b,G),carriage(b,G),column(b,G),cell(b,G)
    for v in range(G.NV):
        b.put(col,(XV(v),0,0),name=f'D.col.{v}')
        for h in range(G.NH):
            k=f'{v}.{h}';b.node('D.lev.'+k,lv);b.node('D.clp.'+k,cl_);b.node('D.pul.'+k,mv);b.node('D.car.'+k,ca);b.node('D.gl.'+k,gd);b.node('D.gu.'+k,gd);b.put(ce,(XV(v),0,ROWZ(G,h)-G.ARM),name=f'D.cell.{v}.{h}')
    br=bar(b,G,XV);ro=roller(b,G);rb=roller(b,G,G.RR0)
    for h in range(G.NH):
        b.node(f'D.bar.{h}',br)
        for k in range(5):b.node(f'D.rl.{h}.{k}',ro);b.node(f'D.ru.{h}.{k}',ro)
        b.node(f'D.ro.{h}',rb)
