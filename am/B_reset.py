# B_reset.py : station B, the housekeeping: cams on the tick camshaft, clamp tappet, reset rocker and rod, heart plungers, throw-out bar
from B_lib import *
import B_frame as F
S1y,S1z=G['S1'];xCC,xRC=G['xCC'],G['xRC'];Pk=G['Pk'];kl,ku,krr=G['kl'],G['ku'],G['krr']
Ob,Ot=G['Ob'],G['Ot'];ry,rz,ra,rrr=G['ry'],G['rz'],G['ra'],G['rrr'];te,tl=G['te'],G['tl'];txl,txe=G['txl'],G['txe'];tS=G['tStud']
Xb,ys,yH,zpin=G['Xb'],G['ys'],G['yH'],G['zpin']
cd,sd=C_(G['dl']),S_(G['dl'])
def build(b,k):
    cams(b,k);rocker(b,k);lift(b,k);throw(b,k)
def cams(b,k):
    for n in('ccam','rcam'):
        o=[tuple(q) for q in J[n]]
        p=[k.pl(o,-.0080,.0080,'bronze',[circ(.0204,24)]+[kidney(.0400,.0730,TAU*j/6+.2,TAU*(j+1)/6+.2,.0130,.0100,6) for j in range(6)],.0008)]
        p.append(k.la([(.0203,-.0105),(.0300,-.0105),(.0310,-.0095),(.0310,.0095),(.0300,.0105),(.0203,.0105),(.0203,-.0105)],'brass',ID,28))
        for j in range(2):p.append(k.zc(.0030,0,.0024,'blued',0,0,8,.0004,RZ(pi*j)@TR(.0305,0,0)@RY(pi/2)))
        b.node('B.'+n,b.join(p))
    # tappet
    L=G['tapL'];r=G['ctr']
    p=[k.zc(.0070,.0140,L-.0030,'steel',seg=16)]
    for s in(-1,1):p.append(k.xp(rnd([(-.0050,-.0042),(.0050,-.0042),(.0062,.0060),(.0062,.0160),(-.0062,.0160),(-.0062,.0060)],[.004,.004,.003,.002,.002,.003],3),s*.0078-.0014 if s<0 else .0064,-.0064 if s<0 else .0092,'steel',bev=.0005))
    p.append(k.box(-.0092,.0092,-.0062,.0062,.0090,.0165,'steel',.001));p.append(k.xc(.0026,-.0105,.0105,'brass',0,0,10))
    p.append(k.la([(0,L-.0060),(.0070,L-.0060),(.0110,L-.0035),(.0120,L-.0025),(.0120,L-.0006),(.0114,L),(0,L)],'steel',ID,22));p+=k.collar(.0070,.0120,'ivory',TR(0,0,.250),R=.0110,screw=False)
    b.node('B.ctap',b.join(p));b.node('B.crl',b.join([(b.lathe([(.0027,-.0060),(r-.0006,-.0060),(r,-.0054),(r,.0054),(r-.0006,.0060),(.0027,.0060),(.0027,-.0060)],'steel',20),AX())]))
    # cam bracket: one plate between the two cams, hung from the back girder
    o=[(.5230,1.2700),(.5640,1.2700),(.6000,1.1200),(.6860,1.0830),(.7100,1.0740),(.7100,1.0460),(.6860,1.0370),(.6180,.9850),(.6180,.8100),(.6860,.7640),(.7100,.7500),(.7100,.7200),(.6860,.7060),(.6400,.6900)]
    o+=arc(Pk[1],Pk[2],.0210,math.radians(30),math.radians(-180),12)+[(.5720,.7200),(.5680,.9800),(.5400,1.1200)]
    p=[k.xp(rnd(o,[.004,.004,.02,.004,.006,.006,.004,.02,.02,.004,.006,.006,.004,.012]+[0]*13+[.02,.02,.02],3)[::-1],-4.0340,-4.0220,'green',[slot(.5935,.830,.5935,.950,.0110,6),slot(.5720,1.060,.5680,1.180,.0090,6)],.0014)]
    p.append(k.box(-4.0520,-4.0040,.5230,.5480,1.2600,1.2702,'green',.0016))
    for s in(-1,1):p.append(k.hexb(.0044,DN(-4.0280+s*.0170,.5355,1.2602),'steel',.0035))
    for z in(1.0600,.7350):
        p.append(k.zp(link([(xCC,S1y,.0150),(-4.0280,S1y,.0090)],.0085),z-.0125,z+.0125,'green',[circ(.0110,18,xCC,S1y)],.0012));p+=k.bush(.0070,.0310,TR(xCC,S1y,z),R=.0109,fl=.0024)
    p.append(k.xc(.0080,-4.0860,-4.0220,'steel',Pk[1],Pk[2],18));p.append(k.dome(.0098,.0040,'brass',AX(-4.0860,Pk[1],Pk[2])@RX(0)@TR(0,0,0)@RX(pi),16))
    p.append(k.hexb(.0075,AX(-4.0220,Pk[1],Pk[2]),'steel',.005))
    # brace to the back left column
    cx,cy=F.CX[0],F.CY[1]
    p.append(k.la([(.020,.6900),(.0325,.6900),(.0340,.6915),(.0340,.7285),(.0325,.7300),(.020,.7300)],'green',TR(cx,cy,0),24));p.append(k.strut((cx+.030,cy+.006,.710),(-4.0335,.5900,.710),.0075,'green',.0110))
    # hanger of the clamp shaft below the back girder
    x=G['cx'];z=G['cz']
    p.append(k.yp(rnd([(x-.0200,1.2700),(x+.0200,1.2700),(x+.0130,z+.0170)]+[(x+.0190*C_(a),z+.0190*S_(a)) for a in np.linspace(math.radians(48),math.radians(-228),16)]+[(x-.0130,z+.0170)],[.002,.002]+[0]*17+[0],2)[::-1],.5280,.5440,'green',[circ(.0126,18,x,z)],.0014));p+=k.bush(.0080,.0230,FR(x,.5360,z),R=.0125,fl=.0024);p.append(k.box(x-.0280,x+.0280,.5230,.5480,1.2600,1.2702,'green',.0016))
    for s in(-1,1):p.append(k.hexb(.0042,DN(x+s*.0220,.5355,1.2602),'steel',.0035))
    b.put(b.join(p),name='B.st.cambr')
