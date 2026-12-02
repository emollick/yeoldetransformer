# D_top.py : logit rods (organ pipes with word labels), their rails and scales, top pulleys, trigger laths, bell cranks and gate wires.
from D_util import *
def rod(b,G):
    """origin = top contact point on the rod axis. shared by the 24"""
    P=[lz(b,[(0,0),(.0042,0),(.0056,-.0008),(.0058,-.0034),(0,-.0034)],'steel',seg=20),
       lz(b,[(0,-.0030),(.0052,-.0030),(.0086,-.0046),(.0108,-.0078),(.0116,-.0115),(.0108,-.0152),(.0086,-.0184),(.0060,-.0206),(.0052,-.0228),(.0060,-.0244),(0,-.0244)],'ivory',seg=24)]
    P.append(lz(b,[(0,-.0240),(.0085,-.0240),(.0095,-.0250),(.0095,-.0262),(.0072,-.0274),(.0072,-.0290),(.0128,-.0300),(.0134,-.0310),(.0134,-.0400),(.0128,-.0410),(.0080,-.0424),(.0074,-.0450),(.0090,-.0490),(.0150,-.0545),(.0165,-.0565),(.0165,-.0575),(.0180,-.0585),(.0180,-.0600),(0,-.0600)],'brass',seg=28))
    # pipe
    P.append(lz(b,[(0,-.0660),(.0190,-.0660),(.0218,-.0680),(.0222,-.0695),(.0218,-.0712),(.0205,-.0722),(.0205,-.3780),(.0215,-.3790),(.0219,-.3805),(.0215,-.3820),(.0203,-.3830),(.0190,-.3900),(.0118,-.4480),(.0086,-.4510),(.0086,-.4530),(.0105,-.4545),(.0105,-.4660),(.0080,-.4690),(.0052,-.4760),(0,-.4785)],'brass',seg=32))
    # organ mouth: languid, bay leaf upper lip, ears
    P.append(bx(b,-.0118,.0118,-.0209,-.0150,-.3640,-.3500,'black',.0005))
    leaf=[(.0118*math.cos(pi*i/12)*(1 if i in(0,12) else .98),-.3500+.044*math.sin(pi*i/12)**.8) for i in range(13)]
    P.append(XZ(b,leaf,.0016,'gilt',y=-.0209,bevel=.0005));P.append(XZ(b,rrect(-.0118,-.3710,.0118,-.3638,.002,3),.0016,'gilt',y=-.0209,bevel=.0005))
    for s in(-1,1):P.append(YZ(b,[(-.0255,-.3700),(-.0130,-.3740),(-.0130,-.3380),(-.0200,-.3420),(-.0255,-.3500)],.0014,'brass',x=s*.0132,bevel=.0003))
    # shoes on the T rail
    X,x,w=.0165,.0117,.0053
    c=[(-X,.0190),(X,.0190),(X,.0395),(w,.0395),(w,.0335),(x,.0335),(x,.0246),(-x,.0246),(-x,.0335),(-w,.0335),(-w,.0395),(-X,.0395)]
    sh=[(b.extrude(c,.026,'bronze',bevel=.0008),Matrix())]
    for s in(-1,1):
        for dz in(-.008,.008):sh.append(cx(b,.0026,s*.0160,s*.0176,'blued',y=.0292,z=dz,seg=10,bevel=.0003))
    sh.append(lz(b,[(.0203,-.0150),(.0226,-.0150),(.0232,-.0142),(.0232,.0142),(.0226,.0150),(.0203,.0150),(.0203,-.0150)],'brass',seg=32))
    for z in(-.170,-.362):P+=shifted(sh,dz=z)
    P.append(XZ(b,[(.0160,-.0036),(.0200,-.0024),(.0262,-.0003),(.0262,.0003),(.0200,.0024),(.0160,.0036)],.0016,'blued',y=.0215,z=-.362,bevel=.0003))
    # trigger arm: clamped on the neck, carries the plunger bush
    P.append(XZ(b,taper((0,-.0355),(G.XPL,G.ZPL),.0098,.0086),.0060,'brass',y=.0068,bevel=.0008,holes=[caps((.0195,-.0288),(.0355,-.0230),.0070,6),circ(G.XPL,G.ZPL,.0060,14)]))
    P.append(ly(b,[(.0041,.0002),(.0078,.0002),(.0086,.0010),(.0086,.0030),(.0074,.0040),(.0074,.0225),(.0084,.0232),(.0084,.0252),(.0076,.0260),(.0041,.0260),(.0041,.0002)],'brass',x=G.XPL,z=G.ZPL,seg=20))
    P.append(cx(b,.0026,-.0185,-.0120,'steel',z=-.0355,seg=10));P.append((knob(b,.0050,.0050,'brass',10),xf((-.0230,0,-.0355),ZtoX)))
    # cord arm and spring barrel
    a=(0,0);c=(G.XD,G.YD-G.YR)
    P.append(XY(b,caps(a,c,.0108),.0088,'brass',z=-.4600,bevel=.0009,holes=[circ(c[0],c[1],.0046,12)]))
    P.append(lz(b,[(0,-.4975),(.0080,-.4975),(.0080,-.4596),(.0040,-.4596),(.0040,-.4556),(.0046,-.4548),(.0078,-.4548),(.0100,-.4562),(.0106,-.4575),(.0106,-.4625),(.0098,-.4640),(.0098,-.4960),(.0108,-.4968),(.0108,-.5010),(.0098,-.5020),(.0060,-.5030),(.0052,-.5080),(.0040,-.5100),(0,-.5105)],'brass',x=c[0],y=c[1],seg=24))
    for k in range(5):
        an=2*pi*k/5-.4;P.append((b.box(.0012,.0030,.0200,'black',.0004),Matrix.Translation((c[0],c[1],-.4795))@Matrix.Rotation(an,4,'Z')@Matrix.Translation((.0092,0,0))))
    P.append(lz(b,[(.0096,-.4895),(.0102,-.4895),(.0102,-.4925),(.0096,-.4925)],'steel',x=c[0],y=c[1],seg=24))
    return b.join(P)
