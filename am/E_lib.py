# E_lib.py : small modelling helpers of station E on top of lib.py (cheap bevelled plates in the three main planes, turned parts, bolts, oil cups, column, lattice bars)
from lib import *
import bmesh,math,os,json,subprocess
from mathutils import Matrix,Vector
sin,cos,tan,atan2,sqrt,hypot=math.sin,math.cos,math.tan,math.atan2,math.sqrt,math.hypot
RAD=pi/180
MF=xf((0,0,0),(pi/2,0,0))            # local x->x, y->z, z->-y
MS=xf((0,0,0),(pi/2,0,pi/2))         # local x->y, y->z, z->x
H=os.path.dirname(os.path.abspath(__file__))
FONT=os.path.join(H,'font.ttf')
def geo():
    return json.loads(subprocess.check_output(['node','--input-type=module','-e',f"import('file://{H}/st_E.js').then(m=>process.stdout.write(JSON.stringify(m.geo())))"],cwd=H))
# ------------------------------------------------------------------ 2D
def circ(r,n=16,c=(0,0),a0=0.):return [(c[0]+r*cos(a0+2*pi*i/n),c[1]+r*sin(a0+2*pi*i/n)) for i in range(n)]
def arc(c,r,a0,a1,n=6):return [(c[0]+r*cos((a0+(a1-a0)*i/n)*RAD),c[1]+r*sin((a0+(a1-a0)*i/n)*RAD)) for i in range(n+1)]
def rect(x0,x1,y0,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def rrect(x0,x1,y0,y1,r,n=3):return arc((x1-r,y0+r),r,-90,0,n)+arc((x1-r,y1-r),r,0,90,n)+arc((x0+r,y1-r),r,90,180,n)+arc((x0+r,y0+r),r,180,270,n)
def capsule(a,b,w,n=6,w2=None):
    """rounded link outline from a to b, widths w (at a) and w2 (at b)"""
    w2=w if w2 is None else w2;d=atan2(b[1]-a[1],b[0]-a[0])/RAD;L=math.dist(a,b);t=math.asin(max(-1,min(1,(w-w2)/2/L)))/RAD if L>1e-9 else 0
    return arc(a,w/2,d+90-t,d+270+t,n)+arc(b,w2/2,d-90+t,d+90-t,n)
def rot2(p,a):return (p[0]*cos(a)-p[1]*sin(a),p[0]*sin(a)+p[1]*cos(a))
def mv(P,dx=0,dy=0,a=0,s=1):return [(dx+s*q[0],dy+s*q[1]) for q in (rot2(p,a) for p in P)]
def area(P):return sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))/2
def offset(P,d,closed=False):
    """shift an open polyline to its left by d (mitred by vertex normals)"""
    o=[];n=len(P)
    for i in range(n):
        a=P[(i-1)%n] if closed or i>0 else P[i];c=P[(i+1)%n] if closed or i<n-1 else P[i]
        tx,ty=c[0]-a[0],c[1]-a[1];l=hypot(tx,ty) or 1;o.append((P[i][0]-ty/l*d,P[i][1]+tx/l*d))
    return o
def fil(P,r=.008,n=3,lim=14):
    """round the corners of a polygon (those that turn by more than lim degrees), radius r as far as the edges allow"""
    P=clean(P);o=[];N=len(P)
    for i in range(N):
        a,q,c=P[i-1],P[i],P[(i+1)%N];u=(a[0]-q[0],a[1]-q[1]);v=(c[0]-q[0],c[1]-q[1]);lu,lv=hypot(*u),hypot(*v);u=(u[0]/lu,u[1]/lu);v=(v[0]/lv,v[1]/lv)
        ca=max(-1,min(1,u[0]*v[0]+u[1]*v[1]));turn=180-math.acos(ca)/RAD
        if turn<lim:o.append(q);continue
        h=math.acos(ca)/2;t=min(r/tan(h),.48*lu,.48*lv);R=t*tan(h);b=(u[0]+v[0],u[1]+v[1]);lb=hypot(*b) or 1;k=R/sin(h);cx,cy=q[0]+b[0]/lb*k,q[1]+b[1]/lb*k
        p0=(q[0]+u[0]*t,q[1]+u[1]*t);p1=(q[0]+v[0]*t,q[1]+v[1]*t);a0=atan2(p0[1]-cy,p0[0]-cx);a1=atan2(p1[1]-cy,p1[0]-cx);d=(a1-a0+pi)%(2*pi)-pi;m=max(1,min(n,int(math.ceil(abs(d)/RAD/18))))
        o+=[(cx+R*cos(a0+d*j/m),cy+R*sin(a0+d*j/m)) for j in range(m+1)]
    return clean(o)
