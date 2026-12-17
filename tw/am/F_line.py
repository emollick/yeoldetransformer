# F_line.py : the long shafts, standards, worm gear, mutilated gears, cams, chain drive
from F_lib import *
def build(c):
    lineshafts(c);standards(c);worm(c);oldham(c);mutilated(c);chaindrive(c);tickcams(c);bail(c);qa(c)
def fcoup(c,arb,x,r,R=.050):
    """flange coupling with four bolts"""
    k=c.k;b=c.b
    def f():
        P=[]
        for q in(-1,1):P.append((b.lathe([(r,0),(R-.0025,0),(R,q*.0025),(R,q*.010),(R-.002,q*.012),(r+.016,q*.0135),(r+.013,q*.016),(r+.012,q*.036),(r+.010,q*.038),(r,q*.038)],'green',28),T()));P.append((b.lathe([(R-.0045,q*.0118),(R-.0045,q*.0130),(R-.010,q*.0130),(R-.010,q*.0118)],'gilt',28),T()))
        bo=k.bolt(.0062,'brass')
        for i in range(4):
            a=tau*i/4+.4;x_,y_=(r+.0155+R-.0085)/2*cos(a),(r+.0155+R-.0085)/2*sin(a);P.append((bo,T(x_,y_,.0118)));P.append((bo,T(x_,y_,-.0118)@Rx(pi)))
        for q in(-.028,.028):P.append((k.screw(.004,.002),T(r+.0118,0,q)@Ry(pi/2)))
        return b.join(P)
    c.on(arb,k.memo(('fc',r,R),f),x)
# ---------------------------------------------------------------- positions of the standards (x)
S1X=[3.55,2.35,1.15]
def lineshafts(c):
    k=c.k;L=c.L;r1,rg=L['rS1'],L['rGD']
    c.shaft('S1',-3.9235,5.4235,r1,seg=24)
    for x in(4.15,2.95,1.75,.62,-1.85,-3.36):fcoup(c,'S1',x,r1)
    for x in(3.50,3.60,1.10,1.20,-1.45,-1.55):c.on('S1',k.collar(.033,r1,.014),x)
    c.shaft('GD',-4.733,-.2000,rg,seg=22)
    for x in(-1.15,-1.85,-3.80):fcoup(c,'GD',x,rg,.042)
    for x in(-1.455,-1.545,-.437,-4.578):c.on('GD',k.collar(.026,rg,.012),x)
    c.shaft('S0a',5.3215,5.590,L['rS0'],seg=22);c.shaft('S0b',4.722,5.2785,L['rS0'],seg=22)
    c.bev('BV4',.015,hub=.034,hubL=.019);c.on('S0a',k.collar(.030,L['rS0'],.012),5.456);c.on('S0b',k.collar(.030,L['rS0'],.012),5.142);c.on('S0b',k.collar(.030,L['rS0'],.012),5.208)
    c.bev('BA',rg,hub=.034,hubL=.016)
def standards(c):
    L=c.L;Y,Z=L['Y1'],L['Z1'];YG=L['YG'];z0=L['Z0'];za=z0+L['eOld'];r1,rg,r0=L['rS1'],L['rGD'],L['rS0'];YI,ZI=L['YI'],L['ZI'];YJ,ZJ=L['YJ'],L['ZJ'];O2=(L['YO2'],L['ZO2']);L2=(L['YL2'],L['ZL2']);L3=(L['YL3'],L['ZL3']);yc=Y+L['cW']
    S=lambda R=.037:(Y,Z,r1,R);Gd=lambda R=.032:(YG,Z,rg,R)
    for x in S1X:c.standard(x,[S()],Y-.085,Y+.085)
    c.standard(5.372,[(Y,Z,r1,.034,'nc'),(Y,za,r0,.036,'nc')],Y-.085,Y+.085,t=.026,zb=.10)
    c.standard(5.492,[(Y,za,r0,.036)],Y-.080,Y+.080,t=.026,zb=.10)
    c.standard(5.175,[S(),(Y,z0,r0,.036,'nc')],Y-.085,Y+.085)
    c.standard(4.745,[S(),(Y,z0,r0,.036,'nc'),(yc,z0,.014,.028)],Y-.085,yc+.060)
    c.standard(4.945,[(yc,z0,.014,.028)],yc-.055,yc+.055,t=.024,foot=.07)
    c.standard(.245,[S(),(YI,ZI,.014,.028,None,[(YI-.02,.03),(Y-.03,Z-.10)])],.445,Y+.085)
    c.standard(.062,[S(),(YI,ZI,.014,.028,None,[(YI-.02,.03),(Y-.03,Z-.10)])],.445,Y+.085)
    for x in(-.48,-.72):c.standard(x,[S(),Gd(),(YI,ZI,.014,.028,None,[(YG+.02,Z+.0),(Y-.03,Z+.02)])],.415,Y+.085,ties=[((YG,Z-.16),(Y,Z-.16),.014)])
    for x in(-1.50,-2.20):c.standard(x,[S(),Gd()],.38,Y+.085,ties=[((YG,Z-.17),(Y,Z-.17),.014)])
    fa=[((L3[0],L3[1]),(L2[0],L2[1]),.016,.016),((L2[0],L2[1]),O2,.014,.014),(O2,(Y+.02,Z+.02),.015,.018)]
    nos=[((1.015,.03))]
    c.standard(-2.500,[S(),Gd(),(O2[0],O2[1],.014,.028,None,[(Y+.04,Z+.03)]),(L2[0],L2[1],.014,.028,None,[(L3[0],L3[1])]),(L3[0],L3[1],.014,.028,'n')],.38,1.06,t=.026,ties=[((YG,Z-.20),(Y,Z-.20),.014),((Y,Z-.20),(L3[0],Z-.20),.014)],extra=[(L2,O2,.012,.012)])
    c.standard(-2.848,[S(),Gd(),(O2[0],O2[1],.014,.028,None,[(Y+.04,Z+.03)]),(L2[0],L2[1],.014,.028,None,[(L3[0],L3[1])]),(L3[0],L3[1],.014,.028,'n')],.38,1.06,t=.026,ties=[((YG,Z-.20),(Y,Z-.20),.014),((Y,Z-.20),(L3[0],Z-.20),.014)],extra=[(L2,O2,.012,.012)])
    for x,t in((-3.030,.026),(-3.600,.026)):c.standard(x,[S(),Gd(),(YJ,ZJ,.014,.028,None,[(Y+.03,Z+.02),(L3[0]-.02,L3[1]+.01)]),(L3[0],L3[1],.014,.028,'n')],.38,1.05,t=t,ties=[((YG,Z-.20),(Y,Z-.20),.014),((Y,Z-.20),(L3[0],Z-.20),.014)])
    c.standard(-4.145,[(Y,Z,r1,.037),(YJ,ZJ,.014,.028,None,[(Y+.03,Z+.02),(L3[0]-.02,L3[1]+.01)]),(L3[0],L3[1],.014,.028,'n')],.635,1.05,t=.044,ties=[((Y,Z-.20),(L3[0],Z-.20),.014)])
    c.standard(-3.925,[(Y,Z,r1,.037)],Y-.085,Y+.085,t=.044,foot=.088)
    c.standard(-4.620,[(Y,Z,r1,.037),Gd()],.385,Y+.08,foot=.070,ties=[((YG,Z-.17),(Y,Z-.17),.014)])
    c.standard(-5.100,[(Y,Z,r1,.037)],Y-.080,Y+.080,t=.028,foot=.080)
