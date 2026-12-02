# F_tower.py : weight tower, winding drum, step-up train with epicyclic, flywheel, governor, brakes, levers, dial
from F_lib import *
def build(c):
    frames(c);train(c);epicyclic(c);flywheel(c);drum(c);vertical(c);bed(c);tower(c);weight(c);governor(c);brake(c);dial(c);crank(c)
# ---------------------------------------------------------------- helpers
def fr(c,y):return T(0,y,0)@XZ                 # front-view drawing at depth y
def ybear(c,x,z,y,r,R,w,**kw):c.st(c.bearing(r,R,w,**kw),T(x,y,z)@XZ)
def frames(c):
    k=c.k;L=c.L;A1,A2,A4=L['A1'],L['A2'],L['A4'];xD,zD,zH=L['xD'],L['Z1'],L['zDH']
    # --- front plate
    def fp(X,Z):
        ring=np.abs(np.hypot(X-A4[0],Z-A4[1])-.2145)-.0275;hub=sd_disc(X,Z,A4,.052);d=sunion(.02,ring,hub)
        for a in(90,210,330):
            t=math.radians(a);d=smin(d,sd_cap(X,Z,(A4[0]+.03*cos(t),A4[1]+.03*sin(t)),(A4[0]+.2*cos(t),A4[1]+.2*sin(t)),.017,.013),.016)
        st=sunion(.03,sd_curve(X,Z,[(5.375,.13),(5.398,.45),(5.412,.80),(5.462,1.12)],.036,.026),sd_curve(X,Z,[(6.125,.13),(6.075,.45),(5.985,.82),(5.815,1.12)],.036,.026),
            sd_curve(X,Z,[A1,(A2[0]+.004,.80),A2],.026,.020),sd_curve(X,Z,[A2,(5.715,1.03),(5.69,1.09)],.020,.018),
            sd_curve(X,Z,[(5.40,.50),(5.56,.565),A1,(5.96,.565),(6.075,.50)],.019),sd_box(X,Z,5.31,.095,6.19,.158,.02))
        st=sunion(.02,st,sd_cap(X,Z,(xD,zD),(5.40,zD-.02),.017),sd_cap(X,Z,(xD,zH),(5.41,zH-.03),.017),sd_cap(X,Z,(xD,zH),(5.235,zH),.016,.012),sd_cap(X,Z,(5.99,.80),(6.045,.862),.018,.016),sd_cap(X,Z,(5.415,.86),(5.428,.935),.02,.016))
        d=smin(d,st,.03)
        for p,r in((A1,.056),(A2,.042),((xD,zD),.028),((xD,zH),.028),((6.045,.862),.021),((5.428,.935),.021)):d=smin(d,sd_disc(X,Z,p,r),.012)
        return d
    hs=[circ(.038,28,*A4),circ(.040,28,*A1),circ(.028,24,*A2),circ(.019,20,xD,zD),circ(.019,20,xD,zH)]
    c.st(k.cast(fp,(5.22,.07,6.25,1.60),.036,'green',.005,.0009,.0045,holes=hs,line=(.0085,.0018)),fr(c,L['yFP']))
    # --- rear plate (with the neck that carries the governor)
    SP,B,zg=c.G['GOV']['SP'],c.G['BRK']['B'],L['zGov'];GH=(c.G['GOV']['H'][0],c.G['GOV']['zH'])
    def rp(X,Z):
        d=sunion(.03,sd_disc(X,Z,A4,.062),sd_curve(X,Z,[(5.375,.13),(5.40,.40),(5.46,.80),(5.585,1.27)],.036,.028),sd_curve(X,Z,[(6.10,.13),(6.05,.40),(5.91,.82),(5.66,1.27)],.036,.028),
            sd_curve(X,Z,[(5.40,.50),(5.56,.575),A1,(5.94,.575),(6.04,.50)],.022),sd_curve(X,Z,[(5.452,.78),(5.62,.845),(5.75,.865),(5.915,.80)],.017),sd_box(X,Z,5.31,.095,6.17,.158,.02),
            sd_curve(X,Z,[A4,(A4[0],1.55),(A4[0],1.80),(A4[0],1.975),(5.575,2.06),GH],.036,.020),sd_cap(X,Z,(5.86,.955),B,.024,.020),sd_cap(X,Z,(A4[0],1.72),SP,.022,.018),sd_cap(X,Z,(5.425,.53),(xD,zD),.022,.018))
        for p,r in((A1,.078),(A4,.056),((xD,zD),.027),(B,.026),(SP,.022),((A4[0],zg),.036),((A4[0],1.792),.030),((A4[0],1.975),.030),(GH,.024)):d=smin(d,sd_disc(X,Z,p,r),.012)
        return d
    hs=[circ(.060,32,*A1),circ(.044,28,*A4),circ(.026,20,A4[0],zg),circ(.018,20,xD,zD)]
    c.st(k.cast(rp,(5.22,.07,6.25,2.25),.036,'green',.005,.0009,.0045,holes=hs,line=(.0085,.0018)),fr(c,L['yRP']))
    # --- third plate behind the drum
    xb_,zb_=L['xBail'],c.G['QA']['zb']
    def tp(X,Z):
        d=sunion(.03,sd_disc(X,Z,A4,.058),sd_curve(X,Z,[(5.60,.13),(5.585,.60),(5.60,1.27)],.032,.026),sd_curve(X,Z,[(5.99,.13),(5.95,.45),(5.85,.85),(5.65,1.27)],.034,.026),
            sd_curve(X,Z,[(5.585,.56),A1,(5.94,.50)],.022),sd_curve(X,Z,[(5.59,.88),(5.70,.93),(5.83,.90)],.016),sd_box(X,Z,5.555,.095,6.05,.158,.02),sd_cap(X,Z,(5.59,.95),(5.462,.95),.026,.022),sd_cap(X,Z,(5.59,zb_),(xb_,zb_),.018,.016),sd_disc(X,Z,(xb_,zb_),.026),sd_cap(X,Z,(5.59,.47),(5.505,.47),.022,.018))
        for p,r in((A1,.048),(A4,.054)):d=smin(d,sd_disc(X,Z,p,r),.012)
        return d
    hs=[circ(.034,24,*A1),circ(.040,28,*A4),rect(xb_-.0083,zb_-.0063,xb_+.0083,zb_+.0063)]
    c.st(k.cast(tp,(5.40,.07,6.12,1.40),.024,'green',.005,.0009,.0035,holes=hs,line=(.0085,.0018)),fr(c,L['yTP']))
    gd_=k.plate(rrect(-.024,-.017,.024,.017,.006),.012,'brass',[rect(-.0083,-.0063,.0083,.0063)],.0015)
    for y_,s_ in((L['yTP']-.018,1),):
        c.st(gd_,T(xb_,y_,zb_)@XZ)
        for q in(-.0165,.0165):
            for w in(-.0105,.0105):c.st(k.screw(.0040,.0022),T(xb_+q,y_-s_*.006,zb_+w)@Rx(s_*pi/2))
    # feet flanges, bolted to the bed
    bo=k.bolt(.010,'brass')
    for y,x0,x1,n in((L['yFP'],5.31,6.19,5),(L['yRP'],5.31,6.17,5),(L['yTP'],5.555,6.05,3)):
        P=[(k.plate(rrect(x0,-.052,x1,.052,.014),.022,'green',(),.004,0),T())]
        for i in range(n):
            for q in(-1,1):P.append((bo,T(x0+.04+(x1-x0-.08)*i/(n-1),q*.036,.021)))
        c.st(c.b.join(P),T(0,y,.098))
    # distance pillars between front and rear plate
    ln=L['yRP']-L['yFP']-.036
    pil=c.b.lathe([(.011,-ln/2),(.022,-ln/2),(.022,-ln/2+.006),(.015,-ln/2+.012),(.013,-ln/2+.03),(.012,-.05),(.016,-.02),(.0185,0),(.016,.02),(.012,.05),(.013,ln/2-.03),(.015,ln/2-.012),(.022,ln/2-.006),(.022,ln/2),(.011,ln/2)],'brass',24)
    for x,z in((5.389,.30),(6.098,.30)):
        c.st(pil,T(x,(L['yFP']+L['yRP'])/2,z)@AY)
        for y,s in((L['yFP']-.018,1),(L['yRP']+.018,-1)):c.st(k.bolt(.0125,'brass'),T(x,y,z)@Rx(s*pi/2))
    # bushes : front plate
    jb=lambda x,z,y,r,R,w,jw=True:c.st(k.memo(('jb',r,R,w,jw),lambda:jbush(c,r,R,w,jw)),T(x,y,z)@XZ)
    jb(*A1,L['yFP'],.016,.040,.040);jb(*A2,L['yFP'],.011,.028,.040);jb(*A4,L['yFP'],.0265,.038,.044,False);jb(xD,zD,L['yFP'],.0105,.019,.040,False);jb(xD,zH,L['yFP'],.0085,.019,.040,False)
    jb(xD,zD,L['yRP'],.0107,.018,.044,False);jb(*A1,L['yRP'],.0385,.060,.044,False);jb(*A4,L['yRP'],.0205,.044,.044);jb(A4[0],zg,L['yRP'],.0105,.026,.044)
    jb(*A1,L['yTP'],.0165,.034,.030);jb(*A4,L['yTP'],.0205,.040,.032)
    # cock for the second arbor
    P1,P2_=(5.428,.935),(6.045,.862)
    def br(X,Z):
        d=sunion(.025,sd_curve(X,Z,[P1,(5.58,.925),(A2[0],A2[1]),(5.92,.885),P2_],.014,.014),sd_disc(X,Z,A2,.034),sd_disc(X,Z,P1,.022),sd_disc(X,Z,P2_,.022));return d
    c.st(k.cast(br,(5.38,.80,6.10,1.02),.016,'brass',.004,.0006,.0025,holes=[circ(.022,24,*A2),circ(.008,14,*P1),circ(.008,14,*P2_)]),fr(c,L['yBR']))
    jb(*A2,L['yBR'],.0095,.022,.018)
    ln2=(L['yBR']-.008)-(L['yFP']+.018);p2=c.b.lathe([(.008,-ln2/2),(.016,-ln2/2),(.016,-ln2/2+.005),(.011,-ln2/2+.01),(.0095,0),(.011,ln2/2-.01),(.016,ln2/2-.005),(.016,ln2/2),(.008,ln2/2)],'brass',20)
    for x,z in(P1,P2_):
        c.st(p2,T(x,(L['yFP']+.018+L['yBR']-.008)/2,z)@AY);c.st(k.bolt(.0085,'blued'),T(x,L['yBR']+.008,z)@Rx(-pi/2));c.st(k.bolt(.0095,'blued'),T(x,L['yFP']-.018,z)@Rx(pi/2))
