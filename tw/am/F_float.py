# F_float.py : every static part of F must hang together down to the floor, every moving part must touch something. ../ve/bin/python F_float.py "6:8.3" [tol]
import sys,os,math;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy,scene,numpy as np
from mathutils.bvhtree import BVHTree
fr=sys.argv[1] if len(sys.argv)>1 else '6:8.3';tol=float(sys.argv[2]) if len(sys.argv)>2 else .0008
sts=['F'];scene.fresh();scene.build(sts);cyc,t=fr.split(':');f=scene.getframe(sts,int(cyc),float(t));scene.apply(f);bpy.context.view_layer.update()
D={}
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    me=o.data;me.calc_loop_triangles();co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);M=np.array(o.matrix_world);P=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    tr=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',tr);D[o.name]=(P,tr.reshape(-1,3),P.min(0),P.max(0))
N=sorted(D);B={}
def bvh(n):
    if n not in B:B[n]=BVHTree.FromPolygons(D[n][0].tolist(),D[n][1].tolist())
    return B[n]
def touch(x,y):
    if (np.maximum(D[x][2],D[y][2])>np.minimum(D[x][3],D[y][3])+tol).any():return False
    if bvh(x).overlap(bvh(y)):return True
    if len(D[x][0])>len(D[y][0]):x,y=y,x
    lo,hi=D[y][2]-tol,D[y][3]+tol
    for p in D[x][0]:
        if (p<lo).any() or (p>hi).any():continue
        r=bvh(y).find_nearest(p.tolist(),tol)
        if r[0] is not None:return True
    lo,hi=D[x][2]-tol,D[x][3]+tol
    for p in D[y][0]:
        if (p<lo).any() or (p>hi).any():continue
        r=bvh(x).find_nearest(p.tolist(),tol)
        if r[0] is not None:return True
    return False
st=[n for n in N if n.startswith('F.st')];par={n:n for n in st+['floor']}
def find(a):
    while par[a]!=a:par[a]=par[par[a]];a=par[a]
    return a
for n in st:
    if D[n][2][2]<.0015:par[find(n)]=find('floor')
for i,x in enumerate(st):
    for y in st[i+1:]:
        if find(x)!=find(y) and touch(x,y):par[find(x)]=find(y)
G={}
for n in st:G.setdefault(find(n),[]).append(n)
fl=find('floor');k=0
for r,l in G.items():
    if r==fl:continue
    k+=1;lo=np.min([D[n][2] for n in l],0);hi=np.max([D[n][3] for n in l],0);print('FLOATING static group',len(l),l[:5],'box',lo.round(3).tolist(),hi.round(3).tolist())
print('static parts',len(st),'floating groups',k)
mv=[n for n in N if n.startswith('F.') and not n.startswith('F.st')];bad=0
for x in mv:
    if x.startswith('F.ch'):continue
    if not any(y!=x and touch(x,y) for y in N):bad+=1;print('moving part touches nothing:',x,D[x][2].round(3).tolist(),D[x][3].round(3).tolist())
print('moving',len(mv),'untouched',bad)
v={};[v.setdefault(o.data.name,len(o.data.vertices)) for o in bpy.context.scene.objects if o.type=='MESH'];print('unique verts',sum(v.values()),'meshes',len(v),'objects',len(N))

# every moving node must be one piece: its loose shells have to touch each other
def shells(me):
    n=len(me.vertices);p=list(range(n))
    def f(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for e in me.edges:
        a,b_=f(e.vertices[0]),f(e.vertices[1])
        if a!=b_:p[a]=b_
    g={}
    for t in me.loop_triangles:g.setdefault(f(t.vertices[0]),[]).append(tuple(t.vertices))
    return list(g.values())
def near(A,B_):
    (va,ta,lo,hi,bv),(vb,tb,lo2,hi2,bw)=A,B_
    if (np.maximum(lo,lo2)>np.minimum(hi,hi2)+tol).any():return False
    if bv.overlap(bw):return True
    for p in va:
        if (p<lo2-tol).any() or (p>hi2+tol).any():continue
        if bw.find_nearest(p.tolist(),tol)[0] is not None:return True
    for p in vb:
        if (p<lo-tol).any() or (p>hi+tol).any():continue
        if bv.find_nearest(p.tolist(),tol)[0] is not None:return True
    return False
done=set();nb=0
for o in bpy.context.scene.objects:
    if o.type!='MESH' or not o.name.startswith('F.') or o.data.name in done:continue
    done.add(o.data.name);me=o.data;me.calc_loop_triangles();co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);P=co.reshape(-1,3);S=[]
    for tl in shells(me):
        u=sorted({i for t in tl for i in t});ix={i:k for k,i in enumerate(u)};va=P[u];S.append((va,[tuple(ix[i] for i in t) for t in tl],va.min(0),va.max(0),BVHTree.FromPolygons(va.tolist(),[tuple(ix[i] for i in t) for t in tl])))
    p=list(range(len(S)))
    def f(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            if f(i)!=f(j) and near(S[i],S[j]):p[f(i)]=f(j)
    cl={}
    for i in range(len(S)):cl.setdefault(f(i),[]).append(i)
    if len(cl)>1:
        nb+=1;big=max(cl.values(),key=lambda l:sum(len(S[i][0]) for i in l));print('LOOSE',o.name,'pieces',len(cl))
        for l in cl.values():
            if l is big:continue
            lo=np.min([S[i][2] for i in l],0);hi=np.max([S[i][3] for i in l],0);print('    local box',lo.round(4).tolist(),hi.round(4).tolist(),'shells',len(l))
print('nodes in several pieces',nb)