def worm(c):
    k=c.k;b=c.b;L=c.L;W=c.G['WORM'];yw=L['Y1']+L['cW'];lam=W['lam']
    c.gear('SP1',bore=.014,rin=.072,spokes=5,hub=.036,hubL=.044,sw=(.018,.013),ch=.0005,fil=.007,screws=5);c.gear('SP2',bore=.014,rin=.072,spokes=5,hub=.036,hubL=.044,sw=(.018,.013),ch=.0005,fil=.007,screws=5)
    c.shaft('CS',4.722,5.040,.014);c.bev('BW1',.014,hub=.028,hubL=.018);c.bev('BW2',.014,hub=.028,hubL=.018);c.on('CS',k.collar(.025,.014,.012),4.918)
    me,ri=k.wormwheel(c.G['ww'],.040,lam,.15,W['rw'],W['mod'],None,'bronze',7)
    c.on('S1',me,L['xW']);wb=k.wheel(circ(ri+.0012,96),.026,bore=L['rS1'],rin=ri-.022,spokes=6,hub=.056,hubL=.052,sw=(.030,.021),rim=None,screws=6,fil=.012,m='green',hm='brass');c.on('S1',wb,L['xW'])
    for q in(-1,1):c.on('S1',b.lathe([(ri-.012,q*.0130),(ri-.0105,q*.0150),(ri-.0045,q*.0150),(ri-.003,q*.0130)],'gilt',60),L['xW'])
    for i in range(12):
        a=tau*i/12
        for q in(0,pi):c.P['S1'].append((k.screw(.0042,.0025),T(0,0,L['xW'])@Rx(q)@T((ri-.0075)*cos(a),(ri-.0075)*sin(a),.0146)))
    wm=k.worm(W['rw'],W['lead'],.150,W['mod'],seg=32,per=14);c.on('WS',wm,.55+W['z0']);c.shaft('WS',.178,.705,.014);c.shaft('WS',.440,.665,.0215);c.on('WS',k.collar(.024,.014,.012),.364)
    # frame of the worm : column behind with three arms
    yc=yw+.115
    def fr_(Y,Z):
        d=sunion(.03,sd_curve(Y,Z,[(yc+.03,.03),(yc+.012,.20),(yc+.004,.45),(yc,.70)],.030,.018),sd_box(Y,Z,yw-.055,-.02,yc+.075,.040,.006),sd_cap(Y,Z,(yc,.690),(yw,.690),.018,.020),sd_cap(Y,Z,(yc+.006,.400),(yw,.400),.018,.020),sd_cap(Y,Z,(yc,.10),(yw,.06),.03,.03));return np.maximum(d,-Z)
    body=k.cast(fr_,(yw-.10,-.01,yc+.12,.76),.034,'green',.004,.0006,.004,line=(.0075,.0016));c.st(body,T(L['xW'],0,0)@YZ)
    for z,h in((.690,.040),(.400,.040)):c.st(b.lathe([(.0142,-h/2-.006),(.0235,-h/2-.006),(.0255,-h/2-.004),(.0255,h/2+.004),(.0235,h/2+.006),(.0142,h/2+.006),(.0142,-h/2-.006)],'bronze',30),T(L['xW'],yw,z))
    c.st(b.lathe([(0,.04),(.030,.04),(.032,.044),(.026,.12),(.022,.150),(.0142,.152),(.0142,.188),(.022,.188),(.024,.184),(.024,.150)][:0]+[(0,.03),(.034,.03),(.034,.045),(.026,.075),(.024,.150),(.026,.156),(.026,.186),(.0242,.188),(.0145,.188),(.0145,.178),(0,.178)],'bronze',32),T(L['xW'],yw,0))
    c.st(k.oil(.9),T(L['xW']+.0195,yw,.715));c.st(k.oil(.9),T(L['xW']+.0195,yw,.425))
    fp=k.plate(rrect(yw-.067,-.045,yc+.087,.045,.014),.020,'green',(),.003,0);c.st(fp,T(L['xW'],0,0)@YZ@Rx(-pi/2))
    for y in(yw-.050,yc+.070):
        for q in(-.030,.030):c.st(k.bolt(.0085,'brass'),T(L['xW']+q,y,.0195))
