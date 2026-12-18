# B_bank.py : station B, third act: value drive, four wheel-and-disc integrators on one lay shaft, heart arbors, dials, pinions, bus rods, residual levers
from B_lib import *
import B_frame as F,B_head as HD
Xb,ys,yV,xp1=G['Xb'],G['ys'],G['yV'],G['xp1'];zp1=G['zp1'];zd=G['zd'];yL=G['yL'];zpin=G['zpin'];yRk=G['yRk'];yBus=G['yBus'];zBus=G['zBus']
def build(b,k):
    vdrive(b,k);bank(b,k);arbors(b,k);bus(b,k);residual(b,k)
# ------------------------------------------------------------------------------------------------ value rods -> push rods
def vdrive(b,k):
    mV=G['mV']
    # 20 tooth pinion on the V rod (shared)
    p=k.gearw(mV,20,.0100,'brass',.0041,0,hub=.0098,hw=.0100)
    p.append(k.la([(.0042,.0048),(.0085,.0048),(.0092,.0055),(.0092,.0108),(.0085,.0115),(.0042,.0115)],'brass',ID,18));p.append(k.la([(.0042,-.0060),(.0075,-.0060),(.0080,-.0055),(.0080,-.0048),(.0042,-.0048)],'brass',ID,16))
    p1=b.join(p)
    dg=b.join([k.zc(.0015,-.0186,-.0045,'steel',0,.0205,10,.0002),k.zc(.0030,-.0062,-.0048,'steel',0,.0205,12,.0003)])
    # 50 tooth wheel in the plane of the push rod
    p=k.gearw(mV,50,.0100,'brass',.0041,5,2.0,.0140,.0100)
    p.append(k.la([(.0042,.0045),(.0120,.0045),(.0120,.0062),(.0092,.0075),(.0092,.0186),(.0042,.0186)],'brass',ID,20));p.append(k.la([(.0042,-.0078),(.0090,-.0078),(.0096,-.0072),(.0096,-.0045),(.0042,-.0045)],'brass',ID,18))
    p2=b.join(p)
    dn=b.join([k.zc(.0025,.0045,.0168,'steel',0,.029,12,.0003),k.zc(.0050,.0048,.0066,'steel',0,.029,14,.0004)])
    leg=b.join([k.xc(.0009,.0100,.0335,'blued',seg=8,bev=.0002)])
    for i in range(4):
        b.node(f'B.p1.{i}',p1);b.node(f'B.p2.{i}',p2);b.node(f'B.dg.{i}',dg);b.node(f'B.dn.{i}',dn);b.node(f'B.hpa.{i}',leg);b.node(f'B.hpb.{i}',leg)
    # hanger plates: local x from the pinion axis, all the same plate at different depths
    dx=G['T2']*mV/2;xr=dx+.0110+.0081
    out=[(-.0265,1.8700),(.0500,1.8700)]
    o=rnd([(-.0240,1.8700),(-.0110,1.800)]+arc(0,zp1,.0132,math.radians(160),math.radians(330),10)+[(.030,1.7700),(xr-.0085,1.7450)]+arc(xr,zp1,.0098,math.radians(215),math.radians(400),10)+[(xr+.004,1.800),(.058,1.8480),(.0450,1.8700)],[.002,.010]+[0]*11+[.02,0]+[0]*11+[.01,.012,.002],3)
    ho=[circ(.0039,12,0,zp1),circ(.0030,10,xr,zp1),rnd([(.0020,1.7700),(.0580,1.7690),(.0500,1.8350),(.0000,1.8480)],.012,4)]
    pl=b.join([k.yp(o,0,.0080,'green',ho,.0012)])
    # stud through both wheels, strap with the roller that carries the rod under the pinion: the same set for all four (local origin: pinion axis, plane of the 50 wheel)
    p=[pl_ for pl_ in ()]
    x=0;y=yV[0]-ys[0];yh=.0085;xp0=0
    if 1:
        p.append(k.yc(.0040,y-.0205,yh+.0090,'steel',x,zp1,14));p.append(k.hexb(.0062,YB(x,yh+.0080,zp1),'steel',.0040))
        p.append(k.yp(link([(x,zp1,.0090),(x,1.7035,.0082)],.0055),y-.0195,y-.0128,'brass',[circ(.0039,12,x,zp1)],.0009));p.append(k.dome(.0072,.0040,'brass',FR(x,y-.0193,zp1),14))
        p.append(k.yc(.0030,y-.0200,y+.0088,'steel',x,1.7035,10));p.append(k.dome(.0048,.0018,'brass',YB(x,y+.0082,1.7035),12));p.append(k.dome(.0050,.0022,'brass',FR(x,y-.0193,1.7035),12))
        p.append(k.la([(.0031,-.0078),(.0116,-.0078),(.0122,-.0072),(.0122,-.0060),(.0103,-.0056),(.0103,.0056),(.0122,.0060),(.0122,.0072),(.0116,.0078),(.0031,.0078),(.0031,-.0078)],'bronze',FR(x,y,1.7035),22));p.append(k.tu(.0031,.0052,.0049,'brass',FR(x,y-.0079,1.7035),12))
        # backing roller of the upright rack
        p.append(k.yc(.0030,-.0072,yh+.002,'steel',x+xr,zp1,10));p.append(k.ring(.0080,.0031,-.0052,.0052,'bronze',FR(x+xr,0,zp1),20,.0006));p.append(k.dome(.0048,.0020,'brass',FR(x+xr,-.0066,zp1),12))
    vd=b.join(p)
    for i in range(4):
        yh=ys[i]+.0085;b.put(pl,(xp1[i],yh,0),name=f'B.st.vhang.{i}');b.put(vd,(xp1[i],ys[i],0),name=f'B.st.vdr.{i}')
        a,c=min(yh,F.YGV-.012),max(yh+.008,F.YGV+.012)
        p=[k.box(xp1[i]-.0250,xp1[i]+.0450,a,c,1.8600,1.8705,'green',.0015)]
        for xx in(-.0150,.0350):p.append(k.hexb(.0042,DN(xp1[i]+xx,F.YGV,1.8602),'steel',.0035))
        b.put(b.join(p),name=f'B.st.vdt.{i}')
    # push rods with upright rack, stop collars, stirrup and fork
    z0=zp1+G['ur0']-zd
    MR=TR(0,0,z0)@Matrix(((0,-1,0,0),(0,0,-1,0),(1,0,0,0),(0,0,0,1)))
    rk=b.rack(mV,G['urN'],.0100,.0110,'steel')
    ci=1.30-zd                                   # height of the guide
    ZC=.360
    if 1:
        p=[(rk,MR),k.box(-.0060,.0110,-.0060,.0060,z0-.0200,z0-.0030,'steel',.0012),k.zc(.0050,ZC,z0-.0100,'steel',seg=16)]
        p.append(k.zc(.0040,z0+.2990,z0+.3120,'steel',.0055,0,12))
        for a,c in((ci+.1264,ci+.137),(ci-.137,ci-.1264)):
            p.append(k.ring(.0105,.0049,a,c,'brass',ID,20))
        p.append(k.ring(.0100,.0050,ci+.1250,ci+.1270,'ivory',ID,18,.0003));p.append(k.ring(.0100,.0050,ci-.1270,ci-.1250,'ivory',ID,18,.0003))
        # crosspiece
        p.append(k.zp(hull([(-.0280,0,.0062),(0,0,.0085),(.0280,0,.0062)]),ZC-.0050,ZC+.0050,'blued',bev=.0010));p.append(k.tu(.0049,.0090,.0120,'brass',TR(0,0,ZC+.0045),18))
        for sx in(-1,1):
            p.append(k.zc(.0040,.0230,ZC+.0075,'steel',sx*.028,0,12));p.append(k.hexb(.0052,TR(sx*.028,0,ZC+.0048),'steel',.0034))
        # fork in the groove of the wheel hub: U open to the front so that the wheel can be lifted off the disc
        dl_=G['dl'];sd_,cd_=S_(dl_),C_(dl_);h_=.0089;u=arc(0,0,h_,dl_,pi+dl_,10)
        x1=h_*cd_+(.0130+h_*sd_)/cd_*sd_;x2=-h_*cd_+(.0130-h_*sd_)/cd_*sd_                      # the U opens along the swing of the spindle
        o=[(-.0345,-.0060),(-.0345,.0075),(-.026,.0150),(.026,.0150),(.0345,.0075),(.0345,-.0060),(.0180,-.0130),(x1,-.0130)]+u+[(x2,-.0130),(-.0180,-.0130)]
        p.append(k.zp(rnd(o,[.004,.004,.004,.004,.004,.004,.003,.001]+[0]*len(u)+[.001,.003],3)[::-1],.0217,.0263,'brass',bev=.0007))
        pu=b.join(p)
    for i in range(4):
        s='s%d'%i;b.node(f'B.push.{i}',pu)
        b.node(f'B.pc.{i}',b.join(k.collar(.0050,.0200,s,TR(0,0,ZC+.030),R=.0092,screw=False)+k.collar(.0050,.0140,s,TR(0,0,ci+.22),R=.0092,screw=False)+[k.tu(.0039,.0066,.0100,s,TR(sx*.028,0,.0268),14) for sx in(-1,1)]))
    # push rod guides on R1
    for i in range(4):
        x,y=Xb[i],ys[i];p=[]
        p.append(k.zp(link([(x,y,.0135),(x,-.4640,.0200)],.0090) if y>-.43 else hull([(x,y,.0135),(x,-.4640,.0150)]),1.2915,1.3085,'green',[circ(.0090,16,x,y)],.0012))
        p.append(k.box(x-.0200,x+.0200,-.4700,-.4600,1.2845,1.3155,'green',.0015))
        for s in(-1,1):p.append(k.hexb(.0042,YB(x+s*.0150,-.4602,1.300),'steel',.003))
        if y>-.43:p.append(k.xp(rnd([(-.4610,1.285),(y-.0130,1.2915),(y-.0130,1.2925),(-.4610,1.2925)],.0005,1),x-.003,x+.003,'green',bev=.0005) if False else k.xp([(-.4610,1.2780),(y-.0140,1.2905),(y-.0140,1.2925),(-.4610,1.2925)],x-.0035,x+.0035,'green',bev=.0006))
        p+=k.bush(.0050,.0200,TR(x,y,1.3000),R=.0089,fl=.0018,ft=.0016)
        b.put(b.join(p),name=f'B.st.vguide.{i}')
