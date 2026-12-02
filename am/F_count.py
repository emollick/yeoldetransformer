# F_count.py : unique vertices of station F by mesh
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy,scene
scene.fresh();scene.build(['F']);M={}
for o in bpy.context.scene.objects:
    if o.type=='MESH':M.setdefault(o.data.name,[len(o.data.vertices),[]])[1].append(o.name)
L=sorted(M.values(),key=lambda e:-e[0]);print('total',sum(e[0] for e in L),'meshes',len(L))
for n,o in L[:int(sys.argv[1]) if len(sys.argv)>1 else 60]:print(n,len(o),o[0])

cat={}
for n,o in M.values():
    k=o[0];g='.'.join(k.split('.')[:4][:3]) if k.startswith('F.st') else 'nodes';cat[g]=cat.get(g,0)+n
for k,v in sorted(cat.items(),key=lambda e:-e[1]):print('cat',k,v)