def rocker(b,k):
    # rocker lever beside the reset cam: pivot, roller, long arm down to the rod
    o=link([(0,0,.0185),(0,-ku,.0120),(0,-kl,.0090)],[.0098,.0074])
    p=[k.xp(o,-.0205,-.0125,'blued',[circ(.0084,16),circ(.0034,10,0,-ku),circ(.0034,10,0,-kl),rnd([(-.0032,-.1150),(.0032,-.1150),(.0022,-.4500),(-.0022,-.4500)],.0018,2)[::-1]],.0010)]
    p.append(k.la([(.0084,-.0240),(.0130,-.0240),(.0140,-.0230),(.0140,.0210),(.0130,.0220),(.0084,.0220),(.0084,-.0240)],'brass',AX(),22))
    for z,e in((-ku,.0092),(-kl,.0070)):p.append(k.xc(.0034,-.0225,e,'steel',0,z,10));p.append(k.xc(.0060,-.0128,-.0072 if z==-ku else -.0052,'brass',0,z,14,.0004));p.append(k.dome(.0056,.0024,'brass',AX(e-.0004,0,z),12));p.append(k.dome(.0056,.0024,'brass',AX(-.0205,0,z)@RX(pi),12))
    b.node('B.rrk',b.join(p))
    b.node('B.rkr',b.join([(b.lathe([(.0035,-.0070),(krr-.0008,-.0070),(krr,-.0062),(krr,.0062),(krr-.0008,.0070),(.0035,.0070),(.0035,-.0070)],'steel',24),AX())]))
    # long rod with its spring collar
    L=G['rodL'];s=G['psS']
    p=[k.zc(.0060,.0075,L-.0075,'steel',seg=14)]
    for z,e in((0,G['dl']),(L,0)):p.append(k.ring(.0090,.0036,-.0048,.0048,'brass',TR(0,0,z)@RY(pi/2-e),20))
    for z in(.0085,L-.0245):p.append(k.zc(.0085,z,z+.0160,'brass',seg=16))
    p.append(k.la([(.0060,s),(.0145,s),(.0150,s+.0006),(.0150,s+.0060),(.0110,s+.0085),(.0110,s+.0180),(.0060,s+.0180)],'brass',ID,22));p.append(k.zc(.0022,0,.0020,'blued',0,0,8,.0003,TR(0,.0106,s+.0135)@RX(-pi/2)))
    b.node('B.rrod',b.join(p))
    # spring bracket on the bed
    x,z=-4.0583,.1612;y0,y1=G['psA']-.0150,G['psA']-.0012
    o=[(-4.2180,F.ZB-.0005),(-4.1500,F.ZB-.0005),(-4.1450,.1100),(-4.1250,.1420),(x-.0150,z-.0160)]+[(x+.0215*C_(a),z+.0215*S_(a)) for a in np.linspace(math.radians(230),math.radians(490),14)]+[(x-.0150,z+.0170),(-4.1500,.1820),(-4.2000,.1300)]
    p=[k.yp(rnd(o,[.004,.004,.02,.02,.004]+[0]*14+[.004,.03,.03],3),y0,y1,'green',[circ(.0125,20,x,z),rnd([(-4.1960,.0600),(-4.1640,.0600),(-4.1620,.1150),(-4.1850,.1200)],.010,3)],.0014)]
    p.append(k.box(-4.2200,-4.1480,y0-.0110,y1+.0110,F.ZB-.0005,F.ZB+.0090,'green',.002))
    for xx in(-4.2080,-4.1600):
        for yy in(y0-.0060,y1+.0060):p.append(k.hexb(.0036,TR(xx,yy,F.ZB+.0088),'steel',.003))
    p.append(k.ring(.0178,.0122,-.0012,.0022,'brass',FR(x,y1+.0005,z),22,.0005))
    b.put(b.join(p),name='B.st.psbr')