# ------------------------------------------------------------------------------------------------ lay shaft, discs, wheels, spindles
def bank(b,k):
    lb=HD.bev25(b,k);b.node('B.lbs',lb)
    p=[k.zc(.0080,-4.0520,-3.1560,'steel',seg=16)]                          # local z = world x
    for x in(-4.0180,-3.8135,-3.6140,-3.5835,-3.2000):p.append(k.ring(.0135,.0079,x,x+.0075,'brass',ID,18))
    for x in(-4.0520,-3.1620):p.append(k.ring(.0105,.0060,x,x+.0060,'brass',ID,16))
    for x in Xb+[G['xD']]:p+=HD.hub25(k,TR(0,0,x))
    b.node('B.lay',b.join(p))
    # disc (shared): the working face is at local z=0, facing the wheel
    R,t=.1300,.0140
    p=[k.la([(0,0),(.1256,0),(.1262,.0005),(.1262,t-.0010),(.1250,t),(.0,t)],'steel',ID,96)]
    p.append(k.la([(.1260,-.0002),(.1298,-.0002),(R,.0006),(R+.0006,.0020),(R+.0006,t-.0010),(R-.0004,t),(.1260,t)],'gilt',ID,96))
    q=[]
    for rr in(.025,.05,.075,.100,.115):q+=rring(rr-.0003,rr+.0003,0,TAU,72)
    for j in range(12):q.append(rtick(TAU*j/12,.0265,.0485 if j%3 else .1135,.0007));q.append(rtick(TAU*j/12,.0515,.1135,.0007)) if j%3 else 0
    p.append(k.quads([e[::-1] for e in q],'dark',TR(0,0,-.00006)))
    q=[rtick(TAU*j/60,.1268,.1293,.0007 if j%5 else .0014) for j in range(60)];p.append(k.quads([e[::-1] for e in q],'black',TR(0,0,-.00026)))
    for j in range(3):p.append(k.zc(.0028,-.0003,.0010,'ruby' if j==0 else 'gilt',.1205*C_(TAU*j/3),.1205*S_(TAU*j/3),12,.0001))
    p.append(k.la([(.0088,t-.0005),(.0420,t-.0005),(.0400,t+.0030),(.0270,t+.0060),(.0240,t+.0085),(.0240,t+.0110),(.0230,t+.0120),(.0088,t+.0120)],'steel',ID,32))
    for j in range(3):p.append(k.zc(.0022,0,.0018,'blued',0,0,8,.0003,RZ(TAU*j/3)@TR(.0236,0,t+.0085)@RY(pi/2)))
    disc=b.join(p)
    for i in range(4):
        b.node(f'B.disc.{i}',disc);b.node(f'B.lb.{i}',lb)
        z0=ys[i]+G['rw']+.0015-yL;b.node(f'B.db.{i}',lb)
        b.node(f'B.dsh.{i}',b.join([k.la([(0,z0),(.0084,z0),(.0090,z0+.0006),(.0090,-.0426),(.0084,-.0422),(.0078,-.0422),(.0078,-.0146),(.0070,-.0138),(0,-.0138)],'steel',ID,18)]))
        # quill and pedestal
        y0,y1=ys[i]+G['rw']+t+.0145,-.1860
        zt=zd;zb=F.ZB11-.0005;p=[]
        x=0;o=[(x-.0380,zb),(x+.0380,zb),(x+.0330,zb+.0130),(x+.0175,zt-.0150)]+arc(x,zt,.0225,math.radians(-32),math.radians(212),18)+[(x-.0175,zt-.0150),(x-.0330,zb+.0130)]
        p.append(k.yp(rnd(o,[.003,.003,.008,.010]+[0]*19+[.010,.008],2),-.2165,-.1875,'green',[circ(.0150,20,x,zt),slot(x-.008,zb+.028,x+.008,zb+.028,.0090,6)],.0016))
        for s in(-1,1):p.append(k.hexb(.0046,FR(x+s*.0285,-.2163,zb+.0085),'steel',.0035))
        p.append(k.oil(TR(x,-.2020,zt+.0215),.95))
        dp=k.memo('dped',lambda:b.join(p));b.put(dp,(Xb[i],0,0),name=f'B.st.dped.{i}');p=[];x=Xb[i]
        L=y1-y0
        if L>.06:p.append(k.la([(.0142,0),(.0180,0),(.0195,.0015),(.0195,.0100),(.0168,.0130),(.0168,L-.0360),(.0195,L-.0330),(.0195,L),(.0142,L)],'green',YB(x,y0,zt),26))
        p+= [k.la([(.00950,-.0020),(.0185,-.0020),(.0190,-.0015),(.0190,.0012),(.0149,.0016),(.0149,L-.0016),(.0190,L-.0012),(.0190,L+.0015),(.0185,L+.0020),(.00950,L+.0020),(.00950,-.0020)],'bronze',YB(x,y0,zt),22)]
        if L>.11:p.append(k.oil(TR(x,y0+.0055,zt+.0190),.8))
        b.put(b.join(p),name=f'B.st.disced.{i}')
        # wheel: crowned steel tyre, web in the colour of the channel, grooved splined hub
        rw=G['rw'];s='s%d'%i
        b.node(f'B.wc.{i}',b.join([k.pl(circ(.0431,36),-.0021,.0021,s,[circ(.0118,16)]+[kidney(.0175,.0375,TAU*j/5+.3,TAU*(j+1)/5+.3,.0075,.0060,4) for j in range(5)],.0006)]))
        p=[k.la([(.0430,-.0034),(rw-.0014,-.0034),(rw-.0004,-.0020),(rw,0),(rw-.0004,.0020),(rw-.0014,.0034),(.0430,.0034),(.0430,-.0034)],'steel',ID,64)]
        sh=star(.00630,6,.0015)
        p.append(k.la([(.0122,-.0120),(.0130,-.0112),(.0130,-.0040),(.0150,-.0028),(.0150,.0028),(.0130,.0040),(.0130,.0206),(.0124,.0212),(.0085,.0212),(.0085,.0268),(.0124,.0268),(.0130,.0274),(.0130,.0314),(.0122,.0320)],'brass',ID,26))
        for z,zz in((-.0120,-.0118),(.0318,.0320)):p.append(k.pl(circ(.0123,26),z,zz,'brass',[sh],0))
        p.append(k.pl(circ(.0084,18),-.0119,.0319,'bronze',[sh],0))
        p.append(k.pl(rnd([(.0170,-.0018),(.0415,-.0012),(.0415,.0012),(.0170,.0018)],.0004,1),.0018,.0027,'ivory',bev=.0002,M=RZ(.3)));p.append(k.zc(.0016,.0028,.0040,'ruby',.0465,0,10,.0002,RZ(.3)))
        b.node(f'B.w.{i}',k.memo('bankwheel',lambda:b.join(p)))
        # spindle: spline, ruby ball at the lower bearing, plain journal above
        pz=zpin[i]+G['zLo'];zt2=G['zUp']-pz
        p=[k.pl(star(.0060,6,.0015),zpin[i]+.0320-pz,zt2-.0110,'steel',bev=0),k.zc(.0055,zt2-.0120,zt2+.0130,'steel',seg=16)]
        p.append(k.la([(.0030,-.0104)]+[(.0104*S_(pi*j/10)*1.0,-.0104*C_(pi*j/10)) for j in range(3,8)]+[(.0030,.0104)],'ruby',ID,20))
        p.append(k.dome(.0050,.003,'brass',TR(0,0,zt2+.0126),12))
        b.node(f'B.sp.{i}',b.join(p))
    # lay shaft brackets on the bench girder
    o=[(-.2180,F.ZB11-.0005),(-.1820,F.ZB11-.0005),(-.1640,.5500),(-.1410,.5850)]+arc(yL,zd,.0195,math.radians(-30),math.radians(170),14)+[(-.1800,.5850),(-.2080,.5250)]
    br=b.join([k.xp(rnd(o,[.002,.004,.02,.004]+[0]*15+[.01,.02],3),-.0075,.0075,'green',[circ(.0126,18,yL,zd)],.0014),k.box(-.0180,.0180,-.2185,-.1815,F.ZB11-.0005,F.ZB11+.0075,'green',.0016)]+k.bush(.0080,.0210,AX(0,yL,zd),R=.0125,fl=.0026)+[k.oil(TR(0,yL,zd+.0185),.9)]+[k.hexb(.0040,TR(s*.0128,-.2000,F.ZB11+.0072),'steel',.003) for s in(-1,1)])
    for x in(-4.0300,-3.8250,-3.5950,-3.1800):b.put(br,(x,0,0),name=f'B.st.laybr.{x}')
    # bracket with the lowest bearing of the score shaft
    x,y=G['xD'],G['ySc'];z=.6820
    p=[k.yp(rnd([(x-.0260,F.ZB11-.0005),(x+.0260,F.ZB11-.0005),(x+.0150,.600),(x+.0130,z+.0090),(x-.0130,z+.0090),(x-.0150,.600)],[.003,.003,.03,.004,.004,.03],3),-.2075,-.1945,'green',bev=.0014)]
    p.append(k.zp(link([(x,y,.0175),(x,-.2010,.0150)],.0100),z-.0090,z+.0090,'green',[circ(.0116,18,x,y)],.0013));p+=k.bush(.0070,.0240,TR(x,y,z),R=.0115,fl=.0025)
    for s in(-1,1):p.append(k.hexb(.0046,FR(x+s*.0165,-.2073,F.ZB11+.0090),'steel',.0035))
    b.put(b.join(p),name='B.st.ssfoot')