def label(b,G,v,shared):
    w=VOC[v];sz=.0640 if len(w)>1 else .0860
    P=list(shared)
    P.append(txt(b,w,sz,'black',0,-.02815,-.1216 if w not in '.' else -.1120,0,fit=.1640,res=3,off=.0009,cond=1.45))
    c=f'c{v}'
    for s in(-1,1):P.append(bx(b,s*.0900-.0034,s*.0900+.0034,-.0281,-.0270,-.1556,-.0876,c,.0004))
    P.append(lz(b,[(.0120,-.0604),(.0182,-.0604),(.0190,-.0612),(.0190,-.0652),(.0182,-.0660),(.0120,-.0660)],c,seg=28))
    P.append(lz(b,[(.0203,-.3985+.0110),(.0214,-.3985+.0112),(.0214,-.3985+.0132),(.0203,-.3985+.0134)],c,seg=28))
    return b.join(P)
def label_shared(b,G):
    P=[]
    P.append(XZ(b,rrect(-.099,-.1640,.099,-.0792,.008,5),.0034,'brass',y=-.0239,bevel=.0010))
    P.append(XZ(b,rrect(-.0952,-.1602,.0952,-.0830,.005,4),.0030,'enamel',y=-.0264,bevel=.0007))
    P.append(tabs(b,[(-.0815,.0815,-.1562,-.1556),(-.0815,.0815,-.0876,-.0870)],-.02810,-.02785,'black'))
    for s in(-1,1):
        P.append(bx(b,s*.011-.004,s*.011+.004,-.0232,-.0150,-.152,-.089,'brass',.001))
        for dz in(-.1595,-.0837):P.append(cy(b,.0018,-.0262,-.0250,'blued',x=s*.0945,z=dz*1.0+(.0005 if dz<-.1 else -.0005),seg=8,bevel=.0003))
    return P
def plunger(b,G):
    # flat ruby face (radius RFC, chamfer CHF) at PLF, the pallet of the flap bears on it ; nothing thicker than the face may stand behind it (the lip passes there)
    e=.045-G.GAP2;f=G.PLF;R=G.RFC+G.CHF
    P=[ly(b,[(0,f+.0080),(.0036,f+.0080),(.0036,.0269),(.0033,.0272),(.0024,.0272),(.0024,.0045),(0,.0045)],'steel',seg=18),ly(b,[(0,f),(G.RFC,f),(R,f+G.CHF),(R,f+.0030),(0,f+.0030)],'ruby',seg=28,ang=20),
       ly(b,[(0,f+.0030),(R,f+.0030),(R,f+.0084),(.0032,f+.0092),(0,f+.0092)],'brass',seg=28),
       ]
    return b.join(P)