def lift(b,k):
    # rock shaft
    p=[k.xc(.0080,-.4820,.4700,'steel',seg=16)]
    for s in(-1,1):
        x=s*.235
        p.append(k.xp(link([(0,0,.0140),(-ra,0,.0072)],[.0058]),x+.0090,x+.0165,'blued',[circ(.0079,14),rnd([(-.076,-.0022),(-.026,-.0028),(-.026,.0028),(-.076,.0022)],.002,2)],.0009));p.append(k.xc(.0125,x+.0010,x+.0250,'brass',0,0,20));p.append(k.xc(.0032,x-.0090,x+.0180,'steel',-ra,0,10))
        p.append((b.lathe([(.0033,-.0075),(rrr-.0008,-.0075),(rrr,-.0067),(rrr,.0067),(rrr-.0008,.0075),(.0033,.0075),(.0033,-.0075)],'bronze',20),AX(x,-ra,0)));p.append(k.dome(.0052,.0020,'brass',AX(x-.0086,-ra,0)@RX(pi),12));p.append(k.xc(.0052,x+.0074,x+.0092,'brass',-ra,0,12,.0003))
    xe=G['re_x'];rl=G['re_l']
    p.append(k.xp(link([(0,0,.0140),(0,rl,.0085)],[.0070]),xe+.0105,xe+.0185,'blued',[circ(.0079,14)],.0009));p.append(k.xc(.0125,xe+.0060,xe+.0260,'brass',0,0,20));p.append(k.xc(.0034,xe-.0075,xe+.0200,'steel',0,rl,10));p.append(k.dome(.0056,.0022,'brass',AX(xe-.0070,0,rl)@RX(pi),12));p.append(k.xc(.0056,xe+.0052,xe+.0106,'brass',0,rl,12,.0003))
    for x in(-.3880-.0075+.0,-.4120+.0000-.0075,.3800-.0+.0000):pass
    for x in(-.3850,.3775,.4155):p.append(k.xc(.0125,x,x+.0075,'brass',0,0,18))
    b.node('B.rsh',b.join(p))
    # its bearings
    blk=b.join([k.box(-.0130,.0130,-.0280,.0280,F.ZB-.0005,F.ZB+.0130,'green',.002),k.xp(rnd([(-.0200,F.ZB+.010),(.0200,F.ZB+.010)]+[(.0185*C_(a),rz+.0185*S_(a)) for a in np.linspace(math.radians(-10),math.radians(190),14)],[.004,.004]+[0]*14,2),-.0105,.0105,'green',[circ(.0122,16,0,rz)],.0014)]+k.bush(.0080,.0260,AX(0,0,rz),R=.0121,fl=.0022)+[k.hexb(.0042,TR(0,s*.0225,F.ZB+.0128),'steel',.004) for s in(-1,1)]+[k.oil(TR(0,0,rz+.0175),.85)])
    for i,x in enumerate((-.4000,0,.4000)):b.put(blk,rot=DG(Ob,x,ry,0),name=f'B.st.rblk.{i}')
    # lifting beam
    sx=[.345/cd,.115/cd];pl=[-sx[0],-sx[1],sx[1],sx[0]]
    top=[];h=.0075
    xs=[(-.4550,.0165)]+[(x,.0122) for x in pl]+[(.4550,.0165)]
    up=[];dn=[]
    for x,r in xs:
        d=math.asin(h/r);up+=arc(x,0,r,pi-d if x>-.45 else pi+.0001-0*d,d if x<.45 else 0,10) if False else []
    ol=[]
    # lower edge left to right, then upper edge right to left
    for x,r in xs:
        d=math.asin(h/r)
        if x==-.4550:ol+=arc(x,0,r,d,TAU-d,20)[::1]
    def edge(sg):
        o=[]
        for x,r in xs[1:-1]:
            d=math.asin(h/r);o+=[(x+r*C_(a),sg*r*S_(a)) for a in np.linspace(pi-d,d,9)]
        return o
    d=math.asin(h/.0165)
    left=[(-.4550+.0165*C_(a),.0165*S_(a)) for a in np.linspace(d,TAU-d,20)]
    right=[(.4550+.0165*C_(a),.0165*S_(a)) for a in np.linspace(pi+d,pi*3-d,20)]
    ol=left+edge(-1)+right+edge(1)[::-1]
    p=[k.zp(ol,0,.0160,'blued',[circ(.0110,16,x,0) for x in(-.455,.455)]+[circ(.0046,12,x,0) for x in pl],.0010)]
    for x in(-.455,.455):p.append(k.la([(.00835,-.0030),(.0125,-.0030),(.0132,-.0023),(.0132,0),(.0109,.0005),(.0109,.0155),(.0132,.0160),(.0132,.0215),(.0125,.0222),(.00835,.0222),(.00835,-.0030)],'bronze',TR(x,0,0),22))
    for x in pl:p.append(k.ring(.0098,.0078,.0155,.0205,'brass',TR(x,0,0),18,.0005));p.append(k.ring(.0079,.0046,.0155,.0166,'brass',TR(x,0,0),16,.0002))
    oy=Ot[1]-Ob[1]                                        # the bar's frame stands a little behind the beam's
    for s in(-1,1):
        x=s*txl+oy*sd;y=G['tpy']+oy*cd
        p.append(k.zp(rnd([(x-.0120,-.0050),(x-.0105,y-.0100),(x+.0105,y-.0100),(x+.0120,-.0050)],.003,2),.0005,.0090,'blued',bev=.0008))
        for e in(-1,1):p.append(k.xp(rnd([(y-.0090,.0020),(y+.0090,.0020),(y+.0080,.0240),(y,.0280),(y-.0080,.0240)],.003,3),x+e*.0085-.0022,x+e*.0085+.0022,'blued',bev=.0006))
        p.append(k.xc(.0030,x-.0120,x+.0120,'steel',y,.0200,10))
        for e in(-1,1):p.append(k.dome(.0046,.0018,'brass',AX(x+e*.0118,y,.0200) if e>0 else AX(x+e*.0118,y,.0200)@RX(pi),12))
    b.node('B.rbm',b.join(p))
    # guide posts
    po=b.join([k.zc(.0080,F.ZB,.8430,'steel',seg=18),k.la([(.0079,F.ZB-.0005),(.0240,F.ZB-.0005),(.0250,F.ZB+.0010),(.0250,F.ZB+.0055),(.0150,F.ZB+.0100),(.0130,F.ZB+.0210),(.0079,F.ZB+.0210)],'green',ID,22),k.la([(0,.8430),(.0075,.8430),(.0085,.8445),(.0060,.8490),(.0080,.8540),(.0055,.8590),(0,.8600)],'brass',ID,18)]+[k.hexb(.0036,TR(.0185*C_(a),.0185*S_(a),F.ZB+.0052),'steel',.003) for a in(pi/4,3*pi/4,5*pi/4,7*pi/4)])
    for s in(-1,1):b.put(po,rot=DG(Ob,s*.455,0,0),name=f'B.st.post.{s}')
    # plungers
    r=G['hrr']
    for i in range(4):
        zr=zpin[i]-G['hrest'];l=zr-.0060
        b.node(f'B.hst.{i}',b.join([k.zc(.0030,-l,-.0700,'steel',seg=10)]))
        p=[k.zc(.0040,-.0720,-.0200,'steel',seg=12)]
        p.append(k.box(-.0060,.0060,-.0085,.0085,-.0235,-.0150,'steel',.001))
        for s in(-1,1):p.append(k.pl(rnd([(-.0060,-.0190),(.0060,-.0190),(.0050,.0030),(0,.0048),(-.0050,.0030)],[.001,.001,.003,.003,.003],3),s*.0085-(.0030 if s>0 else 0),s*.0085+(0 if s>0 else .0030),'steel',bev=.0004,M=RX(pi/2)))
        p.append((b.lathe([(.0021,-.0050),(r-.0006,-.0050),(r,-.0044),(r,.0044),(r-.0006,.0050),(.0021,.0050),(.0021,-.0050)],'bronze',20),RX(pi/2)));p.append((b.cyl(.0020,.0190,'brass',10,.0003),RX(pi/2)))
        p.append(k.la([(.0029,-.0762),(.0088,-.0762),(.0092,-.0756),(.0092,-.0728),(.0060,-.0718),(.0029,-.0718)],'brass',ID,18));p.append(k.la([(.0029,-.0830),(.0048,-.0830),(.0048,-.0760),(.0029,-.0760)],'brass',ID,12))
        b.node(f'B.ham.{i}',k.memo('ham',lambda:b.join(p)))
