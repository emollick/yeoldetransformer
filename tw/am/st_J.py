# st_J.py : the two boards beside the works. Left: the loss recorder, a pen that draws the loss on a sheet of paper. Right: the fact board, 56 three-sided blocks (YES, NO, PERHAPS) with a lamp each.
from W_lib import *
from mathutils import Vector
R_=G.REC;F_=G.FACT;P_=G.PPX
def build(b):
    S=lambda:Asm(b)
    def stand(a,w,zb,zt):
        """two columns with feet, a lattice girder between them"""
        for s in(-1,1):
            x=s*w;column(a,x,.075,.085,zb-.0,.034)
            P=[(-.40,0),(.40,0),(.40,.018),(.10,.052),(.055,.085),(-.055,.085),(-.10,.052),(-.40,.018)];a.sp([(q[0]+.075,q[1]) for q in P],x-.026,x+.026,'green',(),.004)
            for q in(-.37,.37):a.turn((x,.075+q,.0),'+z',[(0,0),(.034,0),(.034,.012),(.026,.022),(0,.022)],'green',18)
            a.ring((x,.075,.11),'+z',.046,.030,.010,'gilt',20)
        z0,z1=.30,.52;a.box(-w,w,.060,.090,z0,z0+.022,'green',.003);a.box(-w,w,.060,.090,z1-.022,z1,'green',.003);n=5;d=2*w/n
        for i in range(n):
            x=-w+(i+.5)*d
            for s in(-1,1):a.bar((x-s*(d/2-.02),.075,z0+.02),(x+s*(d/2-.02),.075,z1-.02),.016,.008,'green',up=(0,1,0))
            a.turn((x,.069,(z0+z1)/2),'-y',[(0,0),(.022,0),(.022,.004),(.012,.008),(0,.008)],'brass',18)
    def case(a,x0,x1,z0,z1,y0,y1,hole,top=True):
        a.fp(rect(x0,x1,z0,z1),y0,y1,'W.wood',[rect(*hole)] if hole else (),.007)
        if hole:a.fp(rect(hole[0]-.012,hole[1]+.012,hole[2]-.012,hole[3]+.012),y0-.006,y0+.004,'brass',[rect(*hole)],.0018)
        a.fp(rect(x0+.012,x1-.012,z0+.012,z1-.012),y0-.0016,y0+.002,'brass',[rect(x0+.019,x1-.019,z0+.019,z1-.019)],.0006)
        if top:a.box(x0-.02,x1+.02,y0-.018,y1+.012,z1,z1+.028,'W.wood',.006);a.box(x0-.032,x1+.032,y0-.030,y1+.016,z1+.028,z1+.046,'W.wood',.005)
        a.box(x0-.02,x1+.02,y0-.018,y1+.012,z0-.028,z0,'W.wood',.006)
    def crest(a,w,z,y0,y1,h):
        C=[(w*cos(t*RAD),z+h*sin(t*RAD)) for t in range(0,181,9)];a.fp(C,y0,y1,'W.wood',(),.004);a.line(C,'f',y0,-1,d=.015,w=.003,m='brass')
        a.turn((0,(y0+y1)/2,z+h-.003),'+z',[(0,0),(.034,0),(.034,.008),(.018,.012),(.014,.02),(.026,.034),(.034,.052),(.030,.072),(.014,.092),(.010,.104),(0,.116)],'brass',20)
    # ---------------------------------------------------------------- the row of numbers above the sheet (perplexity), standing parts
    cs=P_['cs'];yc,zc=cs['y'],cs['z'];hy,hz=P_['hy'],P_['hz'];XN=[P_['x0']+P_['pitch']*i for i in range(P_['n'])];Gx,Gz=P_['G'];Dx,Dz=P_['dr']['x'],P_['dr']['z'];Ix,Iz=P_['I'];yg,ys=P_['yg'],P_['ys'];GL=1/P_['lh']
    def stage(a):
        z0,z1=P_['z0'],P_['z1'];w=.845;yf,yb=-.102,.052;ho=rect(-.806,.806,2.868,3.132)
        for x,y,q0,q1 in((.865,-.030,2.800,2.815),(.873,-.066,2.815,2.831),(.880,-.104,2.831,z0)):a.box(-x,x,y,.072,q0,q1,'W.wood',.005)            # corbels that carry the stage
        a.box(-w,w,yf+.012,yb,z0,z0+.012,'W.wood',.002);a.box(-w,w,yf+.012,yb,z1-.012,z1,'W.wood',.002)
        a.fp(rect(-w,w,z0,z1),yf,yf+.012,'W.wood',[ho],.002)
        for s in(-1,1):a.box(s*.837-.008,s*.837+.008,yf+.012,yb,z0+.012,z1-.012,'W.wood',.002)
        a.box(-.829,.829,yb-.008,yb,z0+.012,z1-.012,'W.wood',0);a.fp(rect(-.829,.829,z0+.012,z1-.012),yb-.0095,yb-.008,'green',(),0)
        a.fp(rect(-.818,.818,2.856,3.144),yf-.005,yf+.003,'brass',[ho],.0016)
        a.fp(rect(-w+.010,w-.010,z0+.008,z1-.008),yf-.0016,yf+.002,'brass',[rect(-w+.016,w-.016,z0+.014,z1-.014)],.0006)
        me=plateM(b,.36,.048,'PERPLEXITY',.032,'enamel','black',.004);a.add(me,T(0,yf,3.1705)@RX(pi/2))
        a.box(-w-.02,w+.02,yf-.020,yb+.012,z1,z1+.028,'W.wood',.006);a.box(-w-.032,w+.032,yf-.032,yb+.016,z1+.028,z1+.046,'W.wood',.005)
        # bar with the holes for the push rods, hinge rod on little posts, bearings of the camshaft
        a.box(-.829,.829,yc-.010,yc+.010,2.9795,2.9855,'brass',.0012);a.rod((-.829,hy,hz),(.829,hy,hz),.0025,'steel',10)
        for i in range(-1,25,2):x=P_['x0']+(i+.5)*P_['pitch'];a.sp(fil([(hy-.0065,hz+.006),(hy-.0065,hz-.006),(yc-.009,2.985),(yc+.009,2.985),(hy+.0065,hz-.004),(hy+.0065,hz+.006)],.004,2,30),x-.0018,x+.0018,'brass',(),.0006)
        for i in(-1,5,11,17,23):
            x=P_['x0']+(i+.5)*P_['pitch'];a.box(x-.0055,x+.0055,yc-.013,yc+.013,z0+.012,zc-.004,'green',.002);a.ring((x-.006,yc,zc),'+x',.0150,.0072,.012,'brass',18);a.oil((x,yc,zc+.0145),'+z',.0035)
        # left side: the casting that carries the wheels between cord and camshaft
        P=fil([(-.857,2.600),(-.857,2.786),(-.900,2.800),(-.972,2.880),(-1.016,2.994),(-1.110,2.994),(-1.118,2.880),(-1.166,2.790),(-1.160,2.690),(-1.090,2.625),(-.985,2.600)],.018,4)
        ho=[circ(.030,18,(Gx+.058*cos(t*RAD),Gz+.058*sin(t*RAD))) for t in(30,102,174,246,318)]
        a.fp(P,-.030,-.018,'green',ho,.0022);a.line(P,'f',-.030,-1,.0085,.002,'gilt',ho);a.box(-.858,-.845,-.030,.054,2.604,2.782,'green',.002)
        for z in(2.625,2.693,2.761):
            for y in(.012,.040):a.bolt((-.858,y,z),'-x',.005)
        # axles
        a.cyl((Dx,-.018,Dz),'-y',.0055,.090,'steel',14);a.cyl((Ix,-.018,Iz),'-y',.0040,.045,'steel',12);a.nut((Ix,-.0615,Iz),'-y',.0075,.004);a.cyl((Gx,-.018,Gz),'-y',.0065,.072,'steel',14);a.nut((Gx,-.0830,Gz),'-y',.011,.006)
        for x,z,r in((Dx,Dz,.014),(Ix,Iz,.010),(Gx,Gz,.018)):a.ring((x,-.030,z),'-y',r,.004,.012,'brass',20)
        # guides of the rack, bearing at the end of the camshaft
        for z in(2.874,2.979):
            for s in(-1,1):a.box(Gx+s*.0090-.0045,Gx+s*.0090+.0045,-.082,-.030,z-.005,z+.005,'brass',.0012)
            a.box(Gx-.0135,Gx+.0135,-.0862,-.0812,z-.006,z+.006,'brass',.0012)
            for s in(-1,1):a.screw((Gx+s*.0095,-.0862,z),'-y',.0028)
        x=Gx-.030;a.box(x-.008,x+.008,yc-.013,-.030,zc-.016,zc+.016,'green',.003);a.ring((x-.0095,yc,zc),'+x',.0125,.0072,.019,'brass',18)
        a.ring((-.853,yc,zc),'-x',.0165,.0072,.006,'brass',20);a.ring((-.845,yc,zc),'-x',.021,.0072,.008,'brass',20)
        # post that holds the end of the cord
        x,y,z=P_['ax'],P_['cy'],P_['cz'];a.rod((x,R_['pen']+.003,z),(x,y-.006,z),.0032,'steel',10);a.turn((x,y+.005,z),'-y',[(0,0),(.0062,0),(.0062,.002),(.0040,.0035),(.0040,.0065),(.0062,.008),(.0062,.010),(0,.0105)],'brass',14)
    def mech():
        """the parts that move: drum, idler, gear, spiral cam, rack, camshaft, push rods, numbers"""
        m=P_['m'];T1,T2,T3=P_['T'];gw=.010;at=lambda y:T(0,y,0)@RX(pi/2)                                     # wheels seen from the front: x right, y up
        dr=P_['dr'];r=dr['r']-.0017;yd=P_['cy'];a=S();a.add(gear2(b,T1,m,gw,'steel',.0056,uc=.1),at(yg));a.ring((0,-.060,0),'-y',.0105,.0056,.0060,'brass',18)
        a.turn((0,yd+.0145,0),'-y',[(.0056,0),(.0540,0),(.0545,.0008),(.0545,.0022),(.0530,.0030),(r,.0032),(r,.0258),(.0530,.0260),(.0545,.0268),(.0545,.0282),(.0540,.0290),(.0300,.0290),(.0300,.0380),(.0285,.0400),(.0056,.0400)],'brass',40)
        for k in range(6):t=k*pi/3;a.screw((.0235*cos(t),yd+.0145-.0400,.0235*sin(t)),'-y',.0028)
        for k in range(5):t=k*2*pi/5+.3;a.turn((.0415*cos(t),yd+.0145-.0288,.0415*sin(t)),'-y',[(0,0),(.0062,0),(.0062,.0006),(0,.0006)],'dark',14)
        a.node('J.dr')
        a=S();a.add(gear2(b,T2,m,gw,'steel',.0041,5,.0075,rim=1.6,bev=0),at(yg));a.node('J.id')
        a=S();a.add(gear2(b,T3,m,gw,'brass',.0066,6,.020,rim=1.9,bev=0,nf=4),at(yg));a.ring((0,-.060,0),'-y',.016,.0066,.006,'brass',20);a.node('J.sn')
        # spiral cam. Angle psi from the top, against the clock; at the top now lies the place for loss = lmax - psi/turn
        ro,f0,k,tn,lm=P_['ro'],P_['f0'],P_['k'],P_['turn'],P_['lmax'];f=lambda q:f0+k*(min(25.,math.exp(max(0.,lm-max(0.,q)/tn)))-1);N=300;qe=lm*tn+.12;pt=[]
        for i in range(N+1):
            q=-.10+(qe+.10)*i/N;e=1e-4;A=lambda u:(f(u)*cos(pi/2+u),f(u)*sin(pi/2+u));p0,p1,c=A(q-e),A(q+e),A(q);tx,ty=p1[0]-p0[0],p1[1]-p0[1];l=hypot(tx,ty);nx,ny=ty/l,-tx/l
            if nx*c[0]+ny*c[1]<0:nx,ny=-nx,-ny
            pt.append((c[0]-ro*nx,c[1]-ro*ny))
        r0,r1=f0-ro,f0+k*24-ro;q0,q1=qe,2*pi-.10
        pt+=[(R*cos(pi/2+q),R*sin(pi/2+q)) for q,R in((q0+.05,r0+.0006),(q0+.11,r0+.0040),(q0+.16,r0+.0110),(q0+.22,r0+.0260),(q0+.265,r1-.0130),(q0+.31,r1-.0036),(q0+.35,r1-.0005))]
        a=S();ho=circ(.0066,18);a.add(plate(b,clean(pt,4e-4),-.006,.006,'steel',[ho],.0012),at(ys));a.ring((0,ys-.006,0),'-y',.0155,.0066,.0045,'brass',20)
        M=T(.052*cos(145*RAD),ys-.0064,.052*sin(145*RAD))@RX(pi/2)@RZ((lm-1.2)*tn)                         # lettering that stands upright when the loss is 1.2
        a.add(txt(b,'e',.046,'black',3),M@T(-.0155,-.004,0));a.add(txt(b,'loss',.0200,'black',3),M@T(.0125,.0135,0));a.node('J.sc')
        # roller, its fork and the rack. Origin: centre of the roller
        a=S();a.cyl((0,ys+.005,0),'-y',ro,.010,'steel',20);a.rod((0,ys+.0095,0),(0,ys-.0095,0),.0026,'brass',10)
        for s in(-1,1):a.fp(fil([(-.0052,-.0045),(.0052,-.0045),(.0052,.0130),(-.0052,.0130)],.003,3),ys+s*.0075-.0018,ys+s*.0075+.0018,'brass',(),.0006)
        a.box(-.0052,.0052,ys-.0093,ys+.0093,.0095,.0155,'brass',.0012);yr=yc-P_['rp'];a.box(-.0040,.0040,ys-.0030,ys+.0035,.015,.062,'steel',.0008)
        p_=pi*m;za=zc-(Gz+f0);M=Matrix(((0,0,-1,0),(0,1,0,yr),(1,0,0,za-11.5*p_),(0,0,0,1)));a.add(b.rack(m,13,.0080,.0080,'steel'),M);zt=za+1.0*p_;a.box(-.0055,.0055,yr-.0090,yr-.0015,zt,zt+.005,'brass',.001);a.node('J.ra')
        # camshaft: a cam for every number, high from the half below it upwards
        a=S();a.cyl((Gx-.048,0,0),'+x',.0070,.806+.018-(Gx-.048),'steel',16);a.add(gear2(b,12,m,.012,'brass',.0069,uc=.1),T(Gx,0,0)@MS);st=P_['step'];rp_=P_['ramp']
        for i,x in enumerate(XN):
            n=i+1;c0=(n-1.5)*st;w=rp_*st
            def R(t):                                                                                        # t: turn of the shaft at which this place lies on top, 0 .. 2 pi
                if n==1:return cs['hi']
                up=0 if t<c0-w else 1 if t>c0+w else (lambda u:u*u*(3-2*u))((t-c0+w)/(2*w));e0,e1=24*st+.20,24*st+.60
                return cs['lo']+(cs['hi']-cs['lo'])*up*(1 if t<e0 else 0 if t>e1 else 1-(lambda u:u*u*(3-2*u))((t-e0)/(e1-e0)))
            ts=sorted(set([2*pi*j/36 for j in range(36)]+([] if n==1 else [c0+w*q for q in(-1,-.6,-.3,0,.3,.6,1)])));ts=[t%(2*pi) for t in ts];ts.sort()
            a.sp([(R(t)*cos(pi/2+t),R(t)*sin(pi/2+t)) for t in ts],x-.006,x+.006,'gilt' if n==25 else 'brass',(),.0008);a.ring((x+.006,0,0),'+x',.0125,.0069,.005,'steel',14)
        a.node('J.cs')
        # push rod: stands on the cam, its upper end is a small rack. Origin: the place where it touches the cam
        a=S();L=hz-(zc+cs['hi']);hr=P_['hr'];mn=2*hr/12;pn=pi*mn;a.turn((0,0,0),'+z',[(0,0),(.0022,.0006),(.0034,.0024),(.0034,.006),(.0026,.0075),(.0026,L-.018),(0,L-.018)],'steel',10)
        M=Matrix(((0,0,1,0),(0,-1,0,-P_['hd']),(1,0,0,L-4.5*pn),(0,0,0,1)));
        o=[];t=tan(20*RAD)
        for k in range(9):c=k*pn;o+=[(c-pn/4-1.25*mn*t,-1.25*mn),(c-pn/4+mn*t,mn),(c+pn/4-mn*t,mn),(c+pn/4+1.25*mn*t,-1.25*mn)]
        o+=[(8.5*pn,-1.25*mn),(8.5*pn,-.0085),(-.5*pn,-.0085),(-.5*pn,-1.25*mn)];a.add(prism(b,o[::-1],-.003,.003,'steel'),M);me=a.mesh()
        for i in range(25):b.node(f'J.r.{i}',me)
        # the numbers. Origin on the hinge
        for i in range(25):
            a=S();a.cyl((-.024,0,0),'+x',.0046,.048,'brass',12);a.add(gear2(b,12,mn,.0062,'steel',.0030,uc=.1,bev=0,nf=3),MS)
            for s in(-1,1):a.box(s*.0165-.0035,s*.0165+.0035,-.0060,.0010,-.0010,.0300,'brass',.001)
            P=rrect(-.0280,.0280,.0120,.1060,.006,3);a.fp(P,-.0085,-.0058,'red' if i==24 else 'enamel',(),.0008);a.fp(P,-.0060,-.0054,'black',(),0);ink='cream' if i==24 else 'black';a.line(P,'f',-.0085,-1,.0034,.0009,ink)
            def t_(s,size,z,w):
                me=txt(b,s,size,ink,2);xs=[v.co.x for v in me.vertices];W=max(xs)-min(xs);a.add(me,front(0,-.0089,z)@Matrix.Diagonal((min(1,w/W),1,1,1)))
            if i==24:t_('OVER',.021,.084,.044);t_('24',.056,.047,.043)
            else:t_(str(i+1),.064,.059,.043)
            a.node(f'J.n.{i}')
    # ================================================================ recorder
    a=S();a.M=T(R_['x'],R_['y'],0)@RZ(R_['yaw']);x0,x1,z0,z1=R_['px0'],R_['px1'],R_['pz0'],R_['pz1']
    stand(a,.62,z0-.10,0);case(a,x0-.085,x1+.085,z0-.13,z1+.12,0,.06,(x0-.012,x1+.012,z0-.012,z1+.012),False);a.box(x0-.02,x1+.02,.012,.05,z0-.02,z1+.02,'W.wood',0)
    stage(a);crest(a,.42,P_['z1']+.046,-.098,-.056,.15)
    me=plateM(b,.46,.085,'LOSS RECORDER',.050,'enamel','black',.005);a.add(me,T(0,-.100,P_['z1']+.046+.060)@RX(pi/2))
    # corner clips of the paper
    for sx,x in((1,x0),(-1,x1)):
        for sz,z in((1,z0),(-1,z1)):a.fp([(x,z),(x+sx*.05,z),(x,z+sz*.05)] if sx*sz>0 else [(x,z),(x,z+sz*.05),(x+sx*.05,z)],.0,.008,'brass',(),.0008)
    # rails for the pen's beam, lead screw below
    for z in(z1+.062,z0-.066):
        a.rod((x0-.06,R_['pen']+.016,z),(x1+.06,R_['pen']+.016,z),.0085,'steel',14)
        for s in(-1,1):
            x=(x0-.06) if s<0 else (x1+.06);a.box(x-.016,x+.016,R_['pen'],.002,z-.016,z+.016,'brass',.003);a.turn((x+s*.016,R_['pen']+.016,z),'+x' if s>0 else '-x',[(.010,0),(.010,.004),(.006,.008),(0,.009)],'brass',14)
    z=z0-.103;a.box(x0-.076,x0-.046,R_['pen'],.002,z-.016,z+.016,'brass',.003);a.box(x1+.046,x1+.076,R_['pen'],.002,z-.016,z+.016,'brass',.003);a.put()
    # lead screw with a gear at its end. origin: left bearing
    a=S();L=x1-x0+.12;sg=8;lead=.016;st=6;nz=int(L/lead*st);v=[];f=[]
    for i in range(nz+1):
        for k in range(sg):ph=((i/st)-k/sg)%1;r=.0068+.0014*max(-1,min(1,(abs(ph-.5)*2-.5)*3.4));c=2*pi*k/sg;v.append((lead*i/st,r*cos(c),r*sin(c)))
    for i in range(nz):
        for k in range(sg):p=i*sg+k;q=i*sg+(k+1)%sg;f.append((p,q,q+sg,p+sg))
    f+=[[k for k in range(sg)],[nz*sg+k for k in range(sg)][::-1]];a.add(b.raw(v,f,'steel',70));a.add(b.gear(.003,24,.012,'brass',.006),T(L+.034,0,0)@RY(pi/2));a.cyl((L,0,0),'+x',.005,.045,'steel',10);a.node('J.ls')
    # beam that travels along the paper; pen on its slide. origins on the axis of the beam, at z=0 of the paper's lower edge / at the pen's point
    a=S();H_=z1-z0;a.box(-.0075,.0075,-.004,.004,-.066,H_+.062,'brass',.0012)
    for z in(-.066,H_+.062):a.box(-.024,.024,-.006,.030,z-.013,z+.013,'brass',.003);a.screw((-.015,-.006,z),'-y',.004);a.screw((.015,-.006,z),'-y',.004)
    a.box(-.012,.012,-.002,.028,-.116,-.079,'brass',.002)
    zp=P_['cz']-P_['bp']['r']-z0;yp=P_['cy']-R_['pen'];a.fp(rrect(-.036,.036,zp-.015,zp+.023,.008),-.012,-.006,'brass',(),.0012)
    for s in(-1,1):a.rod((s*P_['bp']['dx'],-.008,zp),(s*P_['bp']['dx'],yp-.005,zp),.0026,'steel',8)
    a.node('J.beam')
    def sheave(r,nm):
        a=S();a.add(b.pulley(r,.006,'brass',.0026,20,.0022),RX(pi/2));return a.mesh()
    sh=sheave(P_['bp']['r'],'b')
    for q in(0,1):b.node(f'J.b.{q}',sh)
    b.node('J.b.2',sheave(P_['sp']['r'],'s'))
    # the pen itself: a writing pen whose steel nib touches the paper beside the beam and whose holder leans to the right and out of the sheet. It is clamped to a slide that sits a little higher on the beam, so that nothing hides the nib
    bz=P_['sp']['dz']-.0235;pn=-R_['pen']-.005;dv=Vector((.42,-.72,.55)).normalized();up=Vector((0,-1,0));ex=dv.cross(up).normalized();ey=dv.cross(ex);M1=T(0,pn,0)@Matrix((ex,ey,dv)).transposed().to_4x4();f=1.3      # its own frame: z along the pen, away from the point
    a=S();a.box(-.017,.017,-.012,.009,bz-.016,bz+.016,'steel',.002);a.screw((-.006,-.012,bz-.002),'-y',.004,'brass');zq=P_['sp']['dz'];a.box(-.006,.006,-.0122,-.004,bz+.012,zq+.008,'steel',.001);a.rod((0,-.010,zq),(0,yp-.005,zq),.0026,'steel',8)
    s1=bz/dv.z;c1=Vector((0,pn,0))+dv*s1;a.box(.015,c1.x-.008,c1.y-.0035,c1.y+.0035,bz-.006,bz+.006,'brass',.0012);L_=lambda *q:[(r*f,z*f) for r,z in q]
    a.M=M1@Matrix.Diagonal((1,.42,1,1));a.turn((0,0,0),'+z',L_((0,.001),(.0010,.0035),(.0042,.0150),(.0062,.0260),(.0062,.0330),(.0050,.0430),(0,.0430)),'steel',24)
    a.M=M1;a.turn((0,0,0),'+z',L_((0,-.0006),(.0012,.0010),(.0020,.0050),(.0026,.0085),(0,.0085)),'blued',12)
    a.turn((0,0,0),'+z',L_((0,.0385),(.0058,.0385),(.0074,.0420),(.0074,.0520),(.0064,.0540),(0,.0540)),'brass',24)
    a.turn((0,0,0),'+z',L_((0,.0535),(.0066,.0535),(.0078,.0640),(.0088,.0900),(.0090,.1200),(.0082,.1600),(.0066,.1900),(0,.1900)),'black',28)
    a.ring((0,0,s1-.0070),'+z',.0145,.0078,.0140,'brass',28,.0018);a.ring((0,0,.152*f),'+z',.0090*f,.0060*f,.0030*f,'brass',24)
    a.turn((0,0,0),'+z',L_((0,.1895),(.0068,.1895),(.0074,.1915),(.0074,.1960),(.0052,.2010),(.0030,.2040),(0,.2048)),'brass',24)
    a.M=Matrix();a.node('J.pen')
    mech()
    # ================================================================ fact board
    a=S();a.M=T(F_['x'],F_['y'],0)@RZ(F_['yaw']);dx,dz=F_['dx'],F_['dz'];X=lambda c:F_['x0']+c*dx;Z=lambda r:F_['z0']-r*dz
    lx=X(0)-dx/2-.29;x0,x1=lx-.02,X(6)+dx/2+.03;z1,z0=Z(0)+.175,Z(7)-.10;xm=(x0+x1)/2
    ho=[rect(X(c)-.012-F_['len']/2-.004,X(c)-.012+F_['len']/2+.004,Z(r)-.060,Z(r)+.060) for c in range(7) for r in range(8)]
    stand(a,.62,z0+.02,0);a.fp(rect(x0,x1,z0,z1),0,.016,'W.wood',ho,.0015)
    a.box(x0,x1,.016,.11,z0,z0+.02,'W.wood',.002);a.box(x0,x1,.016,.11,z1-.02,z1,'W.wood',.002);a.box(x0,x0+.02,.016,.11,z0+.02,z1-.02,'W.wood',.002);a.box(x1-.02,x1,.016,.11,z0+.02,z1-.02,'W.wood',.002);a.add(b.raw([(x0+.01,.10,z0+.01),(x1-.01,.10,z0+.01),(x1-.01,.10,z1-.01),(x0+.01,.10,z1-.01)],[(0,1,2,3)],'black'))
    a.fp(rect(x0+.012,x1-.012,z0+.012,z1-.012),-.0016,.002,'brass',[rect(x0+.019,x1-.019,z0+.019,z1-.019)],.0006)
    a.box(x0-.02,x1+.02,-.018,.122,z1,z1+.028,'W.wood',.006);a.box(x0-.032,x1+.032,-.030,.126,z1+.028,z1+.046,'W.wood',.005);a.box(x0-.02,x1+.02,-.018,.122,z0-.028,z0,'W.wood',.006)
    M0=a.M;a.M=M0@T(xm,0,0);crest(a,.42,z1+.046,.02,.065,.15);me=plateM(b,.50,.085,'FACTS TO LEARN',.050,'enamel','black',.005);a.add(me,T(0,.018,z1+.046+.060)@RX(pi/2));a.M=M0
    for r in range(8):me=plateM(b,.255,.072,G.WORDS[G.NOUNS[r]],.046,'enamel','black',.004);a.add(me,T(lx+.135,0,Z(r))@RX(pi/2))
    for c in range(7):me=plateM(b,.174,.054,G.WORDS[G.ADJS[c]],.032,'enamel','black',.004);a.add(me,T(X(c),0,Z(0)+.112)@RX(pi/2))
    for c in range(7):
        for r in range(8):a.turn((X(c)+F_['lamp'],0,Z(r)),'-y',[(0,0),(.0150,0),(.0150,.003),(.0125,.006),(.0110,.006),(.0095,.002),(0,.002)],'brass',16)
    a.put()
    # a block: three faces. origin on its axis (x). face 0 looks at the visitor at rest
    R=F_['R'];L=F_['len'];a=S();V=[];Fc=[]
    tri=[(-R*.5,R*.866),(-R*.5,-R*.866),(R,0)]                                   # (y,z): first face is the one at y=-R/2
    ins=.006;faces=[(0,1,'enamel','YES','black',.058),(1,2,'black','NO','enamel',.058),(2,0,'W.ochre','PERHAPS','black',.034)]
    a.sp(fil(tri,.004,2,30),-L/2,L/2,'brass',(),.0015)
    for i,j,m,w,ink,sz in faces:
        p,q=tri[i],tri[j];ny,nz=(p[0]+q[0])/2,(p[1]+q[1])/2;d=hypot(ny,nz);ny/=d;nz/=d;up=((p[0]-q[0]),(p[1]-q[1]));l=hypot(*up);up=(up[0]/l,up[1]/l)
        Mx=Matrix(((1,0,0,0),(0,up[0],ny,ny*d),(0,up[1],nz,nz*d),(0,0,0,1)));h=l/2-.0085;w_=L/2-.004;Pq=rrect(-w_,w_,-h,h,.004,2);a.add(plate(b,Pq,-.0005,.0012,m,(),.0004),Mx);a.add(txt(b,w,sz,ink),Mx@T(0,0,.0015))
    me=a.mesh()
    lampon=S();lampon.turn((0,0,0),'-y',[(0,-.004),(.0095,-.004),(.0105,.002),(.0090,.0075),(.005,.0105),(0,.0115)],'W.lamp',14);lo=lampon.mesh()
    lampoff=S();lampoff.turn((0,0,0),'-y',[(0,-.004),(.0090,-.004),(.0098,.002),(.0084,.0070),(.005,.0097),(0,.0107)],'W.glass',14);lf=lampoff.mesh()
    for k in range(56):b.node(f'J.f.{k}',me);b.node(f'J.on.{k}',lo);b.node(f'J.of.{k}',lf)
