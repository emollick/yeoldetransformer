# D_bail.py : the bail (reads the tallest rod), its exact parallel guidance, lifting carrier, cross shaft, lost motion spring barrel, and the trip that works the trigger flap.
from D_util import *
def gearY(b,mod,T,w,m,bore,y,x=0,z=0,**k):return (b.gear(mod,T,w,m,bore,**k),xf((x,y,z),RXZ))
def gearX(b,mod,T,w,m,bore,x,y=0,z=0,**k):return (b.gear(mod,T,w,m,bore,**k),xf((x,y,z),RYZ))
def rackZ(b,mod,w,h,m,x,y,z_gap,z0,z1,face):
    """vertical rack between z0 and z1 with a GAP centred at z_gap; face '+y' '-y' '+x': direction of the teeth. pitch line through (x,y); body h deep behind"""
    p=pi*mod;k0=math.ceil((z0-z_gap)/p);k1=math.floor((z1-z_gap)/p)
    T=k1-k0;zt=z_gap+(k0+.5)*p          # tooth 0 centre
    me=b.rack(mod,T,w,h,m)              # along +x, teeth +y, width along z
    if face=='+x':M=Matrix(((0,1,0,x),(0,0,1,y),(1,0,0,zt),(0,0,0,1)))
    if face=='+y':M=Matrix(((0,0,-1,x),(0,1,0,y),(1,0,0,zt),(0,0,0,1)))
    if face=='-y':M=Matrix(((0,0,1,x),(0,-1,0,y),(1,0,0,zt),(0,0,0,1)))
    return (me,M),zt-.5*p,zt+(T-.5)*p
XVf=lambda G,v:G.X0+G.XP*v
def bail_mesh(b,G):
    P=[];x0,x1=-.258,5.288;y0,y1=-.1180,-.0920;yc=-.105
    P.append(bx(b,x0+.006,x1-.006,y0+.0015,y1-.0015,0,.0042,'ivory',.0010));P.append(bx(b,x0,x1,y0,y1,.0040,.0160,'brass',.0016))
    P.append(bx(b,x0,x1,-.1075,-.1025,.0155,.0240,'brass',.0008))
    # truss : Warren girder with brass nodes
    zt=.0760;n=48;L=x1-.034-(x0+.034);p=L/n;xs=[x0+.034+p*k for k in range(n+1)];pts=[(x,yc,.0200 if k%2==0 else zt) for k,x in enumerate(xs)]
    P.append(cx(b,.0052,x0,x1,'green',y=yc,z=zt,seg=12));
    for s in(-1,1):P.append(cx(b,.0014,x0+.02,x1-.02,'brass',y=yc+s*.0052,z=zt,seg=6,bevel=0))
    for k in range(n):
        a,c=pts[k],pts[k+1];P.append((b.tube([a,c],.0030,'green',6),Matrix()))
    nl=ly(b,[(0,-.0060),(.0050,-.0060),(.0066,-.0045),(.0066,.0045),(.0050,.0060),(0,.0060)],'brass',seg=10)[0]
    for k,q in enumerate(pts):P.append((nl,xf((q[0],yc,q[2]+(.0008 if k%2==0 else 0)),ZtoY)))
    # flap hinge knuckles on the front of the blade
    kn=[ringx(b,.0054,.0030,-.0040,.0040,'brass',y=G.YFH,z=G.ZFH,seg=14,bevel=0),bx(b,-.0032,.0032,-.1250,y0+.002,.0100,.0160,'brass',.0008)]
    for x in knx(G):P+=shifted(kn,dx=x)
    # sleeves on the two columns, arms and racks of the parallel motion
    for x in(G.XKL,G.XKR):
        s=1 if x>0 else -1
        P.append(lz(b,[(.0163,-.110),(.0262,-.110),(.0280,-.108),(.0280,-.100),(.0250,-.0975),(.0250,-.040),(.0270,-.036),(.0280,-.030),(.0280,.026),(.0262,.030),(.0262,.035),(.0163,.035),(.0163,-.110)],'green',x=x,y=yc,seg=32))
        for z0,z1 in((-.1100,-.1076),(.0343,.0367)):P.append(ringz(b,.0235,.0163,z0,z1,'bronze',x=x,y=yc,seg=28,bevel=.0004))
        P.append(ringz(b,.0254,.0240,-.074,-.066,'brass',x=x,y=yc,seg=32,bevel=.0004))
        P.append(lz(b,[(0,0),(.0045,0),(.0045,.004),(.0030,.006),(.0030,.010),(.0058,.0125),(.0062,.0185),(.0052,.0205),(0,.0210)],'brass',x=x-s*.019,y=yc-.0,z=.0345,seg=14) if 0 else XY(b,taper((x,yc),(x-s*.0560,yc),.0274,.0135),.0110,'green',z=.0096,bevel=.0015,holes=[circ(x,yc,.0163,24)]))
        # arm to the rack
        P.append(YZ(b,[(yc+.018,-.0240),(yc+.018,.0240),(.0500,.0150),(.0690,.0150),(.0690,-.0400),(.0600,-.0320),(.0500,-.0170)],.0110,'green',x=x,bevel=.0015,holes=[caps((-.068,0),(.036,-.001),.0150,6)]))
        rk,za,zb_=rackZ(b,.003,.0130,.0155,'steel',x,G.YLS-G.RLS,G.ZLS-G.ZROD,-.862,.0160,'+y');P.append(rk)
        P.append(bx(b,x-.0078,x+.0078,.0664,.0700,za+.002,za+.016,'brass',.001))
        for z in(-.028,.006):
            for s2 in(-1,1):P.append(cy(b,.0024,.0640,.0668,'blued',x=x+s2*.0030,z=z,seg=8,bevel=.0003))
    # spring barrel bracket on the right hand sleeve (arbor carries the fixed inner end of the spring)
    for s in(-1,1):P.append(YZ(b,taper((-.1350,G.BRZ),(G.BRY,G.BRZ),.0125,.0080),.0034,'green',x=G.BRX+s*.0125,bevel=.0008))
    P.append(bx(b,5.3180,5.3495,-.1345,-.1245,G.BRZ-.0115,G.BRZ+.0115,'green',.0018))
    P.append(cx(b,.0034,G.BRX-.0170,G.BRX+.0170,'steel',y=G.BRY,z=G.BRZ,seg=14))
    for s in(-1,1):P.append(cx(b,.0055,G.BRX+s*.0155-.0012,G.BRX+s*.0155+.0012,'blued',y=G.BRY,z=G.BRZ,seg=14,bevel=.0005))
    return b.join(P)
