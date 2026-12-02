# E_count.py : unique vertices of station E as the exporter counts them (position + normal + material)
import bpy,sys,os,numpy as np,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib,st_E
t=time.time();st_E.build(lib.B('E'));print('build',round(time.time()-t,1))
seen={};use={}
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    me=o.data;use.setdefault(me.name,[]).append(o.name)
    if me.name in seen:continue
    me.calc_loop_triangles();nl=len(me.loops)
    lv=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',lv);cn=np.empty(nl*3,np.float32);me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)
    q=np.round(cn*511).astype(np.int64)+512;mi=np.zeros(nl,np.int64)
    for p in me.polygons:mi[p.loop_start:p.loop_start+p.loop_total]=p.material_index
    k=(lv.astype(np.int64)<<36)|(q[:,0]<<24)|(q[:,1]<<12)|q[:,2];k=k*64+mi;seen[me.name]=(len(me.vertices),len(np.unique(k)),len(me.loop_triangles))
rows=sorted(((v[1],v[0],v[2],len(use[n]),use[n][0]) for n,v in seen.items()),reverse=True)
for r in rows[:60]:
    if not r[4].startswith('E.tab'):print(r)
tab=sum(v[1] for n,v in seen.items() if use[n][0].startswith('E.tab'));print('tablets',tab,'rest',sum(v[1] for v in seen.values())-tab,'raw verts rest',sum(v[0] for n,v in seen.items() if not use[n][0].startswith('E.tab')),'raw tablets',sum(v[0] for n,v in seen.items() if use[n][0].startswith('E.tab')))
print('rendered tris',sum(v[2]*len(use[n]) for n,v in seen.items()))
