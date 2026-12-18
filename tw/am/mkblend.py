# mkblend.py OUT.blend [--cyc 5] [--per 16]   the whole machine as a Blender file: one word of the answer (24 ticks) baked as key frames, so it plays with nothing else installed
import bpy,sys,os,json,math,time,argparse
import numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import scene as SC,lib,film as FM,look,H_flat
from mathutils import Vector
A=argparse.ArgumentParser();A.add_argument('out');A.add_argument('--cyc',type=int,default=5);A.add_argument('--per',type=int,default=16);A.add_argument('--cordstep',type=int,default=3);a=A.parse_args()
T0=time.time();st='A,B,C,D,E,F,G';SC.fresh();SC.build(st.split(','));H_flat.flat();print('built',round(time.time()-T0),'s',flush=True)
sc=bpy.context.scene;srv=FM.Srv(st);NF=24*a.per+1
F=[srv.get(a.cyc*24+min(23.9995,i/a.per),40+i/24) for i in range(NF)];print('states',NF,round(time.time()-T0),'s',flush=True)
SC.setup('1920x804',18);look.look(sc,0)
SC.apply(F[0])
NAMES={'A':'A Carousel and reading heads','B':'B Match, exponential cam, integrators','C':'C First wall (96 weights)','D':'D Second wall (288 weights), noise cams, bail','E':'E Keys, magazines, chain','F':'F Drive','G':'G Gallery'}
for k,n in NAMES.items():
    c=bpy.data.collections.get(k)
    if c:c.name=n
# ---------------------------------------------------------------- key frames
names=list(F[0]['nodes']);V=np.array([[f['nodes'][n] for n in names] for f in F],np.float64) # frames x nodes x 7
print('array',V.shape,flush=True)
Q=V[:,:,3:7][:,:,[3,0,1,2]].copy() # w x y z
for i in range(1,NF):
    s=np.sign((Q[i]*Q[i-1]).sum(1));s[s==0]=1;Q[i]*=s[:,None]
def thin(y,tol): # indices to keep so that straight lines between them stay within tol
    n=len(y);keep=[0,n-1];stack=[(0,n-1)];x=np.arange(n)
    while stack:
        p,q=stack.pop()
        if q-p<2:continue
        k=x[p+1:q];l=y[p]+(y[q]-y[p])*(k-p)/(q-p);d=np.abs(y[p+1:q]-l);m=int(d.argmax())
        if d[m]>tol:m+=p+1;keep.append(m);stack.append((p,m));stack.append((m,q))
    return np.array(sorted(keep))
acts={};nk=0;nm=0;nc=0
def bag(stn):
    if stn not in acts:
        ac=bpy.data.actions.new('One word: '+NAMES.get(stn,stn));ly=ac.layers.new('Machine');sp=ly.strips.new(type='KEYFRAME');acts[stn]=(ac,sp)
    return acts[stn]
reach={}
for j,n in enumerate(names):
    o=bpy.data.objects.get(n)
    if o is None:print('no object',n);continue
    o.rotation_mode='QUATERNION';L=V[:,j,:3];q=Q[:,j];mvL=np.ptp(L,axis=0)>1e-6;mvQ=bool((np.ptp(q,axis=0)>1e-6).any())
    if not(mvL.any() or mvQ):continue
    ac,sp=bag(n.split('.')[0]);sl=ac.slots.new(id_type='OBJECT',name=n);ad=o.animation_data_create();ad.action=ac;ad.action_slot=sl;cb=sp.channelbag(sl,ensure=True);nm+=1
    R=max((abs(c) for v in o.bound_box for c in v),default=.05) or .05
    tq=min(2e-3,max(1.2e-4,6e-5/R))
    for dp,arr,ch,tol in (('location',L,[i for i in range(3) if mvL[i]],6e-5),('rotation_quaternion',q,range(4) if mvQ else [],tq)):
        for i in ch:
            y=arr[:,i];k=thin(y,tol);fc=cb.fcurves.new(dp,index=i);fc.keyframe_points.add(len(k));co=np.empty(len(k)*2,np.float32);co[0::2]=k+1;co[1::2]=y[k]
            fc.keyframe_points.foreach_set('co',co);fc.keyframe_points.foreach_set('interpolation',np.ones(len(k),np.int32));nk+=len(k);nc+=1
            fc.update()
    if nm%800==0:print('keyed',nm,'objects',nk,'keys',round(time.time()-T0),'s',flush=True)
