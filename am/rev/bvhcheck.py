# independent check with Blender's BVHTree (no build): same frames as a frames.mjs file -> list of crossing cross-station pairs
import bpy,sys,struct,json,numpy as np,time
from mathutils.bvhtree import BVHTree
D='/home/user/w/am/rev/geo/';J=json.load(open(D+'all.json'));V=np.fromfile(D+'all.v.f32','<f4').reshape(-1,3);T=np.fromfile(D+'all.t.i32','<i4').reshape(-1,3)
objs=J['objs'];me=J['meshes'];idx={o['n']:i for i,o in enumerate(objs)}
mv=np.array([o['mv'] for o in objs],bool);st=np.array([ord(o['st']) for o in objs])
W=[np.array(o['W']).reshape(3,4) for o in objs];geo={}
def local(i):
    m=me[objs[i]['mesh']]
    if objs[i]['mesh'] not in geo:geo[objs[i]['mesh']]=(V[m['vo']:m['vo']+m['nv']].astype(np.float64),[tuple(map(int,t)) for t in T[m['to']:m['to']+m['nt']]])
    return geo[objs[i]['mesh']]
def q2m(q):
    x,y,z,w=q;n=np.sqrt(x*x+y*y+z*z+w*w);x,y,z,w=x/n,y/n,z/n,w/n
    return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
f=open(sys.argv[1],'rb');names=[]
lo=np.zeros((len(objs),3));hi=np.zeros((len(objs),3))
def box(i):
    v,_=local(i);p=v@W[i][:,:3].T+W[i][:,3];lo[i]=p.min(0);hi[i]=p.max(0)
for i in range(len(objs)):
    if not mv[i]:box(i)
res={}
while True:
    h=f.read(16)
    if len(h)<16:break
    c,t=struct.unpack('<dd',h);t0=time.time()
    for w in range(2):
        k,=struct.unpack('<i',f.read(4))
        for _ in range(k):
            l,=struct.unpack('<i',f.read(4));s=f.read(l).decode()
            if w==0:names.append(s)
    nn,=struct.unpack('<i',f.read(4));ids=np.frombuffer(f.read(4*nn),'<i4');val=np.frombuffer(f.read(56*nn),'<f8').reshape(-1,7)
    for a,v in zip(ids,val):
        i=idx[names[a]];W[i]=np.hstack([q2m(v[3:]),v[:3,None]]);box(i)
    nc,=struct.unpack('<i',f.read(4))
    for _ in range(nc):
        a,n=struct.unpack('<ii',f.read(8));f.read(8);f.read(24*n)
    bv={}
    def tree(i):
        if i not in bv:
            v,tr=local(i);p=v@W[i][:,:3].T+W[i][:,3];bv[i]=BVHTree.FromPolygons([tuple(x) for x in p],tr,all_triangles=True)
        return bv[i]
    np_=0;out=set()
    for i in np.nonzero(mv)[0]:
        j=np.nonzero((st!=st[i])&np.all(lo<=hi[i],1)&np.all(hi>=lo[i],1))[0]
        for q in j:
            if mv[q] and q<i:continue
            np_+=1
            ov=tree(int(i)).overlap(tree(int(q)))
            if ov:out.add(tuple(sorted((objs[i]['n'],objs[q]['n'])))+(len(ov),))
    res[f'{c:g}:{t:g}']=sorted(out);print(f'{c:g}:{t:g}',np_,'pairs tested',len(out),'cross',round(time.time()-t0,1),'s',flush=True)
json.dump(res,open(sys.argv[2],'w'))
