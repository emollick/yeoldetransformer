# film_worker.py K N OUT [--res 1600x670 --spp 12 --shots film.json --chunk 6]  renders the frames of part K of N, then helps with whatever is still missing. JPEG to OUT/f%05d.jpg
import bpy,sys,os,json,math,time,argparse,shutil,threading,queue,random
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import scene as SC,lib,film as FM,look
A=argparse.ArgumentParser();A.add_argument('K',type=int);A.add_argument('N',type=int);A.add_argument('out');A.add_argument('--procs',type=int,default=2);A.add_argument('--res',default='1600x670');A.add_argument('--spp',type=int,default=12);A.add_argument('--shots',default=H+'/film.json');A.add_argument('--chunk',type=int,default=6);A.add_argument('--only',default='');A.add_argument('--todo',default='');A.add_argument('--mb',type=int,default=1);A.add_argument('--outdir',default='');A.add_argument('--skip',default='');A.add_argument('--shotsonly',default='');A.add_argument('--max',type=int,default=10**9);A.add_argument('--threads',type=int,default=0);A.add_argument('--status',default='');A.add_argument('--go',default='');A.add_argument('--ver',default='');a=A.parse_args()

import subprocess
CH=None;CHILD=os.environ.get('AMR_CHILD');PP=os.getppid()
if a.procs>1 and not a.only:
    a.N*=2
    if CHILD:
        a.K+=a.N//2
        if a.status:a.status=a.status.replace('.txt','b.txt')
    else:CH=subprocess.Popen([sys.executable,'-u',os.path.abspath(__file__),*sys.argv[1:]],env=dict(os.environ,AMR_CHILD='1'))
a.out=a.outdir or a.out;os.makedirs(a.out,exist_ok=True);tmp='/tmp/amr_%d'%os.getpid();os.makedirs(tmp,exist_ok=True)
shots=json.load(open(a.shots))['shots'];total=sum(round(s['dur']*24) for s in shots)
st='A,B,C,D,E,F,G';t0=time.time();SC.fresh();SC.build(st.split(','))
import H_flat;H_flat.flat();print('built',round(time.time()-t0),'s',flush=True)
srv=FM.Srv(st);sc=bpy.context.scene;cd=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.sensor_width=36;cd.clip_end=200;cd.clip_start=.005
SC.setup(a.res,a.spp);sc.render.threads_mode='AUTO'
if a.threads:sc.render.threads_mode='FIXED';sc.render.threads=a.threads
sc.render.use_persistent_data=True;sc.cycles.seed=1
im=sc.render.image_settings;im.file_format='JPEG';im.quality=97
Q=queue.Queue()
def put():
    while True:
        x=Q.get()
        if x is None:return
        l,d=x
        for i in range(6):
            try:shutil.copyfile(l,d+'.tmp%d'%os.getpid());os.replace(d+'.tmp%d'%os.getpid(),d);os.remove(l);break
            except Exception as e:print('copy',e,flush=True);time.sleep(5)
th=threading.Thread(target=put,daemon=True);th.start()
FL=bpy.data.lights.new('filmfill','AREA');FL.energy=0;FLo=bpy.data.objects.new('filmfill',FL);sc.collection.objects.link(FLo);FLo.visible_camera=False;FLo.visible_glossy=False;FLo.hide_render=True
def fill(s):
    from mathutils import Vector
    f=s.get('fill')
    if not f:
        FLo.hide_render=True;return
    FLo.hide_render=False;FLo.location=f[:3];FLo.rotation_euler=(Vector(f[3:6])-Vector(f[:3])).to_track_quat('-Z','Y').to_euler();FL.size=f[6];FL.energy=f[7];FL.color=f[8] if len(f)>8 else (1,.93,.84)
mood=None;n=0
# ---- motion blur: the state of the machine a quarter frame before and after; only what really moved gets keys (180 degree shutter, centred)
SIZE={}
def size(o):
    r=SIZE.get(o.name)
    if r is None:
        r=max((abs(c) for v in o.bound_box for c in v),default=0);SIZE[o.name]=r
    return r
def rad(o): # reach of an object and everything parented to it
    r=size(o)
    for c in o.children_recursive:
        try:r=max(r,size(c)+c.location.length)
        except Exception:pass
    return r
REACH={}
def quat(v):return (v[6],v[3],v[4],v[5])
KEYED=[]
OBJ={};LV={}
def ob(n):
    o=OBJ.get(n)
    if o is None:
        o=bpy.data.objects.get(n)
        if o is not None:OBJ[n]=o
    return o
def apply(fr):
    miss=[]
    for n,v in fr['nodes'].items():
        if LV.get(n)==v:continue
        o=ob(n)
        if o is None:miss.append(n);continue
        if o.rotation_mode!='QUATERNION':o.rotation_mode='QUATERNION'
        o.location=v[:3];o.rotation_quaternion=(v[6],v[3],v[4],v[5]);LV[n]=v
    cords={n:c for n,c in fr['cords'].items() if LV.get('cord.'+n)!=c}
    for n,c in cords.items():LV['cord.'+n]=c
    if cords:SC.apply(dict(nodes={},cords=cords))
    if miss:print('MISSING nodes',len(miss),miss[:8])
def unkey():
    for o in KEYED:o.animation_data_clear()
    KEYED.clear()
