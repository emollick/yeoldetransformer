"""Renders pictures of the film.   blender -b base2.blend -P ex/render.py -- MODE [options]        spec: ex/film.json (made by film.py; all times in seconds of the film)
 still   --shots A,B (default all) --n 3 (that many per shot) or --at A@12.5,B@40    --out DIR      test pictures
 run     --shots A,B  --step 1 --fr DIR                                              every picture of the shots, into FR/ID_HASH/00001.jpg (number = place in the shot); goes on where it stopped
 options --res 1920x1080 --spp 64 --thr .02 --mb 1 --cpu --rev N --crop 480,270,1440,810 (only this part of the picture, in dots from the upper left) --cap N (never more samples than this, for previews)"""
import bpy,sys,os,json,time,math,argparse,subprocess,threading,hashlib,random
X=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(X,'am'));sys.path.insert(0,X)
for p in(os.environ.get('EX_BPKGS'),r'D:\cth\bpkgs'):
    if p and os.path.isdir(p):sys.path.append(p)
import scene as SC,look as LK,nlook as N,props as P
from mathutils import Vector,Matrix,Quaternion
A=argparse.ArgumentParser();A.add_argument('mode');A.add_argument('--spec',default=X+'/film.json');A.add_argument('--shots',default='');A.add_argument('--n',type=int,default=3);A.add_argument('--at',default='');A.add_argument('--out',default='.');A.add_argument('--fr',default='');A.add_argument('--res',default='1920x1080');A.add_argument('--spp',type=int,default=64);A.add_argument('--thr',type=float,default=.02);A.add_argument('--mb',type=int,default=1);A.add_argument('--step',type=int,default=1);A.add_argument('--cpu',action='store_true');A.add_argument('--blend',default='');A.add_argument('--save',default='');A.add_argument('--limit',type=float,default=0);A.add_argument('--part',default='');A.add_argument('--q',type=int,default=97);A.add_argument('--fmt',default='');A.add_argument('--crop',default='');A.add_argument('--cap',type=int,default=999)
a=A.parse_args(sys.argv[sys.argv.index('--')+1:])
if a.blend:bpy.ops.wm.open_mainfile(filepath=a.blend)
FPS=24;t00=time.time();F=json.load(open(a.spec));SHOTS=F['shots'];sc=bpy.context.scene;FILM=X
def say(*q):print(*q,flush=True)
# ------------------------------------------------------------------------------------------------ the machine's movements
class Kin:
    def __init__(s):
        s.p=subprocess.Popen([os.environ.get('EX_NODE','node'),X+'/kin.mjs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,bufsize=1);s.p.stderr.readline();s.c={};s.lk=threading.Lock()
        threading.Thread(target=lambda:[sys.stderr.write(l) for l in s.p.stderr],daemon=True).start()
    def ask(s,q):
        k=json.dumps(q)
        with s.lk:
            if k in s.c:return s.c[k]
            s.p.stdin.write(json.dumps(dict(q=q))+'\n');s.p.stdin.flush();r=json.loads(s.p.stdout.readline())
            if 'err' in r:raise RuntimeError(r['err'])
            if len(s.c)>3:s.c.clear()
            s.c[k]=r['f'];return r['f']
K=Kin()
# ------------------------------------------------------------------------------------------------ keys
EZ=dict(io=lambda x:x*x*x*(x*(6*x-15)+10),lin=lambda x:x,o=lambda x:1-(1-x)**2.2,i=lambda x:x**2.2,s=lambda x:x*x*(3-2*x),step=lambda x:0.,oi=lambda x:.35*x+.65*x*x*(3-2*x))
def lerp(p,q,k):
    if isinstance(p,(list,tuple)):return [lerp(x,y,k) for x,y in zip(p,q)]
    if isinstance(p,str):return p
    return p+(q-p)*k
def ev(v,t,ease='s'):
    "a number, or [[time,value(,ease of the way to the next)],...]"
    if not(isinstance(v,list) and v and isinstance(v[0],list)):return v
    if t<=v[0][0]:return v[0][1]
    for p,q in zip(v,v[1:]):
        if t<q[0]:e=EZ[p[2] if len(p)>2 else ease];return lerp(p[1],q[1],e((t-p[0])/(q[0]-p[0])))
    return v[-1][1]
# ------------------------------------------------------------------------------------------------ set up once
P.build(sc);N.night(sc,rope=False);GPU=N.cycles(sc,a.spp,a.thr,not a.cpu)
cd=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',cd);sc.collection.objects.link(cam);sc.camera=cam;cam.rotation_mode='QUATERNION';cd.sensor_width=36;cd.clip_end=400;cd.clip_start=.008;cd.dof.aperture_blades=9
R=sc.render;R.resolution_x,R.resolution_y=map(int,a.res.split('x'));R.resolution_percentage=100;R.dither_intensity=1.;sc.cycles.seed=1
if a.crop:x0,y0,x1,y1=(float(v) for v in a.crop.split(','));R.use_border=R.use_crop_to_border=True;R.border_min_x,R.border_max_x=x0/R.resolution_x,x1/R.resolution_x;R.border_min_y,R.border_max_y=1-y1/R.resolution_y,1-y0/R.resolution_y
im=R.image_settings
if a.fmt=='png':im.file_format='PNG';im.color_depth='16'
else:im.file_format='JPEG';im.quality=a.q
NX=10
for i in range(NX):N.lamp('N.x%d'%i,'SPOT',(0,0,20+i),(0,0,0),0.,N.TUNG,spot_size=.5,spot_blend=.6,shadow_soft_size=.05)
F0=K.ask([dict(s='main',mt=11*24+16.4,ft=0.)])[0];MOV=set(F0['nodes'])
def stay():
    "what is used once gets a twin far below that no ray meets: so Cycles keeps it on the card instead of sending it anew for every picture"
    use={};n=0
    for o in sc.objects:
        if o.type=='MESH' and o.data:use.setdefault(o.data.name,[]).append(o)
    for v in use.values():
        o=v[0]
        if len(v)>1 or len(o.data.vertices)<60 or o.modifiers or o.name.startswith(('G.steam','P.','G.flame','G.waxbody','G.waxpool')) or o.hide_render:continue
        t=bpy.data.objects.new('zz',o.data);sc.collection.objects.link(t);t.location=(0,0,-6000);n+=1
        for f in('camera','diffuse','glossy','transmission','shadow'):setattr(t,'visible_'+f,False)
    return n
say('twins',stay(),'objects',len(sc.objects),'gpu',GPU,'ready',round(time.time()-t00,1),'s')
OB={};LV={}
def ob(n):
    o=OBn(n);return o
def OBn(n):
    o=OB.get(n)
    if o is None:
        o=bpy.data.objects.get(n)
        if o is not None:OB[n]=o
    return o
def put_nodes(fr):
    miss=[]
    for n,v in fr['nodes'].items():
        if LV.get(n)==v:continue
        o=OBn(n)
        if o is None:miss.append(n);continue
        if o.rotation_mode!='QUATERNION':o.rotation_mode='QUATERNION'
        o.location=v[:3];o.rotation_quaternion=(v[6],v[3],v[4],v[5]);LV[n]=v
        if n in KEYED:POSE[n]=v[:3];QP[n]=(v[6],v[3],v[4],v[5])
    c={n:c for n,c in fr['cords'].items() if LV.get('cord.'+n)!=c}
    for n,v in c.items():LV['cord.'+n]=v
    if c:SC.apply(dict(nodes={},cords=c))
    if miss:say('MISSING',len(miss),miss[:6])
# ---- motion blur: places a quarter of a picture before and after; only what really moves gets keys (180 degree shutter)
REACH={};KEYED={}
def reach(o):
    r=REACH.get(o.name)
    if r is None:
        r=max((abs(c) for v in o.bound_box for c in v),default=0)
        for c in o.children_recursive:r=max(r,max((abs(c_) for v in c.bound_box for c_ in v),default=0)+c.location.length)
        REACH[o.name]=r
    return r
def unkey():
    "at the start of a shot: nothing has keys any more. (Taking keys away or giving them makes Blender sort out all 9000 objects anew, .6 s three times over; so it is done once a shot, for everything that moves in it)"
    for o,_ in KEYED.values():o.animation_data_clear()
    KEYED.clear()
    for q in[q for q in bpy.data.actions if not q.users]:bpy.data.actions.remove(q)
def curves(o):
    for l in o.animation_data.action.layers:
        for s in l.strips:
            for cb in s.channelbags:yield from cb.fcurves
def givekeys(o,fr):
    for f in(fr-.25,fr+.25):o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
    C=sorted(curves(o),key=lambda c:(c.data_path!='location',c.array_index))
    for c in C:
        for k in c.keyframe_points:k.interpolation='LINEAR'
    KEYED[o.name]=(o,C)
def key2(o,p0,q0,p1,q1,fr):
    "o goes from p0, q0 to p1, q1 while the shutter is open"
    if q0.dot(q1)<0:q1=-q1
    if o.name not in KEYED:givekeys(o,fr)
    C=KEYED[o.name][1]
    for c,u,v in zip(C,(*p0,*q0),(*p1,*q1)):c.keyframe_points.foreach_set('co',(fr-.25,u,fr+.25,v))
    o.animation_data.action.update_tag();MOVES.add(o.name)
MOVES=set();QU=lambda v:Quaternion((v[6],v[3],v[4],v[5]))
ontime=lambda a,b:0<=(b['x']['cyc']-a['x']['cyc'])*24+b['x']['t']-a['x']['t']<.45                                   # the machine runs on between the two states and does not jump
def moving(k,v,w,o,on):
    d=math.dist(v[:3],w[:3]);g=2*math.acos(min(1,abs(sum(x*y for x,y in zip(v[3:7],w[3:7])))))
    far=.40 if on else .12                                                                              # further than that it is not a movement but something that is taken from one place and put down in another
    return not(d+g*reach(o)<3e-4 or g>1.4 or d>far or(d>.05 and k.startswith('G.steam')))
def blur_nodes(fa,fb,fr):
    n=0;A_,B_=fa['nodes'],fb['nodes'];on=ontime(fa,fb)
    for k,v in A_.items():
        w=B_.get(k)
        if w is None or v==w:continue
        o=OBn(k)
        if o is None or not moving(k,v,w,o,on):continue
        key2(o,v[:3],QU(v),w[:3],QU(w),fr);LV.pop(k,None);n+=1
    return n
def rest(fr):
    "what has keys but does not move in this picture stands still"
    for n,(o,C) in KEYED.items():
        if n in MOVES:continue
        for c,u in zip(C,(*POSE.get(n,o.location),*(QP.get(n) or o.rotation_quaternion))):c.keyframe_points.foreach_set('co',(fr-.25,u,fr+.25,u))
        o.animation_data.action.update_tag()
POSE={};QP={}
def premove(s,fr):
    "everything that will move at some time in this shot gets its keys now"
    m=(s.get('kin') or {}).get('mt');q=isinstance(m,list) and any('step' in z for z in m);n=max(8,int((s['t1']-s['t0'])*5));T_=[s['t0']+(i+.5)/FPS for i in range(frames(s))] if q else [s['t0']+(s['t1']-s['t0'])*i/n for i in range(n+1)];h=.25/FPS;W=set()   # where the machine is quick for a few pictures only (the ring between two tablets), every picture is looked at
    for t in T_:
        a_,b_=K.ask([kinq(s,t-h),kinq(s,t+h)]);A_,B_=a_['nodes'],b_['nodes'];on=ontime(a_,b_)
        for k,v in A_.items():
            if k in W:continue
            w=B_.get(k)
            if w is None or v==w:continue
            o=OBn(k)
            if o is not None and moving(k,v,w,o,on):W.add(k)
        ma,mb=pstate(s,t-h,a_['x']),pstate(s,t+h,b_['x'])
        for k,m in ma.items():
            if k not in W and k in mb and max(abs(m[i][j]-mb[k][i][j])*(1. if j==3 else .1) for i in range(3) for j in range(4))>1.2e-4:W.add(k)
    for k in W:
        o=OBn(k)
        if o is not None and o.type!='LIGHT':
            if o.rotation_mode!='QUATERNION':o.rotation_mode='QUATERNION'
            givekeys(o,fr)
    return len(W)
# ------------------------------------------------------------------------------------------------ what a shot asks for
def kinq(s,t):
    k=s.get('kin') or dict(s='main',mt=11*24+16.4);o={}
    for n,v in(k.get('o') or {}).items():
        if n=='wt':o['wt']=[[w[0],w[1],w[2],round(ev(w[3],t),5)] for w in v]
        elif n in('round','tea','t','lift'):o[n]=round(ev(v,t,'lin' if n=='round' else 's'),5)
        elif n=='rec':o['rec']=v
        elif n=='u':o['u']=[round(x,5) for x in ev(v,t)]
        else:o[n]=v
    q=dict(s=k['s'],mt=round(ev(k.get('mt',0),t,'lin'),5),ft=round(t+k.get('ft',0),5))
    if o:q['o']=o
    return q
CARO=(-5.3,.15);HIDE={}
def slotM(x,j):an=x['slot'][j];return Matrix.Translation((*CARO,0))@Matrix.Rotation(an,4,'Z')
def pstate(s,t,x):
    "places of all props at time t: {name: matrix}. What is not named lies far below"
    p=s.get('p') or {};M={}
    for c in p.get('cards',[]):
        S,md=c['s'],c.get('mode','lie');n=len(P.T.cards[S]);hide=set(c.get('hide',[]));ce=c.get('at')
        for k in range(n):
            nm=f'P.{S}.{k}'
            if k in hide:continue
            if md=='lie':m=P.lying(S,k,ce)
            elif md=='fall':
                r=random.Random(f'o{S}{k}');b=c['t0']+c['dt']*((9-k//10)*10+k%10+r.uniform(-4,4));m=P.falling(S,k,(t-b)/c.get('dur',.85),ce)
            elif md=='turn':
                if k in c['which']:r=random.Random(f't{S}{k}');b=c['t0']+c.get('spread',.9)*r.random();m=P.turning(S,k,(t-b)/c.get('dur',.6),ce)
                else:m=P.lying(S,k,ce)
            elif md=='wave':                                          # one after another is picked up and put back
                b=c['t0']+c['dt']*c.get('order',list(range(n))).index(k);u=(t-b)/c.get('dur',.7);h=math.sin(math.pi*P.sm(u))**1.0 if 0<u<1 else 0.;m=P.lifted(S,k,.10*h,-.35*h,ce)
            else:raise ValueError(md)
            M[nm]=m
        for q in c.get('move',[]):                                    # single cards with keys: k, keys of [dx,dy,height,tilt]
            v=ev(q['key'],t);M[f"P.{S}.{q['k']}"]=P.lifted(S,q['k'],v[2],v[3],ce,v[0],v[1])
    for b in p.get('big',[]):                                         # a sharper print of card k in its place, or a sheet at a place of its own
        P.bigcard(b['n'],b['f'],b.get('w',P.CW),b.get('h',P.CH_),b.get('rough',.78),b.get('spec',.25),b.get('bend',.0012))
        if 'k' in b:
            nm=f"P.{b['s']}.{b['k']}";m=M.pop(nm,None) or P.lying(b['s'],b['k'])
        elif 'slot' in b:m=slotM(x,b['slot'])@Matrix.Translation((.785,-.0035 if b.get('front',1) else .0035,ev(b.get('z',1.25),t)))@(Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))) if b.get('front',1) else Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1))))
        else:v=ev(b['at'],t);m=Matrix.Translation(v[:3])@Matrix.Rotation(math.radians(v[5]),4,'Z')@Matrix.Rotation(math.radians(v[3]),4,'X')@Matrix.Rotation(math.radians(v[4]),4,'Y')
        M['P.big.'+b['n']]=m
    if 'phone' in p:
        v=ev(p['phone']['at'],t);F_=P.phone_mats(P.table(v[0],v[1],v[2],v[3] if len(v)>3 else P.ZT))
        for n,m in zip(('P.ph.body','P.ph.face','P.ph.scr','P.easel'),F_):M[n]=m
    if 'plate' in p:M['P.plate']=Matrix.Translation(ev(p['plate'],t))
    if p.get('sea'):P.sea();M['P.sea']=Matrix()
    for h in p.get('hang',[]):M['P.hang']=Matrix.Translation(h)@Matrix.Rotation(math.radians(ev((p['tab'][0]['at']),t)[5]),4,'Z')
    if 'key' in p:v=ev(p['key'],t);M['P.key']=Matrix.Translation(v[:3])@Matrix.Rotation(math.radians(90),4,'X')@Matrix.Rotation(math.radians(v[3]),4,'Z')
    for i,q in enumerate(p.get('tab',[])):                            # a tablet somewhere: name of the object, place, turns about x y z in degrees; hang=1: on a cord of its own
        v=ev(q['at'],t);P.spare(q['o'])
        if q.get('hang'):P.spare(f'P.hg{i}');M[f'P.hg{i}']=Matrix.Translation(v[:3])@Matrix.Rotation(math.radians(v[5]),4,'Z')
        M[q['o']]=Matrix.Translation(v[:3])@Matrix.Rotation(math.radians(v[5]),4,'Z')@Matrix.Rotation(math.radians(v[4]),4,'Y')@Matrix.Rotation(math.radians(v[3]),4,'X')
    if p.get('bulbs'):
        for j in range(16):
            m=slotM(x,j);M[f'P.arm.{j}']=m;M[f'P.pearl.{j}']=m@Matrix.Translation((.600,0,1.4168))
            for q in(0,1):M[f'P.pl.{j}.{q}']=m@Matrix.Translation((.690,(.072 if q else -.072),1.402))
    return M