def phead(b,G):
    """sprung rear head of the plunger: its stem slides in the tube (the spring is inside) when the lath is locked"""
    e=.045-G.GAP2
    return b.join([cy(b,.0022,.0160,e-.0040,'steel',seg=14,bevel=.0002),ly(b,[(0,e-.0045),(.0052,e-.0045),(.0056,e-.0038),(.0056,e-.0012),(.0046,e),(0,e)],'brass',seg=14)])
def slug(b,G,last=False):
    """one slug of the interlock, x relative to its column (its left end stands behind the lath of that column)"""
    x0=G.XPL+G.SLO;x1=x0+G.XP-.00002 if not last else G.XPL+.0220;R=G.SLR
    P=[lx(b,[(0,x0),(R,x0),(R,x1),(0,x1)],'steel',y=G.SLY,z=G.SLZ,seg=16)]
    if last:P.append(ringx(b,.0047,.0029,x1-.0020,x1,'brass',y=G.SLY,z=G.SLZ,seg=16,bevel=.0003))
    else:P.append(ringx(b,.0041,.0029,x0+.100,x0+.114,'brass',y=G.SLY,z=G.SLZ,seg=16,bevel=.0004))
    return b.join(P)
def slug_ends(b,G):
    """fixed stud left of the first lath ; spring stop right of the last one (absolute x)"""
    P=[];R=G.SLR;x=G.X0+G.XPL;xj=x+G.SLO-.00002
    P.append(lx(b,[(0,x-.0190),(R-.0003,x-.0190),(R,x-.0187),(R,xj),(0,xj)],'steel',y=G.SLY,z=G.SLZ,seg=16))
    for a,d in((-.0187,-.0156),(-.0094,-.0070)):P.append(ringx(b,.0044,.0029,x+a,x+d,'blued',y=G.SLY,z=G.SLZ,seg=14,bevel=.0004))
    x=G.X0+G.XP*(G.NV-1)+G.XPL
    P.append(bx(b,x+.0140,x+.0426,-.0440,-.0358,4.2403,4.2437,'brass',.0006));P.append(bx(b,x+.0400,x+.0426,G.SLY-.0052,G.SLY+.0052,G.SLZ-.0055,4.2420,'brass',.0006))
    P.append(cx(b,.0016,x+.0220+G.SLS+.00002,x+.0412,'steel',y=G.SLY,z=G.SLZ,seg=12,bevel=.0002));P.append(cx(b,.0034,x+.0424,x+.0440,'blued',y=G.SLY,z=G.SLZ,seg=12,bevel=.0004))
    return b.join(P)
