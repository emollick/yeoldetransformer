# B_head.py : station B, second act: drum, exponential snail, beam, score wheel on D0, the intermittent drive of D0
from B_lib import *
import B_frame as F
xc,zc,yCam,yc=G['xc'],G['zc'],G['yCam'],G['yc']
Px,zP,L1,L2=G['Px'],G['zP'],G['L1'],G['L2']
xD,zD,ySc,rs=G['xD'],G['zD'],G['ySc'],G['rs']
xm,yMG,yV1,zGD=G['xm'],G['yMG'],G['yV1'],G['zGD']
def aframe(k,x,zb,zt,yf,yb,bw,r,bore,foot=.030,web=True):
    """cast A-frame pedestal in the x-z plane: base half width bw at zb, boss r at zt"""
    t=.0135
    o=[(x-bw-t*.5,zb),(x-bw+t*.9,zb)]
    ins=[(x-bw+t*1.0,zb+.004),(x-r*.36,zt-r*1.9),(x,zt-r*1.75),(x+r*.36,zt-r*1.9),(x+bw-t*1.0,zb+.004)]
    out=[(x-bw-t*.6,zb)]
    da=math.radians(28)
    top=arc(x,zt,r,-da,pi+da,18)
    outer=[(x-bw-t*.6,zb),(x+bw+t*.6,zb)]+top
    hole=[(x-bw+t,zb+.016),(x+bw-t,zb+.016),(x+r*.42,zt-r*1.75),(x-r*.42,zt-r*1.75)]
    h=[rnd(hole,[.012,.012,.008,.008],4)]
    if web:
        zm=zb+(zt-zb)*.50;wm=(bw-t)*.5+r*.21
        lo=[(x-bw+t,zb+.016),(x+bw-t,zb+.016),(x+wm+.001,zm-.006),(x-wm-.001,zm-.006)];hi=[(x-wm+.001,zm+.006),(x+wm-.001,zm+.006),(x+r*.42,zt-r*1.75),(x-r*.42,zt-r*1.75)]
        h=[rnd(lo,.010,3),rnd(hi,.008,3)]
    p=[k.yp(rnd(outer,[.004,.004]+[0]*len(top),2),yf,yb,'green',h+[circ(bore*1.45+.0012,18,x,zt)],.0016)]
    ym=(yf+yb)/2
    p.append(k.box(x-bw-.026,x+bw+.026,ym-foot/2-.004,ym+foot/2+.004,zb-.0005,zb+.011,'green',.0025))
    for s in(-1,1):
        for yy in(-1,1):p.append(k.hexb(.0052,TR(x+s*(bw+.0155),ym+yy*foot*.27,zb+.0106),'steel',.0042))
    p+=k.bush(bore,(yb-yf)+.006,FR(x,ym,zt),R=bore*1.45+.0011,fl=.0030,jewel=True)
    p.append(k.oil(TR(x,ym,zt+r-.001),.95))
    return p
def bev25(b,k):
    """the 20 tooth m 2.5 mitre wheel of the lay shaft (score shaft, lay shaft, discs)"""
    return k.memo('bev25',lambda:b.bevel(G['mD'],20,20,.011,'brass',.0078))
def hub25(k,M):return [k.la([(.0077,-.0420),(.0115,-.0420),(.0125,-.0410),(.0125,-.0285),(.0077,-.0285)],'brass',M,20),k.zc(.0018,0,.0016,'blued',0,0,8,.0003,M@TR(0,.0122,-.0350)@RX(-pi/2))]
def hub30(k,r,R,M=ID):
    """hub that fits an m 3 mitre wheel (bore 30 mm) on a shaft of radius r"""
    return [k.la([(r*.99,-.0500),(R-.001,-.0500),(R,-.0490),(R,-.0354),(.0151,-.0352),(.0151,-.0192),(.0140,-.0186),(r*.99,-.0186)],'brass',M,22),k.zc(.0020,0,.0018,'blued',0,0,8,.0003,M@TR(0,R-.0004,-.0425)@RX(-pi/2))]
def build(b,k):
    drum(b,k);snail(b,k);score(b,k);d0(b,k)