def jbush(c,r,R,w,jw):
    """bush pressed in a frame: bronze sleeve with flange rings, or ruby in gilt chaton on both faces (axis local z)"""
    k=c.k;b=c.b
    if jw:return k.jewel(r,R+.004,w,3,True)
    h=w/2;return b.lathe([(r,-h),(R+.003,-h),(R+.005,-h+.0015),(R+.005,-h+.004),(R,-h+.005),(R,h-.005),(R+.005,h-.004),(R+.005,h-.0015),(R+.003,h),(r,h),(r,-h)],'bronze',36)
# ---------------------------------------------------------------- the two spur pairs
def train(c):
    k=c.k;L=c.L;b=c.b
    c.gear('G1',bore=.040,rin=.272,spokes=6,hub=.085,hubL=.046,sw=(.042,.026),ch=.0007,fil=.02,screws=0)
    c.gear('P1',bore=.009,rim=None,ch=.0005,m='steel');c.gear('G2',bore=.012,rin=.222,spokes=6,hub=.060,hubL=.040,sw=(.034,.022),ch=.0007,fil=.016)
    c.shaft('A2',-.4745,-.262,.0095);c.shaft('A2',-.445,-.283,.0135);c.on('A2',k.collar(.020,.0135,.010),-.376);c.on('A2',k.tube(.020,.0135,.018,'steel',24),-.300)
    c.gear('P2',bore=.026,rim=None,ch=.0006,m='steel')
    # clicks on the great wheel (front view drawing)
    yc=-.363;N=45;P=[]
    for i in range(3):
        a=tau*i/3+math.radians(32);de=math.radians(28);R_=lambda r,th:(r*cos(th),r*sin(th));pv=R_(.128,de);A_,B_=R_(.0775,.0045),R_(.0868,.0045);dx,dy=A_[0]-pv[0],A_[1]-pv[1];L_=hypot(dx,dy);ux,uy=dx/L_,dy/L_;nx,ny=-uy,ux   # n: outward normal of the line pivot -> nose
        if nx*pv[0]+ny*pv[1]<0:nx,ny=-nx,-ny
        fr_=lambda s,w:(pv[0]+ux*s+nx*w,pv[1]+uy*s+ny*w)
        th0=atan2(uy,ux);o=[A_]+[fr_(L_*.74,.0006),fr_(L_*.5,-.0026),fr_(.014,-.0068)]+[(pv[0]+.0135*cos(q),pv[1]+.0135*sin(q)) for q in np.linspace(th0-.5,th0-tau+.5,14)]+[fr_(.014,.0068),fr_(L_*.5,.0088),fr_(L_*.86,.0086),B_]
        if area2(o)<0:o=o[::-1]
        ck=k.plate(clean(o),.013,'steel',[circ(.005,14,*pv)],.0008);P.append((ck,Rz(a)));P.append((b.cyl(.005,.034,'steel',14,.0008),Rz(a)@T(pv[0],pv[1],-.006)));P.append((k.screw(.0085,.004),Rz(a)@T(pv[0],pv[1],.0075)));P.append((k.tube(.0095,.005,.0100,'brass',18),Rz(a)@T(pv[0],pv[1],-.0115)))
        ft=R_(.176,de);tip=fr_(L_*.55,.0104);c1=bez(ft,(.152,.030),tip,12)
        P.append((b.tube([(x,y,.001) for x,y in c1],.0016,'blued',6),Rz(a)));P.append((b.box(.018,.012,.026,'brass',.0015),Rz(a)@T(ft[0],ft[1],-.0065)@Rz(de)));P.append((k.screw(.005,.003),Rz(a)@T(ft[0],ft[1],.0062)))
    me=b.join(P);c.on('G1',me,yc,0,1)
def epicyclic(c):
    k=c.k;b=c.b;L=c.L;A4=L['A4'];y=L['yEp'];G=c.G['GEAR'];Rp=(18+27)*.0055/2
    ring=k.ringgear(c.outl('RG'),.226,.034,'brass',.0006,72);bo=k.bolt(.0065,'blued');P=[(ring,T())]
    P.append((k.plate(circ(.2425,96),.0165,'brass',[circ(.2065,72)],.0015),T(0,0,.0255-.0005)))         # flange (towards the frame)
    for q in(.2115,.2235):P.append((b.lathe([(q-.0022,-.0165),(q-.0014,-.0188),(q+.0014,-.0188),(q+.0022,-.0165)],'gilt',72),T()))
    for i in range(12):a=tau*(i+.5)/12;P.append((bo,T(.234*cos(a),.234*sin(a),.0168)@Rx(pi)))
    c.st(b.join(P),T(A4[0],y,A4[1])@AY)
    # carrier (node CA) : rear disc, front spider, three pins with jewels, tube to the pinion P2
    def rear(X,Y):
        d=sd_disc(X,Y,(0,0),.052)
        for i in range(3):
            a=tau*i/3;p=(Rp*cos(a),Rp*sin(a));d=smin(d,sd_cap(X,Y,(0,0),p,.036,.030),.05)
        return d
    rd=k.cast(rear,(-.19,-.19,.19,.19),.0125,'gilt',.0035,.0005,.0016,holes=[circ(.020,24)])
    def frt(X,Y):
        d=sd_disc(X,Y,(0,0),.034)
        for i in range(3):
            a=tau*i/3;p=(Rp*cos(a),Rp*sin(a));d=smin(d,sd_cap(X,Y,(0,0),p,.016,.013),.03);d=smin(d,sd_disc(X,Y,p,.026),.012)
        return d
    hs=[circ(.0155,24)]+[circ(.0165,20,Rp*cos(tau*i/3),Rp*sin(tau*i/3)) for i in range(3)]
    fd=k.cast(frt,(-.19,-.19,.19,.19),.0105,'gilt',.003,.0005,.0016,holes=hs)
    c.on('CA',rd,-.4885);c.on('CA',fd,-.5405)
    pin=b.lathe([(0,-.5475),(.0062,-.5475),(.0070,-.5465),(.0070,-.4835),(0,-.4835)],'steel',18);jw=k.jewel(.0070,.0200,.0135)
    for i in range(3):
        a=tau*i/3;x,yy=Rp*cos(a),Rp*sin(a);c.on('CA',pin,0,0);c.P['CA'][-1]=(pin,T(x,yy,-c.G['ARB']['CA']['p'][1]));c.P['CA'].append((jw,T(x,yy,-.5405-c.G['ARB']['CA']['p'][1])@Rx(pi)))
    c.on('CA',k.tube(.026,.0150,.4885-.386,'steel',28,0),-.4885);c.on('CA',k.collar(.034,.026,.007,'brass'),-.4325)
    # planets (one mesh)
    hs=[circ(.0125,14,.044*cos(tau*i/5),.044*sin(tau*i/5)) for i in range(5)]
    pm=k.wheel(c.outl('PL'),G['PL']['w'],bore=.0125,rim='gilt',rr=(.058,.066),holes=hs,ch=.0006);pm=b.join([(pm,T()),(k.tube(.0135,.0072,.0315,'bronze',20),T())])
    for i in range(3):b.node('F.PL%d'%i,pm)
    c.gear('SU',bore=.010,rim=None,ch=.0005,m='steel')
def flywheel(c):
    k=c.k;b=c.b;L=c.L;y=L['yFly'];R=L['RFLY']
    def sp(X,Y):
        d=sd_disc(X,Y,(0,0),.060);rim=np.maximum(np.hypot(X,Y)-.320,.296-np.hypot(X,Y))
        for i in range(6):
            a=tau*i/6;pts=[(r*cos(a+q),r*sin(a+q)) for r,q in((.03,0),(.10,.02),(.17,.10),(.24,.24),(.31,.42))];d=smin(d,sd_poly(X,Y,pts,.020,.0135),.02)
        return smin(d,rim,.022)
    body=k.cast(sp,(-.34,-.34,.34,.34),.030,'green',.0045,.0007,.004,holes=[circ(.034,28)],line=(.0062,.0016))
    h=.041;rim=b.lathe([(.305,-h),(.312,-h-.003),(.328,-h-.003),(.334,-h+.001),(.352,-h+.001),(.358,-h-.003),(R-.004,-h-.003),(R,-h+.001),(R,h-.001),(R-.004,h+.003),(.358,h+.003),(.352,h-.001),(.334,h-.001),(.328,h+.003),(.312,h+.003),(.305,h),(.305,-h)],'green',80,30)
    tyre=b.lathe([(R-.0015,-h+.004),(R+.0000,-h+.005),(R+.0000,h-.005),(R-.0015,h-.004)],'steel',80)
    P=[(body,T()),(rim,T()),(tyre,T())]
    for q in(1,-1):
        P.append((b.lathe([(.3355,q*(h-.0015)),(.3375,q*(h+.001)),(.3485,q*(h+.001)),(.3505,q*(h-.0015))],'gilt',80),T()))
    hub=b.lathe([(.020,-.052),(.040,-.052),(.044,-.049),(.044,-.030),(.052,-.026),(.056,-.018),(.056,.018),(.052,.026),(.044,.030),(.044,.049),(.040,.052),(.020,.052),(.020,-.052)],'brass',40);P.append((hub,T()))
    P.append((b.box(.010,.012,.112,'steel',.001),T(.0215,0,0)))
    for i in range(6):
        a=tau*(i+.5)/6
        for q in(1,-1):P.append((k.screw(.0045,.003),T(.050*cos(a),.050*sin(a),q*.0262)@(Matrix() if q>0 else Rx(pi))))
    c.on('A4',b.join(P),y)
    c.shaft('A4',-.562,-.378,.0135,'steel',22);c.shaft('A4',-.382,.6625,.020,'steel',26)
    c.on('A4',k.finial(.30),-.561,0,1);c.on('A4',b.lathe([(.0135,-.005),(.024,-.005),(.026,-.003),(.026,.003),(.022,.006),(.0135,.006)],'gilt',6,20),-.5535)
    c.on('A4',k.collar(.030,.020,.012),-.092);c.on('A4',k.collar(.030,.020,.012),.545)
    # belt pulley (crowned), belt centre line radius .075
    pu=b.lathe([(.020,-.018),(.030,-.018),(.032,-.016),(.032,-.008),(.058,-.006),(.062,-.016),(.0705,-.016),(.0725,-.012),(.0735,0),(.0725,.012),(.0705,.016),(.062,.016),(.058,.006),(.032,.008),(.032,.016),(.030,.018),(.020,.018)],'brass',56)
    c.on('A4',pu,.010)
    c.bev('BV1',.015,hub=.034,hubL=.019)