def segd(p,a,c):
    dx,dy=c[0]-a[0],c[1]-a[1];t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/max(1e-18,dx*dx+dy*dy)));return hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def inset(P,d,step=.03):
    """points of the curve at distance d inside the closed outline P"""
    P=clean(P);P=P if area(P)>0 else P[::-1];N=len(P);Q=[]
    nr=[]
    for i in range(N):
        a,c=P[i],P[(i+1)%N];L=math.dist(a,c);nr.append((-(c[1]-a[1])/L,(c[0]-a[0])/L,L))
    for i in range(N):
        n1,n2=nr[i-1],nr[i];k=d/max(.25,1+n1[0]*n2[0]+n1[1]*n2[1]);q,c=P[i],P[(i+1)%N];Q.append((q[0]+(n1[0]+n2[0])*k,q[1]+(n1[1]+n2[1])*k))
        m=int(math.ceil(n2[2]/step));Q+=[(q[0]+(c[0]-q[0])*j/m+n2[0]*d,q[1]+(c[1]-q[1])*j/m+n2[1]*d) for j in range(1,m)]
    return clean([q for q in Q if min(segd(q,P[i],P[(i+1)%N]) for i in range(N))>=d-3e-5],2e-4)
def lining(b,P,z,d=.0075,w=.0016,m='gilt',holes=(),h=.0003,up=1):
    """painted lining: thin gilt ribbon at distance d inside the outline P, on the face at height z (broken where it would cross a hole)"""
    A_=inset(P,d-w/2);ok=[all(min(segd(q,H_[i],H_[(i+1)%len(H_)]) for i in range(len(H_)))>.004 and not inside(q,H_) for H_ in holes) for q in A_]
    n=len(A_);V=[];F=[];idx={}
    for i in range(n):
        a,c=A_[i-1],A_[(i+1)%n];tx,ty=c[0]-a[0],c[1]-a[1];l=hypot(tx,ty) or 1;nx,ny=-ty/l,tx/l;q=A_[i];r=(q[0]+nx*w,q[1]+ny*w)
        idx[i]=len(V);V+=[(q[0],q[1],z-up*.0004),(q[0],q[1],z+up*h),(r[0],r[1],z+up*h),(r[0],r[1],z-up*.0004)]
    for i in range(n):
        j=(i+1)%n
        if not(ok[i] and ok[j]):continue
        if min(segd(((A_[i][0]+A_[j][0])/2,(A_[i][1]+A_[j][1])/2),P[q],P[(q+1)%len(P)]) for q in range(len(P)))<.5*d:continue
        for k in range(3):
            q=(idx[i]+k,idx[j]+k,idx[j]+k+1,idx[i]+k+1);F.append(q)
    return b.raw(V,F,m)
def inside(p,P):
    r=False;n=len(P)
    for i in range(n):
        a,c=P[i],P[(i+1)%n]
        if (a[1]>p[1])!=(c[1]>p[1]) and p[0]<(c[0]-a[0])*(p[1]-a[1])/(c[1]-a[1])+a[0]:r=not r
    return r
def clean(P,e=2e-5):
    o=[]
    for p in P:
        if not o or math.dist(p,o[-1])>e:o.append(tuple(p))
    if len(o)>2 and math.dist(o[0],o[-1])<=e:o.pop()
    return o
# ------------------------------------------------------------------ meshes
def plate(b,outer,z0,z1,m,holes=(),bev=0.,seg=1,ang=35):
    bm=bmesh.new();ed=[]
    for lp in [outer,*holes]:
        lp=clean(lp);vs=[bm.verts.new((x,y,z0)) for x,y in lp];ed+=[bm.edges.new((vs[i],vs[(i+1)%len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm,use_beauty=True,use_dissolve=False,edges=ed)
    g=bmesh.ops.extrude_face_region(bm,geom=bm.faces[:]);bmesh.ops.translate(bm,vec=(0,0,z1-z0),verts=[e for e in g['geom'] if isinstance(e,bmesh.types.BMVert)])
    if bev:
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        es=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>1.2 and abs(e.verts[0].co.z-e.verts[1].co.z)<1e-7]
        bmesh.ops.bevel(bm,geom=es,offset=min(bev,.42*(z1-z0)),segments=seg,affect='EDGES',profile=.6)
    return b._me(bm,m,True,ang)
def prism(b,P,z0,z1,m,inset=0.):
    """plain convex-ish prism with hand made chamfer (no boolean, few verts): P CCW outline"""
    n=len(P);c=(sum(p[0] for p in P)/n,sum(p[1] for p in P)/n);Q=[(p[0]+(c[0]-p[0])*inset/max(1e-9,math.dist(p,c)),p[1]+(c[1]-p[1])*inset/max(1e-9,math.dist(p,c))) for p in P]
    lv=[(Q,z0),(P,z0+inset),(P,z1-inset),(Q,z1)] if inset else [(P,z0),(P,z1)]
    v=[(x,y,z) for L,z in lv for x,y in L];f=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(lv)-1) for i in range(n)]
    f+=[list(range(n))[::-1],list(range((len(lv)-1)*n,len(lv)*n))];return b.raw(v,f,m)