# ------------------------------------------------------------------------------------------------ drum, springs
def drum(b,k):
    r=.0378
    p=[k.la([(.0320,-.0130),(.0372,-.0130),(r,-.0122),(r,.0112),(.0372,.0120),(.0320,.0120),(.0320,-.0130)],'brass',ID,48)]
    for z0,z1 in((-.0150,-.0122),(.0112,.0140)):
        p.append(k.pl(circ(.0470,48),z0,z1,'gilt',[circ(.0090,16)]+[kidney(.0150,.0300,TAU*j/5+.2,TAU*(j+1)/5+.2,.006,.005,6) for j in range(5)],.0006))
    p.append(k.tu(.00845,.0135,.0345,'brass',TR(0,0,-.0155),24))
    p.append(k.tu(.00845,.0104,.0360,'bronze',TR(0,0,-.0515),20))        # spring collet behind
    p.append(k.knurl(.0128,.0050,22,'brass',TR(0,0,-.0555)@ID) if False else k.la([(.00845,-.0556),(.0122,-.0556),(.0128,-.0550),(.0128,-.0522),(.0104,-.0516)],'brass',ID,20))
    a=math.pi-G['W0'];p.append(k.screw(.0032,RZ(a)@TR(.0376,0,-.0065)@RY(pi/2),'blued',.0030))
    # pin that drives the snail through its finger, stud of the coupling spring
    al=2.2+.2672;p.append(k.zc(.0028,.0130,.0300,'steel',.026*C_(al),.026*S_(al),12));p.append(k.zc(.0052,.0135,.0160,'brass',.026*C_(al),.026*S_(al),12,.0004))
    e=1.1-TAU*1.9-.9;p.append(k.zc(.0022,.0130,.0475,'steel',.0335*C_(e),.0335*S_(e),10));p.append(k.zc(.0046,.0135,.0165,'brass',.0335*C_(e),.0335*S_(e),12,.0004));p.append(k.zc(.0034,.0400,.0470,'brass',.0335*C_(e),.0335*S_(e),10,.0004))
    # index marks on the rim: one white dot every half unit of D
    for j in range(12):p.append(k.zc(.0011,.0136,.0143,'ivory' if j else 'ruby',.0440*C_(TAU*j/12),.0440*S_(TAU*j/12),8,.0002))
    b.node('B.drum',b.join(p))
    # front pedestal (on the K girder) with the outer anchor of the return spring
    p=aframe(k,xc,F.ZD1,zc,-.5820,-.5580,.058,.0240,.008)
    e=math.pi+TAU*4.1;q=(xc+.0365*C_(e),zc+.0365*S_(e))
    p.append(k.yp(link([(xc,zc,.0232),(q[0]*1.0,q[1],.0072)],.0055),-.5815,-.5740,'green',[circ(.0126,14,xc,zc)],.0010))
    p.append(k.yc(.0030,-.6240,-.5770,'steel',q[0],q[1],12));p.append(k.yc(.0048,-.6215,-.6145,'brass',q[0],q[1],12,.0005))
    b.put(b.join(p),name='B.st.pedF')
