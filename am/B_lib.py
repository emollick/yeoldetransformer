# B_lib.py : small part factory for station B (the attention unit) on top of lib.B. Every helper returns (mesh, Matrix) pairs (or lists of them) ready for b.join.
import math,os,json,subprocess,types
import lib
from lib import *
H_=os.path.dirname(os.path.abspath(__file__));FONT=os.path.join(H_,'font.ttf')
J=json.loads(subprocess.check_output(['node',H_+'/B_dump.mjs']));G=J['G']
C_,S_=math.cos,math.sin
TAU=2*pi
def TR(x=0,y=0,z=0):return Matrix.Translation((x,y,z))
def RX(a):return Matrix.Rotation(a,4,'X')
def RY(a):return Matrix.Rotation(a,4,'Y')
def RZ(a):return Matrix.Rotation(a,4,'Z')
def FR(x=0,y=0,z=0,a=0):return TR(x,y,z)@RX(pi/2)@RZ(a)                                              # drawing seen from the front: local x->x, y->z, z->-y (toward the viewer)
def AX(x=0,y=0,z=0,a=0):return TR(x,y,z)@Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))@RZ(a)      # section in (y,z) extruded along +x: local x->y, y->z, z->x
def YB(x=0,y=0,z=0,a=0):return TR(x,y,z)@RX(-pi/2)@RZ(a)                                             # local z->+y (to the back), x->x, y->-z
def DN(x=0,y=0,z=0):return TR(x,y,z)@RX(pi)                                                           # local z -> down
ID=Matrix()
QDm=RZ(G['dl'])                                                                                       # the diagonal frame
def DG(O,x=0,y=0,z=0):
    c,s=C_(G['dl']),S_(G['dl']);return TR(O[0]+x*c-y*s,O[1]+x*s+y*c,z)@QDm
def toM(p,q,up=None):
    """matrix with local z from p toward q, origin p"""
    p,q=Vector(p),Vector(q);d=(q-p);L=d.length;d=d/L
    u=Vector(up) if up else (Vector((0,0,1)) if abs(d.z)<.9 else Vector((1,0,0)))
    x=u.cross(d).normalized();y=d.cross(x)
    return TR(*p)@Matrix(((x.x,y.x,d.x,0),(x.y,y.y,d.y,0),(x.z,y.z,d.z,0),(0,0,0,1))),L
# ---------------------------------------------------------------- lean versions of four builders of lib.B for this station: one polished chamfer instead of a two step bevel, round parts with just the facets their size needs
def nseg(r):return max(8,2*int(round(1.75*math.sqrt(2222*r))))
def _extrude(s,outer,h,m,holes=(),bevel=.0,z0=None):
    bm=bmesh.new();z=-h/2 if z0 is None else z0;ed=[]
    for lp in [outer,*holes]:
        vs=[bm.verts.new((x,y,z)) for x,y in lp];ed+=[bm.edges.new((vs[i],vs[(i+1)%len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm,use_beauty=True,use_dissolve=False,edges=ed)
    g=bmesh.ops.extrude_face_region(bm,geom=bm.faces[:])
    bmesh.ops.translate(bm,vec=(0,0,h),verts=[e for e in g['geom'] if isinstance(e,bmesh.types.BMVert)])
    if bevel:
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        es=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>1.2 and abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6]
        bmesh.ops.bevel(bm,geom=es,offset=bevel,segments=1,affect='EDGES')
    return s._me(bm,m,True,48)
def _box(s,x,y,z,m,bevel=.003):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(x,y,z),verts=bm.verts)
    if bevel:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bevel,.45*min(x,y,z)),segments=1,affect='EDGES')
    return s._me(bm,m,True,48)
def _lathe(s,prof,m,seg=40,ang=48):return lib.B.lathe(s,prof,m,min(seg,nseg(max(p[0] for p in prof))),max(ang,48))
def _text(s,txt,size,depth,m,align='CENTER',font=None):
    cu=bpy.data.curves.new('t','FONT');cu.body=txt;cu.size=size;cu.extrude=depth/2;cu.align_x=align;cu.align_y='CENTER';cu.resolution_u=2 if size<.03 else 4
    if font:cu.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o);s.n+=1;me.name=f'{s.pre}.t{s.n}';me.materials.clear();me.materials.append(mat(m))
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=size*2e-4);bm.to_mesh(me);bm.free();return me
def lean(b):
    for n,f in(('extrude',_extrude),('box',_box),('lathe',_lathe),('text',_text)):setattr(b,n,types.MethodType(f,b))