def helix(r,L,turns,per=10,r2=None):
    n=int(turns*per);return [((r+((r2 or r)-r)*i/n)*cos(2*pi*turns*i/n),(r+((r2 or r)-r)*i/n)*sin(2*pi*turns*i/n),L*i/n) for i in range(n+1)]
def label(b,txt,size,m='black',res=1,depth=0.,font=None):
    """flat low-poly lettering in the xy plane facing +z"""
    cu=bpy.data.curves.new('t','FONT');cu.body=txt;cu.size=size;cu.extrude=depth/2;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=res
    f=font or FONT
    if os.path.exists(f):cu.font=bpy.data.fonts.load(f,check_existing=True)
    o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6)
    try:bmesh.ops.dissolve_limit(bm,angle_limit=.02,verts=bm.verts,edges=bm.edges)
    except Exception:pass
    bmesh.ops.triangulate(bm,faces=bm.faces)
    xs=[v.co.x for v in bm.verts] or [0];ys=[v.co.y for v in bm.verts] or [0]
    bmesh.ops.translate(bm,vec=(-(min(xs)+max(xs))/2,-(min(ys)+max(ys))/2,0),verts=bm.verts)
    bm.to_mesh(me);bm.free();b.n+=1;me.name=f'{b.pre}.t{b.n}';me.materials.clear();me.materials.append(mat(m))
    for p in me.polygons:p.use_smooth=False
    return me
def wn(me):
    """area weighted normals within every smooth fan: broad faces stay flat right up to their bevels (the same rule as export.py)"""
    import numpy as np
    nl,nf=len(me.loops),len(me.polygons)
    if not nf:return me
    lv=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',lv);cn=np.empty(nl*3,np.float32);me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)
    lt=np.empty(nf,np.int32);pn=np.empty(nf*3,np.float32);pa=np.empty(nf,np.float32);me.polygons.foreach_get('loop_total',lt);me.polygons.foreach_get('normal',pn);me.polygons.foreach_get('area',pa);lp=np.repeat(np.arange(nf),lt)
    q=np.round(cn*255).astype(np.int64)+256;k=(lv.astype(np.int64)<<30)|(q[:,0]<<20)|(q[:,1]<<10)|q[:,2];_,ix=np.unique(k,return_inverse=True);ix=ix.reshape(-1)
    acc=np.zeros((ix.max()+1,3));np.add.at(acc,ix,pn.reshape(-1,3)[lp]*pa[lp][:,None]);an=acc[ix];al=np.linalg.norm(an,axis=1,keepdims=True);an=an/np.maximum(al,1e-20)
    ok=(al[:,0]>1e-16)&((an*cn).sum(1)>.6);me.normals_split_custom_set(np.where(ok[:,None],an,cn).tolist());return me
def tubem(b,pts,r,m,seg=6):
    """tube along a polyline, smooth round, flat ends"""
    pts=[Vector(p) for p in pts];v=[];n=len(pts);up=None
    for i,p in enumerate(pts):
        t=(pts[min(n-1,i+1)]-pts[max(0,i-1)]).normalized()
        if up is None:up=t.orthogonal().normalized()
        up=(up-t*up.dot(t)).normalized();w=t.cross(up)
        for k in range(seg):a=2*pi*k/seg;v.append(tuple(p+(up*cos(a)+w*sin(a))*r))
    f=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(n-1) for k in range(seg)]+[list(range(seg)),list(range((n-1)*seg,n*seg))]
    return b.raw(v,f,m,80 if seg>4 else 95)
