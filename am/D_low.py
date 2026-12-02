# D_low.py : the noise bay (24 gumbel cams, followers, rockers, dies on the sliding temperature fulcrum, yokes with the cord anchors), the temperature drive and the gear train from the read shaft.
from D_util import *
from D_bail import rackZ,gearX,gearY
XVf=lambda G,v:G.X0+G.XP*v
xcf=lambda G,v:XVf(G,v)-G.FALL-G.RG
def camshaft(b,G,cams):
    P=[cx(b,.0138,-.2420,5.0900,'steel',seg=24)]
    for v in range(G.NV):
        x=xcf(G,v);o=[(y,z) for z,y in cams[v]]
        hol=[circ(0,0,.0136,16)]+[circ(.0470*math.cos(2*pi*k/5+.2),.0470*math.sin(2*pi*k/5+.2),.0140,12) for k in range(5)]
        P.append(YZ(b,o,.0116,'bronze',x=x,holes=hol,bevel=0))
        P.append(ringx(b,.0250,.0137,x-.0122,x+.0105,'brass',seg=20,bevel=.0010));P.append(lx(b,[(.0240,x-.0110),(.0254,x-.0110),(.0254,x-.0068),(.0240,x-.0068)],f'c{v}',seg=20))
        P.append((b.cyl(.0030,.010,'blued',10,.0006),Matrix.Translation((x-.0089,0,.0215))))
    # seed dial on the left end
    P.append(lx(b,[(0,-.2500),(.0060,-.2500),(.0080,-.2480),(.0080,-.2455),(.0340,-.2445),(.0350,-.2435),(.0350,-.2405),(.0200,-.2395),(0,-.2395)],'brass',seg=40));P.append(ringx(b,.0335,.0150,-.2455,-.2440,'enamel',seg=40,bevel=.0003))
    for k in range(24):
        a=2*pi*k/24;P.append((b.box(.0004,.0008 if k%6 else .0014,.0060 if k%6 else .0085,'black',0),Matrix.Rotation(a,4,'X')@Matrix.Translation((-.2456,0,.0290))))
    return b.join(P)
def follower(b,G):
    P=[]
    for s in(-1,1):P.append(YZ(b,caps((0,-.002),(0,.026),.0145,8),.0030,'steel',x=s*.0081,bevel=.0006))
    P.append(bx(b,-.0098,.0098,-.0070,.0070,.0200,.0340,'steel',.0014))
    P.append(bx(b,-.0048,.0048,-.0048,.0048,.0330,.1700,'steel',.0008))
    P.append(cx(b,.0032,-.0116,.0282,'steel',seg=12,bevel=.0005));P.append(cx(b,.0050,-.0122,-.0096,'blued',seg=12,bevel=.0006));P.append(cx(b,.0048,.0280,.0296,'blued',seg=12,bevel=.0004))
    P.append(lz(b,[(r,z+.0045) for r,z in [(.0044,.1560),(.0130,.1560),(.0142,.1572),(.0142,.1640),(.0132,.1655),(.0132,.1780),(.0142,.1795),(.0142,.1900),(.0130,.1920),(.0085,.1940),(.0050,.1975),(.0050,.2000),(.0030,.2020),(0,.2020)]],'brass',seg=24))
    return b.join(P)
def froller(b,G):
    P=[ringx(b,.0090,.0033,-.0054,.0054,'steel',seg=36,bevel=.0008)]
    for k in range(4):P.append(cx(b,.0011,-.0057,.0057,'ruby' if k==0 else 'dark',y=.0062*math.cos(pi/2*k),z=.0062*math.sin(pi/2*k),seg=8,bevel=.0001))
    return b.join(P)