def throw(b,k):
    # bar with four spherical eyes
    p=[k.xp(rrect(-.0065,-.0070,.0065,.0070,.002,2),-.3960,.3960,'blued',bev=.0008)]
    for i in range(4):
        dx,dy=Xb[i]-Ot[0],ys[i]-Ot[1];x,y=dx*cd+dy*sd,-dx*sd+dy*cd
        p.append(k.zp(link([(x,y,.0125),(x,-.0005,.0105)],.0072),-.0070,.0070,'blued',[circ(.0084,18,x,y)],.0010));p.append(k.la([(.0061,-.0082),(.0098,-.0082),(.0104,-.0076),(.0104,-.0068),(.0083,-.0064),(.0083,.0064),(.0104,.0068),(.0104,.0076),(.0098,.0082),(.0061,.0082),(.0057,0),(.0061,-.0082)],'bronze',TR(x,y,0),20))
        p.append(k.screw(.0024,RX(pi/2)@TR(x,0,.0064) if False else TR(x,-.0064,0)@RX(pi/2)))
    for s in(-1,1):
        p.append(k.xc(.0262,min(s*.3920,s*.4032),max(s*.3920,s*.4032),'brass',0,0,30,.0010));p.append((b.ring(.0262,.0198,.0126,'brass',30,.0008),AX(s*.4093,0,0)))
        for a in range(6):p.append(k.screw(.0020,AX(s*.4154,.0230*C_(TAU*a/6),.0230*S_(TAU*a/6)) if s>0 else AX(s*.4154,.0230*C_(TAU*a/6),.0230*S_(TAU*a/6))@RX(pi),'blued',.0010))
    b.node('B.tbar',b.join(p))
    for q in(0,1):
        s=1 if q else -1
        a0,a1=sorted((-s*.0253,-s*.0146));c0,c1=sorted((-s*.0130,-s*.0062))
        p=[k.xp(circ(.0193,32,0,-te),a0,a1,'steel',[circ(.0058,14)],.0006)]
        p.append(k.xp(link([(0,0,.0115),(-tl,0,.0075)],[.0062]),c0,c1,'blued',[circ(.0058,14)],.0009));p.append(k.xp(circ(.0095,18),*sorted((-s*.0148,-s*.0128)),'steel',[circ(.0058,14)],0))
        e0,e1=sorted((-s*.0140,s*.0066));p.append(k.xc(.0030,e0,e1,'steel',-tl,0,10));p.append(k.xc(.0052,*sorted((-s*.0064,-s*.0044)),'brass',-tl,0,12,.0002));p.append(k.dome(.0046,.0020,'brass',AX(s*.0064,-tl,0) if s>0 else AX(s*.0064,-tl,0)@RX(pi),12))
        p.append(k.xp(circ(.0090,18),*sorted((-s*.0062,s*.0050)),'brass',[circ(.0058,14)],.0006))
        b.node(f'B.tl.{q}',b.join(p))
        L=G['trL'];p=[k.zc(.0040,.0065,L-.0065,'steel',seg=12)]
        for z in(0,L):p.append(k.ring(.0072,.0031,-.0040,.0040,'brass',TR(0,0,z)@RZ(G['dl'])@RY(pi/2),18))
        for z in(.0070,L-.0190):p.append(k.zc(.0060,z,z+.0120,'brass',seg=14))
        b.node(f'B.tr.{q}',b.join(p))
        # stud bracket on the post
        M=DG(Ot,0,0,0);px,py=s*.455-.029*sd,-.029*cd;zs=tS[1];yy=tS[0]
        p=[(m,M@x) for m,x in [k.xp(link([(py,zs,.0140),(yy,zs,.0120)],[.0095]),px-.0065,px+.0065,'green',[circ(.0056,14,yy,zs)],.0012),k.zp(circ(.0145,20,px,py),zs-.0145,zs+.0145,'green',[circ(.0081,16,px,py)],.0012),k.xc(.0055,*sorted((s*.4046,px+s*.0110)),'steel',yy,zs,14),k.hexb(.0080,AX(px+s*.0062,yy,zs) if s>0 else AX(px+s*.0062,yy,zs)@RX(pi),'steel',.0048),k.screw(.0030,TR(px,py-.0143,zs)@RX(pi/2))]]
        b.put(b.join(p),name=f'B.st.tbr.{q}')
