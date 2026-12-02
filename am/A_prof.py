# A_prof.py : unique export vertices of station A per source line of st_A.py
import sys,os,traceback;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy,scene,lib,numpy as np,collections
scene.fresh()
def cnt(me):
    me.calc_loop_triangles();nl=len(me.loops)
    if nl==0:return 0
    lv=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',lv);cn=np.empty(nl*3,np.float32);me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)
    nt=len(me.loop_triangles);tl=np.empty(nt*3,np.int32);me.loop_triangles.foreach_get('loops',tl);tm=np.empty(nt,np.int32);me.loop_triangles.foreach_get('material_index',tm);vm=np.repeat(tm,3)
    qn=np.round(cn[tl]*511).astype(np.int64)+512;k=(lv[tl].astype(np.int64)<<36)|(qn[:,0]<<24)|(qn[:,1]<<12)|qn[:,2];k=k*64+vm
    return len(np.unique(k))
src={}
B=lib.B
def line():
    L=[]
    for f in traceback.extract_stack():
        if f.filename.endswith('st_A.py') and f.name not in('memo',):L.append(f)
    L=[f for f in L if f.name not in('build','<lambda>','sg')]
    fn=L[0].name if L else '?';f=L[-1] if L else None
    return (fn,f.lineno if f else 0,(f.line or '')[:110] if f else '')
for nm in ('_me','text'):
    def wrap(o):
        def g(s,*a,**k):
            me=o(s,*a,**k);src[me.name]=line();return me
        return g
    setattr(B,nm,wrap(getattr(B,nm)))
comp={}
oj=B.join
def join(s,parts):
    me=oj(s,parts);comp[me.name]=[p[0].name for p in parts];return me
B.join=join
m=__import__('st_A');m.build(lib.B('A'))
use={}
for o in bpy.data.objects:
    if o.type=='MESH':use.setdefault(o.data.name,[]).append(o.name)
tot=collections.Counter();num=collections.Counter()
cc={}
def C(n):
    if n not in cc:cc[n]=cnt(bpy.data.meshes[n])
    return cc[n]
def add(n,w=1):
    if n in comp:
        for x in comp[n]:add(x,w)
    else:tot[src.get(n,('?',0,n))]+=C(n);num[src.get(n,('?',0,n))]+=1
for n in use:add(n)
print('total',sum(tot.values()))
fn=collections.Counter()
for k,v in tot.items():fn[k[0]]+=v
print(fn.most_common())
L=[]
for k,v in tot.most_common(int(sys.argv[1]) if len(sys.argv)>1 else 60):print(v,num[k],k[0],k[1],k[2])