def drum(c):
    k=c.k;b=c.b;L=c.L;p=c.G['ARB']['DR']['p'][1];RD,GR,Y0,N0=L['RD'],L['GROOVE'],L['YF0'],L['N0']
    # grooved barrel : helix of the chain (front view angle d -> local angle -d)
    y0,y1=.3225,.5460;na,ny=44,56;v=[];f=[];e=.0250
    for j in range(ny+1):
        y=y0+(y1-y0)*j/ny
        for i in range(na):
            a=tau*i/na;d=-a;t=(y-Y0)/GR-(d/tau+N0);n=round(t);dy=abs(t-n)*GR;tt=Y0+GR*((d/tau+N0)+n)
            r=RD-sqrt(max(0,e*e-dy*dy)) if dy<e else RD
            r=min(r,.1475) if (Y0-.03<tt<Y0+GR*N0+.03) else .1475
            v.append((r*cos(a),r*sin(a),y-p))
    for j in range(ny):
        for i in range(na):a=j*na+i;q=j*na+(i+1)%na;f.append((a,q,q+na,a+na))
    c.P.setdefault('DR',[]).append((b.raw(v,f,'bronze',50),T()))
    fl=lambda s,h:b.lathe([(.0157,0),(.186,0),(.190,s*.003),(.190,s*.009),(.186,s*.012),(.176,s*.0125),(.172,s*.009),(.060,s*.009),(.056,s*h*.7),(.050,s*h),(.0157,s*h)],'green',56)
    c.on('DR',fl(-1,.026),.3225);c.on('DR',fl(1,.0145),.5460)
    for y,s in((.3225-.0105,-1),(.5460+.0105,1)):
        c.on('DR',b.lathe([(.1735,-s*.0015),(.1745,s*.0005),(.1865,s*.0005),(.188,-s*.0025)],'gilt',64),y+s*.0017)
        for i in range(8):
            a=tau*i/8;q=k.bolt(.0095,'brass') if s<0 else k.screw(.0095,.0028,'brass');c.P['DR'].append((q,T(.115*cos(a),.115*sin(a),y-s*.0020-p)@(Rx(pi) if s<0 else Matrix())))
    # tube to the ratchet, arbor through
    c.on('DR',k.tube(.0382,.0182,.3225-(-.3765),'steel',36,0),-.3765);c.shaft('DR',-.502,.602,.0158,'steel',24);c.on('DR',k.tube(.024,.0158,.028,'brass',24),-.426)
    N=45;r0,r1=.0765,.0850;o=[]
    for i in range(N):
        a0,a1=tau*i/N,tau*(i+1)/N;o+=[(r0*cos(a0),r0*sin(a0))]+[((r0+(r1-r0)*q)*cos(a0+(a1-a0)*q),(r0+(r1-r0)*q)*sin(a0+(a1-a0)*q)) for q in(.5,.97)]+[(r1*cos(a1-.002),r1*sin(a1-.002))]
    o=clean(o);rt=k.plate(o,.0165,'steel',[circ(.0378,36)]+windows(5,.048,.064,.014,.012,.004),.0006);c.on('DR',rt,-.363,0,1)
    c.on('DR',k.tube(.047,.0382,.0188,'brass',36),-.3641)
    # winding square and cap
    c.on('DR',b.box(.0205,.0205,.040,'steel',.0015),-.516);c.on('DR',b.lathe([(.0158,-.003),(.022,-.003),(.024,-.001),(.024,.003),(.0158,.003)],'gilt',32),-.488)
    # anchor of the chain : shackle block let in the barrel
    ph=-N0*tau;  # front view angle of the anchor (phi=0) in the drum frame
    a=-(ph);x,yy=(RD-.017)*cos(a),(RD-.017)*sin(a);c.P['DR'].append((b.box(.032,.015,.030,'brass',.003),T(x,yy,Y0-p)@Rz(a)))
def vertical(c):
    k=c.k;b=c.b;L=c.L;A4=L['A4'];z0=L['Z0']+L['eOld']
    c.bev('BV2',.015,hub=.034,hubL=.019);c.bev('BV3',.015,hub=.034,hubL=.019);c.shaft('V',z0+.026,A4[1]-.026,.015);c.on('V',k.collar(.026,.015,.012),1.013);c.on('V',k.collar(.026,.015,.012),.403)
    # brackets from the third plate
    yT=L['yTP']+.012
    def brk(X,Y):
        d=smin(sd_disc(X,Y,(A4[0],L['Y1']),.036),sd_poly(X,Y,[(A4[0],L['Y1']),(A4[0],.64),(A4[0]-.012,yT+.006)],.020,.030),.02);return np.maximum(d,yT+.0115-Y)
    me=k.cast(brk,(5.50,.585,5.72,.76),.026,'green',.004,.0006,.003,holes=[circ(.025,24,A4[0],L['Y1'])])
    pad=k.plate(rrect(A4[0]-.058,-.034,A4[0]+.034,.034,.010),.014,'green',(),.0025,0)
    for z in(.425,1.035):
        c.st(me,T(0,0,z));c.st(pad,T(0,yT,z)@Rx(-pi/2))
        c.st(c.bearing(.015,.033,.026,False,False),T(A4[0],L['Y1'],z))
        for x in(A4[0]-.046,A4[0]+.022):
            for q in(-.022,.022):c.st(k.bolt(.0065,'brass'),T(x,yT+.014,z+q)@Rx(-pi/2))
        c.st(k.oil(.8),T(A4[0]+.026,L['Y1'],z+.013))

# ---------------------------------------------------------------- bed plate under the tower
BX0,BX1,BY0,BY1,BZ=5.28,6.69,-.70,1.08,.10
def bed(c):
    k=c.k;b=c.b
    o=rrect(BX0,BY0,BX1,BY1,.05,6);c.st(k.plate(o,.030,'green',(),.006,0),T());c.st(k.plate(rrect(BX0+.022,BY0+.022,BX1-.022,BY1-.022,.04,6),.052,'green',(),.004,.026),T())
    c.st(k.plate(rrect(BX0+.006,BY0+.006,BX1-.006,BY1-.006,.045,6),.026,'green',(),.007,.074),T())
    g=lambda d,z:c.st(k.plate(rrect(BX0+d,BY0+d,BX1-d,BY1-d,.042,6),.004,'gilt',[rrect(BX0+d+.003,BY0+d+.003,BX1-d-.003,BY1-d-.003,.04,6)],0,z),T())
    g(.0205,.040);g(.0205,.066)
    # sunk panels with nuts on the front and the sides
    bo=k.bolt(.012,'brass')
    for x in np.linspace(BX0+.10,BX1-.10,8):c.st(bo,T(x,BY0+.045,BZ-.0005));c.st(bo,T(x,BY1-.045,BZ-.0005))
    for y in np.linspace(BY0+.28,BY1-.28,5):c.st(bo,T(BX0+.045,y,BZ-.0005));c.st(bo,T(BX1-.045,y,BZ-.0005))
