"""Builds the whole scene and saves it.   blender -b --factory-startup -P ex/build.py -- OUT.blend [--model am/model.json]"""
import bpy,sys,os,time,json,shutil
X=os.path.dirname(os.path.abspath(__file__));H=os.path.join(X,'am');sys.path.insert(0,H);sys.path.insert(0,X)
for p in(os.environ.get('EX_BPKGS'),r'D:\cth\bpkgs'):
    if p and os.path.isdir(p):sys.path.append(p)
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
out=os.path.abspath(A[0])
import scene as SC
t0=time.time();SC.fresh();SC.build('A,B,C,D,E,F,G'.split(','))
try:
    import H_flat;print('flat',H_flat.flat(),round(time.time()-t0),'s',flush=True)
except ImportError as e:print('no flat',e)
O=bpy.data.objects;mv=[o for o in O if o.get('mv')];me=[o for o in O if o.type=='MESH']
U={}
for o in me:U.setdefault(o.data.name,[]).append(o)
tri=lambda m:sum(len(p.vertices)-2 for p in m.polygons)
T={n:tri(bpy.data.meshes[n]) for n in U}
print('objects',len(O),'moving',len(mv),'meshes',len(U),'unique triangles',sum(T.values()),'all triangles',sum(T[n]*len(v) for n,v in U.items()),flush=True)
for n,v in sorted(U.items(),key=lambda x:-T[x[0]]*len(x[1]))[:25]:print('  ',n,v[0].name,len(v),T[n])
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True);print('saved',out,round(os.path.getsize(out)/1e6,1),'MB',round(time.time()-t0),'s',flush=True)
