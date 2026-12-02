# F_sweep.py : mesh level sweep of station F over the film's 13 cycles. Real meshes (BVH) at many frames, prints every pair that overlaps deeper than its limit. exit 1 if any
#   THREADS=1 ../ve/bin/python F_sweep.py [--save x.pkl] [--load x.pkl] [groups: weight gov stop brake all]
import sys,os,json,subprocess,pickle,argparse,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
a=argparse.ArgumentParser();a.add_argument('groups',nargs='*',default=['all']);a.add_argument('--save');a.add_argument('--load');a=a.parse_args()
if a.load and os.path.exists(a.load):OB=pickle.load(open(a.load,'rb'))
else:
    import scene;scene.fresh();scene.build(['F']);bpy.context.view_layer.update();OB={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.name.startswith('cord.'):continue
        me=o.data;me.calc_loop_triangles();v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);t=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',t);OB[o.name]=(v.reshape(-1,3).astype(np.float64),t.reshape(-1,3),np.array(o.matrix_world))
    if a.save:pickle.dump(OB,open(a.save,'wb'))
JS="""const D='%s/';const {Machine}=await import(D+'core.js');const {VOC,model}=await import(D+'frame.mjs');const F=await import(D+'st_F.js');import fs from 'fs';
const TF=i=>Math.max(0,[1.2,1.2,1.15,1.1,1.05,1.0,.9,.8,.7,.6,.5,.35,.15][i]??0),M=new Machine(model(),VOC),Ps=M.session('IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x)),{Tfn:TF,psi0:.4});
for(const [c,t] of JSON.parse(fs.readFileSync(0,'utf8'))){const S=M.state(Ps[c],t);S.M=M;S.prevT=c?TF(c-1):TF(0);const n={};F.place(S,{node:(k,p,q=[0,0,0,1])=>{n[k]=[...p,...q]},cord(){}},M);fs.writeSync(1,JSON.stringify(n)+'\\n');}"""%H
def frames(spec):
    r=subprocess.run(['node','--input-type=module','-e',JS],input=json.dumps(spec),capture_output=True,text=True)
    if r.returncode:print(r.stderr[-1500:]);sys.exit(2)
    return [json.loads(l) for l in r.stdout.splitlines()]
def mat(n):return np.array(Matrix.Translation(n[:3])@Quaternion((n[6],n[3],n[4],n[5])).to_matrix().to_4x4())
_w={}
def world(n,F):
    if n not in F:
        if n not in _w:v,t,W=OB[n];p=v@W[:3,:3].T+W[:3,3];_w[n]=(p,t,p.min(0),p.max(0),None)
        return _w[n]
    v,t,W=OB[n];M=mat(F[n]);p=v@M[:3,:3].T+M[:3,3]
    return p,t,p.min(0),p.max(0)
