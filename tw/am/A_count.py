# A_count.py : unique vertex count of station A the way export.py counts (position + normal + material)
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy,scene,lib,numpy as np
scene.fresh();m=__import__('st_A');m.build(lib.B('A'))
use={}
for o in bpy.data.objects:
    if o.type=='MESH':use.setdefault(o.data.name,[]).append(o.name)
L=[]
for n,v in use.items():
    me=bpy.data.meshes[n];me.calc_loop_triangles();nl=len(me.loops);lv=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',lv);cn=np.empty(nl*3,np.float32);me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)
    nt=len(me.loop_triangles);tl=np.empty(nt*3,np.int32);me.loop_triangles.foreach_get('loops',tl);tm=np.empty(nt,np.int32);me.loop_triangles.foreach_get('material_index',tm);vm=np.repeat(tm,3)
    qn=np.round(cn[tl]*511).astype(np.int64)+512;k=(lv[tl].astype(np.int64)<<36)|(qn[:,0]<<24)|(qn[:,1]<<12)|qn[:,2];k=k*64+vm
    L.append((len(np.unique(k)),nt,len(me.vertices),len(v),v[0]))
L.sort(reverse=True);print('unique export verts',sum(x[0] for x in L),'tris unique',sum(x[1] for x in L),'tris drawn',sum(x[1]*x[3] for x in L),'objects',len(bpy.data.objects))
for x in L[:int(sys.argv[1]) if len(sys.argv)>1 else 40]:print(x)
