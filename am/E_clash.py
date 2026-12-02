# E_clash.py : surface intersections between moving parts of station E and everything else (E's statics, other stations), with a penetration depth estimate.
#   ../ve/bin/python E_clash.py [--st E,A,D] --cyc 6 --t 18.6,20.1 [--min .0004] [--stat] [--own E]
import bpy,sys,os,json,argparse,re,time,subprocess,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import lib,scene
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a=argparse.ArgumentParser();A=a.add_argument
A('--st',default='E');A('--cyc',default='6');A('--t',default='20.1');A('--show',type=int,default=2);A('--stat',action='store_true');A('--min',type=float,default=.0004);A('--own',default='E');A('--cross',action='store_true');A('--skip',default='');A('--json',default='')
a=a.parse_args();st=a.st.split(',');scene.fresh();scene.build(st)
def getframe(st,cyc,t):
    if cyc<15:return scene.getframe(st,cyc,t)
    js="import('%s/frame.mjs').then(async F=>{const {Machine}=await import('%s/core.js');const M=new Machine(F.model(),F.VOC),q='IS THE TEA HOT ?'.split(' ').map(x=>F.VOC.indexOf(x));const Ps=M.session(q,{T:.6,startCycle:%d}),S=M.state(Ps[6],%f);S.M=M;process.stdout.write(JSON.stringify(F.frame(M,await F.load(%s),S)))})"%(H,H,cyc-6,t,json.dumps(st))
    return json.loads(subprocess.check_output(['node','--input-type=module','-e',js],cwd=H))
grp=lambda n:re.sub(r'(\.[-\d]+)+$','',n)
tris={}
def polys(me):
    if me.name not in tris:
        me.calc_loop_triangles();tris[me.name]=(np.array([v.co for v in me.vertices]),[tuple(t.vertices) for t in me.loop_triangles])
    return tris[me.name]
skip=set(tuple(sorted(x.split('x'))) for x in a.skip.split(',') if x)
allres={}
for cyc in a.cyc.split(','):
  for t in a.t.split(','):
    t0=time.time();fr=getframe(st,int(cyc),float(t));scene.apply(fr);bpy.context.view_layer.update()
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.polygons) and not o.hide_render]
    W={};lo=[];hi=[];names=[]
    for o in obs:
        v,f=polys(o.data);M=np.array(o.matrix_world);w=v@M[:3,:3].T+M[:3,3];W[o.name]=(w,f);lo.append(w.min(0));hi.append(w.max(0));names.append(o.name)
    lo=np.array(lo);hi=np.array(hi);mv=np.array([bool(o.get('mv')) for o in obs]);bv={}
    def tree(i):
        n=names[i]
        if n not in bv:bv[n]=BVHTree.FromPolygons([tuple(p) for p in W[n][0]],W[n][1],all_triangles=True)
        return bv[n]
    def depth(i,q):
        d=0;wh=None
        for x,y in ((i,q),(q,i)):
            P=W[names[x]][0];m=np.all((P>=lo[y])&(P<=hi[y]),1)
            T=tree(y)
            for p in P[m][:4000]:
                r=T.find_nearest(Vector(p))
                if r[0] is None:continue
                v=Vector(p)-r[0]
                if v.dot(r[1])<0 and r[3]>d:
                    # really inside? cast a ray in a skew direction and count
                    n=0;o=Vector(p);dr=Vector((.3713,.5573,.7427));k=0
                    while k<24:
                        h=T.ray_cast(o,dr)
                        if h[0] is None:break
                        n+=1 if h[1].dot(dr)>0 else -1;k+=1;o=h[0]+dr*1e-6
                    if n>0:d=r[3];wh=p
        return d,wh
    res={}
    for i in range(len(obs)):
        if not mv[i] and not a.stat:continue
        j=np.where(np.all(lo<=hi[i],1)&np.all(hi>=lo[i],1))[0]
        for q in j:
            if q==i or (mv[q] and q<i) or (a.stat and not mv[q] and not mv[i] and q<i):continue
            if a.own and names[i][0]!=a.own and names[q][0]!=a.own:continue
            if a.cross and names[i][0]==names[q][0]:continue
            k=tuple(sorted((grp(names[i]),grp(names[q]))))
            if k in skip:continue
            ov=tree(i).overlap(tree(q))
            if ov:
                if k in res and len(res[k])>=a.show+6:res[k].append((0,len(ov),names[i],names[q],None));continue
                d,wh=depth(i,q)
                if wh is None:
                    w,f=W[names[i]];wh=np.mean([w[list(f[x])].mean(0) for x,_ in ov[:60]],0)
                res.setdefault(k,[]).append((d,len(ov),names[i],names[q],[round(float(e),4) for e in wh]))
    print(f'--- cyc={cyc} t={t} ({time.time()-t0:.0f}s) intersecting kinds: {len(res)}')
    for k,v in sorted(res.items(),key=lambda e:-max(x[0] for x in e[1])):
        mx=max(x[0] for x in v)
        if mx<a.min:continue
        w=sorted(v,key=lambda e:-e[0])[:a.show]
        print(f'{mx*1000:7.2f} mm {k[0]:10s} x {k[1]:10s} {len(v):4d} pairs; ',[(x[2],x[3],x[4],round(x[0]*1000,2)) for x in w])
    cres={}
    for cn,c in fr['cords'].items():
        if a.own and cn[0]!=a.own:
            pass
        P=[];p=np.array(c['p'])
        for x,y in zip(p[:-1],p[1:]):
            L=np.linalg.norm(y-x);n=max(1,int(L/.004));P+=[x+(y-x)*k/n for k in range(n)]
        P=np.array(P);r=c['r'];l=P.min(0)-r;h=P.max(0)+r
        for i in np.where(np.all(lo<=h,1)&np.all(hi>=l,1))[0]:
            if a.own and cn[0]!=a.own and names[i][0]!=a.own:continue
            m=np.all((P>=lo[i]-r)&(P<=hi[i]+r),1)
            if not m.any():continue
            T=tree(i);best=1
            for x in P[m]:
                q=T.find_nearest(Vector(x),r)
                if q[0] is not None and q[3]<best:best=q[3];w=x
            if best<r-.0004:cres.setdefault((grp(cn),grp(names[i])),[]).append((round(best,5),cn,names[i],[round(float(e),4) for e in w]))
    for k,v in sorted(cres.items(),key=lambda e:-len(e[1])):print(f'cord {k[0]:8s} x {k[1]:12s} {len(v):4d}; worst',sorted(v)[:a.show])
