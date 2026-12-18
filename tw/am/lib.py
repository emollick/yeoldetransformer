# Shared Blender library for the Answering Machine. z up, metres. All gear geometry is true involute.
import bpy,bmesh,math,numpy as np
from mathutils import Vector,Matrix,Quaternion
pi=math.pi
PAL=dict( # linear-ish sRGB base colours, metallic, roughness
 brass=((.83,.56,.21),1,.22),gilt=((.95,.68,.28),1,.16),bronze=((.50,.27,.12),1,.32),copper=((.86,.38,.22),1,.2),
 steel=((.62,.64,.67),1,.22),blued=((.035,.07,.30),1,.2),dark=((.10,.10,.11),1,.35),
 green=((.012,.075,.048),0,.28),enamel=((.86,.83,.74),0,.18),ivory=((.87,.80,.64),0,.35),black=((.012,.012,.014),0,.3),
 ruby=((.55,.005,.02),0,.06),walnut=((.12,.05,.022),0,.38),porcelain=((.92,.92,.90),0,.08),red=((.55,.03,.02),0,.3),
 s0=((.80,.06,.03),0,.6),s1=((.92,.42,.03),0,.6),s2=((.85,.16,.30),0,.6),s3=((.93,.68,.10),0,.6),
 s4=((.03,.13,.62),0,.6),s5=((.0,.42,.46),0,.6),s6=((.28,.10,.55),0,.6),s7=((.03,.42,.16),0,.6),
 cream=((.9,.86,.74),0,.6))
# 24 output cord colours c0..c23 cycle through s0..s7 hues
for i in range(24):
    b=PAL['s%d'%(i%8)][0];k=1 if i<8 else (.7 if i<16 else .5);PAL['c%d'%i]=(tuple(min(1,x*k+(.25*(1-k))) for x in b),0,.6)
PAL['W.lamp']=((.9,.55,.2),0,.2);PAL['W.glass']=((.10,.045,.030),0,.08);PAL['W.wood']=((.115,.036,.014),0,.30);PAL['W.ochre']=((.56,.30,.045),0,.24);PAL['W.paper']=((.93,.90,.80),0,.7);PAL['W.chip']=((.95,.66,.24),1,.22);PAL['W.blue']=((.013,.060,.36),0,.22)
def mat(n):
    m=bpy.data.materials.get(n)
    if m:return m
    c,me,ro=PAL[n];m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=me;b.inputs['Roughness'].default_value=ro
    if n in('enamel','green','porcelain','black'):b.inputs['Coat Weight'].default_value=.5
    m.diffuse_color=(*c,1);return m