PN=[o.name for o in P.T.col.objects];PL={}
def put_props(s,t,x,xa,xb,ta,tb,fr):
    p=s.get('p') or {};M=pstate(s,t,x);MA=pstate(s,ta,xa) if a.mb else M;MB=pstate(s,tb,xb) if a.mb else M;n=0
    for o in P.T.col.objects:
        k=o.name;m=M.get(k)
        if m is None:
            if PL.get(k,0) is not None:o.matrix_world=P.AWAY;o.rotation_mode='QUATERNION';o.location=(0,0,-5000);PL[k]=None
            if k in KEYED:POSE[k]=(0,0,-5000);QP[k]=(1.,0.,0.,0.)
            continue
        if o.rotation_mode!='QUATERNION':o.rotation_mode='QUATERNION'
        p_,q_=m.to_translation(),m.to_quaternion();o.location=p_;o.rotation_quaternion=q_;PL[k]=1
        if k in KEYED:POSE[k]=tuple(p_);QP[k]=tuple(q_)
        ma,mb=MA.get(k),MB.get(k)
        if a.mb and ma is not None and mb is not None and o.type!='LIGHT' and max(abs(ma[i][j]-mb[i][j])*(1. if j==3 else .1) for i in range(3) for j in range(4))>1.2e-4 and ma[2][3]>-50 and mb[2][3]>-50:
            key2(o,ma.to_translation(),ma.to_quaternion(),mb.to_translation(),mb.to_quaternion(),fr);PL[k]=0;n+=1
    # brightness of the lamps over the words
    b=p.get('bulbs')
    if b:
        w=x['w'] if b=='w' else ev(b['w'],t) if isinstance(b,dict) and 'w' in b else x['w'];g=ev(p.get('bgain',1.),t)
        for j in range(16):
            k=max(0.,w[j])*g;o=bpy.data.objects[f'P.pearl.{j}']
            if abs(o['k']-k*13.)>1e-6:o['k']=k*13.;o.update_tag()
            for q in(0,1):bpy.data.lights[f'P.pl.{j}.{q}'].energy=k*7.
    elif PL.get('bulbs'):
        for j in range(16):
            for q in(0,1):bpy.data.lights[f'P.pl.{j}.{q}'].energy=0.
    PL['bulbs']=bool(b)
    if 'phone' in p:
        P.phone_pic(ev(p['phone']['pic'],t,'step'));P.T.scr.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=ev(p['phone'].get('glow',2.2),t)
    for q in p.get('tab',[]):
        if 'v' in q:
            if 'rounds' in q:
                r=int(ev(q['rounds'],t,'step'));me=P.onetab(model_round(r),q['v'],f"r{r}.{q['v']}")
            else:me=P.T.tabsets['main'][q['v']]
            o=bpy.data.objects[q['o']]
            if o.data!=me:o.data=me
    return n