# ---------------------------------------------------------------- weight tower
CX,CY,ZT0=(5.97,6.53),(.13,.77),4.45
def tower(c):
    k=c.k;b=c.b;L=c.L
    base=b.lathe([(0,0),(.078,0),(.078,.018),(.072,.026),(.066,.030),(.066,.040),(.058,.052),(.050,.058),(.050,.066),(.046,.074),(.043,.086),(0,.086)],'green',36)
    ring=lambda r,h,m='gilt':b.lathe([(.030,-h),(r,-h),(r+.004,-h*.4),(r+.004,h*.4),(r,h),(.030,h)],m,36)
    cap=b.lathe([(0,0),(.040,0),(.041,.012),(.046,.018),(.041,.024),(.044,.044),(.056,.062),(.064,.068),(.066,.084),(.058,.090),(0,.090)],'green',36)
    z1,z2=.186,2.185;z3,z4=2.275,4.362
    lo=k.fluted(.040,z2-z1,'green',14,0);hi=k.fluted(.037,z4-z3,'green',14,0);mid=b.lathe([(0,z2),(.044,z2),(.046,z2+.006),(.046,z2+.014),(.052,z2+.020),(.052,z3-.020),(.046,z3-.014),(.046,z3-.006),(.042,z3),(0,z3)],'green',36)
    gr=ring(.044,.006)
    col=b.join([(base,T(0,0,BZ)),(lo,T(0,0,z1)),(mid,T()),(hi,T(0,0,z3)),(cap,T(0,0,z4)),(gr,T(0,0,z1+.004)),(gr,T(0,0,z2-.004)),(gr,T(0,0,z3+.004)),(gr,T(0,0,z4-.004))]);bo=k.bolt(.0085,'brass')
    for x in CX:
        for y in CY:
            c.st(col,T(x,y,0))
            for i in range(4):a=pi/4+pi/2*i;c.st(bo,T(x+.0655*cos(a),y+.0655*sin(a),BZ+.0215))
    # middle belt : flat bars between the collars, they also steady the guide rods
    zb=2.23;bar=lambda p,q,n,w=.044,t=.013:c.st(k.memo(('bar',round(math.dist(p,q),4),w,t),lambda:k.plate(rrect(-math.dist(p,q)/2,-w/2,math.dist(p,q)/2,w/2,.008),t,'green',(),.003)),T((p[0]+q[0])/2,(p[1]+q[1])/2,zb)@Rz(atan2(q[1]-p[1],q[0]-p[0]))@Rx(pi/2))
    sad=k.plate(clean([(-.0150,-.0230),(-.0060,-.0230)]+[(.0122*cos(t),.0122*sin(t)) for t in np.linspace(-pi*.5-.12,-pi*1.5+.12,15)]+[(-.0060,.0230),(-.0150,.0230)]),.052,'brass',(),.0012);nt=k.bolt(.0062,'brass')
    for gx,s in((5.985,-1),(6.515,1)):
        xb=gx+s*.0200;bar((xb,CY[0]),(xb,CY[1]),0);c.st(sad,T(gx,.45,zb)@(Matrix() if s<0 else Rz(pi)))
        for q in(-.0165,.0165):
            for w in(-.014,.014):c.st(nt,T(xb+s*.0060,.45+q,zb+w)@Ry(s*pi/2))
    bar((CX[0],CY[1]),(CX[1],CY[1]),1)
    for x0,x1 in((CX[0],6.10),(6.40,CX[1])):pass
    # tie rods with turnbuckles on the sides and the back
    def xbrace(P,Q,R_,S,nrm):
        for p,q,o in((P,Q,.0065),(R_,S,-.0065)):
            p,q=Vector(p),Vector(q);n=Vector(nrm)*o;d=q-p;ln=d.length;M=T(*((p+q)/2+n))@d.to_track_quat('Z','Y').to_matrix().to_4x4()
            def f():
                tb=b.lathe([(.0045,-.045),(.0085,-.043),(.0085,-.032),(.0115,-.024),(.0115,.024),(.0085,.032),(.0085,.043),(.0045,.045)],'brass',18);eye=b.lathe([(.004,-.012),(.0085,-.010),(.0085,.010),(.004,.012)],'brass',14)
                return b.join([(b.cyl(.0045,ln-.02,'steel',12,.0005),T()),(tb,T(0,0,ln*.13)),(eye,T(0,0,ln/2-.02)),(eye,T(0,0,-ln/2+.02))])
            c.st(k.memo(('tie',round(ln,3)),f),M)
    e=.052
    for x,xs in((CX[0],5.957),(CX[1],6.543)):
        za=1.05 if x<6.2 else .24
        for z0,zz in((za,2.175),(2.285,4.33)):xbrace((xs,CY[0]+.01,z0),(xs,CY[1]-.01,zz),(xs,CY[0]+.01,zz),(xs,CY[1]-.01,z0),(1,0,0))
    for z0,zz in((.24,2.175),(2.285,4.33)):xbrace((CX[0]+.02,CY[1]+.028,z0),(CX[1]-.02,CY[1]+.028,zz),(CX[0]+.02,CY[1]+.028,zz),(CX[1]-.02,CY[1]+.028,z0),(0,1,0))
    # lugs of the tie rods on the columns
    for x in CX:
        for y in CY:
            for z in((1.05 if x<6.2 else .24),2.175,2.285,4.33):c.st(k.memo('lug',lambda:b.lathe([(.034,-.014),(.0475,-.012),(.0475,.012),(.034,.014)],'brass',32)),T(x,y,z))
    # guide rods of the weight
    foot=b.lathe([(.0122,0),(.034,0),(.036,.003),(.036,.010),(.024,.016),(.020,.030),(.0122,.034)],'brass',28)
    for x in(5.985,6.515):
        c.st(b.cyl(.012,ZT0+.015-BZ,'steel',20,.001,z0=BZ),T(x,.45,0));c.st(foot,T(x,.45,BZ));c.st(foot,T(x,.45,ZT0)@Rx(pi))
    # head plate
    def hp(X,Y):
        d=sd_box(X,Y,5.848,.058,6.60,.842,.06);d=smax(d,-sd_box(X,Y,5.882,.388,6.455,.512,.03),.006)
        for y0,y1 in((.135,.322),(.578,.765)):d=smax(d,-sd_box(X,Y,6.03,y0,6.47,y1,.05),.006)
        return d
    hd=k.cast(hp,(5.80,.02,6.65,.88),.052,'green',.005,.0009,.008,line=(.012,.002));c.st(hd,T(0,0,ZT0+.026))
    c.st(k.plate(rrect(5.862,.072,6.586,.828,.05,6),.012,'green',[rrect(5.89,.10,6.56,.80,.03,6)],.004),T(0,0,ZT0-.006))
    zp=ZT0+.052
    # sheave pedestals
    xs,zs=L['XRUN']+L['RSH'],L['ZSH']
    def ped(X,Z):
        d=sunion(.03,sd_curve(X,Z,[(xs-.105,zp+.015),(xs-.07,zp+.07),(xs-.018,zs)],.026,.022),sd_curve(X,Z,[(xs+.105,zp+.015),(xs+.07,zp+.07),(xs+.018,zs)],.026,.022),sd_box(X,Z,xs-.145,zp,xs+.145,zp+.030,.008));d=smin(d,sd_disc(X,Z,(xs,zs),.044),.015);return np.maximum(d,zp-Z)
    pm=k.cast(ped,(xs-.2,zp-.03,xs+.2,zs+.08),.030,'green',.004,.0006,.004,holes=[circ(.0335,24,xs,zs)],line=(.0075,.0016))
    for y in(.368,.532):
        c.st(pm,fr(c,y));ybear(c,xs,zs,y,.020,.044,.030)
        for q in(-.125,.125):c.st(k.bolt(.010,'brass'),T(xs+q,y,zp+.0295))
    # sheave
    Rs=L['RSH'];e=.0247
    def sp(X,Y):
        d=np.minimum(sd_disc(X,Y,(0,0),.046),np.maximum(np.hypot(X,Y)-(Rs-.022),(Rs-.036)-np.hypot(X,Y)))
        for i in range(6):a=tau*i/6;d=smin(d,sd_cap(X,Y,(0,0),((Rs-.03)*cos(a),(Rs-.03)*sin(a)),.0145,.0105),.018)
        return d
    body=k.cast(sp,(-.2,-.2,.2,.2),.018,'green',.0035,.0005,.003,holes=[circ(.020,24)],line=(.0045,.0012))
    grv=[(Rs-e*cos(t),e*sin(t)) for t in np.linspace(-1.12,1.12,11)]
    rim=b.lathe([(Rs-.040,-.012),(Rs-.030,-.022),(Rs-.018,-.0285),(Rs+.004,-.0285),(Rs+.006,-.0262)]+grv+[(Rs+.006,.0262),(Rs+.004,.0285),(Rs-.018,.0285),(Rs-.030,.022),(Rs-.040,.012),(Rs-.040,-.012)],'brass',72)
    hub=b.lathe([(.020,-.056),(.032,-.056),(.034,-.054),(.034,-.016),(.042,-.012),(.044,-.009),(.044,.009),(.042,.012),(.034,.016),(.034,.054),(.032,.056),(.020,.056),(.020,-.056)],'brass',36)
    c.P.setdefault('SH',[]).extend([(body,T()),(rim,T()),(hub,T()),(b.cyl(.020,.236,'steel',22,.0015),T())])
    for i in range(6):
        a=tau*(i+.5)/6
        for q in(0,pi):c.P['SH'].append((k.screw(.004,.0025),Rx(q)@T(.039*cos(a),.039*sin(a),.0118)))
    # crown : four ribs from the corners and a finial
    ap=(6.25,.45,5.055)
    for x in CX:
        for y in CY:
            P=[]
            for i in range(17):
                t=i/16;u=sin(t*pi/2);w=1-cos(t*pi/2);P.append((x+(ap[0]-x)*w,y+(ap[1]-y)*w,zp+.03+(ap[2]-zp-.03)*u))
            c.st(b.tube(P,.0105,'green',10),T());c.st(b.lathe([(0,0),(.050,0),(.050,.008),(.040,.014),(.030,.018),(.024,.030),(.018,.036),(0,.036)],'green',30),T(x,y,zp));c.st(b.lathe([(.0105,-.006),(.016,-.004),(.018,0),(.016,.004),(.0105,.006)],'gilt',20),T(*P[8])@(Vector(P[9])-Vector(P[7])).to_track_quat('Z','Y').to_matrix().to_4x4())
            c.st(k.finial(.62),T(x+(.032 if x>6.2 else -.032),y+(.032 if y>.45 else -.032),zp))
    c.st(b.lathe([(0,-.022),(.016,-.022),(.026,-.012),(.030,0),(.026,.010),(.018,.016),(0,.016)],'green',28),T(*ap));c.st(k.finial(.98),T(ap[0],ap[1],ap[2]+.014))
    # enamel scale of the weight : one division per word
    xsc,ysc=6.53,.0785;st=L['RDh']*tau*.2;z0=L['ZSH']  # filled in by the kinematics: eye height at the start
    zt=c.G['zW0']
    c.st(k.plate(rrect(-.026,zt-16*st-.06,.026,zt+.075,.010),.005,'enamel',(),.0012),T(xsc,ysc,0)@Rx(pi/2));c.st(k.plate(rrect(-.030,zt-16*st-.064,.030,zt+.079,.012),.004,'brass',[rrect(-.0255,zt-16*st-.0595,.0255,zt+.0745,.010)],.001),T(xsc,ysc-.0012,0)@Rx(pi/2))
    tick=b.box(.016,.0016,.0024,'black',0);tk2=b.box(.009,.0014,.0016,'black',0)
    for i in range(17):
        z=zt-i*st;c.st(tick,T(xsc-.0165,ysc-.0030,z));c.st(k.text(str(i),.019,'black',.0004),T(xsc+.0085,ysc-.0026,z)@Rx(pi/2))
        if i<16:
            for q in(.25,.5,.75):c.st(tk2,T(xsc-.020,ysc-.0030,z-q*st))
    c.st(k.text('WORDS',.0135,'red',.0004),T(xsc,ysc-.0026,zt+.052)@Rx(pi/2))
    for z in(zt+.05,zt-5*st,zt-11*st,zt-16*st-.035):c.st(b.box(.030,.030,.012,'brass',.002),T(xsc,ysc+.016,z))