# ------------------------------------------------------------------------------------------------ exponential snail cam and its D scale
def snail(b,k):
    sn=[tuple(q) for q in J['snail']]
    hol=[circ(.0082,18)]+[kidney(.0290,.0640,TAU*j/6+.35,TAU*(j+1)/6+.35,.0110,.0085,7) for j in range(6)]
    p=[k.pl(sn,-.007,.007,'gilt',hol,.0012)]
    # engraved spiral following the working edge, value dots every half unit
    eng=[]
    N=len(sn);A0=J['snailA0']
    import bisect
    def rim(a):
        best=min(sn,key=lambda q:abs((math.atan2(q[1],q[0])-a+pi)%TAU-pi));return math.hypot(*best)
    for j in range(0,56):
        a=A0-.1*j;rr=rim(a);eng.append(rtick(a,rr-.0035-(.0050 if j%10==0 else (.0025 if j%5==0 else 0)),rr-.0022,.0010 if j%10==0 else .0006))
    p.append(k.quads(eng,'black',TR(0,0,.00712)))
    for j in range(0,6):
        a=A0-1.0*j;rr=rim(a)-.0155;p.append(k.text(str(j),.0110,'black',RZ(a-pi/2)@TR(0,rr,.00715)))
    p.append(k.la([(.0079,-.0165),(.0190,-.0165),(.0200,-.0155),(.0200,-.0070),(.0240,-.0070)][:4]+[(.0200,.0105),(.0190,.0115),(.0165,.0130),(.0079,.0130),(.0079,-.0165)],'brass',ID,26))
    for j in range(3):p.append(k.screw(.0024,TR(.0145*C_(TAU*j/3),.0145*S_(TAU*j/3),.0128)))
    p.append(k.zc(.0080,-.0750,.4900,'steel',seg=18))
    # blued pointer behind the cam
    o=[(.0120,-.0060),(.145,-.0034),(.158,-.0030),(.1800,0),(.158,.0030),(.145,.0034),(.0120,.0060)]
    p.append(k.pl([(x*C_(A0)-y*S_(A0),x*S_(A0)+y*C_(A0)) for x,y in o],-.0150,-.0122,'blued',bev=.0005))
    # stop lug behind
    lam=3.49-G['Dmax']-math.asin((.0045+.0031)/.031)
    o=[(.015,-.0065),(.0345,-.004),(.0345,.004),(.015,.0065)];p.append(k.pl([(x*C_(lam)-y*S_(lam),x*S_(lam)+y*C_(lam)) for x,y in o],-.0216,-.0152,'steel',bev=.0008));p.append(k.ring(.0150,.0079,-.0222,-.0150,'steel',ID,20))
    # finger driven by the drum, inner collet of the coupling spring, brass end button
    al=2.2;o=link([(0,0,.0125),(.0265,0,.0042)],.0040);p.append(k.pl([(x*C_(al)-y*S_(al),x*S_(al)+y*C_(al)) for x,y in o],.4460,.4530,'blued',[circ(.0079,14)],.0008));p.append(k.ring(.0118,.0079,.4453,.4570,'brass',ID,20))
    p.append(k.ring(.0084,.0070,.4640,.4740,'brass',ID,16));p.append(k.knurl(.0120,.0050,20,'brass',TR(0,0,.4760)))
    p.append(k.dome(.0085,.0045,'brass',TR(0,0,.4900),16))
    for z in(.3040,.3600):p.append(k.ring(.0125,.0079,z,z+.0070,'brass',ID,18));      # collars either side of the front bearing
    b.node('B.cam',b.join(p))
    b.node('B.crol',b.join([k.la([(.0048,-.006),(.0135,-.006),(G['rho']-.0010,-.0052),(G['rho'],-.0040),(G['rho'],.0040),(G['rho']-.0010,.0052),(.0135,.006),(.0048,.006),(.0048,-.006)],'steel',ID,30),k.ring(.0090,.0045,-.0065,.0065,'bronze',ID,18,.0004)]+[k.zc(.0013,.0052,.0063,'ruby',.0115*C_(TAU*j/3),.0115*S_(TAU*j/3),8,.0002) for j in range(3)]))
    # rear pedestal carries bearing, stop pin and the enamel D scale
    p=aframe(k,xc,F.ZD1,zc,-.2060,-.1740,.075,.0250,.008)
    sp=[]
    for a in(math.radians(90),math.radians(205),math.radians(-25)):
        o=[(.018,-.0060),(.172,-.0042),(.172,.0042),(.018,.0060)];p.append(k.pl([(x*C_(a)-y*S_(a),x*S_(a)+y*C_(a)) for x,y in o],.2060,.2125,'green',bev=.0010,M=FR(xc,0,zc)))
        p.append(k.screw(.0032,FR(xc+.1685*C_(a),-.2184,zc+.1685*S_(a)),'blued',.0009))
    M=FR(xc,0,zc)
    p.append((b.ring(.2080,.1600,.0045,'brass',72,.0010),M@TR(0,0,.2145)))
    p.append((b.ring(.2050,.1630,.0020,'enamel',72,.0004),M@TR(0,0,.2175)))
    q=[];A0=J['snailA0']
    for j in range(0,57):
        a=A0+.1*j;q.append(rtick(a,.1655,.1765 if j%10==0 else (.1738 if j%5==0 else .1708),.0024 if j%10==0 else (.0016 if j%5==0 else .0011)))
    q+=rring(.1646,.1657,A0,A0+5.6,90)
    # inner arc: the weight a = exp(-2.5 D) that the snail cuts for every distance
    a0,a1=A0-.13,A0+2.16
    p.append(k.pl(sector(.1255,.1612,a0,a1,44),.2122,.2167,'brass',bev=.0008,M=M));p.append(k.pl(sector(.1280,.1602,a0+.016,a1-.016,44),.2165,.2185,'enamel',bev=.0003,M=M))
    r=[]
    for v in(1,.9,.8,.7,.6,.5,.4,.3,.2,.1,.05,.02,.01):
        a=A0-math.log(v)/2.5;r.append(rtick(a,.1462 if v in(1,.5,.2,.1,.05,.02,.01) else .1500,.1560,.0020 if v in(1,.5,.2,.1,.05,.02,.01) else .0011))
    r+=rring(.1556,.1566,A0,A0-math.log(.01)/2.5,44)
    p.append(k.quads(r,'ruby',M@TR(0,0,.21862)))
    for s,v in(('1',1),('.5',.5),('.2',.2),('.1',.1),('.05',.05),('.02',.02),('.01',.01)):
        a=A0-math.log(v)/2.5;p.append(k.text(s,.0178,'ruby',M@TR(.1372*C_(a),.1372*S_(a),.21868)@RZ(a-pi/2)))
    a=A0+2.055;p.append(k.text('a',.0240,'ruby',M@TR(.1430*C_(a),.1430*S_(a),.21868)@RZ(a-pi/2)))
    p.append(k.quads(q,'black',M@TR(0,0,.21862)))
    for j in range(0,6):
        a=A0+j;p.append(k.text(str(j),.0300,'black',M@TR(.1912*C_(a),.1912*S_(a),.21868)@RZ(a-pi/2)))
    p.append(k.yc(.0030,-.2180,-.2050,'steel',xc+.031*C_(3.49),zc+.031*S_(3.49),12));p.append(k.yc(.0060,-.2120,-.2055,'steel',xc+.031*C_(3.49),zc+.031*S_(3.49),14,.0005))
    b.put(b.join(p),name='B.st.pedR')
    # scale legend
    p=k.label('D',.030,.022,FR(xc+.150,-.2173,zc-.170),.0165);b.put(b.join(p+[k.yp(link([(xc+.146,zc-.139,.006),(xc+.150,zc-.168,.010)],.004),-.2175,-.2120,'brass',bev=.0005)]),name='B.st.lblD')
