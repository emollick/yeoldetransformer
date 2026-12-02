# B_float.py : is every shell of station B held?  Connectivity (overlap, or gap below tol) of all loose shells, cords included, down to the floor at given frames.
#   ../ve/bin/python B_float.py 6:8.7 6:0.3 [tol=.0005]
import bpy,sys,os,collections,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import scene
from mathutils import Vector
from mathutils.bvhtree import BVHTree
tol=.0005;fr=[a for a in sys.argv[1:] if ':' in a] or ['6:8.7']
for a in sys.argv[1:]:
    if a.startswith('tol='):tol=float(a[4:])
scene.fresh();scene.build(['B'])
EXT=('B.gdb','B.gdh','B.ccam','B.rcam')                                  # sit on F's shafts
def islands(me):
    n=len(me.vertices);p=list(range(n))
    def f(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for e in me.edges:
        a,b=f(e.vertices[0]),f(e.vertices[1])
        if a!=b:p[a]=b
    me.calc_loop_triangles();d=collections.defaultdict(list)
    for t in me.loop_triangles:d[f(t.vertices[0])].append(tuple(t.vertices))
    return list(d.values())
cache={}
for q in fr:
    cyc,t=q.split(':');f_=scene.getframe(['B'],int(cyc),float(t));scene.apply(f_);bpy.context.view_layer.update()
    E=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or not o.name.startswith('B.'):continue
        me=o.data
        if me.name not in cache:
            co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);cache[me.name]=(co.reshape(-1,3),islands(me),[m.name for m in me.materials])
        co,isl,mats=cache[me.name];M=np.array(o.matrix_world);P=co@M[:3,:3].T+M[:3,3]
        for k,F in enumerate(isl):
            u=sorted({i for f in F for i in f});mp={i:n for n,i in enumerate(u)};V=P[u];E.append((o.name,V,[tuple(mp[i] for i in f) for f in F]))
    C=[]
    for n,c in f_['cords'].items():
        p=np.array(c['p']);L=[]
        for x,y in zip(p[:-1],p[1:]):
            m=max(1,int(np.linalg.norm(y-x)/.0015));L+=[x+(y-x)*k/m for k in range(m)]
        L.append(p[-1]);C.append((n,np.array(L),c['r']))
    N=len(E);lo=np.array([e[1].min(0) for e in E]);hi=np.array([e[1].max(0) for e in E]);T=[None]*N
    def tree(i):
        if T[i] is None:T[i]=BVHTree.FromPolygons(E[i][1].tolist(),E[i][2],all_triangles=True)
        return T[i]
    par=list(range(N+len(C)+1));FL=N+len(C)
    def f(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    for i in range(N):
        if lo[i][2]<.0005 or E[i][0].startswith(EXT):par[f(i)]=f(FL)
    def near(i,j):
        for x,y in((i,j),(j,i)):
            V=E[x][1];m=np.all((V>=lo[y]-tol)&(V<=hi[y]+tol),1)
            for v in V[m]:
                if tree(y).find_nearest(Vector(v),tol)[0] is not None:return True
        return False
    o=np.argsort(lo[:,0])
    for a,i in enumerate(o):
        for j in o[a+1:]:
            if lo[j][0]>hi[i][0]+tol:break
            if f(i)==f(j) or np.any(lo[i][1:]>hi[j][1:]+tol) or np.any(lo[j][1:]>hi[i][1:]+tol):continue
            if tree(i).overlap(tree(j)) or near(i,j):par[f(i)]=f(j)
    for k,(n,P,r) in enumerate(C):
        l,h=P.min(0)-r-tol,P.max(0)+r+tol
        for i in np.where(np.all(lo<=h,1)&np.all(hi>=l,1))[0]:
            if f(i)==f(N+k):continue
            m=np.all((P>=lo[i]-r-tol)&(P<=hi[i]+r+tol),1)
            for v in P[m]:
                if tree(i).find_nearest(Vector(v),r+tol)[0] is not None:par[f(i)]=f(N+k);break
    G=collections.defaultdict(list)
    for i in range(N):
        if f(i)!=f(FL):G[f(i)].append(i)
    print(f'frame {q}: shells {N}, floating groups {len(G)}')
    for g,l in sorted(G.items(),key=lambda e:-len(e[1])):
        a=np.min([lo[i] for i in l],0);b=np.max([hi[i] for i in l],0);print('   ',len(l),sorted(set(E[i][0] for i in l))[:6],'box',a.round(4).tolist(),b.round(4).tolist())