def weight(c):
    k=c.k;b=c.b;L=c.L;R=L['WR'];P=[]
    n=5;h=1.0;hs=(h-.05)/n
    slab=b.lathe([(R-.020,0),(R-.007,.003),(R-.002,.010),(R-.002,.030),(R,.032),(R,.036),(R-.002,.038),(R-.002,hs-.038),(R,hs-.036),(R,hs-.032),(R-.002,hs-.030),(R-.002,hs-.010),(R-.007,hs-.003),(R-.020,hs)],'brass',60)
    for i in range(n):P.append((slab,T(0,0,-h/2+.025+i*hs)))
    rt,at_=R+.011,[pi/4+pi/2*i for i in range(4)]
    def ear(X,Y):
        d=sd_disc(X,Y,(0,0),R+.004)
        for a in at_:d=smin(d,sd_disc(X,Y,(rt*cos(a),rt*sin(a)),.024),.03)
        return d
    pl=k.cast(ear,(-.30,-.30,.30,.30),.025,'green',.004,.0005,.004,line=(.010,.0018));P+=[(pl,T(0,0,-h/2+.0125)),(pl,T(0,0,h/2-.0125))]
    for a in at_:
        x,y=rt*cos(a),rt*sin(a);P.append((b.cyl(.0095,h+.020,'steel',16,.0015),T(x,y,0)))
        for s in(1,-1):P.append((k.bolt(.0125,'brass'),T(x,y,s*(h/2-.0005))@(Matrix() if s>0 else Rx(pi))))
        for i in range(1,n):P.append((b.lathe([(.0095,-.006),(.0135,-.004),(.0135,.004),(.0095,.006)],'gilt',18),T(x,y,-h/2+.025+i*hs)))
    for i in range(n+1):
        z=-h/2+.025+i*hs
        if 0<i<n:P.append((b.lathe([(R-.016,-.006),(R-.0075,-.0045),(R-.0055,0),(R-.0075,.0045),(R-.016,.006)],'dark',60),T(0,0,z)))
    bo=k.bolt(.013,'brass')
    for i in range(6):
        a=tau*i/6
        for s in(1,-1):P.append((bo,T(.150*cos(a),.150*sin(a),s*(h/2-.001))@(Matrix() if s>0 else Rx(pi))))
    # plaque on the viewer's side, the mass of every slab
    pq=k.plate([(.105*cos(t),.062*sin(t)) for t in np.linspace(0,tau,49)[:-1]],.030,'brass',(),.002);pe=k.plate([(.097*cos(t),.054*sin(t)) for t in np.linspace(0,tau,49)[:-1]],.002,'enamel',(),.0004)
    Mq=T(0,-R+.006,0)@Rx(pi/2);P+=[(pq,Mq@T(0,0,-.004)),(pe,Mq@T(0,0,.0112)),(k.text('2 TONS',.046,'black',.0006),Mq@T(0,-.001,.0122))]
    for s in(1,-1):P.append((k.screw(.0042,.0025),Mq@T(s*.1005,0,.0110)))
    gl=[];xt=0                                                   # 5 x 8 cwt = 2 tons ; letters set by their own widths, centred on the slab
    for ch_ in'8 CWT':
        if ch_==' ':xt+=.012;continue
        m=k.text(ch_,.034,'black',.0006);xs=[v.co.x for v in m.vertices];ys_=[v.co.y for v in m.vertices];w=max(xs)-min(xs);gl.append((m,xt+w/2,(max(xs)+min(xs))/2,(max(ys_)+min(ys_))/2));xt+=w+.009
    xt-=.009
    for i in range(n):
        if i==2:continue
        z=-h/2+.025+(i+.5)*hs
        for m,xg,cx_,cy_ in gl:
            a=-pi/2+(xg-xt/2)/(R-.002);P.append((m,T((R-.0020)*cos(a),(R-.0020)*sin(a),z)@Rz(a+pi/2)@Rx(pi/2)@T(-cx_,-cy_,0)))
    # eye bolt, shackle, crossheads with roller brackets
    P.append((b.lathe([(0,h/2-.02),(.0275,h/2-.02),(.026,h/2+.012),(.019,h/2+.018),(.0165,h/2+.085),(.0165,h/2+.088),(0,h/2+.088)],'steel',24),T()));P.append((b.lathe([(.0165,-.008),(.030,-.008),(.030,.008),(.0165,.008)],'brass',6,20),T(0,0,h/2+.052)))
    e=L['WEYE'];P.append((b.tube([(.019*cos(t),0,.019*sin(t)) for t in np.linspace(0,tau,25)[:-1]],.0075,'steel',8,True),T(0,0,h/2+.1085)@Rz(pi/4)))
    def ch(X,Y):return sunion(.02,sd_box(X,Y,-.243,-.020,.243,.020,.010),sd_disc(X,Y,(0,0),.040))
    cm=k.cast(ch,(-.30,-.08,.30,.08),.016,'green',.004,.0006,.003,holes=[circ(.0262,24)]);lug=k.plate(clean([(-.010,0)]+[(-.012,-.012),(.012,-.012)]+arc(0,.037,.011,0,pi,10)),.007,'brass',[circ(.0052,14,0,.037)],.001)
    for s in(1,-1):
        z=s*(h/2+.020);P.append((cm,T(0,0,z)));P.append((b.cyl(.030,.016,'green',24,.001),T(0,0,z-s*.012)) if s<0 else (b.lathe([(.026,-.018),(.034,-.018),(.034,0),(.026,0)],'brass',24),T(0,0,z-.004)))
        for x in(-.235,.235):
            for y in(-.0158,.0158):P.append((lug,T(x,y,z+(0 if s>0 else 0))@(Rx(pi/2) if s>0 else Rx(-pi/2))))
            P.append((b.cyl(.0050,.044,'steel',12,.0005),T(x,0,z+s*.037)@Rx(pi/2)))
    # pointer to the scale
    a=-.62;px,py=R*cos(a),R*sin(a);P.append((b.tube([(px-.02,py+.015,0),(px+.03,-.366,0),(.2385,-.3795,0)],.0042,'steel',8),T()));P.append((k.plate([(0,-.011),(.0,.011),(-.008,.011),(-.030,0),(-.008,-.011)][::-1] if False else [(.016,0),(-.012,.010),(-.006,0),(-.012,-.010)],.003,'blued',(),.0005),T(.2420,-.3795,0)@Rx(pi/2)));P.append((b.sphere(.010,'brass',14),T(px,py,0)))
    c.node('W',P)
    ro=b.lathe([(.0054,-.0115),(.021,-.0115),(.0222,-.0105),(.0218,-.009),(.0182,-.004),(.0180,0),(.0182,.004),(.0218,.009),(.0222,.0105),(.021,.0115),(.0054,.0115),(.0054,-.0115)],'bronze',32)
    for i in range(4):b.node('F.gr%d'%i,ro)
    lk=k.link(L['PCH'],L['DCH'],'steel',6,7)
    for i in range(L['NCH']):b.node('F.ch%d'%i,lk)