def polish(b):
    """flat faces stay flat right up to their chamfers: area weighted normals inside every smooth fan of every mesh of the station"""
    for me in set(o.data for o in b.col.objects if o.type=='MESH'):
        nv=len(me.vertices);nl=len(me.loops);np_=len(me.polygons)
        if not np_:continue
        lv=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',lv);cn=np.empty(nl*3,np.float32);me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)
        lt=np.empty(np_,np.int32);me.polygons.foreach_get('loop_total',lt);pn=np.empty(np_*3,np.float32);pa=np.empty(np_,np.float32);me.polygons.foreach_get('normal',pn);me.polygons.foreach_get('area',pa);pn=pn.reshape(-1,3)
        lp=np.repeat(np.arange(np_),lt)                                                                # loops are stored face by face
        qc=np.round(cn*255).astype(np.int64)+256;fk=(lv.astype(np.int64)<<30)|(qc[:,0]<<20)|(qc[:,1]<<10)|qc[:,2];_,fi=np.unique(fk,return_inverse=True);fi=fi.reshape(-1)
        acc=np.zeros((fi.max()+1,3));np.add.at(acc,fi,pn[lp]*pa[lp][:,None]);an=acc[fi];al=np.linalg.norm(an,axis=1,keepdims=True);an=an/np.maximum(al,1e-20)
        ok=(al[:,0]>1e-16)&((an*cn).sum(1)>.6);cn=np.where(ok[:,None],an,cn)
        me.normals_split_custom_set(cn.tolist())
