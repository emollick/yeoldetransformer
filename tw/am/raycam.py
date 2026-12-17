# raycam.py : which camera positions see the tablet under the head?
import sys,os,math,json,time
sys.path.insert(0,'/home/user/w/am')
import bpy,scene as SC,film as FM
from mathutils import Vector,Matrix
t0=time.time();SC.fresh();SC.build(['A','B','E','F']);srv=FM.Srv('A,B,E,F');print('built',time.time()-t0,flush=True)
SC.apply(srv.get(5*24+.8,0));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();sc=bpy.context.scene
import st_A
W=st_A.W
lab=[Vector(W(r,-.0125,z)) for r in(.79,.83,.87,.91,.95) for z in(1.215,1.245,1.275)]
top=[Vector(W(r,-.0125,z)) for r in(.79,.87,.95) for z in(1.31,1.34)]
c0=Vector(W(.87,0,1.26));print('tablet centre',c0)
n=Vector((math.cos(math.radians(-22.5)),math.sin(math.radians(-22.5)),0));tan=Vector((.3827,.9239,0)) # front normal is -tan
def vis(cam,pts,eps=.012):
    k=0
    for p in pts:
        d=p-cam;L=d.length;d.normalize()
        hit,loc,no,ix,ob,mx=sc.ray_cast(dg,cam,d,distance=L-eps)
        if not hit:k+=1
    return k/len(pts)
res=[]
for az in range(-40,61,5):
    a=math.radians(az);dr=(-tan)*math.cos(a)+n*math.sin(a)
    for dist in(.85,1.1,1.4):
        for z in(1.4,1.5,1.6,1.7,1.8):
            cam=c0+dr*dist;cam.z=z
            v=vis(cam,lab)
            if v<.6:continue
            t=vis(cam,top);res.append(((v+.3*t)*math.cos(math.radians(az)),v,t,az,dist,z,tuple(round(x,3) for x in cam)))
res.sort(reverse=True)
for r in res[:40]:print(tuple(round(x,2) if isinstance(x,float) else x for x in r))
print(len(res))