def knx(G):return [XVf(G,v)-.06 for v in range(G.NV)]+[5.1780]
def flap_mesh(b,G):
    P=[];K=knx(G);P.append(cx(b,.0027,-.1150,5.2040,'steel',seg=10))
    # one cranked pallet per rod: gilt leg, hardened lip whose round nose (radius RN, NR from the hinge) bears on the flat face of the plunger
    yn,zn=-G.NR*math.sin(G.NA),-G.NR*math.cos(G.NA);r=G.RN
    leg=[(0,-.0040),(-.0118,-.0268),(-.0122,-.0306),(-.0150,-.0306),(-.0150,-.0275),(-.0036,-.0040)]
    lip=[(-.0140,-.0282),(-.0122,-.0282),(yn,zn+r)]+[(yn+r*math.sin(pi*i/10),zn+r*math.cos(pi*i/10)) for i in range(1,10)]+[(yn,zn-r),(-.0140,zn-r)]
    for k in range(G.NV):
        xa,xc=K[k]+.0052,K[k+1]-.0052
        xt=XVf(G,k)+G.XPL
        P.append(XZ(b,rect(xa,-.0058,xc,.0058),.0030,'gilt',y=-.0015,bevel=.0004))
        P.append(YZ(b,leg,.0140,'gilt',x=xt,bevel=.0004));P.append(YZ(b,lip,.0172,'steel',x=xt))
    # arm outside the last knuckle with the overhung roller the trip bar works on
    P.append(XZ(b,[(5.1836,-.0058),(5.1890,-.0100),(5.1905,-.0320),(5.1945,-.0350),(5.2005,-.0350),(5.2040,-.0320),(5.2040,.0058),(5.1836,.0058)],.0050,'gilt',y=-.0004,bevel=.0005))
    P.append(cx(b,.0022,5.2030,5.2285,'steel',y=0,z=-G.FLR,seg=10));P.append((b.ring(.00594,.0023,.0110,'steel',20,.0005),xf((G.TBX,0,-G.FLR),ZtoX)));P.append(cx(b,.0040,5.2262,5.2280,'blued',y=0,z=-G.FLR,seg=12,bevel=.0004));P.append(cx(b,.0040,5.2036,5.2125,'brass',y=0,z=-G.FLR,seg=12,bevel=.0004))
    return b.join(P)
