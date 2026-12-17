# STATION E : magazines, gates, griffe, chain of hooks, chute, keyboard, counter, bell and all 288 tablets.
# All numbers that move come from st_E.js (geo()), so that mesh and motion share one source.
from E_lib import *
import tablet as TAB
GE=None
def build(b):
    global GE
    GE=geo();only=os.environ.get('E_ONLY');P=[tablets,chain,sprockets,rails,tower,drive,chute,frame,magazines,gates,cornice,griffe,keyboard,counter,bell]
    for f in P:
        if only and f.__name__ not in only.split(','):continue
        f(b)
def G(*k):
    g=GE['G']
    for q in k:g=g[q]
    return g
XV=lambda v:-.05+.22*v
# ================================================================================================ tablets
def tablets(b):
    m=json.load(open(H+'/model.json'))
    for v in range(24):
        me=slim(TAB.tablet(b,v,m))
        for k in range(12):b.node(f'E.tab.{v}.{k}',me)
def slim(me):
    """the shared tablet mesh with the doubled vertices of its lettering welded and the hidden back faces of the letters removed (same shape, half the vertices)"""
    bm=bmesh.new();bm.from_mesh(me);bl=[i for i,x in enumerate(me.materials) if x.name=='black']
    dead=[f for f in bm.faces if f.material_index in bl and abs(f.normal.y)>.9 and f.normal.y*f.calc_center_median().y<0]
    bmesh.ops.delete(bm,geom=dead,context='FACES');bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bm.to_mesh(me);bm.free();return wn(me)
# ================================================================================================ chain
def fig8(p,r,w,n=9):
    a=58
    return arc((p/2,0),r,-180+a,180-a,n)+[(0,w)]+arc((-p/2,0),r,a,360-a,n)+[(0,-w)]
def chain(b):
    p=G('P');A=Asm(b)
    for s in (-1,1):
        y0,y1=sorted((s*.0055,s*.0084));A.fp(fig8(p,.0114,.0078),y0,y1,'steel',bev=.0006)
        A.ring((s*p/2,-.0053,0),'+y',.0095,.004,.0106,'bronze',12,.0008)
    inner=A.mesh();A=Asm(b)
    for s in (-1,1):
        y0,y1=sorted((s*.0090,s*.0116));A.fp(fig8(p,.0117,.0080),y0,y1,'blued',bev=.0006)
        A.turn((s*p/2,-.0136,0),'+y',[(0,0),(.0034,0),(.0048,.0012),(.0048,.0021),(.0040,.0021),(.0040,.0251),(.0048,.0251),(.0048,.0260),(.0034,.0272),(0,.0272)],'gilt',9)
    outer=A.mesh()
    for i in range(G('NL')):b.node(f'E.ln.{i}',inner if i%2==0 else outer)
    # hook : hanger riveted to a long pin (origin = chain pin in the chain plane y=.215)
    A=Asm(b);y=lambda w:w-.215
    A.turn((0,y(.1692),0),'+y',[(0,0),(.0035,0),(.0046,.0011),(.0046,.0012),(.0070,.0012),(.0070,.0048),(.0046,.0048)],'gilt',10)        # rivet head and front collar
    A.turn((0,y(.1814),0),'+y',[(.0046,0),(.0072,0),(.0066,.004),(.0066,.018),(.0078,.0205),(.0078,.0222),(.0046,.0222)],'bronze',12)     # distance sleeve up to the chain plate
    o=[(-.0125,-.0212),(-.0085,-.0212),(-.0085,-.0118)]+[(-.0055,-.0094),(.0055,-.0094)]+[(.0085,-.0118),(.0085,-.0212),(.0125,-.0212),(.0125,-.0085)]+arc((0,0),.0106,-28,208,10)+[(-.0125,-.0085)]
    A.fp(o,y(.1742),y(.1816),'brass',bev=.0007)
    for s in (-1,1):A.turn((s*.0085 if s>0 else -.0125,y(.178),-.0180),'+x',[(0,0),(.0052,0),(.0052,.004),(0,.004)],'brass',10)          # eyes of the fork
    A.spring((-.0185,y(.178),-.016),'+x',.0040,.0058,3.5,.0009,'blued',8,4)                                                              # torsion spring on the hinge pin
    A.tube([(-.0182,y(.178)-.0035,-.0145),(-.0182,y(.178)-.004,-.004),(-.0170,y(.178),-.0015),(-.0112,y(.178),-.002)],.0009,'blued',4)
    hk=A.mesh()
    # finger (origin = hinge)
    N=[(q[0]-.178,q[1]+.016) for q in GE['NOSE']]
    F=[(-.0215,-.0270),(-.0200,-.0365),(-.0120,-.0362),(-.0062,-.0312),(.0052,-.0050)]+arc((0,0),.0060,-20,175,6)+[(-.0056,-.0020),(-.0120,-.0236),(-.0155,-.0268)]
    A=Asm(b);A.sp(F,-.0042,.0036,'steel',bev=.0009)
    # nose : roof shaped on top (the ridge carries the plate), its underside rounded like the hole
    rd=G('ridge');V=[];n=len(N);sec=((rd[0],.0016),(rd[1],.0004),(0.,.0004+rd[3]*(0-rd[1])/(rd[2]-rd[1])),(rd[2],.0004+rd[3]))
    for x,dz in sec:
        zr=-.0430+.016-dz;up=.0120-sqrt(.0120**2-x*x)+abs(x)*.11
        V+=[(x,y,min(z,zr+(.0012 if -.0370<y<-.0366 else 0)) if i<4 else z+up) for i,(y,z) in enumerate(N)]
    A.add(b.raw(V,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(3) for i in range(n)]+[list(range(n))[::-1],list(range(3*n,4*n))],'bronze'))
    A.turn((-.0074,0,0),'+x',[(.0020,0),(.0044,0),(.0050,.0008),(.0050,.0140),(.0044,.0148),(.0020,.0148)],'bronze',10)
    A.cyl((-.0190,0,0),'+x',.0022,.0376,'steel',8,.0004)
    A.sp(capsule((0,0),(.009,.024),.0078,5,.0058),.0135,.0172,'steel',bev=.0005)
    A.turn((.0130,.009,.024),'+x',[(0,0),(.0030,0),(.0030,.0046),(.0022,.0052),(.0022,.0062),(.0040,.0068),(.0045,.0078),(.0045,.0122),(.0036,.0132),(0,.0132)],'bronze',10)
    fg=A.mesh()
    for k in range(G('NH')):b.node(f'E.hk.{k}',hk);b.node(f'E.fg.{k}',fg)