def depth(a_,b_,F):
    """(overlap depth in m, point) of two objects, 0 if their surfaces do not cross. the smaller set of triangles near the other one is tested"""
    va,ta,la,ha=world(a_,F)[:4];vb,tb,l_,h_=world(b_,F)[:4];lo=np.maximum(la,l_)-.0005;hi=np.minimum(ha,h_)+.0005
    if (lo>hi).any():return 0,None
    def sub(v,t):q=v[t];return t[((q.max(1)>=lo)&(q.min(1)<=hi)).all(1)]
    sa,sb=sub(va,ta),sub(vb,tb)
    if not len(sa) or not len(sb):return 0,None
    ba=BVHTree.FromPolygons(va.tolist(),sa.tolist(),all_triangles=True);bb=BVHTree.FromPolygons(vb.tolist(),sb.tolist(),all_triangles=True);ov=ba.overlap(bb)
    if not ov:return 0,None
    d=0;pt=va[sa[ov[0][0]]].mean(0)
    for v,s,other,k in((va,sa,bb,0),(vb,sb,ba,1)):      # vertices and mid points of the crossing triangles: how far behind the other surface
        for i in {q[k] for q in ov}:
            T=v[s[i]]
            for w in((1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(0,.5,.5),(.5,0,.5),(1/3,1/3,1/3)):
                p=Vector((np.array(w)@T).tolist());c,n,_,ds=other.find_nearest(p,.02)
                if c is not None and (p-c).dot(n)<0 and ds>d and (p-c).length>1e-9 and abs((p-c).normalized().dot(n))>.5:d=ds;pt=np.array(p)
    return d,pt
bad=0
def sweep(title,spec,pairs,lim=.0004,verbose=False):
    global bad
    Fs=frames(spec);W={}
    S0={n:world(n,{})[2:4] for p_ in pairs for n in p_ if n.startswith('F.st')}
    for (c,t),F in zip(spec,Fs):
        for x,y in pairs:
            d,p=depth(x,y,F)
            if d>W.get((x,y),(0,))[0]:W[(x,y)]=(d,c,t,p)
    fail={k:v for k,v in W.items() if v[0]>LIM.get(frozenset(k),lim)}
    print(('ok   ' if not fail else 'FAIL ')+f'{title}: {len(spec)} frames, {len(pairs)} pairs, worst overlap {max([v[0] for v in W.values()] or [0])*1e3:.2f} mm',flush=True)
    for k,v in sorted(W.items(),key=lambda e:-e[1][0]):
        if k in fail or verbose:print('     %s x %s  %.2f mm  c%d t%.2f at (%.3f,%.3f,%.3f)'%(*k,v[0]*1e3,v[1],v[2],*v[3]),flush=True)
    bad+=len(fail)
LIM={}                                                # pairs that touch by design (metres)
st=[n for n in OB if n.startswith('F.st')]
A=lambda g:'all' in a.groups or g in a.groups

fr=lambda c,t0,t1,dt:[[c,round(t0+i*dt,3)] for i in range(int((t1-t0)/dt+1e-6)+1) if t0+i*dt<24]
def near(nodes,spec,pad=.002):
    """statics whose boxes meet the space swept by the nodes"""
    Fs=frames(spec);R=[]
    for n in nodes:
        lo=np.full(3,9.);hi=-lo
        for F in Fs:
            if n in F:_,_,l,h=world(n,F)[:4];lo=np.minimum(lo,l);hi=np.maximum(hi,h)
        R+=[(n,s) for s in st if (world(s,{})[2]<hi+pad).all() and (world(s,{})[3]>lo-pad).all()]
    return R
def inner(nodes):return [(x,y) for i,x in enumerate(nodes) for y in nodes[i+1:]]
if A('weight'):
    W=['F.W']+['F.gr%d'%i for i in range(4)];P=near(W,[[c,t] for c in range(13) for t in(0,12,23.9)]);P=[p for p in P if not OB[p[1]][0].size==0]
    sweep('weight and guide rollers against the tower, the whole fall',[[c,t] for c in range(13) for t in np.arange(0,24,.5).round(2).tolist()],P)
if A('gov'):
    N=[n for n in('F.gA0','F.gA1','F.gL0','F.gL1','F.gSl','F.GS','F.gLv','F.gRu','F.gRl','F.gSh','F.GH') if n in OB]
    sp=fr(0,0,1.2,.06)+fr(12,23.2,23.99,.04)+[[6,t] for t in(.5,3.13,7.71,17.8,20.3,22.1)]
    sweep('governor',sp,inner(N)+near(N,sp))
if A('stop'):
    sp=fr(2,0,2,.05)+fr(2,15.5,17.6,.05)+fr(2,18.6,24,.05)
    sweep('mutilated wheels, stop rollers and arms',sp,[('F.S1','F.IP'),('F.S1','F.J'),('F.S1','F.O2')])
if A('brake'):
    N=[n for n in('F.bLv','F.bLk','F.sLv','F.sPw','F.sRk','F.dLv','F.dRd','F.dRl','F.A4','F.DA') if n in OB]
    sp=fr(0,0,.7,.05)+fr(12,17.9,18.4,.02)+fr(12,22.8,23.99,.03)
    sweep('brake, starting lever, pawl, detent',sp,inner(N)+near(N,sp))
if A('worm'):sweep('worm',[[6,8.3],[6,3.1],[2,14.77],[4,20.2]],[('F.WS','F.S1')],verbose=True)
print('ALL OK' if not bad else f'{bad} pairs FAILED');sys.exit(1 if bad else 0)