def trail(b,G):
    """T rail of one rod with its posts, scale, lath guides and bell crank bracket; x relative to the column"""
    P=[];z0,z1=3.315,4.318
    c=[(-.011,-.080),(.011,-.080),(.011,-.072),(.004,-.072),(.004,-.0585),(-.004,-.0585),(-.004,-.072),(-.011,-.072)]
    P.append((b.extrude(c,z1-z0,'dark',bevel=.0007,z0=z0),Matrix()))
    for z in(z0,z1):P.append(bx(b,-.0125,.0125,-.0815,-.0575,z-.0030,z+.0030,'brass',.0012))
    po=[ly(b,[(0,-.0600),(.0064,-.0600),(.0070,-.0592),(.0070,-.0540),(.0052,-.0520),(.0044,-.0490),(.0044,-.0040),(.0054,.0020),(.0078,.0046),(.0090,.0056),(.0090,.0112),(0,.0112)],'brass',seg=20)]
    for z in(3.33,3.60,3.87):P+=shifted(po,dz=z)
    P.append(ly(b,[(0,-.0600),(.0064,-.0600),(.0070,-.0592),(.0070,-.0540),(.0052,-.0520),(.0044,-.0490),(.0044,.0340),(.0078,.0400),(.0090,.0410),(.0090,.0462),(0,.0462)],'brass',z=3.98,seg=20))
    # raking stay from the girder top to the head of the rail
    o=[(-.0580,4.312),(-.0400,4.312),(-.0330,4.300)]+[(-.0330+.083*(i/8)**1.5,4.300-.222*(i/8)**.72) for i in range(1,9)]+[(.0600,4.072),(.0800,4.052),(.0800,4.0424),(.0420,4.0424),(.0420,4.058)]+[(.0420-.082*(i/8)**.75,4.058+.190*(i/8)**1.35) for i in range(1,9)]+[(-.0480,4.262),(-.0580,4.250)]
    P.append(YZ(b,o,.0070,'green',bevel=.0012))
    P.append(bx(b,-.014,.014,.0430,.0820,4.0422,4.0500,'green',.0015))
    for s in(-1,1):P.append(hexz(b,.0040,4.0498,.0036,'blued',s*.0092,.0625))
    # scale of the rod: one unit of logit is 80 mm
    xs=.0298
    P.append(bx(b,xs-.0078,xs+.0078,-.0802,-.0762,3.385,4.092,'brass',.0008))
    z00=G.ZROD-.362;tk=[]
    for k in range(-22,23):
        z=z00+.016*k;w=.0066 if k%5==0 else .0036;h=.0007 if k%5==0 else .00045
        if 3.393<z<4.084:tk.append((xs-.0072,xs-.0072+w,z-h,z+h))
    P.append(tabs(b,tk,-.08032,-.0801,'black'))
    for k in range(-4,5):P.append(txt(b,('−' if k<0 else '')+str(abs(k)),.0082,'black',xs+.0036,-.0803,z00+.08*k+.0060*0,.0003))
    # arms behind the rail for the scale and the lath
    arm=XZ(b,taper((0,0),(G.XPL,0),.0085,.0068),.0064,'brass',y=-.0388,bevel=.0009,holes=[circ(G.XPL,0,.0036,12)])
    gb=[ly(b,[(.0022,-.0432),(.0050,-.0432),(.0058,-.0424),(.0058,-.0350),(.0050,-.0340),(.0022,-.0340),(.0022,-.0432)],'bronze',x=G.XPL,seg=16)]
    sp=[ly(b,[(0,-.0762),(.0030,-.0762),(.0030,-.0440),(.0050,-.0420),(0,-.0420)],'brass',x=xs,seg=12)]
    P+=shifted([arm]+gb+sp,dz=3.87);P+=shifted([arm]+sp,dz=3.60)
    # upper guide: on an arm from the stay
    P+=shifted([arm]+gb,dz=4.25)
    # two eyes of the interlock slugs on a bridge under that arm
    P.append(bx(b,G.XPL-.0155,G.XPL+.0155,-.0440,-.0358,4.2402,4.2436,'brass',.0006))
    for s in(-1,1):P.append(ringx(b,.0058,G.SLR+.0003,G.XPL+s*.0125-.0030,G.XPL+s*.0125+.0030,'bronze',y=G.SLY,z=G.SLZ,seg=18,bevel=.0004))
    # bell crank bearing: two cheeks on an arm from the head of the rail
    xb=G.XPL;yb,zb=G.BCY,G.BCZ
    P.append(XZ(b,[(-.006,4.262),(.006,4.262),(.0320,4.318),(.0640,4.328),(.0660,4.336),(.0640,4.342),(.0250,4.334),(-.006,4.300)],.0070,'green',y=-.0385,bevel=.0010))
    for s in(-1,1):
        P.append(YZ(b,taper((yb,zb),(yb-.0005,4.336),.0078,.0062),.0034,'green',x=xb+s*.0112,bevel=.0006))
        P.append(ringx(b,.0052,.0022,xb+s*.0112-.0026,xb+s*.0112+.0026,'ruby',y=yb,z=zb,seg=16,bevel=.0004))
    P.append(cx(b,.0024,xb-.0150,xb+.0150,'steel',y=yb,z=zb,seg=12));
    for s in(-1,1):P.append(lx(b,[(0,s*.0142),(.0040,s*.0142),(.0040,s*.0160),(.0022,s*.0172),(0,s*.0172)] if s>0 else [(0,-.0172),(.0022,-.0172),(.0040,-.0160),(.0040,-.0142),(0,-.0142)],'blued',x=xb,y=yb,z=zb,seg=12))
    P.append((b.tube([(xb+.0030+.0045*k/40,yb+.0057*math.cos(k*.7),zb+.0057*math.sin(k*.7)) for k in range(41)],.0005,'steel',5),Matrix()))
    return b.join(P)