def oldham(c):
    k=c.k;b=c.b;L=c.L;x=L['xOld'];R=.056;s=.0075
    seg=lambda a0:clean([(R*cos(t),R*sin(t)) for t in np.linspace(a0+asin(s/R),a0+pi-asin(s/R),24)])
    def hub():
        P=[(b.lathe([(.018,.0135),(R-.002,.0135),(R,.0150),(R,.0205),(R-.002,.0220),(.036,.0230),(.033,.026),(.032,.046),(.030,.048),(.018,.048),(.018,.0135)],'brass',44),T())]
        for a in(0,pi):P.append((k.plate(seg(a),.0065,'brass',(),.0008,.0072),T()))
        for a in(.6,.6+pi):P.append((k.screw(.0045,.0025),Rz(a)@T(.0318,0,.036)@Ry(pi/2)))
        for i in range(4):a=tau*i/4+pi/4;P.append((k.screw(.0048,.0028),T(.046*cos(a),.046*sin(a),.0218)))
        return b.join(P)
    h=hub();c.on('S0a',h,x);c.P['S0b'].append((h,T(0,0,x-c.G['ARB']['S0b']['p'][0])@Rz(pi/2)@Rx(pi)))
    rid=lambda:k.plate(rect(-(R-.006),-s+.0003,R-.006,s-.0003),.0060,'steel',(),.0006,.0068)
    c.node('OLD',[(b.lathe([(0,-.0065),(R-.004,-.0065),(R-.002,-.0045),(R-.002,.0045),(R-.004,.0065),(0,.0065)],'steel',44),T()),(rid(),T()),(rid(),Rz(pi/2)@Rx(pi))])
def lockparts(c,name,arbW,arbP,rs,rim,hubR,spokes,pin,mw='brass'):
    """mutilated wheel with locking disc, roller arms ; pinion with locking plate"""
    k=c.k;b=c.b;M=c.G['mut'][name];g=c.G['GEAR'][name];rf=M['rf'];w=g['w'];rin=rf-rim;at=M['at'];s=1 if at>g['at'] else -1
    wh=k.wheel(M['wheel'],w,bore=rs,rin=rin,spokes=spokes,hub=hubR,hubL=w*2.1,sw=(hubR*.62,hubR*.42),ch=0,fil=.02,screws=6,rr=(rf-.010,rf-.004),m=mw);c.on(arbW,wh,g['at'])
    # locking disc : ring on spacers
    ro=min(hypot(*p) for p in M['disc']);r0=min(M['RL']-.045,ro-.012);rb=(max(rin,r0)+min(rf,ro))/2+.0
    wd=M['w'];dm=k.plate(M['disc'],wd,'steel',[circ(r0,64)],.0006);c.on(arbW,dm,at)
    sp0=g['at']+s*w/2;sp1=at-s*wd/2;ln=abs(sp1-sp0);sp=k.tube(.0085,.003,ln,'brass',12,-ln/2);n=8
    for i in range(n):
        a=tau*(i+.5)/n+M['ang'][0];x,y=rb*cos(a),rb*sin(a);z=c.G['ARB'][arbW]['p'][0]
        c.P[arbW].append((sp,T(x,y,(sp0+sp1)/2-z)));c.P[arbW].append((k.screw(.0065,.0032),T(x,y,at+s*wd/2-z)@(Matrix() if s>0 else Rx(pi))));c.P[arbW].append((k.screw(.0065,.0032),T(x,y,g['at']-s*w/2-z)@(Rx(pi) if s>0 else Matrix())))
    # roller arms on the outer face of the disc
    z=c.G['ARB'][arbW]['p'][0];ta=.0075;za=at+s*(wd/2+.0020+ta/2)
    for r in M['roll']:
        q=r['q'];A=r['a'];ra=r0+.010
        o=clean(arc(q,0,M['rho']+M['tip'],-pi*.5,pi*.5,10)+[(q-.03,.0105),(ra+.012,.022),(ra,.022)]+[(ra,-.022),(ra+.012,-.022),(q-.03,-.0105)])
        am=k.plate(o,ta,'steel',(),.0012);c.P[arbW].append((am,Rz(A)@T(0,0,za-z)));c.P[arbW].append((b.cyl(.013,.0030,'steel',16,.0003),Rz(A)@T(ra+.014,0,at+s*(wd/2+.0010)-z)))
        for e in(-.012,.012):c.P[arbW].append((k.screw(.0055,.003),Rz(A)@T(ra+.012,e,za+s*ta/2-z)@(Matrix() if s>0 else Rx(pi))))
        c.P[arbW].append((b.lathe([(0,-wd/2+.0006),(M['rho']-.0008,-wd/2+.0006),(M['rho'],-wd/2+.0014),(M['rho'],wd/2-.0002),(M['rho']-.0008,wd/2+.0006),(0,wd/2+.0006)],'bronze',22),Rz(A)@T(q,0,at-z)));c.P[arbW].append((b.cyl(M['rho']*.55,ta+.006,'steel',14,.0004),Rz(A)@T(q,0,za+s*.001-z)))
    # pinion and plate
    c.gear(pin,bore=.014 if True else 0,rim=None,ch=.0005,m='steel')
    hs=[]
    pl=k.plate(M['plate'],wd-.002,'steel',[circ(.0135,24)],.0006);c.on(arbP,pl,at);zP=c.G['ARB'][arbP]['p'][0];p0=c.G['GEAR'][pin];e0=p0['at']+s*p0['w']/2;e1=at-s*(wd-.002)/2;ln=abs(e1-e0)
    if ln>.0005:c.on(arbP,k.tube(min(.024,M['Ro']*.34),.0138,ln,'brass',24),(e0+e1)/2)
    c.on(arbP,k.tube(M['hub'],.0138,M['hubL'],'brass',24),at+s*((wd-.002)/2+M['hubL']/2))
def mutilated(c):
    k=c.k;L=c.L
    lockparts(c,'M1','S1','IP',L['rS1'],.048,.072,6,'PI1')
    c.shaft('IP',-.748,.272,.014,seg=20);c.gear('W80',bore=.014,rin=.160,spokes=6,hub=.048,hubL=.050,sw=(.028,.019),ch=0,fil=.012);c.gear('PGD',bore=L['rGD'],rim=None,ch=.0005,m='steel')
    for x in(-.455,-.745,.030,.276):c.on('IP',k.collar(.024,.014,.010),x)
    fcoup(c,'IP',-.215,.014,.040)
    lockparts(c,'M3','S1','J',L['rS1'],.044,.060,5,'PJ3')
    c.shaft('J',-4.232,-2.903,.014,seg=20)
    for x in(-3.060,-4.112):c.on('J',k.collar(.024,.014,.010),x)
    fcoup(c,'J',-3.36,.014,.040)
    c.gear('WJ',bore=.014,rin=.110,spokes=5,hub=.040,hubL=.030,sw=(.024,.017),ch=0,fil=.010);c.gear('PTS',bore=L['rTS'],rin=.078,spokes=5,hub=.044,hubL=.034,sw=(.022,.015),ch=0,fil=.008)
    lockparts(c,'M2','S1','O2',L['rS1'],.042,.058,5,'PO2')