def barrel(b,G):
    """axis x, tape drum with visible clock spring"""
    r=G.BRR-.0019
    P=[lx(b,[(.0037,-.0085),(r+.0035,-.0085),(r+.0035,-.0068),(r,-.0060),(r,.0060),(r+.0035,.0068),(r+.0035,.0085),(r-.0030,.0085),(r-.0030,-.0062),(.0037,-.0062),(.0037,-.0085)],'brass',seg=40)]
    P.append((b.spiral(.0052,.0178,6,.0006,'blued'),xf((.0030,0,0),ZtoX)))
    P.append(ringx(b,.0060,.0037,-.0062,.0080,'brass',seg=16))
    P.append(cx(b,.0016,.0055,.0090,'steel',y=.0178,seg=8))
    return b.join(P)
def carrier(b,G):
    """absolute coordinates at cam = 0"""
    P=[];x,y=G.XKR,-.105;pz=G.PADZ
    P.append(lz(b,[(.0163,-.104),(.0262,-.104),(.0280,-.102),(.0280,-.094),(.0245,-.091),(.0245,-.034),(.0265,-.030),(.0280,-.024),(.0280,-.0075),(.0163,-.0075),(.0163,-.104)],'brass',x=x,y=y,z=pz,seg=32))
    P.append(ringz(b,.0272,.0163,pz-.0078,pz-.0001,'walnut',x=x,y=y,seg=32,bevel=.0012))
    for z in(-.1040,):P.append(ringz(b,.0235,.0163,pz+z-.0022,pz+z,'bronze',x=x,y=y,seg=28,bevel=.0004))
    rp=G.XX-G.RX2P;rk,za,zb_=rackZ(b,.003,.0160,.0200,'steel',rp,y,G.ZX,pz-.830,pz-.010,'+x');P.append(rk)
    P.append(bx(b,x+.0200,rp-.0185,y-.0085,y+.0085,pz-.094,pz-.018,'brass',.0015))
    for z in(-.084,-.056,-.028):P.append(cy(b,.0034,y-.0098,y-.0082,'blued',x=x+.0320,z=pz+z,seg=10,bevel=.0004))
    # plug rod with two sprung tappets, held top and bottom
    hx,hy=G.HX,G.TRY-G.HRN
    P.append(cz(b,.0048,pz-.834,pz+.072,'steel',x=hx,y=hy,seg=16))
    xs=5.3075
    P.append(YZ(b,[(y-.0240,pz-.050),(y-.0240,pz-.022),(hy+.0160,pz-.020),(hy+.0120,pz-.010),(hy+.0110,pz+.066),(hy-.0090,pz+.066),(hy-.0090,pz-.036),(hy+.0020,pz-.048)],.0090,'brass',x=xs,bevel=.0012))
    P.append(XY(b,taper((xs,hy+.001),(hx,hy),.0090,.0098),.0110,'brass',z=pz+.0600,bevel=.0010))
    P.append(XY(b,taper((rp-.0165,y),(hx,hy),.0078,.0090),.0110,'brass',z=pz-.8200,bevel=.0010));P.append(bx(b,rp-.0215,rp-.0040,y-.0090,y+.0090,pz-.8290,pz-.8110,'brass',.0012))
    P.append(ringz(b,.0105,.0047,pz+G.T1N+.0515,pz+G.T1N+.0545,'brass',x=hx,y=hy,seg=20));P.append(ringz(b,.0105,.0047,pz+G.T2N-.2052,pz+G.T2N-.2022,'brass',x=hx,y=hy,seg=20))
    # shoulders the tappets rest on
    P.append(ringz(b,.0058,.0046,pz+G.T1N-.0028,pz+G.T1N-.0002,'blued',x=hx,y=hy,seg=16,bevel=.0004));P.append(ringz(b,.0058,.0046,pz+G.T2N+.0002,pz+G.T2N+.0028,'blued',x=hx,y=hy,seg=16,bevel=.0004))
    for z in(pz+.0760,pz-.8380):P.append((b.sphere(.0068,'brass',14),xf((hx,hy,z))))
    # tape anchor
    tx,ty=G.BRX,G.BRY-G.BRR
    P.append(XY(b,taper((tx-.0070,y-.0270),(tx,ty+.0010),.0088,.0072),.0100,'brass',z=pz-.0330,bevel=.0010));P.append(cx(b,.0030,tx-.0085,tx+.0085,'blued',y=ty,z=pz-.0330,seg=12,bevel=.0004))
    return b.join(P)
