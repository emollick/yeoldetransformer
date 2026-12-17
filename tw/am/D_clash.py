# D_clash.py (copy of C's tool, D_rand.mjs frames) : surface intersections between parts of station D (and optionally others) at given frames.
#   ../ve/bin/python C_clash.py --st C --cyc 6 --t 17.5 [--only lev,pul] [--rand seed]
import bpy,sys,os,json,argparse,re,time,subprocess,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import lib,scene
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a=argparse.ArgumentParser();A=a.add_argument
A('--st',default='C');A('--cyc',type=int,default=6);A('--t',default='17.5');A('--rand',default='');A('--T',default='.6');A('--show',type=int,default=2);A('--stat',action='store_true');A('--eps',type=float,default=0);A('--cross',action='store_true')
a=a.parse_args();st=a.st.split(',');scene.fresh();scene.build(st)
def frame(t):
    if a.rand:return json.loads(subprocess.check_output(['node',H+'/D_rand.mjs',a.rand,str(a.cyc),a.T,str(t)]))
    return scene.getframe(st,a.cyc,t)
grp=lambda n:re.sub(r'(\.[-\d.]+)+$','',n)
tris={}
def polys(me):
    if me.name not in tris:
        me.calc_loop_triangles();tris[me.name]=(np.array([v.co for v in me.vertices]),[tuple(t.vertices) for t in me.loop_triangles])
    return tris[me.name]
for t in a.t.split(','):
    t0=time.time();fr=frame(float(t));scene.apply(fr);bpy.context.view_layer.update()
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.polygons)]
    W={};lo=[];hi=[];names=[]
    for o in obs:
        v,f=polys(o.data);M=np.array(o.matrix_world);w=v@M[:3,:3].T+M[:3,3];W[o.name]=(w,f);lo.append(w.min(0));hi.append(w.max(0));names.append(o.name)
    lo=np.array(lo);hi=np.array(hi);mv=np.array([bool(o.get('mv')) for o in obs]);bv={}
    def tree(i):
        n=names[i]
        if n not in bv:bv[n]=BVHTree.FromPolygons([tuple(p) for p in W[n][0]],W[n][1],all_triangles=True)
        return bv[n]
    res={}
    for i in range(len(obs)):
        if not mv[i] and not a.stat:continue
        j=np.where(np.all(lo<=hi[i],1)&np.all(hi>=lo[i],1))[0]
        for q in j:
            if q==i or (mv[q] and q<i) or (a.stat and not mv[q] and q<i):continue
            if a.cross and names[i][0]==names[q][0]:continue
            ov=tree(i).overlap(tree(q))
            if ov:
                k=tuple(sorted((grp(names[i]),grp(names[q]))))
                # rough depth: bounding box of overlapping triangles
                w,f=W[names[i]];c=np.mean([w[list(f[x])].mean(0) for x,_ in ov[:60]],0)
                res.setdefault(k,[]).append((len(ov),names[i],names[q],[round(float(e),4) for e in c]))
    print(f'--- t={t} ({time.time()-t0:.0f}s) intersecting kinds: {len(res)}')
    for k,v in sorted(res.items(),key=lambda e:-len(e[1])):
        print(f'{k[0]:14s} x {k[1]:14s} {len(v):4d} pairs; e.g.',[ (x[0],x[1],x[2],x[3]) for x in sorted(v,key=lambda e:-e[0])[:a.show]])
    # cords against everything else
    cres={}
    for cn,c in fr['cords'].items():
        P=[];p=np.array(c['p'])
        for x,y in zip(p[:-1],p[1:]):
            L=np.linalg.norm(y-x);n=max(1,int(L/.004));P+=[x+(y-x)*k/n for k in range(n)]
        P=np.array(P);r=c['r'];l=P.min(0)-r;h=P.max(0)+r
        for i in np.where(np.all(lo<=h,1)&np.all(hi>=l,1))[0]:
            m=np.all((P>=lo[i]-r)&(P<=hi[i]+r),1)
            if not m.any():continue
            T=tree(i);best=1
            for x in P[m]:
                q=T.find_nearest(Vector(x),r)
                if q[0] is not None and q[3]<best:best=q[3];w=x
            if best<r-.0004:cres.setdefault((grp(cn),grp(names[i])),[]).append((round(best,5),cn,names[i],[round(float(e),4) for e in w]))
    for k,v in sorted(cres.items(),key=lambda e:-len(e[1])):print(f'cord {k[0]:8s} x {k[1]:12s} {len(v):4d}; worst',sorted(v)[:a.show])