class B:
    """Builder for one station. Names are prefixed 'A.' etc."""
    def __init__(s,pre):
        s.pre=pre;s.col=bpy.data.collections.new(pre);bpy.context.scene.collection.children.link(s.col);s.n=0
    # --- meshes (return bpy mesh data; build around local origin) ---
    def _me(s,bm,m,smooth=True,ang=35):
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        s.n+=1;me=bpy.data.meshes.new(f'{s.pre}.m{s.n}')
        for f in bm.faces:f.smooth=smooth
        a=math.radians(ang)
        for e in bm.edges:
            if len(e.link_faces)==2 and e.calc_face_angle(0)>a:e.smooth=False
        bm.to_mesh(me);bm.free();me.materials.append(mat(m));return me
    def raw(s,v,f,m,ang=35):
        bm=bmesh.new();vs=[bm.verts.new(p) for p in v]
        for q in f:
            try:bm.faces.new([vs[i] for i in q])
            except ValueError:pass
        return s._me(bm,m,True,ang)
    def extrude(s,outer,h,m,holes=(),bevel=.0,z0=None):
        """outer: closed 2D loop [(x,y)]; holes: list of loops. Extruded along z, centred (or from z0)."""
        bm=bmesh.new();z=-h/2 if z0 is None else z0;ed=[]
        for lp in [outer,*holes]:
            vs=[bm.verts.new((x,y,z)) for x,y in lp]
            ed+=[bm.edges.new((vs[i],vs[(i+1)%len(vs)])) for i in range(len(vs))]
        bmesh.ops.triangle_fill(bm,use_beauty=True,use_dissolve=False,edges=ed)
        g=bmesh.ops.extrude_face_region(bm,geom=bm.faces[:])
        bmesh.ops.translate(bm,vec=(0,0,h),verts=[e for e in g['geom'] if isinstance(e,bmesh.types.BMVert)])
        if bevel:
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
            es=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>1.2 and abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6]
            bmesh.ops.bevel(bm,geom=es,offset=bevel,segments=2,affect='EDGES',profile=.6)
        return s._me(bm,m)
    def box(s,x,y,z,m,bevel=.003):
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(x,y,z),verts=bm.verts)
        if bevel:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bevel,.45*min(x,y,z)),segments=2,affect='EDGES')
        return s._me(bm,m)
    def lathe(s,prof,m,seg=40,ang=35):
        """prof: [(r,z)] revolved about z (open or closed profile; r=0 closes)."""
        v=[];f=[];n=len(prof)
        for k in range(seg):
            a=2*pi*k/seg
            for r,z in prof:v.append((r*math.cos(a),r*math.sin(a),z))
        for k in range(seg):
            for i in range(n-1):
                a,b=k*n+i,((k+1)%seg)*n+i;f.append((a,b,b+1,a+1))
        bm=bmesh.new();vs=[bm.verts.new(p) for p in v]
        for q in f:bm.faces.new([vs[i] for i in q])
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-7);return s._me(bm,m,True,ang)
    def cyl(s,r,h,m,seg=28,bevel=.0015,z0=None):
        z=-h/2 if z0 is None else z0;b=min(bevel,r*.4,h*.4);return s.lathe([(0,z),(r-b,z),(r,z+b),(r,z+h-b),(r-b,z+h),(0,z+h)],m,seg)
    def ring(s,r1,r0,h,m,seg=40,bevel=.0015):
        b=min(bevel,(r1-r0)*.3,h*.3);z=h/2;return s.lathe([(r0,-z),(r1-b,-z),(r1,-z+b),(r1,z-b),(r1-b,z),(r0,z),(r0,-z)],m,seg)
    def pulley(s,r,w,m,bore=.004,seg=32,rim=None):
        """grooved sheave, axis z; cord centreline rides at radius r"""
        R=r+(rim or r*.25);g=r-.0015;z=w/2;return s.lathe([(bore,-z*.7),(R*.8,-z*.7),(R*.86,-z),(R,-z*.9),(g,0),(R,z*.9),(R*.86,z),(R*.8,z*.7),(bore,z*.7),(bore,-z*.7)],m,seg)
    def sphere(s,r,m,seg=20):
        return s.lathe([(r*math.sin(pi*i/12)*(0 if i in(0,12) else 1),-r*math.cos(pi*i/12)) for i in range(13)],m,seg)
    def gear(s,mod,T,w,m,bore=.01,spokes=0,hub=0,teeth=None,pa=20,internal=False,rim=2.2):
        """involute spur gear axis z, pitch radius mod*T/2. A tooth is centred on +x (angle 0). teeth: set/range of tooth indices present (mutilated gear; others blank at root... a locking radius = root)."""
        rp=mod*T/2;rb=rp*math.cos(math.radians(pa));ra=rp+mod;rf=max(rp-1.25*mod,bore*1.15);inv=lambda a:math.tan(a)-a
        ha=pi/(2*T)*.97+inv(math.radians(pa));pts=[]
        for k in range(T):
            c=2*pi*k/T
            if teeth is not None and k not in teeth:
                for q in range(6):pts.append((rf,c-pi/T+2*pi/T*(q+.5)/6))
                continue
            rs=np.linspace(max(rb,rf),ra,5);fl=[(r,ha-inv(math.acos(min(1,rb/r)))) for r in rs]
            pts.append((rf,c-ha if rf<rb else c-fl[0][1]-.15*pi/T));
            for r,h in fl:pts.append((r,c-h))
            for r,h in fl[::-1]:pts.append((r,c+h))
            pts.append((rf,c+ha if rf<rb else c+fl[0][1]+.15*pi/T))
        out=[(r*math.cos(a),r*math.sin(a)) for r,a in pts]
        circ=lambda r,n=24:[(r*math.cos(2*pi*i/n),r*math.sin(2*pi*i/n)) for i in range(n)]
        holes=[circ(bore)]
        if spokes:
            r1=rf-rim*mod;r0=max(hub,bore*2.1);sw=max(mod*1.6,.05*rp)
            if r1>r0*1.25:
                for k in range(spokes):
                    a0=2*pi*k/spokes;a1=2*pi*(k+1)/spokes;L=[]
                    d0,d1=math.asin(min(.9,sw/2/r0)),math.asin(sw/2/r1)
                    for i in range(9):a=a0+d1+(a1-a0-2*d1)*i/8;L.append((r1*math.cos(a),r1*math.sin(a)))
                    for i in range(5):a=a1-d0-(a1-a0-2*d0)*i/4;L.append((r0*math.cos(a),r0*math.sin(a)))
                    holes.append(L)
        return s.extrude(out,w,m,holes,bevel=min(.0012,mod*.12))
    def rack(s,mod,T,w,h,m):
        """rack along +x, teeth pointing +y, pitch line y=0, tooth 0 centred at x=0"""
        p=pi*mod;t=math.tan(math.radians(20));o=[]
        for k in range(T):
            c=k*p;o+=[(c-p/4-1.25*mod*t,-1.25*mod),(c-p/4+mod*t,mod),(c+p/4-mod*t,mod),(c+p/4+1.25*mod*t,-1.25*mod)]
        o+=[((T-.5)*p,-1.25*mod),((T-.5)*p,-h),(-.5*p,-h),(-.5*p,-1.25*mod)];return s.extrude(o[::-1],w,m,bevel=min(.0008,mod*.1))
    def bevel(s,mod,T,T2,face,m,bore=.01):
        """straight bevel gear, shafts at 90 deg, mates with a T2 gear. axis z, cone apex at origin (+z direction is toward apex; body at negative z). tooth centred on +x."""
        rp=mod*T/2;d=math.atan2(T,T2);Ro=rp/math.sin(d);pts=[];pa=math.radians(20);n=0
        prof=[(-1.25,.62),(-.4,.56),(0,.5),(.5,.36),(1,.2)]
        ring=[]
        for k in range(T):
            c=2*pi*k/T;
            for dh,ht in prof:ring.append((dh,c-ht*pi/T))
            for dh,ht in prof[::-1]:ring.append((dh,c+ht*pi/T))
        v=[];N=len(ring)
        for sc in (1,(Ro-face)/Ro):
            for dh,a in ring:
                r=(rp+dh*mod*math.cos(d))*sc;z=-(Ro*math.cos(d)-dh*mod*math.sin(d))*sc;v.append((r*math.cos(a),r*math.sin(a),z))
        f=[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
        zb=min(p[2] for p in v)-mod;zt=max(p[2] for p in v)
        v+= [(bore*math.cos(2*pi*i/N),bore*math.sin(2*pi*i/N),zb) for i in range(N)];v+=[(bore*math.cos(2*pi*i/N),bore*math.sin(2*pi*i/N),zt) for i in range(N)]
        f+=[(i,2*N+i,2*N+(i+1)%N,(i+1)%N) for i in range(N)]+[(N+i,N+(i+1)%N,3*N+(i+1)%N,3*N+i) for i in range(N)]+[(2*N+i,3*N+i,3*N+(i+1)%N,2*N+(i+1)%N) for i in range(N)]
        return s.raw(v,f,m,30)
    def worm(s,r,lead,L,m,starts=1,depth=.006,seg=24):
        """worm axis z, pitch radius r"""
        v=[];f=[];nz=int(L/lead*starts*8)*1
        nz=max(nz,24)
        for i in range(nz+1):
            z=-L/2+L*i/nz
            for k in range(seg):
                a=2*pi*k/seg;ph=((z/lead-a/(2*pi))*1)%1*1.0;x=abs(((z/lead-a/(2*pi))*starts)%1-.5)*2
                rr=r+depth*max(-1,min(1,(.5-x)*3.2));v.append((rr*math.cos(a),rr*math.sin(a),z))
        for i in range(nz):
            for k in range(seg):a=i*seg+k;b=i*seg+(k+1)%seg;f.append((a,b,b+seg,a+seg))
        f.append(list(range(seg)));f.append(list(range(nz*seg,nz*seg+seg)));return s.raw(v,f,m,40)
    def cam(s,fn,w,m,bore=.012,seg=120,holes=()):
        """plate cam: fn(angle)->radius"""
        o=[(fn(2*pi*i/seg)*math.cos(2*pi*i/seg),fn(2*pi*i/seg)*math.sin(2*pi*i/seg)) for i in range(seg)]
        return s.extrude(o,w,m,[[(bore*math.cos(2*pi*i/20),bore*math.sin(2*pi*i/20)) for i in range(20)],*holes],bevel=.0015)
    def bar(s,pts,w,h,m,hole=.004):
        """flat link: capsule chain through 2D pts with round eyes; width w thickness h. (2 pts = simple link)"""
        a,b=np.array(pts[0]),np.array(pts[-1]);d=(b-a)/np.linalg.norm(b-a);nrm=np.array((-d[1],d[0]));o=[];th=math.atan2(d[1],d[0])
        for i in range(13):q=th+pi/2+pi*i/12;o.append(tuple(a+w/2*np.array((math.cos(q),math.sin(q)))))
        for i in range(13):q=th-pi/2+pi*i/12;o.append(tuple(b+w/2*np.array((math.cos(q),math.sin(q)))))
        hs=[[(p[0]+hole*math.cos(2*pi*i/14),p[1]+hole*math.sin(2*pi*i/14)) for i in range(14)] for p in pts] if hole else []
        return s.extrude(o,h,m,hs,bevel=min(.0012,h*.2))
    def tube(s,pts,r,m,seg=8,closed=False):
        pts=[Vector(p) for p in pts];v=[];f=[];n=len(pts);up=None
        for i,p in enumerate(pts):
            t=((pts[(i+1)%n] if (closed or i<n-1) else p)-(pts[i-1] if (closed or i>0) else p)).normalized()
            if up is None:up=t.orthogonal().normalized()
            up=(up-t*up.dot(t)).normalized();w=t.cross(up)
            for k in range(seg):a=2*pi*k/seg;v.append(tuple(p+(up*math.cos(a)+w*math.sin(a))*r))
        for i in range(n if closed else n-1):
            for k in range(seg):a=i*seg+k;b=i*seg+(k+1)%seg;c=((i+1)%n)*seg;f.append((a,b,c+(k+1)%seg,c+k))
        if not closed:f+=[list(range(seg)),list(range((n-1)*seg,n*seg))]
        return s.raw(v,f,m,40)
    def spring(s,r,L,turns,wire,m):
        return s.tube([(r*math.cos(2*pi*turns*i/(turns*16)),r*math.sin(2*pi*turns*i/(turns*16)),-L/2+L*i/(turns*16)) for i in range(int(turns*16)+1)],wire,m,6)
    def spiral(s,r0,r1,turns,wire,m):
        n=int(turns*28);return s.tube([((r0+(r1-r0)*i/n)*math.cos(2*pi*turns*i/n),(r0+(r1-r0)*i/n)*math.sin(2*pi*turns*i/n),0) for i in range(n+1)],wire,m,6)
    def text(s,txt,size,depth,m,align='CENTER',font=None):
        """3D text in xy plane facing +z"""
        cu=bpy.data.curves.new('t','FONT');cu.body=txt;cu.size=size;cu.extrude=depth/2;cu.align_x=align;cu.align_y='CENTER';cu.resolution_u=4
        if font:cu.font=bpy.data.fonts.load(font,check_existing=True)
        o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get()
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o);s.n+=1;me.name=f'{s.pre}.t{s.n}';me.materials.clear();me.materials.append(mat(m));return me
    def join(s,parts):
        """merge [(mesh, Matrix or (loc,rot_euler) )] into one mesh keeping materials"""
        bm=bmesh.new();mats=[];
        for me,M in parts:
            if not isinstance(M,Matrix):M=xf(*M)
            idx=[]
            for x in me.materials:
                if x not in mats:mats.append(x)
                idx.append(mats.index(x))
            n0=len(bm.faces);v0=len(bm.verts);bm.from_mesh(me);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
            bmesh.ops.transform(bm,matrix=M,verts=bm.verts[v0:])
            for f in bm.faces[n0:]:f.material_index=idx[f.material_index] if f.material_index<len(idx) else 0
        s.n+=1;me=bpy.data.meshes.new(f'{s.pre}.j{s.n}');bm.to_mesh(me);bm.free()
        for x in mats:me.materials.append(x)
        return me
    # --- placing ---
    def put(s,me,loc=(0,0,0),rot=(0,0,0),name=None):
        """static object (rot = euler XYZ radians, or Quaternion/Matrix)"""
        s.n+=1;o=bpy.data.objects.new(name or f'{s.pre}.st{s.n}',me);s.col.objects.link(o)
        o.matrix_world=rot if isinstance(rot,Matrix) else (Matrix.Translation(loc)@rot.to_matrix().to_4x4() if isinstance(rot,Quaternion) else xf(loc,rot));return o
    def node(s,name,me):
        """moving object, world transform supplied every frame by the station's JS under this exact name (give full name e.g. 'A.comb')"""
        assert name.startswith(s.pre+'.');o=bpy.data.objects.new(name,me);s.col.objects.link(o);o['mv']=1;return o
def xf(loc,rot=(0,0,0)):
    from mathutils import Euler
    return Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4()
# rotations taking local z axis to world axis
ZtoX=(0,pi/2,0);ZtoY=(-pi/2,0,0)