def tappet(b,up):
    """disc with a leather face, origin on the working face ; up: body above (T1 pushes the horn down) else below"""
    s=1 if up else -1
    p=[(.0050,0),(.0116,0),(.0124,.0010),(.0124,.0042),(.0116,.0052),(.0086,.0058),(.0086,.0100),(.0050,.0100),(.0050,0)]
    return b.join([lz(b,[(r,s*z) for r,z in p],'bronze',seg=26),lz(b,[(.0125,s*.0018),(.0130,s*.0022),(.0130,s*.0034),(.0125,s*.0038)],'brass',seg=26)])
def trip_lower(b,G):
    """trip shaft, node at (TBX,TRY,TRZ): crank down, dash arm and forked horn forward"""
    P=[];hx=G.HX-G.TBX
    P.append(cx(b,.0060,-.0220,.0580,'steel',seg=18))
    o=taper((0,0),(0,-G.TRC),.0115,.0070)
    P.append(YZ(b,o,.0050,'blued',x=.0090,bevel=.0007,holes=[circ(0,-G.TRC,.0026,12)]));P.append(YZ(b,taper((0,0),(-.0405,0),.0115,.0056),.0050,'blued',x=.0090+.0002,bevel=.0007,holes=[caps((-.0385,0),(-.0418,0),.0054,6)]))
    P.append(ringx(b,.0105,.0059,.0055,.0180,'brass',seg=22));P.append(cx(b,.0024,-.0055,.0125,'steel',y=0,z=-G.TRC,seg=12,bevel=.0004));P.append(cx(b,.0046,.0115,.0135,'blued',y=0,z=-G.TRC,seg=12,bevel=.0004))
    # horn: hub, arm, fork round the plug rod, two rollers
    P.append(ringx(b,.0110,.0059,.0395,.0560,'brass',seg=22))
    P.append(YZ(b,taper((0,0),(-.0300,0),.0105,.0075),.0060,'blued',x=.0440,bevel=.0007))
    xa=hx
    P.append(XY(b,[(.0410,-.0235),(xa+.0150,-.0235),(xa+.0150,-.0560),(xa+.0102,-.0560),(xa+.0102,-.0330),(xa-.0102,-.0330),(xa-.0102,-.0560),(xa-.0150,-.0560),(xa-.0150,-.0300),(.0410,-.0300)],.0062,'blued',bevel=.0008))
    for s in(-1,1):
        P.append((b.ring(.00496,.0018,.0034,'steel',16,.0004),xf((xa+s*.0080,-G.HRN,0),ZtoX)));P.append(cx(b,.0017,xa+s*.0060-.0024*(1 if s>0 else 1),xa+s*.0100,'steel',y=-G.HRN,seg=10,bevel=.0003) if 0 else cx(b,.0017,min(xa+s*.0062,xa+s*.0158),max(xa+s*.0062,xa+s*.0158),'steel',y=-G.HRN,seg=10,bevel=.0003))
        P.append(cx(b,.0032,min(xa+s*.0150,xa+s*.0164),max(xa+s*.0150,xa+s*.0164),'brass',y=-G.HRN,seg=12,bevel=.0004))
    return b.join(P)
def trip_upper(b,G):
    P=[cx(b,.0052,-.0010,.0300,'steel',seg=16),YZ(b,taper((0,0),(0,-G.TRC),.0105,.0070),.0050,'blued',x=.0090,bevel=.0007,holes=[circ(0,-G.TRC,.0026,12)]),ringx(b,.0096,.0051,.0055,.0150,'brass',seg=20),
       cx(b,.0024,-.0055,.0125,'steel',z=-G.TRC,seg=12,bevel=.0004),cx(b,.0046,.0115,.0135,'blued',z=-G.TRC,seg=12,bevel=.0004)]
    return b.join(P)