# ------------------------------------------------------------------------------------------------ 20:40 bevels, heart arbors, dials, pinions
def arbors(b,k):
    mB=G['m40']
    g=b.bevel(mB,20,40,.012,'brass',.0058);g20=b.join([(g,ID),k.la([(.0062,-.0660),(.0092,-.0660),(.0100,-.0652),(.0100,-.0520),(.0062,-.0520)],'brass',ID,18),k.zc(.0016,0,.0014,'blued',0,0,8,.0003,TR(0,.0096,-.0595)@RX(-pi/2))])
    g=b.bevel(mB,40,20,.012,'brass',.0352)
    g40=b.join([(g,ID),k.pl(circ(.0360,40),-.0303,-.0262,'brass',[circ(.0060,14)]+[kidney(.0135,.0325,TAU*j/5,TAU*(j+1)/5,.0055,.0045,6) for j in range(5)],.0006),k.la([(.0061,-.0380),(.0110,-.0380),(.0120,-.0370),(.0120,-.0215),(.0110,-.0205),(.0061,-.0205)],'brass',ID,20),k.zc(.0016,0,.0014,'blued',0,0,8,.0003,TR(0,.0116,-.0340)@RX(-pi/2))])
    pin=b.join(k.gearw(G['mR'],20,.0120,'steel',.0059,0,hub=.0115,hw=.0120)+[k.la([(.0060,-.0130),(.0105,-.0130),(.0112,-.0123),(.0112,-.0055),(.0060,-.0055)],'steel',ID,18)])
    ht=[tuple(q) for q in J['heart']]
    for i in range(4):
        x,y=Xb[i],ys[i];z=zpin[i];s='s%d'%i
        b.node(f'B.g20.{i}',g20);b.node(f'B.g40.{i}',g40);b.node(f'B.pin.{i}',pin)
        ry=-(-.1855-y)
        b.node(f'B.hc.{i}',b.join([k.zc(.0060,.1410+y,.1180,'steel',seg=16),k.ring(.0105,.0059,ry+.0105,ry+.0150,'brass',ID,18,.0005),k.la([(.0059,.0530),(.0085,.0530),(.0092,.0537),(.0092,.0608),(.0059,.0608)],s,ID,18),k.la([(.0059,.0692),(.0092,.0692),(.0092,.0790),(.0085,.0797),(.0059,.0797)],s,ID,18)]))
        p=[]
        p.append(k.pl(ht,.0605,.0695,'steel',[circ(.0060,14),circ(.0055,14,0,.0165),circ(.0040,12,.0115,.0110),circ(.0040,12,-.0115,.0110)],.0010))
        p.append(k.ring(.0105,.0059,.1022,.1065,'brass',ID,18,.0005))
        # hand
        o=[(-.0060,-.0180),(0,-.0215),(.0060,-.0180),(.0036,0),(.0024,.0260),(.0046,.0320),(0,.0475),(-.0046,.0320),(-.0024,.0260),(-.0036,0)]
        p.append(k.pl(rnd(o,[.003,.003,.003,.001,.002,.001,0,.001,.002,.001],2),.1145,.1162,'blued',[circ(.0058,12)],.0004));p.append(k.dome(.0078,.0042,'brass',TR(0,0,.1160),16));p.append(k.ring(.0078,.0058,.1100,.1146,'brass',ID,16,.0004))
        b.node(f'B.hs.{i}',k.memo('hs',lambda:b.join(p)))
        # front A-frame with enamel dial and plunger guide
        p=[];yf,yb=y-.0990,y-.0890;zB=F.ZB
        gz=z-.0550-.0305                                      # height of the plunger guide
        hw=.0500;tt=.0105
        o=[(x-hw-.010,zB),(x-hw+.012,zB),(x-.0240,gz-.0080),(x+.0240,gz-.0080),(x+hw-.012,zB),(x+hw+.010,zB),(x+.0125,z-.0080)]+arc(x,z,.0150,math.radians(-28),math.radians(208),14)+[(x-.0125,z-.0080)]
        tri=[(x-.0200,gz+.0060),(x+.0200,gz+.0060),(x+.0070,z-.0165),(x-.0070,z-.0165)]
        p.append(k.yp(rnd(o,[.002,.004,.008,.008,.004,.002,.002]+[0]*15+[.002],3),yf,yb,'green',[circ(.0098,16,x,z),rnd(tri,.005,3)],.0014))
        for sx in(-1,1):
            p.append(k.box(x+sx*hw-.0180,x+sx*hw+.0180,yf-.0060,yb+.0030,zB-.0005,zB+.0080,'green',.0016));
            for e in(-.0120,.0120):p.append(k.hexb(.0034,TR(x+sx*hw+e,yf-.0015,zB+.0078),'steel',.003)) if abs(e)>.02 else p.append(k.hexb(.0032,TR(x+sx*(hw+.0125),yf+.003,zB+.0078),'steel',.003)) if e>0 else None
        yp=y+G['yH']
        p.append(k.la([(.0043,-.0005),(.0110,-.0005),(.0110,.0040),(.0085,.0060),(.0085,.0200),(.0043,.0200),(.0043,-.0005)],'bronze',TR(x,yp,zB),18))
        # dial
        M=FR(x,0,z);d=-(yf)+.0065
        p=[e for e in p if e is not None]
        p+=k.label('x%d'%i,.034,.0138,FR(x,yf+.0002,gz-.0010),.0125)
        b.put(b.join(p),name=f'B.st.afl.{i}')
        if i:
            b.put(afh,(x,y,z),name=f'B.st.afh.{i}')
        # head of the frame, the same for all four: bush, dial, plunger guide
        xx,yy,zz,x,y,z=x,y,z,0,0,0;yf,yb=-.0990,-.0890;gz=-.0855;yp=G['yH'];M=FR(0,0,0);d=-yf+.0065;p=[]
        p+=k.bush(.0060,.0150,FR(x,(yf+yb)/2,z),R=.0097,fl=.0022,ft=.0018)
        p.append(k.zp(link([(x,yp,.0090),(x,yf+.0100,.0090)],.0060),gz-.0060,gz+.0060,'green',[circ(.0066,14,x,yp)],.0010));p+=k.bush(.0040,.0135,TR(x,yp,gz),R=.0065,fl=.0016,ft=.0014)
        p.append((b.ring(.0590,.0345,.0030,'brass',56,.0008),M@TR(0,0,d+.0010)));p.append((b.ring(.0572,.0363,.0016,'enamel',56,.0003),M@TR(0,0,d+.0030)))
        for a in(math.radians(-35),math.radians(215),math.radians(90)):
            p.append(k.pl(link([(0,0,.0165),(.0455*C_(a),.0455*S_(a),.0070)],.0042),-yf-.0030,-yf+.0068,'green',[circ(.0124,16)],.0008,M=M));
        q=[]
        for j in range(-15,16):
            a=pi/2+.2*j;q.append(rtick(a,.0375,.0440 if j%5==0 else .0416,.0016 if j%5==0 else .0009))
        q+=rring(.0369,.0376,pi/2-3.0,pi/2+3.0,60)
        p.append(k.quads(q,'black',M@TR(0,0,d+.00385)))
        for j,tx in((-10,'−1'),(-5,'−½'),(0,'0'),(5,'½'),(10,'1')):
            a=pi/2+.2*j;p.append(k.text(tx,.0136,'black',M@TR(.0505*C_(a),.0505*S_(a),d+.0039)@RZ(a-pi/2)))
        p.append(k.oil(TR(x,(yf+yb)/2,z+.0140),.62))
        x,y,z=xx,yy,zz
        if not i:afh=b.join(p);b.put(afh,(x,y,z),name=f'B.st.afh.{i}')
        # rear bracket: hung from the bench girder, rear bearing, rack rollers, arm of the lower spindle bearing
        p=[];y0,y1=-.1915,-.1795;zt=F.ZB10+.0005;zr=z-.0375
        o=[(x-.0300,zt),(x+.0300,zt),(x+.0170,zt-.0200),(x+.0155,z),(x+.0310,zr+.0030)]+arc(x+.0260,zr,.0075,math.radians(40),math.radians(-100),6)+[(x-.0260,zr-.0075)]+arc(x-.0260,zr,.0075,math.radians(250),math.radians(140),5)[1:]+[(x-.0155,z),(x-.0170,zt-.0200)]
        p.append(k.yp(rnd(o,0)[::-1] if False else o[::-1],y0,y1,'green',[circ(.0098,16,x,z)],.0014))
        p.append(k.box(x-.0340,x+.0340,-.2170,-.1800,zt-.0090,zt,'green',.0016))
        for s in(-1,1):p.append(k.hexb(.0042,DN(x+s*.0265,-.2050,zt-.0088),'steel',.003))
        def rollers():
            p=k.bush(.0060,.0190,FR(0,(y0+y1)/2,0),R=.0097,fl=.0022,ft=.0018);zr=-.0375
            for s in(-1,1):
                p.append(k.yc(.0030,y0-.001,-.1430,'steel',s*.0260,zr,10));p.append(k.ring(.0075,.0031,-.0055,.0055,'bronze',FR(s*.0260,yRk,zr),18,.0006));p.append(k.tu(.0030,.0050,(yRk-.0062)-y1,'brass',YB(s*.0260,y1,zr),12));p.append(k.dome(.0046,.0020,'brass',YB(s*.0260,-.1436,zr),12))
            return b.join(p)
        b.put(k.memo('rrollers',rollers),(x,0,z),name=f'B.st.rroll.{i}')
        pz=z+G['zLo']
        p.append(k.zp(link([(x,y,.0185),(x,-.2050,.0200)],.0110),pz-.0120,pz-.0010,'green',[circ(.0120,18,x,y)],.0013))
        if pz+.02<zt:
            p.append(k.xp([(-.2100,pz-.0015),(y+.0300,pz-.0015),(-.2080,min(zt-.004,pz-.0015+ (-.2080-y-.03)*.42)),(-.2000,zt-.004),(-.2000,pz-.0015)][::1],x-.0045,x+.0045,'green',bev=.0008))
            p.append(k.yp(rrect(x-.0160,pz-.0120,x+.0160,zt,.003),-.2145,-.1900,'green',bev=.0012))
        else:p.append(k.box(x-.0200,x+.0200,-.2230,-.2060,pz-.0140,pz+.0040,'green',.0015))
        # socket: two brass cups round the ruby ball
        sk=k.memo('socket',lambda:b.join([k.la([(.0096,-.0085),(.0150,-.0085),(.0165,-.0070),(.0165,.0070),(.0150,.0085),(.0075,.0085),(.0098,.0045),(.0106,0),(.0098,-.0045),(.0086,-.0068),(.0096,-.0085)],'brass',ID,24)]+[k.screw(.0018,TR(.0130*C_(TAU*j/3+.5),.0130*S_(TAU*j/3+.5),.0083)) for j in range(3)]))
        b.put(sk,(x,y,pz),name=f'B.st.socket.{i}')
        b.put(b.join(p),name=f'B.st.rbr.{i}')