def lath(b,G):
    """node (xv+.05, back face, 0): pushed back by whichever plunger is in front of it"""
    P=[bx(b,-.0050,.0050,-.0040,0,3.705,4.432,'blued',.0007)]
    for z in(3.705,4.432):P.append(bx(b,-.0058,.0058,-.0046,.0006,z-.0030,z+.0030,'brass',.0008))
    # wedge of the interlock: straight left flank, right flank of slope SLT ; its tip stands before the joint of two slugs
    yt=G.SLY-G.SLR-G.YLA-.00002;P.append(XY(b,[(G.SLO+.00003,-.0012),(G.SLO+G.SLT*(yt+.0012),-.0012),(G.SLO+.00003,yt-.00003/G.SLT)],.0024,'steel',z=G.SLZ))
    for z in(3.87,4.25):
        P.append(cy(b,.0020,-.0010,.0250,'steel',z=z,seg=10,bevel=.0003))
        P.append(ly(b,[(0,.0225),(.0038,.0225),(.0042,.0232),(.0042,.0252),(.0030,.0262),(0,.0262)],'brass',z=z,seg=12))
        P.append(ringy(b,.0046,.0019,.0000,.0016,'brass',z=z,seg=12,bevel=.0003))
    return b.join(P)
def crank(b,G):
    A,B_=G.BCA,G.BCO
    P=[YZ(b,taper((0,0),(-B_,A),.0046,.0034),.0036,'blued',bevel=.0005,holes=[circ(0,0,.0030,10)]),YZ(b,taper((0,0),(G.BCB,0),.0046,.0032),.0036,'blued',bevel=.0005,holes=[circ(0,0,.0030,10),circ(G.BCB,0,.0014,10)]),
       ringx(b,.0046,.0026,-.0078,.0078,'brass',seg=16,bevel=.0005)]
    P+=[cx(b,.0060,-.0026,.0026,'brass',y=-B_,z=A,seg=18,bevel=.0004) if 0 else (b.ring(.0060,.0015,.0030,'steel',18,.0003),xf((0,-B_,A),ZtoX))]
    P.append(cx(b,.0016,-.0034,.0034,'blued',y=-B_,z=A,seg=10,bevel=.0003))
    P.append(cx(b,.0014,-.0046,.0046,'steel',y=G.BCB,seg=10,bevel=.0003))
    for s in(-1,1):P.append(cx(b,.0026,s*.0046-.0008,s*.0046+.0008,'blued',y=G.BCB,seg=10,bevel=.0003))
    return b.join(P)
def gwire(b,G):
    L=4.66-G.BCZ
    P=[cz(b,.0016,.016,L-.004,'steel',seg=8,bevel=.0003)]
    # clevis over the crank arm (slotted eye), turnbuckle, eye for station E
    for s in(-1,1):P.append(YZ(b,[(-.0030,.0150),(-.0036,-.0030),(-.0022,-.0052),(.0022,-.0052),(.0036,-.0030),(.0030,.0150)],.0010,'brass',x=s*.0030,bevel=.0002,holes=[caps((-.0016,0),(.0003,0),.0031,6)]))
    P.append(bx(b,-.0036,.0036,-.0030,.0030,.0120,.0175,'brass',.0006))
    P.append((b.extrude(circ(0,0,.0036,6),.018,'brass',bevel=.0005,z0=.060),Matrix()));
    for z in(.057,.0785):P.append((b.extrude(circ(0,0,.0030,6),.0026,'steel',bevel=.0003,z0=z),Matrix()))
    P.append((b.tube([(.0034*math.sin(2*pi*i/12),0,L-.0034*math.cos(2*pi*i/12)*1.0) for i in range(12)],.0009,'steel',5,True),Matrix()))
    return b.join(P)