def trip_bar(b,G):
    """node (TBX,ty,tz): pins at local z TRZ and TUZ; back face is the pressing face (centre +.003)"""
    P=[bx(b,-.0060,.0050,-.0030,.0030,G.TRZ+.072,G.TUZ-.006,'steel',.0008),
       YZ(b,[(-.0075,-.0030),(-.0208,.0110),(-.0208,.0485),(-.0034,.0700),(-.0034,.0830),(.0032,.0830),(.0032,.0660),(-.0144,.0455),(-.0144,.0150),(.0055,.0040),(.0065,-.0020),(.0030,-.0065),(-.0035,-.0065)],.0110,'brass',x=-.0005,z=G.TRZ,bevel=.0008,holes=[circ(0,0,.0027,14)])]
    for z in(G.TRZ,G.TUZ):
        P.append((b.extrude(circ(0,0,.0082,20),.0110,'brass',[circ(0,0,.0027,14)],.0008),xf((-.0005,0,z),RYZ)));P.append(cx(b,.0044,-.0080,-.0062,'blued',z=z,seg=12,bevel=.0004))
    for z in(G.TUZ-.060,):P.append(bx(b,-.0078,.0078,-.0044,.0020,z-.006,z+.006,'brass',.0010))
    return b.join(P)
def dash_rod(b,G):
    """dashpot piston rod, pin at origin"""
    P=[cz(b,.0022,-.100,-.0090,'steel',x=.0092,seg=10),lz(b,[(0,-.0960),(.0098,-.0960),(.0098,-.1030),(0,-.1030)],'bronze',x=.0092,seg=20),cx(b,.0024,.0030,.0150,'steel',seg=10)]
    for s in(-1,1):P.append(YZ(b,[(-.0040,-.0100),(.0040,-.0100),(.0046,0),(.0032,.0034),(0,.0046),(-.0032,.0034),(-.0046,0)],.0016,'brass',x=.0092+s*.0036,bevel=.0003))
    P.append(bx(b,.0046,.0138,-.0042,.0042,-.0135,-.0080,'brass',.0008))
    return b.join(P)
def level_shaft(b,G):
    P=[cx(b,.0100,-.303,5.333,'steel',seg=20)]
    for x in(G.XKL,G.XKR):
        P.append(gearX(b,.003,20,.0140,'bronze',.0098,x));s=1 if x>0 else -1
        P.append(ringx(b,.0190,.0099,x+s*.0075 if s>0 else x-.0150,x+.0150 if s>0 else x-.0075,'brass',seg=24));P.append(cx(b,.0026,x+s*.0112-.0020,x+s*.0112+.0020,'blued',y=.0185,seg=8,bevel=.0003))
    xs=[(x-.0380,x-.0255) for x in G.XF[1:]]+[(G.XF[0]+.0260,G.XF[0]+.0385)]
    for a,c in xs:P.append(ringx(b,.0165,.0099,a,c,'brass',seg=24))
    return b.join(P)
def cross_shaft(b,G):
    """node (XX,0,ZX), axis y"""
    P=[cy(b,.0110,-.1250,.7400,'steel',seg=20)]
    P.append(gearY(b,.003,80,.0150,'brass',.0105,-.105,spokes=6,hub=.026,rim=2.6));P.append(ly(b,[(.0108,-.1180),(.0210,-.1180),(.0230,-.1160),(.0230,-.0940),(.0200,-.0900),(.0150,-.0880),(.0108,-.0880)],'brass',seg=28))
    P.append(gearY(b,.003,16,.0160,'steel',.0105,G.YP));P.append(ly(b,[(.0108,.7080),(.0175,.7080),(.0185,.7090),(.0185,.7230),(.0175,.7240),(.0108,.7240)],'brass',seg=24))
    P.append(ly(b,[(0,-.1345),(.0060,-.1335),(.0100,-.1305),(.0125,-.1255),(.0130,-.1180),(0,-.1180)],'blued',seg=20))
    return b.join(P)
def push_rack(b,G):
    """clamped on F's pushrod (5.45,.70): absolute coordinates at cam=0"""
    P=[];rp=G.XX-G.RX1P
    rk,za,zb_=rackZ(b,.003,.0160,.0040,'steel',rp,G.YP,G.ZX,G.ZX-.125,G.ZX+.125,'+x');P.append((b.rack(.003,round((zb_-za)/(pi*.003)),.0160,.0058,'steel'),rk[1]))
    for z in(za+.012,zb_-.012):
        c=[(-.0150,-.0115),(.0060,-.0115),(.0060,.0115),(-.0150,.0115)]
        P.append((b.extrude(rrect(-.0165,-.0125,.0118,.0125,.005,4),.020,'brass',[circ(0,0,.0101,20)],.0010),xf((G.XPR,G.YP,z))))
        for s in(-1,1):P.append(cx(b,.0030,G.XPR-.0195,G.XPR-.0160,'blued',y=G.YP+s*.0085*0+s*.0070,z=z,seg=10,bevel=.0004))
    return b.join(P)