AX={'+x':xf((0,0,0),(0,pi/2,0)),'-x':xf((0,0,0),(0,-pi/2,0)),'+y':xf((0,0,0),(-pi/2,0,0)),'-y':xf((0,0,0),(pi/2,0,0)),'+z':Matrix(),'-z':xf((0,0,0),(pi,0,0))}
def T(x,y,z):return Matrix.Translation((x,y,z))
class Asm:
    """collects parts, joins them into one mesh"""
    def __init__(s,b):s.b=b;s.p=[];s.M=Matrix();s.c={}
    def add(s,me,M=None):s.p.append((me,s.M@(M if M is not None else Matrix())));return s
    def mesh(s):return wn(s.b.join(s.p))
    def put(s,name=None):return s.b.put(s.mesh(),name=name)
    def node(s,name):return s.b.node(name,s.mesh())
    # plates
    def fp(s,P,y0,y1,m,holes=(),bev=.0012,seg=1):return s.add(plate(s.b,P,-y1,-y0,m,holes,bev,seg),MF)        # P=(x,z)
    def sp(s,P,x0,x1,m,holes=(),bev=.0012,seg=1):return s.add(plate(s.b,P,x0,x1,m,holes,bev,seg),MS)          # P=(y,z)
    def tp(s,P,z0,z1,m,holes=(),bev=.0012,seg=1):return s.add(plate(s.b,P,z0,z1,m,holes,bev,seg))             # P=(x,y)
    def box(s,x0,x1,y0,y1,z0,z1,m,bev=.002):
        bb=min(bev,.4*min(abs(x1-x0),abs(y1-y0),abs(z1-z0)));P=rect(x0,x1,y0,y1)
        c=bb
        Q=[(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)] if bb>0 else P
        if bb<=0:return s.add(prism(s.b,P,z0,z1,m))
        I=[(x0+2*c,y0+c),(x1-2*c,y0+c),(x1-c,y0+2*c),(x1-c,y1-2*c),(x1-2*c,y1-c),(x0+2*c,y1-c),(x0+c,y1-2*c),(x0+c,y0+2*c)]
        n=8;v=[];lv=[(I,z0),(Q,z0+c),(Q,z1-c),(I,z1)]
        for L,z in lv:v+=[(x,y,z) for x,y in L]
        f=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(3) for i in range(n)]+[list(range(n))[::-1],list(range(3*n,4*n))]
        return s.add(s.b.raw(v,f,m))
    # turned parts: profile (r, d) with d measured along the direction from point p
    def turn(s,p,ax,prof,m,seg=16,ang=35):
        if 8<=seg<=10:ang=max(ang,360/seg+2)
        return s.add(s.b.lathe(prof,m,seg,ang),T(*p)@AX[ax])
    def cyl(s,p,ax,r,h,m,seg=14,bev=.001):
        c=min(bev,r*.4,h*.4);pr=[(0,0),(r-c,0),(r,c),(r,h-c),(r-c,h),(0,h)] if c>0 else [(0,0),(r,0),(r,h),(0,h)];return s.turn(p,ax,pr,m,seg)
    def rod(s,p,q,r,m,seg=8):return s.add(tubem(s.b,[p,q],r,m,seg))
    def ring(s,p,ax,r1,r0,h,m,seg=20,bev=.001):
        c=min(bev,(r1-r0)*.3,h*.3);return s.turn(p,ax,[(r0,0),(r1-c,0),(r1,c),(r1,h-c),(r1-c,h),(r0,h),(r0,0)],m,seg)
    def tube(s,pts,r,m,seg=6):return s.add(tubem(s.b,pts,r,m,seg))
    def gear(s,p,ax,me,a=0):return s.add(me,T(*p)@AX[ax]@Matrix.Rotation(a,4,'Z'))
    def line(s,P,pl,at,up,d=.0075,w=.0016,m='gilt',holes=()):
        """gilt lining on a plate: pl 'f' (x,z outline, at = y), 's' (y,z outline, at = x), 't' (x,y outline, at = z); up = sign of the outward axis"""
        if pl=='f':return s.add(lining(s.b,P,-at,d,w,m,holes,up=-up),MF)
        return s.add(lining(s.b,P,at,d,w,m,holes,up=up),MS if pl=='s' else None)
    # details
    def bolt(s,p,ax,r=.005,m='steel',washer=True):
        k=(round(r,5),m,washer)
        if k not in s.c:
            q=[(s.b.lathe([(r,0),(r,.7*r),(r*.8,.9*r),(0,.9*r)],m,6),Matrix.Translation((0,0,.25*r if washer else 0)))]
            if washer:q.append((s.b.lathe([(1.5*r,0),(1.5*r,.25*r),(.8*r,.25*r)],'brass',8),Matrix()))
            s.c[k]=s.b.join(q)
        return s.add(s.c[k],T(*p)@AX[ax])
    def screw(s,p,ax,r=.004,m='blued'):
        """round cheese head with a slot"""
        k=('s',round(r,5),m)
        if k not in s.c:
            s.c[k]=s.b.join([(s.b.lathe([(r,0),(r,.55*r),(r*.85,.75*r),(0,.75*r)],m,9),Matrix()),(prism(s.b,rect(-r*.85,r*.85,-.13*r,.13*r),.74*r,.80*r,'dark'),Matrix())])
        return s.add(s.c[k],T(*p)@AX[ax])
    def oil(s,p,ax='+z',r=.007,m='brass'):
        k=('o',round(r,5),m)
        if k not in s.c:s.c[k]=s.b.lathe([(0,-.6*r),(.35*r,-.6*r),(.35*r,.1*r),(.95*r,.35*r),(r,1.3*r),(.75*r,1.5*r),(.7*r,1.75*r),(.3*r,2.05*r),(.22*r,2.4*r),(0,2.5*r)],m,10)
        return s.add(s.c[k],T(*p)@AX[ax])
    def nut(s,p,ax,r=.008,h=.006,m='brass'):
        k=('n',round(r,5),round(h,5),m)
        if k not in s.c:
            n=12;P=[(r*(1 if i%2 else .9)*cos(pi*i/n),r*(1 if i%2 else .9)*sin(pi*i/n)) for i in range(2*n)];s.c[k]=prism(s.b,P,0,h,m,.0006)
        return s.add(s.c[k],T(*p)@AX[ax])
    def spring(s,p,ax,r,L,turns,wire,m='steel',per=9,seg=5):return s.add(tubem(s.b,helix(r,L,turns,per),wire,m,seg),T(*p)@AX[ax])
    def bar(s,p,q,w,t,m,n=None,up=(0,1,0),bev=.0008):
        """flat bar from p to q, width w across, thickness t along `up`"""
        p,q,up=Vector(p),Vector(q),Vector(up);d=(q-p);L=d.length;d.normalize();z=(up-d*up.dot(d)).normalized();y=z.cross(d)
        M=Matrix((( d.x,y.x,z.x,p.x),(d.y,y.y,z.y,p.y),(d.z,y.z,z.z,p.z),(0,0,0,1)))
        return s.add(prism(s.b,rect(0,L,-w/2,w/2),-t/2,t/2,m,bev),M)