def top_pulley(b,G):
    P=sheave(b,G.RTP,G.RC,.0100,'gilt',G.RTP+.0052,.0042,0,.0095,seg=44)
    P=[];hw=.0050;R=G.RTP+.0052;rg=G.RTP-G.RC;ri=.0290;c=G.RC
    P.append(ly(b,[(ri,-hw*.72),(R-.0016,-hw),(R-.0003,-hw*.92),(R,-hw*.75),(rg+c*.3,-c*.80),(rg,-c*.3),(rg,c*.3),(rg+c*.3,c*.80),(R,hw*.75),(R-.0003,hw*.92),(R-.0016,hw),(ri,hw*.72),(ri,-hw*.72)],'gilt',seg=44))
    n=6;hol=[circ(0,0,.0042,12)]
    for k in range(n):
        a0,a1=2*pi*k/n+.0,2*pi*(k+1)/n;r0,r1=.0115,.0285;d0,d1=math.asin(.0030/r0),math.asin(.0022/r1)
        hol.append([(r1*math.cos(a0+d1+(a1-a0-2*d1)*i/7),r1*math.sin(a0+d1+(a1-a0-2*d1)*i/7)) for i in range(8)]+[(r0*math.cos(a1-d0-(a1-a0-2*d0)*i/4),r0*math.sin(a1-d0-(a1-a0-2*d0)*i/4)) for i in range(5)])
    P.append(XZ(b,circ(0,0,.0296,40),.0036,'gilt',holes=hol,bevel=.0004))
    P.append(ringy(b,.0098,.0042,-.0064,.0064,'brass',seg=22,bevel=.0006))
    P.append((b.cyl(.0016,.0008,'ruby',8,.0002),xf((.0315,-.0039,0),ZtoY)))
    return b.join(P)
def gallows(b,G):
    """bracket of the top pulley, in the pulley's own frame (local y = axis), origin = pulley centre"""
    P=[]
    s1=(.052+.051)/math.cos(G.TPA)
    z0=-(G.ZTP-4.0424)
    o=[(.0125,-.0085),(.0125,.0085),(.0260,.0120),(.0500,.0125),(s1+.030,.0100),(s1+.052,.0040),(s1+.056,z0+.0070),(s1+.056,z0),(s1-.004,z0),(s1-.010,z0+.0020),(.0300,-.0100)]
    P.append((b.extrude(o,.0085,'green',bevel=.0012,holes=[caps((.040,.0005),(s1-.012,.0005),.0080,6)]),xf((0,0,0),RYZ)))
    P.append(bx(b,-.015,.015,s1-.004,s1+.056,z0-.0002,z0+.0062,'green',.0014))
    for s in(-1,1):
        for q in(.004,.046):P.append(hexz(b,.0038,z0+.0060,.0036,'blued',s*.0102,s1+q))
    P.append(ly(b,[(0,.0085),(.0088,.0085),(.0100,.0097),(.0100,.0250),(.0088,.0262),(0,.0262)],'green',seg=22));P.append(ringy(b,.0085,.0042,.0074,.0090,'bronze',seg=20,bevel=.0004))
    P.append(cy(b,.0040,-.0105,.0300,'steel',seg=14));P.append(ly(b,[(0,-.0150),(.0030,-.0146),(.0055,-.0130),(.0066,-.0108),(.0068,-.0070),(0,-.0070)],'blued',seg=18))
    P.append(ly(b,[(0,.0285),(.0062,.0285),(.0062,.0330),(.0040,.0345),(0,.0345)],'blued',seg=12))
    # oil cup
    P.append(lz(b,[(0,.0085),(.0030,.0095),(.0026,.0125),(.0048,.0140),(.0052,.0185),(.0046,.0198),(0,.0200)],'brass',y=.0175,seg=14))
    return b.join(P)
def build_top(b,G):
    XV=lambda v:G.X0+G.XP*v
    rd,pl,ph,sl,sz,tr,la,cr,gw,tp,gal=rod(b,G),plunger(b,G),phead(b,G),slug(b,G),slug(b,G,True),trail(b,G),lath(b,G),crank(b,G),gwire(b,G),top_pulley(b,G),gallows(b,G);ls=label_shared(b,G)
    for v in range(G.NV):
        x=XV(v)
        b.node(f'D.rod.{v}',rd);b.node(f'D.lab.{v}',label(b,G,v,ls));b.node(f'D.plg.{v}',pl);b.node(f'D.plh.{v}',ph);b.node(f'D.slg.{v}',sl if v<G.NV-1 else sz);b.node(f'D.lath.{v}',la);b.node(f'D.bcr.{v}',cr);b.node(f'D.gw.{v}',gw);b.node(f'D.tp.{v}',tp)
        if v==0:b.put(slug_ends(b,G),name='D.ilk')
        b.put(tr,(x,0,0),name=f'D.trl.{v}');b.put(gal,(x+G.TPX,G.TPY,G.ZTP),(0,0,G.TPA),name=f'D.gal.{v}')