def statics(b,G):
    P=[];y=-.105
    for x in(G.XKL,G.XKR):
        s=1 if x>0 else -1;xp=G.XRP if s>0 else G.XG
        # column with foot nut and finial
        P.append(cz(b,.0158,3.200,4.612,'steel',x=x,y=y,seg=28));P.append(lz(b,[(0,3.176),(.0090,3.176),(.0160,3.182),(.0190,3.192),(.0190,3.206),(.0158,3.210),(0,3.210)],'brass',x=x,y=y,seg=24))
        P.append(lz(b,[(0,4.604),(.0190,4.604),(.0200,4.608),(.0185,4.613),(.0120,4.616),(.0090,4.620),(.0120,4.626),(.0100,4.632),(.0050,4.636),(0,4.637)],'brass',x=x,y=y,seg=24))
        for z in(3.206,3.440):
            dz=.0085
            a=(xp,.030);c=(x,y)
            P.append(XY(b,taper(a,c,.0165,.0270),2*dz,'green',z=z,bevel=.0020,holes=[caps((a[0]+(c[0]-a[0])*.22,a[1]+(c[1]-a[1])*.22),(a[0]+(c[0]-a[0])*.58,a[1]+(c[1]-a[1])*.58),.0150,8)]))
            P.append(ringz(b,.0250,.0159,z-.0130,z+.0130,'green',x=x,y=y,seg=28,bevel=.0015));P.append(bx(b,xp-.0175,xp+.0175,.0120,.0200,z-.0240,z+.0240,'green',.002))
            for q in(-1,1):P.append(hexy(b,.0048,.0122,.0040,'blued',x=xp+q*.0105,z=z+.0165*q))
            d=math.dist(a,c);ux,uy=(c[0]-a[0])/d,(c[1]-a[1])/d
            P.append((b.cyl(.0040,.012,'blued',12,.0006),Matrix.Translation((x-uy*.0270*s*1.0,y+ux*.0270*s*1.0,z))@Matrix.Rotation(math.atan2(ux*s,-uy*s),4,'Z')@Matrix.Rotation(pi/2,4,'Y')))
        # head stay to the girder end
        xe=-.2430 if s<0 else 5.2430
        P.append(ringz(b,.0255,.0157,4.574,4.604,'green',x=x,y=y,seg=28,bevel=.0018))
        o=taper((x,y),(xe,.072),.0150,.0130);P.append(XY(b,o,.0130,'green',z=4.588,bevel=.0018,holes=[caps((x+(xe-x)*.22,y+(.072-y)*.22),(x+(xe-x)*.80,y+(.072-y)*.80),.0120,8)]))
        P.append(lz(b,[(0,4.0424),(.0240,4.0424),(.0250,4.0450),(.0230,4.0500),(.0150,4.0560),(.0110,4.0700),(.0100,4.1000),(.0086,4.3200),(.0092,4.5200),(.0118,4.5560),(.0135,4.5680),(.0135,4.6000),(.0110,4.6060),(0,4.6080)],'green',x=xe,y=.072,seg=24))
        for z in(4.100,4.545):P.append(ringz(b,.0132,.0085,z-.0040,z+.0040,'brass',x=xe,y=.072,seg=24,bevel=.0012))
        # bearing of the level shaft and the keeper shoe behind the rack
        xb=x-s*.0240
        o=[(.0560,3.640),(.0560,3.740),(.0760,3.740),(.1000,3.720)]+[(.112+.0240*math.cos(pi/2-.55-pi*1.0*i/10),3.690+.0240*math.sin(pi/2-.55-pi*1.0*i/10)) for i in range(11)]+[(.0800,3.652),(.0700,3.640)]
        P.append(YZ(b,o,.0100,'green',x=xb,bevel=.0015,holes=[circ(.112,3.690,.0130,20)]));P.append(ringx(b,.0134,.0101,xb-.0075,xb+.0075,'bronze',y=.112,z=3.690,seg=24))
        P.append(XY(b,[(xp-s*.0150,.0580),(xb+s*.0050,.0580),(xb+s*.0050,.0700),(xp-s*.0150,.0700)] if s>0 else [(xb-.0050,.0580),(xp+.0150,.0580),(xp+.0150,.0700),(xb-.0050,.0700)],.0860,'green',z=3.690,bevel=.0015))
        P.append(bx(b,x-.0100,x+.0100,.0520,.0653,3.672,3.708,'bronze',.0015));P.append(bx(b,min(x,xb)-.004,max(x,xb)+.004,.0540,.0605,3.678,3.702,'green',.001))
        P.append(lz(b,[(0,0),(.0045,0),(.0045,.004),(.0030,.006),(.0030,.010),(.0058,.0125),(.0062,.0185),(.0052,.0205),(0,.0210)],'brass',x=xb,y=.112,z=3.7130,seg=14))
    # trip bearings
    zt,yt=G.TRZ,G.TRY
    P.append(bx(b,G.XRP-.0150,G.XRP+.0560,.0180,.0320,zt-.0180,zt+.0180,'green',.002))
    for x in(G.XRP+.0025,G.XRP+.0520):
        P.append(YZ(b,[(.0240,zt-.0170),(.0240,zt+.0170),(-.0400,zt+.0100)]+[(yt+.0125*math.cos(pi/2+pi*i/10),zt+.0125*math.sin(pi/2+pi*i/10)) for i in range(11)]+[(-.0400,zt-.0100)],.0070,'green',x=x,bevel=.0012,holes=[circ(yt,zt,.0085,16)]))
        P.append(ringx(b,.0088,.0061,x-.0046,x+.0046,'bronze',y=yt,z=zt,seg=20,bevel=.0005))
    P.append(cx(b,.0060,G.TBX-.0250,G.TBX-.0215,'blued',y=yt,z=zt,seg=14) if 0 else cx(b,.0084,G.TBX-.0255,G.TBX-.0224,'blued',y=yt,z=zt,seg=16,bevel=.0006))
    # upper trip bearing on the head of the column
    xu=G.TBX+.0240;P.append(YZ(b,taper((y,4.589),(yt,G.TUZ),.0125,.0098),.0080,'green',x=xu,bevel=.0012,holes=[circ(yt,G.TUZ,.0070,16)]));P.append(ringx(b,.0072,.0053,xu-.0050,xu+.0050,'bronze',y=yt,z=G.TUZ,seg=18,bevel=.0004))
    P.append(XY(b,taper((xu,y),(G.XKR,y),.0110,.0150),.0130,'green',z=4.589,bevel=.0015))
    P.append(cx(b,.0075,G.TBX+.0303,G.TBX+.0328,'blued',y=yt,z=G.TUZ,seg=16,bevel=.0006))
    # dashpot
    dx,dy=G.TBX+.0092,yt-.040;zb=zt-.1620
    P.append(lz(b,[(.0100,zb+.004),(.0100,zb+.0800),(.0116,zb+.0800),(.0136,zb+.0790),(.0136,zb+.0730),(.0122,zb+.0715),(.0122,zb+.0060),(.0140,zb+.0040),(.0140,zb-.0020),(.0100,zb-.0060),(.0040,zb-.0075),(0,zb-.0075),(0,zb+.004),(.0100,zb+.004)],'brass',x=dx,y=dy,seg=28))
    P.append(lz(b,[(.0026,zb+.0798),(.0110,zb+.0798),(.0110,zb+.0830),(.0050,zb+.0850),(.0026,zb+.0850)],'blued',x=dx,y=dy,seg=20))
    P.append(XY(b,taper((dx,dy),(G.XRP,-.010),.0180,.0110),.0120,'green',z=zb+.0300,bevel=.0015,holes=[circ(dx,dy,.0121,22)]));P.append(bx(b,G.XRP-.0130,G.XRP+.0130,-.0210,.0190,zb+.0230,zb+.0370,'green',.002))
    # cross shaft : front bracket on the right post, tube housing, rear bearing, stay
    xx,zx=G.XX,G.ZX
    yp=.1080
    P.append(XZ(b,[(G.XRP-.016,zx-.0900),(G.XRP+.018,zx-.0900),(G.XRP+.060,zx-.0760),(xx-.060,zx-.0420)]+[(xx+.0360*math.cos(-1.9+3.8*i/16),zx+.0360*math.sin(-1.9+3.8*i/16)) for i in range(17)]+[(xx-.060,zx+.0420),(G.XRP+.060,zx+.0760),(G.XRP+.018,zx+.0900),(G.XRP-.016,zx+.0900)],.0160,'green',y=yp,bevel=.0025,
        holes=[circ(xx,zx,.0190,24),[(G.XRP+.0450,zx-.0560),(xx-.0660,zx-.0200),(xx-.0660,zx+.0200),(G.XRP+.0450,zx+.0560)]]))
    for q in(-1,1):
        P.append(bx(b,G.XRP-.0150,G.XRP+.0150,.0580,yp-.0078,zx+q*.0700-.0180,zx+q*.0700+.0180,'green',.002))
        for x in(G.XRP-.006,G.XRP+.008):P.append(cy(b,.0046,yp+.0078,yp+.0120,'blued',x=x,z=zx+q*.0700,seg=6,bevel=.0006))
    P.append(ly(b,[(.0112,-.0700),(.0230,-.0700),(.0260,-.0670),(.0260,-.0560),(.0205,-.0500),(.0195,-.0420),(.0195,.0760),(.0260,.0860),(.0340,.0900),(.0340,yp-.0078),(.0112,yp-.0078)],'green',x=xx,z=zx,seg=32))
    P.append(ly(b,[(.0112,yp+.0078),(.0340,yp+.0078),(.0340,yp+.0160),(.0250,yp+.0200),(.0200,yp+.0300),(.0192,yp+.0500),(.0182,.3800),(.0192,.6000),(.0215,.6300),(.0250,.6420),(.0250,.6720),(.0225,.6760),(.0112,.6760)],'green',x=xx,z=zx,seg=32))
    for yb in(-.0715,.6775):P.append(ringy(b,.0190,.0111,yb-.0020,yb+.0020,'bronze',x=xx,z=zx,seg=28,bevel=.0006))
    for yb in(.190,.600):P.append(ringy(b,.0232,.0185,yb-.0050,yb+.0050,'brass',x=xx,z=zx,seg=32,bevel=.0012))
    for k in range(6):
        a=2*pi*k/6+.3;P.append(hexy(b,.0038,.0760-.0082*0+.0118*0,.0,'blued',x=0,z=0) if 0 else cy(b,.0034,yp+.0158,yp+.0190,'blued',x=xx+.0288*math.cos(a),z=zx+.0288*math.sin(a),seg=8,bevel=.0005))
    for yb in(-.055,.655):P.append(lz(b,[(0,0),(.0045,0),(.0045,.004),(.0030,.006),(.0030,.010),(.0058,.0125),(.0062,.0185),(.0052,.0205),(0,.0210)],'brass',x=xx,y=yb,z=zx+.0240,seg=14))
    # raking stay from the girder end to the rear bearing
    p0=Vector((5.246,.094,4.000));p1=Vector((xx-.004,.640,zx+.026))
    P.append((b.tube([tuple(p0),tuple(p1)],.0070,'steel',10),Matrix()))
    for p,q in((p0,p1),(p1,p0)):
        d=(q-p).normalized();M=Matrix.Translation(p+d*.004)@d.to_track_quat('Z','Y').to_matrix().to_4x4()
        P.append((b.lathe([(0,-.012),(.0125,-.012),(.0135,-.008),(.0135,.012),(.0110,.030),(.0088,.040),(.0068,.042)],'brass',18),M))
    P.append(bx(b,5.232,5.260,.0800,.1080,3.985,4.041,'green',.003))
    b.put(b.join(P),name='D.bailframe')
def build_bail(b,G):
    b.node('D.bail',bail_mesh(b,G));b.node('D.flap',flap_mesh(b,G));b.node('D.lsh',level_shaft(b,G));b.node('D.carr',carrier(b,G));b.node('D.xsh',cross_shaft(b,G));b.node('D.prk',push_rack(b,G));b.node('D.brl',barrel(b,G))
    b.node('D.tsh2',trip_lower(b,G));b.node('D.tcu',trip_upper(b,G));b.node('D.tb',trip_bar(b,G));b.node('D.tap1',b.join([(tappet(b,1),xf((0,G.TRY-G.HRN,0)))]));b.node('D.tap2',b.join([(tappet(b,0),xf((0,G.TRY-G.HRN,0)))]));b.node('D.dash',dash_rod(b,G))
    statics(b,G)