def rocker(b,G):
    P=[]
    o=taper((-.2440,0),(0,0),.0092,.0135,10)[:11]
    o=[(-.2440+.0095*math.cos(pi/2+pi*i/10),.0095*math.sin(pi/2+pi*i/10)) for i in range(11)]+[(-.10,-.0105),(0,-.0140),(.0300,-.0130)]+[(.0560+.0100*math.cos(-pi/2+pi*i/10),.0100*math.sin(-pi/2+pi*i/10)) for i in range(11)]+[(.0300,.0130),(0,.0140),(-.10,.0105)]
    P.append(YZ(b,o,.0060,'blued',x=G.RKW,bevel=.0008,holes=[caps((-.2390,0),(.0056,0),.0083,8),caps((.0410,0),(.0550,0),.0066,8)]))
    P.append(bx(b,G.RKW+.0028,G.RKC+.0040,.0190,.0330,-.0100,.0100,'brass',.0010))
    P.append(YZ(b,taper((0,0),(.0265,0),.0120,.0115),.0080,'brass',x=G.RKC,bevel=.0010,holes=[circ(0,0,.0034,14)]));P.append(ringx(b,.0072,.0034,G.RKC-.0036,G.RKC+.0046,'ruby',seg=18,bevel=.0004))
    for z in(-.0055,.0055):P.append(cx(b,.0022,G.RKW-.0035,G.RKW-.0026,'brass',y=.0260,z=z,seg=10,bevel=.0003))
    return b.join(P)
def die(b,G):
    P=[cx(b,.0032,.0108,.0374,'steel',seg=14,bevel=.0005),bx(b,.0212,.0268,-.0058,.0058,-.0040,.0040,'bronze',.0005),cx(b,.0052,.0104,.0122,'blued',seg=14,bevel=.0005),cx(b,.0050,.0188,.0206,'brass',seg=14,bevel=.0004),cx(b,.0050,.0274,.0291,'brass',seg=14,bevel=.0004),cx(b,.0052,.0359,.0378,'blued',seg=14,bevel=.0005)]
    return b.join(P)
def anchor(b,G):
    """node (xc, cord plane, zA)"""
    P=[]
    for s in(-1,1):P.append(lz(b,[(.0037,-.030),(.0056,-.030),(.0060,-.0294),(.0060,-.0225),(.0053,-.0215),(.0053,.0215),(.0060,.0225),(.0060,.0294),(.0056,.030),(.0037,.030),(.0037,-.030)],'brass',x=s*.0145,y=-.0080,seg=20))
    P.append(XZ(b,rrect(-.0093,-.0130,.0093,.0130,.003,3),.0080,'brass',y=-.0080,bevel=.0010))
    P.append(bx(b,-.0040,.0196,-.0040,.0034,-.0100,.0100,'brass',.0012))
    P.append(cz(b,.0030,.0090,.0330,'steel',seg=12));P.append((knob(b,.0070,.0060,'brass',14),xf((0,0,.0160))));P.append((b.extrude(circ(0,0,.0050,6),.0035,'blued',bevel=.0004,z0=.0232),Matrix()))
    P.append((b.tube([(.0040*math.sin(2*pi*i/14),0,.0366-.0040*math.cos(2*pi*i/14)) for i in range(14)],.0013,'steel',6,True),Matrix()))
    P.append(lz(b,[(0,.0385),(.0040,.0390),(.0046,.0410),(.0042,.0445),(.0034,.0460),(0,.0460)],'steel',seg=12))
    # yoke with its horizontal slot
    o=[(-.0040,-.0105),(.0200,-.0090),(.2130,-.0078)]+[(.2160+.0078*math.cos(-pi/2+pi*i/8),.0078*math.sin(-pi/2+pi*i/8)) for i in range(9)]+[(.2130,.0078),(.0200,.0090),(-.0040,.0105)]
    P.append(YZ(b,o,.0060,'gilt',x=G.YKW,bevel=.0007,holes=[caps((.0085,0),(.2095,0),.0067,6)]))
    for z in(-.0060,.0060):P.append(cx(b,.0022,.0184,.0200,'blued',y=.0010-.0010,z=z,seg=10,bevel=.0004))
    return b.join(P)
