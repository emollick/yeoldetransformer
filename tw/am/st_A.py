# STATION A : CAROUSEL + READING HEAD.  All numbers come from st_A.js (geo() -> A_geo.py) so that geometry and kinematics agree.
from lib import *
import json,os,subprocess,sys
from mathutils import Matrix,Vector
HERE=os.path.dirname(os.path.abspath(__file__))
FONT=os.path.join(HERE,'font.ttf')
def load_geo():
    p=os.path.join(HERE,'A_geo.py')
    try:
        js=subprocess.check_output(['node','--input-type=module','-e',"import {geo} from './st_A.js';process.stdout.write(JSON.stringify(geo()))"],cwd=HERE).decode()
        txt='# generated from st_A.js by st_A.py, do not edit\nimport json\nGEO=json.loads(r"""'+js+'""")\n'
        if not os.path.exists(p) or open(p).read()!=txt:open(p,'w').write(txt)
    except Exception as e:print('A: using stored A_geo.py',e)
    if HERE not in sys.path:sys.path.insert(0,HERE)
    import importlib,A_geo;importlib.reload(A_geo);return A_geo.GEO
GEO=load_geo();G=GEO['G'];UP=GEO['UP'];LO=GEO['LO']
OX,OY=G['O'];DX,DY=G['D'];HA=G['HA'];cos,sin,atan2,hypot,asin,acos,sqrt=math.cos,math.sin,math.atan2,math.hypot,math.asin,math.acos,math.sqrt
# ------------------------------------------------------------------------------------------------ transforms
def T(x=0,y=0,z=0):return Matrix.Translation((x,y,z))
def Rx(a):return Matrix.Rotation(a,4,'X')
def Ry(a):return Matrix.Rotation(a,4,'Y')
def Rz(a):return Matrix.Rotation(a,4,'Z')
XZ=Rx(pi/2)                                              # local xy -> xz plane, local z -> -y
YZ=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))      # local x->y, y->z, z->x
AX=Ry(pi/2);AY=Rx(-pi/2)                                  # local z -> x / -> y
MO=T(OX,OY,0);MH=MO@Rz(HA);MD=T(DX,DY,0)                  # carousel axis, head frame (x radial, y tangential), driver axis
def W(r,s,z):
    p=MH@Vector((r,s,z));return (p.x,p.y,p.z)
# ------------------------------------------------------------------------------------------------ outlines
def sg(r):
    """enough segments for a circle of radius r"""
    for a,n in((.0048,12),(.0102,16),(.0165,20),(.029,24),(.055,32),(.12,44),(.3,64)):
        if r<=a:return n
    return 192
def circ(r,n=28,cx=0,cy=0,a0=0):
    n=n if n<9 else min(n,sg(r));return [(cx+r*cos(a0+2*pi*i/n),cy+r*sin(a0+2*pi*i/n)) for i in range(n)]
