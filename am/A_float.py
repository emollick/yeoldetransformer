# A_float.py : is every part held?  connectivity of the meshes of station A (overlap or gap < 0.45 mm) down to the floor, at one instant
import sys,os,re,collections;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy,scene,lib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
cyc,t=(sys.argv[1] if len(sys.argv)>1 else '6:1.7').split(':');cyc=int(cyc);t=float(t)
scene.fresh();m=__import__('st_A');m.build(lib.B('A'))
fr=scene.getframe(['A'],cyc,t);scene.apply(fr);bpy.context.view_layer.update()
import bmesh
def islands(me):
    """vertex index lists of the connected shells"""
    par=list(range(len(me.vertices)))
    def f(i):
        while par[i]!=i:par[i]=par[par[i]];i=par[i]
        return i
    for e in me.edges:
        a,b=f(e.vertices[0]),f(e.vertices[1])
        if a!=b:par[a]=b
    d=collections.defaultdict(list)
    for i in range(len(par)):d[f(i)].append(i)
    return list(d.values())
E=[];cache={}
for o in bpy.data.objects:
    if o.type!='MESH' or not o.name.startswith('A.'):continue
    me=o.data
    if me.name not in cache:
        me.calc_loop_triangles();isl=islands(me);who={}
        for k,L in enumerate(isl):
            for i in L:who[i]=k
        tr=collections.defaultdict(list)
        for q in me.loop_triangles:tr[who[q.vertices[0]]].append(tuple(q.vertices))
        cache[me.name]=[(tr[k],) for k in range(len(isl)) if tr[k]]
    W=o.matrix_world;P=[W@v.co for v in me.vertices]
    for k,(F,) in enumerate(cache[me.name]):
        used=sorted({i for f in F for i in f});mp={i:n for n,i in enumerate(used)};V=[P[i] for i in used]
        # text / tick marks (open flat shells) are not parts
        mt=me.materials[0].name if me.materials else ''
        E.append((o.name,k,V,[tuple(mp[i] for i in f) for f in F]))
def bb(P):return (min(p.x for p in P),min(p.y for p in P),min(p.z for p in P),max(p.x for p in P),max(p.y for p in P),max(p.z for p in P))
B=[bb(e[2]) for e in E];TR=[None]*len(E)
def tree(i):
    if TR[i] is None:TR[i]=BVHTree.FromPolygons(E[i][2],E[i][3],all_triangles=True)
    return TR[i]
par=list(range(len(E)+1));FL=len(E)
def f(i):
    while par[i]!=i:par[i]=par[par[i]];i=par[i]
    return i
g=.00045
for i,b in enumerate(B):
    if b[2]<.0005:par[f(i)]=f(FL)
o=sorted(range(len(E)),key=lambda i:B[i][0])
for a,i in enumerate(o):
    for j in o[a+1:]:
        if B[j][0]>B[i][3]+g:break
        if f(i)==f(j):continue
        if any(B[i][q]>B[j][q+3]+g or B[j][q]>B[i][q+3]+g for q in(1,2)):continue
        ok=bool(tree(i).overlap(tree(j)))
        if not ok:
            for x,y in((i,j),(j,i)):
                for v in E[x][2]:
                    if any(v[q]<B[y][q]-g or v[q]>B[y][q+3]+g for q in range(3)):continue
                    if tree(y).find_nearest(v,g)[0] is not None:ok=True;break
                if ok:break
            if not ok: # contained shell (e.g. shaft inside a bore larger than the gap)
                pass
        if ok:par[f(i)]=f(j)
comp=collections.defaultdict(list)
for i in range(len(E)):comp[f(i)].append(i)
print('shells',len(E),'components',len(comp))
for r,L in comp.items():
    if r==f(FL):print('held by the floor:',len(L));continue
    c=collections.Counter(E[i][0] for i in L);z=B[L[0]];print('LOOSE',len(L),'shells',list(c.items())[:5],'bbox',[round(x,3) for x in (min(B[i][0] for i in L),min(B[i][1] for i in L),min(B[i][2] for i in L),max(B[i][3] for i in L),max(B[i][4] for i in L),max(B[i][5] for i in L))],E[L[0]][1],len(E[L[0]][2]))