def finger(b,G):
    P=[YZ(b,[(-.0120,.2900),(.0120,.2900),(.0098,.3150),(.0092,.3600),(.0092,.5660)]+[(.0092*math.cos(pi*i/8),.5660+.0092*math.sin(pi*i/8)) for i in range(1,8)]+[(-.0092,.5660),(-.0092,.3600),(-.0098,.3150)],.0060,'steel',x=G.FGW,bevel=.0008,holes=[caps((0,.3945),(0,.5590),.0067,6),caps((0,.3150),(0,.3760),.0090,6)]),
       bx(b,G.FGW-.0100,G.FGW+.0100,-.0150,.0150,.2818,.2910,'brass',.0014)]
    for s in(-1,1):P.append(hexz(b,.0032,.2908,.0032,'blued',G.FGW+s*.0066,s*.0090))
    return b.join(P)
def column_low(b,G):
    """fixed parts of one noise column, x relative to the cord"""
    P=[]
    for s in(-1,1):
        P.append(cz(b,.0035,.3000,.6240,'steel',x=s*.0145,y=-.0420,seg=14))
        for z0,z1 in((.306,.322),(.600,.616)):P.append(XY(b,[(s*.0145-.0062,-.0700),(s*.0145+.0062,-.0700),(s*.0145+.0062,-.0420)]+[(s*.0145+.0062*math.cos(pi*i/6),-.0420+.0062*math.sin(pi*i/6)) for i in range(1,6)]+[(s*.0145-.0062,-.0420)],z1-z0,'brass',z=(z0+z1)/2,bevel=.0008))
        for z in(.2985,.6255):P.append((b.sphere(.0045,'brass',10),xf((s*.0145,-.0420,z))))
        for z in(.314,.608):P.append(cy(b,.0034,-.0930-.0030,-.0915,'blued',x=s*.0145,z=z,seg=6,bevel=.0005))
    # hanger of the rocker, hung from the follower rail
    P.append(YZ(b,[(.1600,.6250),(.2060,.6250),(.2020,.6120),(.1900,.5700),(.1850,.5350)]+[(.175+.0130*math.cos(.35-(pi+.7)*i/12),.510+.0130*math.sin(.35-(pi+.7)*i/12)) for i in range(13)]+[(.1650,.5350),(.1620,.5700),(.1605,.6120)],.0090,'green',x=.0530,bevel=.0012,holes=[caps((.1750,.5480),(.1790,.6020),.0110,6)]))
    P.append(bx(b,.0440,.0620,.1580,.2080,.6180,.6252,'green',.0015));P.append(cx(b,.0032,.0386,.0600,'steel',y=.175,z=.510,seg=12));P.append(cx(b,.0055,.0574,.0606,'blued',y=.175,z=.510,seg=12,bevel=.0006));P.append(ringx(b,.0070,.0032,.0469,.0486,'brass',y=.175,z=.510,seg=16,bevel=.0004))
    for y in(.1640,.2020):P.append(hexz(b,.0040,.6550,.0035,'blued',.0530,y))
    # bronze bush of the follower
    P.append((b.extrude(rrect(-.0105,-.0105,.0105,.0105,.002,3),.0080,'bronze',[rect(-.0050,-.0050,.0050,.0050)],.0008),xf((0,.22,.6560))));P.append((b.extrude(rrect(-.0105,-.0105,.0105,.0105,.002,3),.0060,'bronze',[rect(-.0050,-.0050,.0050,.0050)],.0008),xf((0,.22,.6230))))
    P.append(lz(b,[(0,0),(.0040,0),(.0040,.004),(.0028,.006),(.0028,.009),(.0050,.0115),(.0054,.0165),(.0046,.0185),(0,.0190)],'brass',x=.0180,y=.232,z=.6548,seg=12))
    return b.join(P)
