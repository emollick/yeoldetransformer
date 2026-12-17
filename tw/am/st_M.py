# st_M.py : putting the machine together. Two setting benches (one for each wall) and the crane for the rack with the tablets.
# A setting bench: the tray with the gauge plates of a wall lies on it. A bridge with a tall ladder runs along two rails from column to column. At each stop 12 (13) pins come down on the steps of one plate.
# Each pin pulls a wire, the wire turns a small drum, the gear on the drum's axle moves a toothed bar, and the finger on the bar pushes one pulley of the wall to its place.
from W_lib import *
B_=G.BENCH;CN=G.CRANE
def rack(L0,L1,m,h=.009):
    """toothed bar along x: teeth up, pitch line at y=0, a gap at x=0"""
    p=pi*m;P=[];k0=int(math.ceil(L0/p+.5));k1=int(math.floor(L1/p-.5))
    for k in range(k0,k1):
        c=(k+.5)*p;P+=[(c-p*.36,-1.2*m),(c-p*.14,.95*m),(c+p*.14,.95*m),(c+p*.36,-1.2*m)]
    return clean([(L0,-h)]+[(L0,-1.2*m)]+P+[(L1,-1.2*m),(L1,-h)])[::-1]
def build(b):
    S=lambda:Asm(b)
    yt,yg=B_['yt'],B_['yg'];hx=B_['hx'];y1,y0=B_['rail'];zr,rr=B_['zr'],B_['rr'];uf,ub=B_['uy'];m=B_['m']
    # ================================================================ parts that are the same on both benches
    a=S();a.turn((0,0,0),'+z',[(0,0),(.0012,.0004),(.0030,.0045),(.0030,.018),(.0026,.020),(.0026,.120)],'steel',10);c0,c1=B_['col'],B_['col']+B_['col2']
    a.turn((0,0,0),'+z',[(.0026,.119),(.0026,c0),(.0060,c0),(.0070,c0+.001),(.0070,c1-.001),(.0060,c1),(.0026,c1+.0005),(.0026,B_['pin']-.006),(.0036,B_['pin']-.005),(.0036,B_['pin']-.001),(.0020,B_['pin']),(0,B_['pin'])],'brass',12);pin=a.mesh()
    def wheel(T):
        r=m*T/2;a=S();a.add(gear2(b,T,m,.010,'brass',.0048,5,.0105,rim=2.0),T_(0,yg,0)@AX['-y'])
        a.turn((0,-.4155,0),'+y',[(0,0),(.0165,0),(.0165,.0016),(.0118,.0024),(.0118,.0086),(.0165,.0094),(.0165,.0110),(.0090,.0120),(.0060,.0150),(.0060,.0480),(0,.0480)],'brass',20)      # wire drum between two flanges
        a.turn((0,yg+.0050,0),'+y',[(0,0),(.0230,0),(.0240,.0008),(.0240,.0130),(.0230,.0138),(.0075,.0138),(.0075,.0300),(0,.0300)],'bronze',24)                                             # spring barrel
        a.turn((0,-.4200,0),'+y',[(0,0),(.0040,.0006),(.0060,.0030),(.0060,.0046),(0,.0046)],'steel',12);a.box(.0085,.0125,-.4166,-.4152,-.0012,.0012,'black',0);return a.mesh()
    W_={}
    for W in B_['walls']:
        I='M.'+W['id']+'.';C=W['id']=='C';n=W['rows'];lane=[W['x0']+W['dx']*h for h in range(n)];zp=W['zp'];zf=W['zf'];top=zp[-1]+.100;bx0,bx1=W['bed']
        # ---------------------------------------------------------------- pins, wheels, bars, fingers
        for h in range(n):b.node(I+f'p.{h}',pin)
        for h in range(n):
            t=round(2*W['r'][h]/m)
            if t not in W_:W_[t]=wheel(t)
            b.node(I+f'g.{h}',W_[t])
        yb=B_['yb'];ya=-.062 if C else -.047
        if C:                                                                       # bar along x, teeth up; the arm goes through the ladder to the wall and ends in a small trapdoor that lets pulleys pass one way
            a=S();a.fp(rack(-.265,.262,m),yb-.005,yb+.003,'steel',(),.0004);a.box(-.266,-.262,yb-.0065,yb+.0045,-.0105,.0030,'brass',.0008);a.box(.259,.263,yb-.0065,yb+.0045,-.0105,.0030,'brass',.0008)
            dz=W['piv']-(zp[0]-zf[0]-W['r'][0]);a.box(-.011,.011,yb-.004,yb+.010,dz-.006,-.006,'brass',.001);a.box(-.0035,.0035,yb+.006,ya+.012,dz-.0035,dz+.0035,'blued',.001);a.ring((0,ya-.004,dz),'+y',.0062,.0022,.018,'brass',12)
            a.screw((0,yb-.004,-.010),'-y',.0032);bar=a.mesh()
            a=S();L=W['fl'];a.fp([(-.0030,.0),(-.0026,-L+.004),(-.0006,-L),(.0012,-L),(.0026,-L+.003),(.0030,0)],ya-.001,ya+.011,'steel',(),.0005);a.cyl((0,ya-.0060,0),'+y',.0026,.022,'steel',10,.0005);flap=a.mesh()
            for h in range(n):b.node(I+f'r.{h}',bar);b.node(I+f'f.{h}',flap)
        else:                                                                        # bar across both uprights, finger straight back; a second, upright toothed bar is clamped to it where its gear stands
            a=S();a.box(-hx-.012,hx+.012,yb+.011,yb+.018,-.0045,.0045,'steel',.0008)
            for s in(-1,1):a.box(s*hx-.0165,s*hx+.0165,yb+.010,uf-.0005,-.0115,.0115,'brass',.0015);a.screw((s*hx,yb+.010,0),'-y',.0036)
            fx=W['fx'];a.box(fx-.009,fx+.009,yb+.008,yb+.021,-.0085,.0085,'brass',.001);a.box(fx-.0032,fx+.0032,yb+.018,ya+.012,-.0034,.0034,'blued',.001);a.cyl((fx,ya-.002,0),'+y',.0042,.018,'steel',12);a.screw((fx,yb+.008,0),'-y',.0030);bar=a.mesh()
            a=S();a.box(-.158,.158,yb+.011,yb+.018,-.0045,.0045,'steel',.0008)
            for s in(-1,1):a.box(s*hx-.0165,s*hx+.0165,yb+.010,uf-.0005,-.0115,.0115,'brass',.0015)
            a.box(-.009,.009,yb+.008,yb+.021,-.0085,.0085,'brass',.001);a.box(-.0032,.0032,yb+.018,-.112,-.0034,.0034,'blued',.001);a.cyl((0,-.118,0),'+y',.0050,.020,'steel',12);bar13=a.mesh()
            a=S();P=rack(-.012,.222,m,.0075);a.fp([(y,x) for x,y in P][::-1],yb-.005,yb+.003,'steel',(),.0004);a.box(.0020,.0150,yb-.006,yb+.012,-.0085,.0085,'brass',.001);a.screw((.0085,yb-.006,0),'-y',.0028);rk=a.mesh()
            for h in range(n):b.node(I+f'r.{h}',bar if h<12 else bar13);b.node(I+f'k.{h}',rk)
        # ---------------------------------------------------------------- lifting bar under the collars of the pins
        a=S();x0,x1=lane[0]-.022,lane[-1]+.022;hs=[circ(.0040,10,(x,yt)) for x in lane];a.tp(rrect(x0,x1,yt-.013,yt+.013,.006,3),-.0040,0,'steel',hs,.0005)
        for x in(x0+.007,x1-.007):a.cyl((x,yt,-.0060),'+z',.0040,.105,'steel',10,.0006);a.cyl((x,yt,.0995),'+z',.0062,.0055,'brass',12)
        a.node(I+'lb')
        # ---------------------------------------------------------------- bridge: two arched sides on four wheels, guides of the pins, ladder with the axle bearings
        a=S();zw=B_['zw'];wr=B_['wr']
        for s in(-1,1):
            x=s*hx;Q=fil([(y0-.040,zw-.012),(y0+.036,zw-.012),(y0+.046,zw+.05),(yt-.044,.728),(yt+.044,.728),(y1-.046,zw+.05),(y1-.034,zw-.012),(y1+.036,zw-.012),(y1+.026,.70),(y1+.014,.872),(yt+.03,.880),(yt-.03,.880),(y0-.014,.872),(y0-.030,.70)],.018,5)
            a.sp(Q,x-.008,x+.008,'green',(),.0022);a.line(Q,'s',x+s*.008,s,d=.0075,w=.0018)
            for y in(y0,y1):a.cyl((x-.014,y,zw),'+x',.0065,.028,'steel',12);a.turn((x-.0055 if s>0 else x-.0055,y,zw),'+x',[(.0065,-.016),(wr+.005,-.016),(wr+.005,-.013),(wr,-.012),(wr,.023),(wr+.005,.024),(wr+.005,.027),(.0065,.027)],'steel',26);a.turn((x+s*.0215,y,zw),'+x' if s>0 else '-x',[(0,0),(.011,0),(.012,.001),(.012,.004),(.005,.007),(0,.007)],'brass',14)
        for z in(.738,.845):                                                                                          # guides of the pins
            a.tp(rrect(-hx-.010,hx+.010,yt-.012,yt+.012,.004,2),z,z+.012,'brass',[circ(.0034,10,(x,yt)) for x in lane]+[circ(.0045,10,(x,yt)) for x in(x0+.007,x1-.007)],.0008)
            for s in(-1,1):a.bolt((s*(hx+.0005),yt,z+.012),'+z',.0034)
        a.box(-hx-.008,hx+.008,y0-.016,y0-.004,.800,.866,'green',.002)
        a.add(plateM(b,.262,.040,'FIRST WALL' if C else 'SECOND WALL',.026,'enamel','black',.0028),front(0,y0-.016,.834))
        for s in(-1,1):a.add(b.lathe([(0,0),(.0085,0),(.0085,.003),(.0050,.006),(.0050,.044),(.0085,.047),(.0085,.050),(0,.050)],'brass',14),T_(s*.112,y0-.016,.772)@AX['-y'])
        a.box(-hx-.004,hx+.004,y0-.012,y0+.002,.758,.800,'green',.002);a.turn((-.135,y0-.058,.772),'+x',[(0,0),(.0095,.001),(.0115,.010),(.0120,.060),(.0135,.135),(.0120,.210),(.0115,.260),(.0095,.269),(0,.270)],'W.wood',18)
        # ladder
        for s in(-1,1):
            x=s*hx;P=rect(x-.0095,x+.0095,uf,ub);a.box(x-.0095,x+.0095,uf,ub,.60,top,'green',.002);a.box(x-.0050,x+.0050,uf-.0016,uf+.001,.90,top-.03,'gilt',.0004)
            a.box(x-.015,x+.015,uf-.006,ub+.008,.875,.915,'brass',.002);a.bolt((x,uf-.006,.886),'-y',.0040);a.bolt((x,uf-.006,.904),'-y',.0040)
            a.box(x-.013,x+.013,uf-.005,ub+.005,top-.018,top,'brass',.002)
            a.turn((x,(uf+ub)/2,top),'+z',[(0,0),(.012,0),(.012,.004),(.006,.008),(.005,.014),(.011,.022),(.0135,.031),(.011,.040),(.004,.047),(0,.050)],'gilt',16)
            a.rod((x,y0+.004,.866),(x,uf-.004,2.15),.0050,'brass',10);a.add(b.lathe([(0,0),(.010,0),(.010,.004),(.004,.012),(0,.012)],'brass',12),T_(x,y0+.004,.866))
        hd=fil([(-hx-.02,top-.030),(hx+.02,top-.030),(hx+.02,top-.010),(.05,top+.018),(0,top+.030),(-.05,top+.018),(-hx-.02,top-.010)],.012,4);a.fp(hd,uf-.001,uf+.010,'green',(),.002);a.line(hd,'f',uf-.001,-1,d=.006,w=.0016)
        for h in range(n):
            xw=lane[h]-B_['rd'];z=zp[h];w=.018
            Q=fil([(-hx,z-w/2),(xw-.030,z-w/2),(xw-.017,z-.019),(xw+.017,z-.019),(xw+.030,z-w/2),(hx,z-w/2),(hx,z+w/2),(xw+.030,z+w/2),(xw+.017,z+.019),(xw-.017,z+.019),(xw-.030,z+w/2),(-hx,z+w/2)] if abs(xw)<hx-.052 else ([(-hx,z-.019),(xw+.017,z-.019),(xw+.030,z-w/2),(hx,z-w/2),(hx,z+w/2),(xw+.030,z+w/2),(xw+.017,z+.019),(-hx,z+.019)] if xw<0 else [(-hx,z-w/2),(xw-.030,z-w/2),(xw-.017,z-.019),(hx,z-.019),(hx,z+.019),(xw-.017,z+.019),(xw-.030,z+w/2),(-hx,z+w/2)]),.006,3)
            a.fp(Q,uf-.002,uf+.007,'green',(),.0014);a.ring((xw,uf-.008,z),'+y',.0125,.0062,.018,'bronze',16)
            if C:                                                                                                       # guides of the toothed bar on both uprights
                zb=z-W['r'][h]
                for s in(-1,1):a.box(s*hx-.011,s*hx+.011,yb-.0085,uf+.001,zb-.0155,zb-.0105,'brass',.0008);a.box(s*hx-.011,s*hx+.011,yb-.0085,yb-.0062,zb-.0155,zb+.0055,'brass',.0006);a.box(s*hx-.011,s*hx+.011,yb-.0085,uf+.001,zb+.0038,zb+.0078,'brass',.0008)
            x=-hx if xw>0 else hx;a.turn((x,uf-.0005,z),'-y',[(0,0),(.0125,0),(.0132,.0008),(.0132,.0026),(.0120,.0034),(0,.0034)],'enamel',20);a.add(txt(b,str(h+1) if h<12 else 'R',.0135),front(x,uf-.0040,z))
        a.node(I+'br')
        # ---------------------------------------------------------------- bench: two rails on cast beams, cross ties with a plank for the tray, legs on castors
        a=S();L=bx1-bx0
        for y in(y0,y1):
            a.cyl((bx0,y,zr),'+x',rr,L,'steel',14,.002)
            Q=fil([(y-.016,zr-.012),(y-.016,zr-.018),(y-.005,zr-.024),(y-.005,zr-.060),(y-.018,zr-.066),(y-.018,zr-.074),(y+.018,zr-.074),(y+.018,zr-.066),(y+.005,zr-.060),(y+.005,zr-.024),(y+.016,zr-.018),(y+.016,zr-.012),(y+.006,zr-.008),(y-.006,zr-.008)],.002,2);a.sp(Q[::-1],bx0,bx1,'green',(),.001)
            for x in(bx0-.010,bx1):a.box(x,x+.010,y-.022,y+.022,zr-.078,zr+.026,'brass',.002)
        k=max(2,round(L/.62))
        for i in range(k+1):
            x=bx0+.06+(L-.12)*i/k;a.box(x-.014,x+.014,y0+.002,y1-.002,zr-.052,zr-.030,'green',.002);a.box(x-.012,x+.012,yt-.036,yt+.036,zr-.032,zr-.008,'green',.002)
            a.bolt((x,yt-.030,zr-.008),'+z',.004)
        a.box(bx0+.02,bx1-.02,yt-.034,yt+.034,zr-.008,zr+.0245,'W.wood',.003);F=rect(bx0+.02,bx1-.02,zr-.006,zr+.022);a.line(F,'f',yt-.034,-1,d=.006,w=.0016,m='brass')
        xs=[-2.95,-1.65,-.36] if C else [.45,1.48,2.51,3.54,4.57]
        if not C:xs=[-.22]+xs+[5.18]
        for x in xs:
            Q=fil([(y0-.014,zr-.074),(y1+.014,zr-.074),(y1+.016,zr-.12),(y1+.004,.20),(y1+.022,.085),(y1+.022,.060),(y1-.050,.060),(y1-.066,.10),(y0+.066,.10),(y0+.050,.060),(y0-.022,.060),(y0-.022,.085),(y0-.004,.20),(y0-.016,zr-.12)],.016,4)
            ho=[fil([(y0+.026,.135),(y1-.026,.135),(y1-.022,zr-.12),(y0+.022,zr-.12)],.03,5)];a.sp(Q,x-.013,x+.013,'green',ho,.003)
            for s in(-1,1):a.line(Q,'s',x+s*.013,s,d=.0085,w=.0018,holes=ho)
            for y in(y0,y1):
                a.box(x-.017,x+.017,y-.016,y+.016,.052,.066,'brass',.002);a.box(x-.017,x-.013,y-.010,y+.010,.018,.056,'steel',.001);a.box(x+.013,x+.017,y-.010,y+.010,.018,.056,'steel',.001);a.turn((x,y+.011,.026),'-y',[(0,0),(.022,0),(.026,.003),(.026,.019),(.022,.022),(0,.022)],'steel',20)
        a.rod((xs[0],(y0+y1)/2,.155),(xs[-1],(y0+y1)/2,.155),.009,'brass',12)
        a.node(I+'bed')
    # ================================================================ crane
    a=S();ya,yb_=CN['run'];zb=CN['zb']
    for x in CN['x']:
        P=[(x-.050,zb-.055),(x+.050,zb-.055),(x+.050,zb-.047),(x+.006,zb-.042),(x+.006,zb+.062),(x+.050,zb+.067),(x+.050,zb+.075),(x-.050,zb+.075),(x-.050,zb+.067),(x-.006,zb+.062),(x-.006,zb-.042),(x-.050,zb-.047)]
        a.fp(P,ya,yb_,'green',(),.001)
        for y in(ya,yb_):a.box(x-.055,x+.055,y-.008,y+.008,zb-.075,zb+.080,'brass',.003)
        for i in range(5):y=ya+.35+(yb_-ya-.7)*i/4;a.box(x-.060,x+.060,y-.04,y+.04,zb+.074,zb+.086,'green',.002);[a.rod((x+s*.045,y,zb+.08),(x+s*.045,y,7.42),.008,'steel',8) for s in(-1,1)]
    a.put('M.run')
    # trolley with the chain hoist. origin: on the runway, above the hook (y), height 0
    zt=CN['zt'];a=S()
    for s in(-1,1):
        Q=fil([(-.15,zb-.085),(-.15,zb+.035),(-.06,zb+.045),(.06,zb+.045),(.15,zb+.035),(.15,zb-.085),(.07,zt-.16),(-.07,zt-.16)],.02,4);a.sp(Q,s*.066-.006,s*.066+.006,'green',(),.002);a.line(Q,'s',s*.072,s,d=.010,w=.0022)
        for y in(-.095,.095):a.cyl((s*.066-.012,y,zb-.018),'+x',.008,.024,'steel',10);a.turn((s*.058,y,zb-.018),'-x' if s>0 else '+x',[(0,0),(.034,0),(.034,.004),(.028,.006),(.028,.024),(0,.024)],'steel',20)
    a.cyl((-.080,0,zt),'+x',.012,.160,'steel',14);a.turn((-.040,0,zt),'+x',[(.012,0),(.060,0),(.060,.010),(.046,.018),(.046,.062),(.060,.070),(.060,.080),(.012,.080)],'bronze',26)              # load sheave
    h_=CN['hand'];zh=CN['zh'];a.box(-.016,.016,h_+.02,-.10,zt-.030,zt+.005,'green',.003);a.ring((-.022,h_,zh),'+x',.030,.011,.044,'bronze',20);a.box(-.014,.014,h_-.016,h_+.016,zh+.02,zt+.0,'green',.002)
    a.box(-.016,.016,-.20,-.06,zt-.06,zt+.02,'green',.004);tr=a.mesh();b.node('M.tr.0',tr);b.node('M.tr.1',tr)
    # hand wheel that the endless chain turns. origin on its axle (along x)
    a=S();r=CN['hr'];a.turn((-.012,0,0),'+x',[(r-.018,0),(r+.006,0),(r+.006,.003),(r-.004,.008),(r-.004,.016),(r+.006,.021),(r+.006,.024),(r-.018,.024),(r-.018,0)],'brass',36);a.turn((-.018,0,0),'+x',[(0,0),(.020,0),(.020,.036),(0,.036)],'brass',18)
    for i in range(6):t=2*pi*i/6;a.rod((0,.016*cos(t),.016*sin(t)),(0,(r-.014)*cos(t),(r-.014)*sin(t)),.0055,'brass',8)
    hw=a.mesh();b.node('M.hw.0',hw);b.node('M.hw.1',hw)
    # hook block. origin: where the hook carries
    a=S();P=ribbon_([(.030,.012),(.026,-.010),(.006,-.022),(-.016,-.016),(-.026,.004),(-.020,.026),(-.004,.042),(0,.060),(0,.085)],.010,.020);a.sp(P,-.009,.009,'steel',(),.003)
    z=CN['block'];a.cyl((0,0,.078),'+z',.013,.030,'brass',14)
    for s in(-1,1):a.sp(fil([(-.032,z-.045),(.032,z-.045),(.046,z),(.032,z+.045),(-.032,z+.045),(-.046,z)],.014,4),s*.026-.003,s*.026+.003,'green',(),.0015)
    a.cyl((-.034,0,z),'+x',.008,.068,'steel',12);a.turn((-.020,0,z),'+x',[(.008,0),(.040,0),(.040,.006),(.030,.011),(.030,.029),(.040,.034),(.040,.040),(.008,.040)],'bronze',24);a.box(-.030,.030,-.018,.018,.100,.112,'green',.003)
    hb=a.mesh();b.node('M.hb.0',hb);b.node('M.hb.1',hb)
    # swan-neck frame: bolted to a bracket of the tablet rack (y -.16..-.02, top z 5.060), reaches over the endless chain to a point above the rack's centre. World coordinates of the finished machine, x from its middle
    a=S();e=CN['eye'];y_=CN['y'];zt0=5.060
    Q=fil([(-.165,zt0),(-.015,zt0),(-.015,zt0+.012),(-.040,zt0+.020),(-.050,zt0+.060),(-.046,5.205),(-.020,5.262),(.030,5.290),(y_+.040,5.300),(y_+.060,5.335),(y_+.045,5.395),(y_,5.420),(-.030,5.415),(-.095,5.375),(-.128,5.290),(-.130,zt0+.060),(-.140,zt0+.020),(-.165,zt0+.012)],.016,5)
    ho=[circ(.015,18,(y_,e-.012)),fil([(-.105,5.150),(-.072,5.150),(-.070,5.215),(-.044,5.285),(-.075,5.330),(-.104,5.285)],.010,4)]
    a.sp(Q,-.011,.011,'green',ho,.003)
    for s in(-1,1):a.line(Q,'s',s*.011,s,d=.009,w=.0020,holes=ho);a.ring((s*.011-(0 if s>0 else .004),y_,e-.012),'+x',.026,.015,.004,'brass',22)
    a.box(-.040,.040,-.165,-.015,zt0-.0005,zt0+.010,'green',.002)
    for s in(-1,1):
        for y in(-.145,-.035):a.bolt((s*.028,y,zt0+.010),'+z',.0058)
    cf=a.mesh();b.node('M.cf.0',cf);b.node('M.cf.1',cf)
    # links of the load chain: long axis z, flat in xz
    L=CN['link'];R=.0062;w=.0105;pts=[(w*cos(t),0,(L/2-R+.003)*(1 if sin(t)>=0 else -1)+w*sin(t)*1.0) for t in[pi*i/6 for i in range(7)]]+[(w*cos(t),0,-(L/2-R+.003)+w*sin(t)) for t in[pi+pi*i/6 for i in range(7)]]
    V=[];F=[];n=len(pts);k=6
    for i,p in enumerate(pts):
        p=Vector(p);q=(Vector(pts[(i+1)%n])-Vector(pts[i-1])).normalized();u=Vector((0,1,0));v=q.cross(u)
        for j in range(k):t=2*pi*j/k;V.append(tuple(p+(u*cos(t)+v*sin(t))*.0034))
    for i in range(n):
        for j in range(k):F.append((i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j))
    lk=b.raw(V,F,'steel',80)
    for i in range(160):b.node(f'M.ln.{i}',lk)
def T_(x,y,z):return Matrix.Translation((x,y,z))
def ribbon_(P,w,w2):
    from st_L import ribbon,smooth
    return ribbon(smooth(P,4),w,w2)