def chaindrive(c):
    k=c.k;b=c.b;L=c.L;xv,ya,yb,zt=L['xV2'],L['YL3'],L['yV2b'],L['zV2t'];z1,z2=L['zHK1'],L['zHK2']
    c.shaft('O2',-2.868,-2.476,.014);c.gear('O2W',bore=.014,rin=.126,spokes=5,hub=.042,hubL=.036,sw=(.024,.016),ch=0,fil=.010);c.gear('L2P',bore=.014,rim=None,ch=.0005,m='steel')
    c.shaft('L2',-2.868,-2.476,.014);c.gear('L2W',bore=.014,rin=.100,spokes=5,hub=.038,hubL=.034,sw=(.022,.015),ch=0,fil=.008);c.gear('L3P',bore=.014,rim=None,ch=.0005,m='steel')
    c.shaft('L3',-4.283,-2.476,.014);fcoup(c,'L3',-3.36,.014,.040);c.bev('BC1',.014,hub=.030,hubL=.016,back=.5);c.on('L3',k.collar(.024,.014,.010),-4.112)
    c.bev('BC2',.013,hub=.024,hubL=.014,back=.4);c.shaft('V2a',.398,z1-.030,.013);c.on('V2a',k.collar(.022,.013,.010),.832)
    # yokes : pins along local x ; fork axis z, pin centre at z=0, body below
    def yoke(up,r):
        o=lambda q:clean(arc(0,0,.0125,0,pi,14)+[(-.0125,-.012),(-.0100,-.0235),(-.0100,-.031),(.0100,-.031),(.0100,-.0235),(.0125,-.012)])
        P=[]
        for q in(-.0245,.0245):P.append((k.plate(o(1),.0075,'steel',[circ(.0052,14)],.001),T(q,0,0)@YZ));P.append((k.screw(.0075,.0030),T(q*1.155,0,0)@(Ry(pi/2) if q>0 else Ry(-pi/2))))
        P.append((k.plate(rrect(-.0282,-.0105,.0282,.0105,.006),.0095,'steel',(),.0012,-.036),T()));P.append((b.lathe([(0,-.066),(r+.007,-.066),(r+.009,-.064),(r+.009,-.040),(r+.006,-.034),(0,-.034)],'steel',24),T()));P.append((k.screw(.004,.002),T(0,r+.0088,-.053)@Rx(-pi/2)))
        return b.join(P)
    yk=yoke(1,.013);zero=c.G['ARB']
    c.P['V2a'].append((yk,T(0,0,z1-zero['V2a']['p'][2])));c.P.setdefault('V2b',[]).append((yk,T(0,0,z2-zero['V2b']['p'][2])@Rx(pi)))
    H=math.dist((ya,z1),(yb,z2));c.node('V2m',[(yk,Rx(pi)),(yk,T(0,0,H)),(b.cyl(.012,H-.08,'steel',18,.001,z0=.04),T())]+[(b.lathe([(.012,-.006),(.018,-.005),(.019,0),(.018,.005),(.012,.006)],'gilt',24),T(0,0,H/2))])
    sp=b.join([(b.box(.020,.020,.020,'bronze',.003),T()),(b.cyl(.0052,.048,'steel',14,.0005),Ry(pi/2)),(b.cyl(.0052,.048,'steel',14,.0005),Rx(pi/2)),(b.lathe([(.0052,-.0125),(.008,-.0125),(.008,.0125),(.0052,.0125)],'bronze',16),Ry(pi/2)),(b.lathe([(.0052,-.0125),(.008,-.0125),(.008,.0125),(.0052,.0125)],'bronze',16),Rx(pi/2))])
    b.node('F.HK1',sp);b.node('F.HK2',sp)
    c.shaft('V2b',z2+.034,zt-.034,.012);c.bev('BC3',.012,hub=.023,hubL=.014,back=.4);c.bev('BC4',.012,hub=.023,hubL=.014,back=.4);c.shaft('YS',.456,yb-.034,.012)
    c.on('V2b',k.collar(.021,.012,.010),1.658);c.on('YS',k.collar(.021,.012,.010),.665)
    # half coupling towards E : disc with four bolts, face at y=.44
    P=[(b.lathe([(.012,.0405),(.018,.0405),(.0200,.0385),(.0200,.018),(.0235,.0155),(.032,.0150),(.034,.013),(.034,.0025),(.032,.0004),(.012,.0004)],'steel',32),T())]
    for i in range(4):a=tau*i/4+.4;P.append((k.bolt(.0042,'brass'),T(.0268*cos(a),.0268*sin(a),.0148)))
    for m,M in P:c.on('YS',m,.440);c.P['YS'][-1]=(m,T(0,0,.440-zero['YS']['p'][1])@M)
    # standard behind the vertical shaft
    yc=ya+.15;B=lambda z0,z1_,r0,r1:b.lathe([(0,z0),(r0,z0),(r1,z1_),(0,z1_)],'green',28)
    c.st(b.lathe([(0,0),(.085,0),(.085,.016),(.078,.024),(.070,.028),(.070,.040),(.052,.058),(.040,.066),(.040,.076),(.034,.084),(0,.084)],'green',40),T(xv,yc,0));c.st(k.fluted(.030,1.70-.10,'green',12,0),T(xv,yc,.08));c.st(b.lathe([(.028,-.006),(.034,-.005),(.036,0),(.034,.005),(.028,.006)],'gilt',30),T(xv,yc,.10))
    c.st(b.lathe([(0,0),(.030,0),(.032,.008),(.042,.020),(.046,.028),(.046,.040),(.040,.046),(0,.046)],'green',30),T(xv,yc,1.66));c.st(k.finial(.5),T(xv,yc,1.766))
    for i in range(4):a=pi/4+pi/2*i;c.st(k.bolt(.009,'brass'),T(xv+.070*cos(a),yc+.070*sin(a),.0225))
    def arm(y1,R=.028,t=.026):
        ln=yc-y1
        def f(X,Y):return sunion(.02,sd_disc(X,Y,(0,ln),.040),sd_disc(X,Y,(0,0),R),sd_cap(X,Y,(0,ln),(0,0),.022,.016))
        return k.memo(('varm',round(ln,4),R,t),lambda:k.cast(f,(-.06,-.06,.06,ln+.06),t,'green',.003,.0005,.003,holes=[circ(R*.74,24),circ(.029,28,0,ln)],line=(.006,.0013)))
    for z,y1,r,R in((.405,ya,.013,.028),(.800,ya,.013,.028),(1.628,yb,.012,.027)):
        c.st(arm(y1,R),T(xv,y1,z));c.st(b.lathe([(r,-.017),(R*.70,-.017),(R*.76,-.015),(R*.76,.015),(R*.70,.017),(r,.017),(r,-.017)],'bronze',28),T(xv,y1,z));c.st(k.collar(.043,.029,.020,'brass'),T(xv,yc,z-.024));c.st(k.oil(.7),T(xv+.0215,y1,z+.013))
    c.st(b.lathe([(0,-.020),(.018,-.020),(.020,-.018),(.020,0),(0,0)],'bronze',24),T(xv,ya,.396))
    # two rods carrying the bearings of the top shaft
    x1=.064
    c.st(k.plate(rrect(-x1-.026,-.030,x1+.026,.030,.014),.062,'green',(),.004),T(xv,yc,1.736));
    for q in(-x1,x1):
        c.st(b.cyl(.0105,yc-.475,'steel',18,.001,z0=.0),T(xv+q,.485,zt)@AY);c.st(b.lathe([(0,0),(.015,0),(.0165,.002),(.0165,.008),(.012,.012),(0,.013)],'brass',20),T(xv+q,.4855,zt)@Rx(pi/2))
    cb=lambda X,Z:sunion(.012,sd_disc(X,Z,(0,0),.026),sd_disc(X,Z,(-x1,0),.0195),sd_disc(X,Z,(x1,0),.0195),sd_cap(X,Z,(-x1,0),(x1,0),.011))
    cm=k.cast(cb,(-.10,-.04,.10,.04),.024,'green',.003,.0005,.0025,holes=[circ(.0195,24),circ(.0102,18,-x1,0),circ(.0102,18,x1,0)])
    for y in(.705,.525):
        c.st(cm,T(xv,y,zt)@XZ);c.st(b.lathe([(.012,-.016),(.0182,-.016),(.0198,-.014),(.0198,.014),(.0182,.016),(.012,.016),(.012,-.016)],'bronze',28),T(xv,y,zt)@AY);c.st(k.oil(.7),T(xv,y,zt+.025))
        for q in(-x1,x1):c.st(k.screw(.0055,.003),T(xv+q,y,zt+.0190))