def blur(fa,fb,fr,camA,camB):
    import mathutils
    h=.25;nA,nB=fa['nodes'],fb['nodes'];cnt=0
    for nme,a in nA.items():
        b=nB.get(nme);o=ob(nme)
        if b is None or o is None:continue
        d=math.dist(a[:3],b[:3]);q=abs(sum(x*y for x,y in zip(a[3:7],b[3:7])));ang=2*math.acos(min(1,q))
        if nme not in REACH:REACH[nme]=rad(o)
        if d+ang*REACH[nme]<2.5e-4:continue
        if ang>1.4 or d>.12 or (d>.05 and nme.startswith('G.steam')):continue
        qa=mathutils.Quaternion(quat(a));qb=mathutils.Quaternion(quat(b))
        if qa.dot(qb)<0:qb.negate()
        for f,v,qq in((fr-h,a,qa),(fr+h,b,qb)):
            o.location=v[:3];o.rotation_quaternion=qq;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
        KEYED.append(o);LV.pop(nme,None);cnt+=1
    for f,(lo,qq) in((fr-h,camA),(fr+h,camB)):
        cam.location=lo;cam.rotation_quaternion=qq;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
    KEYED.append(cam)
    for o in KEYED:
        for fc in curves(o):
            for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    return cnt
def curves(o):
    ac=o.animation_data.action
    try:
        for l in ac.layers:
            for st in l.strips:
                for cb in st.channelbags:yield from cb.fcurves
    except AttributeError:yield from ac.fcurves
def campose(s,lt):
    FM.camset(s,lt,cam);return cam.location.copy(),cam.rotation_quaternion.copy()
def one(fr):
    global mood,n
    d=f'{a.out}/f{fr:05d}.jpg'
    if os.path.exists(d):return False
    if CHILD and os.getppid()!=PP:os._exit(0)
    t=time.time();s,lt=FM.locate(shots,fr);unkey();nk=0
    if s.get('mood',0)!=mood:mood=s.get('mood',0);look.look(sc,mood)
    fill(s);sc.cycles.samples=s.get('spp',a.spp);look.wax(sc,s.get('wax',1.));look.flame(sc,s.get('mood',0),fr/24,bool(s.get('candle')))
    if a.mb:
        h=.25/24;tA,tB=max(0,lt-h),min(s['dur'],lt+h);ft=fr/24;fa,fb=srv.get(FM.mono(s['mc'],tA),ft+tA-lt),srv.get(FM.mono(s['mc'],tB),ft+tB-lt)
        sc.frame_set(fr);apply(srv.get(FM.mono(s['mc'],lt),ft));pa,pb=campose(s,tA),campose(s,tB)
        if pa[1].dot(pb[1])<0:pb[1].negate()
        campose(s,lt);nk=blur(fa,fb,fr,pa,pb);sc.frame_set(fr);sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.5;sc.render.motion_blur_position='CENTER'
    else:apply(srv.get(FM.mono(s['mc'],lt),fr/24));FM.camset(s,lt,cam);sc.render.use_motion_blur=False
    t1=time.time();l=f'{tmp}/f{fr:05d}.jpg';sc.render.filepath=l;bpy.ops.render.render(write_still=True);Q.put((l,d));n+=1;print('F',fr,s['id'],round(time.time()-t,1),'prep',round(t1-t,1),'mov',nk,flush=True)
    if a.status and n%3==1:
        try:open(a.status,'w').write(f'{a.ver} K{a.K}/{a.N} frames {n} last {fr} {round(time.time()-t,1)} s each {time.strftime("%H:%M:%S",time.gmtime())}\n')
        except Exception:pass
    if a.go and n%4==0:   # a new version replaces this one
        try:
            v=open(a.go).read().strip()
            if v and v!=a.ver:print('superseded by',v,flush=True);Q.put(None);th.join();os._exit(0)
        except Exception:pass
    return True
SK=set(a.skip.split(',')) if a.skip else set();ON=set(a.shotsonly.split(',')) if a.shotsonly else None
def want(fr):
    i=FM.locate(shots,fr)[0]['id'];return i not in SK and (ON is None or i in ON)
if a.only=='@all':fl=list(range(total))[a.K::a.N]
elif a.only=='@contact':
    L=[];q=0
    for z in shots:
        m=round(z['dur']*24);L+=[q+1,q+m//2,q+m-2];q+=m
    fl=L[a.K::a.N]
elif a.only:fl=[int(x) for x in a.only.split(',')][a.K::a.N]
else:
    ALL=json.load(open(a.todo)) if a.todo else list(range(total))
    ch=[ALL[c:c+a.chunk] for c in range(0,len(ALL),a.chunk)];fl=[f for i,c in enumerate(ch) if i%a.N==a.K for f in c]
fl=[f for f in fl if a.only or want(f)]
for f in fl:
    if n>=a.max:break
    one(f)
if not a.only and n<a.max:
    for r in range(40):   # then help the others: whatever is still missing, starting somewhere random
        time.sleep(20);have={x[:6] for x in os.listdir(a.out) if x.endswith('.jpg')};mis=[f for f in ALL if f'f{f:05d}' not in have and want(f)];print('missing',len(mis),flush=True)
        if not mis:break
        random.shuffle(mis) if len(mis)<60 else None
        k=random.randrange(len(mis));mis=mis[k:]+mis[:k]
        for f in mis:one(f)
Q.put(None);th.join();print('DONE',n,flush=True)
if CH:CH.wait()