def rake(b,G):
    """sliding fulcrum beam at T=0, absolute coordinates"""
    P=[];y=G.YO;x0,x1=-.2000,5.0760
    P.append(bx(b,x0,x1,y-.0180,y+.0180,.2402,.2470,'steel',.0010));P.append(bx(b,x0,x1,y-.0090,y+.0090,.2460,.2765,'green',.0015));P.append(bx(b,x0,x1,y-.0165,y+.0165,.2755,.2822,'green',.0014))
    for s in(-1,1):P.append(bx(b,x0+.01,x1-.01,y+s*.0165-.0010,y+s*.0165+.0010,.2768,.2808,'brass',.0006))
    # racks that keep it parallel (teeth down, one tooth exactly over the shaft at T=0)
    p=pi*.002;k0=math.ceil((.050-G.YT)/p);k1=math.floor((.292-G.YT)/p);T=k1-k0+1;y0=G.YT+k0*p
    me=b.rack(.002,T,.0110,.0172,'steel');zp=G.ZT+G.RT
    for x in TRK(G):
        P.append((me,Matrix(((0,0,-1,x),(1,0,0,y0),(0,-1,0,zp),(0,0,0,1)))));P.append(bx(b,x-.0080,x+.0080,y-.0230,y+.0230,.2350,.2480,'brass',.0012))
    # rack for the temperature gear (teeth to -x, a gap exactly at the gear's centre line at T=0)
    xp=G.TX+G.R2;k0=math.ceil((.066-G.TY)/p-.5);k1=math.floor((.316-G.TY)/p-.5);T=k1-k0+1;y0=G.TY+(k0+.5)*p
    P.append((b.rack(.002,T,.0110,.0140,'steel'),Matrix(((0,-1,0,xp),(1,0,0,y0),(0,0,1,G.TZG),(0,0,0,1)))))
    P.append(bx(b,xp+.0060,x0+.0160,y-.0260,y+.0260,.2480,.2745,'brass',.0015))
    for q in(-.0180,.0180):P.append(hexz(b,.0036,.2742,.0030,'blued',x0+.0040,y+q))
    return b.join(P)
TRK=lambda G:[G.XF[0]+.0550,G.XF[2]+.0550,G.XF[3]+.0550,G.XF[5]-.0550]
def torsion(b,G):
    P=[cx(b,.0080,-.0750,5.0850,'steel',seg=18)]
    for x in TRK(G):P.append(gearX(b,.002,18,.0120,'bronze',.0079,x));P.append(ringx(b,.0135,.0079,x+.0062,x+.0150,'brass',seg=22));P.append(cx(b,.0022,x+.0085,x+.0127,'blued',y=0,z=.0125,seg=8,bevel=.0004))
    for x in(G.XF[0]-.0440,G.XF[5]+.0290):P.append(ringx(b,.0135,.0079,x,x+.0100,'brass',seg=22))
    return b.join(P)
def tlink(b,G):
    """temperature slide at T=0: pin for G's eye, rack, two guide rods"""
    P=[];xa=-.3300;z=G.TZL
    P.append(XY(b,[(xa-.0075,.0935),(xa+.0075,.0935),(xa+.0060,.1200),(xa+.0060,.2900)]+[(xa+.0090*math.cos(a),.3000+.0090*math.sin(a)) for a in [-.6+(pi+1.2)*i/12 for i in range(13)]]+[(xa-.0060,.2900),(xa-.0060,.1200)],.0110,'brass',z=z-.0035,bevel=.0012,holes=[caps((xa,.125),(xa,.190),.0060,6)]))
    P.append(cz(b,.0040,z-.0090,.3660,'steel',x=xa,y=.3000,seg=18,bevel=.0006));P.append(lz(b,[(0,.3640),(.0062,.3640),(.0066,.3648),(.0066,.3664),(.0048,.3690),(0,.3696)],'blued',x=xa,y=.3000,seg=16));P.append(ringz(b,.0078,.0040,z+.0018,.3524,'brass',x=xa,y=.3000,seg=18,bevel=.0005))
    for y in GR_Y:
        P.append(cx(b,.0045,xa-.0105,-.2445,'steel',y=y,z=z-.0035,seg=16,bevel=.0008));P.append((b.extrude(circ(0,0,.0070,6),.0035,'blued',bevel=.0006),xf((xa-.0080,y,z-.0035),ZtoX)))
    p=pi*.002;xs=[G.TX+(k+.5)*p for k in range(-9,3)];T=len(xs);pit=G.TY+G.R1
    P.append((b.rack(.002,T,.0120,.0110,'steel'),Matrix(((1,0,0,xs[0]),(0,-1,0,pit),(0,0,-1,z),(0,0,0,1)))))
    P.append(bx(b,xa-.0060,xs[0]+.0090,pit+.0030,pit+.0108,z-.0060,z+.0060,'brass',.0010))
    return b.join(P)