# ------------------------------------------------------------------------------------------------ bus rods
def bus(b,k):
    x0,x1=-4.1750,-3.1000;N=G['brN']
    rk=b.rack(G['mR'],N,.0120,.0100,'steel')
    for i in range(8):
        z=zBus[i];s='s%d'%i
        p=[k.xc(.0070,x0,x1,'steel',yBus,z,18,.0006)]
        p+=k.collar(.0070,.0120,s,AX(-4.0300,yBus,z),R=.0112,screw=False);p.append(k.ring(.0098,.0069,0,.005,'brass',AX(x0+.002,yBus,z),16,.0005))
        if i<4:
            X=Xb[i];zr=.0060;lg=(-.0545,.0545) if i<3 else(-.0545,-.0290);z_=z
            for xc in lg:p.append(k.xc(.0112,X+xc-.0070,X+xc+.0070,s,yBus,z,18))
            def rackset():
                q=[(rk,FR(G['br0'],yRk,zr))]
                for xc in lg:
                    q.append(k.box(xc-.0062,xc+.0062,yRk-.0055,yBus-.0020,zr-.0098,zr-.0034,'brass',.0010));q.append(k.screw(.0026,FR(xc,yRk-.0054,zr-.0066),'blued',.0016));q.append(k.screw(.0020,YB(xc,yBus+.0110,0),'blued',.0012))
                return b.join(q)
            b.node(f'B.brk.{i}',k.memo(('brk',i>2),rackset))
        else:
            j=i-4;X=G['xR'][j];yA=G['yRA'][j];yf0,yf1=yA-.0122,yA-.0070
            lug=[tuple(e) for e in G['lug'][j]]
            for xc,hw in lug:p.append(k.xc(.0112,X+xc-.0055,X+xc+.0055,s,yBus,z,18))
            xl=.0280 if lug[0][0]<-.02 else .0190
            q=[];o=[(-xl,-.0070),(-.0165,-.0075),(-.0165,-.0215),(.0165,-.0215),(.0165,-.0075),(.0280,-.0070),(.0280,.0070),(.0165,.0075),(.0165,.0215),(-.0165,.0215),(-.0165,.0075),(-xl,.0070)]
            q.append(k.yp(rnd(o,[.002,.003,.005,.005,.003,.002,.002,.003,.005,.005,.003,.002],3),yf0,yf1,'brass',[slot(0,-.0085,0,.0085,.0088,8)],.0008))
            for xc,hw in lug:
                q.append(k.box(xc-hw,xc+hw,yBus+.0040,yf0+.0010,-.0060,.0060,'brass',.0008));q.append(k.screw(.0020,FR(xc,yBus-.0110,0),'blued',.0012))
            b.node(f'B.bcs.{j}',k.memo(('bcs',yA,tuple(lug)),lambda:b.join(q)))
        b.node(f'B.bus.{i}',b.join(p))
    # guide blocks
    ho=[circ(.0104,18,yBus,z) for z in zBus]
    bl=k.bush(.0070,.0340,AX(0,yBus,0),R=.0103,fl=.0020,ft=.0020)[0][0]
    for n,xa,xb_,xs in(('L',-4.1150,-4.0870,-4.1010),('R',-3.2200,-3.1900,-3.2050)):
        o=rrect(yBus-.0185,.1930,yBus+.0185,.5270,.010)
        p=[k.xp(o,xa,xb_,'green',ho,.0018)]
        q=rring(.0118,.0126,0,TAU,1)[:0]
        p.append(k.la([(0,F.ZB-.0005),(.0240,F.ZB-.0005),(.0250,F.ZB+.0030),(.0250,F.ZB+.0080),(.0160,F.ZB+.0140),(.0125,F.ZB+.0260),(.0115,.110),(.0125,.165),(.0170,.185),(.0170,.1950),(0,.1950)],'green',TR(xs,yBus,0),20));p.append(k.la([(.0110,.1640),(.0142,.1640),(.0148,.1660),(.0142,.1680),(.0110,.1680)],'brass',TR(xs,yBus,0),20))
        p.append(k.box(xs-.0120,xs+.0120,-.1830,yBus-.0175,.4560,.4840,'green',.002))
        p.append(k.la([(0,0),(.0075,0),(.0085,.0015),(.0060,.0060),(.0075,.0105),(.0050,.0150),(0,.0160)],'brass',TR(xs,yBus,.5268),16))
        for zz in(.2065,.5135):p.append(k.screw(.0035,AX(xb_-.0002,yBus-.0115,zz) if n=='L' else AX(xa,yBus-.0115,zz)@RY(pi)))
        b.put(b.join(p),name=f'B.st.bus{n}')
    Lb=k.bush(.0070,.0280+.0040,AX(0,yBus,0),R=.0103,fl=.0020,ft=.0020)[0][0];Rb=k.bush(.0070,.0350,AX(0,yBus,0),R=.0103,fl=.0020,ft=.0020)[0][0]
    for i in range(8):b.put(Lb,rot=AX(-4.1010,yBus,zBus[i]),name=f'B.st.bl.{i}');b.put(Rb,rot=AX(-3.2050,yBus,zBus[i]),name=f'B.st.br.{i}')
    p=[]
    for i in range(8):p+= [k.text('%d'%i,.0100,'gilt',FR(-4.1010,yBus-.01870,zBus[i]))]
    b.put(b.join(p),name='B.st.bustext')