def model_round(r):
    import numpy as np
    global RB
    try:RB
    except NameError:RB=np.fromfile(X+'/data/rounds.i16',np.int16).reshape(-1,732)/16384.
    v=RB[r];m={};i=0
    for n,h,w in(('K',24,2),('Q',24,3),('V',24,4),('R',24,4),('W1',12,8),('b',12,0),('W2',24,12),('c',24,0)):
        if w:m[n]=v[i:i+h*w].reshape(h,w).tolist();i+=h*w
        else:m[n]=v[i:i+h].tolist();i+=h
    return m
ENV=dict(moon=6.,sky=5.,skycam=.7,room=.8,table=2.5,exposure=.8,candle=1.,wax=1.,glow=1.,moondir=[-.842,.446,.305],dawn=0.);EL={}
def put_env(s,t,fr,nodes=None):
    base=Vector(nodes[s['follow']][:3]) if s.get('follow') and nodes else Vector()
    e={**ENV,**(F.get('env') or {}),**(s.get('env') or {})};e={k:ev(v,t) for k,v in e.items()}
    N.setenv(sc,**{k:e[k] for k in('moon','sky','skycam','room','table','exposure','glow','moondir','dawn')});LK.wax(sc,e['wax']);N.candle(sc,t,e['candle'])
    lv={k:ev(v,t) for k,v in(s.get('lv') or {}).items()};N.spots(sc,lv)
    L=s.get('sp',[])
    for i in range(NX):
        o=bpy.data.objects['N.x%d'%i]
        if i<len(L):
            q=L[i];w=ev(q.get('lv',1.),t)*q['w'];of=base if q.get('rel') else Vector();o.location=Vector(ev(q['p'],t))+of;o.rotation_quaternion=(Vector(ev(q['a'],t))+of-Vector(o.location)).to_track_quat('-Z','Y');d=o.data;d.energy=w;d.spot_size=math.radians(q.get('deg',30));d.spot_blend=q.get('blend',.7);d.shadow_soft_size=q.get('r',.05);d.color={'warm':N.WARM,'cool':N.COOL,'tung':N.TUNG,'white':(1.,.93,.84)}[q.get('c','tung')];N.VG(o,q.get('gl',1)>0)
            if o.hide_render:o.hide_render=False
        elif not o.hide_render:o.data.energy=0.;o.hide_render=True