GR_Y=(.1950,.2500)
def tarb(b,G):
    """temperature arbor, node at (TX,TY,0)"""
    P=[cz(b,.0060,.2180,.3950,'steel',seg=18),XY(b,circ(0,0,.0135,24),.0120,'brass',z=G.TZG+.0105,bevel=.0015,holes=[circ(0,0,.0059,16)])]
    P.append((b.gear(.002,60,.0100,'brass',.0058,spokes=5,hub=.014,rim=2.4),xf((0,0,G.TZG))));P.append((b.gear(.002,12,.0170,'steel',.0052),xf((0,0,G.TZL))))
    P.append(ringz(b,.0105,.0059,G.TZL-.0150,G.TZL-.0088,'brass',seg=20))
    # pointer over the dial: at T=0 it points to -x
    a=0
    P.append(XY(b,[(.0120,-.0024),(.0120,.0024),(.0040,.0060),(-.0040,.0060),(-.0200,.0026),(-.0430,.0003),(-.0430,-.0003),(-.0200,-.0026),(-.0040,-.0060),(.0040,-.0060)],.0016,'blued',z=.3905,bevel=.0004));P.append(lz(b,[(0,.3890),(.0075,.3890),(.0082,.3900),(.0082,.3935),(.0060,.3965),(.0030,.3985),(0,.3990)],'brass',seg=20))
    return b.join(P)
def temp_static(b,G):
    P=[];x,y=G.TX,G.TY;yp=-.0150
    P.append(lz(b,[(0,0),(.0340,0),(.0360,.002),(.0360,.010),(.0300,.016),(.0190,.020),(.0135,.030),(.0115,.060),(.0110,.200),(.0135,.208),(.0135,.2500),(.0110,.2560),(.0110,.352),(.0135,.360),(.0135,.382),(.0100,.392),(.0060,.398),(0,.400)],'green',x=x,y=yp,seg=30))
    for k in range(4):a=pi/4+pi/2*k;P.append(hexz(b,.0042,.0098,.0040,'blued',x+.0275*math.cos(a),yp+.0275*math.sin(a)))
    for z,h in((.2290,.0140),(.3720,.0130)):P.append(XY(b,taper((x,yp),(x,y),.0140,.0120),h,'green',z=z,bevel=.0015,holes=[circ(x,y,.0080,18)]));P.append(ringz(b,.0082,.0061,z-h/2-.0012,z+h/2+.0012,'bronze',x=x,y=y,seg=20,bevel=.0005))
    # dial
    P.append(ringz(b,.0460,.0084,.3782,.3812,'brass',x=x,y=y,seg=48,bevel=.0010));P.append(ringz(b,.0440,.0100,.3808,.3828,'enamel',x=x,y=y,seg=48,bevel=.0004))
    k1=.02/G.R1
    for i in range(0,23):
        T=.1*i;a=pi-k1*T;big=i%10==0;L=.0080 if big else (.0055 if i%5==0 else .0036)
        P.append((b.box(L,.0011 if big else .0006,.0004,'black',0),Matrix.Translation((x,y,.3829))@Matrix.Rotation(a,4,'Z')@Matrix.Translation((.0425-L/2,0,0))))
    for T,s in((0,'0'),(.5,'½'),(1,'1'),(1.5,'1½'),(2,'2')):
        a=pi-k1*T;P.append((flat(b,s,.0110,'black'),Matrix.Translation((x+.0285*math.cos(a),y+.0285*math.sin(a),.3830))))
    P.append((flat(b,'T',.0130,'red'),Matrix.Translation((x,y+.0240,.3830))) if 0 else (flat(b,'T',.0120,'black'),Matrix.Translation((x+.0010,y-.0200,.3830))))
    # pedestal with the two bushes of the slide
    z=G.TZL-.0035;ya,yb=GR_Y;xp=-.2620;ym=(ya+yb)/2
    P.append(lz(b,[(0,0),(.0300,0),(.0315,.002),(.0315,.009),(.0260,.014),(.0165,.018),(.0120,.028),(.0100,.060),(.0092,.270),(.0120,.300),(.0150,.318),(.0150,.326),(0,.326)],'green',x=xp,y=ym,seg=28))
    for k in range(4):a=pi/4+pi/2*k;P.append(hexz(b,.0040,.0088,.0038,'blued',xp+.0240*math.cos(a),ym+.0240*math.sin(a)))
    P.append(XY(b,taper((xp,ya),(xp,yb),.0125,.0124),.0110,'green',z=.3262,bevel=.0015))
    for yy in(ya,yb):P.append(ringx(b,.0105,.0048,xp-.0125,xp+.0125,'bronze',y=yy,z=z,seg=22,bevel=.0008))
    b.put(b.join(P),name='D.tempframe')