def tickcams(c):
    k=c.k;b=c.b;L=c.L;Tp=c.G['TAP'];r=L['rTS']
    c.shaft('TS',-5.118,-3.9265,r,seg=24)
    for x in(-4.585,-4.655,-5.068):c.on('TS',k.collar(.033,r,.012),x)
    for nm,x,col in(('rise',L['xRise'],'s5'),('seat',L['xSeat'],'s3')):
        cm=k.plate(c.G['cams'][nm],.018,'steel',[circ(r,28)]+windows(5,.048,.086,.022,.018,.008),.001);c.on('TS',cm,x);c.on('TS',b.lathe([(r,-.020),(.034,-.020),(.036,-.018),(.036,-.009),(.044,-.009),(.044,.009),(.036,.009),(.036,.018),(.034,.020),(r,.020)],'brass',36),x)
        for q in(-.0145,.0145):c.on('TS',k.screw(.004,.002),x,0);c.P['TS'][-1]=(k.screw(.004,.002),T(.0355,0,x+q-c.G['ARB']['TS']['p'][0])@Ry(pi/2))
        c.on('TS',k.tube(.0475,.0442,.0184,col,40),x)
        # tappet : origin at the butt end, rod along +y
        ln=Tp['len'];rho=Tp['rho'];fk=k.plate(clean([(-.0150,-.0225),(-.0150,.0)]+arc(0,0,.0075,pi,0,1)[:0]+[(-.0150,.009),(-.0075,.009),(-.0075,-.0150),(.0075,-.0150),(.0075,.009),(.0150,.009),(.0150,-.0225)]),.018,'brass',(),.0015)
        P=[(b.cyl(.010,ln-.0205,'steel',20,.0012),T(0,(ln-.0205)/2,0)@Rx(pi/2)),(fk,T(0,ln,0)),(b.cyl(.0042,.034,'steel',12,.0005),T(0,ln,0)@Ry(pi/2))]
        for e in(1,-1):P.append((k.screw(.0062,.0022),T(e*.0150,ln,0)@Ry(e*pi/2)))
        P.append((k.collar(.0165,.010,.008,col),T(0,.008,0)@Rx(pi/2)));c.node('t'+nm,P)
        b.node('F.t'+nm+'R',k.memo('trol',lambda:b.lathe([(.0043,-.0068),(rho-.001,-.0068),(rho,-.0058),(rho,.0058),(rho-.001,.0068),(.0043,.0068),(.0043,-.0068)],'steel',26)))
    # guide block with two bores and its foot
    xa,xb=L['xSeat'],L['xRise'];xm=(xa+xb)/2;h=.55
    def gb(X,Z):
        d=sunion(.02,sd_disc(X,Z,(xa,h),.028),sd_disc(X,Z,(xb,h),.028),sd_cap(X,Z,(xa,h),(xb,h),.014),sd_curve(X,Z,[(xa,h),(xa+.012,.30),(xa-.004,.03)],.013,.024),sd_curve(X,Z,[(xb,h),(xb-.012,.30),(xb+.004,.03)],.013,.024),sd_box(X,Z,xa-.035,-.02,xb+.030,.034,.006),sd_cap(X,Z,(xa+.01,.28),(xb-.01,.28),.010));return np.maximum(d,-Z)
    for y in(.436,.492):
        c.st(k.memo('gblk',lambda:k.cast(gb,(xa-.07,-.01,xb+.07,h+.05),.022,'green',.003,.0005,.003,holes=[circ(.0185,22,xa,h),circ(.0185,22,xb,h)],line=(.0062,.0013))),T(0,y,0)@XZ)
        for x in(xa,xb):c.st(k.memo('gbb',lambda:b.lathe([(.0102,-.0138),(.0172,-.0138),(.0188,-.012),(.0188,.012),(.0172,.0138),(.0102,.0138),(.0102,-.0138)],'bronze',26)),T(x,y,h)@AY)
    c.st(k.plate(rrect(xa-.045,.436-.030,xb+.028,.492+.030,.012),.018,'green',(),.003,0),T())
    for x in(xa-.032,xb+.016):
        for y in(.418,.510):c.st(k.bolt(.0075,'brass'),T(x,y,.0175))