# ---------------------------------------------------------------- outlines
def circ(r,n=20,cx=0,cy=0,a0=0):return [(cx+r*C_(a0+TAU*i/n),cy+r*S_(a0+TAU*i/n)) for i in range(n)]
def arc(cx,cy,r,a0,a1,n):return [(cx+r*C_(a0+(a1-a0)*i/n),cy+r*S_(a0+(a1-a0)*i/n)) for i in range(n+1)]
def rect(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def rnd(p,r,n=3):
    """round the corners of a closed polygon; r scalar or list"""
    o=[];N=len(p)
    for i in range(N):
        q=r[i] if isinstance(r,(list,tuple)) else r
        a,b,c=np.array(p[i-1],float),np.array(p[i],float),np.array(p[(i+1)%N],float)
        u=(a-b);v=(c-b);lu,lv=np.linalg.norm(u),np.linalg.norm(v)
        if q<=0 or lu<1e-9 or lv<1e-9:o.append(tuple(b));continue
        q=min(q,.49*lu,.49*lv);s,e=b+u/lu*q,b+v/lv*q
        for k in range(n+1):
            t=k/n;o.append(tuple((1-t)**2*s+2*t*(1-t)*b+t*t*e))
    return o
def rrect(x0,y0,x1,y1,r=.004,n=3):return rnd(rect(x0,y0,x1,y1),r,n)
def slot(x0,y0,x1,y1,r,n=6):
    """obround from centre (x0,y0) to (x1,y1)"""
    a=math.atan2(y1-y0,x1-x0);return arc(x0,y0,r,a+pi/2,a+3*pi/2,n)+arc(x1,y1,r,a-pi/2,a+pi/2,n)
def hull(cs,n=10):
    """outline round a chain of circles (convex hull of circles [(x,y,r)])"""
    P=[]
    for x,y,r in cs:P+=[(x+r*C_(TAU*i/(4*n)),y+r*S_(TAU*i/(4*n))) for i in range(4*n)]
    P=sorted(set((round(x,7),round(y,7)) for x,y in P))
    def half(P):
        h=[]
        for p in P:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0:h.pop()
            h.append(p)
        return h
    return half(P)[:-1]+half(P[::-1])[:-1]
def link(cs,w,n=12):
    """outline of a lever: bosses [(x,y,r)] joined by straight webs of half width w (list per web or scalar)"""
    m=len(cs);W=w if isinstance(w,(list,tuple)) else [w]*(m-1);dn=[];up=[]
    D=[math.atan2(cs[i+1][1]-cs[i][1],cs[i+1][0]-cs[i][0]) for i in range(m-1)]
    asn=lambda w,r:math.asin(min(.95,w/r))
    def fix(a,b):
        while b<a:b+=TAU
        while b-a>TAU:b-=TAU
        return b
    for i,(x,y,r) in enumerate(cs):
        if i==0:d=asn(W[0],r);first=arc(x,y,r,D[0]+d,D[0]+TAU-d,n+6)
        elif i==m-1:d=asn(W[-1],r);last=arc(x,y,r,D[-1]+pi+d,D[-1]+3*pi-d,n+6)
        else:
            d0,d1=asn(W[i-1],r),asn(W[i],r)
            a0=D[i-1]+pi+d0;dn+=arc(x,y,r,a0,fix(a0,D[i]+TAU-d1),n//2)
            b0=D[i]+d1;up=arc(x,y,r,b0,fix(b0,D[i-1]+pi-d0),n//2)+up
    return first+dn+last+up
def star(r,n,d):
    """splined shaft section: n lobes, root r-d"""
    o=[]
    for k in range(n):
        a=TAU*k/n;w=pi/n*.52;o+=[(r*C_(a-w),r*S_(a-w)),(r*C_(a),r*S_(a)),(r*C_(a+w),r*S_(a+w)),((r-d)*C_(a+w*1.25),(r-d)*S_(a+w*1.25)),((r-d)*C_(a+TAU/n-w*1.25),(r-d)*S_(a+TAU/n-w*1.25))]
    return o
def kidney(r0,r1,a0,a1,w0,w1,n=8):
    d0,d1=math.asin(min(.9,w0/2/r0)),math.asin(w1/2/r1);o=arc(0,0,r1,a0+d1,a1-d1,n)+arc(0,0,r0,a1-d0,a0+d0,max(2,n//2))
    return rnd(o,[.16*(r1-r0) if i in(0,n,n+1,len(o)-1) else 0 for i in range(len(o))],3)
def sector(r0,r1,a0,a1,n):return arc(0,0,r1,a0,a1,n)+arc(0,0,r0,a1,a0,n)
def tick(x,y0,y1,w):return [(x-w/2,y0),(x+w/2,y0),(x+w/2,y1),(x-w/2,y1)]
def htick(y,x0,x1,w):return [(x0,y-w/2),(x1,y-w/2),(x1,y+w/2),(x0,y+w/2)]
def rtick(a,r0,r1,w):
    c,s=C_(a),S_(a);return [(r0*c+w/2*s,r0*s-w/2*c),(r1*c+w/2*s,r1*s-w/2*c),(r1*c-w/2*s,r1*s+w/2*c),(r0*c-w/2*s,r0*s+w/2*c)]
def rring(r0,r1,a0,a1,n):
    q=[]
    for j in range(n):
        u,v=a0+(a1-a0)*j/n,a0+(a1-a0)*(j+1)/n;q.append([(r0*C_(u),r0*S_(u)),(r1*C_(u),r1*S_(u)),(r1*C_(v),r1*S_(v)),(r0*C_(v),r0*S_(v))])
    return q
# ---------------------------------------------------------------- parts
class K:
    def __init__(s,b):s.b=b;s.cache={}
    def memo(s,key,fn):
        if key not in s.cache:s.cache[key]=fn()
        return s.cache[key]
    # plates
    def pl(s,o,z0,z1,m,holes=(),bev=.0008,M=ID):return (s.b.extrude(o,z1-z0,m,holes,bev,z0=z0),M)
    def yp(s,o,yf,yb,m,holes=(),bev=.0008,x=0,z=0,a=0):return (s.b.extrude(o,yb-yf,m,holes,bev,z0=0),FR(x,yb,z,a))      # front view outline (x,z); from y=yf (front) to yb (back)
    def xp(s,o,x0,x1,m,holes=(),bev=.0008,y=0,z=0):return (s.b.extrude(o,x1-x0,m,holes,bev,z0=0),AX(x0,y,z))            # outline (y,z) between x0 and x1
    def zp(s,o,z0,z1,m,holes=(),bev=.0008,x=0,y=0,a=0):return (s.b.extrude(o,z1-z0,m,holes,bev,z0=z0),TR(x,y,0)@RZ(a))  # outline (x,y)
    def box(s,x0,x1,y0,y1,z0,z1,m,bev=.001):return (s.b.box(abs(x1-x0),abs(y1-y0),abs(z1-z0),m,bev),TR((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
    # round bars
    def zc(s,r,z0,z1,m,x=0,y=0,seg=16,bev=.0006,M=ID):return (s.b.cyl(r,z1-z0,m,seg,bev,z0=z0),M@TR(x,y,0))
    def yc(s,r,yf,yb,m,x=0,z=0,seg=16,bev=.0006):return (s.b.cyl(r,yb-yf,m,seg,bev,z0=0),FR(x,yb,z))
    def xc(s,r,x0,x1,m,y=0,z=0,seg=16,bev=.0006):return (s.b.cyl(r,x1-x0,m,seg,bev,z0=0),AX(x0,y,z))
    def rod(s,p,q,r,m,seg=14,bev=.0005):
        M,L=toM(p,q);return (s.b.cyl(r,L,m,seg,bev,z0=0),M)
    def la(s,prof,m,M=ID,seg=24,ang=48):return (s.b.lathe(prof,m,seg,ang),M)
    def ring(s,r1,r0,z0,z1,m,M=ID,seg=24,bev=.0006):return (s.b.ring(r1,r0,z1-z0,m,seg,bev),M@TR(0,0,(z0+z1)/2))
    def tu(s,r0,r1,L,m,M=ID,seg=20,c=.0006):
        """turned sleeve z 0..L bore r0 outside r1 with chamfers"""
        return (s.b.lathe([(r0,0),(r1-c,0),(r1,c),(r1,L-c),(r1-c,L),(r0,L),(r0,0)],m,seg),M)
    # fasteners and fittings. M: local z points out of the surface
    def screw(s,r,M,m='blued',h=None):
        h=h or r*.62
        def f():
            p=[(r,0),(r,h*.42),(r*.80,h*.80),(0,h)]
            q=[(-r*.78,-r*.15,h*.82),(r*.78,-r*.15,h*.82),(r*.78,r*.15,h*.82),(-r*.78,r*.15,h*.82)]
            return s.b.join([(s.b.lathe(p,m,10),ID),(s.b.raw([(x,y,h*.80) for x,y,z in q]+[(x*.9,y,h*1.03) for x,y,z in q],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'dark'),ID)])
        return (s.memo(('scr',r,m,h),f),M)
    def hexb(s,r,M,m='steel',h=None):
        h=h or r*.7
        def f():
            z0,z1=h*.22,h*1.22;c=min(.0010,h*.22);rr=r-c;n=10
            v=[(x,y,0) for x,y in circ(r*1.2,n)]+[(x,y,z0) for x,y in circ(r*1.2,n)]+[(0,0,z0)];o=len(v)
            f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[(n+i,n+(i+1)%n,2*n) for i in range(n)]
            v+=[(x,y,z0) for x,y in circ(r,6,a0=.26)]+[(x,y,z1-c) for x,y in circ(r,6,a0=.26)]+[(x,y,z1) for x,y in circ(rr,6,a0=.26)]
            f+=[(o+i,o+(i+1)%6,o+6+(i+1)%6,o+6+i) for i in range(6)]+[(o+6+i,o+6+(i+1)%6,o+12+(i+1)%6,o+12+i) for i in range(6)]+[tuple(o+12+i for i in range(6))]
            return s.b.raw(v,f,m,48)
        return (s.memo(('hex',r,m,h),f),M)
    def dome(s,r,h,m,M,seg=14):
        return (s.memo(('dome',r,h,m,seg),lambda:s.b.lathe([(0,0),(r,0),(r,h*.3)]+[(r*C_(t),h*.3+h*.7*S_(t)) for t in (pi/5,pi/2.8)]+[(0,h)],m,seg)),M)
    def knurl(s,r,h,n,m,M):
        def f():
            o=[]
            for i in range(n):
                a=TAU*i/n;o+=[(r*C_(a-.56*pi/n),r*S_(a-.56*pi/n)),(r*C_(a+.56*pi/n),r*S_(a+.56*pi/n)),(r*.925*C_(a+pi/n),r*.925*S_(a+pi/n))]
            return s.b.extrude(o,h,m,(),min(.0006,h*.12),z0=0)
        return (s.memo(('kn',r,h,n,m),f),M)
    def oil(s,M,k=1):
        """oil cup standing on a boss"""
        f=lambda:s.b.join([(s.b.lathe([(.0034,0),(.0034,.004),(.0062,.006),(.0068,.012),(.0060,.0135),(.0050,.0137),(.0050,.0142),(.0030,.0165),(.0013,.0172),(.0014,.0186),(0,.0192)],'brass',12),Matrix.Scale(k,4))])
        return (s.memo(('oil',k),f),M)
    def bush(s,r,L,M,R=None,m='bronze',fl=.0025,ft=.0022,jewel=False,seg=20):
        """flanged bush, axis local z centred; running clearance included"""
        r0=r*1.03+.0002;R=R or r*1.45+.0012
        p=[(r0,-L/2),(R+fl-.0005,-L/2),(R+fl,-L/2+.0005),(R+fl,-L/2+ft),(R,-L/2+ft+.0004),(R,L/2-ft-.0004),(R+fl,L/2-ft),(R+fl,L/2-.0005),(R+fl-.0005,L/2),(r0,L/2),(r0,-L/2)]
        a=(s.memo(('bush',r,L,R,m,fl,ft,seg),lambda:s.b.lathe(p,m,seg)),M)
        if not jewel:return [a]
        j=s.memo(('jew',r,R),lambda:s.b.ring(R*.96,r0*1.0,.0012,'ruby',18,.0003));return [a,(j,M@TR(0,0,L/2+.0003)),(j,M@TR(0,0,-L/2-.0003))]
    def collar(s,r,L,m,M,R=None,seg=18,screw=True):
        """shaft collar z 0..L bore r (tight) with a set screw on local +y"""
        R=R or r*1.65+.0008;c=.0007
        o=[(s.memo(('col',r,L,m,R),lambda:s.b.lathe([(r*.985,0),(R-c,0),(R,c),(R,L-c),(R-c,L),(r*.985,L),(r*.985,0)],m,seg)),M)]
        if screw:o.append((s.memo(('cs',round(min(.0024,L*.3),5)),lambda:s.b.cyl(min(.0024,L*.3),.0016,'blued',8,.0003,z0=0)),M@TR(0,R*.99-.0003,L/2)@RX(-pi/2)))
        return o
    def quads(s,q,m,M=ID):
        v=[];f=[];ix={}
        def at(p):
            t=(round(p[0],7),round(p[1],7))
            if t not in ix:ix[t]=len(v);v.append((p[0],p[1],0))
            return ix[t]
        for k in q:f.append(tuple(at(p) for p in k))
        return (s.b.raw(v,f,m),M)
    def text(s,t,size,m,M,depth=0):
        me=s.memo(('tx',t,size,m,depth),lambda:s.b.text(t,size,depth,m,font=FONT if os.path.exists(FONT) else None));return (me,M)
    def label(s,t,w,h,M,size=None,m='brass',ink='black'):
        """engraved plate with two screws, local xy, facing +z"""
        o=[(s.b.extrude(rnd(rect(-w/2,-h/2,w/2,h/2),[h*.28]*4,3),.0022,m,(),.0005,z0=0),M)]
        o.append(s.quads([tick(0,-h*.36,-h*.34,w-h*.9),tick(0,h*.34,h*.36,w-h*.9)],ink,M@TR(0,0,.00225)))
        o.append(s.text(t,size or h*.62,ink,M@TR(0,-h*.02,.00232)))
        for x in(-w/2+h*.28,w/2-h*.28):o.append(s.screw(h*.11,M@TR(x,0,.0020)))
        return o
    def gearw(s,mod,T,w,m,bore,spokes=0,rim=2.0,hub=None,hw=None,hm=None,teeth=None):
        """spur gear with a turned hub"""
        g=s.b.gear(mod,T,w,m,bore,spokes,hub or bore*1.9,teeth=teeth,rim=rim)
        o=[(g,ID)]
        hr=hub or bore*1.9;hh=hw or w*1.6
        o.append((s.b.lathe([(bore*.99,-hh/2),(hr-.0006,-hh/2),(hr,-hh/2+.0006),(hr,hh/2-.0006),(hr-.0006,hh/2),(bore*.99,hh/2),(bore*.99,-hh/2)],hm or m,20),ID))
        return o
    def pulleyw(s,R,w,m,bore,spokes=5,web=None):
        """spoked sheave, cord centre at R, width w, axis z"""
        rg=.0025;rim=R+.0046;z=w/2
        t=[(R-rg*C_(a)+.0002,rg*S_(a)) for a in (-pi/2.2,-pi/4,0,pi/4,pi/2.2)]
        pr=[(R-.0062,-z*.72),(R+.0030,-z*.86),(rim-.0006,-z),(rim,-z+.0010)]+t+[(rim,z-.0010),(rim-.0006,z),(R+.0030,z*.86),(R-.0062,z*.72),(R-.0062,-z*.72)]
        o=[(s.b.lathe(pr,m,32),ID)]
        ho=[kidney(R*.42,R-.0052,TAU*j/spokes,TAU*(j+1)/spokes,.0034,.0034,5) for j in range(spokes)]
        o.append((s.b.extrude(circ(R-.0058,32),w*.36,web or m,[circ(bore*1.02+.0001,12)]+ho,.0004),ID))
        o.append((s.b.lathe([(bore*1.02+.0001,-z*1.02),(R*.30,-z*1.02),(R*.34,-z*.9),(R*.34,z*.9),(R*.30,z*1.02),(bore*1.02+.0001,z*1.02),(bore*1.02+.0001,-z*1.02)],'bronze',16),ID))
        o.append((s.b.cyl(.0013,.0010,'ruby',8,.0002,z0=z*.86),TR(R+.0015,0,0)))
        return o
    def girder(s,axis,a0,a1,c,z0,z1,w=.026,tw=.010,nh=0,m='green',trim=True):
        """I girder along 'x' or 'y' from a0 to a1; c = the other horizontal coordinate, z0..z1 height"""
        L=a1-a0;h=z1-z0;ft=.0075
        o=rrect(0,z0+ft*.6,L,z1-ft*.6,.001,1);ho=[]
        if nh:
            p=L/nh;rr=(h-2*ft)*.30
            for i in range(nh):
                xm=p*(i+.5);e=max(0,p*.5-rr-.016);ho.append(slot(xm-e,(z0+z1)/2,xm+e,(z0+z1)/2,rr,5))
        if axis=='x':
            P=[(s.b.extrude(o,tw,m,ho,.0012,z0=-tw/2),TR(a0,c,0)@RX(pi/2)),s.box(a0,a1,c-w/2,c+w/2,z0,z0+ft,m,.0018),s.box(a0,a1,c-w/2,c+w/2,z1-ft,z1,m,.0018)]
            if trim:P.append(s.quads([htick(z0+ft*.5,a0+.004,a1-.004,.0011),htick(z1-ft*.5,a0+.004,a1-.004,.0011)],'gilt',FR(0,c-w/2-.00015,0)))
        else:
            P=[(s.b.extrude(o,tw,m,ho,.0012,z0=-tw/2),AX(c,a0,0)),s.box(c-w/2,c+w/2,a0,a1,z0,z0+ft,m,.0018),s.box(c-w/2,c+w/2,a0,a1,z1-ft,z1,m,.0018)]
        return P
    def strut(s,p,q,r,m='green',r1=None,base=None):
        """turned pillar with collars from p to q"""
        M,L=toM(p,q);r1=r1 or r*1.45;e=min(.012,L*.2)
        pr=[(0,0),(r1,0),(r1,e*.35),(r*1.15,e*.75),(r,e),(r*.86,L/2),(r,L-e),(r*1.15,L-e*.75),(r1,L-e*.35),(r1,L),(0,L)]
        return (s.b.lathe(pr,m,16),M)
def ellipse_pts(a,b,n,a0=0,a1=TAU):return [(a*C_(a0+(a1-a0)*i/n),b*S_(a0+(a1-a0)*i/n)) for i in range(n+1)]