print('moving objects',nm,'channels',nc,'keys',nk,round(time.time()-T0),'s',flush=True)
# ---------------------------------------------------------------- cords and springs: shape keys, played by evaluation time
def res(P,n):
    P=np.asarray(P,float)
    if len(P)==n:return P
    d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);u=np.linspace(0,d[-1],n);return np.stack([np.interp(u,d,P[:,k]) for k in range(3)],1)
cc=bpy.data.collections.new('Cords and springs');sc.collection.children.link(cc);ncord=0
for n in F[0]['cords']:
    o=bpy.data.objects.get('cord.'+n)
    if o is None:continue
    for c in list(o.users_collection):c.objects.unlink(o)
    cc.objects.link(o)
    S=[F[i]['cords'].get(n) for i in range(0,NF,a.cordstep)]
    if any(s is None for s in S):continue
    m=max(len(s['p']) for s in S);P=[res(s['p'],m) for s in S]
    if max(np.abs(p-P[0]).max() for p in P)<2e-6:continue
    cu=o.data
    if len(cu.splines[0].points)!=m:
        cu.splines.clear();sp=cu.splines.new('POLY');sp.points.add(m-1)
    cu.splines[0].points.foreach_set('co',np.concatenate([P[0],np.ones((m,1))],1).astype(np.float32).ravel())
    for i,p in enumerate(P):
        kb=o.shape_key_add(name='%03d'%i,from_mix=False)
        kb.data.foreach_set('co',p.astype(np.float32).ravel())
    print('cord',n,m,len(P),round(time.time()-T0),'s',flush=True) if ncord%20==0 else None
    K=cu.shape_keys;K.use_relative=False
    K.key_blocks.foreach_set('interpolation',np.zeros(len(K.key_blocks),np.int32)) # linear
    fr=[kb.frame for kb in K.key_blocks]
    K.eval_time=fr[0];K.keyframe_insert('eval_time',frame=1);K.eval_time=fr[-1];K.keyframe_insert('eval_time',frame=1+(len(P)-1)*a.cordstep)
    ac=K.animation_data.action
    for l in ac.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    ncord+=1
print('moving cords',ncord,round(time.time()-T0),'s',flush=True)
# ---------------------------------------------------------------- cameras, markers, notes
shots=json.load(open(H+'/film.json'))['shots'];first=None
CN={'wide':'Whole machine','car0':'Carousel','comb':'Reading comb','match':'Match','score':'Exponential cam','disc':'Integrators','w1b':'First wall','w2':'Second wall','noise':'Noise cams','cup':'Thermometer','bail':'Bail','mag':'Magazines','keys':'Keys','fly':'Drive','land':'Landing','tea':'Tea'}
cams=bpy.data.collections.new('Cameras');sc.collection.children.link(cams)
for s in shots:
    if s['id'] not in CN:continue
    cd=bpy.data.cameras.new(CN[s['id']]);co=bpy.data.objects.new(CN[s['id']],cd);cams.objects.link(co);cd.sensor_width=36;cd.clip_end=200;cd.clip_start=.005
    lt=s['dur'] if s['id']=='wide' else s['dur']*.5
    FM.camset(s,lt,co)
    if s['id']=='wide':sc.camera=co
for t,n in ((0,'Integrators back to zero'),(.45,'Read the newest tablet'),(1,'Once round the carousel: 16 readings'),(17.1,'The bail comes down'),(18.2,'The tablet drops'),(18.8,'The chain runs'),(21.6,'Into the carousel'),(23,'One step on')):
    sc.timeline_markers.new(n,frame=1+round(t*a.per))
sc.frame_start=1;sc.frame_end=NF;sc.render.fps=24;sc.frame_set(1);sc.render.filepath='//answering_machine_';sc.render.use_motion_blur=True
tx=bpy.data.texts.new('READ ME');tx.write("""THE ANSWERING MACHINE

A language model made of rods and cords. It knows 24 words and has 732 adjustments.
It has been asked IS THE TEA HOT ? and this file plays one turn of its drum: 24 ticks,
in which it works out the first word of its answer, GREAT. Press play.

Each tick is %d frames. The markers on the timeline say what is happening.
There are sixteen cameras; the active one sees the whole machine.
Each part's motion was worked out by the machine's own kinematics and baked to key frames.
Cords and springs are curves whose shape keys follow the evaluation time.
The room uses the Cycles renderer.
"""%a.per)
for sn in bpy.data.screens:
    for ar in sn.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces[0];sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.clip_start=.01;sp.clip_end=200
            try:sp.region_3d.view_perspective='CAMERA'
            except Exception as e:print('view',e)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out),compress=True);print('saved',os.path.getsize(a.out)/1e6,'MB',round(time.time()-T0),'s')