def sprocket(b,N,p,hub=.05,arms=6,bore=.012,w=.0094,roll=.0096,tip=.0105,m='brass'):
    """roller chain sprocket in its own plane, a seat (gap) centred on +x ; pitch circle N p/2pi"""
    R=N*p/(2*pi);ro=roll+.0003;da=2*pi/N;o=[]
    for k in range(N):
        a=da*k
        for q in (-62,-31,0,31,62):  # seat: arc of the roller circle about (R,0)
            x=R-ro*cos(q*RAD);y=ro*sin(q*RAD);o.append((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)))
        c=a+da/2
        for r,h in ((R+.0030,-.0052),(R+tip,-.0020),(R+tip,.0020),(R+.0030,.0052)):
            x,y=r,h;o.append((x*cos(c)-y*sin(c),x*sin(c)+y*cos(c)))
    H_=[circ(bore,16)];r1=R-.026;r0=hub
    for k in range(arms):
        a0=360*k/arms;a1=360*(k+1)/arms;d1=.011/r1/RAD;d0=.013/r0/RAD;n=max(4,int((a1-a0)/9))
        H_.append(arc((0,0),r1,a0+d1,a1-d1,n)+arc((0,0),r0,a1-d0,a0+d0,max(2,n//2)))
    return plate(b,o,-w/2,w/2,m,H_,.0007)
def sprockets(b):
    p=G('P')
    def wheel(N,front,back,shaft0,shaft1,extra=None,arms=6,hub=.048,m='brass',nut=True):
        """front/back: hub faces along local z (toward the viewer +), shaft from shaft0 to shaft1"""
        A=Asm(b);A.add(sprocket(b,N,p,hub,arms,m=m))
        A.turn((0,0,0),'+z',[(.0125,back),(.026,back),(.030,back+.003),(.034,-.007),(.044,-.0047),(.044,.0047),(.034,.007),(.030,front-.003),(.026,front),(.0125,front)],'brass',24)
        A.cyl((0,0,shaft0),'+z',.0122,shaft1-shaft0,'steel',18,.0015)
        if nut:A.turn((0,0,front),'+z',[(.0122,0),(.019,0),(.019,.004),(.015,.006),(.0122,.006)],'blued',6)
        r=N*p/2/pi-.019
        for k in range(arms):
            a=2*pi*(k+.0)/arms;A.turn((r*cos(a),r*sin(a),.0046),'+z',[(.0050,0),(.0050,.0016),(.0030,.0028),(0,.0028)],'gilt',8)
        if extra:extra(A)
        return A.mesh()
    s40=wheel(40,.022,-.018,-.128,.028,m='brass');s50=wheel(50,.022,-.018,-.075,.028,arms=7)
    b.node('E.spA',s40);b.node('E.spB',s40);b.node('E.spC',s50);b.node('E.spD',s50)
    def pin12(A):A.add(gear2(b,12,.003,.015,'gilt',.006,x=.35,nf=5,bev=0,uc=.12),T(0,0,.040));A.ring((0,0,.0315),'+z',.0125,.006,.001,'steel',14,0);A.ring((0,0,.0480),'+z',.0125,.006,.003,'steel',14)
    s58=wheel(58,.030,-.014,-.030,.075,pin12,arms=8,hub=.046,nut=False)
    b.node('E.spE',s58)
XG0=-4.96;BAY=.44;NB=24                     # girder bays ; girder y .27-.46, z 4.42-4.67
GX=[XG0+BAY*i for i in range(NB+1)]
YF,YB,ZG0,ZG1=.27,.46,4.42,4.67
# ================================================================================================ chain guides
def rails(b):
    A=Asm(b);ZR=G('ZR');XU=G('XU');ZT=G('ZT');dz=ZT-4.62
    def trail(x0,x1,zt):
        A.box(x0,x1,.2110,.2190,zt-.0255,zt,'steel',.0014);A.box(x0+.003,x1-.003,.2045,.2255,zt-.0345,zt-.0245,'green',.002)
    trail(-4.160,5.356,ZT-.0095);trail(-4.488,5.231,ZR-.0095)
    for x0,x1,xf0,xf1,z0,z1,zw in ((-4.5340,-4.5245,-4.5460,-4.5330,1.905,4.375,0),(XU+.0095,XU+.0190,XU+.0180,XU+.0312,1.905,4.715,G('ZW'))):
        for c0,c1,q in ((z0,zw-.045,0),(zw-.045,zw+.045,.0030),(zw+.045,z1,0)) if zw else ((z0,z1,0),):A.box(x0+q,x1,.2110,.2190,c0,c1,'steel',.0014)      # relieved for the tips of the count wheel's teeth
        A.box(xf0,xf1,.2045,.2255,z0+.003,z1-.003,'green',.002)
    A.put('E.rails')
    # brackets of the top run, one per girder bay
    A=Asm(b);d=dz;A.sp([(.2040,4.5765+d),(.2625,4.5765+d),(.2625,4.4950),(.2560,4.4950),(.2480,4.5300),(.2350,4.5560+d),(.2040,4.5660+d)],-.0055,.0055,'green',bev=.0012)
    A.box(-.020,.020,.2625,.270,4.470,4.590,'green',.0015)
    A.bolt((0,.2625,4.482),'-y',.0042);A.bolt((0,.2625,4.5855),'-y',.0034)
    A.box(-.012,.012,.2030,.2270,4.5700+d,4.5765+d,'brass',.001)
    br=A.mesh()
    for i,x in enumerate(GX[2:24]):b.put(br,(x,0,0),name=f'E.rb.{i}')
    # standards of the return run: on the girder (left), on the partitions (right)
    A=Asm(b);A.sp([(.2040,5.0760+d),(.2270,5.0760+d),(.2430,5.0500),(.2640,5.0000),(.2820,4.9000),(.2900,4.7800),(.3150,4.6780),(.2750,4.6780),(.2660,4.7800),(.2560,4.9000),(.2420,4.9800),(.2240,5.0380),(.2040,5.0600+d)],-.006,.006,'green',bev=.0014)
    A.sp([(.2340,5.0420),(.2470,5.0420),(.2960,4.7200),(.2790,4.7200)],-.0105,.0105,'green',bev=.001)
    A.box(-.028,.028,.270,.322,4.670,4.680,'green',.002);A.box(-.013,.013,.2030,.2270,5.0690+d,5.0760+d,'brass',.001)
    for x in (-.019,.019):A.bolt((x,.310,4.680),'+z',.0045)
    A.ring((-.0078,.2560,4.985),'+x',.012,.006,.0156,'brass',12)
    st=A.mesh()
    for i,x in enumerate(GX[2:11]):b.put(st,(x,0,0),name=f'E.rs.{i}')
    A=Asm(b);A.sp([(.2040,5.0760+d),(.2270,5.0760+d),(.2500,5.0300),(.3000,4.9850),(.3120,4.9530),(.2420,4.9530),(.2400,4.9700),(.2240,5.0330),(.2040,5.0600+d)],-.0042,.0042,'green',bev=.0012)
    A.box(-.013,.013,.2030,.2270,5.0690+d,5.0760+d,'brass',.001)
    st=A.mesh()
    for i in range(0,25,2):b.put(st,(-.16+.22*i,0,0),name=f'E.rt.{i}')
# ================================================================================================ left tower : hangs on the girder between the two vertical runs
def bearing(A,x,z,y0,y1,r=.024,bore=.0126,n=4,m='green',jewel='bronze',front='-y'):
    """flanged plain bearing on an axis along y: flange at y1 side, bush showing at y0"""
    L=y1-y0;A.turn((x,y0,z),'+y',[(bore,0),(r*.72,0),(r*.78,.002),(r*.92,L*.55),(r*1.45,L-.008),(r*1.5,L-.006),(r*1.5,L),(bore,L),(bore,0)],m,22)
    A.turn((x,y0-.0025,z),'+y',[(bore,0),(r*.60,0),(r*.64,.001),(r*.64,.004),(bore,.004),(bore,0)],jewel,16)
    for k in range(n):
        a=2*pi*(k+.5)/n;A.bolt((x+r*1.2*cos(a),y0+L-.0075,z+r*1.2*sin(a)),'-y',.0034)
def tower(b):
    A=Asm(b);cB,cC,cA=G('cB'),G('cC'),G('cA');xl,xr=-4.884,-4.546
    for s,x in ((1,xl),(-1,xr)):
        x0,x1=sorted((x,x+s*.0135));A.box(x0,x1,.2045,.2620,1.905,4.690 if s>0 else 4.380,'green',.002)
        x0,x1=sorted((x,x+s*.052));A.box(x0,x1,.2500,.2620,1.640,4.700,'green',.002)
        for k in range(15):A.bolt((x+s*.034,.2500,1.99+.19*k),'-y',.0034,'brass',False)
    # X lattice with rosettes
    n=9;z0=1.93;dz=(4.42-z0)/n;X0,X1=xl+.030,xr-.030
    for i in range(n):
        za,zb=z0+dz*i,z0+dz*(i+1)
        A.bar((X0,.2555,za),(X1,.2555,zb),.020,.005,'green');A.bar((X0,.2605,zb),(X1,.2605,za),.020,.005,'green')
        A.turn(((X0+X1)/2,.2530,(za+zb)/2),'-y',[(.018,0),(.018,.002),(.013,.004),(.006,.0045),(.006,.0075),(0,.009)],'brass',12)
        if i:A.bar((X0,.2580,za),(X1,.2580,za),.016,.006,'green')
    # head plate with the bearing of the upper left sprocket
    x,z=cC;hp=fil([(xl,4.690),(xr,4.690),(xr,4.780),(xr+.030,4.800),(xr+.030,4.870)]+arc((x,z),.102,20,160,10)+[(xl-.0,4.870),(xl,4.800)],.014);hh=[circ(.0135,18,(x,z)),circ(.030,14,(x-.135,z-.085)),circ(.030,14,(x+.072,z-.115)),circ(.022,12,(x-.06,z-.125))]
    A.fp(hp,.2480,.2620,'green',hh,.002);A.line(hp,'f',.2480,-1,holes=hh)
    bearing(A,x,z,.2362,.2480,.030)
    A.turn((x,.262,z),'+y',[(.034,0),(.034,.004),(.024,.010),(.0135,.010)],'green',20);A.oil((x,.242,z+.034))
    # pads to the girder
    for xx in (xl+.03,xr-.03):
        for zz in (4.445,4.645):A.box(xx-.026,xx+.026,.262,.270,zz-.020,zz+.020,'brass',.0015);A.bolt((xx,.250,zz),'-y',.0060)
    # gearbox at the foot : front plate (also carries the bottom sprocket), rear plate, pillars
    zc=cB[1];xs=[cB[0],-4.515,-4.315];R=G('tg','m')
    ears=[(-4.808,zc),(-4.622,zc+.122),(-4.622,zc-.122),(-4.405,zc+.122),(-4.405,zc-.122)]
    fo=[(xl,1.985),(xl,1.700),(-4.845,1.655),(-4.790,1.625),(-4.660,1.612),(-4.622,1.608),(-4.597,1.622),(-4.585,1.655),(-4.440,1.655),(-4.430,1.622),(-4.405,1.608),(-4.380,1.622),(-4.368,1.662),(-4.315,1.668)]+arc((-4.315,zc),.078,-75,75,8)+[(-4.368,1.838),(-4.380,1.878),(-4.405,1.892),(-4.430,1.878),(-4.442,1.860),(-4.442,2.010),(-4.450,2.018),(-4.492,2.018),(-4.500,2.010),(-4.500,1.845),(xr,1.845),(xr,1.985)]
    fo=fil(fo,.010);hh=[circ(.0135,16,(q,zc)) for q in xs]+[rrect(-4.835,-4.775,1.83,1.95,.014),rrect(-4.655,-4.60,1.895,1.962,.014),circ(.030,18,(-4.600,zc)),circ(.030,18,(-4.425,zc))]
    A.fp(fo,.2460,.2620,'green',hh,.002);A.line(fo,'f',.2460,-1,holes=hh)
    ro=[(-4.8300,zc)]+[(-4.822,1.728),(-4.780,1.705),(-4.655,1.655),(-4.645,1.622),(-4.622,1.608),(-4.597,1.622),(-4.580,1.660),(-4.440,1.655),(-4.430,1.622),(-4.405,1.608),(-4.380,1.622),(-4.368,1.662),(-4.315,1.676)]+arc((-4.315,zc),.074,-75,75,8)
    ro+=[(p[0],2*zc-p[1]) for p in ro[12:0:-1]]
    ro=fil(ro,.010);hh=[circ(.0135,16,(q,zc)) for q in xs]+[circ(.030,18,(-4.615,zc)),circ(.030,18,(-4.425,zc))]
    A.fp(ro,.3220,.3320,'green',hh,.002);A.line(ro,'f',.3320,1,holes=hh)
    for ex,ez in ears:
        A.turn((ex,.262,ez),'+y',[(.0125,0),(.0125,.006),(.0075,.012),(.0075,.030),(.0095,.032),(.0075,.034),(.0075,.048),(.0125,.054),(.0125,.060)],'brass',12)
        A.bolt((ex,.246,ez),'-y',.0055);A.bolt((ex,.332,ez),'+y',.0055)
    for q in xs[:1]:bearing(A,q,zc,.2362,.2460,.028)
    for q in xs[1:]:A.ring((q,.2430,zc),'+y',.024,.0126,.004,'bronze',18);A.oil((q,.2438,zc+.0250),'+z',.0055)
    for q in xs:A.ring((q,.332,zc),'+y',.022,.0126,.004,'bronze',18)
    # saddle to column P1 with the bearing of the drive shaft
    A.box(-4.345,-4.245,.332,.346,zc-.060,zc+.060,'green',.003)
    A.turn((-4.315,.334,zc),'+y',[(.0126,0),(.040,0),(.046,.004),(.046,.062),(.040,.074),(.026,.080),(.0126,.080)],'green',24)
    A.ring((-4.315,.413,zc),'+y',.022,.0126,.004,'bronze',18);A.oil((-4.315,.372,zc+.044))
    # struts to column P1
    for z in (2.62,3.52):
        A.box(xr-.052,xr+.004,.262,.272,z-.045,z+.045,'green',.002)
        for d in (-.028,.028):
            A.bar((xr-.026,.272,z+d),(-4.292,.372,z),.018,.010,'green',up=(0,0,1));A.bolt((xr-.026,.250,z+d),'-y',.0042)
        A.ring((-4.295,.375,z-.030),'+z',.046,.0345,.060,'green',20,.003);A.bolt((-4.295,.421,z),'+y',.006)
    A.put('E.tower')
# ================================================================================================ drive train to the bottom sprocket
def drive(b):
    t=G('tg');m=t['m'];A=Asm(b)
    gw=lambda T,arms,hub:gear2(b,T,m,.016,'brass',.012,arms,hub,nf=4,bev=0 if T>40 else .0005)
    # local z = -y : plane y .290-.306 -> z -.298
    A.add(gw(30,0,0),T(0,0,-.298));A.ring((0,0,-.290),'+z',.028,.012,.010,'brass',20);A.ring((0,0,-.3085),'+z',.026,.012,.0025,'bronze',18);A.screw((.0277,0,-.285),'+x',.003)
    for k in range(5):
        a=2*pi*(k+.5)/5;A.turn((.040*cos(a),.040*sin(a),-.2902),'+z',[(.007,0),(.007,.0008),(.0045,.0012),(0,.0012)],'dark',10)
    A.node('E.tg2')
    A=Asm(b);A.add(gw(70,6,.026),T(0,0,-.298));A.cyl((0,0,-.338),'+z',.0122,.098,'steel',16);A.ring((0,0,-.3100),'+z',.024,.012,.004,'gilt',18);A.ring((0,0,-.290),'+z',.024,.012,.008,'gilt',18)
    A.node('E.tg1')
    A=Asm(b);A.add(gw(30,0,0),T(0,0,-.298));A.ring((0,0,-.290),'+z',.028,.012,.010,'brass',20);A.ring((0,0,-.3085),'+z',.026,.012,.0025,'bronze',18);A.screw((.0277,0,-.285),'+x',.003)
    for k in range(5):
        a=2*pi*(k+.5)/5;A.turn((.040*cos(a),.040*sin(a),-.2902),'+z',[(.007,0),(.007,.0008),(.0045,.0012),(0,.0012)],'dark',10)
    A.cyl((0,0,-.438),'+z',.0122,.196,'steel',16)
    A.turn((0,0,-.440),'+z',[(0,0),(.030,0),(.034,.003),(.034,.012),(.026,.0145),(.018,.0150),(.018,.022),(.0122,.022)],'brass',24)
    for k in range(4):                                   # on the bolt circle of F's half coupling (same angles)
        a=(217.083+90*k)*RAD;A.bolt((.0268*cos(a),.0268*sin(a),-.4258),'+z',.0040,'blued',False)
    A.node('E.tg0')
# ================================================================================================ chute
def chute(b):
    A=Asm(b);XS=G('XS');L,R=XS-.105,XS+.105
    # right hand channel: guides the edge all the way into A's outer posts
    def chan(x0,s,z0,z1,gap=None):
        """x0 = inner face of the web, s=+1 web to the right"""
        X=lambda d:x0+s*d
        a,c=sorted((X(0),X(.0065)))
        for q0,q1 in ([(z0,z1)] if not gap else [(z0,gap[0]),(gap[1],z1)]):A.box(a,c,.1285,.1715,q0,q1,'brass',.0012)
        for y0,y1 in ((.1285,.1370),(.1630,.1715)):
            a,c=sorted((X(-.0085),X(.0065)));A.box(a,c,y0,y1,z0,z1-.0,'brass',.0012)
        # flared mouth
        for y0,y1,sy in ((.1285,.1340,-1),(.1660,.1715,1)):
            P=[(z1-.001,y0 if sy<0 else y1),(z1-.001,y0+.0085 if sy<0 else y1-.0085),(z1+.045,(y0-.012) if sy<0 else (y1+.012)),(z1+.045,(y0-.018) if sy<0 else (y1+.018))]
            a,c=sorted((X(-.0085),X(.0065)));A.sp([(p[1],p[0]) for p in P],a,c,'brass',bev=.001)
        P=[(X(.0),z1-.001),(X(.0065),z1-.001),(X(.020),z1+.045),(X(.0135),z1+.045)];A.fp(P if s>0 else P[::-1],.1285,.1715,'brass',bev=.001)
    chan(R+.0035,1,1.425,2.060)
    chan(L-.0035,-1,1.675,2.060,(1.878,1.930))          # window for the roller of the bell's trip lever
    # catches: four sprung rollers, two before and two behind, that stop the tablet by the lower edges of its enamel plates and are pushed aside as it falls on ; blocks and pins on the flanges
    CT=G('cat');pz=CT['pz']
    for sx in (-1,1):
        for sy in (-1,1):
            xr=XS+sx*CT['x'];yp=.15+sy*CT['pu'];a,c=sorted((XS+sx*.1012,XS+sx*.1138));y0,y1=sorted((.15+sy*.0212,.15+sy*.0335));A.box(a,c,y0,y1,pz-.0150,pz+.0090,'brass',.0012)
            for zz in (pz-.0095,):A.screw(((a+c)/2,.15+sy*.0335,zz),'-y' if sy<0 else '+y',.0032)
            A.rod((xr-sx*.0088,yp,pz),(XS+sx*.1118,yp,pz),.0025,'steel',8);A.cyl((xr-sx*.0092,yp,pz),'+x' if sx>0 else '-x',.0042,.0022,'blued',8);A.cyl((xr+sx*.0068,yp,pz),'+x' if sx>0 else '-x',.0040,.0030,'brass',10)
    # brackets of the right channel to column P1
    for z in (1.500,2.015):
        A.tp([(R+.0065,.1640),(R+.0100,.1300),(R+.0200,.1300),(R+.0240,.1900),(-4.318,.330),(-4.262,.345),(-4.262,.375),(-4.328,.375),(R+.0120,.2000)],z-.008,z+.008,'green',bev=.0015)
        A.ring((-4.295,.375,z-.028),'+z',.046,.0345,.056,'green',20,.003)
        A.bolt((R+.0200,.150,z-.0),'+x',.0040);A.bolt((-4.295,.329,z),'-y',.0055)
    # bracket of the left channel: from the tower's foot plate over the sprocket
    x1=L-.0035-.0065
    A.tp([(x1,.1300),(x1+.001,.1715),(x1-.012,.1850),(x1-.014,.2100),(-4.612,.2480),(-4.66,.2480),(x1-.034,.2100),(x1-.032,.1750),(x1-.014,.1300)],2.012,2.026,'green',bev=.0015)
    A.tp([(x1,.1300),(x1+.001,.1715),(x1-.012,.1850),(x1-.014,.2100),(-4.612,.2480),(-4.66,.2480),(x1-.034,.2100),(x1-.032,.1750),(x1-.014,.1300)],1.968,1.980,'green',bev=.0015)
    A.box(-4.672,-4.600,.2400,.2500,1.955,2.040,'green',.002)
    for x in (-4.660,-4.612):A.bolt((x,.2400,2.030),'-y',.0040)
    A.put('E.chute')
    A=Asm(b);v=(CT['pu']-CT['u'],CT['zr']-pz)                                                # arm of a catch, pivot at the origin, tablet on the +y side
    hb_=[circ(.0026,10)];A.sp(capsule((0,0),v,.0056,7,.0043),-.0060,-.0036,'blued',hb_,.0005);A.sp(capsule((0,0),(-.0020,.0150),.0050,6,.0034),-.0060,-.0036,'blued',hb_,.0005)
    A.turn((-.0065,0,0),'+x',[(.0026,0),(.0052,0),(.0056,.0005),(.0056,.0125),(.0052,.0130),(.0026,.0130)],'blued',12)
    A.turn((-.0030,v[0],v[1]),'+x',[(.0016,0),(CT['r']-.0005,0),(CT['r'],.0005),(CT['r'],.0055),(CT['r']-.0005,.0060),(.0016,.0060)],'bronze',18);A.cyl((-.0066,v[0],v[1]),'+x',.0018,.0108,'steel',8);A.cyl((.0034,v[0],v[1]),'+x',.0030,.0010,'steel',8)
    A.tube([(-.0030+.0090*k/40,.0062*cos(2*pi*4*k/40),.0062*sin(2*pi*4*k/40)) for k in range(41)]+[(.0060,.0076,-.0120),(.0060,.0060,-.0220)],.0007,'steel',5)
    me=A.mesh()
    for k in range(4):b.node(f'E.cat.{k}',me)
    # stripper: opens the finger as the hook runs down. It stands behind the tail button and pushes it toward the viewer
    A=Asm(b);S=GE['strip'];r=G('hk','tr')+.0002;x0,x1_=XS+.0196,XS+.0264
    P=[(y,z) for y,z in S];P.sort(key=lambda p:-p[1]);O=offset(P,r)                          # going down, left of the path = +y side
    O=[q for q in O];zt,zb=O[0][1],O[-1][1]
    poly=[(.1990,zt+.004),(.1990,zb-.004)]+O[::-1]
    A.sp(poly if area(poly)>0 else poly[::-1],x0,x1_,'steel',bev=.0006)
    for z in (1.926,1.846):
        A.tp([(x0+.001,.1935),(x1_,.1935),(x1_+.005,.1860),(-4.462,.1860),(-4.462,.2470),(-4.478,.2470),(-4.478,.1990),(x0+.001,.1990)],z-.006,z+.006,'green',bev=.001)
        A.screw((x0+.0001,.1962,z),'-x',.0026)
    A.box(-4.484,-4.456,.2400,.2470,1.834,1.938,'green',.0015)
    for z in (1.866,1.906):A.bolt((-4.470,.2400,z),'-y',.0042)
    A.put('E.strip')
    # cocking cam on the up run: stands before the tail button and pushes it back, the finger snaps shut
    A=Asm(b);S=GE['cock'];XU=G('XU');x0,x1_=XU+.0196,XU+.0264
    P=[(y,z) for y,z in S];P.sort(key=lambda p:p[1]);O=offset(P,r)                           # going up, left of the path = -y side
    yb=min(q[0] for q in O)-.010;poly=[(yb,O[-1][1]+.003),(yb,O[0][1]-.003)]+O
    A.sp(poly if area(poly)>0 else poly[::-1],x0,x1_,'steel',bev=.0006)
    zs=[q[1] for q in O];zm=(min(zs)+max(zs))/2
    for z in (min(zs)+.018,max(zs)-.018):
        A.tp([(x0,yb-.0005),(XU+.0320,yb-.0005),(XU+.0440,yb+.004),(XU+.0440,.2060),(XU+.0340,.2060),(XU+.0340,yb+.013),(XU+.0290,yb+.008),(x0,yb+.008)],z-.006,z+.006,'green',bev=.001)
        A.screw((XU+.0235,yb-.0000,z),'-y',.0030)
    A.box(XU+.0330,XU+.0450,.2000,.2080,min(zs),max(zs),'green',.0015)
    A.put('E.cock')
# ================================================================================================ frame
def column(b,h,r=.035):
    """fluted cast column from the floor to h ; origin on the floor"""
    A=Asm(b);n=16;P=[]
    for k in range(n):
        for d,q in ((0,1.),(.25,1.),(.5,.875),(.75,.93)):
            a=2*pi*(k+d)/n;P.append((r*q*cos(a),r*q*sin(a)))
    z0,z1=.235,h-.150
    A.add(prism(b,P,z0,z1,'green'))
    A.tp(rrect(-.060,.060,-.060,.060,.006),0,.030,'green',bev=.003)
    A.turn((0,0,.030),'+z',[(0,0),(.057,0),(.058,.006),(.052,.014),(.052,.020),(.056,.026),(.056,.034),(.046,.044),(.043,.060),(.0425,.130),(.0455,.138),(.0455,.150),(.040,.158),(.0385,.175),(.0425,.185),(.0425,.195),(.037,.205),(.034,.206)],'green',24)
    for z,r_ in ((.0562,.0576),(.172,.0462),(.219,.0432)):A.ring((0,0,z),'+z',r_,.030,.008,'brass',24,.002)
    A.turn((0,0,z1-.004),'+z',[(.032,0),(.0405,.004),(.0405,.012),(.034,.018),(.034,.070),(.0375,.080),(.044,.092),(.054,.112),(.0585,.124),(.0585,.134),(0,.134)],'green',24)
    A.ring((0,0,z1+.003),'+z',.0425,.030,.007,'brass',24,.002);A.ring((0,0,z1+.078),'+z',.0405,.030,.007,'brass',24,.002)
    for k in range(8):
        a=2*pi*(k+.5)/8;A.turn((.0352*cos(a),.0352*sin(a),z1+.044),'+z',[(0,-.022),(.004,-.016),(.0055,0),(.003,.016),(0,.024)],'gilt',6)
    A.tp(rrect(-.064,.064,-.064,.064,.006),h-.022,h,'green',bev=.003)
    for x in (-.047,.047):
        for y in (-.047,.047):A.bolt((x,y,.030),'+z',.0065);A.bolt((x,y,h-.022),'-z',.0055)
    return A.mesh()
POSTS=[(-4.295,.375),(-.80,.34),(2.48,.445),(5.00,.445)]
def frame(b):
    col=column(b,ZG0)
    for i,(x,y) in enumerate(POSTS):b.put(col,(x,y,0),name=f'E.post.{i}')
    # girder : chords
    A=Asm(b);x0,x1=GX[0]-.02,GX[-1]
    for y,s in ((YF,1),(YB,-1)):
        for z,q in ((ZG0,1),(ZG1,-1)):
            a,c=sorted((y,y+s*.0065));e,f=sorted((z,z+q*.036));A.box(x0,x1,a,c,e,f,'green',.0015)
            a,c=sorted((y,y+s*.044));e,f=sorted((z,z+q*.0065));A.box(x0,x1,a,c,e,f,'green',.0015)
    for x in (x0,x1):   # end frames
        s=1 if x==x0 else -1;a,c=sorted((x,x+s*.010));A.sp([(YF,ZG0),(YB,ZG0),(YB,ZG1),(YF,ZG1)],a,c,'green',[rrect(YF+.030,YB-.030,ZG0+.035,ZG1-.035,.03)],.0015)
    # brass bead along the front face
    A.box(x0,x1,YF-.003,YF+.001,ZG1-.0075,ZG1-.0025,'brass',.001);A.box(x0,x1,YF-.003,YF+.001,ZG0+.0025,ZG0+.0075,'brass',.001)
    A.put('E.girder')
    # one bay
    A=Asm(b)
    for y0,ya,yb,ax in ((YF+.0065,YF+.0088,YF+.0134,'-y'),(YB-.0065,YB-.0088,YB-.0134,'+y')):
        s=1 if ax=='-y' else -1
        A.bar((.012,ya,ZG0+.018),(BAY-.012,ya,ZG1-.018),.020,.0048,'green');A.bar((.012,yb,ZG1-.018),(BAY-.012,yb,ZG0+.018),.020,.0048,'green')
        A.turn((BAY/2,ya-s*.0024,(ZG0+ZG1)/2),ax,[(.026,0),(.026,.002),(.021,.0045),(.0185,.0035),(.012,.0035),(.010,.007),(.0045,.0095),(0,.010)],'brass',16)
        a,c=sorted((y0,y0+s*.0055));A.box(-.015,.015,a,c,ZG0+.030,ZG1-.030,'green',.001)
        for z in (ZG0+.016,ZG1-.016):
            for x in (-.010,.010):A.bolt((x,YF if s>0 else YB,z),ax,.0042,washer=False)
    A.bar((.015,YF+.022,ZG1-.0095),(BAY-.015,YB-.022,ZG1-.0095),.020,.005,'green',up=(0,0,1));A.bar((.015,YB-.022,ZG0+.0095),(BAY-.015,YF+.022,ZG0+.0095),.020,.005,'green',up=(0,0,1))
    A.bar((0,YF+.004,ZG1-.0095),(0,YB-.004,ZG1-.0095),.024,.005,'green',up=(0,0,1));A.bar((0,YF+.004,ZG0+.0095),(0,YB-.004,ZG0+.0095),.024,.005,'green',up=(0,0,1))
    bay=A.mesh()
    for i,x in enumerate(GX[:-1]):b.put(bay,(x,0,0),name=f'E.bay.{i}')
    # swan necks on D's columns
    A=Asm(b);C=[(.1286,4.038,.043),(.1274,4.082,.039),(.1302,4.130,.034),(.1470,4.180,.030),(.1780,4.228,.029),(.2180,4.272,.030),(.2520,4.322,.034),(.2700,4.370,.042),(.2850,4.412,.066)]
    L=[];Rr=[]
    for i,(y,z,w) in enumerate(C):
        a=C[max(0,i-1)];c=C[min(len(C)-1,i+1)];d=hypot(c[0]-a[0],c[1]-a[1]);nx,nz=-(c[1]-a[1])/d,(c[0]-a[0])/d;L.append((y+nx*w/2,z+nz*w/2));Rr.append((y-nx*w/2,z-nz*w/2))
    A.sp(Rr+L[::-1],-.008,.008,'green',bev=.002)
    Ri=[(y,z,w*.42) for y,z,w in C[1:-1]];L=[];Rr=[]
    for i,(y,z,w) in enumerate(Ri):
        a=Ri[max(0,i-1)];c=Ri[min(len(Ri)-1,i+1)];d=hypot(c[0]-a[0],c[1]-a[1]);nx,nz=-(c[1]-a[1])/d,(c[0]-a[0])/d;L.append((y+nx*w/2,z+nz*w/2));Rr.append((y-nx*w/2,z-nz*w/2))
    A.sp(Rr+L[::-1],-.013,.013,'green',bev=.0015)
    # foot on D's column head, with a toe on D's girder (right of the gallows of D's top pulley)
    A.box(-.034,.034,.1066,.1510,4.0305,4.0440,'green',.002);A.box(.0000,.034,.0850,.1120,4.0424,4.0520,'green',.002);A.box(-.040,.040,.258,.322,4.408,4.4206,'green',.002);A.bolt((.0220,.0960,4.0520),'+z',.0046)
    for x in (-.0240,.0240):A.bolt((x,.1390,4.0440),'+z',.0050);A.bolt((x,.268,4.408),'-z',.0045);A.bolt((x,.312,4.408),'-z',.0045)
    A.ring((-.0145,.1600,4.2060),'+x',.0120,.0060,.029,'brass',14,.002)
    sw=A.mesh()
    for i,x in enumerate((-.023,1.077,1.957,3.057,3.937,5.037)):b.put(sw,(x,0,0),name=f'E.swan.{i}')
    # upper left sprocket bearing on the girder's front
    A=Asm(b);x,z=G('cA');sb=fil([(x-.085,ZG0-.002),(x-.050,z-.060),(x+.050,z-.060),(x+.085,ZG0-.002),(x+.085,ZG0+.036),(x+.045,z+.072),(x-.045,z+.072),(x-.085,ZG0+.036)],.012);A.fp(sb,.2560,.2700,'green',[circ(.0135,16,(x,z))],.002);A.line(sb,'f',.2560,-1)
    bearing(A,x,z,.2362,.2560,.030,jewel='ruby');A.oil((x,.247,z+.032))
    for sx in (-1,1):A.bolt((x+sx*.070,.2560,ZG0+.017),'-y',.0052)
    A.turn((x,.270,z),'+y',[(.036,0),(.036,.020),(.032,.045),(.027,.070),(.020,.078),(0,.080)],'green',20)
    # knee brace from column P1 to the end of the girder
    K=[(-4.320,3.700),(-4.330,3.840),(-4.370,3.980),(-4.450,4.130),(-4.580,4.270),(-4.740,4.365),(-4.900,4.408)]
    L=offset(K,.016);Rr=offset(K,-.016);A.fp(Rr+L[::-1],.3600,.3900,'green',bev=.003)
    L=offset(K,.026);Rr=offset(K,-.026);A.fp(Rr+L[::-1],.3710,.3790,'green',bev=.002)
    A.box(-4.960,-4.860,.335,.415,4.406,4.420,'green',.002)
    for xx in (-4.945,-4.875):
        for yy in (.348,.402):A.bolt((xx,yy,4.406),'-z',.0045)
    A.ring((-4.295,.375,3.700),'+z',.047,.0345,.075,'green',20,.003);A.ring((-4.295,.375,3.735),'+z',.0495,.034,.010,'brass',20,.002)
    A.put('E.frame1')
    # horn plate and tensioner of the right hand sprocket
    A=Asm(b);x,z=G('cD');yz=.2420,.2600
    o=[(5.200,4.640),(5.590,4.640),(5.590,4.700),(5.560,4.820),(5.560,4.925),(5.530,4.975),(5.300,4.975),(5.270,4.925),(5.270,4.820),(5.200,4.720)]
    o=fil(o,.016);hh=[rrect(5.335,5.500,z-.026,z+.026,.004),circ(.026,16,(5.335,4.735)),circ(.026,16,(5.415,4.735)),circ(.026,16,(5.495,4.735))]
    A.fp(o,yz[0],yz[1],'green',hh,.002);A.line(o,'f',yz[0],-1,d=.009);A.line(o,'f',yz[1],1,d=.009)
    for xx in (5.225,5.405,5.570):A.bolt((xx,yz[0],4.655),'-y',.0055);A.box(xx-.02,xx+.02,.2600,.2702,4.640,4.669,'green',.0015)
    for zz in (z-.034,z+.034):A.box(5.325,5.510,yz[0]-.005,yz[0],zz-.0065,zz+.0065,'brass',.001)
    A.box(x-.036,x+.036,.2365,.2680,z-.0255,z+.0255,'bronze',.002);A.ring((x,.2340,z),'+y',.022,.0126,.003,'ruby',18);A.ring((x,.268,z),'+y',.026,.0126,.010,'bronze',18)
    A.box(5.350,5.490,yz[0]-.0030,yz[0],z-.0640,z-.0460,'brass',.0008);A.box(5.3520,5.4880,yz[0]-.0040,yz[0]-.0028,z-.0622,z-.0478,'ivory',.0004)      # scale of the chain's stretch, pointer on the sliding block
    for k in range(21):A.box(5.360+.006*k-.0004,5.360+.006*k+.0004,yz[0]-.0043,yz[0]-.0038,z-.0482-(.0082 if k%10==0 else .0062 if k%5==0 else .0040),z-.0482,'black',0)
    for s_,xx in (('0',5.360),('10',5.420),('20',5.480)):A.add(label(b,s_,.0075),T(xx,yz[0]-.0042,z-.0594)@MF)
    A.sp([(yz[0]-.0060,z-.0270),(yz[0]-.0060,z-.0500),(yz[0]-.0050,z-.0530),(yz[0]-.0044,z-.0500),(yz[0]-.0044,z-.0270)],x-.0016,x+.0016,'blued',bev=0)
    A.box(x-.044,x+.044,.2685,.2730,z-.034,z+.034,'green',.001)
    A.cyl((x+.036,.2520,z),'+x',.0065,.292,'steel',12);A.box(5.500,5.520,.2420,.2640,z-.020,z+.020,'green',.001)
    A.spring((x+.040,.2520,z),'+x',.0120,.046,6,.0018,'blued',9,5)
    A.ring((5.560,.2520,z),'+x',.0180,.0066,.014,'green',16,.002)
    A.turn((5.706,.2520,z),'+x',[(.0066,0),(.014,0),(.014,.016),(.0066,.016)],'brass',14);A.ring((5.708,.2520,z),'+x',.046,.036,.012,'brass',26,.004)
    for k in range(5):
        a=2*pi*k/5;A.rod((5.714,.2520+.012*cos(a),z+.012*sin(a)),(5.714,.2520+.040*cos(a),z+.040*sin(a)),.0035,'brass',6)
    A.turn((5.712,.2520+.041,z),'+x',[(.0035,0),(.0035,.014),(.0065,.018),(.0075,.030),(.0055,.040),(0,.042)],'ivory',10)
    A.put('E.tension')
# ================================================================================================ magazines
def lancet(y0,y1,z0,z1):
    w=(y1-y0)/2;c=(y0+y1)/2;zs=z1-1.45*w
    R=1.6*w;a=math.acos((R-w)/R);
    r=[(y1-R+R*cos(a*k/4),zs+R*sin(a*k/4)) for k in range(5)];l=[(y0+R-R*cos(a*k/4),zs+R*sin(a*k/4)) for k in range(4)]
    return [(y0+.006,z0),(y1-.006,z0),(y1,z0+.006)]+r+l[::-1]+[(y0,z0+.006)]
def magazines(b):
    ly,lz=G('lat','H');D=G('drm')
    # partition casting (25) : web, stop flanges, ledge for the pusher's shoes, head with latch and barrel bearings, foot
    A=Asm(b)
    o=[(.1440,4.661),(.2620,4.661),(.2700,4.6715),(.4365,4.6715),(.4365,4.9120),(.4270,4.9400),(.4050,4.9540),(.1600,4.9540),(.1520,4.9640),(.1520,5.0265),(.1040,5.0265),(.1040,4.9480),(.1120,4.9350),(.1380,4.9270),(.1440,4.9200)]
    hs=[lancet(y,y+.050,4.700,4.935) for y in (.166,.230,.294,.358)]+[circ(.0043,10,(ly,lz)),circ(.0034,10,(D['y'],D['z']))]
    A.sp(o,-.0024,.0024,'green',hs,.0007)
    A.box(-.0100,.0100,.1372,.1432,4.661,4.926,'green',.0012)              # front stop
    A.box(-.0016,.0016,.1360,.1374,4.672,4.915,'brass',.0004)
    A.box(-.0126,.0126,.1600,.4300,4.9512,4.9552,'steel',.0006)             # ledge
    A.box(-.0100,.0100,.4300,.4365,4.6715,4.9000,'green',.0012)             # rear flange
    A.box(-.0300,.0300,.2900,.4365,4.6695,4.6790,'green',.0015)
    for x in (-.021,.021):
        for y in (.303,.423):A.bolt((x,y,4.679),'+z',.0040)
    for y,z,r in ((ly,lz,.0095),(D['y'],D['z'],.0075)):A.ring((-.0058,y,z),'+x',r,.0040 if r>.009 else .0034,.0116,'bronze',12)
    A.box(-.0110,.0110,.1000,.1560,5.0180,5.0268,'green',.0012)
    for k in range(4):A.turn((0,.191+.064*k,4.943),'+x',[(0,-.0042),(.0032,-.0042),(.0042,-.0030),(.0042,.0030),(.0032,.0042),(0,.0042)],'gilt',8)
    part=A.mesh()
    for i in range(25):b.put(part,(-.16+.22*i,0,0),name=f'E.part.{i}')
    # rods and rear rail
    A=Asm(b);x0,x1=-.175,5.135
    A.cyl((x0,ly,lz),'+x',.0042,x1-x0,'steel',10);A.cyl((x0,D['y'],D['z']),'+x',.0033,x1-x0,'steel',10)
    for x in (x0-.004,x1):
        A.nut((x,ly,lz),'+x',.0085,.006);A.nut((x,D['y'],D['z']),'+x',.0070,.006)
    A.box(x0,x1,.4365,.4520,4.8400,4.8980,'green',.002);A.box(x0,x1,.4505,.4550,4.8440,4.8500,'brass',.001);A.box(x0,x1,.4505,.4550,4.8880,4.8940,'brass',.001)
    for i in range(25):
        for z in (4.853,4.885):A.bolt((-.16+.22*i,.4520,z),'+y',.0040,washer=False)
    A.put('E.mrail')
    # one magazine's fixed parts : card rod, rack guide, dog bracket
    A=Asm(b);R=G('rod')
    A.turn((0,R['y0'],R['z']),'+y',[(0,.0130),(.0026,.0094),(.0078,.0002),(.0080,.0006),(.0080,.2790),(0,.2790)],'steel',14)
    A.turn((0,.4300,R['z']),'+y',[(.0082,0),(.0150,.0010),(.0170,.0065),(.0082,.0065)],'brass',14);A.nut((0,.4520,R['z']),'+y',.0145,.009);A.cyl((0,.4600,R['z']),'+y',.0070,.010,'steel',10)
    A.box(.0440,.0760,.4365,.4520,4.8960,4.9600,'green',.0015);A.box(.0545,.0655,.4330,.4520,4.9590,4.9674,'bronze',.0006)
    for x in (.0480,.0658):A.box(x,x+.0062,.4330,.4520,4.9550,4.9900,'brass',.001)
    A.sp([(.4520,4.900),(.4520,4.9760),(.4320,5.0000),(.4180,5.0050),(.4030,5.0000),(.4000,4.9880),(.4080,4.9780),(.4230,4.9720),(.4365,4.9500),(.4365,4.900)],.0735,.0780,'green',bev=.0008)
    A.cyl((.0320,G('dog','y'),G('dog','z')),'+x',.0030,.0500,'steel',8);A.nut((.0780,G('dog','y'),G('dog','z')),'+x',.0070,.0045)
    A.spring((-.0300,ly,lz),'+x',.0062,.0165,5,.0010,'blued',8,4);A.tube([(-.0300,ly+.0062,lz),(-.0300,ly+.0100,lz+.020),(-.0300,ly+.0080,5.0270)],.0010,'blued',4)
    st=A.mesh()
    for v in range(24):b.put(st,(XV(v),0,0),name=f'E.mag.{v}')
    # pusher carriage : flange, sleeve on the card rod, cross bar on the ledges, ribbon post, rack (origin = front face on the rod's axis)
    A=Asm(b)
    A.turn((0,0,0),'+y',[(.0083,0),(.0330,0),(.0360,.0015),(.0360,.0040),(.0330,.0052),(.0200,.0060),(.0150,.0090),(.0135,.0230),(.0083,.0240),(.0083,0)],'brass',22)
    for k in range(3):
        a=2*pi*k/3+pi/2;A.turn((.0275*cos(a),-.0002,.0275*sin(a)),'+y',[(0,0),(.0050,0),(.0050,.001),(0,.001)],'bronze',8)
    A.fp([(-.0130,.0120),(.0130,.0120),(.0080,.0480),(.0100,.0880),(-.0100,.0880),(-.0080,.0480)],.0060,.0130,'green',[circ(.0030,8,(0,.034))],.001)
    A.box(-.1036,.1036,.0050,.0160,.0880,.0980,'green',.0015)
    for s in (-1,1):
        a,c=sorted((s*.0975,s*.1036));A.box(a,c,.0020,.0200,.0864,.0896,'bronze',.0006)
    A.box(-.0680,-.0520,.0060,.0150,.0970,.1090,'brass',.001);A.screw((-.060,.0060,.1035),'-y',.0030)
    z0=.0990;pt=G('PITCH');yc=.3858;g0=(G('dog','y')+sqrt(.02126**2-.008**2)-.0002-yc)%pt
    o=[(-.002,z0),(.2850,z0)];k=13
    ys=[g0+pt*i for i in range(-1,15)]
    top=[]
    for y in ys:
        if y<.002 or y>.276:continue
        top+=[(y,z0+.0080),(y+.0004,z0+.0140),(y+.0052,z0+.0140),(y+.0150,z0+.0080)]
    o+=[(.2850,z0+.0080)]+top[::-1]+[(-.002,z0+.0080)]
    A.sp(o,.0562,.0638,'steel',bev=.0005);A.box(.0540,.0660,.0050,.0160,.0960,.1000,'brass',.0008);A.box(.0545,.0655,-.0020,.0120,.0985,.1085,'brass',.0008)
    A.turn((.060,.2850,z0+.004),'+y',[(0,0),(.0045,0),(.0075,.006),(.0085,.013),(.0070,.019),(.0035,.022),(0,.0225)],'ivory',10)
    car=A.mesh()
    # spring barrel
    A=Asm(b);r=D['r']
    A.turn((-.0085,0,0),'+x',[(.0035,0),(.0230,0),(r+.0050,.0004),(r+.0050,.0014),(r-.0008,.0022),(r-.0008,.0148),(r+.0050,.0156),(r+.0050,.0166),(.0230,.0170),(.0035,.0170),(.0035,0)],'brass',26)
    for k in range(6):
        a=2*pi*k/6;A.turn((.0085,.0165*cos(a),.0165*sin(a)),'+x',[(0,0),(.0026,0),(.0026,.0008),(0,.0010)],'blued',7)
    A.ring((.0085,0,0),'+x',.0080,.0035,.0024,'gilt',12);A.turn((-.0085,0,0),'-x',[(.0035,0),(.0120,0),(.0120,.0030),(.0105,.0040),(.0035,.0040)],'steel',14)
    drm=A.mesh()
    # dog: while the gate is open it dips into the rack and keeps the stack off the falling tablet ; with the gate shut it stands clear and the barrel draws the stack forward
    A=Asm(b);A.turn((.0340,0,0),'+x',[(.0031,0),(.0062,0),(.0070,.001),(.0070,.0365),(.0062,.0375),(.0031,.0375)],'brass',12)
    A.sp(capsule((0,0),(0,.022),.0115,5,.0075),.0365,.0415,'blued',bev=.0006)
    Rd=.02126;A.sp([(.0110,-.0052),(.0176,-.0072)]+[(Rd*cos(q*RAD),Rd*sin(q*RAD)) for q in (-19.8,-13.5,-7.2,-1)]+[(.0140,.0040)]+arc((0,0),.0066,50,300,8),.0550,.0650,'steel',bev=.0006)   # dead beat pallet: its face is an arc about the dog's own axis
    A.cyl((.0345,0,.022),'+x',.0020,.0085,'steel',8)
    dog=A.mesh()
    y0,zz0,y1,zz1=ly,lz+G('lat','up'),G('dog','y'),G('dog','z')+.022
    A=Asm(b);A.rod((.0335,y0+.003,zz0),(.0340,y1-.003,zz1),.0017,'steel',6)
    for yy,zz in ((y0,zz0),(y1,zz1)):A.ring((.0318,yy,zz),'+x',.0046,.0021,.0038,'brass',10,.0006)
    A.add(prism(b,circ(.0034,6),-.012,.012,'brass',.0006),T(.0337,(y0+y1)/2,(zz0+zz1)/2)@Matrix.Rotation(-pi/2+atan2(zz1-zz0,y1-y0),4,'X'))
    prd=A.mesh()
    for v in range(24):b.node(f'E.car.{v}',car);b.node(f'E.drm.{v}',drm);b.node(f'E.dog.{v}',dog);b.node(f'E.prd.{v}',prd)
# ================================================================================================ gates : latch, jack, selector, key link, bell crank, tracker wire
def gates(b):
    L=G('lat');A=Asm(b)
    A.turn((-.0120,0,0),'+x',[(.0043,0),(.0078,0),(.0088,.001),(.0088,.0412),(.0078,.0424),(.0043,.0424)],'brass',14)
    A.sp(capsule((0,0),(0,-L['arm']),.0130,6,.0140),-.0038,.0038,'blued',bev=.0009)
    A.turn((0,0,-L['arm']),'+y',[(0,-.0085),(.0040,-.0080),(.0062,-.0060),(.0062,-.0040),(.0105,-.0036),(.0105,.0040),(.0080,.0046),(L['r'],.0060),(L['r'],L['cyl']),(L['rt'],L['peg']),(0,L['peg'])],'steel',16)
    A.sp(capsule((0,0),tuple(L['E']),.0130,6,.0105),-.0038,.0038,'blued',bev=.0009)
    A.cyl((-.0104,L['E'][0],L['E'][1]),'+x',.0026,.0208,'steel',8)
    A.sp(capsule((0,0),(0,L['up']),.0120,5,.0078),.0258,.0304,'blued',bev=.0006);A.cyl((.0258,0,L['up']),'+x',.0020,.0104,'steel',8)
    A.turn((0,0,0),'+z',[(.0030,.0086),(.0030,.0096),(0,.0100)],'steel',6)
    lat=A.mesh()
    # jack
    J=G('jk');A=Asm(b)
    for s in (-1,1):
        x0,x1=sorted((s*.0046,s*.0084));A.sp(capsule((0,0),(0,-.0200),.0112,5,.0080),x0,x1,'steel',bev=.0005)
    A.sp([(-.0040,-.0130),(-.0040,-.0690),(-.0030,-.0700),(.0030,-.0700),(.0040,-.0690),(.0040,-.0325),(.0095,-.0325),(.0095,-.0300),(.0040,-.0235),(.0040,-.0130)],-.0084,.0084,'steel',bev=.0006)
    A.box(-.0100,.0665,-.0030,.0030,-.0700,-.0540,'brass',.0008)
    A.turn((.0600,-.0030,-.0590),'-y',[(0,0),(.0048,0),(.0048,.0004),(0,.0004)],'steel',10)
    jk=A.mesh()
    # selector on its rail, worked by D's gate wire
    Z=G('sel');A=Asm(b)
    A.turn((.0262,0,0),'+x',[(.0042,0),(.0068,0),(.0076,.001),(.0076,.0266),(.0068,.0276),(.0042,.0276)],'brass',12)
    [A.sp(capsule((0,0),(-Z['fa'],0),.0110,5,.0080),.0500+q-.0012,.0500+q+.0012,'blued',bev=.0005) for q in (-.0032,.0032)];A.sp(capsule((0,0),(0,-Z['da']),.0110,5,.0085),.0266,.0330,'blued',bev=.0006)
    A.turn((.0245,0,-Z['da']),'+x',[(0,0),(.0030,0),(.0030,.0015),(.0084,.0018),(.0091,.0025),(.0091,.0100),(.0084,.0107),(.0030,.0110),(.0030,.0120),(0,.0120)],'bronze',14)
    A.cyl((.0448,-Z['fa'],0),'+x',.0020,.0104,'steel',8)
    sel=A.mesh()
    # wire from D's eye to the selector (origin at the eye, local z up)
    A=Asm(b);zt=Z['pz']-Z['z0'];A.rod((0,0,.0178),(0,0,zt-.0040),.0015,'steel',6)
    A.tube([(0,.0034*sin(a),zt-.0034*cos(a)) for a in [2*pi*k/12 for k in range(13)]],.0012,'brass',6)
    st=lambda k,z:(0,.0040*sin(pi*k/6),z-.0040*cos(pi*k/6));A.tube([st(k,.0053) for k in range(-3,4)]+[st(k,.0140) for k in range(3,10)]+[st(-3,.0053)],.0012,'brass',5)      # stirrup through D's eye : it can only be pulled
    A.add(prism(b,circ(.0036,6),zt-.0420,zt-.0180,'brass',.0006))
    tl=A.mesh()
    # key link : pushes the jack's paddle
    K=G('bc');A=Asm(b);x=K['lx'];A.rod((x,.006,0),(x,K['ll']-.004,0),.0024,'steel',7)
    A.turn((x,K['ll'],0),'-y',[(0,0),(.0040,0),(.0050,.0008),(.0050,.0040),(.0030,.0060),(.0024,.0110),(0,.0110)],'ivory',10)
    for s in (-1,1):A.ring((x+(.0030 if s>0 else -.0062),0,0),'+x',.0055,.0022,.0032,'brass',10,.0006)
    A.box(x-.0062,x+.0062,.0040,.0100,-.0035,.0035,'brass',.0008);A.nut((x,.030,0),'+y',.0048,.008)
    lk=A.mesh()
    A=Asm(b);x0,x1=.0555,.1150
    A.turn((x0,0,0),'+x',[(.0042,0),(.0060,0),(.0070,.001),(.0070,.0080),(.0052,.0110),(.0052,.0480),(.0070,.0510),(.0070,x1-x0-.001),(.0060,x1-x0),(.0042,x1-x0)],'brass',12)
    [A.sp(capsule((0,0),(-K['fa'],0),.0110,5,.0080),K['wx']+q-.0013,K['wx']+q+.0013,'blued',bev=.0005) for q in (-.0034,.0034)];A.sp(capsule((0,0),(0,-K['da']),.0110,5,.0080),K['lx']-.0026,K['lx']+.0026,'blued',bev=.0006)
    A.cyl((K['wx']-.0050,-K['fa'],0),'+x',.0020,.0100,'steel',8);A.cyl((K['lx']-.0066,0,-K['da']),'+x',.0020,.0132,'steel',8)
    bc=A.mesh()
    # tracker wire (local z from the key to the bell crank)
    A=Asm(b);LW=G('LW');A.rod((0,0,.0042),(0,0,LW-.0042),.0016,'steel',6)
    for z in (0,LW):A.tube([(.0,.0034*cos(a),z+.0034*sin(a)) for a in [2*pi*k/12 for k in range(13)]],.0012,'brass',6)
    for z in (.62,LW-.30):
        A.add(prism(b,circ(.0042,6),z,z+.040,'brass',.0010));A.nut((0,0,z-.006),'+z',.0046,.005,'gilt');A.nut((0,0,z+.041),'+z',.0046,.005,'gilt')
    wr=A.mesh()
    for v in range(24):
        b.node(f'E.lat.{v}',lat);b.node(f'E.jk.{v}',jk);b.node(f'E.sel.{v}',sel);b.node(f'E.tl.{v}',tl);b.node(f'E.lk.{v}',lk);b.node(f'E.bc.{v}',bc);b.node(f'E.wr.{v}',wr)
# ================================================================================================ cornice : carries the griffe, the selectors, the bell cranks
VOC=TAB.VOC
def cornice(b):
    g=G('gr');Z=G('sel');K=G('bc');x0,x1=-.205,5.165
    A=Asm(b)
    A.box(x0,x1,.0960,.1560,5.0265,5.0460,'green',.003);A.box(x0,x1,.0935,.0975,5.0300,5.0360,'brass',.001)     # cornice beam on the partitions
    A.box(x0-.01,x1+.01,-.2920,-.2560,4.9960,5.0340,'green',.003);A.box(x0-.013,x1+.013,-.2960,-.2500,5.0340,5.0440,'green',.0025)   # fascia
    A.box(x0-.01,x1+.01,-.2945,-.2915,5.0265,5.0315,'brass',.001);A.box(x0-.01,x1+.01,-.2945,-.2915,4.9985,5.0035,'brass',.001)
    A.cyl((x0-.006,Z['py'],Z['pz']),'+x',.0041,x1-x0+.012,'steel',10);A.cyl((x0-.006,K['py'],K['pz']),'+x',.0041,x1-x0+.012,'steel',10)
    for x in (x0-.012,x1+.006):
        A.nut((x,Z['py'],Z['pz']),'+x',.0080,.006);A.nut((x,K['py'],K['pz']),'+x',.0080,.006)
    for i in range(54):A.box(x0+.02+.1*i,x0+.05+.1*i,-.2985,-.2940,5.0355,5.0425,'brass',.0008)                       # dentils
    A.put('E.cornice')
    # bracket (10)
    A=Asm(b)
    o=[(.1540,5.0265),(.1540,5.0460),(.1000,5.0560),(-.0200,5.0600),(-.1400,5.0520),(-.2560,5.0330),(-.2560,4.9960),(-.2600,4.9620),(-.2850,4.9480),(-.2860,4.9340),(-.2780,4.9260),(-.2620,4.9270),(-.2540,4.9340),(-.2460,4.9600),(-.2300,4.9830),(-.1900,5.0050),(-.1200,5.0180),(-.0600,5.0120),(-.0420,4.9900),(-.0390,4.9600),(-.0390,4.9260),(-.0300,4.9190),(-.0100,4.9190),(-.0020,4.9260),(.0000,4.9560),(.0120,4.9680),(.0300,4.9600),(.0345,4.9420),(.0350,4.9330),(.0400,4.9300),(.0500,4.9300),(.0550,4.9330),(.0560,4.9500),(.0590,4.9850),(.0720,5.0080),(.0950,5.0200)]
    A.sp(o,-.0060,.0060,'green',[circ(.0103,14,(g['Y'],g['Z'])),circ(.0042,10,(Z['py'],Z['pz'])),circ(.0042,10,(K['py'],K['pz'])),[(-.0200,5.0440),(-.1300,5.0380),(-.1900,5.0250),(-.1200,5.0300),(-.0400,5.0300)],[(.0100,5.0430),(.0200,5.0100),(.0400,4.9950),(.0520,5.0250),(.0800,5.0360)]],.0014)
    A.turn((-.0090,g['Y'],g['Z']),'+x',[(.0103,0),(.0160,0),(.0178,.0018),(.0178,.0162),(.0160,.0180),(.0103,.0180),(.0103,0)],'bronze',18)
    for y,z in ((Z['py'],Z['pz']),(K['py'],K['pz'])):A.ring((-.0075,y,z),'+x',.0088,.0042,.0150,'brass',12)
    A.oil((0,g['Y'],g['Z']+.0180),'+z',.0050)
    A.box(-.016,.016,.0980,.1540,5.0460,5.0530,'green',.0015)
    for y in (.108,.144):A.bolt((-.010,y,5.0530),'+z',.0034);A.bolt((.010,y,5.0530),'+z',.0034)
    br=A.mesh()
    for i,x in enumerate(BRX):b.put(br,(x,0,0),name=f'E.cbr.{i}')
    A=Asm(b);A.box(-.0190,.0190,-.2920,-.2540,5.0440,5.0500,'green',.0015);A.turn((0,-.273,5.0500),'+z',[(.0150,0),(.0165,.002),(.0165,.005),(.0105,.009),(.0060,.016),(.0055,.022),(.0105,.027),(.0165,.036),(.0185,.046),(.0165,.055),(.0105,.061),(.0075,.064),(.0090,.068),(.0060,.076),(.0025,.083),(0,.086)],'brass',18)
    A.ring((0,-.273,5.0955),'+z',.0192,.0150,.0020,'gilt',18,.0006);fn=A.mesh()
    for i,x in enumerate(BRX):b.put(fn,(x,0,0),name=f'E.fin.{i}')
    # word plates on the fascia
    A=Asm(b);A.box(-.0760,.0760,-.2952,-.2915,5.0040,5.0262,'brass',.001);A.box(-.0740,.0740,-.2962,-.2945,5.0055,5.0247,'enamel',.0006)
    for s in (-1,1):A.screw((s*.0800,-.2920,5.0150),'-y',.0028)
    pl=A.mesh()
    for v in range(24):
        b.put(pl,(XV(v),0,0),name=f'E.wpl.{v}');t=label(b,VOC[v],.0235 if len(VOC[v])<2 else .0200);b.put(t,(XV(v),-.2964,5.0150),(pi/2,0,0),name=f'E.wtx.{v}')
BRX=[-.190]+[XV(v)-.024 for v in (2,5,8,11,14,17,20)]+[5.150]
# ================================================================================================ griffe : release bar, walking beam, pushrod with weights and dashpot, cam on S1
def griffe(b):
    g=G('gr');R=g['R'];A=Asm(b);x0,x1=-.990,5.110
    A.cyl((x0,0,0),'+x',.0100,x1-x0,'steel',16)
    # blade and bowed arms
    A.sp([tuple(g['kb'][2]),(R+.005,-.0080),(R+.005,.0040),(R+.003,.0070),tuple(g['kb'][1]),tuple(g['kb'][0])],-.1250,5.0900,'steel',bev=.0006)
    arm=plate(b,[(.0000,-.0180),(.0160,-.0230),(.0420,-.0280),(.0700,-.0270),(.0900,-.0190),(R+.0050,-.0085),(R+.0050,.0000),(R-.0050,.0000),(R-.0060,-.0060),(.0720,-.0165),(.0480,-.0178),(.0240,-.0110),(.0150,.0060)]+arc((0,0),.0175,20,268,10),-.0040,.0040,'steel',[circ(.0100,12)],.0010)
    for i in range(0,25,2):
        x=-.16+.22*i;x=min(max(x,-.118),5.083);A.add(arm,T(x,0,0)@MS);A.ring((x-.0105,0,0),'+x',.0160,.0100,.0210,'brass',16,.0015)
        A.turn((x,0,.0160),'+z',[(0,0),(.0028,0),(.0028,.0020),(0,.0024)],'blued',6)
    # crank of the walking beam (x -.978..-.966) and its pin
    c=g['crank'];A.sp(capsule((0,0),(c,0),.0340,8,.0160),-.9790,-.9660,'steel',[circ(.0100,12)],.0012);A.cyl((-.9790,c,0),'+x',.0050,.0430,'steel',12);A.ring((-.9400,c,0),'+x',.0085,.0050,.0040,'brass',12);A.ring((-.9660,0,0),'+x',.0160,.0100,.012,'brass',16)
    A.node('E.grf')
    # walking beam : slotted at both ends
    Lf=g['py']-g['Y'];A=Asm(b);x=g['Xb']
    yf=-(g['py']-(g['Y']+c));yr=g['ry']-g['py']
    slot=lambda y,w,l:capsule((y-l,0),(y+l,0),w,5)
    o=[(0,.040),(-.12,.0240),(yf+.016,.0150)]+arc((yf-.004,0),.0150,90,270,8)+[(yf+.016,-.0150),(-.12,-.0240),(0,-.040),(.16,-.0250),(yr-.020,-.0160)]+arc((yr+.004,0),.0160,-90,90,8)+[(yr-.020,.0160),(.16,.0250)]
    win=lambda a,c_,h:[(a,-h),(c_,-h*.72),(c_,h*.72),(a,h)]
    o=fil(o,.02);hh=[circ(.0110,14),slot(yf,.0104,.006),slot(yr,.0104,.006),fil([(-.045,-.0200),(-.045,.0200),(-.200,.0110),(-.200,-.0110)],.006),fil([(.045,.0210),(.045,-.0210),(.290,-.0105),(.290,.0105)],.006)]
    A.sp(o,-.0055,.0055,'green',hh,.0016)
    for q in (-1,1):A.line(o,'s',q*.0055,q,d=.0040,w=.0010,holes=hh[1:])
    A.turn((-.0150,0,0),'+x',[(.0103,0),(.0230,0),(.0260,.003),(.0260,.027),(.0230,.030),(.0103,.030),(.0103,0)],'brass',20)
    for y in (yf,yr):A.sp(capsule((y-.006,0),(y+.006,0),.0220,6),-.0070,.0070,'bronze',[slot(y,.0104,.006)],.0008)
    A.node('E.gbm')
    # pedestal of the beam, left hand bearing of the griffe shaft
    A=Asm(b);py,pz=g['py'],g['pz']
    for s in (-1,1):
        xx=x+s*.0290;x0_,x1_=xx-.0050,xx+.0050
        pd=fil([(py-.085,4.6790),(py+.085,4.6790),(py+.052,4.740),(py+.028,4.860)]+arc((py,pz),.0260,-20,200,10)+[(py-.028,4.860),(py-.052,4.740)],.014);pw=fil([(py-.050,4.700),(py+.050,4.700),(py+.030,4.760),(py,4.850),(py-.030,4.760)],.010)
        A.sp(pd,x0_,x1_,'green',[circ(.0100,14,(py,pz)),pw],.0015);A.line(pd,'s',x1_ if s>0 else x0_,s,d=.0050,w=.0012,holes=[pw])
        A.turn((xx+s*.0050,py,pz),'+x' if s>0 else '-x',[(.0100,0),(.0175,0),(.0175,.0030),(.0140,.0050),(.0100,.0050)],'bronze',16)
    A.cyl((x-.0440,py,pz),'+x',.0100,.0880,'steel',14)
    A.box(x-.060,x+.060,py-.060,py+.110,4.6690,4.6800,'green',.002)
    for xx in (x-.048,x+.048):
        for yy in (py-.045,py+.095):A.bolt((xx,yy,4.680),'+z',.0055)
    # bearing arm of the griffe shaft at x=-.86
    xb=-.860;A.sp([(.2800,4.6790),(.3600,4.6790),(.3300,4.7200),(.2500,4.8000),(.1200,4.8900),(.0150,4.9350)]+arc((g['Y'],g['Z']),.0200,10,230,8)+[(-.0150,4.9150),(.0900,4.8600),(.2000,4.7700),(.2650,4.7050)],xb-.0060,xb+.0060,'green',[circ(.0103,14,(g['Y'],g['Z']))],.0015)
    A.turn((xb-.0110,g['Y'],g['Z']),'+x',[(.0103,0),(.0170,0),(.0190,.002),(.0190,.020),(.0170,.022),(.0103,.022),(.0103,0)],'bronze',18);A.oil((xb,g['Y'],g['Z']+.019),'+z',.0055)
    A.box(xb-.025,xb+.025,.2780,.3600,4.6690,4.6800,'green',.002)
    for yy in (.290,.348):A.bolt((xb-.016,yy,4.680),'+z',.0040);A.bolt((xb+.016,yy,4.680),'+z',.0040)
    # guides of the pushrod on column P2, dashpot
    ry=g['ry'];px,pyy=POSTS[1]
    def guide(z,th=.010):
        d=(x-px,ry-pyy);n=hypot(*d);ux,uy=d[0]/n,d[1]/n
        P=[(px-uy*.034+ux*.02,pyy+ux*.034+uy*.02),(x-uy*.016,ry+ux*.016)]+[(x+.016*cos(q),ry+.016*sin(q)) for q in [atan2(ux,-uy)-pi*k/6 for k in range(1,6)]]+[(x+uy*.016,ry-ux*.016),(px+uy*.034+ux*.02,pyy-ux*.034+uy*.02)]
        if area(P)<0:P=P[::-1]
        A.tp(P,z-th/2,z+th/2,'green',[circ(.0072,12,(x,ry))],.0015)
        P2=[((px+ux*.030),(pyy+uy*.030)),((x-ux*.016),(ry-uy*.016))]
        A.bar((px+ux*.03,pyy+uy*.03,z-th/2-.016),(x-ux*.022,ry-uy*.022,z-th/2-.004),.006,.026,'green',up=(0,0,1))
        A.ring((x,ry,z-.012),'+z',.0125,.0072,.024,'bronze',14);A.ring((px,pyy,z-.030),'+z',.045,.0345,.050,'green',20,.003);A.bolt((px-uy*0-ux*.0445,pyy-uy*.0445,z-.005),'-y',.005)
        A.oil((x-ux*.028,ry-uy*.028,z+th/2),'+z',.005)
    for z in (.870,2.30,3.62):guide(z)
    # dashpot : oil pot on a fourth bracket, the piston rod is the pushrod itself
    zd=2.96;guide(zd);A.turn((x,ry,zd+.012),'+z',[(.0074,0),(.034,0),(.036,.003),(.036,.010),(.031,.014),(.031,.120),(.036,.124),(.036,.132),(.030,.136),(.014,.140),(.012,.150),(.0074,.150)],'brass',24)
    for k in range(6):
        a=2*pi*k/6;A.bolt((x+.0335*cos(a),ry+.0335*sin(a),zd+.1440),'+z',.0028,washer=False)
    A.turn((x+.031,ry,zd+.050),'+x',[(0,0),(.008,0),(.008,.010),(.005,.014),(.005,.022),(.009,.024),(.009,.030),(0,.030)],'brass',10)
    A.put('E.gfix')
    # pushrod (world heights at rest of the beam in its middle position)
    r0=RGC;A=Asm(b);zz=.55+r0
    A.cyl((x,ry,zz+.030),'+z',.0070,4.905-zz-.030,'steel',12)
    A.sp([(ry-.0080,zz+.050),(ry-.0080,zz+.0280),(ry-.0002,zz+.0195),(ry,zz),(ry+.0080,zz+.018),(ry+.0080,zz+.050)],x-.0075,x+.0075,'steel',bev=.0003)   # knife, upright on the side where the cam drops away
    A.turn((x,ry,zz+.044),'+z',[(.007,0),(.012,.002),(.012,.018),(.007,.024)],'brass',14)
    for k in range(4):A.ring((x,ry,3.995+.027*k),'+z',.052,.0072,.025,'dark' if k%2 else 'brass',26,.003)
    A.turn((x,ry,3.972),'+z',[(.007,0),(.020,.004),(.024,.021),(.007,.023)],'steel',16);A.nut((x,ry,4.103),'+z',.016,.014,'blued')
    for s in (-1,1):
        a,c_=sorted((x+s*.0080,x+s*.0125));A.sp(capsule((ry,4.905),(ry,pz),.0200,7),a,c_,'steel',bev=.0008)
    A.box(x-.0125,x+.0125,ry-.0100,ry+.0100,4.880,4.912,'steel',.0015);A.cyl((x-.0165,ry,pz),'+x',.0050,.033,'steel',12);A.ring((x,ry,4.868),'+z',.0115,.0070,.014,'brass',14)
    A.node('E.gpr')
    # cam on S1
    C=GE['gcam'];A=Asm(b);P=[]
    for a,d in C:P.append(((r0+d)*cos(a),(r0+d)*sin(a)))
    # thin out: keep points where the radius changes
    Q=[];
    for i,(a,d) in enumerate(C):
        dd=abs(C[(i+1)%len(C)][1]-d)+abs(C[i-1][1]-d)
        if dd>1e-5 or i%9==0:Q.append(P[i])
    A.add(plate(b,Q,-.010,.010,'steel',[circ(.0205,20)]+[arc((0,0),.092,60*k+9,60*k+51,5)+arc((0,0),.046,60*k+46,60*k+14,3) for k in range(6)],.0010),MS)
    A.turn((-.0160,0,0),'+x',[(.0200,0),(.0320,0),(.0340,.002),(.0340,.030),(.0320,.032),(.0200,.032),(.0200,0)],'brass',24)
    for k in range(3):
        a=2*pi*k/3;A.screw((.0160,.0270*cos(a),.0270*sin(a)),'+x',.0038)
    A.node('E.gcam')
RGC=.1150                                   # griffe cam : radius at pushrod zero
# ================================================================================================ keyboard
def keyboard(b):
    K=G('key');py,pz,cy=K['py'],K['pz'],K['cy'];yc=cy-py;zc=K['tz']-pz;wy,wz=K['w'];tl=K['tilt'];x0,x1=-.235,5.118
    # lever with tail weight and enamel cap (origin = pivot)
    A=Asm(b)
    A.sp([(.0800,-.0060),(.0800,.0060),(.0220,.0100),(-.1200,.0110),(yc-.006,.0075),(yc-.0120,.0040),(yc-.0120,-.0050),(yc-.006,-.0080),(-.1200,-.0100),(.0220,-.0095)],-.0042,.0042,'brass',bev=.0009)
    A.turn((-.0085,0,0),'+x',[(.0045,0),(.0100,0),(.0115,.0015),(.0115,.0155),(.0100,.0170),(.0045,.0170)],'brass',14)
    A.turn((-.0150,.0620,0),'+x',[(0,0),(.0130,0),(.0150,.002),(.0150,.028),(.0130,.030),(0,.030)],'dark',16);A.screw((.0150,.0620,0),'+x',.0050,'blued')
    for s in (-1,1):
        q0,q1=sorted((s*.0030,s*.0056));A.sp([(wy-.0100,.0080),(wy+.0100,.0080),(wy+.0060,wz+.0030),(wy,wz+.0056),(wy-.0060,wz+.0030)],q0,q1,'steel',bev=.0005)
    A.cyl((-.0072,wy,wz),'+x',.0021,.0144,'steel',8)
    A.turn((0,yc,.0060),'+z',[(.0090,0),(.0090,.0020),(.0060,.0040),(.0050,.0060),(.0046,zc-.030),(.0060,zc-.026),(.0060,zc-.012),(0,zc-.012)],'steel',12)
    A.nut((0,yc,-.0135),'+z',.0070,.006)
    M=T(0,yc,zc)@Matrix.Rotation(tl,4,'X');B_=A.M;A.M=M
    st=lambda hx,hy,n=8:arc((hx-hy,0),hy,-90,90,n)+arc((-hx+hy,0),hy,90,270,n)
    A.tp(st(.0770,.0375),-.0130,-.0030,'brass',bev=.0020,seg=2);A.tp(st(.0770,.0375),-.0035,.0012,'brass',[st(.0705,.0310)[::-1]],bev=.0012);A.tp(st(.0708,.0313),-.0040,.0004,'enamel',bev=0)
    A.turn((0,0,-.0130),'-z',[(.030,0),(.026,.003),(.012,.006),(0,.006)],'brass',18);A.M=B_
    key=A.mesh()
    for v in range(24):
        b.node(f'E.key.{v}',key);w=VOC[v];t=label(b,w,.060 if len(w)==1 else .042 if len(w)<5 else .037 if len(w)<6 else .032 if len(w)<7 else .0270)
        b.node(f'E.kt.{v}',b.join([(t,M@T(0,0,.0007))]))
    # per key fixed parts : pivot fork, front guide pins, felt
    A=Asm(b)
    A.box(-.0150,.0150,py-.0120,py+.0120,.4330,.4390,'brass',.001)
    for s in (-1,1):
        q0,q1=sorted((s*.0092,s*.0122));A.sp(capsule((py,pz),(py,.4380),.0170,6,.0220)[:7]+[(py-.011,.4340),(py+.011,.4340)],q0,q1,'brass',[circ(.0042,10,(py,pz))],.0006)
        A.turn((s*.0088,-.690,.4120),'+z',[(.0062,0),(.0062,.0030),(.0034,.0050),(.0028,.0700),(.0020,.0760),(0,.0780)],'steel',10)
    A.box(-.0200,.0200,-.7050,-.6750,.4120,.4165,'red',.0008)
    for x in (-.0115,.0115):A.screw((x,py+.0080,.4390),'+z',.0026)
    fx=A.mesh()
    for v in range(24):b.put(fx,(XV(v),0,0),name=f'E.kfx.{v}')
    # bed, rails, wire comb
    A=Asm(b)
    A.box(x0,x1,-.8950,-.3950,.3920,.4120,'walnut',.003);A.box(x0,x1,-.9180,-.8950,.3860,.4740,'walnut',.004);A.box(x0,x1,-.9200,-.9178,.4500,.4560,'brass',.0008);A.box(x0,x1,-.9200,-.9178,.4020,.4080,'brass',.0008)
    A.box(x0,x1,-.4400,-.4000,.4120,.4330,'green',.002);A.cyl((x0,py,pz),'+x',.0041,x1-x0,'steel',10)
    A.add(label(b,'THE  ANSWERING  MACHINE',.0330,'gilt',2),T((x0+x1)/2,-.9183,.4288)@MF)                              # maker's inlay on the front rail
    for q in (-1,1):
        for k in range(3):A.add(prism(b,[(-.011-.004*(k==1),0),(0,-.005-.002*(k==1)),(.011+.004*(k==1),0),(0,.005+.002*(k==1))],-.0002,.0005,'gilt'),T((x0+x1)/2+q*(.330+.032*k),-.9181,.4288)@MF)
    for q in (-.8720,-.4560):A.box(x0+.030,x1-.030,q-.0012,q+.0012,.4110,.4124,'brass',0)                                # stringing let into the bed
    for q in (x0+.030,x1-.030):A.box(q-.0012,q+.0012,-.8732,-.4548,.4110,.4124,'brass',0)
    A.box(x0,x1,-.6240,-.6150,.5860,.6020,'brass',.0015);A.box(x0,x1,-.6030,-.5940,.5860,.6020,'brass',.0015)
    A.box(x0,x1,-.4100,-.3920,.5700,.6000,'walnut',.003)
    for i in range(25):A.box(-.16+.22*i-.0040,-.16+.22*i+.0040,-.6160,-.6020,.5880,.6000,'brass',.0008)
    A.box(x0,x1,-.6000,-.5600,.1000,.1350,'walnut',.004);A.box(x0,x1,-.6020,-.5995,.1140,.1200,'brass',.0008)
    A.put('E.kbed')
    # cast trestles (3) and walnut cheeks (2)
    A=Asm(b)
    o=[(-.930,.000),(-.860,.000),(-.820,.018),(-.480,.018),(-.440,.000),(-.370,.000),(-.370,.030),(-.400,.055),(-.425,.110),(-.430,.250),(-.415,.350),(-.400,.392),(-.895,.392),(-.880,.350),(-.850,.300),(-.825,.220),(-.820,.110),(-.870,.055),(-.930,.030)]
    hole=[(-.780,.160)]+[(-.780,.290),(-.800,.350),(-.500,.350),(-.480,.290),(-.480,.160)]+arc((-.630,.160),.150,0,-60,5)+arc((-.630,.160),.150,-120,-180,5)
    ho=[(-.782,.150),(-.784,.240),(-.806,.330),(-.830,.362),(-.460,.362),(-.474,.330),(-.478,.240),(-.478,.150)]+[(-.500,.090),(-.540,.060),(-.720,.060),(-.760,.090)]
    o=fil(o,.012);ho=fil(ho,.012);A.sp(o,-.0080,.0080,'green',[ho[::-1]],.002)
    for q in (-1,1):A.line(o,'s',q*.0080,q,d=.0065,w=.0014,holes=[ho])
    for q in (-.895,-.405):A.box(-.030,.030,q-.034,q+.034,0,.012,'green',.003);A.bolt((-.020,q,.012),'+z',.0055);A.bolt((.020,q,.012),'+z',.0055)
    A.fp(rrect(-.014,.014,.130,.362,.004),-.6060,-.5900,'green',bev=.001);A.box(-.028,.028,-.612,-.548,.0880,.1000,'green',.002);A.box(-.028,.028,-.895,-.400,.3800,.3920,'green',.002)
    for y in (-.860,-.640,-.440):A.bolt((-.018,y,.380),'-z',.0045);A.bolt((.018,y,.380),'-z',.0045)
    # posts of the wire comb and of the back rail
    for y,w,z1 in ((-.6090,.0165,.586),(-.4010,.0090,.571)):
        A.turn((0,y,.412),'+z',[(.014,0),(.014,.006),(.008,.012),(.0065,.030),(.0085,.034),(.0065,.038),(.0065,z1-.412-.022),(.0090,z1-.412-.014),(.0120,z1-.412)],'brass',12)
    A.box(-.010,.010,-.6250,-.5930,.580,.587,'brass',.001)
    tr=A.mesh()
    for v in (5,11,17):b.put(tr,(XV(v)+.11,0,0),name=f'E.ktr.{v}')
    A=Asm(b)
    o=[(-.945,.000),(-.365,.000),(-.365,.055),(-.392,.085),(-.392,.600),(-.405,.628),(-.440,.640),(-.585,.640),(-.625,.628),(-.650,.590),(-.668,.530),(-.700,.496),(-.760,.484),(-.880,.484),(-.922,.476),(-.938,.452),(-.938,.400),(-.918,.366),(-.884,.320),(-.866,.240),(-.866,.130),(-.884,.085),(-.945,.055)]
    A.sp(o,-.0170,.0170,'walnut',bev=.003,seg=2)
    In=[(-.600,.600),(-.625,.560),(-.645,.505),(-.680,.474),(-.740,.460),(-.860,.452),(-.845,.330),(-.838,.240),(-.838,.110),(-.420,.110),(-.420,.580),(-.450,.608),(-.570,.612)]
    for s in (-1,1):
        q0,q1=sorted((s*.0165,s*.0186));A.sp(In[::-1] if area(In)<0 else In,q0,q1,'walnut',bev=.001)
        L=offset(In,.004,True);R_=offset(In,-.004,True);q0,q1=sorted((s*.0180,s*.0198));A.sp(L if area(L)>0 and abs(area(L))>abs(area(R_)) else R_,q0,q1,'brass',[R_ if abs(area(L))>abs(area(R_)) else L],bev=.0004)
        A.turn((s*.0185,-.640,.280),'+x' if s>0 else '-x',[(.046,0),(.046,.002),(.040,.004),(.034,.002),(.030,.002),(.026,.006),(.010,.007),(.008,.011),(0,.012)],'brass',22)
    A.box(-.024,.024,-.950,-.360,0,.026,'brass',.003)
    ck=A.mesh();b.put(ck,(x0-.0165,0,0),name='E.kch.0');b.put(ck,(x1+.0165,0,0),name='E.kch.1')
# ================================================================================================ counter
def counter(b):
    K=G('K');D=G('dial');cE=G('cE');c=G('cnt','c');Q=G('ham','W');SP=G('sear','P');kx,kz=K;TAU=2*pi
    # ---- fixed : rear frame, mid plate, front plate, pillars, bezels
    A=Asm(b);pil=[(-5.145,3.535),(-5.565,3.300),(-5.565,3.010),(-5.130,2.865)];xl=-4.884
    y0,y1=.2620,.2740
    seg=lambda p,q,w,yy=(y0,y1),m='green',w2=None:A.fp(capsule(p,q,w,6,w2),yy[0],yy[1],m,bev=.0018)
    seg((-4.842,3.535),pil[0],.052,w2=.040);seg((-4.842,2.865),pil[3],.052,w2=.040);seg(pil[0],pil[1],.034,(y0+.0005,y1-.0005));seg(pil[3],pil[2],.034,(y0+.0005,y1-.0005));seg(pil[1],pil[2],.034,(y0+.001,y1-.001))
    seg((cE[0],3.5330),(cE[0],2.8680),.040,(y0+.0015,y1-.0015))
    for z in (3.535,2.865):
        for xx in (-4.872,-4.846):A.bolt((xx,.2500,z),'-y',.0048)
    # diagonal stays up to the girder's end
    A.rod((pil[1][0],.268,pil[1][1]+.01),(-4.972,.300,4.440),.0065,'steel',8);A.box(-4.990,-4.955,.288,.312,4.405,4.421,'green',.002)
    A.turn((pil[1][0],.256,pil[1][1]+.012),'+y',[(0,0),(.012,0),(.012,.022),(0,.022)],'brass',12);A.add(prism(b,circ(.011,6),-.030,.030,'brass',.002),T((pil[1][0]-4.972)/2,.284,(pil[1][1]+4.45)/2)@Vector((.593,.032,1.13)).to_track_quat('Z','Y').to_matrix().to_4x4())
    bearing(A,cE[0],cE[1],.2350,.2640,.027)
    for p in pil:
        A.turn((p[0],.1630,p[1]),'+y',[(.0120,0),(.0120,.006),(.0075,.012),(.0075,.040),(.0100,.044),(.0100,.054),(.0075,.058),(.0075,.084),(.0120,.090),(.0120,.099)],'brass',14)
        A.bolt((p[0],.1573,p[1]),'-y',.0058,'blued');A.bolt((p[0],.2734,p[1]),'+y',.0058)
    # mid plate : skeleton of arms and bosses
    y0,y1=.1570,.1630;ms=lambda p,q,w,w2=None,k=0:A.fp(capsule(p,q,w,6,w2),y0+k*.00005,y1-k*.00005,'brass',bev=.0012)
    ms((D[0][0]+.02,kz),(D[3][0]-.030,kz),.034,k=0);ms(pil[1],(D[0][0],kz),.028,k=1);ms(pil[2],(D[0][0],kz),.028,k=2)
    ms((kx-.02,kz),(D[0][0],kz),.034,k=3);ms((kx,kz),cE,.040,k=4);ms(cE,pil[0],.036,.026,k=5);ms((kx,kz),Q,.040,k=6);ms(Q,(SP[0],SP[1]),.032,.026,k=7);ms((SP[0],SP[1]),pil[3],.026,k=8)
    ms(Q,(-5.3933,2.925),.028,k=9);ms((-5.3933,2.925),pil[2],.024,k=10)
    for p,r in [(K,.020),(cE,.022),(Q,.018)]+[(d,.014) for d in D]:
        A.turn((p[0],y0-.0015,p[1]),'+y',[(r*.36,0),(r*.9,0),(r,.0012),(r,.0078),(r*.9,.009),(r*.36,.009),(r*.36,0)],'brass',16)
        A.turn((p[0],y0-.0022,p[1]),'+y',[(r*.30,0),(r*.52,0),(r*.52,.002),(r*.30,.002)],'ruby',12)
    # front plate
    y0,y1=.0920,.1000;hb=.050
    fo=arc((D[3][0]-.036,kz),hb,90,270,8)+[(D[0][0],kz-hb),(kx-.030,kz-hb),(Q[0]-.024,Q[1]+.030)]+arc(Q,.024,200,360,7)+[(kx+.052,kz-.030)]+arc((kx+.002,kz),.052,-25,90,7)
    A.fp(fo,y0,y1,'brass',[circ(.0052,12,d) for d in D]+[circ(.0058,12,K),circ(.0064,12,Q)]+[rrect(D[i][0]+.026-c+.0,D[i][0]-.026,kz-.026,kz+.026,.010) for i in range(0,3)],.0014)
    for d in D+[K,Q]:A.turn((d[0],y0-.0016,d[1]),'+y',[(.0052,0),(.0110,0),(.0130,.0016),(.0130,.002),(.0052,.002)],'ruby' if d in (K,Q) else 'bronze',14)
    for p in [(D[3][0]-.070,kz+.034),(D[3][0]-.070,kz-.034),(-5.302,3.060)]:
        A.turn((p[0],.1000,p[1]),'+y',[(.0080,0),(.0080,.004),(.0052,.008),(.0052,.048),(.0080,.053),(.0080,.0570)],'brass',12);A.screw((p[0],.0920,p[1]),'-y',.0055)
    A.fp(capsule((D[3][0]-.020,kz),(D[3][0]-.070,kz+.034),.020,5),.1573,.1627,'brass',bev=.001);A.fp(capsule((D[3][0]-.020,kz),(D[3][0]-.070,kz-.034),.020,5),.1576,.1624,'brass',bev=.001)
    # bezels and reading windows
    for d in D:
        A.turn((d[0],.0640,d[1]),'+y',[(.0568,0),(.0600,0),(.0614,.0015),(.0614,.0180),(.0600,.0195),(.0576,.0195),(.0576,.0035),(.0568,0)],'brass',34)
        for q in (30,150,270):A.cyl((d[0]+.0593*cos(q*RAD),.0820,d[1]+.0593*sin(q*RAD)),'+y',.0020,.0102,'steel',6,0)
        fr=rrect(-.0180,.0180,.0232,.0590,.004);A.fp(mv(fr,*d),.0630,.0665,'gilt',[mv(rrect(-.0135,.0135,.0272,.0545,.003),*d)],.0008)
    A.box(D[3][0]+.020,D[0][0]-.020,.0885,.0922,kz-hb-.030,kz-hb-.004,'brass',.001);A.box(D[3][0]+.024,D[0][0]-.024,.0875,.0890,kz-hb-.027,kz-hb-.007,'enamel',.0006)
    A.box(D[1][0]-.020,D[1][0]+.020,.0922,.0960,kz-hb-.026,kz-hb+.010,'brass',.001);A.box(D[2][0]-.020,D[2][0]+.020,.0922,.0960,kz-hb-.026,kz-hb+.010,'brass',.001)
    A.add(label(b,'TOKENS USED',.0170),T((D[3][0]+D[0][0])/2,.0873,kz-hb-.0172)@MF)
    A.put('E.case')
    # ---- camshaft : crank and locking disc of the Geneva, 84 tooth wheel, hammer cam (local z = -y)
    A=Asm(b);cr=c*sin(pi/10);ap=(180+360*G('cnt','fc'))*RAD
    A.cyl((0,0,-.2030),'+z',.0086,.0460,'steel',14);A.cyl((0,0,-.1570),'+z',.0050,.0700,'steel',12,.0008)
    A.add(gear2(b,84,.003,.012,'brass',.0086,6,.024,x=-.35,nf=4,bev=0),T(0,0,-.175)@Matrix.Rotation(G('csGear'),4,'Z'));A.ring((0,0,-.1690),'+z',.018,.0086,.0035,'gilt',16)
    # crank disc with pin, counterbalanced
    A.tp(arc((0,0),.0150,90+ap/RAD,270+ap/RAD,8)+[rot2(p,ap) for p in arc((cr,0),.0085,-70,70,6)],-.1430,-.1370,'steel',bev=.0008)
    A.turn((cr*cos(ap),cr*sin(ap),-.1545),'+z',[(0,0),(.0040,0),(.0044,.0005),(.0044,.0180),(.0030,.0195),(0,.0195)],'ruby',12)
    rl=.0288;Rg=c*cos(pi/10);rr=Rg+.0006
    dk=[]
    for k in range(72):
        a=TAU*k/72;p=(rl*cos(a),rl*sin(a));w=(c*cos(ap),c*sin(ap));d=math.dist(p,w)
        if d<rr:
            # move in radially until clear of the wheel's tip circle
            lo,hi=0,rl
            for _ in range(30):
                m_=(lo+hi)/2
                if math.dist((m_*cos(a),m_*sin(a)),w)<rr:hi=m_
                else:lo=m_
            p=(max(lo,.0052)*cos(a),max(lo,.0052)*sin(a))
        dk.append(p)
    A.tp(dk,-.1538,-.1462,'brass',bev=.0006)
    HP=GE['hamPitch'];rr_=G('ham','rr');n=len(HP);O=offset(HP,rr_,True) if area(HP)>0 else offset(HP,-rr_,True)
    if sum(hypot(*q) for q in O)>sum(hypot(*q) for q in HP):O=offset(HP,-rr_,True)
    A.add(plate(b,O[::3],-.1990,-.1890,'steel',[circ(.0086,14)]+[arc((0,0),.044,120*k+20,120*k+100,5)+arc((0,0),.022,120*k+90,120*k+30,3) for k in range(3)],.0008))
    A.ring((0,0,-.1890),'+z',.0150,.0086,.0075,'brass',14)
    A.node('E.cs')
    # ---- dials
    m=.0062;T20=20;cen=(180)
    def dial(i):
        s=1 if i%2==0 else -1;A=Asm(b)
        A.cyl((0,0,-.1620),'+z',.0040,.0940,'steel',10,.0006)
        A.add(b.lathe([(.004,0),(.0545,0),(.0555,.001),(.0555,.0042),(.0545,.0050),(.004,.0050)],'enamel',34),T(0,0,-.0785));A.turn((0,0,-.0735),'+z',[(.0040,0),(.0100,0),(.0090,.0030),(.0060,.0045),(0,.0048)],'blued',14)
        A.ring((0,0,-.0738),'+z',.0548,.0536,.0005,'black',34,0);A.ring((0,0,-.0738),'+z',.0232,.0222,.0005,'black',24,0)
        for k in range(10):
            a=(90-s*36*k)*RAD
            A.add(dg[k],T(.0408*cos(a),.0408*sin(a),-.0733)@Matrix.Rotation(a-pi/2,4,'Z'))
            A.add(prism(b,rect(.0500,.0536,-.0006,.0006),-.0736,-.0733,'black'),Matrix.Rotation(a,4,'Z'))
        A.turn((0,0,-.0896),'+z',[(.0040,0),(.0085,0),(.0085,.0090),(.0070,.0111),(.0040,.0111)],'brass',12)
        z=lambda st:(-.137+.014*st,-.131+.014*st,-.143+.014*st,-.1375+.014*st)   # teeth plane, lock plane of stage st (local z)
        CY=GE['G']['car']
        if i>0:     # ten-slotted star of stage i-1
            t0,t1,l0,l1=z(i-1);A.add(plate(b,GE['star'][0 if s>0 else 1],t0,t1,'brass',[circ(.004,12)]+[arc((0,0),.0475,60*k+9,60*k+51,5)+arc((0,0),.0200,60*k+45,60*k+15,3) for k in range(6)],.0005))
            A.ring((0,0,t1),'+z',.014,.004,.004,'brass',14)
        if i<3:     # driver of stage i : arm with a roller, holding disc cut back beside the roller
            t0,t1,l0,l1=z(i);ca=(180+18*s)*RAD
            A.add(plate(b,[(r*cos(ca+s*th),r*sin(ca+s*th)) for th,r in GE['lock']][::s],t0,t1,'steel',[circ(.004,10)]+[arc((0,0),.0485,120*k+14,120*k+106,6)+arc((0,0),.018,120*k+94,120*k+26,3) for k in range(3)],.0005))
            P_=(CY['a']*cos(ca),CY['a']*sin(ca));u=(cos(ca),sin(ca));n_=(-u[1],u[0]);W=lambda r,h:(u[0]*r+n_[0]*h,u[1]*r+n_[1]*h)
            A.add(plate(b,[W(-.030,-.012),W(0,-.0135),W(.020,-.0085),W(CY['a']-.002,-.0046)]+[W(CY['a']+.0046*sin(q*RAD),-.0046*cos(q*RAD)) for q in (30,60,90,120,150)]+[W(CY['a']-.002,.0046),W(.020,.0085),W(0,.0135),W(-.030,.012),W(-.036,0)],l0+.0004,l1,'gilt',[circ(.004,10)],.0006))
            A.cyl((P_[0],P_[1],l0+.0002),'+z',CY['rp'],t1-l0-.0004,'steel',14,.0004);A.ring((0,0,l1-.0002),'+z',.0125,.004,.0009,'brass',14,0)
        if i==0:    # Geneva wheel, 10 slots, arcs at multiples of 36 deg
            o=[];ra=.0297;wsl=.0047;ri=c-cr-wsl-.0008
            for k in range(10):
                a0=36*k*RAD;w=(c*cos(a0),c*sin(a0))
                # concave arc about w
                hb_=math.acos((c*c+ra*ra-Rg*Rg)/(2*c*ra))
                for j in range(9):
                    q=a0+pi+hb_-2*hb_*j/8;o.append((w[0]+ra*cos(q),w[1]+ra*sin(q)))
                a1=a0+18*RAD;e=(cos(a1),sin(a1));nrm=(-sin(a1),cos(a1));rs=sqrt(Rg*Rg-wsl*wsl)
                o.append((e[0]*rs-nrm[0]*wsl,e[1]*rs-nrm[1]*wsl))
                for j in range(5):
                    q=-90-45*j;u,vv=ri+wsl+wsl*cos(q*RAD),wsl*sin(q*RAD);o.append((e[0]*u+nrm[0]*vv,e[1]*u+nrm[1]*vv))
                o.append((e[0]*rs+nrm[0]*wsl,e[1]*rs+nrm[1]*wsl))
            A.add(plate(b,o,-.1540,-.1460,'brass',[circ(.004,12)]+[arc((0,0),.066,60*k+8,60*k+52,5)+arc((0,0),.026,60*k+44,60*k+16,3) for k in range(6)],.0006));A.ring((0,0,-.1575),'+z',.016,.004,.004,'brass',14)
        return A.mesh()
    dg=[label(b,str(k),.0340,res=2) for k in range(10)]
    for i in range(4):b.node(f'E.dial.{i}',dial(i))
# ================================================================================================ bell, hammer, sear, trip lever
def bell(b):
    Q=G('ham','W');H_=G('ham');SP,sa=G('sear','P'),G('sear','a');TP=G('trip');TAU=2*pi;A=Asm(b)
    xb,yb,zl=-5.3933,.130,2.7380
    prof=[(.0875,0),(.0880,.004),(.0870,.010),(.0800,.022),(.0715,.040),(.0655,.060),(.0615,.080),(.0560,.094),(.0440,.104),(.0260,.1095),(.0120,.1110),(.0040,.1110)]
    inn=[(.0040,.1060),(.0240,.1045),(.0400,.0995),(.0505,.0905),(.0555,.0780),(.0595,.0600),(.0650,.0400),(.0725,.0220),(.0795,.0080),(.0835,0)]
    A.turn((xb,yb,zl),'+z',prof+inn+[prof[0]],'bronze',44)
    for r,z in ((.0803,.0220),(.0717,.0400),(.0617,.0805)):A.turn((xb,yb,zl+z),'+z',[(r-.001,-.0022),(r+.0012,-.0012),(r+.0012,.0012),(r-.001,.0022)],'gilt',40)
    A.turn((xb,yb,zl+.1110),'+z',[(.0110,0),(.0130,.002),(.0130,.006),(.0070,.010),(.0052,.016),(.0052,.0420),(.0090,.0440),(.0090,.0560),(0,.0570)],'steel',14);A.nut((xb,yb,zl+.1060),'-z',.0085,.006)
    # hanger : from the mid plate forward over the bell
    A.sp([(.1578,2.940),(.1578,2.908),(.1500,2.896),(.1180,2.886),(.1180,2.8960),(.1430,2.9080),(.1480,2.9220),(.1480,2.940)],xb-.0090,xb+.0090,'brass',bev=.0012)
    A.box(xb-.014,xb+.014,.1160,.1440,2.8840,2.8960,'brass',.002);A.bolt((xb,.1480,2.932),'-y',.0045)
    A.put('E.bell')
    # hammer (local x right, y up, z toward the viewer = -y)
    A=Asm(b);hd=(-.0264,-.2335);u=(hd[0]/.235,hd[1]/.235)
    A.cyl((0,0,-.2000),'+z',.0060,.1120,'steel',12,.0008)
    A.turn((0,0,-.1410),'+z',[(.006,0),(.0120,0),(.0130,.001),(.0130,.0170),(.0120,.018),(.006,.018)],'brass',16)
    A.tp(capsule((0,0),(hd[0]*.94,hd[1]*.94),.0190,7,.0095),-.1370,-.1290,'steel',bev=.0010)
    p=(u[0]*.10,u[1]*.10);A.turn((p[0],p[1],-.1300),'+z',[(0,0),(.0056,0),(.0056,.0020),(.0040,.0030),(.0040,.0110),(.0030,.0118),(0,.0118)],'ruby',12)
    # head : axis across the arm, felt free bronze face to the bell (left)
    M=T(hd[0],hd[1],-.1320)@Matrix.Rotation(atan2(u[1],u[0])+pi/2,4,'Z')@AX['+x'];B_=A.M;A.M=M
    A.turn((0,0,-.0160),'+z',[(0,0),(.0070,0),(.0105,.002),(.0125,.006),(.0125,.0110),(.0170,.0130),(.0170,.0340),(.0150,.0370),(.0080,.0400),(0,.0410)],'steel',18);A.ring((0,0,.0020),'+z',.0176,.0160,.0050,'gilt',18);A.M=B_
    A.turn((hd[0],hd[1],-.1450),'+z',[(0,0),(.0050,.001),(.0060,.004),(.0060,.0220),(.0050,.0250),(0,.026)],'brass',10)
    # roller arm
    R=H_['roll'];A.tp(capsule((0,0),tuple(R),.0220,7,.0130),-.1872,-.1828,'steel',bev=.0007);A.turn((0,0,-.1880),'+z',[(.006,0),(.0125,0),(.0125,.0062),(.006,.0062)],'brass',14)
    A.turn((R[0],R[1],-.1996),'+z',[(0,0),(.0028,0),(.0028,.0010),(.0090,.0012),(H_['rr'],.0022),(H_['rr'],.0098),(.0090,.0108),(.0034,.0112),(.0034,.0130),(0,.0130)],'bronze',18);A.turn((R[0],R[1],-.1830),'+z',[(0,0),(.0050,0),(.0050,.0016),(0,.0020)],'blued',8)
    A.node('E.ham')
    # sear
    A=Asm(b)
    o=[tuple(q) for q in G('searO')]
    A.tp(o if area(o)>0 else o[::-1],-.1262,-.1212,'blued',[circ(.0046,12)],.0007)
    A.turn((0,0,-.1280),'+z',[(.0046,0),(.0085,0),(.0085,.0080),(.0046,.0080)],'brass',14);A.turn((sa[0],sa[1],-.1215),'+z',[(.0036,0),(.0036,.0012),(.0018,.0016),(.0018,.0060),(.0032,.0064),(.0032,.0074),(0,.0078)],'gilt',10)
    A.node('E.sear')
    A=Asm(b);A.turn((SP[0],.1620,SP[1]),'-y',[(0,0),(.0100,0),(.0100,.0060),(.0075,.0090),(.0075,.0330),(.0045,.0340),(.0045,.0440),(.0070,.0446),(.0070,.0480),(0,.0490)],'steel',14)
    A.put('E.searpin')
    # trip lever (origin on its pivot, y .15)
    A=Asm(b);n=TP['n'];a=TP['a'];z=lambda y:-(y-.15)
    A.turn((0,0,z(.1655)),'+z',[(.0040,0),(.0078,0),(.0086,.001),(.0086,.0465),(.0078,.0475),(.0040,.0475)],'brass',14)
    A.tp(capsule((0,0),tuple(n),.0150,6,.0090),z(.1620),z(.1575),'steel',bev=.0006);A.tp(capsule((0,0),tuple(n),.0150,6,.0090),z(.1425),z(.1380),'steel',bev=.0006)
    A.turn((n[0],n[1],z(.1624)),'+z',[(0,0),(.0026,0),(.0026,.0054),(.0060,.0059),(TP['r'],.0069),(TP['r'],.0179),(.0060,.0189),(.0026,.0194),(.0026,.0248),(0,.0248)],'bronze',16)
    A.tp(capsule((0,0),tuple(a),.0140,6,.0080),z(.1262),z(.1212),'steel',bev=.0006);A.turn((a[0],a[1],z(.1215)),'+z',[(.0036,0),(.0036,.0012),(.0018,.0016),(.0018,.0060),(.0032,.0064),(.0032,.0074),(0,.0078)],'gilt',10)
    A.node('E.trip')
    # its stud on a lug of the left hand chute channel
    A=Asm(b);px,pz=TP['P'];A.fp([(-4.6240,pz-.030),(-4.6240,pz+.034),(px-.004,pz+.016)]+arc((px,pz),.0150,100,250,7)+[(px,pz-.016)],.1672,.1715,'brass',bev=.0008)
    A.turn((px,.1715,pz),'-y',[(0,-.004),(.0075,-.004),(.0075,0),(.0060,.0040),(.0060,.0055),(.0039,.0060),(.0039,.0560),(.0065,.0566),(.0065,.0600),(0,.0610)],'steel',12)
    A.put('E.trippin')