def governor(c):
    k=c.k;b=c.b;L=c.L;G=c.G['GOV'];x,y=G['x'],G['y'];zg=L['zGov'];yf=L['yRP']-.018
    c.shaft('GH',-.128,.036,.0100);c.bev('BG1',.0100,hub=.018,hubL=.014,back=.3);c.bev('BG2',.0100,hub=.018,hubL=.014,back=.3)
    pu=b.lathe([(.010,-.016),(.020,-.016),(.022,-.014),(.022,-.006),(.036,-.005),(.040,-.0155),(.0460,-.0155),(.0475,-.012),(.0485,0),(.0475,.012),(.0460,.0155),(.040,.0155),(.036,.005),(.022,.006),(.022,.014),(.020,.016),(.010,.016)],'brass',48);c.on('GH',pu,.010);c.on('GH',k.collar(.018,.010,.008),-.030)
    c.shaft('GS',1.776,G['zT']+.012,.0100)
    # brackets
    def brk(X,Y):
        d=smin(sd_disc(X,Y,(x,y),.030),sd_curve(X,Y,[(x,y),(x,y+.045),(x,yf)],.017,.026),.02);return np.maximum(d,Y-yf+.012)
    me=k.cast(brk,(x-.08,y-.06,x+.08,yf+.02),.022,'green',.0035,.0005,.003,holes=[circ(.0215,22,x,y)]);pad=k.plate(rrect(-.034,-.030,.034,.030,.010),.013,'green',(),.0025,0)
    for z,up in((1.792,1),(1.975,0)):
        c.st(me,T(0,0,z));c.st(pad,T(x,yf,z)@Rx(pi/2));c.st(c.bearing(.0102,.0285,.022,False,False),T(x,y,z))
        for q in(-.024,.024):
            for w in(-.019,.019):c.st(k.bolt(.0055,'brass'),T(x+q,yf-.013,z+w)@Rx(pi/2))
    c.st(b.lathe([(0,-.012),(.016,-.012),(.018,-.010),(.018,0),(.0104,0),(.0102,-.0031),(0,-.0031)],'bronze',24),T(x,y,1.779))
    c.on('GS',k.collar(.018,.0100,.010),1.998)
    # head of the spindle with two lugs, finial
    lug=k.plate(clean(arc(G['e'],0,.0105,-pi/2,pi/2,10)+[(-G['e'],.0105)]+arc(-G['e'],0,.0105,pi/2,1.5*pi,10)[1:]),.0065,'brass',[circ(.0042,12,G['e'],0),circ(.0042,12,-G['e'],0),],.001)
    zp=G['zT']-c.G['ARB']['GS']['p'][2]
    for q in(-.0098,.0098):c.P['GS'].append((lug,T(0,q,zp)@Rx(pi/2)))
    c.P['GS']+= [(b.lathe([(.010,-.0225),(.0150,-.0225),(.0150,-.0125),(.0112,-.0115),(.0112,.0115),(.0150,.0125),(.0150,.016),(.013,.0185),(0,.0185)],'brass',24),T(0,0,zp)),(k.finial(.46),T(0,0,zp+.016))]
    for q in(-G['e'],G['e']):c.P['GS'].append((b.cyl(.0042,.032,'steel',12,.0005),T(q,0,zp)@Rx(pi/2)));c.P['GS'].append((k.screw(.0065,.0025),T(q,-.0160,zp)@Rx(pi/2)));c.P['GS'].append((k.screw(.0065,.0025),T(q,.0160,zp)@Rx(-pi/2)))
    # arm : origin at the pivot, hanging down -z, swings about local y ; ball
    La,Lb=G['La'],G['Lb']
    am=k.plate(clean(arc(0,0,.0100,0,pi,12)+[(-.0062,-.014),(-.0055,-Lb+.012)]+arc(0,-Lb,.0090,pi*.72,pi*1.28,5)+[(-.0052,-Lb-.010),(-.0052,-La+.02),(.0052,-La+.02),(.0052,-Lb-.010)]+arc(0,-Lb,.0090,-pi*.28,pi*.28,5)+[(.0055,-Lb+.012),(.0062,-.014)]),.0120,'steel',[circ(.0043,12),circ(.0040,12,0,-Lb)],.0012)
    rB,bo=G['ball'],G['bo'];ball=b.lathe([(0,-rB-.002)]+[(rB*sin(t),-rB*cos(t)) for t in np.linspace(.16,pi-.16,16)]+[(0,rB+.002)],'brass',32)
    pa=[(am,Rx(pi/2)),(ball,T(0,0,-La-bo)),(b.lathe([(.0052,-.010),(.0100,-.008),(.0115,-.002),(.0098,.004),(.0052,.006)],'gilt',24),T(0,0,-La+.040-.006)),(b.lathe([(0,-.062),(.006,-.060),(.008,-.054),(.006,-.050),(0,-.046)],'gilt',18),T(0,0,-La-.012)),(b.cyl(.0040,.0330,'steel',12,.0005),T(0,0,-Lb)@Rx(pi/2))]
    for q in(1,-1):pa.append((k.screw(.0062,.0025),T(0,q*.0165,-Lb)@Rx(-q*pi/2)))
    arm=b.join(pa)
    lw=G['lw'];lkp=k.plate(clean(arc(0,0,.0085,0,pi,12)+[(-lw,-.012),(-lw,-Lb+.012)]+arc(0,-Lb,.0085,pi,tau,12)+[(lw,-Lb+.012),(lw,-.012)]),.0050,'blued',[circ(.0042,12),circ(.0042,12,0,-Lb)],.0010)
    lkm=b.join([(lkp,T(0,q*(G['ly']+.0025),0)@Rx(pi/2)) for q in(1,-1)])
    for i in range(2):b.node('F.gA%d'%i,arm);b.node('F.gL%d'%i,lkm)
    # sleeve : link pivots at z=0
    dG=G['dG'];sl=b.lathe([(.0104,.014),(.0132,.014),(.0142,.0128),(.0142,-.0125),(.0180,-.0140),(.0180,-dG+.0165),(.0295,-dG+.0165),(.031,-dG+.015),(.031,-dG+.0085),(.0295,-dG+.0070),(.0225,-dG+.0070),(.0225,-dG-.0070),(.0295,-dG-.0070),(.031,-dG-.0085),(.031,-dG-.015),(.0295,-dG-.0165),(.0180,-dG-.0165),(.0165,-dG-.020),(.0104,-dG-.020),(.0104,.014)],'brass',36)
    lug2=k.plate(clean(arc(G['e'],0,.0095,-pi/2,pi/2,10)+[(.0122,.0095),(.0122,-.0095)]),.0120,'brass',[circ(.0040,12,G['e'],0)],.001)
    ps=[(sl,T()),(lug2,Rx(pi/2)),(lug2,Rz(pi)@Rx(pi/2))]
    for q in(-G['e'],G['e']):
        ps.append((b.cyl(.0040,.033,'steel',12,.0005),T(q,0,0)@Rx(pi/2)))
        for s in(1,-1):ps.append((k.screw(.0060,.0022),T(q,s*.0165,0)@Rx(-s*pi/2)))
    c.node('gSl',ps)
    # rocking lever with fork : origin at the pivot, fork toward +x
    fa,ra=G['fa'],G['ra']
    def lv(X,Z):
        d=sunion(.012,sd_disc(X,Z,(0,0),.016),sd_cap(X,Z,(0,0),(-ra,0),.0095,.0065),sd_disc(X,Z,(-ra,0),.0105),sd_cap(X,Z,(0,0),(.055,0),.0100,.0095));return d
    core=k.cast(lv,(-ra-.03,-.03,.08,.03),.010,'steel',.002,.0004,.0012,holes=[circ(.0063,16),circ(.0042,12,-ra,0)])
    # fork in plan (x-y): prongs at y +-.030
    fk=k.plate(clean([(.045,-.008),(.058,-.010),(.072,-.0385),(fa+.006,-.0425),(fa+.012,-.0425),(fa+.012,-.0335),(fa+.004,-.0330),(.083,-.0315),(.070,-.006),(.070,.006),(.083,.0315),(fa+.004,.0330),(fa+.012,.0335),(fa+.012,.0425),(fa+.006,.0425),(.072,.0385),(.058,.010),(.045,.008)]),.0105,'steel',(),.0012)
    pl=[(core,Rx(pi/2)),(fk,T())]
    for q in(1,-1):pl.append((b.cyl(.0048,.0196,'bronze',12,.0006),T(fa,q*.0331,0)@Rx(pi/2)));pl.append((k.screw(.0055,.002),T(fa,q*.0424,0)@Rx(-q*pi/2)))
    c.node('gLv',pl)
    H=(G['H'][0],G['zH']);stud=b.lathe([(0,0),(.016,0),(.016,.010),(.010,.014),(.006,.016),(.006,yf-y+.012),(0,yf-y+.012)],'steel',20);c.st(stud,T(H[0],yf,H[1])@Rx(pi/2));c.st(k.screw(.0105,.004),T(H[0],y-.0075,H[1])@Rx(pi/2))
    # rod: upper part (fork + spring box), lower part (plunger + eye). both hang along local -z from their pin
    eye=lambda t,l=.014,h=.0040:k.plate(clean(arc(0,0,.0095,-pi*.2,pi*1.2,14)+[(-.0055,-l),(.0055,-l)]),t,'brass',[circ(h,14)],.0010)
    ul=.30;up=[(eye(.005,.020),T(0,-.0080,0)@Rx(pi/2)),(eye(.005,.020),T(0,.0080,0)@Rx(pi/2)),(b.lathe([(0,-.031),(.009,-.031),(.0115,-.027),(.0115,-.0185),(.0045,-.0175),(0,-.0175)],'brass',20),T()),(b.cyl(.0046,ul-.10,'steel',14,.0005,z0=-(ul-.078)),T()),
        (b.lathe([(.0046,-ul+.085),(.012,-ul+.083),(.0145,-ul+.079),(.0145,-ul-.030),(.0125,-ul-.034),(.0056,-ul-.034),(.0056,-ul-.030),(.0118,-ul-.030),(.0118,-ul+.070),(.0046,-ul+.072),(.0046,-ul+.085)],'brass',24),T()),(b.cyl(.0040,.030,'steel',12,.0004),Rx(pi/2))]
    for q in(1,-1):up.append((k.screw(.0062,.0022),T(0,q*.0150,0)@Rx(-q*pi/2)))
    c.node('gRu',up)
    rl=G['rodL'];lo=[(eye(.0062,.014,.0044),T(0,0,0)@Rx(pi/2)@Rz(pi)),(b.cyl(.0050,rl-ul+.02-.012,'steel',14,.0005,z0=.012),T()),(b.lathe([(.0050,-.003),(.0108,-.003),(.0108,.003),(.0050,.003)],'steel',20),T(0,0,rl-ul+.014)),(k.collar(.0090,.0050,.008),T(0,0,.034))]
    c.node('gRl',lo)
    # shoe lever : origin at SP, along the line to the pin (local +x)
    pA=G['pinArm'];sa=G['shoeArm']
    def sl_(X,Z):return sunion(.010,sd_disc(X,Z,(0,0),.0165),sd_curve(X,Z,[(0,0),(.10,.006),(sa,0),(pA,0)],.0105,.0075),sd_disc(X,Z,(sa,0),.0125),sd_disc(X,Z,(pA,0),.0105))
    sp=k.cast(sl_,(-.03,-.04,pA+.03,.04),.009,'steel',.002,.0004,.0012,holes=[circ(.0065,16),circ(.0047,12,sa,0),circ(.0043,12,pA,0)]);q_=[(sp,T(0,e,0)@Rx(pi/2)) for e in(-.0240,.0240)]
    q_+=[(k.tube(.0115,.0066,.039,'brass',20),Rx(pi/2)),(b.cyl(.0042,.062,'steel',12,.0005),T(pA,0,0)@Rx(pi/2)),(b.cyl(.0046,.062,'steel',12,.0005),T(sa,0,0)@Rx(pi/2)),(k.tube(.0075,.0042,.018,'brass',16),T(pA,.0125,0)@Rx(pi/2)),(k.tube(.0075,.0042,.018,'brass',16),T(pA,-.0125,0)@Rx(pi/2))]
    for xx in(pA,sa):
        for e in(1,-1):q_.append((k.screw(.0062,.0022),T(xx,e*.0305,0)@Rx(-e*pi/2)))
    # shoe : in lever frame the rim centre lies at (sa, -(R+.03)) below
    R=L['RFLY'];w=.19;o=[((R+.0006)*sin(t),(R+.0006)*cos(t)-R-.030) for t in np.linspace(-w,w,15)]+[((R+.017)*sin(t),(R+.017)*cos(t)-R-.030) for t in np.linspace(w,-w,15)];bk=[((R+.017)*sin(t),(R+.017)*cos(t)-R-.030) for t in np.linspace(-w*.96,w*.62,15)]+[(.042,.003),(.016,.0115),(-.016,.0115),(-.050,.004)]
    q_.append((k.plate(clean(o),.052,'walnut',(),.0015),T(sa,0,0)@Rx(pi/2)));q_.append((k.plate(clean(bk),.034,'brass',(),.002),T(sa,0,0)@Rx(pi/2)))
    c.node('gSh',q_)
    SP=G['SP'];st2=b.lathe([(0,0),(.015,0),(.015,.008),(.010,.012),(.0062,.014),(.0062,yf-y+.034),(0,yf-y+.034)],'steel',20);c.st(st2,T(SP[0],yf,SP[1])@Rx(pi/2));c.st(k.screw(.0115,.004),T(SP[0],y-.0290,SP[1])@Rx(pi/2))
    # belt with a laced joint that travels
    zA=L['A4'][1];D=zg-zA;r1,r2=.075,.05;al=asin((r1-r2)/D);P=[]
    for i in range(25):t=pi/2+al+(pi+0*al)*i/24;P.append((r1*cos(t)*-1 if False else r1*cos(t),r1*sin(t)))
    pts=[];n=26
    for i in range(n+1):t=pi-al+(pi+2*al)*i/n;pts.append((x+r1*cos(t),zA+r1*sin(t)))
    for i in range(n+1):t=al*-1*-1+(-al if False else 0)+(0-0)+(-al+2*al*0)+0*i;pass
    for i in range(n+1):t=al+(pi-2*al)*i/n;pts.append((x+r2*cos(t),zg+r2*sin(t)))
    v=[];f=[];m=len(pts)
    for i,(px,pz) in enumerate(pts):
        a,q=pts[i-1],pts[(i+1)%m];d=Vector((q[0]-a[0],q[1]-a[1])).normalized();nx,nz=d[1],-d[0]
        for o_,w_ in((-.0015,-.0135),(.0015,-.0135),(.0015,.0135),(-.0015,.0135)):v.append((px+nx*o_,.010+w_,pz+nz*o_))
    for i in range(m):
        for j in range(4):f.append((i*4+j,i*4+(j+1)%4,((i+1)%m)*4+(j+1)%4,((i+1)%m)*4+j))
    c.st(b.raw(v,f,'walnut',40),T())
    c.node('gBc',[(b.box(.012,.028,.0015,'brass',.0004),T(0,0,.0022))]+[(k.screw(.0016,.0008,'steel'),T(xx,yy,.0028)) for xx in(-.0035,.0035) for yy in(-.009,-.003,.003,.009)])
