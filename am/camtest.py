# camtest.py tests.json OUT [--st ...] [--res] [--spp]   stills from any camera at any machine moment: [{"n":"name","p":[..],"a":[..],"lens":..,"foc":..,"f":..,"mc":..,"mood":..,"fill":[..]}...]
import bpy,sys,os,json,argparse,math
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import scene as SC,lib,film as FM,look
A=argparse.ArgumentParser();A.add_argument('tests');A.add_argument('out');A.add_argument('--st',default='A,B,C,D,E,F,G');A.add_argument('--res',default='960x402');A.add_argument('--spp',type=int,default=6);A.add_argument('--threads',type=int,default=2);A.add_argument('--watch',type=int,default=0);a=A.parse_args()
os.makedirs(a.out,exist_ok=True)
SC.fresh();SC.build(a.st.split(','))
import H_flat;H_flat.flat()
srv=FM.Srv(a.st);sc=bpy.context.scene;cd=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.sensor_width=36;cd.clip_end=200;cd.clip_start=.005
SC.setup(a.res,a.spp);sc.render.threads_mode='FIXED';sc.render.threads=a.threads;sc.render.use_persistent_data=True;sc.cycles.seed=1
im=sc.render.image_settings;im.file_format='JPEG';im.quality=93
FL=bpy.data.lights.new('filmfill','AREA');FL.energy=0;FLo=bpy.data.objects.new('filmfill',FL);sc.collection.objects.link(FLo);FLo.visible_camera=False;FLo.visible_glossy=False;FLo.hide_render=True
from mathutils import Vector
def fill(f):
    if not f:FLo.hide_render=True;return
    FLo.hide_render=False;FLo.location=f[:3];FLo.rotation_euler=(Vector(f[3:6])-Vector(f[:3])).to_track_quat('-Z','Y').to_euler();FL.size=f[6];FL.energy=f[7];FL.color=f[8] if len(f)>8 else (1,.93,.84)
print('READY',flush=True)
import time
mood=None;seen=set()
while True:
    try:T=json.load(open(a.tests))
    except Exception:T=[];
    todo=[t for t in T if json.dumps(t) not in seen]
    for t in todo:
        seen.add(json.dumps(t));m=t.get('mood',0)
        if m!=mood:mood=m;look.look(sc,m)
        fill(t.get('fill'));look.wax(sc,t.get('wax',1.));look.flame(sc,m,t.get('ft',40),bool(t.get('candle')));SC.apply(srv.get(t['mc'],t.get('ft',40)))
        foc=t.get('foc') or math.dist(t['p'],t['a']);FM.camset(dict(cam=[[0,[*t['p'],*t['a'],t['lens'],foc,t.get('f',0)]]]),0,cam)
        t0=time.time();sc.render.filepath=a.out+'/'+t['n']+'.jpg';bpy.ops.render.render(write_still=True);print('T',t['n'],round(time.time()-t0,1),flush=True)
    if not a.watch:break
    if os.path.exists(a.out+'/STOP'):break
    time.sleep(1.5)
