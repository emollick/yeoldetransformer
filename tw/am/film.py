# film.py SHOTS.json outdir start end step [--res 1600x670 --spp 14]   renders global frames [start,end) (24 fps) to outdir/f%05d.png
import bpy,sys,os,json,subprocess,math,time,argparse
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import scene as SC,lib
from mathutils import Vector
FPS=24
def lerp(a,b,k):return [x+(y-x)*k for x,y in zip(a,b)]
def sm(x):x=max(0,min(1,x));return x*x*x*(x*(6*x-15)+10)
def keyed(keys,t,linear=False): # keys [[t,[..vals]]]; smooth between successive keys (ease in/out) or catmull
    if t<=keys[0][0]:return keys[0][1]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<=b:
            k=(t-a)/(b-a);return lerp(va,vb,k if linear else sm(k))
    return keys[-1][1]
def mono(keys,t): # piecewise-linear machine time, keys [[t,c*24+tick]]
    if t<=keys[0][0]:return keys[0][1]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<=b:return va+(vb-va)*(t-a)/(b-a)
    return keys[-1][1]
def locate(shots,fr):
    a=0
    for s in shots:
        n=round(s['dur']*FPS)
        if fr<a+n:return s,(fr-a)/FPS
        a+=n
    return shots[-1],shots[-1]['dur']
class Srv:
    def __init__(s,st,psi='.4'):
        s.p=subprocess.Popen(['node',H+'/server.mjs',st],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,env=dict(os.environ,PSI0=psi),bufsize=1)
    def get(s,mt,ft=None):
        c=int(mt//24);t=mt-c*24
        s.p.stdin.write(json.dumps(dict(c=c,t=round(t,5),ft=ft))+'\n');s.p.stdin.flush();return json.loads(s.p.stdout.readline())
def camset(s,lt,cam):
    k=keyed(s['cam'],lt,s.get('lin',False)) # [px,py,pz, ax,ay,az, lens, focus, fstop]
    p=Vector(k[:3]);a=Vector(k[3:6]);cam.location=p;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(a-p).to_track_quat('-Z','Y');c=cam.data;c.lens=k[6]
    if len(k)>7 and k[8]>0:c.dof.use_dof=True;c.dof.focus_distance=k[7];c.dof.aperture_fstop=k[8];c.dof.aperture_blades=9
    else:c.dof.use_dof=False
if __name__=='__main__':
    A=argparse.ArgumentParser();A.add_argument('shots');A.add_argument('out');A.add_argument('frames');A.add_argument('--res',default='1600x670');A.add_argument('--spp',type=int,default=14);A.add_argument('--st',default='A,B,C,D,E,F,G');A.add_argument('--threads',default='0');a=A.parse_args()
    os.environ['THREADS']=a.threads;shots=json.load(open(a.shots));os.makedirs(a.out,exist_ok=True)
    SC.fresh();SC.build(a.st.split(','));srv=Srv(a.st)
    if 'G' not in a.st:SC.light()
    import look
    sc=bpy.context.scene;cd=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.sensor_width=36;cd.clip_end=200;cd.clip_start=.005
    SC.setup(a.res,a.spp)
    if a.threads=='0':sc.render.threads_mode='AUTO'
    c=sc.cycles;sc.render.use_persistent_data=True;c.seed=1
    mood=None
    fl=[]
    for part in a.frames.split(','):
        if '-' in part:
            x=part.split('-');st=int(x[2]) if len(x)>2 else 1;fl+=range(int(x[0]),int(x[1]),st)
        else:fl.append(int(part))
    for fr in fl:
        fn=f'{a.out}/f{fr:05d}.png'
        if os.path.exists(fn):continue
        t0=time.time();s,lt=locate(shots,fr);mt=mono(s['mc'],lt);f=srv.get(mt,fr/24);SC.apply(f)
        if s.get('mood','day')!=mood:mood=s.get('mood','day');look.look(sc,mood)
        camset(s,lt,cam);sc.render.filepath=fn+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(fn+'.tmp.png',fn);print('F',fr,s['id'],round(time.time()-t0,1),flush=True)