def bail(c):
    k=c.k;b=c.b;L=c.L;B=c.G['BAIL'];xb,xc=L['xBail'],L['xBC'];r=L['rS1'];Py,Pz=B['P'];a,br=B['a'],B['b'];wr=B['w0']-B['fD']
    cm=k.plate(c.G['cams']['bail'],.018,'steel',[circ(r,28)]+windows(6,.062,.190,.030,.026,.014),.0012);c.on('S1',cm,xc);c.on('S1',b.lathe([(r,-.024),(.040,-.024),(.042,-.022),(.042,-.009),(.058,-.009),(.058,.009),(.042,.009),(.042,.0095),(r,.0095)],'brass',40),xc);c.on('S1',k.tube(.200,.197,.0186,'s0',56),xc)
    # lever (drawn in y-z about P, arm along -y)
    Rl=(br*cos(wr),br*sin(wr))
    def lv(Y,Z):return sunion(.014,sd_disc(Y,Z,(0,0),.024),sd_curve(Y,Z,[(0,0),(-a*.5,.012),(-a,0)],.0175,.0105),sd_cap(Y,Z,(0,0),Rl,.016,.0105),sd_disc(Y,Z,(-a,0),.0135),sd_disc(Y,Z,Rl,.0125))
    lm=k.cast(lv,(-a-.04,-.06,.06,.12),.0125,'green',.003,.0005,.002,holes=[circ(.0116,20),circ(.0057,14,-a,0),circ(.0050,14,*Rl)],line=(.0045,.0011));P=[(lm,YZ),(k.tube(.0185,.0116,.030,'brass',24),AX),(b.cyl(.0055,.026,'steel',14,.0006),T(0,-a,0)@AX),(b.cyl(.0050,.052,'steel',14,.0006),T(-.020,*Rl)@AX),(k.screw(.0085,.003),T(.0063,*Rl)@Ry(pi/2)),(k.tube(.0085,.0050,.0165,'brass',16),T(-.0150,*Rl)@AX)]
    c.node('bL',P);b.node('F.bR',b.lathe([(.0052,-.0075),(B['rho']-.001,-.0075),(B['rho'],-.0065),(B['rho'],.0065),(B['rho']-.001,.0075),(.0052,.0075),(.0052,-.0075)],'bronze',26))
    # link : origin at the lever pin, up local z
    l=B['l'];o=clean(arc(0,0,.0115,pi,tau,12)+[(.0070,.016),(.0070,l-.016)]+arc(0,l,.0115,0,pi,12)+[(-.0070,l-.016),(-.0070,.016)]);lk=k.plate(o,.0048,'steel',[circ(.0057,14),circ(.0057,14,0,l)],.0008);P=[(lk,T(q,0,0)@YZ) for q in(-.0105,.0105)]+[(b.cyl(.0055,.0290,'steel',14,.0006),AX)]
    for q in(1,-1):P.append((k.screw(.0082,.0024),T(q*.0140,0,0)@Ry(q*pi/2)))
    c.node('bK',P)
    # pushrod : origin at the foot pin
    zt=4.172-B['zF0'];P=[(b.lathe([(0,-.013),(.0065,-.013),(.0070,-.012),(.0070,.012),(.0070,.026),(.0130,.034),(.0150,.040),(.0150,.050),(.0120,.056),(.0100,.060),(0,.060)],'steel',24),T()) ,(b.cyl(.0100,zt-.038,'steel',20,.001,z0=.038),T()),(b.cyl(.0055,.0305,'steel',14,.0006),AX),(k.tube(.0225,.0100,.012,'brass',30),T(0,0,.0615+.006))]
    P[0]=(b.join([(b.lathe([(0,.016),(.0120,.016),(.0150,.022),(.0150,.037),(.0130,.042),(0,.042)],'steel',24),T()),(k.plate(clean(arc(0,0,.0115,pi,tau,12)+[(.0115,.022),(-.0115,.022)]),.0150,'steel',[circ(.0056,14)],.0012),YZ)]),T())
    for q in(1,-1):P.append((k.screw(.0082,.0024),T(q*.0148,0,0)@Ry(q*pi/2)))
    P.append((b.lathe([(.010,-.005),(.0145,-.005),(.0155,-.003),(.0155,.003),(.0145,.005),(.010,.005)],'s0',24),T(0,0,.62)));P.append((b.lathe([(0,-.004),(.0125,-.004),(.0135,-.002),(.0135,.006),(.008,.012),(0,.014)],'gilt',24),T(0,0,zt)))
    c.node('bRod',P)
    # pivot standard of the lever
    c.standard(xb+.036,[(Py,Pz,.011,.030,'n')],Py-.075,Py+.075,t=.026,zb=.10);c.st(b.lathe([(0,-.0352),(.0112,-.0352),(.0112,.024),(0,.024)],'steel',20),T(xb+.020,Py,Pz)@AX);c.st(k.screw(.016,.005),T(xb-.0152,Py,Pz)@Ry(-pi/2))
    # rod guides : lowest on the third plate, the others on arms from the tower column
    yT=L['yTP']+.012;Y1=L['Y1']
    def g0(X,Y):return np.maximum(sunion(.018,sd_disc(X,Y,(xb,Y1),.027),sd_curve(X,Y,[(xb,Y1),(xb+.012,.64),(5.500,yT+.008)],.015,.026),sd_box(X,Y,5.434,yT,5.538,yT+.014,.004)),yT-Y)
    c.st(k.cast(g0,(5.40,.57,5.57,.75),.026,'green',.003,.0005,.003,holes=[circ(.0175,22,xb,Y1)]),T(0,0,.95));bb=b.lathe([(.0102,-.018),(.0165,-.018),(.0180,-.016),(.0180,.016),(.0165,.018),(.0102,.018),(.0102,-.018)],'bronze',26);c.st(bb,T(xb,Y1,.95))
    for x in(5.4485,5.524):c.st(k.bolt(.0058,'brass'),T(x,yT+.0130,.95)@Rx(-pi/2))
    cx,cy=5.97,.77
    def g1(X,Y):return sunion(.02,sd_disc(X,Y,(xb,Y1),.027),sd_disc(X,Y,(cx,cy),.060),sd_curve(X,Y,[(cx,cy),(5.72,.752),(xb,Y1)],.030,.014))
    am=k.cast(g1,(5.40,.62,6.06,.86),.028,'green',.004,.0006,.0035,holes=[circ(.0175,22,xb,Y1),circ(.0375,36,cx,cy)],line=(.0062,.0014));cl=b.lathe([(.0375,-.026),(.048,-.026),(.050,-.024),(.050,.024),(.048,.026),(.0375,.026),(.0375,-.026)],'brass',36)
    for z in(2.06,3.06,4.06):
        c.st(am,T(0,0,z));c.st(bb,T(xb,Y1,z));c.st(cl,T(cx,cy,z));c.st(k.oil(.7),T(xb+.0,Y1+.022,z+.014))
