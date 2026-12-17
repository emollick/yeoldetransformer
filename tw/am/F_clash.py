# F_clash.py : overlap check of station F (BVH). ../ve/bin/python F_clash.py "6:8.3,6:18.95" [--st F,A,...]  prints pairs of objects whose surfaces cross, journals and gear meshes excepted
import sys,os,json,math;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy,scene,argparse,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a=argparse.ArgumentParser();a.add_argument('frames');a.add_argument('--st',default='F');a.add_argument('--others',default='');a.add_argument('--all',action='store_true');a=a.parse_args()
sts=a.st.split(',');scene.fresh();scene.build(sts)
from F_lib import load_geo
G=load_geo();ARB=G['ARB']
mesh=[('G1','A2'),('A2','CA'),('S0b','CS'),('S1','IP'),('IP','GD'),('S1','J'),('J','TS'),('S1','O2'),('O2','L2'),('L2','L3'),('DA','DH'),('A4','V'),('V','S0a'),('CS','WS'),('S1','DA'),('GH','GS'),('L3','V2a'),('V2b','YS'),('S1','WS'),('A4','PL0'),('A4','PL1'),('A4','PL2')]
mesh={frozenset(('F.'+x,'F.'+y)) for x,y in mesh}
axis={'x':Vector((1,0,0)),'y':Vector((0,1,0)),'z':Vector((0,0,1))}
def tris(o):
    me=o.data;W=o.matrix_world
    me.calc_loop_triangles();co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);M=np.array(W);P=co@M[:3,:3].T+M[:3,3]
    t=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',t);return P,t.reshape(-1,3)
seen={}
for fr in a.frames.split(','):
    cyc,t=fr.split(':');scene.apply(scene.getframe(sts,int(cyc),float(t)));bpy.context.view_layer.update()
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.name.startswith('cord.')];D={}
    for o in obs:
        P,tr=tris(o);D[o.name]=(P,tr,P.min(0),P.max(0),None)
    names=sorted(D);B={}
    def bvh(n):
        if n not in B:B[n]=BVHTree.FromPolygons([tuple(map(float,p)) for p in D[n][0]],[tuple(map(int,q)) for q in D[n][1]])
        return B[n]
    for i,x in enumerate(names):
        for y in names[i+1:]:
            fx,fy=x.startswith('F.'),y.startswith('F.')
            if not(fx or fy) :continue
            if fx and fy and x.startswith('F.st') and y.startswith('F.st') and not a.all:continue
            if not (fx and fy) and x.startswith('F.st')==False and False:continue
            lo=np.maximum(D[x][2],D[y][2]);hi=np.minimum(D[x][3],D[y][3])
            if (lo>hi).any():continue
            if frozenset((x,y)) in mesh:continue
            if x.startswith('F.ch') and y.startswith('F.ch'):continue
            ov=bvh(x).overlap(bvh(y))
            if not ov:continue
            # journal test : all crossing triangles close to the axis of one of the arbors
            pts=np.array([D[x][0][D[x][1][q[0]]].mean(0) for q in ov[:4000]]);ok=False
            for n in(x,y):
                k=n[2:]
                if k in ARB:
                    p=np.array(ARB[k]['p']);ax=np.array(axis[ARB[k]['ax']]);d=pts-p;d=d-np.outer(d@ax,ax);r=np.linalg.norm(d,axis=1)
                    if r.max()<(.047 if k in('DR',) else .0295 if k in('CA','S1','TS') else .024):ok=True
            if ok:continue
            c=pts.mean(0);k=(x,y)
            if k not in seen or seen[k][0]<len(ov):seen[k]=(len(ov),fr,[round(float(v),3) for v in c],[round(float(v),3) for v in pts.min(0)],[round(float(v),3) for v in pts.max(0)])
for k,v in sorted(seen.items(),key=lambda e:-e[1][0]):print(k[0],'|',k[1],'|',v[0],'tri pairs, frame',v[1],'at',v[2],'box',v[3],v[4])
print(len(seen),'pairs')