# ------------------------------------------------------------------------------------------------ beam, score carriage, score wheel
def score(b,k):
    # beam
    n=10
    def wl(x):
        u=-x/L1 if x<0 else x/L2
        return .0155*(1-u)+.0078*u
    xs=[-L1+.006+(L1-.02)*i/n for i in range(n+1)];xr=[.018+(L2-.026)*i/n for i in range(n+1)]
    up=[(x,wl(x)) for x in [-L1+.010,-.150,-.060,.060,.180,L2-.010]];dn=[(x,-y) for x,y in up]
    o=hull([(-L1,0,.0115)])[:0]
    body=[(-L1,.0085),(-.020,.0155),(.020,.0155),(L2,.0078),(L2,-.0078),(.020,-.0155),(-.020,-.0155),(-L1,-.0085)]
    ho=[circ(.0050,14,-L1,0),circ(.0108,20),circ(.0048,14,L2,0)]
    ho+=[rnd([(-L1+.026,-.0042),(-.040,-.0078),(-.040,.0078),(-L1+.026,.0042)],.004,3),rnd([(.040,-.0078),(L2-.028,-.0038),(L2-.028,.0038),(.040,.0078)],.0035,3)]
    ol=arc(-L1,0,.0120,math.radians(45),math.radians(315),14)+[(-.030,-.0150)]+arc(0,0,.0225,math.radians(222),math.radians(318),8)+[(.030,-.0150)]+arc(L2,0,.0120,math.radians(-140),math.radians(140),14)+[(.030,.0150)]+arc(0,0,.0225,math.radians(42),math.radians(138),8)+[(-.030,.0150)]
    p=[k.pl(ol,.012,.020,'blued',ho,.0014)]
    p.append(k.la([(.0083,-.0090),(.0125,-.0090),(.0135,-.0080),(.0135,.0090),(.0185,.0100),(.0192,.0110),(.0192,.0215),(.0180,.0235),(.0150,.0245),(.0083,.0245),(.0083,-.0090)],'brass',ID,26))
    p.append(k.zc(.0047,-.0072,.0215,'steel',-L1,0,14));p.append(k.la([(0,0),(.0085,0),(.0085,.0022),(.0055,.0036),(0,.0038)],'brass',TR(-L1,0,.0198),16));p.append(k.zc(.0078,-.0085,-.0066,'brass',-L1,0,14,.0004));p.append(k.zc(.0066,.0066,.0122,'brass',-L1,0,16,.0003))
    p.append(k.zc(.0046,-.0046,.0215,'steel',L2,0,14));p.append(k.ring(.0095,.0045,-.0045,.0056,'steel',TR(L2,0,0),22,.0006));p.append(k.la([(0,0),(.0082,0),(.0082,.0022),(.0055,.0036),(0,.0038)],'brass',TR(L2,0,.0198),16));p.append(k.zc(.0066,.0060,.0122,'brass',L2,0,14,.0003))
    p.append(k.quads([htick(0,-L1+.014,-.024,.0009),htick(0,.026,L2-.016,.0009)][:0]+[htick(.0000,.0205+.0015,.0375,.0008),htick(0,-.0375,-.0225,.0008)],'gilt',TR(0,0,.02012)))
    b.node('B.lever',b.join(p))
    p=aframe(k,Px,F.ZD1,zP,-.2050,-.1790,.062,.0240,.008)
    p.append(k.yc(.0080,-.2640,-.1790,'steel',Px,zP,18));p.append(k.la([(.0079,0),(.0140,0),(.0150,.001),(.0150,.0040),(.0079,.0040)],'brass',FR(Px,-.2055,zP)@TR(0,0,.0),18) if False else k.tu(.0079,.0150,.0185,'brass',FR(Px,-.2060,zP),20))
    p.append(k.la([(0,0),(.0120,0),(.0130,.001),(.0130,.0030),(.0085,.0050),(0,.0055)],'brass',FR(Px,-.2600,zP),20))
    b.put(b.join(p),name='B.st.pedL')
    # carriage
    y0=yCam-ySc
    p=[k.yp(rrect(-.026,-.0195,.026,.0195,.006),y0-.0055,y0+.0055,'brass',[slot(-.0045,0,.0045,0,.00965,8)],.0010)]
    p.append(k.yp(rrect(-.0150,-.0400,.0150,.0400,.005),y0+.0050,y0+.0125,'brass',bev=.0010))
    for s in(-1,1):
        z0,z1=(.0202,.0252) if s>0 else (-.0252,-.0202)
        p.append(k.zp(link([(0,y0+.0080,.0155),(0,0,.0160)],.0105),z0,z1,'brass',[circ(.0092,18)],.0009))
        p.append(k.screw(.0026,TR(0,y0+.0080,z1) if s>0 else DN(0,y0+.0080,z0)))
        p.append(k.tu(.0092,.0128,.0022,'bronze',TR(0,0,z1-.0003) if s>0 else DN(0,0,z0+.0003),20))
    # sleeve on the guide rod and arm to it
    p.append(k.yp(rnd([(.0120,-.0090),(.0542,-.0120),(.0542,.0120),(.0120,.0090)],.002,2),y0-.0040,y0+.0040,'brass',bev=.0010))
    p.append(k.la([(.00635,-.0350),(.0098,-.0350),(.0108,-.0340),(.0108,-.0270),(.0092,-.0260),(.0092,.0260),(.0108,.0270),(.0108,.0340),(.0098,.0350),(.00635,.0350),(.00635,-.0350)],'brass',TR(.062,y0,0),22))
    # pointer of the weight scale
    p.append(k.yp([(.0700,-.0035),(.0790,-.0018),(.0885,0),(.0790,.0018),(.0700,.0035)],y0-.0124,y0-.0108,'blued',bev=.0003));p.append(k.box(.0660,.0725,y0-.0124,y0-.0060,-.0045,.0045,'brass',.0008))
    b.node('B.car',b.join(p))
    # score wheel: steel tyre, spoked brass web, splined hub
    p=[k.la([(.0440,-.0032),(rs-.0012,-.0032),(rs-.0003,-.0018),(rs,0),(rs-.0003,.0018),(rs-.0012,.0032),(.0440,.0032),(.0440,-.0032)],'steel',ID,64)]
    p.append(k.pl(circ(.0442,48),-.0020,.0020,'gilt',[circ(.0100,16)]+[kidney(.0165,.0400,TAU*j/6,TAU*(j+1)/6,.0055,.0045,6) for j in range(6)],.0005))
    p.append(k.pl(circ(.0125,24),-.0194,.0194,'brass',[star(.00735,6,.0016)],.0009))
    p.append(k.pl(rnd([(.0165,-.0017),(.0420,-.0011),(.0420,.0011),(.0165,.0017)],.0004,1),.0018,.0026,'ivory',bev=.0002));p.append(k.zc(.0016,.0020,.0032,'ruby',.0465,0,10,.0003))
    b.node('B.sw',b.join(p))
    # splined score shaft, all the way down to the bank
    p=[k.pl(star(.0070,6,.0016),.6180,2.3560,'steel',bev=0)]
    for z in(1.0300,1.9560):p+=k.collar(.0070,.0080,'brass',TR(0,0,z),R=.0125)
    p.append(k.dome(.0062,.003,'brass',TR(0,0,2.3555),14));p.append(k.zc(.0078,.6140,.6440,'steel',seg=16));p+=hub25(k,TR(0,0,G['zd'])@RX(pi))
    b.node('B.ss',b.join(p))
    b.node('B.sb',bev25(b,k))
    # score frame: guide rod, post, bridge with the top bearing, weight scale
    p=[];xg=xD+.062;xp=xD-.060;yg=yCam;zt=2.3350
    p.append(k.box(xD-.085,xD+.100,-.2550,-.1660,F.ZD1-.0005,F.ZD1+.0130,'green',.0025))
    for x in(xD-.073,xD+.088):
        for y in(-.2030,-.1770):p.append(k.hexb(.0050,TR(x,y,F.ZD1+.0125),'steel',.004))
    p.append(k.zc(.0060,F.ZD1+.005,zt+.0150,'steel',xg,yg,18));p.append(k.la([(.0059,0),(.0150,0),(.0160,.0015),(.0160,.0050),(.0110,.0080),(.0100,.0160),(.0059,.0160)],'brass',TR(xg,yg,F.ZD1+.0125),20));p.append(k.la([(.0059,0),(.0150,0),(.0160,.0015),(.0160,.0050),(.0110,.0080),(.0100,.0160),(.0059,.0160)],'brass',TR(xp,yg,F.ZD1+.0125),20))
    p.append(k.zc(.0060,F.ZD1+.005,zt+.0150,'steel',xp,yg,18))
    p.append(k.zp(link([(xp,yg,.0140),(xg,yg,.0140)],.0085),zt-.0060,zt+.0060,'green',[circ(.0058,14,xp,yg),circ(.0058,14,xg,yg)],.0012))
    p.append(k.zp(rnd([(xD-.0300,yg-.004),(xD+.0300,yg-.004),(xD+.0105,ySc-.004),(xD-.0105,ySc-.004)],.004,2),zt-.0060,zt+.0060,'green',bev=.0012));p.append(k.zp(circ(.0180,26,xD,ySc),zt-.0085,zt+.0085,'green',[circ(.0116,18,xD,ySc)],.0014))
    p+=k.bush(.0070,.0200,TR(xD,ySc,zt),R=.0115,fl=.0025,jewel=True)
    for x in(xp,xg):p.append(k.la([(0,0),(.0080,0),(.0090,.0015),(.0090,.0060),(.0060,.0090),(0,.0100)],'brass',TR(x,yg,zt+.0055),18))
    # enamel weight scale 0 ... 1 : 100 mm
    xs=xD+.0900
    p.append(k.box(xs-.0040,xs+.0250,yg-.0088,yg-.0060,zD-.016,zD+.1160,'brass',.0012));p.append(k.box(xs-.0020,xs+.0230,yg-.0098,yg-.0084,zD-.0120,zD+.1120,'enamel',.0004))
    t=[]
    for j in range(0,51):
        z=zD+.002*j;t.append(htick(z,xs-.0012,xs-.0012+(.0090 if j%25==0 else (.0066 if j%5==0 else .0038)),.0010 if j%5==0 else .0005))
    p.append(k.quads(t,'black',FR(0,yg-.00985,0)))
    for s,v in(('0',0),('.5',.05),('1',.1)):p.append(k.text(s,.0115,'black',FR(xs+.0160,yg-.0099,zD+v)))
    for z in(zD-.0125,zD+.1125):p.append(k.screw(.0020,FR(xs+.0105,yg-.0086,z) if False else FR(xs+.0105,yg-.0087,z+(-.0018 if z<zD else .0018))))
    p.append(k.zc(.0042,F.ZD1+.010,zD-.014,'brass',xs+.0105,yg-.0040,12));p.append(k.box(xs-.0005,xs+.0215,yg-.0070,yg-.0005,zD-.0160,zD-.0080,'brass',.001));p.append(k.box(xs+.0030,xs+.0180,yg-.0070,yg-.0030,zD+.1100,zD+.1500,'brass',.001));p.append(k.box(xg-.004,xs+.0180,yg-.0070,yg-.0010,zD+.1440,zD+.1500,'brass',.001));p.append(k.zp(circ(.0110,20,xg,yg),zD+.1432,zD+.1508,'brass',[circ(.0060,14,xg,yg)],.0008))
    b.put(b.join(p),name='B.st.scoreframe')
    p=k.label('WEIGHT  a',.062,.016,FR(xD+.020,-.2552,F.ZD1+.0062) if False else FR(xD+.0075,-.2553,F.ZD1+.0063),.0098);b.put(b.join(p),name='B.st.lblW')
    # lower bearings of the score shaft
    p=[]
    for z in(1.0000,):
        p.append(k.zp(link([(xD,ySc,.0180),(xD,F.YMB+.004,.0200)],.0110),z-.0085,z+.0085,'green',[circ(.0116,18,xD,ySc)],.0014));p+=k.bush(.0070,.0240,TR(xD,ySc,z),R=.0115,fl=.0025);p.append(k.box(xD-.024,xD+.024,F.YMB+.0080,F.YMB+.0190,z-.0130,z+.0130,'green',.0015))
        for s in(-1,1):p.append(k.hexb(.0042,YB(xD+s*.0165,F.YMB+.0186,z),'steel',.0035))
    z=1.9000
    p.append(k.zp(link([(xD,ySc,.0180),(xD,F.YGS+.008,.0240)],.0130),z-.0100,z+.0100,'green',[circ(.0116,18,xD,ySc)],.0014));p+=k.bush(.0070,.0270,TR(xD,ySc,z),R=.0115,fl=.0025)
    b.put(b.join(p),name='B.st.sshbr')