# ------------------------------------------------------------------------------------------------ residual levers
def residual(b,k):
    yS=G['yS'];xR,zp,yRA,aR=G['xR'],G['zp'],G['yRA'],G['aR']
    for j in range(4):
        a=aR[j];zt=-yS[3+j];zA=-yRA[j];s='s%d'%(4+j)
        p=[]
        n=3
        def arm(sg,z0,z1,r0,r1,w0,w1):
            o=[(-w0,sg*.0085),(-w1,sg*(a-.006))]
            ol=arc(0,0,r0,math.radians(90)-math.asin(w0/r0) if sg<0 else math.radians(90)+math.asin(w0/r0),0,1)[:0]
            d0,d1=math.asin(w0/r0),math.asin(w1/r1)
            pts=arc(0,0,r0,pi/2+d0,pi/2+TAU-d0,16)+arc(0,a,r1,-pi/2+d1,3*pi/2-d1,14)
            ho=[circ(.0069,14)]
            f=[(-w0*.36,.030),(w0*.36,.030),(w1*.30,a-.030),(-w1*.30,a-.030)];ho.append(rnd(f,.0012,2))
            if sg<0:pts=[(-x,-y) for x,y in pts];ho=[[(-x,-y) for x,y in h] for h in ho]
            return k.pl(pts,z0,z1,'blued',ho,.0009)
        p.append(arm(1,zt+.0080,zt+.0155,.0125,.0090,.0070,.0055))
        p.append(arm(-1,zA-.0040,zA+.0040,.0110,.0086,.0050,.0048))
        p.append(k.zc(.0070,zA-.0055,zt+.0175,'steel',seg=16))
        # rollers
        p.append(k.zc(.0034,zt-.0062,zt+.0170,'steel',0,a,10));p.append(k.ring(.0101,.0034,zt-.0050,zt+.0052,'steel',TR(0,a,0),22,.0008));p.append(k.dome(.0056,.0022,'brass',TR(0,a,zt+.0152),12));p.append(k.zc(.0060,zt+.0052,zt+.0082,'brass',0,a,14,.0003));p.append(k.zc(.0052,-.0062+zt-.0004,zt-.0048,'brass',0,a,12,.0003))
        p.append(k.zc(.0034,zA-.0055,zA+.0124,'steel',0,-a,10));p.append(k.ring(.0086,.0034,zA+.0066,zA+.0120,'steel',TR(0,-a,0),20,.0006));p.append(k.zc(.0055,zA-.0062,zA-.0038,'brass',0,-a,12,.0004));p.append(k.zc(.0050,zA+.0040,zA+.0064,'brass',0,-a,12,.0002))
        # hubs, collars in the colour of the channel
        p.append(k.ring(.0105,.0069,zt-.0100,zt+.0080,s,ID,20));p.append(k.ring(.0095,.0069,zA+.0040,zA+.0120,s,ID,20));p.append(k.dome(.0085,.0038,'brass',TR(0,0,zt+.0172),16))
        for z in(.2442,.2697):p.append(k.ring(.0105,.0069,z,z+.0055,'brass',ID,18,.0005))
        b.node(f'B.rl.{j}',b.join(p))
    # cage: front plate hung from the back rail, rear plate on pillars
    C=[(xR[j],zp[j]) for j in range(4)]
    for nm,y0,y1 in(('F',-.2660,-.2540),('B',-.1360,-.1250)):
        o=hull([(C[3][0],C[3][1],.0200),(C[0][0],C[0][1],.0190),(C[1][0],C[1][1],.0180),(C[2][0],C[2][1],.0200),(-3.580,.8100,.0120),(-3.265,.8100,.0120)],8)
        ho=[circ(.0104,16,x,z) for x,z in C]+[slot(-3.500,.8080,-3.360,.8080,.0100,6) if nm=='F' else slot(-3.500,.8080,-3.400,.8080,.0095,6)]
        p=[k.yp(o,y0,y1,'green',ho,.0014)]
        for x,z in C:p+=k.bush(.0070,.0180,FR(x,(y0+y1)/2,z),R=.0103,fl=.0020,ft=.0018)
        if nm=='F':
            for x in(-3.560,-3.283):
                p.append(k.yp(rnd([(x-.0110,.8150),(x+.0110,.8150),(x+.0130,.9840),(x-.0130,.9840)],.004,2),y0,y1,'green',bev=.0012));p.append(k.box(x-.0200,x+.0200,-.2720,-.2480,.9750,.9855,'green',.0016))
                for s in(-1,1):p.append(k.hexb(.0038,DN(x+s*.0150,-.2600,.9752),'steel',.003))
            for x,z in((-3.578,.8100),(-3.267,.8100),(-3.470,.8180)):
                p.append(k.strut((x,-.2545,z),(x,-.1355,z),.0062,'brass',.0090));p.append(k.hexb(.0054,FR(x,-.2658,z),'steel',.0035));p.append(k.hexb(.0054,YB(x,-.1252,z),'steel',.0035))
        b.put(b.join(p),name=f'B.st.rcage{nm}')