def campose(s,t,nodes=None):
    k=ev(s['cam'],t,s.get('ease','io'));p,q=Vector(k[:3]),Vector(k[3:6])
    if s.get('follow') and nodes:o=Vector(nodes[s['follow']][:3]);p+=o;q+=o
    r=(q-p).to_track_quat('-Z','Y')
    if len(k)>9 and k[9]:r=r@Quaternion((0,0,1),math.radians(k[9]))
    return p,r,k
TEAT=dict(zip(('cup','steam'),P.tea_things()));say('cup',len(TEAT['cup']),'steam',len(TEAT['steam']))
TABM={'r15':lambda:model_round(15),'r30':lambda:model_round(30),'r100':lambda:model_round(100),'nomoon':lambda:json.load(open(X+'/am/model_nomoon.json')),'r0':lambda:model_round(0),'main':lambda:None}
SH=[None];NOM=[False]
def picture(s,t,path,number=1):
    "one picture of shot s at film time t"
    t1=time.time();fr=1000+number%5000;h=.25/FPS;ta,tb=t-h,t+h;MOVES.clear()
    if SH[0]!=s['id']:
        SH[0]=s['id'];first=1;unkey();POSE.clear();QP.clear();LV.clear();b_=PL.get('bulbs');PL.clear();PL['bulbs']=b_;sc.frame_set(fr)
        if a.mb:premove(s,fr)
        w=(s.get('p') or {}).get('tabs','main');P.tabset(w,TABM[w]())
    else:first=0
    q=[kinq(s,x) for x in((t,ta,tb) if a.mb else (t,))];f=K.ask(q);x=f[0]['x'];put_nodes(f[0]);put_env(s,t,fr,f[0]['nodes']);n=0
    if first and bool(s.get('nomach'))!=NOM[0]:                       # shots that never see the machine go without it
        NOM[0]=bool(s.get('nomach'))
        for o in sc.objects:
            if o.name[:2] in('A.','B.','C.','D.','E.','F.') or (o.name.startswith('cord.') and o.name[5:7]!='G.'):
                if NOM[0]:o['hr']=o.hide_render;o.hide_render=True
                else:o.hide_render=bool(o.get('hr',False))
    if first:                                                         # once a shot: the cup or its steam is not there
        for g,L_ in TEAT.items():
            for n_ in L_:
                o=bpy.data.objects.get(n_)
                if o:N.HR(o,g in ((s.get('p') or {}).get('hide') or []))
    if a.mb:n+=blur_nodes(f[1],f[2],fr)
    n+=put_props(s,t,x,f[1]['x'] if a.mb else x,f[2]['x'] if a.mb else x,ta,tb,fr)
    p,r,k=campose(s,t,f[0]['nodes']);cam.location=p;cam.rotation_quaternion=r;cd.lens=k[6];fs=k[8] if len(k)>8 else 0;cd.dof.use_dof=fs>0
    if fs>0:
        if 'fo' in s:n_=r@Vector((0,0,-1));cd.dof.focus_distance=max(.05,(Vector(ev(s['fo'],t))-p).dot(n_))                # keyed point that is sharp
        else:cd.dof.focus_distance=k[7] if k[7]>0 else ((Vector(k[3:6]) if not s.get('follow') else Vector(f[0]['nodes'][s['follow']][:3]))-p).length
        cd.dof.aperture_fstop=fs
    if a.mb:
        pa,ra,_=campose(s,ta,f[1]['nodes']);pb,rb,_=campose(s,tb,f[2]['nodes']);d=(pa-pb).length+3*2*math.acos(min(1,abs(ra.dot(rb))))
        POSE['cam']=tuple(p);QP['cam']=tuple(r)
        if d>1e-5:key2(cam,pa,ra,pb,rb,fr);n+=1
        rest(fr);sc.frame_set(fr);R.use_motion_blur=n>0;R.motion_blur_shutter=.5;R.motion_blur_position='CENTER'
    else:R.use_motion_blur=False
    sc.cycles.use_light_tree=s.get('tree',0)>0;sc.cycles.samples=min(a.cap,s.get('spp',a.spp));t2=time.time();R.filepath=path;bpy.ops.render.render(write_still=True);return round(t2-t1,2),round(time.time()-t2,2),n
