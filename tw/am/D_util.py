# D_util.py : helpers of station D. All parts are modelled in world orientation: plates XZ (seen from the front), YZ (seen from the side), XY.
import json,subprocess,os,math
from lib import *
H=os.path.dirname(os.path.abspath(__file__));FONT=os.path.join(H,'font.ttf')
VOC="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split()
class O(dict):
    __getattr__=dict.__getitem__
def load():
    js="import {G,camPoly} from './D_geom.js';process.stdout.write(JSON.stringify({G,cams:[...Array(24).keys()].map(v=>camPoly(v))}))"
    j=json.loads(subprocess.check_output(['node','--input-type=module','-e',js],cwd=H));return O(j['G']),j['cams']
RXZ=(pi/2,0,0);RYZ=(pi/2,0,pi/2)            # local xy -> world xz (local z -> -y)   /   local x,y,z -> world y,z,x
def circ(x,y,r,n=20,a0=0):return [(x+r*math.cos(a0+2*pi*i/n),y+r*math.sin(a0+2*pi*i/n)) for i in range(n)]
def rect(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def rrect(x0,y0,x1,y1,r,n=4):
    o=[]
    for cx,cy,a in((x1-r,y0+r,-pi/2),(x1-r,y1-r,0),(x0+r,y1-r,pi/2),(x0+r,y0+r,pi)):
        o+=[(cx+r*math.cos(a+pi/2*i/n),cy+r*math.sin(a+pi/2*i/n)) for i in range(n+1)]
    return o
def caps(p,q,w,n=8):
    a=math.atan2(q[1]-p[1],q[0]-p[0]);r=w/2
    return [(q[0]+r*math.cos(a-pi/2+pi*i/n),q[1]+r*math.sin(a-pi/2+pi*i/n)) for i in range(n+1)]+[(p[0]+r*math.cos(a+pi/2+pi*i/n),p[1]+r*math.sin(a+pi/2+pi*i/n)) for i in range(n+1)]
def taper(p,q,r0,r1,n=8):
    """hull of two circles"""
    d=math.dist(p,q);a=math.atan2(q[1]-p[1],q[0]-p[0]);s=math.acos(max(-1,min(1,(r0-r1)/d)))
    return [(q[0]+r1*math.cos(a-s+2*s*i/n),q[1]+r1*math.sin(a-s+2*s*i/n)) for i in range(n+1)]+[(p[0]+r0*math.cos(a+s+(2*pi-2*s)*i/n),p[1]+r0*math.sin(a+s+(2*pi-2*s)*i/n)) for i in range(n+1)]
def XZ(b,o,h,m,y=0,holes=(),bevel=0,x=0,z=0):return (b.extrude(o,h,m,holes,bevel),xf((x,y,z),RXZ))
def YZ(b,o,w,m,x=0,holes=(),bevel=0,y=0,z=0):return (b.extrude(o,w,m,holes,bevel),xf((x,y,z),RYZ))
def XY(b,o,h,m,z=0,holes=(),bevel=0,x=0,y=0):return (b.extrude(o,h,m,holes,bevel),xf((x,y,z)))
def cx(b,r,x0,x1,m,y=0,z=0,seg=20,bevel=.0006):return (b.cyl(r,x1-x0,m,seg,bevel),xf(((x0+x1)/2,y,z),ZtoX))
def cy(b,r,y0,y1,m,x=0,z=0,seg=20,bevel=.0006):return (b.cyl(r,y1-y0,m,seg,bevel),xf((x,(y0+y1)/2,z),ZtoY))
def cz(b,r,z0,z1,m,x=0,y=0,seg=20,bevel=.0006):return (b.cyl(r,z1-z0,m,seg,bevel),xf((x,y,(z0+z1)/2)))
def bx(b,x0,x1,y0,y1,z0,z1,m,bev=.001):return (b.box(abs(x1-x0),abs(y1-y0),abs(z1-z0),m,bev),xf(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)))
def lx(b,p,m,x=0,y=0,z=0,seg=24,ang=35):return (b.lathe(p,m,seg,ang),xf((x,y,z),ZtoX))
def ly(b,p,m,x=0,y=0,z=0,seg=24,ang=35):return (b.lathe(p,m,seg,ang),xf((x,y,z),ZtoY))
def lz(b,p,m,x=0,y=0,z=0,seg=24,ang=35):return (b.lathe(p,m,seg,ang),xf((x,y,z)))
def ringx(b,r1,r0,x0,x1,m,y=0,z=0,seg=24,bevel=.0006):return (b.ring(r1,r0,x1-x0,m,seg,bevel),xf(((x0+x1)/2,y,z),ZtoX))
def ringy(b,r1,r0,y0,y1,m,x=0,z=0,seg=24,bevel=.0006):return (b.ring(r1,r0,y1-y0,m,seg,bevel),xf((x,(y0+y1)/2,z),ZtoY))
def ringz(b,r1,r0,z0,z1,m,x=0,y=0,seg=24,bevel=.0006):return (b.ring(r1,r0,z1-z0,m,seg,bevel),xf((x,y,(z0+z1)/2)))
def hexy(b,r,y,h,m,x=0,z=0):
    """hex head whose outer face points to -y, standing on the plane y"""
    return (b.extrude(circ(0,0,r,6),h,m,bevel=r*.12),xf((x,y-h/2,z),RXZ))