def qa(c):
    k=c.k;b=c.b;L=c.L;Q=c.G['QA'];x=Q['x'];y,z=Q['y'],Q['z'];xb=L['xBail'];yT=L['yTP']+.012
    # lever on a short rocking shaft (origin at the shaft, blade up); arm at x, lever at x+.085
    xl=.085;xo=.0155;H=.40
    P=[(b.cyl(.0085,.150,'steel',18,.001),T(.0425,0,0)@AX)]
    def bl(Y,Z):return sunion(.010,sd_disc(Y,Z,(0,0),.0185),sd_curve(Y,Z,[(0,0),(0,.2),(0,H-.07)],.0125,.0075))
    P.append((k.cast(bl,(-.04,-.04,.04,H),.010,'steel',.0025,.0005,.0015,holes=[circ(.0085,16)]),T(xl,0,0)@YZ));P.append((b.lathe([(0,H-.085),(.0078,H-.085),(.0078,H-.065),(.0115,H-.060),(.0115,H-.054),(.0082,H-.048),(.0100,H-.02),(.0105,H+.01),(.0078,H+.030),(0,H+.030)],'brass',22),T(xl,0,0)));P.append((k.knob(.019),T(xl,0,H+.052)))
    h=Q['h'];P.append((k.plate(clean(arc(0,0,.0155,pi,tau,14)+[(.0105,h-.012)]+arc(0,h,.0105,0,pi,12)+[(-.0105,h-.012)]),.010,'steel',[circ(.0085,16)],.0012),YZ));P.append((b.cyl(.0048,.030,'steel',12,.0005),T(0,0,h)@AX))
    for q in(.020,.100 if False else .112):P.append((k.collar(.0155,.0085,.008),T(q-.0,0,0)@AX))
    hz=Q['Rq']+.0285;P+=[(b.lathe([(.0031,hz),(.0070,hz),(.0078,hz+.001),(.0078,hz+.030),(.0070,hz+.031),(.0031,hz+.031)],'brass',18),T(xl+xo,0,0)),(b.box(.0160,.0110,.0120,'brass',.001),T(xl+.0080,0,hz+.012)),(k.screw(.0032,.0018),T(xl-.0050,0,hz+.012)@Ry(-pi/2))]
    c.node('qL',P)
    ped=lambda Y,Z:np.maximum(sunion(.015,sd_disc(Y,Z,(y,z),.021),sd_cap(Y,Z,(y,z),(y,.11),.012,.026),sd_box(Y,Z,y-.040,.095,y+.040,.118,.004)),.098-Z)
    pm=k.cast(ped,(y-.07,.09,y+.07,z+.04),.018,'green',.0025,.0005,.0025,holes=[circ(.0150,20,y,z)])
    for xx in(x+.044,x+.130):c.st(pm,T(xx,0,0)@YZ);c.st(k.memo('qpb',lambda:k.tube(.0152,.0087,.024,'bronze',22)),T(xx,y,z)@AX)
    for yy in(y-.030,y+.030):
        for xx in(x+.044,x+.130):c.st(k.bolt(.0050,'brass'),T(xx,yy,.1175))
    # quadrant with two notches, spring plunger on the lever, sign
    q=Q;Rq=q['Rq'];xq=x+xl+xo
    def qd(Y,Z):
        X_,Z_=Y-y,Z-z;rr=np.hypot(X_,Z_);an=np.arctan2(X_,Z_);d=np.maximum(np.abs(rr-(Rq-.0075))-.0075,np.abs(an)*Rq-.46*Rq)
        d=smin(d,sd_poly(Y,Z,[(y+Rq*sin(-.44)*.95,z+Rq*cos(.44)*.95),(y-.058,.150),(y-.050,.104)],.0055,.0085),.008);d=smin(d,sd_poly(Y,Z,[(y+Rq*sin(.44)*.95,z+Rq*cos(.44)*.95),(y+.058+.02,.150),(y+.055+.02,.104)],.0055,.0085),.008)
        for s in(-1,1):d=smax(d,-(np.hypot(X_-q['Rn']*sin(s*q['amp']),Z_-q['Rn']*cos(q['amp']))-q['rn']-.0004),.0006)
        return np.maximum(d,.0985-Z)
    c.st(k.cast(qd,(y-.12,.09,y+.13,z+Rq+.02),.0055,'brass',.0018,.00025,.0010),T(xq,0,0)@YZ)
    for yy in(y-.050,y+.075):c.st(b.box(.030,.026,.008,'brass',.0015),T(xq+.006,yy,.102));c.st(k.bolt(.0048,'brass'),T(xq+.013,yy,.1058))
    rp=.0060;c.node('qP',[(b.lathe([(0,-.0055),(rp-.0008,-.0055),(rp,-.0045),(rp,.0045),(rp-.0008,.0055),(0,.0055)],'steel',20),T(xl+xo,0,0)@AX),(b.cyl(.0022,.0205,'steel',10,.0003),T(xl+xo,0,0)@AX)]+[(k.plate(clean(arc(0,0,.0052,pi,tau,10)+[(.0052,.013),(-.0052,.013)]),.0025,'brass',(),.0005),T(xl+xo+e,0,0)@YZ) for e in(-.0078,.0078)]+[(b.box(.0180,.0090,.0060,'brass',.001),T(xl+xo,0,.0145)),(b.cyl(.0030,.034,'steel',12,.0004,z0=.016),T(xl+xo,0,0))])
    c.st(k.memo('sgnp',lambda:b.lathe([(0,-.006),(.022,-.006),(.023,.003),(.020,.007),(.009,.011),(.0065,.018),(.0060,.050),(.0075,.054),(.0075,.062),(0,.066)],'brass',24)),T(x+.215,y+.0065,.104));Ms=T(x+.215,y+.004,.170)@Rx(pi/2-.55)
    c.st(k.plate(rrect(-.066,-.030,.066,.030,.010),.006,'brass',(),.0012),Ms);c.st(k.plate(rrect(-.062,-.026,.062,.026,.008),.0012,'enamel',(),.0003),Ms@T(0,0,.0034));c.st(k.text('ANSWER',.0155,'black',.0004),Ms@T(0,.0125,.0040));c.st(k.text('QUESTION',.0155,'black',.0004),Ms@T(0,-.0125,.0040));c.st(k.flat(rect(-.052,-.0005,.052,.0005),[],'red'),Ms@T(0,0,.0043))
    for s in(-1,1):c.st(k.screw(.0024,.0014),Ms@T(s*.0570,0,.0040))
    # rod along y : origin at the front pin, forked at both ends (the cheeks stand beside the arms, the block behind them)
    y1=Q['ry'];ln=y1-y;fk=k.plate(clean([(-.0125,-.0150),(.0125,-.0150),(.0345,-.0085),(.0345,.0085),(.0125,.0140),(.0052,.0140),(.0052,-.0092),(-.0052,-.0092),(-.0052,.0140),(-.0125,.0140)]),.0075,'brass',(),.001);bk=b.box(.0285,.0130,.0170,'brass',.0015)
    pr=[(b.cyl(.0062,ln-.076,'steel',16,.0008,z0=.038),AY),(b.lathe([(.0062,-.005),(.0105,-.005),(.0112,-.003),(.0112,.003),(.0105,.005),(.0062,.005)],'s4',20),T(0,.30,0)@AY)]
    for M in(Matrix(),T(0,ln,0)@Rz(pi)):
        pr+=[(fk,M@T(.0105,0,0)@YZ),(fk,M@T(-.0105,0,0)@YZ),(bk,M@T(0,.0375,0)),(b.lathe([(.0062,0),(.0105,0),(.0105,.010),(.0092,.012),(.0062,.012)],'steel',18),M@T(0,.044,0)@AY)]
        for q in(1,-1):pr.append((k.screw(.0040,.002),M@T(q*.01425,.0290,0)@Ry(q*pi/2)))
    c.node('qR',pr)
    for yy in(-.30,.12,.49):
        zt=Q['zr'];c.st(b.lathe([(0,.098),(.026,.098),(.027,.102),(.024,.108),(.010,.113),(.0075,.120),(.0065,zt-.030),(.0085,zt-.016),(.0085,zt-.010),(0,zt-.010)],'green',24),T(x,yy,0));c.st(k.memo('qey',lambda:b.lathe([(.0064,-.010),(.0120,-.010),(.0132,-.008),(.0132,.008),(.0120,.010),(.0064,.010),(.0064,-.010)],'bronze',22)),T(x,yy,zt)@AY)
    # rocker : origin at its pivot
    dn,up=Q['dn'],Q['up']
    def rk(Y,Z):return sunion(.010,sd_disc(Y,Z,(0,0),.0165),sd_curve(Y,Z,[(0,-dn),(.004,-dn*.5),(0,0)],.0070,.0110),sd_curve(Y,Z,[(0,0),(.004,up*.5),(0,up)],.0110,.0070),sd_disc(Y,Z,(0,-dn),.0090),sd_disc(Y,Z,(0,up),.0090))
    c.node('qK',[(k.cast(rk,(-.04,-dn-.03,.04,up+.03),.0075,'steel',.0025,.0005,.0012,holes=[circ(.0078,16)]),YZ),(b.cyl(.0046,.0300,'steel',12,.0005),T(0,0,-dn)@AX),(b.cyl(.0046,.0140,'steel',12,.0005),T(-.0032,0,up)@AX),(k.screw(.0075,.0025),T(.00370,0,up)@Ry(pi/2)),(k.tube(.0125,.0079,.018,'brass',18),AX)])
    c.st(b.box(.012,.066,.040,'green',.003),T(x+.0285,yT+.0310,Q['rz']));c.st(b.cyl(.0075,.050,'steel',16,.0008),T(x+.0095,y1,Q['rz'])@AX);c.st(k.screw(.0105,.0035),T(x-.0135,y1,Q['rz'])@Ry(-pi/2))
    for q in(-.011,.011):c.st(k.bolt(.0050,'brass'),T(x+.0285,L['yTP']-.0120,Q['rz']+q)@Rx(pi/2))
    # prop bolt : origin at the rocker pin height, fork end toward +y under the collar of the rod (when d is up)
    zb=Q['zb'];dx=xb-x;yo=y1-L['Y1']+Q['bm']
    uf=k.plate(clean([(-.0165,-.0215),(-.0165,.016),(-.0115,.016),(-.0115,.0)]+arc(0,0,.0115,pi,tau,14)[1:-1]+[(.0115,0),(.0115,.016),(.0165,.016),(.0165,-.0215)]),.012,'steel',(),.0012)
    yk=k.plate(clean([(-.0115,-.0160),(.0115,-.0160),(.0115,.0150),(.0052,.0150),(.0052,-.0090),(-.0052,-.0090),(-.0052,.0150),(-.0115,.0150)]),.006,'brass',(),.0008)
    c.node('qB',[(uf,T(dx,0,0)),(b.box(.0160,.160,.0120,'steel',.0012),T(dx,-.1000,0)),(yk,T(dx+.0110,yo,0)@YZ)]+[(k.screw(.0038,.0022),T(dx+.0126,yo+q,-.0125)@Ry(pi/2)) for q in(-.0065,.0065)])