frames=lambda s:max(1,round((s['t1']-s['t0'])*FPS))
SHOTS=[s for s in SHOTS if not s.get('field')]
W=set(a.shots.split(',')) if a.shots else None;L=[s for s in SHOTS if W is None or s['id'] in W or any(w.endswith('*') and s['id'].startswith(w[:-1]) for w in W)]
if a.save:
    L and None;bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save));say('saved')
if a.mode=='still':
    os.makedirs(a.out,exist_ok=True);J=[]
    if a.at:J=[(next(s for s in SHOTS if s['id']==x.split('@')[0]),float(x.split('@')[1])) for x in a.at.split(',')]
    else:
        for s in L:
            n=frames(s);at=s.get('stills') or [s['t0']+(n-1)/FPS*((i+.5)/a.n if a.n<3 else [.04+.92*i/(a.n-1) for i in range(a.n)][i]) for i in range(a.n)];J+=[(s,t) for t in at]
    if a.part:i,n=map(int,a.part.split('/'));J=J[i::n]
    for s,t in J:
        try:r=picture(s,t,os.path.abspath(f"{a.out}/{s['id']}_{t:06.2f}.jpg"),round(t*FPS));say('P',s['id'],round(t,2),*r)
        except Exception as e:
            import traceback;say('FAILED',s['id'],t,traceback.format_exc()[-900:])