def gearout(T,mod,x=0.,add=1.,ded=1.25,pa=20,thick=.97,nf=5,teeth=None,uc=0.):
    """involute outline with profile shift x (tooth 0 on +x)"""
    p=pa*RAD;rp=mod*T/2;rb=rp*cos(p);inv=lambda a:tan(a)-a
    ra=rp+mod*(add+x);rf=rp-mod*(ded-x);ha=(pi/2*thick+2*x*tan(p))/T+inv(p);psi=lambda r:ha-inv(math.acos(min(1,rb/r)));pts=[]
    r0=max(rb,rf+.2*mod)
    for k in range(T):
        c=2*pi*k/T
        if teeth is not None and k not in teeth:
            pts+=[(rf*cos(c-pi/T+2*pi/T*(q+.5)/4),rf*sin(c-pi/T+2*pi/T*(q+.5)/4)) for q in range(4)];continue
        rs=[r0+(ra-r0)*(i/(nf-1))**.8 for i in range(nf)];fl=[(r,max(.004,psi(r))) for r in rs];g=.22*mod/rf
        lo=[(rf,(fl[0][1]+(g if rb<=rf+.2*mod else g*.5))*(1-uc))]+([(rf+.2*mod,psi(rb)*(1-uc))] if rb>rf+.2*mod+1e-6 else [])   # uc: undercut below the base circle
        q=[(r,c-h) for r,h in lo+fl]+[(r,c+h) for r,h in (lo+fl)[::-1]]
        pts+=[(r*cos(a),r*sin(a)) for r,a in q]
    return pts
def gear2(b,T,mod,w,m,bore,arms=0,hub=0,x=0.,teeth=None,bev=.0005,rim=2.4,**k):
    o=gearout(T,mod,x,teeth=teeth,**k);hs=[circ(bore,16)]
    if arms:
        r1=mod*T/2-mod*(1.25-x)-rim*mod;sw=max(mod*1.6,.045*mod*T/2)
        for q in range(arms):
            a0=360*q/arms;a1=360*(q+1)/arms;d1=sw/2/r1/RAD;d0=min(.45*360/arms,sw/2/hub/RAD);n=max(4,int((a1-a0)/8));hs.append(arc((0,0),r1,a0+d1,a1-d1,n)+arc((0,0),hub,a1-d0,a0+d0,max(2,n//2)))
    return plate(b,o,-w/2,w/2,m,hs,bev)