def brake(c):
    k=c.k;b=c.b;L=c.L;G=c.G['BRK'];y=L['yFly'];yf=L['yRP']-.018;B=G['B'];sh,lo=G['sh'],G['lo'];R=L['RFLY']
    # lever : origin at B, shoe arm up
    def lv(X,Z):return sunion(.016,sd_disc(X,Z,(0,0),.026),sd_curve(X,Z,[(0,0),(.018,.14),(.006,sh)],.016,.011),sd_curve(X,Z,[(0,0),(.006,-.14),(0,-lo)],.015,.0095),sd_disc(X,Z,(0,sh),.016),sd_disc(X,Z,(0,-lo),.014))
    p=k.cast(lv,(-.06,-lo-.05,.06,sh+.05),.011,'green',.003,.0005,.002,holes=[circ(.0098,18),circ(.0061,14,0,sh),circ(.0056,14,0,-lo)],line=(.0040,.0011));P=[(p,T(0,q,0)@Rx(pi/2)) for q in(-.0265,.0265)]
    P+=[(k.tube(.018,.0098,.0420,'brass',24),Rx(pi/2)),(b.cyl(.006,.074,'steel',14,.0006),T(0,0,sh)@Rx(pi/2)),(b.cyl(.0055,.072,'steel',14,.0006),T(0,0,-lo)@Rx(pi/2))]
    for z in(sh,-lo):
        for q in(1,-1):P.append((k.screw(.0085,.003),T(0,q*.0345,z)@Rx(-q*pi/2)))
    xr=G['x0']-B[0]  # rim surface in lever frame at chi=0
    w=.26;ox,oz=xr-R,sh;o=[(ox+(R+.00006)*cos(t),oz+(R+.00006)*sin(t)) for t in np.linspace(-w,w,19)]+[(ox+(R+.014)*cos(t),oz+(R+.014)*sin(t)) for t in np.linspace(w,-w,19)]
    bk=[(ox+(R+.014)*cos(t),oz+(R+.014)*sin(t)) for t in np.linspace(-w*.95,w*.95,19)]+[(.004,sh+.075),(.0135,sh+.022),(.0135,sh-.022),(.004,sh-.075)]
    P.append((k.plate(clean(o),.074,'walnut',(),.002),Rx(pi/2)));P.append((k.plate(clean(bk),.041,'brass',[circ(.006,14,0,sh)],.0025),Rx(pi/2)))
    c.node('bLv',P)
    st=b.lathe([(0,0),(.024,0),(.024,.010),(.014,.016),(.0095,.018),(.0095,yf-y+.038),(0,yf-y+.038)],'steel',22);c.st(st,T(B[0],yf,B[1])@Rx(pi/2));c.st(k.screw(.016,.006),T(B[0],y-.0335,B[1])@Rx(pi/2))
    # link from the brake lever to the starting lever
    ln=G['lk'];ey=clean(arc(0,0,.012,pi/2,1.5*pi,12)+[(.018,-.0065),(ln-.018,-.0065)]+arc(ln,0,.012,-pi/2,pi/2,12)+[(ln-.018,.0065),(.018,.0065)])
    c.node('bLk',[(k.plate(ey,.009,'steel',[circ(.0057,14),circ(.0057,14,ln,0)],.0015),Rx(pi/2)),(k.tube(.009,.0057,.036,'brass',16),T(0,0,0)@Rx(pi/2))])
    # starting lever : origin at Q, blade upwards ; plane y=yS
    h=G['h'];H=.60
    a2=c.G['STP']['a2'];rw=.158
    def st_(X,Z):return sunion(.014,sd_disc(X,Z,(0,0),.030),sd_curve(X,Z,[(0,0),(0,.30),(0,H-.10)],.0185,.0105),sd_disc(X,Z,(0,h),.019),sd_cap(X,Z,(0,0),(0,-a2),.015,.0100),sd_disc(X,Z,(0,-a2),.0125),sd_cap(X,Z,(0,0),(rw-.020,0),.0125,.0080))
    bl=k.cast(st_,(-.06,-.10,.20,H),.012,'steel',.003,.0005,.002,holes=[circ(.0124,20),circ(.0057,14,0,h),circ(.0047,14,0,-a2)]);gp=b.lathe([(0,H-.115),(.0105,H-.115),(.0105,H-.085),(.016,H-.080),(.016,H-.072),(.0105,H-.066),(.012,H-.05),(.0145,H-.02),(.0145,H+.02),(.011,H+.052),(.013,H+.056),(.013,H+.060),(0,H+.060)],'brass',26)
    P=[(bl,Rx(pi/2)),(gp,T()),(k.knob(.030),T(0,0,H+.095)),(k.tube(.021,.0124,.026,'brass',24),Rx(pi/2)),(b.cyl(.0055,.0580,'steel',14,.0006),T(0,.0180,h)@Rx(pi/2)),(k.screw(.0085,.003),T(0,-.0105,h)@Rx(pi/2)),(k.screw(.0085,.003),T(0,.0455,h)@Rx(-pi/2)),(k.tube(.0090,.0055,.0285,'brass',18),T(0,.0205,h)@Rx(pi/2))]
    # catch pin, lower arm pin, weight that pulls the lever to STOP
    rc=c.G['STP']['r'];P+=[(b.cyl(.0050,.0260,'steel',14,.0006),T(0,.0070,rc)@Rx(pi/2)),(k.screw(.0080,.0028),T(0,-.0060,rc)@Rx(pi/2)),(b.cyl(.0046,.0420,'steel',14,.0006),T(0,.0150,-a2)@Rx(pi/2)),(k.screw(.0078,.0026),T(0,-.0060,-a2)@Rx(pi/2)),(k.tube(.0080,.0046,.0188,'brass',16),T(0,.0155,-a2)@Rx(pi/2)),(k.screw(.0078,.0026),T(0,.0360,-a2)@Rx(-pi/2))]
    P+=[(b.lathe([(0,-.034)]+[(.034*sin(q),-.034*cos(q)) for q in np.linspace(.2,pi-.2,14)]+[(0,.034)],'brass',28),T(rw,0,0)@Ry(pi/2)),(b.lathe([(.0335,-.004),(.0352,-.003),(.0352,.003),(.0335,.004)],'gilt',28),T(rw,0,0)@Ry(pi/2)),(b.lathe([(.0075,-.005),(.0125,-.004),(.0135,0),(.0125,.004),(.0075,.005)],'gilt',18),T(rw-.037,0,0)@Ry(pi/2)),(k.screw(.0085,.004),T(rw+.0335,0,0)@Ry(pi/2))]
    c.node('sLv',P)
    # stand with quadrant (behind the lever) ; lever plane y-.040
    Q=G['Q'];yl=y-.040
    def sd(X,Z):
        d=sunion(.03,sd_disc(X,Z,Q,.040),sd_curve(X,Z,[(Q[0]-.085,.13),(Q[0]-.055,.35),(Q[0]-.015,Q[1])],.026,.020),sd_curve(X,Z,[(Q[0]+.085,.13),(Q[0]+.055,.35),(Q[0]+.015,Q[1])],.026,.020),sd_box(X,Z,Q[0]-.13,.095,Q[0]+.13,.140,.012))
        for a in(-24,20):
            t=math.radians(a);d=smin(d,sd_cap(X,Z,Q,(Q[0]+.27*sin(t),Q[1]+.27*cos(t)),.013,.010),.02)
        an=np.maximum(np.abs(np.hypot(X-Q[0],Z-Q[1])-.285)-.018,np.abs(np.arctan2(X-Q[0],Z-Q[1])+math.radians(2))*.285-math.radians(26)*.285);d=smin(d,an,.012);PP=c.G['STP']['P'];tq=math.radians(22);return sunion(.014,d,sd_cap(X,Z,(Q[0]+.285*sin(tq),Q[1]+.285*cos(tq)),PP,.016,.013),sd_disc(X,Z,PP,.0155))
    body=k.cast(sd,(Q[0]-.2,.07,Q[0]+.2,Q[1]+.36),.016,'green',.004,.0006,.003,holes=[circ(.022,22,*Q),circ(.0061,14,*c.G['STP']['P'])],line=(.0060,.0014));ys=yl-.030;c.st(body,fr(c,ys));c.st(jbush(c,.0125,.022,.020,False),T(Q[0],ys,Q[1])@XZ)
    ar=[(.2765*sin(t),.2765*cos(t)) for t in np.linspace(-.46,.36,25)]+[(.2955*sin(t),.2955*cos(t)) for t in np.linspace(.36,-.46,25)];c.st(k.plate(clean(ar),.0022,'enamel',(),.0004),T(Q[0],ys-.0085,Q[1])@XZ)
    for t_,a in(('RUN',-16),('STOP',12)):
        t=math.radians(a);c.st(k.text(t_,.0185,'black' if t_=='RUN' else 'red',.0004),T(Q[0]+.286*sin(t),ys-.0097,Q[1]+.286*cos(t))@XZ@Rz(-t))
    c.st(b.lathe([(0,-.050),(.012,-.050),(.012,.030),(.018,.032),(.018,.038),(0,.038)],'steel',22),T(Q[0],ys,Q[1])@Rx(pi/2));
    c.st(k.plate(rrect(Q[0]-.135,-.045,Q[0]+.135,.045,.012),.020,'green',(),.004,0),T(0,ys,.098))
    for q in(-.115,.115):
        for w_ in(-.030,.030):c.st(k.bolt(.009,'brass'),T(Q[0]+q,ys+w_,.1175))
