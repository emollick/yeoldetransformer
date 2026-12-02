# B_clash.py : surface intersections between parts of station B at given frames, with an estimate of the depth.
#   ../ve/bin/python B_clash.py --cyc 6 --t 1.7,8.7 [--min .0003] [--ok 'a~b,c~d'] [--st B]
import bpy,sys,os,json,argparse,re,time,subprocess,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import lib,scene
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a=argparse.ArgumentParser();A=a.add_argument
A('--st',default='B');A('--cyc',default='6');A('--t',default='8.7');A('--show',type=int,default=2);A('--min',type=float,default=.00025);A('--all',action='store_true');A('--cords',type=int,default=1);A('--cross',action='store_true')
a=a.parse_args();st=a.st.split(',');scene.fresh();scene.build(st)
# designed contacts: gear pairs, rolling contacts, parts that are one assembly
OK={tuple(sorted(l.split()[:2])):float(l.split()[2]) for l in '''
B.disc B.dsh .009
B.qc B.qr .0043
B.sum B.st.lyres .0043
B.psp B.rrod .0035
B.hc B.pin .0025
B.bcs B.bus .0023
B.hpc B.p2 .0022
B.hc B.hs .0022
B.ham B.hst .0021
B.rsp B.st.pedF .0022
B.w B.wc .0020
B.brk B.bus .0019
B.sum B.drum .0015
B.hpc B.hpa .0013
B.hpc B.hpb .0013
B.csp B.drum .0014
B.csp B.cam .0009
B.rsp B.drum .0009
B.jsp B.jmp .0009
B.jsp B.st.jumpbr .0006
B.lay B.lb .0008
B.lay B.lbs .0007
B.v B.vk .0006
B.mg B.mgb .0005
B.v1 B.v1b .0005
B.v1 B.v1t .0005
B.gdb B.gdh .0005
B.db B.dsh .0007
B.sb B.ss .0005
B.dn B.p2 .0005
B.dg B.p1 .0004
B.k B.slv .0004
B.v B.slv .0004
B.g20 B.g40 .00045
B.sl B.slb .001
'''.strip().split('\n') if l.strip()}
grp=lambda n:re.sub(r'(\.[-\d.]+)+$','',n)
tris={}
def polys(me):
    if me.name not in tris:
        me.calc_loop_triangles();tris[me.name]=(np.array([v.co for v in me.vertices]),[tuple(t.vertices) for t in me.loop_triangles])
    return tris[me.name]
tot={}
nv=sum(len(m.vertices) for m in set(o.data for o in bpy.context.scene.objects if o.type=='MESH'));print('unique verts',nv,'objects',len(bpy.context.scene.objects))
for cyc in a.cyc.split(','):
  for t in a.t.split(','):
    t0=time.time();fr=scene.getframe(st,int(cyc),float(t));scene.apply(fr);bpy.context.view_layer.update()
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.polygons) and (o.get('mv') is None or o.name in fr['nodes'])]
    W={};lo=[];hi=[];names=[]
    for o in obs:
        v,f=polys(o.data);M=np.array(o.matrix_world);w=v@M[:3,:3].T+M[:3,3];W[o.name]=(w,f);lo.append(w.min(0));hi.append(w.max(0));names.append(o.name)
    lo=np.array(lo);hi=np.array(hi);mv=np.array([bool(o.get('mv')) for o in obs]);bv={}
    def tree(i):
        n=names[i]
        if n not in bv:bv[n]=BVHTree.FromPolygons([tuple(p) for p in W[n][0]],W[n][1],all_triangles=True)
        return bv[n]
    DIR=[Vector((.5377,.2113,.8163)).normalized(),Vector((-.318,.871,-.374)).normalized(),Vector((.71,-.63,.31)).normalized()]
    def inside(p,T):
        n=0
        for d in DIR:
            o=p.copy();w_=0
            for _ in range(60):
                h=T.ray_cast(o,d)
                if h[0] is None:break
                w_+=1 if h[1].dot(d)>0 else -1;o=h[0]+d*1e-6
            n+=w_>0
        return n>=2
    def depth(i,q,ids):
        w,f=W[names[i]];vs=set(x for k in ids for x in f[k]);T=tree(q);d=0;at=None
        for x in list(vs)[:1500]:
            p=Vector(w[x]);r=T.find_nearest(p,.05)
            if r[0] is not None and r[3]>max(d,a.min) and inside(p,T):d=r[3];at=w[x]
        return d,at
    for i in range(len(obs)):
        if not mv[i]:continue
        j=np.where(np.all(lo<=hi[i],1)&np.all(hi>=lo[i],1))[0]
        for q in j:
            if q==i or (mv[q] and q<i):continue
            if a.cross and names[i][0]==names[q][0]:continue
            ov=tree(i).overlap(tree(q))
            if not ov:continue
            d1=depth(i,q,[x for x,_ in ov]);d2=depth(q,i,[y for _,y in ov]);d=max(d1,d2,key=lambda e:e[0])
            if d[0]<a.min and not a.all:continue
            w,f=W[names[i]];c=d[1] if d[1] is not None else w[list(f[ov[0][0]])].mean(0)
            k=tuple(sorted((grp(names[i]),grp(names[q]))))
            tot.setdefault(k,[]).append((round(d[0],5),names[i],names[q],[round(float(e),4) for e in c],f'{cyc}:{t}'))
    if a.cords:
     for cn,c in fr['cords'].items():
        P=[];p=np.array(c['p'])
        for x,y in zip(p[:-1],p[1:]):
            L=np.linalg.norm(y-x);n=max(1,int(L/.003));P+=[x+(y-x)*k/n for k in range(n)]
        P=np.array(P);r=c['r'];l=P.min(0)-r;h=P.max(0)+r
        for i in np.where(np.all(lo<=h,1)&np.all(hi>=l,1))[0]:
            m=np.all((P>=lo[i]-r)&(P<=hi[i]+r),1)
            if not m.any():continue
            T=tree(i);best=1;wat=None;ins=0
            for x in P[m]:
                q=T.find_nearest(Vector(x),r*3)
                if q[0] is not None:
                    dd=q[3] if not inside(Vector(x),T) else -q[3]
                    if dd<best:best=dd;wat=x
            if best<r-.0004:tot.setdefault((grp(cn)+' (cord)',grp(names[i])),[]).append((round(r-best,5),cn,names[i],[round(float(e),4) for e in wat],f'{cyc}:{t}'))
    print(f'frame {cyc}:{t} {time.time()-t0:.0f}s',flush=True)
for k,v in sorted(tot.items(),key=lambda e:-max(x[0] for x in e[1])):
    s=sorted(v,key=lambda e:-e[0])
    if not a.all and s[0][0]<=OK.get(tuple(sorted(x.replace(' (cord)','') for x in k)),0):continue
    print(f'{k[0]:14s} x {k[1]:14s} {len(v):3d}; ',*[x for x in s[:a.show]])