else:
    V=F.get('ver','1');done=0
    def whole(d):
        "the finished pictures of a folder; one that was being written when the computer went off is full of noughts: away with it"
        o=set()
        for n in os.listdir(d):
            if n.endswith('.jpg') and not n.endswith('.t.jpg'):
                q=d+'/'+n
                try:
                    with open(q,'rb') as f:h=f.read(2);f.seek(-2,2);e=f.read(2)
                    if h==b'\xff\xd8' and e==b'\xff\xd9':o.add(n)
                    else:say('damaged',q);os.remove(q)
                except OSError:say('damaged',q)
        return o
    def folder(s):return os.path.join(a.fr,s['id']+'_'+hashlib.sha1(json.dumps([s,F.get('env'),V,a.res,a.spp,a.mb],sort_keys=True).encode()).hexdigest()[:8])
    def todo(s):
        d=folder(s);os.makedirs(d,exist_ok=True);have=whole(d);return [i for i in range(0,frames(s),a.step) if f'{i:05d}.jpg' not in have]
    for s in sorted(L,key=lambda s:s.get('prio',5)):
        m=todo(s)
        if not m:continue
        d=folder(s);lock=d+'/lock'
        try:
            if os.path.exists(lock) and time.time()-os.path.getmtime(lock)<240:continue
            open(lock,'w').write(str(os.getpid()))
        except OSError:continue
        t2=time.time();c=0
        for i in m:
            q=f'{d}/{i:05d}'
            try:r=picture(s,s['t0']+(i+.5)/FPS,os.path.abspath(q+'.t.jpg'),i);os.replace(q+'.t.jpg',q+'.jpg');c+=1;done+=1
            except Exception as e:
                import traceback;say('FAILED',s['id'],i,traceback.format_exc()[-900:]);r=()
                if c==0:break
            os.utime(lock)
            if c%24==1:say('F',s['id'],i,*r,round((time.time()-t2)/max(1,c),2))
            if a.limit and time.time()-t00>a.limit:os.remove(lock);say('time is up',done);sys.stdout.flush();os._exit(0)
        say('SHOT',s['id'],c,'pictures',round(time.time()-t2),'s');os.remove(lock)
say('DONE',round(time.time()-t00),'s');sys.stdout.flush();os._exit(0)