def hexz(b,r,z,h,m,x=0,y=0):return (b.extrude(circ(0,0,r,6),h,m,bevel=r*.12),xf((x,y,z+h/2)))
def tabs(b,rects,y0,y1,m):
    """many little front-facing plates (x0,x1,z0,z1) between y0 (front) and y1: graduation marks in one mesh"""
    v=[];f=[]
    for x0,x1,z0,z1 in rects:
        i=len(v);v+=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)]
        f+=[(i,i+1,i+2,i+3),(i,i+4,i+5,i+1),(i+1,i+5,i+6,i+2),(i+2,i+6,i+7,i+3),(i+3,i+7,i+4,i)]
    return (b.raw(v,f,m,20),Matrix())
def flat(b,s,size,m,res=2,align='CENTER',off=0):
    """flat text (faces only) in the xy plane"""
    cu=bpy.data.curves.new('t','FONT');cu.body=s;cu.size=size;cu.extrude=0;cu.align_x=align;cu.align_y='CENTER';cu.resolution_u=res;cu.font=bpy.data.fonts.load(FONT,check_existing=True);cu.fill_mode='FRONT';cu.offset=off
    o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o);b.n+=1;me.name=f'{b.pre}.t{b.n}';me.materials.clear();me.materials.append(mat(m));return me
def width(me):
    x=[v.co.x for v in me.vertices];return max(x)-min(x) if x else 0
def txt(b,s,size,m,x,y,z,depth=0,align='CENTER',fit=None,res=2,off=0,cond=1.):
    """flat text facing -y in the plane y ; fit: greatest width ; cond: how much a long word may be condensed ; off: bolder"""
    me=flat(b,s,size,m,res,align,off)
    k=1
    if fit and width(me)>fit:k=fit/width(me)
    return (me,xf((x,y,z),RXZ)@Matrix.Diagonal((k,min(1,k*cond),1,1)))
def sheave(b,rc,c,w,m,R,bore,nh=0,hub=.005,web=None,wm=None,seg=28,hubw=None):
    """pulley with its axis along world y, cord of radius c with its centre line at rc; returns parts"""
    hw=w/2;rg=rc-c;e=min(.0012,(R-rg)*.25);ri=rc-c-.0028
    if nh:
        rim=[(ri,-hw*.8),(R-e,-hw),(R,-hw+e*.5),(R,-hw+e),(rg+c*.25,-c*.75),(rg,-c*.25),(rg,c*.25),(rg+c*.25,c*.75),(R,hw-e),(R,hw-e*.5),(R-e,hw),(ri,hw*.8),(ri,-hw*.8)]
        rw=ri+.0006;hr=(rw-hub)*.36;hm=(rw+hub)/2
        P=[ly(b,rim,m,seg=seg),(b.extrude(circ(0,0,rw,seg),web or w*.34,wm or m,[circ(0,0,bore,12)]+[circ(hm*math.cos(2*pi*k/nh),hm*math.sin(2*pi*k/nh),hr,10) for k in range(nh)]),xf((0,0,0),RXZ)),
           ringy(b,hub,bore,-(hubw or hw*1.04),(hubw or hw*1.04),m,seg=14,bevel=.0004)]
        return P
    hh=hubw or hw*1.04
    return [ly(b,[(bore,-hh),(hub,-hh),(hub+.0003,-hw*.8),(R-e,-hw),(R,-hw+e*.5),(R,-hw+e),(rg+c*.25,-c*.75),(rg,-c*.25),(rg,c*.25),(rg+c*.25,c*.75),(R,hw-e),(R,hw-e*.5),(R-e,hw),(hub+.0003,hw*.8),(hub,hh),(bore,hh),(bore,-hh)],m,seg=seg)]
def knob(b,r,l,m,n=14):
    """knurled knob, axis z, from z=0 to l"""
    o=[((r if i%2 else r*.9)*math.cos(pi*i/n),(r if i%2 else r*.9)*math.sin(pi*i/n)) for i in range(2*n)]
    return b.extrude(o,l,m,bevel=r*.1,z0=0)
def ext1(s,outer,h,m,holes=(),bevel=.0,z0=None):
    """lib's extrude with a crisp one facet chamfer (anglage): a third fewer vertices, and flat faces stay flat"""
    bm=bmesh.new();z=-h/2 if z0 is None else z0;ed=[]
    for lp in [outer,*holes]:
        vs=[bm.verts.new((x,y,z)) for x,y in lp];ed+=[bm.edges.new((vs[i],vs[(i+1)%len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm,use_beauty=True,use_dissolve=False,edges=ed)
    g=bmesh.ops.extrude_face_region(bm,geom=bm.faces[:]);bmesh.ops.translate(bm,vec=(0,0,h),verts=[e for e in g['geom'] if isinstance(e,bmesh.types.BMVert)])
    if bevel:
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        es=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>1.2 and abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6]
        bmesh.ops.bevel(bm,geom=es,offset=bevel,segments=1,affect='EDGES')
    return s._me(bm,m)
def box1(s,x,y,z,m,bevel=.003):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(x,y,z),verts=bm.verts)
    if bevel:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bevel,.45*min(x,y,z)),segments=1,affect='EDGES')
    return s._me(bm,m)
def crisp(b):
    import types
    b.extrude=types.MethodType(ext1,b);b.box=types.MethodType(box1,b);return b
def shifted(P,dx=0,dy=0,dz=0):
    T=Matrix.Translation((dx,dy,dz));return [(me,T@(M if isinstance(M,Matrix) else xf(*M))) for me,M in P]