def dial(c):
    k=c.k;b=c.b;L=c.L;xD,z1,z2=L['xD'],L['Z1'],L['zDH']
    c.bev('BD1',.020,hub=.034,hubL=.018,back=.4);c.bev('BD2',.0105,hub=.022,hubL=.016,back=.4);c.shaft('DA',-.512,L['Y1']-.034,.0105)
    c.gear('DG1',bore=.0085,rin=.058,spokes=5,hub=.024,hubL=.020,sw=(.011,.008),ch=.0004,screws=3,fil=.005);c.gear('DG2',bore=.0085,rin=.058,spokes=5,hub=.024,hubL=.020,sw=(.011,.008),ch=.0004,screws=3,fil=.005)
    c.shaft('DH',-.560,-.438,.0085);c.on('DH',k.collar(.018,.0085,.008),-.436-.0)
    # dial plate on three pillars
    R=.146;yd=-.528
    c.st(b.lathe([(.016,-.003),(R+.006,-.003),(R+.010,0),(R+.010,.006),(R+.004,.010),(R-.002,.0065),(R-.002,.003),(.016,.003),(.016,-.003)],'brass',72),T(xD,yd,z2)@Rx(pi/2))
    c.st(b.lathe([(.014,.003),(R-.002,.003),(R-.002,.0046),(.014,.0046)],'enamel',64),T(xD,yd,z2)@Rx(pi/2))
    M=T(xD,yd-.0046,z2)@XZ;seg=[('RESET',0,1,'s4'),('READ THE SIXTEEN SLOTS',1,17,'s7'),('CHOOSE',17,18.5,'s0'),('CARRY',18.5,22.5,'s3'),('STEP',22.5,24,'s6')]
    ts=lambda t:pi/2-tau*t/24
    for nm,a,e,m in seg:
        n=max(3,int((e-a)*3));o=[(.142*cos(ts(a+.06+(e-a-.12)*i/n)),.142*sin(ts(a+.06+(e-a-.12)*i/n))) for i in range(n+1)]+[(.132*cos(ts(e-.06-(e-a-.12)*i/n)),.132*sin(ts(e-.06-(e-a-.12)*i/n))) for i in range(n+1)]
        c.st(k.plate(clean(o),.0006,m,(),0,0),M)
    tk=b.box(.010,.0014,.0007,'black',0);t2=b.box(.005,.0009,.0007,'black',0)
    for i in range(24):
        a=ts(i);c.st(tk,M@Rz(a)@T(.125,0,.0003));c.st(k.text(str(i),.0150,'black',.0008),M@T(.1085*cos(a),.1085*sin(a),.0003))
        for q in range(1,5):c.st(t2,M@Rz(ts(i+q/5))@T(.1275,0,.0003))
    for nm,a,e,m in seg:
        big=e-a>6;sz,sp_,rr_=(.0115,.092,.084) if big else (.0085,.066,.0885)
        for j,chh in enumerate(nm):
            q=ts((a+e)/2)+(len(nm)-1)/2*sp_-j*sp_
            if chh!=' ':c.st(k.text(chh,sz,'black',.0008),M@T(rr_*cos(q),rr_*sin(q),.0003)@Rz(q-pi/2))
    c.st(k.text('PROGRAMME',.0125,'black',.0008),M@T(0,.044,.0003));c.st(k.text('24 ticks = 1 word',.0088,'black',.0008),M@T(0,-.046,.0003))
    # hand
    hd=k.plate(clean(arc(0,0,.013,.35,pi-.35,10)[::-1][:0]+[(-.0035,-.045),(.0035,-.045)]+arc(0,0,.0115,-1.2,1.2,8)+[(.0042,.030),(.0030,.085),(.0065,.100),(0,.130),(-.0065,.100),(-.0030,.085),(-.0042,.030)]+arc(0,0,.0115,pi-1.2,pi+1.2,8)),.0022,'blued',[circ(.005,14)],.0005)
    c.on('DH',b.join([(hd,Rx(pi)),(b.lathe([(.005,-.004),(.0095,-.004),(.0105,-.002),(.0105,.004),(.005,.004)],'gilt',22),T())]),-.5415,0,0)
    c.on('DH',b.lathe([(0,-.004),(.0075,-.004),(.0085,-.002),(.0085,.003),(0,.003)],'gilt',20),-.5565)
    ln=(L['yFP']-.018)-(yd+.003);pl=b.lathe([(.004,-ln/2),(.0095,-ln/2),(.0095,-ln/2+.004),(.0065,-ln/2+.008),(.0055,0),(.0065,ln/2-.008),(.0095,ln/2-.004),(.0095,ln/2),(.004,ln/2),(.004,-ln/2)],'brass',18)
    for x,z in((5.235,z2),(5.404,.600),(5.416,.785)):
        c.st(pl,T(x,yd+.003+ln/2,z)@AY);c.st(k.bolt(.0065,'blued'),T(x,L['yFP']+.018,z)@Rx(-pi/2))
    # rear bearing of the dial arbor on a little column, collars
    yb=.572;z0=z1
    c.st(b.lathe([(0,.098),(.027,.098),(.028,.101),(.028,.106),(.020,.112),(.013,.122),(.0105,.14),(.0095,.32),(.0105,.46),(.015,.475),(.016,.480),(.013,.486),(.012,z0-.016),(0,z0-.016)],'green',28),T(xD,yb,0));c.st(b.lathe([(.0107,-.020),(.0185,-.020),(.0205,-.018),(.0205,.018),(.0185,.020),(.0107,.020),(.0107,-.020)],'bronze',28),T(xD,yb,z0)@AY);c.st(k.oil(.7),T(xD,yb,z0+.0185))
    for i in range(3):a=tau*i/3+.5;c.st(k.bolt(.0050,'brass'),T(xD+.0215*cos(a),yb+.0215*sin(a),.1055) )
    c.on('DA',k.collar(.0185,.0105,.010),.602);c.on('DA',k.collar(.0185,.0105,.010),-.028);c.on('DA',k.collar(.0185,.0105,.010),-.430)
def crank(c):
    """winding crank for the square of the drum arbor, hung on a peg of the front plate"""
    k=c.k;b=c.b;x,z=6.066,.505;y0=c.L['yFP']-.018;R=.185
    c.st(b.lathe([(0,-.001),(.0165,-.001),(.0165,.003),(.0090,.006),(.0075,.008),(.0075,.056),(.0118,.057),(.0118,.061),(.004,.064),(0,.064)],'brass',24),T(x,y0,z)@Rx(pi/2))
    M=T(x,y0-.028,z-.0033)@XZ
    hub=k.plate(circ(.0205,28),.044,'brass',[rect(-.0108,-.0108,.0108,.0108)],.0014)
    o=clean([(.020*cos(a),.020*sin(a)) for a in np.linspace(-.9,pi+.9,18)]+[(-.0100,-.034),(-.0080,-R+.020)]+[(.0125*cos(a),-R+.0125*sin(a)) for a in np.linspace(pi-.75,tau+.75,16)]+[(.0080,-R+.020),(.0100,-.034)])
    c.st(b.join([(hub,T()),(k.plate(o,.0085,'steel',[circ(.0192,24),circ(.0055,14,0,-R)],.0014),T(0,0,.0135)),(b.cyl(.0056,.118,'steel',14,.0006,z0=.008),T(0,-R,0)),
        (b.lathe([(.0056,.0180),(.0115,.0180),(.0120,.0195),(.0120,.0250),(.0105,.0265),(.0056,.0265)],'brass',20),T(0,-R,0)),
        (b.lathe([(.0056,.0268),(.0100,.0268),(.0125,.040),(.0142,.060),(.0128,.082),(.0118,.092),(.0142,.104),(.0135,.112),(.0095,.117),(.0056,.117)],'walnut',20),T(0,-R,0)),(k.screw(.0080,.003),T(0,-R,.1235)),(k.screw(.0080,.003),T(0,-R,.0093)@Rx(pi)),
        (k.screw(.0036,.002),T(0,.0198,-.010)@Rx(-pi/2))]),M)