# ------------------------------------------------------------------------------------------------ D0 and its drive
def d0(b,k):
    zf=yMG+.10002
    p=[k.la([(.0098,zf-.0122),(.1240,zf-.0122),(.1262,zf-.0110),(.1262,zf-.0002),(.1256,zf),(.0,zf)],'steel',ID,96)]
    p.append(k.la([(.1260,zf-.0132),(.1296,zf-.0132),(.1306,zf-.0122),(.1306,zf-.0010),(.1298,zf+.0002),(.1260,zf+.0002),(.1260,zf-.0132)],'gilt',ID,96))
    q=[];
    for rr in(.02,.04,.06,.08,.10):q+=rring(rr-.0003,rr+.0003,0,TAU,64)
    for j in range(16):q.append(rtick(TAU*j/16,.0215 if j%2==0 else .0415,.1105,.0008))
    p.append(k.quads(q,'dark',TR(0,0,zf+.00005)))
    q=[rtick(TAU*j/44,.1268,.1292 if j%11 else .1300,.0010) for j in range(44)];p.append(k.quads(q,'black',TR(0,0,zf+.00025)))
    for j in range(4):p.append(k.zc(.0030,zf-.0005,zf+.0004,'ruby' if j==0 else 'gilt',.1160*C_(TAU*j/4),.1160*S_(TAU*j/4),12,.0001))
    for j in range(8):
        a=TAU*(j+.5)/8;p.append(k.pl(rnd([(.022,-.0045),(.118,-.0022),(.118,.0022),(.022,.0045)],.001,1),zf-.0190,zf-.0118,'steel',bev=.0008,M=RZ(a)))
    p.append(k.la([(.0098,zf-.0300),(.0220,zf-.0300),(.0235,zf-.0285),(.0260,zf-.0150),(.0300,zf-.0120),(.0098,zf-.0120)],'steel',ID,28))
    p.append(k.zc(.0100,-.0260,zf-.0115,'steel',seg=20))
    p+=k.gearw(G['mM'],44,.0160,'brass',.0100,6,2.0,.0215,.0300,'brass')
    p.append(k.zc(.0030,.0074,.0090,'ruby',.0760,0,10,.0003))
    for z in(.0420,.0780-.0020,.1835,.2175):pass
    for z in(.0400,.2160):p+=k.collar(.0100,.0090,'brass',TR(0,0,z),R=.0168)
    p.append(k.dome(.0085,.004,'brass',TR(0,0,-.0260)@RX(pi),16))
    b.node('B.d0',b.join(p))
    # mutilated wheel: five full teeth of 22
    g=b.gear(G['mM'],22,.0160,'steel',.0080,0,0,teeth=set(range(5)))
    p=[(g,ID),k.la([(.0079,.0075),(.0165,.0075),(.0175,.0085),(.0175,.0175),(.0165,.0185),(.0079,.0185)],'brass',ID,22),k.la([(.0079,-.0185),(.0165,-.0185),(.0175,-.0175),(.0175,-.0085),(.0165,-.0075),(.0079,-.0075)],'brass',ID,22)]
    p.append(k.zc(.0080,-.2770,.0220,'steel',seg=18));p+=hub30(k,.0080,.0175,TR(0,0,yMG-yV1)@RX(pi))
    for j in range(3):a=TAU*(5+j*5.4)/22+.4;p.append(k.zc(.0055,.0078,.0084,'dark',.0300*C_(a),.0300*S_(a),14,.0001))
    for z in(-.0340,-.0680+.0,-.2070,-.2500+.0):pass
    for z in(-.0366,-.2106):p+=k.collar(.0080,.0075,'brass',TR(0,0,z),R=.0140)
    p.append(k.dome(.0070,.0035,'brass',TR(0,0,.0218),14))
    b.node('B.mg',b.join(p))
    # bevels of the read shaft drive
    bv=b.bevel(G['mB'],20,20,.013,'brass',.0150)
    for n in('v1b','v1t','mgb','gdb'):b.node('B.'+n,bv)
    b.node('B.gdh',b.join([k.la([(.0151,-.0575),(.0210,-.0575),(.0220,-.0565),(.0220,-.0352),(.0151,-.0352)],'brass',ID,24),k.zc(.0024,0,.0020,'blued',0,0,8,.0003,TR(0,.0216,-.0460)@RX(-pi/2))]))
    p=[k.zc(.0100,zGD+.0200,zD-.0200,'steel',seg=18)]+hub30(k,.0100,.0180,TR(0,0,zGD)@RX(pi))+hub30(k,.0100,.0180,TR(0,0,zD))
    for z in(.6800,1.3180,2.0880):p+=k.collar(.0100,.0090,'brass',TR(0,0,z),R=.0165)
    for z in(.95,1.65):p+=k.collar(.0100,.0160,'gilt',TR(0,0,z),R=.0150,screw=False);
    for z in(.958,1.658):p.append(k.zc(.0024,0,.0016,'ivory',0,0,10,.0003,TR(0,-.0150,z)@RX(pi/2)))
    b.node('B.v1',b.join(p))
    # head stock: base on the two deck girders, two cheeks for D0, two for the wheel shaft
    p=[k.box(xD-.105,xm+.052,-.0700,.4100,F.ZD1-.0005,F.ZD1+.0150,'green',.003)]
    for x in(xD-.090,xD+.085):
        for y in(.0180,.0420,.3480,.3720):p.append(k.hexb(.0055,TR(x,y,F.ZD1+.0145),'steel',.0045))
    zb=F.ZD1+.0145
    b.put(b.join(p),name='B.st.headstock')
    ch=b.join(aframe(k,0,zb,zD,-.0085,.0085,.060,.0270,.010,foot=.022))
    for y in(-.0480,.0930):b.put(ch,(xD,y,0),name=f'B.st.cheekD.{y}')
    ch=b.join(aframe(k,0,zb,zD,-.0080,.0080,.032,.0230,.008,foot=.022,web=False))
    for y in(.2050,.3780):b.put(ch,(xm,y,0),name=f'B.st.cheekM.{y}')
    # bearings of the upright shaft
    p=[]
    cx,cy=F.CX[1],F.CY[1]
    for z in(.6600,1.3000):
        p.append(k.zp(link([(cx,cy,.0360),(xm,yV1,.0210)],.0115),z-.0100,z+.0100,'green',[circ(.0205,20,cx,cy),circ(.0158,18,xm,yV1)],.0014)) if z<1.2 else p.append(k.zp(link([(cx,cy,.0380),(xm,yV1,.0210)],.0115),z-.0100,z+.0100,'green',[circ(.0320,20,cx,cy),circ(.0158,18,xm,yV1)],.0014))
        p+=k.bush(.0100,.0260,TR(xm,yV1,z),R=.0157,fl=.0028);p.append(k.hexb(.0046,TR(cx-.0240,cy-.0200,z+.0098),'steel',.0035))
    p.append(k.la([(.020,.6440),(.0325,.6440),(.0340,.6455),(.0340,.6745),(.0325,.6760),(.020,.6760)],'green',TR(cx,cy,0),24))
    z=2.0650
    p.append(k.zp(link([(xm,yV1,.0210),(xm,.4020,.0180)],.0120),z-.0100,z+.0100,'green',[circ(.0158,18,xm,yV1)],.0014));p+=k.bush(.0100,.0260,TR(xm,yV1,z),R=.0157,fl=.0028)
    p.append(k.yp(rnd([(xm-.034,zb-.002),(xm+.034,zb-.002),(xm+.016,z+.0095),(xm-.016,z+.0095)],[.003,.003,.008,.008],3),.3945,.4085,'green',bev=.0014))
    b.put(b.join(p),name='B.st.v1br')
    # jumper: spring lever with a roller between the teeth of the 44 wheel
    jL,jr=G['jL'],G['jr']
    p=[k.pl(link([(0,0,.0105),(.0560,0,.0060),(jL,0,.0056)],[.0048,.0038]),.0105,.0145,'blued',[circ(.0052,12)],.0007)]
    p.append(k.la([(.0052,.0020),(.0085,.0020),(.0092,.0027),(.0092,.0160),(.0085,.0167),(.0052,.0167),(.0052,.0020)],'brass',ID,18));p.append(k.ring(jr,.0018,-.0060,.0090,'steel',TR(jL,0,0),16,.0005));p.append(k.zc(.0017,-.0070,.0155,'brass',jL,0,8,.0002));p.append(k.zc(.0034,.0142,.0158,'brass',jL,0,10,.0003))
    p.append(k.zc(.0014,.0135,.0205,'steel',.0560,0,8,.0002));p.append(k.zc(.0026,.0190,.0206,'brass',.0560,0,10,.0002))
    b.node('B.jmp',b.join(p))
    jx,jz=G['Pj'];y0=.1015
    p=[k.yc(.0050,.1370-.0005,.1610,'steel',jx,jz,14)]
    p=[k.yc(.0050,.0960,.1545,'steel',jx,jz,14),k.la([(0,0),(.0082,0),(.0082,.0022),(.0055,.0035),(0,.0038)],'brass',YB(jx,.1532,jz),14),k.tu(.0049,.0085,.0355,'brass',YB(jx,.1015,jz),16)]
    px,pz=G['jpost'];p.append(k.yc(.0024,.0960,.1400,'steel',px,pz,10));p.append(k.yc(.0042,.0980,.1290,'brass',px,pz,12,.0005))
    # arm of the rear cheek that carries stud and spring post
    p.append(k.yp(link([(jx,jz,.0125),(xD-.052,jz-.020,.0120)],.0085),.0855,.1005,'green',bev=.0012))
    b.put(b.join(p),name='B.st.jumpbr')