def train_parts(b,G):
    # g1 : on the end of F's read shaft
    P=[gearX(b,G.MG,22,.0140,'steel',.0150,0),ringx(b,.0265,.0151,.0068,.0124,'brass',seg=28),(b.cyl(.0022,.008,'blued',8,.0006),xf((.0096,0,.0250)))]
    b.node('D.g1',b.join(P))
    d=G.XB-G.XA
    P=[gearX(b,G.MG,68,.0140,'brass',.0090,0,spokes=6,hub=.022,rim=2.4),gearX(b,G.MG,20,.0150,'steel',.0090,d),cx(b,.0092,-.0240,.0500,'steel',seg=20),ringx(b,.0200,.0090,.0068,.0158,'brass',seg=26),ringx(b,.0200,.0090,-.0092,-.0068,'brass',seg=26)]
    b.node('D.g2',b.join(P))
    P=[gearX(b,G.MG,68,.0140,'brass',.0136,0,spokes=6,hub=.026,rim=2.4),ringx(b,.0250,.0137,-.0130,.0100,'brass',seg=28),(b.cyl(.0024,.010,'blued',8,.0006),xf((-.0100,0,.0230)))]
    b.node('D.g3',b.join(P))
def train_static(b,G):
    P=[];A=(G.YS,G.ZS);L=(G.LY,G.LZ);D=(G.GY,G.GZ)
    HR={A:.0200,L:.0146,D:.0196}
    def arm(c0,c1,r0,r1,x,w):return YZ(b,taper(c0,c1,r0,r1),w,'green',x=x,bevel=.0014,holes=[circ(c[0],c[1],HR[c],20) for c in(c0,c1) if c in HR])
    for x,left in((-.2290,1),(-.1720,0)):
        w=.0095 if left else .0080
        P.append(arm(A,L,.0260,.0200,x,w*.98))
        K=(.4150,.5200) if not left else D
        P.append(arm(L,K,.0180,.0240 if left else .0150,x,w))
        F_=(.4150,.022)
        P.append(YZ(b,[(K[0]-.0170,K[1]-(.0215 if left else 0)),(.4000,.100),(.3700,.040),(.3640,.014),(.3640,0),(.4800,0),(.4800,.014),(.4660,.040),(.4420,.100),(K[0]+.0190,K[1]-(.0215 if left else 0))],w*1.02,'green',x=x,bevel=.0014))
        P.append(bx(b,x-.0150,x+.0150,.3600,.4840,0,.0130,'green',.003))
        for y in(.3720,.4720):P.append(hexz(b,.0052,.0128,.0046,'blued',x,y))
        for c,r,bo in((A,.0300,.0141),(L,.0220,.0093))+(((D,.0290,.0152),) if left else ()):
            P.append(ringx(b,r*.72,bo,x-w/2-.0012,x+w/2+.0012,'bronze',y=c[0],z=c[1],seg=26,bevel=.0006))
        for c,h in((A,.026),(L,.0200))+(((D,.0245),) if left else ()):
            P.append(lz(b,[(0,0),(.0040,0),(.0040,.004),(.0028,.006),(.0028,.009),(.0050,.0115),(.0054,.0165),(.0046,.0185),(0,.0190)],'brass',x=x,y=c[0],z=c[1]+h-.0010,seg=12))
    for y,z in((.4190,.2100),(.4200,.4600),(.4300,.0700)):P.append(lx(b,[(0,-.2245),(.0075,-.2245),(.0075,-.2200),(.0052,-.2160),(.0052,-.1830),(.0075,-.1790),(.0075,-.1760),(0,-.1760)],'brass',y=y,z=z,seg=16))
    # seed dial pointer
    P.append(XZ(b,[(0,0)],.001,'blued') if 0 else YZ(b,[(G.YS-.0024,G.ZS+.0500),(G.YS+.0024,G.ZS+.0500),(G.YS+.0003,G.ZS+.0290),(G.YS-.0003,G.ZS+.0290)],.0012,'blued',x=-.2478,bevel=.0003));P.append(bx(b,-.2486,-.2330,G.YS-.0045,G.YS+.0045,G.ZS+.0440,G.ZS+.0520,'brass',.001));P.append(bx(b,-.2345,-.2245,G.YS-.0060,G.YS+.0060,G.ZS+.0210,G.ZS+.0520,'green',.001))
    b.put(b.join(P),name='D.trainframe')