def arc(cx,cy,r,a0,a1,n=10):return [(cx+r*cos(a0+(a1-a0)*i/n),cy+r*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def rrect(x0,y0,x1,y1,r,n=4):
    return arc(x1-r,y1-r,r,0,pi/2,n)+arc(x0+r,y1-r,r,pi/2,pi,n)+arc(x0+r,y0+r,r,pi,1.5*pi,n)+arc(x1-r,y0+r,r,1.5*pi,2*pi,n)
def bez(p0,p1,p2,n=8):return [((1-t)**2*p0[0]+2*t*(1-t)*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*t*(1-t)*p1[1]+t*t*p2[1]) for t in [i/n for i in range(n+1)]]
def lancet(cx,y0,w,h,n=7):
    ys=y0+h-.866*w;return [(cx-w/2,y0),(cx+w/2,y0)]+arc(cx-w/2,ys,w,0,pi/3,n)+arc(cx+w/2,ys,w,2*pi/3,pi,n)[1:]
def clean(l,e=1e-5):
    o=[]
    for p in l:
        if not o or math.dist(p,o[-1])>e:o.append(p)
    if math.dist(o[0],o[-1])<e:o.pop()
    return o
def tf2(l,a=0,dx=0,dy=0):return [(dx+x*cos(a)-y*sin(a),dy+x*sin(a)+y*cos(a)) for x,y in l]
def fork(L0,hub,w,a,bb,hw,tw,n=8):
    """lever outline along +x: round hub at 0 (radius hub), shank half width w, fork slot from x=a (round) to open end x=bb, slot half width hw, tine width tw"""
    q=asin(min(.95,w/hub));o=arc(0,0,hub,q,2*pi-q,16)
    o+=[(a-hw-tw*1.6,-w)]+bez((a-hw-tw*1.2,-w),(a-hw-tw*.2,-w),(a,-hw-tw),5)
    o+=[(bb-tw*.4,-hw-tw),(bb,-hw-tw*.6),(bb,-hw)]+arc(a,0,hw,1.5*pi,.5*pi,n)+[(bb,hw),(bb,hw+tw*.6),(bb-tw*.4,hw+tw)]
    o+=bez((a,hw+tw),(a-hw-tw*.2,w),(a-hw-tw*1.2,w),5)+[(a-hw-tw*1.6,w)]
    return clean(o)
# ------------------------------------------------------------------------------------------------ solids
class K:
    """part kit for station A (caches shared meshes)"""
    def __init__(s,b):s.b=b;s.c={}
    def memo(s,k,f):
        if k not in s.c:s.c[k]=f()
        return s.c[k]
    def tube(s,r1,r0,h,m,seg=32,z0=None,bev=.0012):
        z=-h/2 if z0 is None else z0;bev=min(bev,(r1-r0)*.35,h*.3)
        return s.b.lathe([(r0,z),(r1-bev,z),(r1,z+bev),(r1,z+h-bev),(r1-bev,z+h),(r0,z+h),(r0,z)],m,seg)
    def loft(s,rings,m,ang=35):
        n=len(rings[0]);v=[p for r in rings for p in r];f=[]
        for i in range(len(rings)-1):
            for k in range(n):f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
        f+=[list(range(n)),list(range((len(rings)-1)*n,len(rings)*n))];return s.b.raw(v,f,m,ang)
    def screw(s,r=.004,h=.0028):
        def f():
            hd=s.b.lathe([(0,0),(r,0),(r,h*.6),(r*.82,h),(0,h)],'blued',18);e=h+.00012;x,y=r*.80,r*.14;sl=quads(s.b,[[(-x,-y,e),(x,-y,e),(x,y,e),(-x,y,e)]],'black')
            return s.b.join([(hd,T()),(sl,T())])
        return s.memo(('screw',r,h),f)
    def bolt(s,r=.008,m='brass'):
        def f():
            hx=s.b.extrude(circ(r,6),r*.95,m,bevel=r*.12,z0=r*.28);ws=s.b.lathe([(0,0),(r*1.45,0),(r*1.45,r*.2),(r*1.3,r*.28),(0,r*.28)],m,18)
            return s.b.join([(hx,T()),(ws,T())])
        return s.memo(('bolt',r,m),f)
    def jewel(s,r0,r1,h):
        """ruby bush in a brass chaton, axis z, centred"""
        def f():
            rm=r0+(r1-r0)*.52;a=s.tube(r1,rm,h,'brass',26,bev=.0006);b=s.b.lathe([(r0,-h*.42),(rm,-h*.5),(rm,h*.5),(r0+.0004,h*.42),(r0,h*.3),(r0,-h*.42)],'ruby',26)
            return s.b.join([(a,T()),(b,T())])
        return s.memo(('jewel',r0,r1,h),f)
    def bush(s,r0,r1,L,fl=0,m='bronze'):
        """plain flanged bush axis z centred"""
        def f():
            z=L/2;p=[(r0,-z),(r1,-z),(r1,z)] if not fl else [(r0,-z),(r1+fl,-z),(r1+fl,-z+.003),(r1,-z+.004),(r1,z-.004),(r1+fl,z-.003),(r1+fl,z)]
            return s.b.lathe(p+[(r0,z),(r0,-z)],m,26)
        return s.memo(('bush',r0,r1,L,fl,m),f)
    def oil(s):
        def f():
            c=s.b.lathe([(0,0),(.0035,0),(.0035,.008),(.0085,.013),(.0095,.016),(.0095,.026),(.0085,.028),(.0105,.029),(.0105,.032),(.006,.036),(.002,.039),(0,.042)],'brass',20);return c
        return s.memo('oil',f)
    def collar(s,r1,r0,h,m='brass'):return s.memo(('collar',r1,r0,h,m),lambda:s.tube(r1,r0,h,m,26,bev=.001))
    def rod(s,r,L,m='steel',seg=16):return s.memo(('rod',r,round(L,5),m,seg),lambda:s.b.cyl(r,L,m,seg,bevel=min(.001,r*.3),z0=0))
    def fluted(s,r,h,m='green',n=14,bore=0):
        def f():
            w,d=.78*pi/n,.115*r;c,g=r*sin(w),d-r*(1-cos(w));R=(c*c+g*g)/(2*g);q=asin(c/R);fl=[(r-d+R-R*cos(q*(i/3-1)),R*sin(q*(i/3-1))) for i in range(7)]   # round flutes, sharp arrises
            return s.b.extrude(clean([p for j in range(n) for p in tf2(fl,2*pi*j/n)]),h,m,[circ(bore,24)] if bore else (),z0=0)
        return s.memo(('flu',r,round(h,4),m,n,bore),f)
def ring_prof(r0,r1,z0,z1,c=.0015):return [(r0,z0),(r1-c,z0),(r1,z0+c),(r1,z1-c),(r1-c,z1),(r0,z1),(r0,z0)]
def label(b,t,size,m='black'):
    """flat engraved lettering facing +z, centred on its bounding box"""
    import bmesh
    me=b.text(t,size,0,m,font=FONT);bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=size*.004)
    bmesh.ops.dissolve_limit(bm,angle_limit=.2,use_dissolve_boundaries=False,verts=bm.verts[:],edges=bm.edges[:])
    bmesh.ops.triangulate(bm,faces=bm.faces[:])
    xs=[v.co.x for v in bm.verts];ys=[v.co.y for v in bm.verts]
    bmesh.ops.translate(bm,vec=(-(min(xs)+max(xs))/2,-(min(ys)+max(ys))/2,0),verts=bm.verts[:]);bm.to_mesh(me);bm.free();return me
def quads(b,L,m):
    """flat marks: list of 4-point loops"""
    v=[];f=[]
    for q in L:n=len(v);v+=list(q);f.append(tuple(range(n,n+len(q))))
    b.n+=1;me=bpy.data.meshes.new(f'{b.pre}.q{b.n}');me.from_pydata(v,[],f);me.materials.append(mat(m));return me
def mark(x0,x1,z0,z1,y):
    """rectangle in the plane y=const facing -y"""
    return [(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]
def weigh(me,apply=True):
    """corner normals weighted by face area within each smooth fan, so that flat faces stay flat right up to their rounded edges"""
    import numpy as np
    nl=len(me.loops);np_=len(me.polygons)
    if not nl:return me
    if 'custom_normal' in me.attributes:me.attributes.remove(me.attributes['custom_normal'])
    g=lambda c,k,n,t=np.float32:(lambda x:(c.foreach_get(k,x),x)[1])(np.empty(n,t))
    lv=g(me.loops,'vertex_index',nl,np.int32).astype(np.int64);cn=g(me.corner_normals,'vector',nl*3).reshape(-1,3)
    lt=g(me.polygons,'loop_total',np_,np.int32);pn=g(me.polygons,'normal',np_*3).reshape(-1,3);pa=g(me.polygons,'area',np_);lp=np.repeat(np.arange(np_),lt)
    q=np.round(cn*900).astype(np.int64)+1000;_,fi=np.unique((lv<<36)|(q[:,0]<<24)|(q[:,1]<<12)|q[:,2],return_inverse=True);fi=fi.reshape(-1)
    ac=np.zeros((fi.max()+1,3));np.add.at(ac,fi,(pn*pa[:,None])[lp].astype(np.float64));an=ac[fi];al=np.linalg.norm(an,axis=1);an/=np.maximum(al,1e-20)[:,None]
    ok=(al>1e-16)&((an*cn).sum(1)>.4);nn=np.where(ok[:,None],an,cn).tolist()
    if not apply:return nn
    me.normals_split_custom_set(nn);return me
def wedge(b,me,h=pi/16):
    """the sector |azimuth|<h of a mesh; corner normals of the whole mesh are kept, so that repeated sectors join without a trace"""
    import bmesh
    bm=bmesh.new();bm.from_mesh(me)
    for s in(1,-1):bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=2e-6,plane_co=(0,0,0),plane_no=(-sin(s*h),cos(s*h),0))
    t=bpy.data.meshes.new('tmp');bm.to_mesh(t);bm.free();cn=weigh(t,False)
    vi={};v=[];f=[];nn=[]
    for q in t.polygons:
        c=q.center
        if c.x<=0 or abs(atan2(c.y,c.x))>h-1e-6:continue
        L=[]
        for i,li in zip(q.vertices,q.loop_indices):
            if i not in vi:vi[i]=len(v);v.append(tuple(t.vertices[i].co))
            L.append(vi[i]);nn.append(cn[li])
        f.append(L)
    sh={tuple(sorted((vi[e.vertices[0]],vi[e.vertices[1]]))) for e in t.edges if e.use_edge_sharp and e.vertices[0] in vi and e.vertices[1] in vi}
    b.n+=1;o=bpy.data.meshes.new(f'{b.pre}.w{b.n}');o.from_pydata(v,[],f);o.materials.append(me.materials[0])
    for q in o.polygons:q.use_smooth=True
    for e in o.edges:
        if tuple(sorted(e.vertices)) in sh:e.use_edge_sharp=True
    o.normals_split_custom_set(nn);bpy.data.meshes.remove(t);return o
# ================================================================================================ floor stand
def pedestal(b,k):
    P=lambda me,M:b.put(me,rot=M)
    g=b.lathe([(0,0),(.348,0),(.348,.022),(.336,.032),(.336,.05),(.325,.058),(.312,.07),(.304,.09),(.285,.098),(.28,.115),(0,.115)],'green',72);P(g,MO)
    P(b.lathe(ring_prof(.333,.3405,.035,.047),'brass',72),MO)
    P(b.lathe(ring_prof(.276,.2835,.10,.111),'brass',72),MO)
    # six lantern columns
    sh=b.lathe([(0,.035),(.0175,.035),(.0185,.10),(.0185,.30),(.0165,.50),(.0165,.53),(0,.53)],'green',24)
    cp=b.lathe([(0,0),(.034,0),(.034,.010),(.029,.014),(.031,.022),(.026,.028),(.0205,.034),(.0205,.044),(0,.044)],'brass',24)
    ct=b.lathe([(0,0),(.018,0),(.0205,.006),(.018,.012),(.019,.02),(.027,.034),(.031,.040),(.031,.048),(0,.048)],'brass',24)
    col=b.join([(sh,T()),(cp,T()),(ct,T(0,0,.515)),(b.lathe(ring_prof(.016,.021,.27,.283),'brass',24),T())])
    R0=.215
    for i in range(6):
        a=math.radians(12+60*i);P(col,MO@Rz(a)@T(R0,0,.112))
    # gothic arcade between the columns
    w=R0-.034;o=[(-w/2,.50),(-w/2,.678),(w/2,.678),(w/2,.50)]
    ww=.166;ap=.667;ys=ap-.866*ww
    o=[(-w/2,.505),(-w/2,.678),(w/2,.678),(w/2,.505)]+[(ww/2,.505),(ww/2,ys)]+arc(-ww/2,ys,ww,0,pi/3,10)+arc(ww/2,ys,ww,2*pi/3,pi,10)[1:]+[(-ww/2,.505)]
    ar=b.extrude(clean(o),.016,'green',bevel=.002)
    tr=b.tube([(x,y,.009) for x,y in [(ww/2,.51),(ww/2,ys)]+arc(-ww/2,ys,ww,0,pi/3,9)+arc(ww/2,ys,ww,2*pi/3,pi,9)[1:]+[(-ww/2,.51)]],.0032,'brass',6)
    arj=b.join([(ar,T()),(tr,T())])
    for i in range(6):
        a=math.radians(42+60*i);P(arj,MO@Rz(a)@T(R0*cos(pi/6),0,0)@YZ)
    # crown
    P(b.lathe([(.051,.675),(.2492,.675),(.252,.678),(.252,.698),(.238,.706),(.17,.710),(.16,.714),(.051,.714),(.051,.675)],'green',72),MO)
    P(b.lathe(ring_prof(.249,.2565,.686,.696),'brass',72),MO)
    for i in range(12):P(k.bolt(.0065),MO@Rz(pi/6*i+.26)@T(.205,0,.708))
    # thrust race, fixed half
    P(b.lathe([(.068,.714),(.104,.714),(.104,.7255),(.102,.7275),(.0922,.7275),(.0897,.7262),(.0872,.7252),(.085,.7249),(.0828,.7252),(.0803,.7262),(.0778,.7275),(.070,.7275),(.068,.7255),(.068,.714)],'steel',56),MO)
    ball=b.lathe([(.0085*sin(pi*i/7)*(0 if i in(0,7) else 1),-.0085*cos(pi*i/7)) for i in range(8)],'steel',12);bj=b.join([(ball,Rz(2*pi*i/22)@T(.085,0,.7335)) for i in range(22)])
    cage=b.lathe(ring_prof(.0790,.0910,.7319,.7351,.0005),'brass',44)
    b.node('A.balls',b.join([(bj,T()),(cage,T())]))
    # oil cups on the crown
    for a in (.9,2.6,4.7):P(k.oil(),MO@Rz(a)@T(.135,0,.712))
def mast(b,k):
    P=lambda me,M:b.put(me,rot=M)
    P(k.tube(.05,.036,.515,'steel',48,z0=.66),MO)                    # ground steel journal inside the hub
    P(b.lathe([(.05,1.172),(.062,1.172),(.066,1.18),(.066,1.19),(.056,1.198),(.05,1.20),(.05,1.172)],'brass',40),MO)
    P(b.extrude(clean([(.058,1.1745),(.060,1.1880)]+bez((.078,1.1865),(.106,1.176),(.122,1.1545),5)+[(.1370,1.1484),(.1465,1.1464),(.1370,1.1470)]+bez((.114,1.1495),(.096,1.1660),(.074,1.1735),5)),.0046,'blued',bevel=.0008),MO@Rz(-pi/2)@XZ)   # hand of the index dial
    P(k.fluted(.048,.155,bore=.036),MO@T(0,0,1.195))
    # windowed length for the pusher rod's cross pin (window toward the loading station, azimuth 0)
    w=.0135;a=asin(w/.048);a2=asin(w/.036)
    o=arc(0,0,.048,a,2*pi-a,36)+arc(0,0,.036,2*pi-a2,a2,30);P(b.extrude(o,.096,'green',bevel=.001,z0=1.35),MO)
    for z in(1.344,1.446):P(b.lathe(ring_prof(.036,.058,z-.008,z+.008,.003),'brass',40),MO)
    P(k.fluted(.048,.36,bore=.036),MO@T(0,0,1.452))
    P(b.lathe([(.036,1.79),(.052,1.79),(.06,1.80),(.062,1.82),(.062,1.875),(.06,1.895),(.052,1.905),(.036,1.905),(.036,1.79)],'green',44),MO)
    for z in(1.80,1.895):P(b.lathe(ring_prof(.05,.0645,z-.004,z+.004,.0015),'brass',44),MO)
    P(k.fluted(.048,.05,bore=.036),MO@T(0,0,1.905))
    P(b.lathe([(.036,1.945),(.056,1.945),(.064,1.955),(.064,2.045),(.056,2.06),(.036,2.06),(.036,1.945)],'green',44),MO)
    P(k.fluted(.046,.07,bore=.034),MO@T(0,0,2.055))
    P(b.lathe([(.0245,2.11),(.05,2.11),(.054,2.118),(.048,2.126),(.052,2.138),(.07,2.156),(.074,2.162),(.074,2.172),(.06,2.178),(.042,2.183),(.034,2.189),(.031,2.197),(.0245,2.197),(.0245,2.11)],'brass',44),MO)
    P(b.extrude(circ(.0255,28),.016,'bronze',[circ(.0115,20,-.0111,.0046)],bevel=.001,z0=2.183),MO)
# ================================================================================================ rotor
QN=16
def quatrefoil(a=.043,d=.047,n=12):
    o=[]
    for q in range(4):
        for i in range(n):
            f=-pi/4+pi/2*i/n;r=d*cos(f)+sqrt(a*a-(d*sin(f))**2);o.append((r*cos(q*pi/2+f),r*sin(q*pi/2+f)))
    return o
def petal():
    t=math.tan(pi/16);w=.0135/cos(pi/16);f=lambda r:r*t-w
    up=[(.172,f(.172)),(.30,f(.30)),(.42,f(.42))]+bez((.50,f(.50)),(.572,f(.572)),(.614,0),9)
    return clean(up+[(x,-y) for x,y in up[::-1]]+bez((.172,-f(.172)),(.152,0),(.172,f(.172)),6)[1:-1])
def rotor(b,k):
    """everything on the carousel that has no 16-fold symmetry or few vertices; the plate itself comes in 16 equal sectors (see slots)"""
    parts=[]
    # hub
    hub=b.lathe([(.052,.7395),(.0778,.7395),(.0803,.7408),(.0828,.7418),(.085,.7421),(.0872,.7418),(.0897,.7408),(.0922,.7395),(.108,.7395),(.108,.7515),(.084,.758),(.079,.773),(.126,.777),(.126,.785),(.0775,.785),(.0775,.805),(.118,.805),(.118,.813),(.092,.819),(.078,.832),(.0715,.862),(.0695,.98),(.074,1.04),(.09,1.075),(.135,1.092),(.158,1.10),(.16,1.118),(.052,1.118),(.052,.7395)],'bronze',44)
    cap=b.lathe([(.053,1.134),(.1525,1.134),(.1525,1.1395),(.1505,1.1415),(.0925,1.1415),(.0890,1.1440),(.0790,1.1580),(.0740,1.1655),(.053,1.1655),(.053,1.134)],'brass',56)
    parts+=[(hub,T()),(cap,T())]
    # index dial: the numeral at the hand is the position under the reading head
    parts.append((b.lathe(ring_prof(.0950,.1482,1.1408,1.1432,.0008),'enamel',56),T()))
    tk=[];zd=1.14345
    for j in range(32):
        a=pi/16*j-3*pi/8;h=.0007 if j%2==0 else .0004;r0,r1=(.1390,.1470) if j%2==0 else (.1430,.1470);ca,sa=cos(a),sin(a)
        tk.append([(r0*ca+h*sa,r0*sa-h*ca,zd),(r1*ca+h*sa,r1*sa-h*ca,zd),(r1*ca-h*sa,r1*sa+h*ca,zd),(r0*ca-h*sa,r0*sa+h*ca,zd)])
        if j%2==0:parts.append((label(b,str(j//2+1),.0250),Rz(a)@T(.1200,0,zd)@Rz(pi/2)))
    parts.append((quads(b,tk,'black'),T()))
    parts+=[(k.screw(.0055,.0035),Rz(2*pi*i/8)@T(.105,0,.8128)) for i in range(8)]
    # wave rim: gilt rail (roller path on top) with an enamel face and the slot graduation
    w=G['wave'];N=168;rp=G['rP'];rr=w['rr'];v=[];f=[];ri,ro,zb=.933,.952,1.0945;e=.0016;vv=[];ff=[];ra,rb_=.9512,.9540
    def top(bp):
        m=w['A']*3*cos(3*bp)/rp;c=sqrt(1+m*m);return bp+rr*m/c/rp,G['zw']+w['A']*sin(3*bp)-rr/c
    for i in range(N):
        be,z=top(2*pi*i/N)
        for r,zz in((ri,zb),(ri,z-e),(ri+e,z),(ro-e,z),(ro,z-e),(ro,zb)):v.append((r*cos(be),r*sin(be),zz))
        for r,zz in((ra,zb),(rb_,zb),(rb_,z-.0032),(ra,z-.0026)):vv.append((r*cos(be),r*sin(be),zz))
    for i in range(N):
        for q in range(6):f.append((i*6+q,((i+1)%N)*6+q,((i+1)%N)*6+(q+1)%6,i*6+(q+1)%6))
        for q in range(4):ff.append((i*4+q,((i+1)%N)*4+q,((i+1)%N)*4+(q+1)%4,i*4+(q+1)%4))
    parts.append((b.raw(v,f,'gilt',30),T()));parts.append((b.raw(vv,ff,'enamel',30),T()))
    R=rb_+.00022;tk=[]
    for i in range(96):
        a=2*pi*i/96;be,z=top(a);z-=.0038;h=.0011 if i%6==0 else .0005;z1=z if i%6==0 else zb+(z-zb)*(.5 if i%3==0 else .3)
        tk.append([(R*cos(a+s*h/R),R*sin(a+s*h/R),zz) for s,zz in((-1,zb+.0006),(1,zb+.0006),(1,z1),(-1,z1))])
    parts.append((quads(b,tk,'black'),T()))
    b.node('A.rotor',b.join(parts))
def sector(b,k):
    """one sixteenth of the carousel: plate with tracery, rings, detent rim, rib (centred on its slot at azimuth 0)"""
    hs=[circ(.053,40),rrect(.676,-.018,.894,.018,.0175,5)]
    for h in(pi/16,-pi/16):
        hs+=[tf2(petal(),h),tf2([(x+.785,y) for x,y in quatrefoil(n=10)],h),tf2(circ(.013,14,.652,0),h)]
    ps=[(wedge(b,b.extrude(circ(.925,192),.016,'green',hs,bevel=.0022,z0=1.118)),T())]
    top=[(.07,1.118),(.632,1.118),(.632,1.088)]+[(.632-.56*t,1.088-.145*t**1.9) for t in [i/8 for i in range(1,9)]]
    ps.append((b.extrude(clean(top),.011,'green',bevel=.002),XZ))
    ring=lambda prof,m:ps.append((wedge(b,b.lathe(prof,m,160)),T()))
    ring([(.606,1.118),(.606,1.094),(.614,1.088),(.634,1.088),(.640,1.094),(.640,1.118),(.606,1.118)],'green')
    ring([(.908,1.118),(.908,1.086),(.957,1.086),(.9585,1.0875),(.9585,1.093),(.957,1.0945),(.925,1.0945),(.925,1.118),(.908,1.118)],'brass')
    ps.append((wedge(b,b.extrude([tuple(p) for p in GEO['rim']],.026,'blued',[circ(.922,160)],bevel=.0015,z0=1.0600)),T()))
    ring(ring_prof(.9150,.9330,1.0530,1.0605,.0015),'brass')
    for r in(.6655,.9215):ring([(r-.0035,1.1335),(r-.0035,1.1355),(r-.0015,1.1375),(r+.0015,1.1375),(r+.0035,1.1355),(r+.0035,1.1335)],'gilt')
    # beads round the openings (half a pitch on)
    h=pi/16;z=1.1342
    ps.append((b.tube([(x,y,z) for x,y in tf2(petal(),h)],.0030,'gilt',6,closed=True),T()))
    ps.append((b.tube([(x,y,z) for x,y in tf2([(x+.785,y) for x,y in quatrefoil(n=8)],h)],.0030,'gilt',6,closed=True),T()))
    return ps
def slots(b,k):
    """guide posts (green casting, brass groove liner), spring clip foot, number plate; joined with its sector of the carousel"""
    parts=sector(b,k);c=.0150;zA,zB,zC=1.134,1.360,1.372;hw,wl,lip=.0068,.0016,.0046
    for inner in(True,False):
        sg_=1 if inner else -1;X=lambda x:.785-sg_*(.785-x)                     # mirror about the tablet centre
        x0,x1,x2=.652,.687,.6785
        # liner (flanged U)
        def U(h,x2):return [(X(x1),-h),(X(x1),-(h+lip)),(X(x1-.0020),-(h+lip)),(X(x1-.0020),-(h+wl)),(X(x2-wl),-(h+wl)),(X(x2-wl),h+wl),(X(x1-.0020),h+wl),(X(x1-.0020),h+lip),(X(x1),h+lip),(X(x1),h),(X(x2),h),(X(x2),-h)]
        A=U(hw,x2);B_=U(hw+.0042,x2-.002)
        parts.append((k.loft([[(x,y,zA+.006) for x,y in A],[(x,y,zB) for x,y in A],[(x,y,zC) for x,y in B_]],'brass'),T()))
        # casting
        xf=x1-.0020;hh=hw+wl;xb=x2-wl
        def body(dc,dx,z,ch=.0045,fl=0):
            cc=c+dc;h=hh+fl*.0042;q=xb-fl*.002
            return [(X(x0-dx+ch),-cc,z),(X(xf+dx*.0),-cc,z),(X(xf),-h,z),(X(q),-h,z),(X(q),h,z),(X(xf),h,z),(X(xf),cc,z),(X(x0-dx+ch),cc,z),(X(x0-dx),cc-ch,z),(X(x0-dx),-(cc-ch),z)]
        R=[body(.0062,.0050,zA),body(.0062,.0050,zA+.012),body(.0040,.0035,zA+.019),body(.0008,.0006,zA+.030),body(0,0,zA+.042),body(0,0,1.334),body(.0012,.0010,1.337),body(.0012,.0010,1.343),body(0,0,1.346),body(0,0,zB),body(0,-.0030,zC-.004,fl=.7),body(-.0012,-.0060,zC,fl=1)]
        parts.append((k.loft(R,'green'),T()))
        # gilt mouldings, lancet panels on the cheeks, finial
        for z in(zA+.0155,1.340):
            e=.0005 if z>1.2 else .0056;o=[(X(x0-e*.9-.0012),-(c+e-.0045)),(X(x0-e*.9+.0045),-(c+e+.0012)),(X(xf-.0006),-(c+e+.0012))]
            for s in(1,-1):parts.append((b.tube([(x,s*y,z) for x,y in [(X(xf-.0004),-(c+e+.0005)),(X(x0-e*.9+.0045),-(c+e+.0005)),(X(x0-e*.9-.0003),-(c+e-.0043)),(X(x0-e*.9-.0003),0)]],.0017,'gilt',6),T()))
        for s in(1,-1):
            L=lancet(X(.6670),1.190,.0155,.135,5);parts.append((b.tube([(x,s*(c+.0002),z) for x,z in L],.0011,'gilt',5,closed=True),T()))
        fin=b.lathe([(0,0),(.0068,0),(.0068,.0012),(.0036,.0024),(.0030,.0040),(.0050,.0062),(.0046,.0088),(.0016,.0102),(0,.0105)],'gilt',14);parts.append((fin,T(X(.6660),0,zC)))
        # foot
        if inner:o=rrect(.6405,-.0335,.6745,.0335,.007,3);xs=.658
        else:o=rrect(.8955,-.0335,.9195,.0335,.007,3);xs=.908
        parts.append((b.extrude(o,.006,'brass',bevel=.0012,z0=1.134),T()));parts+=[(k.screw(.0042),T(xs,s*.0272,1.140)) for s in(1,-1)]
    # flying buttress behind the inner post
    bt=[(.6545,1.325),(.6545,1.134),(.572,1.134),(.575,1.143)]+bez((.602,1.147),(.645,1.19),(.649,1.325),9)
    parts.append((b.extrude(clean(bt),.0085,'green',bevel=.0015),XZ))
    parts.append((b.tube([(x-.0008,0,z+.0004) for x,z in [(.577,1.1440)]+bez((.602,1.147),(.645,1.19),(.649,1.325),8)],.0016,'gilt',6),T()))
    # clip foot on the +s cheek
    cl=G['clip'];parts.append((b.box(.020,.00601,.020,'brass',.001),T(.6655,c+.0027,cl['z'])))
    # number plate on the outer post
    fr=b.extrude(rrect(-.0155,-.021,.0155,.021,.005,3),.0022,'brass',bevel=.0005);en=b.extrude(rrect(-.0132,-.0187,.0132,.0187,.004,3),.0012,'enamel',bevel=.0004)
    parts+=[(fr,T(.9190,0,1.245)@YZ),(en,T(.9206,0,1.245)@YZ)]
    me=b.join(parts)
    for j in range(QN):b.node('A.slot.%d'%j,me)
    for j in range(QN):
        n=j+1;b.node('A.num.%d'%j,b.join([(label(b,str(n),.030 if n<10 else .0255),T(.92155,0,1.245)@YZ)]))
    # spring clip: blued leaf with a steel ball nose
    L=cl['r']-cl['r0'];R=cl['R'];ys=.0062;h=cl['h']
    leaf=b.extrude(clean([(0,-.0085),(.006,-.009),(.038,-.0062),(L-.006,-.0048)]+arc(L,0,.0068,-.8*pi/2,.8*pi/2,8)+[(L-.006,.0048),(.038,.0062),(.006,.009),(0,.0085)]),.0018,'blued',bevel=.0003)
    n=8;pr=[(0,-R)]+[(R*sin(q),-R*cos(q)) for q in [acos(-ys/R)*i/n for i in range(1,n+1)]]+[(0,ys)]
    dome=b.lathe(pr,'steel',20);cup=b.lathe([(R*.93,ys-.0022),(R*.93+.0018,ys-.0012),(R*.93+.0018,ys+.0012),(0,ys+.0012)],'brass',20)
    cp=b.join([(leaf,T(0,.0009,0)@XZ),(dome,T(L,-h,0)@AY),(cup,T(L,-h,0)@AY),(k.screw(.0032,.002),T(.008,.0018,0)@AY)])
    for j in range(QN):b.node('A.clip.%d'%j,cp)
    # START plate (slot 15)
    pl=b.extrude(rrect(.6780,1.125,.8920,1.262,.002,2),.012,'steel',bevel=.0012)
    plq=b.box(.19,.07,.003,'enamel',.002);tx=label(b,'START',.042);ps=[(pl,XZ)]
    for s in(0,1):
        F=T(.785,0,0)@Rz(pi*s);ps+=[(plq,F@T(0,-.007,1.195)@XZ),(tx,F@T(0,-.00885,1.195)@XZ)]
    ps+=[(k.screw(.004),T(x,-.006,1.245)@Rx(pi/2)) for x in(.696,.874)]+[(k.screw(.004),T(x,.006,1.245)@Rx(-pi/2)) for x in(.696,.874)]
    b.node('A.start',b.join(ps))
# ================================================================================================ Geneva
def gen_outline(hw,rLc):
    C0,Rp=G['C0'],G['Rp'];Ro=C0*cos(pi/16);xb=C0-Rp-.001;xm=sqrt(Ro*Ro-hw*hw)
    cf=(C0*C0+rLc*rLc-Ro*Ro)/(2*C0*rLc);pm=acos(cf)
    aq=asin(hw/Ro);o=[]
    s=[(xm,-hw),(xm-.02,-hw),(xb,-hw)]+arc(xb,0,hw,-pi/2,-1.5*pi,7)[1:-1]+[(xb,hw),(xm-.02,hw),(xm,hw)]
    h=pi/16;cx,cy=C0*cos(h),C0*sin(h)
    lk=[(cx+rLc*cos(h+pi+p),cy+rLc*sin(h+pi+p)) for p in [pm-2*pm*i/24 for i in range(25)]]
    a0=atan2(lk[0][1],lk[0][0]);s+=[(Ro*cos(a),Ro*sin(a)) for a in (aq+(a0-aq)*.5,)]
    sec=s+lk+[(Ro*cos(a),Ro*sin(a)) for a in (pi/8-aq-(a0-aq)*.5,)]
    for j in range(16):o+=tf2(sec,j*pi/8)
    return clean(o)
def geneva(b,k):
    hw=.0116;rL=.0945;aS=(G['th0']+pi/16)%(pi/8);o=gen_outline(hw,rL+.0005)
    hs=[circ(.0776,40)]
    for q in range(8):
        a0,a1=q*pi/4,(q+1)*pi/4;L=[]
        for r,d,sgn,nq in((.455,.016,1,10),(.15,.0165,-1,5)):
            e=d/r;pts=[(r*cos(a),r*sin(a)) for a in [a0+e+(a1-a0-2*e)*i/nq for i in range(nq+1)]];L+=pts if sgn>0 else pts[::-1]
        hs.append(clean(L))
    wh=wedge(b,b.extrude(o,.020,'brass',hs,bevel=.0014,z0=.785),pi/8)
    for j in range(8):b.node('A.gen.%d'%j,wh)
    ps=[(b.lathe([(.458,.8045),(.458,.8065),(.462,.808),(.474,.808),(.478,.8065),(.478,.8045)],'gilt',80),T())]
    ps+=[(k.screw(.0055,.0035),Rz(aS+q*pi/4)@T(.136,0,.805)) for q in range(8)]
    b.node('A.geneva',b.join(ps))
    # ------------------------------------------------ driver (pin on local +x)
    C0,Rp=G['C0'],G['Rp'];ph=G['ph0'];s=sin(pi/16)
    # crescent of the locking disc: envelope of the star points in the driver frame
    import numpy as np
    W_=[]
    for j in(-1,0,1):W_+=tf2(o,0) if j==0 else []
    P0=np.array([p for p in o if hypot(*p)>.50]);d=np.linalg.norm(np.roll(P0,-1,0)-P0,axis=1)
    dense=[]
    for i in range(len(o)):
        p,q=np.array(o[i]),np.array(o[(i+1)%len(o)]);L=np.linalg.norm(q-p)
        if hypot(*p)<.50 and hypot(*q)<.50:continue
        n=max(1,int(L/.0015));dense+=[p+(q-p)*t/n for t in range(n)]
    D=np.array(dense);av=np.full(1440,9.)
    for q in np.linspace(-G['gE']/2-.004,G['gE']/2+.004,400):
        al=-atan2(s*sin(q),1-s*cos(q));ca,sa=cos(al),sin(al);X=D[:,0]*ca-D[:,1]*sa-C0;Y=D[:,0]*sa+D[:,1]*ca
        r=np.hypot(X,Y);m=r<rL+.03;th=np.arctan2(Y[m],X[m])-(pi+q);ix=np.round((th%(2*pi))/(2*pi)*1440).astype(int)%1440;np.minimum.at(av,ix,r[m])
    # fill gaps (sampling) by neighbourhood min
    av2=av.copy()
    for e in range(-9,10):av2=np.minimum(av2,np.roll(av,e))
    ang=np.arange(1440)/1440*2*pi;rr_=np.minimum(rL,np.maximum(.0100,av2-.0016))
    lock=[(float(rr_[i])*cos(ang[i]),float(rr_[i])*sin(ang[i])) for i in range(0,1440,12)]
    G['lock_min']=float(rr_.min())
    ld=b.extrude(lock,.0196,'steel',[circ(.010,16,.058*cos(a),.058*sin(a)) for a in(pi*.62,pi,pi*1.38)],bevel=.0012,z0=.7852)
    # carrier disc below the wheel, with a crescent counterweight
    co=circ(.142,72);ch=[circ(.0141,24)]
    for a0,a1 in((.42,1.75),(2*pi-1.75,2*pi-.42),(2.02,2.88),(2*pi-2.88,2*pi-2.02)):
        ch.append(clean(arc(0,0,.122 if a0 in(.42,2*pi-1.75) else .104,a0,a1,10)+arc(0,0,.048,a1,a0,8)))
    car=b.extrude(co,.013,'blued',ch,bevel=.0015,z0=.7585)
    ps=[(ld,T()),(car,T())]
    ps.append((b.lathe([(0,.352),(.0128,.352),(.0140,.3532),(.0140,.7835),(.0092,.7845),(.0092,.8056),(.0140,.8064),(.0140,.8358),(.0130,.8370),(0,.8370)],'steel',28),T()))   # neck: the star points pass close by
    ps.append((k.tube(.030,.0139,.0122,'brass',32,z0=.7715),T()))
    ps.append((b.lathe([(.0139,.8058),(.026,.8058),(.026,.810),(.020,.8135),(.0139,.8135)],'brass',32),T()))
    ps.append((b.extrude(circ(.021,6),.012,'blued',[circ(.0138,24)],bevel=.0015,z0=.8135),T()))
    ps.append((b.lathe([(0,.8365),(.0135,.8365),(.0135,.832),(.010,.842),(.004,.850),(.006,.856),(.004,.862),(0,.864)][0:1]+[(.0138,.8365),(.010,.8415),(.0045,.848),(.0065,.854),(.0045,.860),(0,.862)],'brass',24),T()))
    # crank pin with ruby roller
    ps.append((b.cyl(.0075,.056,'steel',20,z0=.757),T(Rp,0,0)))
    ps.append((k.tube(.0110,.0076,.0186,'ruby',28,z0=.7857,bev=.0008),T(Rp,0,0)))
    ps.append((b.lathe([(.0074,.8045),(.0105,.8045),(.0105,.8075),(.006,.813),(0,.813)],'blued',20),T(Rp,0,0)))
    ps.append((b.lathe([(.0075,.7715),(.0135,.7715),(.0135,.776),(.0105,.7855),(.0075,.7855)],'brass',24),T(Rp,0,0)))
    ps.append((k.screw(.006,.003),T(Rp,0,.7587)@Rx(pi)))
    # bevel at the foot: tooth on world +x when gd=0
    bv=b.bevel(.006,20,20,.025,'brass',bore=.0139);ps.append((bv,T(0,0,.55)@Rz(-ph)))
    ps.append((b.lathe([(.0139,.4545),(.030,.4545),(.030,.466),(.026,.4785),(.0139,.4785)],'brass',32),T()))
    ps.append((k.screw(.0035,.004),Rz(-ph+pi/2)@T(.0298,0,.4605)@AX))
    # comb cam
    cam=[tuple(p) for p in GEO['cam']][::4];hl=[circ(.0139,24)]
    for q in range(5):
        a=2*pi*q/5+.3;hl.append(clean(arc(0,0,.062,a-.42,a+.42,7)+arc(0,0,.036,a+.36,a-.36,5)))
    ps.append((b.extrude(cam,.0150,'steel',hl,bevel=.0012,z0=.6325),T()))
    ps.append((b.lathe([(.0139,.6220),(.027,.6220),(.030,.6260),(.030,.6545),(.027,.6585),(.0139,.6585)],'brass',32),T()))
    ps.append((k.screw(.0035,.004),Rz(1.3)@T(.0298,0,.652)@AX))
    ps.append((k.collar(.0235,.0139,.010,'brass'),T(0,0,.6685)))
    b.node('A.driver',b.join(ps))
def driver_frame(b,k):
    P=lambda me,M:b.put(me,rot=M)
    # foot step bearing on the floor
    g=b.lathe([(0,0),(.095,0),(.095,.016),(.085,.024),(.078,.03),(.062,.05),(.048,.09),(.042,.16),(.040,.30),(.046,.325),(.056,.335),(.056,.352),(.046,.360),(.0405,.362),(.0405,.350),(0,.350)],'green',48);P(g,MD)
    P(b.lathe([(.0147,.352),(.040,.352),(.040,.380),(.034,.388),(.0147,.388),(.0147,.352)],'bronze',40),MD)
    P(b.lathe([(0,.3495),(.039,.3495),(.039,.352),(0,.352)],'ruby',32),MD)
    P(b.lathe(ring_prof(.0385,.0455,.10,.116),'brass',40),MD)
    P(k.oil(),MD@Rz(2.2)@T(.036,0,.384))
    for i in range(6):P(k.bolt(.008),MD@Rz(i*pi/3+.2)@T(.080,0,.023))
    # banjo: fixed-centre arm from the crown to the driver bearing with two branches
    th=G['th0'];C0=G['C0'];ar=[]
    def arm(p,q,w0,w1,h,z,r1):
        a=atan2(q[1]-p[1],q[0]-p[0]);L=hypot(q[0]-p[0],q[1]-p[1])
        o=[(0,-w0/2),(0,w0/2)]+bez((L*.25,w0/2),(L*.6,w1/2),(L,w1/2),6)+bez((L,-w1/2),(L*.6,-w1/2),(L*.25,-w0/2),6)
        return b.extrude(clean(o),h,'green',bevel=.004,z0=z),T(p[0],p[1],0)@Rz(a)
    Dr=(C0*cos(th),C0*sin(th));Pl=tuple(G['Pl']);Sp=(G['spc'][0],G['spc'][1])
    m=lambda t:(Dr[0]*t,Dr[1]*t)
    ar.append(arm(m(.36),m(.945),.088,.052,.030,.688,0));ar.append(arm(m(.36),m(.945),.030,.018,.044,.680,0))
    j=m(.62);v=(Pl[0]-j[0],Pl[1]-j[1]);ar.append(arm(j,(j[0]+v[0]*.93,j[1]+v[1]*.93),.050,.030,.027,.6895,0))
    v=(Sp[0]-Dr[0],Sp[1]-Dr[1]);ar.append(arm((Dr[0]+v[0]*.2,Dr[1]+v[1]*.2),(Dr[0]+v[0]*.95,Dr[1]+v[1]*.95),.040,.022,.025,.6905,0))
    for me,M in ar:P(me,MO@M)
    boss=b.lathe([(.0235,.678),(.044,.678),(.047,.683),(.047,.727),(.044,.732),(.0235,.732),(.0235,.678)],'green',44);P(boss,MD)
    P(b.lathe([(.0147,.6755),(.028,.6755),(.028,.678),(.0235,.6785),(.0235,.7320),(.032,.7325),(.032,.7365),(.0147,.7365),(.0147,.6755)],'bronze',40),MD)
    for i in range(4):P(k.screw(.0038),MD@Rz(i*pi/2+.5)@T(.0375,0,.732))
    # lever pivot (hangs from the branch) and spring peg
    PL=MO@T(*Pl,0);P(b.lathe([(0,.684),(.026,.684),(.029,.688),(.029,.718),(.026,.722),(0,.722)],'green',36),PL)
    P(b.cyl(.0088,.092,'steel',24,z0=.615),PL);P(b.lathe([(0,.722),(.014,.722),(.014,.728),(.008,.735),(0,.735)],'brass',24),PL)
    P(b.lathe([(.0087,.6662),(.0155,.6662),(.0155,.6838),(.0087,.6838)],'brass',24),PL)
    P(b.extrude(circ(.0145,6),.009,'blued',bevel=.0012,z0=.6135),PL)
    SP=MO@T(*Sp,0);P(b.lathe([(0,.686),(.016,.686),(.018,.690),(.018,.714),(.016,.718),(0,.718)],'green',28),SP)
    P(b.lathe([(0,.626),(.0035,.626),(.0035,.634),(.0025,.637),(.0025,.643),(.0035,.646),(.0055,.655),(.0055,.688),(0,.688)],'steel',20),SP)
def combdrive(b,k):
    # cam lever : pivot at origin, +x along the lever
    le,lr,lx=G['le'],G['lr'],G['lext']
    o=clean(arc(0,0,.021,.5,2*pi-.5,18)+[(.04,-.0095),(lr-.02,-.0105)]+arc(lr,0,.0165,-2.1,-1.0,5)+[(lr+.03,-.0085),(le-.012,-.0075)]+arc(le,0,.0125,-2.3,-.7,6)+[(lx-.006,-.005)]+arc(lx,0,.0075,-1.4,1.4,8)+[(lx-.006,.005)]+arc(le,0,.0125,.7,2.3,6)+[(le-.012,.0075),(lr+.03,.0085)]+arc(lr,0,.0165,1.0,2.1,5)+[(lr-.02,.0105),(.04,.0095)])
    lv=b.extrude(o,.011,'blued',[circ(.0094,20),circ(.0052,14,lr),circ(.0042,14,le),circ(.0022,10,lx)],bevel=.0014)
    ps=[(lv,T(0,0,.0195)),(k.tube(.0165,.0094,.030,'brass',28,z0=-.0115),T()),]
    ps.append((b.cyl(.0051,.040,'steel',18,z0=-.0125),T(lr,0,0)));ps.append((k.screw(.0075,.003),T(lr,0,.025)));ps.append((b.lathe([(0,-.0155),(.0085,-.0155),(.0085,-.0110),(.0052,-.0110)],'blued',18),T(lr,0,0)))
    # spring post: drop from lever plane (z +.0195) to the spring plane 0
    ps.append((b.lathe([(0,.030),(.0042,.030),(.0042,.010),(.0022,.006),(.0022,-.003),(.0038,-.006),(0,-.008)],'steel',16),T(lx,0,0)))
    # link pin hangs down to plane 0
    ps.append((b.cyl(.0041,.044,'steel',16,z0=-.0135),T(le,0,0)));ps.append((k.screw(.0062,.0025),T(le,0,.025)));ps.append((b.lathe([(0,-.0160),(.0065,-.0160),(.0065,-.0115),(.0042,-.0115)],'blued',16),T(le,0,0)))
    b.node('A.clev',b.join(ps))
    r=G['rr'];rl=b.lathe([(.0053,-.0095),(r*.62,-.0095),(r*.66,-.0078),(r*.80,-.0078),(r*.84,-.0090),(r-.001,-.0090),(r,-.008),(r,.008),(r-.001,.0090),(r*.84,.0090),(r*.80,.0078),(r*.66,.0078),(r*.62,.0095),(.0053,.0095),(.0053,-.0095)],'bronze',36)
    b.node('A.croll',b.join([(rl,T())]+[(k.b.cyl(.0012,.0163,'dark',8),Rz(i*pi/3)@T(r*.73,0,0)) for i in range(6)]))
    # link rod between crank and lever (ball-ended, +x from crank to lever)
    L=G['Lr'];ps=[]
    ps.append((b.lathe([(0,.020),(.0050,.020),(.0050,.035),(.0064,.05),(.0070,L/2),(.0064,L-.05),(.0050,L-.035),(.0050,L-.020),(0,L-.020)],'steel',20),AX))
    for x,s in((0,1),(L,-1)):
        ps.append((b.lathe([(.0044,-.0068),(.0105,-.0068),(.0122,-.0050),(.0122,.0050),(.0105,.0068),(.0044,.0068),(.0044,-.0068)],'brass',20),(T(x,0,0) if x else T(x,0,0)@XZ)))
        ps.append((b.lathe([(0,0),(.0072,0),(.0078,.004),(.0078,.012),(.0062,.016),(0,.016)],'brass',18),T(x+s*.0105,0,0)@(AX if s>0 else Ry(-pi/2))))
        ps.append((b.extrude(circ(.0085,6),.006,'blued',bevel=.0008,z0=.016),T(x+s*.0105,0,0)@(AX if s>0 else Ry(-pi/2))))
    b.node('A.clink',b.join(ps))
    # foot crank : local x = outward along u, y up ; arms (-ci,0) and (0,cv)
    ci,cv=G['ci'],G['cv'];w=.011
    o1=clean([(-ci+.004,-.0085)]+bez((-.05,-.0115),(-.03,-.0125),(-.018,-.0130),5)+arc(0,0,.0215,-2.5,2.5,16)+bez((-.018,.0130),(-.05,.0115),(-ci+.004,.0085),5)+arc(-ci,0,.0128,.75,2*pi-.75,10))
    o2=clean(arc(0,0,.0205,pi-.95,2*pi+.95,14)+bez((.0105,.024),(.0085,.05),(.0068,cv-.011),5)+arc(0,cv,.0112,-.75,pi+.75,10)+bez((-.0068,cv-.011),(-.0085,.05),(-.0105,.024),5))
    ps=[(b.extrude(o1,.010,'blued',[circ(.0091,20),circ(.0046,14,-ci,0),rrect(-.105,-.0032,-.034,.0032,.003,3)],bevel=.0015),T()),(k.tube(.0175,.0091,.032,'brass',28),T()),(b.cyl(.0090,.060,'steel',20),T())]
    ar=b.extrude(o2,.0045,'blued',[circ(.0091,20)],bevel=.0010)
    for q in(1,-1):ps+=[(ar,T(0,0,q*.0103)),(k.screw(.0062,.0025),T(0,cv,q*.01255)@(T() if q>0 else Rx(pi)))]
    ps.append((b.cyl(.0040,.0252,'steel',12),T(0,cv,0)))
    b.node('A.ccrank',b.join(ps))
    # crank pedestal (two cheeks) on the plinth
    MC=MO@T(G['cp'][0],G['cp'][1],0)@Rz(G['thu'])
    ck=clean([(-.062,.115),(.062,.115),(.062,.128)]+bez((.040,.140),(.018,.22),(.0165,.50),8)+arc(0,G['cz'],.0215,-.6,pi+.6,12)+bez((-.0165,.50),(-.018,.22),(-.040,.140),8)+[(-.062,.128)])
    hl=clean([(-.018,.16),(.018,.16)]+bez((.013,.22),(.0075,.36),(.0055,.46),6)+bez((-.0055,.46),(-.0075,.36),(-.013,.22),6))
    cm=b.extrude(ck,.009,'green',[circ(.0135,24,0,G['cz']),hl],bevel=.0018)
    for s in(1,-1):
        b.put(cm,rot=MC@T(0,s*.0245,0)@XZ);b.put(k.bush(.0092,.0135,.011,.004),rot=MC@T(0,s*.0245,G['cz'])@XZ)
        for x in(-.05,.05):b.put(k.bolt(.0055),rot=MC@T(x,s*.037,.126))
        b.put(b.box(.12,.020,.011,'green',.003),rot=MC@T(0,s*.034,.1195))
    b.put(k.rod(.005,.041,'brass'),rot=MC@T(.0,-.0205,.146)@AY)
    # mast rod (long connecting rod, B at origin, +z to the beam tail); it carries the pins of both clevises
    L=G['Lm'];ps=[(b.lathe([(0,.030),(.0062,.030),(.0075,.06),(.0075,L-.07),(.0062,L-.038),(0,L-.038)],'steel',18),T())]
    for z,s,gi,go,wb,zn in((0,1,.0062,.0106,.0148,0),(L,-1,.0121,.0166,.0255,0)):
        M=T(0,0,z) if s>0 else T(0,0,z)@Rx(pi);R=M@(Rz(G['thu']+pi/2) if s>0 else Rz(-(HA+pi/2)))
        cl=[(-go,-.012)]+bez((-go,-.012),(-(go+gi)/2,-.0165),(-gi,-.012),4)[1:-1]+[(-gi,-.012),(-gi,wb),(gi,wb),(gi,-.012)]+bez((gi,-.012),((go+gi)/2,-.0165),(go,-.012),4)[1:-1]+[(go,-.012),(go,wb+.002)]+bez((go,wb+.002),(go,wb+.006),(.0075,wb+.0072),4)+bez((-.0075,wb+.0072),(-go,wb+.006),(-go,wb+.002),4)
        ps.append((b.extrude(clean(cl),.020,'brass',bevel=.0012),R@XZ))
        ps.append((b.lathe([(0,0),(.0102,0),(.0102,.003),(.008,.0065),(0,.0065)],'brass',18),M@T(0,0,wb+.0070)))
        if s>0:ps.append((b.extrude(circ(.0098,6),.006,'blued',bevel=.0008,z0=wb+.0135),M))
        pr=.0040 if s>0 else .0048;ps.append((b.cyl(pr,2*go,'steel',12),R@AX))
        for q in(1,-1):ps.append((k.screw(.0062,.0024),R@T(q*go,0,0)@(AX if q>0 else Ry(-pi/2))))
    b.node('A.crod',b.join(ps))
def beam(b,k):
    Ln,Lt=G['Ln'],G['Lt']
    # outline in the vertical plane, pivot at origin, nose +x, tail -x, counterweight arm beyond the tail
    xt=-Lt;xe=-.50
    up=bez((xe,.012),(-.36,.0155),(xt,.020),5)+bez((xt,.020),(-.12,.047),(0,.056),7)+bez((0,.056),(.20,.056),(Ln-.03,.017),9)
    o=clean(up+arc(Ln,0,.0165,.9,-.9,9)+[(x,-y) for x,y in up[::-1]])
    hs=[circ(.0136,26),circ(.0052,14,Ln,0),circ(.0052,14,xt,0)]
    def tri(x0,x1,h0,h1,r=.004):return clean([(x0,-h0),(x1,-h1)]+[(x1,h1),(x0,h0)])
    hs.append(clean(bez((.045,.026),(.12,.040),(.20,.0325),6)+bez((.20,-.0325),(.12,-.040),(.045,-.026),6)))
    hs.append(clean(bez((.225,.030),(.32,.027),(.42,.0175),6)+bez((.42,-.0175),(.32,-.027),(.225,-.030),6)))
    hs.append(clean(bez((-.045,.026),(-.12,.034),(-.205,.0125),6)+bez((-.205,-.0125),(-.12,-.034),(-.045,-.026),6)))
    bm_=b.extrude(o,.016,'green',hs,bevel=.003)
    ps=[(bm_,T())]
    # brass edging (tube along the upper and lower edge, both faces)
    for s in(1,-1):
        ps.append((b.tube([(x,y-.0045,s*.0085) for x,y in up[:-1]],.0026,'brass',6),T()));ps.append((b.tube([(x,-y+.0045,s*.0085) for x,y in up[:-1]],.0026,'brass',6),T()))
    ps.append((k.tube(.027,.0136,.030,'brass',36),T()));ps.append((b.cyl(.0133,.085,'steel',28),T()))
    for x in(Ln,xt):
        ps.append((k.tube(.0125,.0052,.0214 if x>0 else .0234,'brass',26),T(x,0,0)))
    # steelyard: graduated arm and sliding counterweight
    ps.append((b.box(.16,.0016,.0165,'enamel',.0004),T(-.345,.0225,0)))
    for i in range(13):ps.append((b.box(.0011,.0006,.0165 if i%3==0 else .009,'black',0),T(-.285-.01*i,.0236,0)))
    cw=b.lathe([(0,-.030),(.030,-.030),(.044,-.024),(.050,-.012),(.052,0),(.050,.012),(.044,.024),(.030,.030),(0,.030)],'brass',40)
    ps.append((cw,T(-.43,0,0)));ps.append((b.lathe(ring_prof(.046,.0535,-.0035,.0035,.001),'gilt',40),T(-.43,0,0)))
    ps.append((b.lathe([(0,0),(.0045,0),(.0045,.012),(.010,.014),(.0115,.018),(.0115,.024),(.009,.027),(0,.027)],'blued',20),T(-.43,.052,0)@AY@Rx(0)))
    b.node('A.beam',b.join(ps))
    # link (from crossbar pin at origin, +y up in local plane, length lk): two cheek plates
    lk=G['lk'];pl=b.bar([(0,0),(0,lk)],.017,.0045,'blued',hole=.0051)
    b.node('A.blink',b.join([(pl,T(0,0,.0135)),(pl,T(0,0,-.0135)),(k.rod(.004,.027,'brass'),T(0,lk/2,-.0135))]+[(b.cyl(.0048,.0314,'steel',12),T(0,y,0)) for y in(0,lk)]+[(k.screw(.0068,.0028),T(0,y,.0157)) for y in(0,lk)]+[(k.screw(.0068,.0028),T(0,y,-.0157)@Rx(pi)) for y in(0,lk)]))

# ================================================================================================ head frame
C1=W(1.045,0,0);C2=(-4.90,-.80,0);C3=(-4.325,-.675,0)
Y1,Y2=-.245,-.675;XL_,XR_=-4.90,-4.42
def stroke(c,w):
    """outline of a centre line c with half widths w (list or const)"""
    n=len(c);w=w if isinstance(w,(list,tuple)) else [w]*n;a=[];bk=[]
    for i,(x,y) in enumerate(c):
        x0,y0=c[max(0,i-1)];x1,y1=c[min(n-1,i+1)];d=hypot(x1-x0,y1-y0);nx,ny=-(y1-y0)/d,(x1-x0)/d;a.append((x+nx*w[i],y+ny*w[i]));bk.append((x-nx*w[i],y-ny*w[i]))
    return clean(a+bk[::-1])
def smooth(pts,n=6):
    """Catmull-Rom through points"""
    o=[]
    for i in range(len(pts)-1):
        p0,p1,p2,p3=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        for q in range(n):
            t=q/n;o.append(tuple(.5*((2*p1[c])+(-p0[c]+p2[c])*t+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*t*t+(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*t**3) for c in range(2)))
    return o+[tuple(pts[-1])]
def cbase(b,k):return k.memo('cbase',lambda:b.lathe([(0,0),(.068,0),(.068,.013),(.062,.019),(.056,.021),(.056,.030),(.049,.036),(.050,.044),(.046,.052),(.037,.058),(.0335,.07),(.0335,.10),(.0295,.112),(.0295,.125),(0,.125)],'green',36))
def cfin(b,k):return k.memo('cfin',lambda:b.lathe([(0,0),(.030,0),(.030,.006),(.020,.012),(.012,.016),(.010,.024),(.016,.030),(.0235,.042),(.0245,.052),(.0205,.066),(.011,.076),(.0065,.082),(.0075,.088),(.004,.096),(0,.098)],'brass',28))
def column(b,k,x,y,h,zs,fin=True,r=.023):
    """fluted iron column standing on the floor, h = height to the top of the capital; zs = heights of plain collars"""
    M=T(x,y,0);P=lambda me,m=T():b.put(me,rot=M@m)
    P(cbase(b,k))
    P(k.memo('cbr',lambda:b.lathe(ring_prof(.030,.0375,.083,.094,.003),'brass',32)))
    for i in range(4):P(k.bolt(.007),Rz(pi/4+i*pi/2)@T(.0595,0,.0195))
    cuts=sorted([z for z in zs])+[h-.075];z0=.122
    for z in cuts:
        z1=z-.033 if z!=cuts[-1] else z
        if z1-z0>.01:P(k.fluted(r,z1-z0),T(0,0,z0))
        if z!=cuts[-1]:
            P(k.memo('ccol',lambda:b.lathe([(0,-.034),(.0265,-.034),(.0295,-.029),(.0295,.029),(.0265,.034),(0,.034)],'green',32)),T(0,0,z))
            for e in(-.029,.029):P(k.memo('ccr',lambda:b.lathe(ring_prof(.027,.0318,-.003,.003,.001),'brass',32)),T(0,0,z+e))
            z0=z+.033
    P(k.memo('ccap',lambda:b.lathe([(0,0),(.0225,0),(.0265,.006),(.0235,.012),(.0245,.022),(.033,.046),(.041,.058),(.043,.066),(.043,.075),(0,.075)],'green',36)),T(0,0,h-.075))
    P(k.memo('ccapr',lambda:b.lathe(ring_prof(.022,.0285,-.004,.004,.0015),'brass',32)),T(0,0,h-.068))
    P(k.memo('ccapr2',lambda:b.lathe(ring_prof(.040,.0450,-.003,.003,.001),'brass',32)),T(0,0,h-.006))
    if fin:P(cfin(b,k),T(0,0,h))
def table(b,k,zc,zr,shafts,r0):
    """roller board frame: two bearing plates (normals along y) and two lancet guide plates (normals along x)"""
    P=lambda me,M:b.put(me,rot=M)
    t=.014;hh=.027;xl=XL_-.012
    for y,xe in((Y1,C1[0]-.020),(Y2,C3[0]-.016)):
        o=rrect(xl,zc-hh,xe,zc+hh,.006,3);hs=[[(x+.0126*cos(q*pi/6),zc+.0126*sin(q*pi/6)) for q in range(12)] for x in shafts]
        lo,hi=min(shafts),max(shafts)
        # lightening slots right of the last shaft
        xs=hi+.05
        while xs+.03<xe-.02 and not(XR_-.02<xs+.015<XR_+.02):
            hs.append([(x+xs+.012,yy+zc) for x,yy in quatrefoil(.0068,.0075,5)]);xs+=.045
        P(b.extrude(o,t,'green',hs,bevel=.0025),T(0,y,0)@XZ)
        for x in shafts:P(k.jewel(.0072 if r0>.0068 else .0067,.0124,.0165),T(x,y,zc)@AY)
        for s in(1,-1):
            P(b.tube([(xl+.008,y+s*.0072,zc+hh-.0055),(xe-.008,y+s*.0072,zc+hh-.0055)],.0018,'brass',6),T());P(b.tube([(xl+.008,y+s*.0072,zc-hh+.0055),(xe-.008,y+s*.0072,zc-hh+.0055)],.0018,'brass',6),T())
    zb=zr-.024;t2=.012
    for x,y0 in((XL_,C2[1]+.018),(XR_,Y2+.004)):
        ya,yb=-.655,-.285
        o=[(y0,zc-hh),(y0,zc+hh),(Y1-.004,zc+hh),(Y1-.004,zc-hh)]+[(yb,zc-hh)]+bez((yb,zc-hh-.012),(yb,zb),(yb-.02,zb),5)+bez((ya+.02,zb),(ya,zb),(ya,zc-hh-.012),5)+[(ya,zc-hh)]
        hs=[]
        for q in range(7):
            yr=-.62+.05*q;hs.append([(yr+.01147*cos(i*pi/4+pi/8),zr+.01147*sin(i*pi/4+pi/8)) for i in range(8)]);z0=zr+.0215;H_=(zc+hh-.013)-z0;hs.append(lancet(yr,z0,.034,H_,4))
        P(b.extrude(clean(o),t2,'green',hs,bevel=.0016),T(x,0,0)@YZ)
        for q in range(7):P(k.bush(.0062,.0105,.018,.0028,'brass'),T(x,-.62+.05*q,zr)@AX)
        for s in(1,-1):
            for yb_ in(Y1-.012,Y2+.012):P(k.screw(.0042),T(x+s*.006,yb_,zc)@(AX if s>0 else Ry(-pi/2)))
    # corner angles
    for x in(XL_,XR_):
        for y in(Y1,Y2):
            P(b.lathe([(0,-hh-.004),(.010,-hh-.004),(.0115,-hh),(.0115,hh),(.010,hh+.004),(.004,hh+.008),(0,hh+.009)],'brass',24),T(x,y,zc))
def rodscale(b,k,U_,zr):
    """enamel board under the left ends of seven rods: the ivory knob of a rod points at its value"""
    P=lambda me,M:b.put(me,rot=M);xv=lambda v:-4.25+.04*v-G['Lru']-.005
    def board():
        ps=[(b.extrude(rrect(-5.2270,-.6490,-4.9045,-.2910,.006,3),.0040,'brass',bevel=.0010,z0=-.0190),T()),(b.extrude(rrect(-5.2200,-.6420,-4.9260,-.2980,.004,3),.0014,'enamel',bevel=.0004,z0=-.0151),T())]
        for y in(-.6465,-.2935):ps.append((b.extrude(clean([(-4.9045,-.019),(-4.9045,.040)]+bez((-4.9250,.034),(-4.9500,-.006),(-5.17,-.0115),6)+[(-5.215,-.0115),(-5.215,-.019)]),.0060,'green',bevel=.0012),T(0,y,0)@XZ))
        z=-.01345;f=lambda x,h,y0,y1:[(x-h,y0,z),(x+h,y0,z),(x+h,y1,z),(x-h,y1,z)];q=[]
        for v in range(-3,2):
            q.append(f(xv(v),.0012 if v==0 else .0006,-.640,-.300))
            ps.append((label(b,('+' if v>0 else '')+str(v),.0180),T(xv(v)+.0130,-.5945,z)))
        for v in(-2.5,-1.5,-.5,.5):
            for j in range(7):q.append(f(xv(v),.0004,-.62+.05*j-.012,-.62+.05*j+.012))
        ps.append((quads(b,q,'black'),T()));return b.join(ps)
    P(k.memo('rodboard',board),T(0,0,zr));ps=[]
    for j,u in enumerate(U_):
        y=-.62+.05*j+.0185;ps.append((label(b,u['n'],.0170),T(-4.9445,y,-.01345)))
        x0=-4.9680;ps.append((quads(b,[[(x0-.007,y-.0055,-.01342),(x0+.007,y-.0055,-.01342),(x0+.007,y+.0055,-.01342),(x0-.007,y+.0055,-.01342)]],u['c'] if u['c']!='cream' else 'ivory'),T()))
    P(b.join(ps),T(0,0,zr))
def nameplate(b,k,x,y,z,w,h,t,size):
    P=lambda me,M:b.put(me,rot=M)
    P(b.join([(b.extrude(rrect(-w/2,-h/2,w/2,h/2,.004,3),.0022,'brass',bevel=.0006,z0=-.0002),T()),(b.extrude(rrect(-w/2+.0025,-h/2+.0025,w/2-.0025,h/2-.0025,.003,3),.0012,'enamel',bevel=.0003,z0=.0016),T()),(label(b,t,size),T(0,0,.0030))]+[(k.screw(.0020,.0012),T(q*(w/2-.0055),0,.0027)) for q in(1,-1)]),T(x,y,z)@XZ)
def frame(b,k):
    P=lambda me,M:b.put(me,rot=M)
    g,l=G['up'],G['lo'];zU,zL=g['zr']+g['h'],l['zr']+l['h']
    column(b,k,C1[0],C1[1],1.95,[zL,1.42,1.7275,zU],fin=False)
    column(b,k,C2[0],C2[1],1.95,[zL,zU]);column(b,k,C3[0],C3[1],1.95,[zL,zU])
    table(b,k,zU,g['zr'],[u['xp'] for u in UP],.007);table(b,k,zL,l['zr'],[u['xp'] for u in LO],.0065)
    rodscale(b,k,UP,g['zr']);rodscale(b,k,LO,l['zr'])
    nameplate(b,k,-4.827,Y2-.007,zU,.130,.026,'KEYS & VALUES',.0150);nameplate(b,k,-4.822,Y2-.007,zL,.142,.026,'QUERY & RESIDUAL',.0138)
    # bracket arm mast -> north-west corner of the upper table
    dx,dy=XL_-OX,Y1-OY;L=hypot(dx,dy);a=atan2(dy,dx)
    o=clean([(.055,1.895),(L-.004,zU+.024),(L-.004,zU-.024)]+bez((L*.75,zU-.022),(L*.34,zU-.035),(.058,1.70),9))
    tr=clean([(.085,1.862)]+[(L*.62,zU+.012)]+bez((L*.60,zU-.012),(L*.34,zU-.016),(.085,1.762),7))
    P(b.extrude(o,.016,'green',[tr],bevel=.003),MO@Rz(a)@XZ)
    P(b.tube([(x,-.0085,z) for x,z in [(L-.02,zU-.018)]+bez((L*.75,zU-.016),(L*.34,zU-.029),(.062,1.708),9)],.0028,'brass',6),MO@Rz(a));P(b.tube([(x,.0085,z) for x,z in [(L-.02,zU-.018)]+bez((L*.75,zU-.016),(L*.34,zU-.029),(.062,1.708),9)],.0028,'brass',6),MO@Rz(a))
    P(b.lathe([(.052,1.69),(.058,1.69),(.061,1.697),(.061,1.715),(.058,1.722),(.052,1.722)],'green',40),MO)
    # girder mast -> C1 (two flanges, webs, bosses for the comb rods)
    r0,r1=.054,1.045;zA,zB=1.95,2.05
    for z in(zA,zB-.010):
        o=rrect(r0,-.026,r1,.026,.004)[:0]+[(r0,-.026),(r1,-.026)]+arc(r1,0,.026,-pi/2,pi/2,10)[1:-1]+[(r1,.026),(r0,.026)]
        P(b.extrude(clean(o),.010,'green',[circ(.0135,24,.655,0),circ(.0135,24,.915,0)],bevel=.002,z0=z),MH)
    segs=[(.056,.639),(.671,.899),(.931,1.05)]
    for p,q in segs:
        hs=[];n=max(1,int((q-p)/.072));st=(q-p)/n
        for i in range(n):
            cx=p+st*(i+.5)
            if abs(cx-.24)<.03:continue
            hs.append(circ(.0252,20,cx,(zA+zB)/2))
        P(b.extrude([(p,zA+.009),(q,zA+.009),(q,zB-.009),(p,zB-.009)],.013,'green',hs,bevel=0),MH@XZ)
        rg=k.memo('girder ring',lambda:b.tube([(x,0,z) for x,z in circ(.0252,20)],.0022,'brass',6,closed=True))
        for h in hs:
            for y in(.0068,-.0068):P(rg,MH@T(sum(x for x,z in h)/len(h),y,(zA+zB)/2))
    for r in(.655,.915):
        P(b.lathe([(.0135,1.938),(.0215,1.938),(.0235,1.943),(.0235,2.057),(.0215,2.062),(.0135,2.062),(.0135,1.938)],'green',32),MH@T(r,0,0))
        P(b.lathe([(.0075,1.931),(.0185,1.931),(.0185,1.936),(.0135,1.938),(.0135,2.062),(.0185,2.064),(.0185,2.069),(.0075,2.069),(.0075,1.931)],'bronze',32),MH@T(r,0,0))
        P(k.oil(),MH@T(r,.0195,2.060))
    # finial over C1
    P(cfin(b,k),T(C1[0],C1[1],2.05))
    # guide bar for the feelers (cantilever from C1, hung from the girder)
    z0=1.7195;o=[(.622,-.0145),(1.02,-.0145),(1.02,.0145),(.622,.0145)]+arc(.622,0,.0145,pi/2,1.5*pi,8)[1:-1]
    hs=[circ(.0063,18,u['r'],0) for u in UP if u['i']>=0]+[circ(.0098,20,G['rP'],0),circ(.0105,20,.655,0),circ(.0105,20,.915,0),circ(.0052,14,.628,0)]
    P(b.extrude(clean(o),.0155,'brass',hs,bevel=.0016,z0=z0),MH)
    for u in UP:
        if u['i']>=0:P(k.jewel(.0034,.0062,.0155),MH@T(u['r'],0,z0+.00775))
    P(k.bush(.0062,.0097,.022,.003),MH@T(G['rP'],0,z0+.00775))
    for r in(.655,.915):P(k.bush(.0075,.0104,.024,.003),MH@T(r,0,z0+.00775))
    P(b.cyl(.0051,1.953-z0+.01,'steel',16,z0=z0-.01),MH@T(.628,0,0));P(b.extrude(circ(.0095,6),.007,'blued',bevel=.001,z0=z0-.0075),MH@T(.628,0,0));P(b.extrude(circ(.0095,6),.007,'blued',bevel=.001,z0=z0+.0156),MH@T(.628,0,0))
    P(b.extrude(clean([(.985,-.0145),(1.045,-.024),(1.045,.024),(.985,.0145)]),.030,'green',bevel=.002,z0=z0-.007),MH)
    # lower guide of the P slide
    P(b.extrude(clean([(.9425,-.0130),(1.045,-.020),(1.045,.020),(.9425,.0130)]+arc(.9425,0,.0130,pi/2,1.5*pi,9)[1:-1]),.016,'green',[circ(.0098,20,G['rP'],0)],bevel=.0015,z0=1.412),MH)
    P(k.bush(.0062,.0097,.026,.003),MH@T(G['rP'],0,1.42))
    # fulcrum pedestal of the walking beam
    zb=G['zb'];bp=G['bp']
    ck=clean([(bp-.085,2.05),(bp+.085,2.05),(bp+.085,2.062)]+bez((bp+.05,2.072),(bp+.021,2.14),(bp+.0195,zb-.012),8)+arc(bp,zb,.0245,-.6,pi+.6,14)+bez((bp-.0195,zb-.012),(bp-.021,2.14),(bp-.05,2.072),8)+[(bp-.085,2.062)])
    hl=clean(bez((bp-.034,2.085),(bp,2.078),(bp+.034,2.085),5)+bez((bp+.020,2.12),(bp+.0095,2.17),(bp+.007,zb-.038),6)+bez((bp-.007,zb-.038),(bp-.0095,2.17),(bp-.020,2.12),6))
    cm=b.extrude(ck,.011,'green',[circ(.0178,26,bp,zb),hl],bevel=.002)
    for s in(1,-1):
        P(cm,MH@T(0,s*.0315,0)@XZ);P(k.bush(.0135,.0177,.014,.0045),MH@T(bp,s*.0315,zb)@XZ);P(k.oil(),MH@T(bp,s*.0315,zb+.023))
        P(b.box(.17,.030,.011,'green',.003),MH@T(bp,s*.0395,2.0555))
        for x in(-.07,.07):P(k.bolt(.0065),MH@T(bp+x,s*.0445,2.061))
    P(b.box(.17,.104,.010,'green',.003),MH@T(bp,0,2.0465))
    for x in(.0271,-.0271):P(k.rod(.0045,.053,'brass'),MH@T(bp+x,-.0265,2.12)@AY)
# ================================================================================================ comb, feelers, roller board
def scale_card(b,ps,names,zv,yf,zlab,zbar,dxl,right):
    """graduation of a feeler scale on an enamel card whose face is the plane y=yf+: names [(text,x,colour)], zv(v) height of value v"""
    bl=[];y=yf
    for n,x,c in names:
        for i in range(-6,7):
            z=zv(i*.2);M_=i%5==0;h=.00045 if M_ else .00025
            bl.append(mark(x-.0158,x-(.0095 if M_ else .0112),z-h,z+h,y))
        bl.append(mark(x+.0095,x+.0138,zv(0)-.0003,zv(0)+.0003,y))
        ps.append((label(b,n,.0115),T(x+dxl,y,zlab)@XZ))
        if c!='cream':ps.append((quads(b,[mark(x-.0115,x+.0115,zbar-.0014,zbar+.0014,y)],c),T()))
        else:bl+=[mark(x-.0115,x+.0115,zbar-.0014,zbar-.0010,y),mark(x-.0115,x+.0115,zbar+.0010,zbar+.0014,y)]
    for v,t in((-1,'-1'),(0,'0'),(1,'+1')):ps.append((label(b,t,.0085),T(right,y,zv(v))@XZ))
    ps.append((quads(b,bl,'black'),T()))
def comb(b,k):
    ps=[];xs=[u['r']-.785 for u in UP if u['i']>=0];xr=(-.13,.13)
    o=rrect(-.1425,-.0155,.1425,.0155,.0105,5)
    for z,h,rh in((.1195,.0105,.0051),(.288,.010,.0038)):
        ps.append((b.extrude(o,h,'brass',[[(x+rh*cos(q*pi/6),rh*sin(q*pi/6)) for q in range(12)] for x in xs]+[circ(.0071,18,x,0) for x in xr],bevel=.0012,z0=z),T()))
    for x in xr:
        ps.append((b.cyl(.0073,.7625,'steel',20,z0=.1205),T(x,0,0)))
        ps.append((b.lathe([(.0072,.130),(.0125,.130),(.0125,.137),(.0105,.142),(.0098,.209),(.0105,.276),(.0125,.281),(.0125,.288),(.0072,.288)],'brass',20),T(x,0,0)))
        ps.append((b.lathe(ring_prof(.0095,.0122,.206,.212,.0012),'gilt',20),T(x,0,0)))
        ps.append((b.lathe([(0,.1182),(.0082,.1182),(.0092,.1195),(0,.1195)],'blued',16),T(x,0,0)))
        ps.append((b.extrude(circ(.0125,6),.008,'blued',bevel=.0012,z0=0),T(x,0,.298)))
    # crosshead
    z=.85;o=clean([(-.152,z-.012),(-.152,z+.012)]+bez((-.10,z+.013),(-.05,z+.028),(-.016,z+.026),6)+arc(0,z,.0175,2.2,.94,0+6)+bez((.016,z+.026),(.05,z+.028),(.10,z+.013),6)+[(.152,z+.012),(.152,z-.012)]+bez((.10,z-.012),(.06,z-.014),(0,z-.0185),5)+bez((0,z-.0185),(-.06,z-.014),(-.10,z-.012),5))
    ps.append((b.extrude(o,.020,'green',[circ(.0052,14,0,z),circ(.0125,20,.062,z+.001),circ(.0125,20,-.062,z+.001)],bevel=.002),XZ))
    for s in(1,-1):
        for x in(.062,-.062):ps.append((b.tube([(x+.0125*cos(q*pi/9),s*.0102,z+.001+.0125*sin(q*pi/9)) for q in range(18)],.0016,'brass',6,closed=True),T()))
    for x in xr:
        ps.append((b.lathe([(.0072,z-.020),(.0135,z-.020),(.0155,z-.015),(.0155,z+.015),(.0135,z+.020),(.0072,z+.020)],'brass',26),T(x,0,0)));ps.append((b.extrude(circ(.0125,6),.008,'blued',bevel=.0012,z0=z+.020),T(x,0,0)));ps.append((b.lathe([(.0073,z+.028),(.0073,z+.033),(.004,z+.038),(0,z+.039)],'steel',18),T(x,0,0)))
    # enamel name strip on the front of the lower plate
    en=b.box(.212,.0016,.0165,'enamel',.0004);ps.append((en,T(0,-.0164,.1260)));ps.append((b.box(.218,.0012,.0195,'brass',.0004),T(0,-.0157,.1260)))
    for u in UP:
        if u['i']>=0:ps.append((label(b,u['n'],.0150),T(u['r']-.785,-.01745,.1260)@XZ))
    # enamel scale card behind the feelers: the collar of a stopped feeler points at the value it has read
    ps.append((b.extrude(rrect(-.1245,.1195,.1245,.298,.004,3),.0018,'brass',bevel=.0005),T(0,.0164,0)@XZ))
    ps.append((b.extrude(rrect(-.1145,.1325,.1145,.2855,.004,3),.0014,'enamel',bevel=.0004),T(0,.0148,0)@XZ))
    for x in(-.117,0,.117):
        for z in(.1247,.293):ps.append((k.screw(.0036,.0018),T(x,.0173,z)@AY))
    scale_card(b,ps,[(u['n'],u['r']-.785,u['c']) for u in UP if u['i']>=0],lambda v:.130+G['CUT']*(v+3.2),.01385,.2760,.2645,.0142,.1085)
    ps+=[(label(b,t,h),T(0,.01745,z)@Rx(-pi/2)@Rz(pi)) for t,h,z in(('KEYS',.030,.2420),('AND',.0130,.2105),('VALUES',.030,.1775))]
    b.node('A.comb',b.join(ps))
def pinroll(b,k,r,w,y0,yc,pr,ang=0):
    """pin along -y from y0 with a roller of radius r, width w centred at -yc"""
    M=Rz(ang)@Rx(pi/2)
    return [(b.lathe([(0,y0),(pr,y0),(pr,yc+w/2+.0012),(0,yc+w/2+.0012)],'steel',12),M),(k.memo(('rl',r,w,pr),lambda:k.tube(r,pr*1.02,w,'brass',16,bev=.0004)),M@T(0,0,yc)),(k.memo(('rh',pr),lambda:b.lathe([(0,0),(pr*1.5,0),(pr*1.5,.0009),(pr,.0014),(0,.0014)],'blued',12)),M@T(0,0,yc+w/2+.0004))]
YU,TU,RU=G['up']['yo'],.0036,.0038      # upper input arm plane offset, thickness, pin roller
YP=G['up']['yoP']
YL_,TL,RL=G['lo']['yo'],.0030,.0034     # lower
YA,TA,RA=G['ya'],.0060,.0050            # output arm plane offset, thickness, roller
def feelers(b,k):
    Lp,g=G['Lp'],G['up'];h0=g['hc'];h1=h0+g['col']
    # six equal upper feelers: steel body ...
    ps=[(b.lathe([(0,0),(.0020,.0004),(.0033,.0014),(.0040,.0034),(.0042,.0060),(.0032,.0063),(.0032,Lp+.010),(0,Lp+.010)],'steel',14),T())]
    ps.append((b.lathe(ring_prof(.0031,.0074,.4600,.4670,.0008),'brass',16),T()))   # floor stop (value -3)
    ps.append((b.lathe([(.0031,Lp-.0085),(.0040,Lp-.0085),(.0045,Lp-.0065),(.0045,Lp+.0065),(.0040,Lp+.0085),(.0031,Lp+.0085)],'brass',14),T()))
    ps.append((b.lathe([(0,Lp+.0085),(.0030,Lp+.0085),(.0030,Lp+.0100),(.0052,Lp+.0115),(.0056,Lp+.0145),(.0048,Lp+.0180),(.0022,Lp+.0205),(0,Lp+.0208)],'ivory',14),T()))
    ps+=[(m,T(0,0,Lp)@M) for m,M in pinroll(b,k,RU,TU+.0006,.0020,YU,.0020)]
    body=b.join(ps)
    # ... and collars in the channel colour
    def colours(c):return b.join([(b.lathe([(.0040,.0062),(.0044,.0066),(.0044,.0182),(.0032,.0196)],c,14),T()),(b.lathe([(.0031,h0),(.0075,h0),(.0075,h0+.0016),(.0090,h0+.0024),(.0090,h1-.0024),(.0075,h1-.0016),(.0075,h1),(.0031,h1)],c,18),T())])
    for u in UP:
        if u['i']>=0:
            b.node('A.fu.%d'%u['k'],body);b.node('A.fc.%d'%u['k'],k.memo(('fc',u['c']),lambda:colours(u['c'])));continue
        ps=[];LP=G['LP'];rr=G['wave']['rr']
        ps.append((b.lathe([(0,.0235),(.0060,.0235),(.0060,LP+.012),(0,LP+.012)],'steel',18),T()))
        cl=[(-.0130,-.0080),(-.0098,-.0080),(-.0098,.0150),(.0098,.0150),(.0098,-.0080),(.0130,-.0080),(.0130,.0180)]+bez((.0130,.024),(.0095,.0285),(.006,.0300),4)+bez((-.006,.0300),(-.0095,.0285),(-.0130,.024),4)
        ps.append((b.extrude(clean(cl),.014,'brass',bevel=.0012),XZ));ps.append((b.cyl(.0036,.031,'steel',12),AX))
        for s in(1,-1):ps.append((k.screw(.0058,.0022),T(s*.0130,0,0)@(AX if s>0 else Ry(-pi/2))))
        z=G['zPc'];ps.append((b.lathe(ring_prof(.0059,.0112,z-.010,z,.001),'brass',20),T()))
        ps.append((b.lathe(ring_prof(.0059,.0105,.40,.424,.0015),u['c'],20),T()))
        ps.append((b.lathe([(.0058,LP-.011),(.0072,LP-.011),(.0078,LP-.008),(.0078,LP+.008),(.0072,LP+.011),(.0058,LP+.011)],'brass',16),T()))
        ps.append((b.lathe([(0,LP+.012),(.0035,LP+.012),(.0035,LP+.014),(.0066,LP+.016),(.0070,LP+.020),(.0060,LP+.0245),(.0028,LP+.0275),(0,LP+.028)],'ivory',16),T()))
        ps+=[(m,Rz(-HA)@T(0,0,LP)@M) for m,M in pinroll(b,k,RU,TU+.0006,.0060,YP,.0024)]
        b.node('A.fu.%d'%u['k'],b.join(ps))
        w=.0176;rl=b.lathe([(.0038,-w/2),(rr*.7,-w/2),(rr*.74,-w/2+.001),(rr-.001,-w/2+.001),(rr,-w/2+.002),(rr,w/2-.002),(rr-.001,w/2-.001),(rr*.74,w/2-.001),(rr*.7,w/2),(.0038,w/2),(.0038,-w/2)],'steel',28)
        b.node('A.wroll',b.join([(rl,AX)]+[(b.cyl(.0011,w-.0006,'dark',6),Rx(i*pi/3)@T(0,rr*.60,0)@AX) for i in range(6)]))
    Lq,l=G['Lq'],G['lo'];z1=-l['hL'];z0=z1-l['col']
    ps=[(b.lathe([(0,0),(.0020,-.0004),(.0032,-.0014),(.0038,-.0034),(.0040,-.006),(.0040,-.0130),(.0030,-.0165),(.0030,-.482),(.0018,-.4845),(0,-.4845)],'steel',14),T())]
    ps.append((b.lathe([(.0029,-Lq-.0075),(.0034,-Lq-.0075),(.0038,-Lq-.0055),(.0038,-Lq+.0055),(.0034,-Lq+.0075),(.0029,-Lq+.0075)],'brass',14),T()))
    ps+=[(m,T(0,0,-Lq)@M) for m,M in pinroll(b,k,RL,TL+.0006,.0018,YL_,.0018)]
    body=b.join(ps)
    def colours(c):return b.join([(b.lathe([(.0030,-.0246),(.0044,-.0240),(.0044,-.0168),(.0030,-.0162)],c,14),T()),(b.lathe([(.0029,z0),(.0070,z0),(.0070,z0+.0016),(.0084,z0+.0024),(.0084,z1-.0024),(.0070,z1-.0016),(.0070,z1),(.0029,z1)],c,18),T())])
    for u in LO:b.node('A.fl.%d'%u['k'],body);b.node('A.fd.%d'%u['k'],k.memo(('fd',u['c']),lambda:colours(u['c'])))
def rollers(b,k):
    """bell cranks: rocking shaft in two jewelled plates, input arm (forked, under the feeler pin) and output arm (forked, over the rod pin). Equal parts are shared nodes."""
    def arm_in(d,t,rr,tm,hub,sh):
        c=sqrt(1+tm*tm);return b.join([(b.extrude(fork(0,hub,.0040,d-.0030,d*c+rr+.0022,rr+.00015,.0029),t,'blued',bevel=.0006),XZ),(k.tube(hub-.0012,sh*.99,.0135,'brass',20),T(0,-.0022,0)@AY)])
    def arm_out(h,tm,hubo,sh):
        c=sqrt(1+tm*tm);return b.join([(b.extrude(fork(0,hubo,.0058,h-.0040,h*c+RA+.0035,RA+.0002,.0042),TA,'blued',bevel=.0010),XZ@Rz(-pi/2)),(k.tube(hubo-.0015,sh*.99,.018,'brass',20),AY)])
    def collars(sh):return b.join([(k.tube(sh+.0032,sh*.99,.0055,'brass',16),T(0,yy,0)@AY) for yy in(Y1+.0125,Y1-.0125,Y2+.0125,Y2-.0135)])
    def shaft(u,yi,sh):
        y0=Y2-.018;return b.join([(b.lathe([(0,-.004),(sh*.7,-.003),(sh*.95,0),(sh,.0005),(sh,yi+.0070-y0),(sh*.9,yi+.0075-y0),(0,yi+.0075-y0)],'steel',16),T(0,y0,0)@AY),(b.lathe([(sh*.99,-.018),(sh+.0026,-.018),(sh+.0036,-.0165),(sh+.0036,.0165),(sh+.0026,.018),(sh*.99,.018)],u['c'],16),T(0,-.2785,0)@AY)])
    g,l=G['up'],G['lo'];tu=G['CUT']*2.3/g['d'];tl=G['CUT']*1.3/l['d']
    for U_,n,d,h,t,rr,tm,hub,sh,hubo,j0 in((UP,'A.bu.',g['d'],g['h'],TU,RU,tu,.0118,.0070,.0135,0),(LO,'A.bl.',l['d'],l['h'],TL,RL,tl,.0110,.0065,.0130,7)):
        ai,ao,co=arm_in(d,t,rr,tm,hub,sh),arm_out(h,tm,hubo,sh),collars(sh)
        for u in U_:
            j=j0+u['k'];b.node(n+'%d'%u['k'],ai);b.node('A.bo.%d'%j,ao);b.node('A.bk.%d'%j,co);b.node('A.bs.%d'%j,shaft(u,u['yi'],sh))
    # rods: guided bars with a pin block; the bar's origin is its butt end
    blk=b.join([(b.lathe([(.0059,-.0125),(.0092,-.0125),(.0105,-.0105),(.0105,.0105),(.0092,.0125),(.0059,.0125)],'brass',20),AX)]+[(m,Rz(pi)@M) for m,M in pinroll(b,k,RA,TA+.0008,.0050,YA,.0027)]+[(k.screw(.0030,.0020),T(0,0,.0100))])
    for U_,n,L,j0 in((UP,'A.ru.',G['Lru'],0),(LO,'A.rl.',G['Lrl'],7)):
        bar=b.join([(b.lathe([(0,-L),(.0030,-L),(.0060,-L+.004),(.0060,0),(0,0)],'steel',16),AX)])
        for u in U_:
            j=j0+u['k'];b.node(n+'%d'%u['k'],blk);b.node('A.rb.%d'%j,bar)
            b.node('A.rc.%d'%j,k.memo(('rc',u['c']),lambda:b.join([(b.lathe(ring_prof(.0059,.0100,-.011,.011,.0014),u['c'],18),T(.0245,0,0)@AX)])))
            b.node('A.re.%d'%j,k.memo(('re',u['c']),lambda:b.join([(b.lathe(ring_prof(.0059,.0088,-.0075,.0075,.0012),u['c'],16),T(-.030,0,0)@AX),(b.lathe([(0,-.0125),(.0050,-.0125),(.0072,-.0100),(.0072,.0018),(.0058,.0040),(.0040,.0040)],u['c'],16),T(-L,0,0)@AX),(b.lathe([(.0071,-.0058),(.00735,-.0055),(.00735,-.0045),(.0071,-.0042)],'black',16),T(-L,0,0)@AX)])))
# ================================================================================================ riser
def riser(b,k):
    P=lambda me,M:b.put(me,rot=M)
    l=G['lo'];cg=l['cage'];xs=[u['r']-.785 for u in LO];gx=(.665-.785,.897-.785);ps=[]
    o=rrect(-.142,-.0145,.134,.0470,.010,5)
    for z in(0,-cg-.010):ps.append((b.extrude(o,.010,'brass',[circ(.0040,16,x,0) for x in xs]+[circ(.0130,22,x,.03) for x in gx],bevel=.0014,z0=z),T()))
    for x in gx:
        for z in(.005,-cg-.005):ps.append((k.bush(.0088,.0129,.022,.0035),T(x,.03,z)))
    for x in(-.1365,.1285):ps.append((b.extrude(rrect(-.0125,-cg+.0,.0125,0,.001),.008,'brass',[lancet(0,-cg+.022,.015,.045),lancet(0,-cg+.092,.015,.045)],bevel=.0008),T(x,0,0)@YZ))
    for x in(-.1365,.1285):
        for y in(-.007,.007):ps.append((k.screw(.0032,.0022),T(x,y,.010)));ps.append((k.screw(.0032,.0022),T(x,y,-cg-.010)@Rx(pi)))
    # enamel scale card behind the collars
    ps.append((b.extrude(rrect(-.1325,-.166,.1245,.001,.002,2),.0016,'brass',bevel=.0004),T(0,.0120,0)@XZ))
    ps.append((b.extrude(rrect(-.1120,-.158,.1200,-.006,.004,3),.0012,'enamel',bevel=.0003),T(0,.0106,0)@XZ))
    scale_card(b,ps,[(u['n'],u['r']-.785,u['c']) for u in LO],lambda v:G['CUT']*(v-3),.0097,-.1475,-.1365,.0118,.1130)
    ps+=[(label(b,t,h),T(0,.01295,z)@Rx(-pi/2)@Rz(pi)) for t,h,z in(('QUERY',.0245,-.0500),('AND',.0115,-.0790),('RESIDUAL',.0245,-.1090))]
    # lift stem with cross pin (pin along world x)
    i=G['ri'];zr=.4325-(G['zBot']+G['CUT']*-1.6-l['hL'])   # pin height relative to zu
    ps.append((b.lathe([(0,zr-.014),(.0075,zr-.014),(.0085,zr-.010),(.0085,zr+.014),(.0065,zr+.022),(.0065,-cg-.030),(.011,-cg-.018),(.016,-cg-.0098),(0,-cg-.0098)],'steel',24),T(0,.03,0)))
    ps+=[(m,T(0,.03,zr)@Rz(-HA)@Rz(pi/2)@M) for m,M in pinroll(b,k,.0062,.0078,.007,.0140,.0032)]
    b.node('A.riser',b.join(ps))
    # fixed stand : base casting, two ground guide rods, jewelled feeler guide on top
    bx=b.extrude(rrect(.615,-.012,.947,.072,.030,6),.030,'green',bevel=.006,z0=0);P(bx,MH)
    P(b.extrude(rrect(.632,.004,.930,.056,.022,6),.012,'green',bevel=.004,z0=.029),MH)
    for r in(.665,.897):
        P(b.lathe([(.0086,.036),(.030,.036),(.030,.042),(.020,.052),(.0165,.07),(.0165,.10),(.0140,.106),(.0086,.106)],'brass',32),MH@T(r,.03,0))
        P(b.cyl(.0086,1.062,'steel',24,z0=.02),MH@T(r,.03,0))
        P(b.lathe([(0,0),(.0102,0),(.0102,.0034),(.0075,.0062),(0,.0078)],'blued',20),MH@T(r,.03,1.0818))
        P(b.lathe([(.0086,1.056),(.0150,1.056),(.0150,1.064),(.0120,1.0715),(.0086,1.0715)],'brass',26),MH@T(r,.03,0))
    for x,y in((.627,.0),(.627,.06),(.935,.0),(.935,.06)):P(k.bolt(.007),MH@T(x,y,.030))
    z0=1.0715;o=rrect(.650,-.0125,.912,.0445,.009,5)
    P(b.extrude(o,.0120,'brass',[circ(.0060,18,u['r'],0) for u in LO]+[circ(.0086,20,r,.03) for r in(.665,.897)]+[rrect(.69,.018,.872,.040,.006,4)],bevel=.0014,z0=z0),MH)
    for u in LO:P(k.jewel(.0032,.0059,.0140),MH@T(u['r'],0,z0+.0060))
    # mid brace between the guide rods
    P(b.extrude(rrect(.648,.015,.914,.045,.014,5),.012,'green',[circ(.0086,20,.665,.03),circ(.0086,20,.897,.03),rrect(.69,.022,.755,.038,.006,4),rrect(.807,.022,.872,.038,.006,4)],bevel=.002,z0=.330),MH)
    for r in(.665,.897):P(b.lathe(ring_prof(.0086,.0160,.324,.348,.002),'brass',26),MH@T(r,.03,0))
    # rocker shaft with the two arms
    h1,L2=i['h1'],i['L2'];tm=.0575/L2;c=sqrt(1+tm*tm);ps=[];xa,xb=i['x']+.0218,i['xl']+.0140
    x0,x1=i['x']-.030,i['xl']+.034
    ps.append((b.cyl(.0100,x1-x0,'steel',22,z0=0),T(x0,0,0)@AX))
    fk=b.extrude(fork(0,.0195,.0080,h1-.004,h1*c+.0095,.0064,.0050),.0085,'blued',bevel=.0014);ps.append((fk,T(xa,0,0)@YZ@Rz(pi/2)))
    fl=b.extrude(fork(0,.0200,.0085,L2-.005,L2*c+.0105,.0065,.0052),.0080,'blued',[rrect(.034,-.0035,.135,.0035,.0034,4)],bevel=.0014);ps.append((fl,T(xb,0,0)@YZ))
    for x in(xa,xb):ps.append((k.tube(.0172,.0099,.026,'brass',28),T(x,0,0)@AX))
    for x in(x0+.006,x1-.006):ps.append((k.tube(.0145,.0099,.008,'brass',24),T(x,0,0)@AX))
    ps+=[(b.lathe([(0,0),(.009,0),(.007,.003),(0,.004)],'steel',18),T(x1,0,0)@AX),(b.lathe([(0,0),(.009,0),(.007,.003),(0,.004)],'steel',18),T(x0,0,0)@Ry(-pi/2))]
    b.node('A.rlev',b.join(ps))
    yr=i['yl']-L2;zs=i['z']-h1
    for x in(i['x']+.062,i['xl']-.042):floorbearing(b,k,x,yr,zs,.0100,AX,0)
    # push rod from F (guided in two bushes), with cross pin block
    ps=[];yb=i['y0']-(yr+.02)
    ps.append((b.lathe([(0,-.170),(.006,-.170),(.0100,-.164),(.0100,yb-.0012),(.0090,yb),(0,yb)],'steel',22),AY))
    ps.append((b.lathe([(.0099,-.0155),(.0150,-.0155),(.0165,-.0130),(.0165,.0130),(.0150,.0155),(.0099,.0155)],'brass',24),AY))
    ps+=[(m,Rz(pi/2)@M) for m,M in pinroll(b,k,.0060,.0088,.009,.0218,.0032)]
    ps.append((k.screw(.0035,.0025),T(0,0,.0162)))
    ps.append((b.lathe(ring_prof(.0099,.0185,-.0215,-.0165,.0012),'brass',28),AY))
    b.node('A.rrod',b.join(ps))
    rodpost(b,k,i['x'],-.425,i['z'],.0103)
def floorbearing(b,k,x,y,z,r,ax,z0=0,w=.030):
    """A-frame plummer block; shaft axis along x (ax=AX) or y"""
    R=T(x,y,0)@(T() if ax is AX else Rz(pi/2))
    def cast():
     o=clean([(-.060,z0),(.060,z0),(.060,z0+.014)]+bez((.040,z0+.022),(.020,z0+(z-z0)*.35),(.0175,z-.022),8)+arc(0,z,r+.0165,-.75,pi+.75,14)+bez((-.0175,z-.022),(-.020,z0+(z-z0)*.35),(-.040,z0+.022),8)+[(-.060,z0+.014)])
     hl=clean([(-.020,z0+.045),(.020,z0+.045)]+bez((.0135,z0+(z-z0)*.3),(.0085,z0+(z-z0)*.6),(.0065,z-.055),6)+bez((-.0065,z-.055),(-.0085,z0+(z-z0)*.6),(-.0135,z0+(z-z0)*.3),6))
     return b.extrude(o,.016,'green',[circ(r+.0062,24,0,z),hl],bevel=.0025)
    b.put(k.memo(('plummer',round(z,5),round(z0,5),r),cast),rot=R@YZ)
    b.put(b.box(.034,.124,.012,'green',.003),rot=R@T(0,0,z0+.006))
    b.put(k.bush(r+.0003,r+.0061,.022,.0032),rot=R@T(0,0,z)@AX)
    b.put(k.oil(),rot=R@T(0,0,z+r+.0150))
    for s in(1,-1):b.put(k.bolt(.0060),rot=R@T(0,s*.050,z0+.012))
def rodpost(b,k,x,y,z,r,z0=0,dx=0):
    """turned post with an eye for a rod along y"""
    P=lambda me,M=T():b.put(me,rot=T(x,y,0)@M)
    P(b.lathe([(0,z0),(.036,z0),(.036,z0+.010),(.030,z0+.015),(.020,z0+.022),(.0135,z0+.040),(.0105,z0+.10),(.0095,z-.06),(.0120,z-.040),(.0095,z-.034),(.0095,z-.020),(0,z-.020)],'green',28))
    P(b.lathe(ring_prof(.009,.0145,z-.044,z-.038,.002),'brass',24))
    P(b.lathe([(r+.0052,-.012),(r+.0125,-.012),(r+.0145,-.009),(r+.0145,.009),(r+.0125,.012),(r+.0052,.012),(r+.0052,-.012)],'green',30),T(0,0,z)@AY)
    P(k.bush(r,r+.0051,.030,.003),T(0,0,z)@AY)
    for s in(1,-1):P(k.bolt(.0045),T(s*.024,0,z0+.0135)@Rz(.4))
# ================================================================================================ seating pusher
def pusher(b,k):
    P=lambda me,M:b.put(me,rot=M)
    g=G['pu'];h1,L2=g['h1'],g['L2'];tm=.02/h1;c=sqrt(1+tm*tm);ps=[];xa=g['x']+.0218;xb=OX+g['xm']+.0130
    x0,x1=xb-.012,g['x']+.034
    ps.append((b.cyl(.0090,x1-x0,'steel',22,z0=0),T(x0,0,0)@AX))
    ps.append((b.extrude(fork(0,.0185,.0078,h1-.004,h1*c+.0095,.0064,.0050),.0085,'blued',bevel=.0014),T(xa,0,0)@YZ@Rz(pi/2)))
    ps.append((b.extrude(fork(0,.0165,.0065,L2-.004,L2*c+.0080,.0052,.0044),.0060,'blued',bevel=.0012),T(xb,0,0)@YZ))
    for x,w in((xa,.026),(xb,.014)):ps.append((k.tube(.0155,.0089,w,'brass',28),T(x,0,0)@AX))
    ps.append((k.tube(.0135,.0089,.007,'brass',24),T(OX+.262,0,0)@AX))
    b.node('A.plev',b.join(ps))
    ys,zs=OY-L2,g['z']-h1
    for xr in(.238,.075):floorbearing(b,k,OX+xr,ys,zs,.0090,AX,.112)
    # rod from F
    ps=[];yb=.40-(ys+.02)
    ps.append((b.lathe([(0,-.165),(.006,-.165),(.0100,-.159),(.0100,yb-.0012),(.0090,yb),(0,yb)],'steel',22),AY))
    ps.append((b.lathe([(.0099,-.0155),(.0150,-.0155),(.0165,-.0130),(.0165,.0130),(.0150,.0155),(.0099,.0155)],'brass',24),AY))
    ps+=[(m,Rz(pi/2)@M) for m,M in pinroll(b,k,.0060,.0088,.009,.0218,.0032)]
    ps.append((k.screw(.0035,.0025),T(0,0,.0162)))
    ps.append((b.lathe(ring_prof(.0099,.0185,-.0215,-.0165,.0012),'brass',28),AY))
    b.node('A.prod',b.join(ps))
    rodpost(b,k,g['x'],-.031,g['z'],.0103,z0=.028)
    # twin rear guide for both rods
    x0,x1=g['x'],G['ri']['x'];xm=(x0+x1)/2;y=.325;z=g['z']
    P(b.lathe([(0,0),(.042,0),(.042,.010),(.036,.016),(.024,.026),(.016,.05),(.0125,.14),(.0115,z-.09),(.016,z-.06),(.0135,z-.05),(0,z-.05)],'green',28),T(xm,y,0))
    P(b.lathe(ring_prof(.012,.0185,z-.066,z-.058,.0025),'brass',24),T(xm,y,0))
    o=clean(bez((x0-.026,z),(x0-.026,z-.03),(xm-.02,z-.056),8)+bez((xm+.02,z-.056),(x1+.026,z-.03),(x1+.026,z),8)+arc(x1,z,.026,0,pi/2,6)+bez((x1,z+.026),(x1-.03,z+.020),(xm,z-.012),6)+bez((xm,z-.012),(x0+.03,z+.020),(x0,z+.026),6)+arc(x0,z,.026,pi/2,pi,6))
    P(b.extrude(o,.016,'green',[circ(.0155,22,x0,z),circ(.0155,22,x1,z)],bevel=.0025),T(0,y,0)@XZ)
    for x in(x0,x1):P(k.bush(.0103,.0154,.030,.0035),T(x,y,z)@AY);P(k.oil(),T(x,y,z+.0245))
    for s in(1,-1):P(k.bolt(.0052),T(xm+s*.030,y,.014))
    # plug with the two rod guides in the foot of the mast
    P(b.extrude(circ(.0359,36),.014,'bronze',[circ(.0053,14,g['xm'],0),circ(.0115,18,-.0111,.0046)],bevel=.001,z0=.6605),MO)
    P(b.extrude(circ(.0359,36),.012,'bronze',[circ(.0053,14,g['xm'],0),circ(.0115,18,-.0111,.0046)],bevel=.001,z0=1.30),MO)
    # vertical rod inside the mast
    zt=g['K'][1];zbm=zs;ps=[]
    ps.append((b.lathe([(0,zbm-.022),(.0035,zbm-.022),(.0050,zbm-.019),(.0050,zt+.020),(.0035,zt+.023),(0,zt+.023)],'steel',18),T()))
    ps.append((b.lathe([(.0049,zbm-.011),(.0070,zbm-.011),(.0075,zbm-.009),(.0075,zbm+.009),(.0070,zbm+.011),(.0049,zbm+.011)],'brass',22),T()))
    ps+=[(m,T(0,0,zbm)@Rz(pi/2)@M) for m,M in pinroll(b,k,.0050,.0066,.006,.0130,.0027)]
    ps.append((b.cyl(.0026,.0235,'steel',14),T(0,0,zt)@XZ))
    for s in(1,-1):ps.append((k.tube(.0042,.0026,.0040,'brass',18,bev=.0004),T(0,s*.0082,zt)@XZ))
    b.node('A.pmrod',b.join(ps))
    # top bell crank (two plates)
    ki,ko=g['ki'],g['ko'];c=sqrt(1+(.02/ki)**2)
    f1=fork(0,.0130,.0048,ki-.0035,ki*c+.0062,.0044,.0034)
    pl=b.extrude(f1,.0040,'blued',[circ(.0052,16)],bevel=.0008);up=b.bar([(0,0),(0,ko)],.0135,.0040,'blued',hole=.0031)
    ps=[]
    for s in(1,-1):ps+=[(pl,T(0,0,s*.0085)@Rz(pi)),(up,T(0,0,s*.0085))]
    ps+=[(k.tube(.0088,.0051,.0128,'brass',22),T()),(b.cyl(.0051,.052,'steel',18),T()),(b.cyl(.0027,.0250,'steel',12),T(0,ko,0))]+[(k.screw(.0050,.0020),T(0,ko,s*.0123)@(T() if s>0 else Rx(pi))) for s in(1,-1)]
    b.node('A.pcrank',b.join(ps))
    L=g['F'][0]-g['K'][0];o=clean(arc(0,0,.0085,.6,2*pi-.6,12)+[(.03,-.0036),(L-.03,-.0036)]+arc(L,0,.0085,-pi+.6,pi-.6,12)+[(L-.03,.0036),(.03,.0036)])
    b.node('A.plink',b.join([(b.extrude(o,.0062,'steel',[circ(.0031,14),circ(.0031,14,L,0)],bevel=.001),T()),(b.lathe(ring_prof(.0046,.0062,-.02,.02,.001),'brass',18),T(L/2,0,0)@AX)]))
    # drive lever (two plates) + sprung finger
    R=g['R'];fa=g['fa'];no=g['nose'];px,py=.066*cos(no)+.0118*sin(no),.066*sin(no)-.0118*cos(no)
    o=clean(arc(px,py,.0058,-pi/2,pi/2,7)+bez((px-.012,py+.0062),(.012,.0085),(.0072,.024),6)+arc(0,fa,.0070,0,pi,8)+bez((-.0072,.026),(-.0090,.018),(-.0125,.0090),4)+arc(0,0,.0154,2.517,2*pi-.85,10)+bez((.020,-.0075),(.034,-.0060),(px-.004,py-.0058),4))
    pl=b.extrude(o,.0040,'blued',[circ(.0063,18),circ(.0027,12,0,fa),circ(.0026,12,px,py),circ(.0034,12,0,.026),circ(.0030,12,.034,0)],bevel=.0008)
    ps=[(pl,T(0,0,s*.0086)) for s in(1,-1)]
    ps+=[(b.cyl(.0027,.0250,'steel',12),T(0,fa,0)),(b.cyl(.0027,.0225,'steel',12),T(px,py,0))]+[(k.screw(.0050,.0020),T(0,fa,s*.0123)@(T() if s>0 else Rx(pi))) for s in(1,-1)]
    # (the torsion spring round the pivot is a cord: its free end follows the finger)
    b.node('A.pdrv',b.join(ps))
    lo=[(.0090,-.0091),(.05,-.0091),(.088,-.0091)]+smooth([(.088,-.0091),(.13,.0030),(.20,.0305),(.262,.0545),(.303,.0630),(.3290,.0560),(.3435,.0360),(.3500,.0105)],5)[1:]
    hi=[(.0090,.0091),(.05,.0103),(.085,.0135)]+smooth([(.085,.0135),(.13,.0268),(.20,.0545),(.262,.0770),(.309,.0855),(.3470,.0750),(.3630,.0460),(.3640,.0105)],5)[1:]
    hl=smooth([(.112,.0075),(.16,.0270),(.21,.0460),(.262,.0640)],4);hu=smooth([(.262,.0672),(.21,.0512),(.16,.0338),(.112,.0155)],4)
    f=b.extrude(clean(lo+hi[::-1]),.0110,'blued',[clean(hl+hu)],bevel=.0018)
    ps=[(f,T()),(k.tube(.0150,.0063,.0124,'brass',26),T())]
    ps+=[(b.sphere(g['tip'],'ivory',14),T(R,0,0)),(b.lathe([(.0030,0),(.0055,0),(.0062,.0015),(.0062,.0055),(.0078,.0062),(.0078,.0088),(.0060,.0100),(0,.0100)],'brass',18),T(R,.0035,0)@Rx(-pi/2))]
    ps.append((b.lathe(ring_prof(.004,.0075,-.0012,.0012,.0006),'gilt',16),T(R,.0158,0)@Rx(-pi/2)))
    b.node('A.pfin',b.join(ps))
    # bracket on the mast
    Kx,Kz=g['K'];Fx,Fz=g['F']
    o=clean([(.043,1.338),(.043,1.452)]+bez((.10,1.447),(.14,1.415),(.20,1.428),6)+bez((.26,1.440),(.32,1.446),(Fx,Fz+.0185),5)+arc(Fx,Fz,.0185,pi/2,-pi/2,10)+bez((Fx-.05,Fz-.018),(.22,1.395),(.14,1.366),7)+bez((.14,1.366),(.09,1.348),(.043,1.338),5))
    hs=[circ(.0092,20,Kx,Kz),circ(.0102,20,Fx,Fz),clean(bez((.135,1.392),(.20,1.416),(.315,1.432),6)+bez((.315,1.414),(.22,1.402),(.135,1.379),6))]
    cm=b.extrude(o,.007,'green',hs,bevel=.0018)
    for s in(1,-1):
        P(cm,MO@T(0,s*.0235,0)@XZ);P(k.bush(.0053,.0091,.009,.0028),MO@T(Kx,s*.0235,Kz)@XZ);P(k.bush(.0063,.0101,.009,.0028),MO@T(Fx,s*.0235,Fz)@XZ)
    P(b.cyl(.0060,.060,'steel',20),MO@T(Fx,0,Fz)@XZ)
    for s in(1,-1):P(k.screw(.0088,.003),MO@T(Fx,s*.0298,Fz)@(XZ if s<0 else Rx(-pi/2)))
    P(k.rod(.0042,.040,'brass'),MO@T(.235,.020,1.420)@XZ)
# ================================================================================================ detent
def detent(b,k):
    g=G['det'];L=g['L'];tl=g['tail'];P=lambda me,M:b.put(me,rot=M);th=g['th']
    DE=(cos(th),sin(th));DT=(-sin(th),cos(th));pw=(OX+g['p'][0]*DE[0]+g['p'][1]*DT[0],OY+g['p'][0]*DE[1]+g['p'][1]*DT[1]);sw=(OX+g['sp'][0]*DE[0]+g['sp'][1]*DT[0],OY+g['sp'][0]*DE[1]+g['sp'][1]*DT[1])
    # arm below the ring plane
    o=clean(arc(0,0,.020,.45,pi-.5,8)+[(-tl+.01,.0055)]+arc(-tl,0,.0085,.8,2*pi-.8,10)+[(-tl+.01,-.0055)]+arc(0,0,.020,pi+.5,2*pi-.45,8)+bez((.03,-.0115),(L*.6,-.010),(L-.012,-.0078),5)+arc(L,0,.0128,-2.3,2.3,12)+bez((L-.012,.0078),(L*.6,.010),(.03,.0115),5))
    ps=[(b.extrude(o,.0080,'blued',[circ(.0082,20),circ(.0041,14,L,0),rrect(.045,-.0032,L-.04,.0032,.003,4)],bevel=.0014,z0=-.0215),T()),(k.tube(.0158,.0082,.022,'brass',26,z0=-.0285),T())]
    ps.append((b.cyl(.0040,.040,'steel',16,z0=-.026),T(L,0,0)));ps.append((k.screw(.0078,.003),T(L,0,.0118)));ps.append((b.lathe([(.0039,-.0138),(.0080,-.0138),(.0080,-.0108),(.0039,-.0108)],'brass',18),T(L,0,0)))
    ps.append((b.lathe([(0,-.0235),(.0036,-.0235),(.0036,-.004),(.0022,-.002),(.0022,.003),(.0036,.005),(0,.007)],'steel',14),T(-tl,0,0)))
    b.node('A.darm',b.join(ps))
    r=g['rr'];b.node('A.droll',b.join([(b.lathe([(.0042,-.0105),(r*.45,-.0105),(r*.5,-.0085),(r*.78,-.0085),(r*.82,-.010),(r-.0012,-.010),(r,-.0088),(r,.0088),(r-.0012,.010),(r*.82,.010),(r*.78,.0085),(r*.5,.0085),(r*.45,.0105),(.0042,.0105),(.0042,-.0105)],'bronze',36),T())]+[(b.cyl(.0016,.0175,'dark',8),Rz(i*pi/3)@T(r*.64,0,0)) for i in range(6)]))
    # stand
    z=g['z']
    M=T(*pw,0);P(cbase(b,k),M);P(k.memo('cbr',lambda:b.lathe(ring_prof(.030,.0375,.083,.094,.003),'brass',32)),M)
    P(k.fluted(.023,z-.130-.122),M@T(0,0,.122))
    P(b.lathe([(0,z-.134),(.0225,z-.134),(.0265,z-.128),(.0235,z-.122),(.0245,z-.112),(.032,z-.088),(.0345,z-.080),(.0345,z-.072),(.030,z-.068),(.0265,z-.060),(.0265,z-.044),(.0225,z-.036),(0,z-.036)],'green',32),M)
    for zz,r in((z-.128,.0285),(z-.076,.0362)):P(b.lathe(ring_prof(.022,r,zz-.0035,zz+.0035,.0015),'brass',32),M)
    P(b.cyl(.0080,.055,'steel',20,z0=z-.045),T(*pw,0));P(b.lathe([(.0079,-.0355),(.0165,-.0355),(.0165,-.0285),(.0079,-.0285)],'bronze',24),T(*pw,z))
    P(b.lathe([(0,-.0060),(.0135,-.0060),(.0135,-.0015),(.0095,.003),(0,.004)],'blued',24),T(*pw,z))
    for i in range(4):P(k.bolt(.007),T(*pw,0)@Rz(i*pi/2+pi/4)@T(.0595,0,.0195))
    # outrigger to the spring post
    a=atan2(sw[1]-pw[1],sw[0]-pw[0]);D=hypot(sw[0]-pw[0],sw[1]-pw[1])
    o=clean([(.015,z-.17)]+bez((D*.4,z-.16),(D*.9,z-.11),(D-.012,z-.052),7)+[(D+.012,z-.052),(D+.012,z-.072)]+bez((D*.9,z-.16),(D*.5,z-.225),(.015,z-.245),7))
    P(b.extrude(o,.014,'green',bevel=.003),T(*pw,0)@Rz(a)@XZ)
    P(b.lathe([(0,z-.060),(.0135,z-.060),(.0155,z-.055),(.0155,z-.046),(.011,z-.042),(.0075,z-.030),(.0070,z-.010),(.0040,z-.006),(.0028,z-.003),(.0028,z+.003),(.0045,z+.006),(.0055,z+.011),(.0040,z+.016),(0,z+.017)],'brass',24),T(*sw,0))
# ================================================================================================ build
def build(b):
    k=K(b);o=b.lathe;b.lathe=lambda prof,m,seg=40,ang=35:o(prof,m,min(seg,sg(max(r for r,z in prof))),ang)
    om,ow=b._me,b.raw;b._me=lambda bm,m,smooth=True,ang=35:weigh(om(bm,m,smooth,50 if ang==35 else ang));b.raw=lambda v,f,m,ang=35:ow(v,f,m,ang+.01)   # edges of castings and turnings are rounded, lofts keep their arrises
    def once(f):
        c={}
        def g(*a,**q):
            n=repr((a,sorted(q.items())))
            if n not in c:c[n]=f(*a,**q)
            return c[n]
        return g
    for n in('lathe','extrude','box','tube'):setattr(b,n,once(getattr(b,n)))     # equal parts share one mesh
    pedestal(b,k);mast(b,k);rotor(b,k);slots(b,k);geneva(b,k);driver_frame(b,k);combdrive(b,k);beam(b,k)
    frame(b,k);comb(b,k);feelers(b,k);rollers(b,k);riser(b,k);pusher(b,k);detent(b,k)
