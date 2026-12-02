# E_float.py : is every part of station E held?  connectivity of all shells (overlap or gap < 0.45 mm) down to the floor at one instant.  ../ve/bin/python E_float.py [--st E,D,F] cyc:t ...
import sys,os,collections,time;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy,scene
from mathutils.bvhtree import BVHTree
a=sys.argv[1:];st=['E']
if a and a[0]=='--st':st=a[1].split(',');a=a[2:]
scene.fresh();scene.build(st)
def islands(me):
    par=list(range(len(me.vertices)))
    def f(i):
        while par[i]!=i:par[i]=par[par[i]];i=par[i]
        return i
    for e in me.edges:
        x,y=f(e.vertices[0]),f(e.vertices[1])
        if x!=y:par[x]=y
    d=collections.defaultdict(list)
    for i in range(len(par)):d[f(i)].append(i)
    return d
cache={}
def shells(me):
    if me.name not in cache:
        me.calc_loop_triangles();who={i:k for k,L in islands(me).items() for i in L};tr=collections.defaultdict(list);mi={}
        for q in me.loop_triangles:k=who[q.vertices[0]];tr[k].append(tuple(q.vertices));mi[k]=q.material_index
        cache[me.name]=[(F,me.materials[mi[k]].name if me.materials else '') for k,F in tr.items()]
    return cache[me.name]
for ct in (a or ['6:20.1']):
    t0=time.time();cyc,t=ct.split(':');fr=scene.getframe(st,int(cyc),float(t));scene.apply(fr);bpy.context.view_layer.update();E=[]
    for o in bpy.data.objects:
        if o.type!='MESH' or o.hide_render:continue
        W=o.matrix_world;P=[W@v.co for v in o.data.vertices]
        for F,mt in shells(o.data):
            if o.name[0]!='E' and False:continue
            used=sorted({i for f in F for i in f});mp={i:n for n,i in enumerate(used)};E.append((o.name,mt,[P[i] for i in used],[tuple(mp[i] for i in f) for f in F]))
    for n,c in fr['cords'].items():
        import math
        from mathutils import Vector
        V=[];Fc=[];r=c['r'];p=[Vector(x) for x in c['p']]
        for i,q in enumerate(p):
            d=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized();u=d.orthogonal().normalized();w=d.cross(u)
            V+=[q+r*(u*math.cos(k*math.pi/3)+w*math.sin(k*math.pi/3)) for k in range(6)]
        for i in range(len(p)-1):
            for k in range(6):A_=i*6+k;B_=i*6+(k+1)%6;Fc+=[(A_,B_,B_+6),(A_,B_+6,A_+6)]
        E.append(('cord.'+n,'',V,Fc))
    bb=lambda P:(min(p.x for p in P),min(p.y for p in P),min(p.z for p in P),max(p.x for p in P),max(p.y for p in P),max(p.z for p in P))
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
    for k,i in enumerate(o):
        for j in o[k+1:]:
            if B[j][0]>B[i][3]+g:break
            if any(B[i][q]>B[j][q+3]+g or B[j][q]>B[i][q+3]+g for q in(1,2)):continue
            if f(i)==f(j):continue
            ok=bool(tree(i).overlap(tree(j)))
            if not ok:
                for x,y in((i,j),(j,i)):
                    for v in E[x][2]:
                        if any(v[q]<B[y][q]-g or v[q]>B[y][q+3]+g for q in range(3)):continue
                        if tree(y).find_nearest(v,g)[0] is not None:ok=True;break
                    if ok:break
            if ok:par[f(i)]=f(j)
    comp=collections.defaultdict(list)
    for i in range(len(E)):comp[f(i)].append(i)
    print('---',ct,'shells',len(E),'components',len(comp),round(time.time()-t0),'s')
    for r,L in sorted(comp.items(),key=lambda e:-len(e[1])):
        if r==f(FL):print('held by the floor:',len(L));continue
        c=collections.Counter(E[i][0] for i in L)
        if not any(n.startswith('E') for n in c):continue
        print('LOOSE',len(L),'shells',list(c.items())[:4],{E[i][1] for i in L},'bbox',[round(min(B[i][q] for i in L),3) for q in range(3)],[round(max(B[i][q] for i in L),3) for q in (3,4,5)])
