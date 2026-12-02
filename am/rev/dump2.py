# rev/dump.py : build every station from the snapshot rev/src and dump raw geometry (no render). reviewer's tool, writes only to rev/
#   ../ve/bin/python rev/dump.py [A,B,C,D,E,F,G] [outprefix]
import os,sys,json,time
SRC='/home/user/w/am/rev/src2';OUT='/home/user/w/am/rev/geo2'
sys.dont_write_bytecode=True
sys.path.insert(0,SRC);os.chdir(SRC);os.environ['NOLOOK']=os.environ.get('NOLOOK','1')
import bpy,numpy as np
import importlib
import lib
sts=(sys.argv[1] if len(sys.argv)>1 else 'A,B,C,D,E,F,G').split(',');pre=sys.argv[2] if len(sys.argv)>2 else 'all'
os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
own={}
for s in sts:
    t=time.time();m=importlib.import_module('st_'+s);m.build(lib.B(s))
    for o in bpy.data.objects:
        if o.name not in own:own[o.name]=s
    print('built',s,round(time.time()-t,1),'s',flush=True)
dg=bpy.context.evaluated_depsgraph_get();dg.update();bpy.context.view_layer.update()
V=[];T=[];M=[];meshes=[];key={};vo=0;to=0;objs=[]
def add(me,name):
    global vo,to
    me.calc_loop_triangles();nt=len(me.loop_triangles);nv=len(me.vertices)
    if nt==0:return -1
    co=np.empty(nv*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    t=np.empty(nt*3,np.int32);me.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3)
    mi=np.empty(nt,np.int32);me.loop_triangles.foreach_get('material_index',mi)
    V.append(co);T.append(t);M.append(mi);meshes.append(dict(name=name,nv=nv,nt=nt,vo=vo,to=to,mats=[x.name if x else None for x in me.materials]));vo+=nv;to+=nt;return len(meshes)-1
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type not in('MESH','CURVE','FONT','SURFACE','META'):continue
    if o.name not in bpy.context.scene.objects:continue
    if o.type=='MESH' and not o.modifiers:
        k=o.data.name
        if k not in key:key[k]=add(o.data,k)
        i=key[k]
    else:
        ev=o.evaluated_get(dg);me=ev.to_mesh();i=add(me,o.name) if me else -1;ev.to_mesh_clear()
    W=o.matrix_world
    objs.append(dict(n=o.name,st=own.get(o.name,'?'),mesh=i,mv=int(bool(o.get('mv'))),hide=int(bool(o.hide_render)),type=o.type,nmod=len(o.modifiers),col=[c.name for c in o.users_collection],W=[float(W[r][c]) for r in range(3) for c in range(4)],mat=[s.material.name if s.material else None for s in o.material_slots][:4],parent=o.parent.name if o.parent else None,custom=[k for k in o.keys() if not k.startswith('_')]))
np.concatenate(V).astype('<f4').tofile(f'{OUT}/{pre}.v.f32');np.concatenate(T).astype('<i4').tofile(f'{OUT}/{pre}.t.i32');np.concatenate(M).astype('<i4').tofile(f'{OUT}/{pre}.m.i32')
json.dump(dict(meshes=meshes,objs=objs),open(f'{OUT}/{pre}.json','w'))
print('meshes',len(meshes),'verts',vo,'tris',to,'objects',len(objs),'moving',sum(o['mv'] for o in objs),flush=True)