def rails(b,G):
    P=[]
    x0,x1=-.1900,5.0740
    # lower and upper crosshead rails, follower rail
    for z0,z1 in((.3000,.3400),(.5980,.6230)):
        P.append(bx(b,x0,x1,-.0910,-.0690,z0,z1,'green',.0020))
        for s in(-1,1):P.append(bx(b,x0+.004,x1-.004,-.0922,-.0905,(z0 if s<0 else z1)-s*.0055-.0011,(z0 if s<0 else z1)-s*.0055+.0011,'brass',.0005))
    hol=[rrect(xcf(G,v)-.0062,.2138,xcf(G,v)+.0062,.2262,.001,2) for v in range(G.NV)]
    P.append(XY(b,rect(-.1720,.1620,5.0500,.2420),.0300,'green',z=.6400,holes=hol,bevel=.0020))
    for s in(.1635,.2405):P.append(bx(b,-.1700,5.0480,s-.0014,s+.0014,.6490,.6520,'brass',.0006))
    b.put(b.join(P),name='D.noiserails')
def build_low(b,G,cams):
    b.node('D.cams',camshaft(b,G,cams))
    fo,fr,rk,di,an,fi,cl=follower(b,G),froller(b,G),rocker(b,G),die(b,G),anchor(b,G),finger(b,G),column_low(b,G)
    for v in range(G.NV):
        b.node(f'D.fol.{v}',fo);b.node(f'D.frl.{v}',fr);b.node(f'D.rkr.{v}',rk);b.node(f'D.die.{v}',di);b.node(f'D.anc.{v}',an);b.node(f'D.fng.{v}',fi)
        b.put(cl,(xcf(G,v),0,0),name=f'D.nc.{v}')
    b.node('D.rake',rake(b,G));b.node('D.tsh',torsion(b,G));b.node('D.tlink',tlink(b,G));b.node('D.tarb',tarb(b,G))
    temp_static(b,G);train_parts(b,G);train_static(b,G);rails(b,G)
