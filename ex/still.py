"""Test pictures.  blender -b BLEND -P ex/still.py -- --cams NAME,NAME --out DIR [--spp 64 --res 1920x1080 --cpu --cyc 11 --t 17]"""
import bpy,sys,os,time,json,argparse,math,subprocess
X=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(X,'am'));sys.path.insert(0,X)
import scene as SC,nlook as N
from mathutils import Vector
A=argparse.ArgumentParser();A.add_argument('--cams',default='wide');A.add_argument('--out',default='.');A.add_argument('--spp',type=int,default=64);A.add_argument('--thr',type=float,default=.02);A.add_argument('--res',default='1920x1080');A.add_argument('--cpu',action='store_true');A.add_argument('--cyc',type=int,default=11);A.add_argument('--t',type=float,default=16.4);A.add_argument('--blend',default='');A.add_argument('--exp',type=float,default=0.);A.add_argument('--sets',default='');A.add_argument('--views',default='')
a=A.parse_args(sys.argv[sys.argv.index('--')+1:])
if a.blend:bpy.ops.wm.open_mainfile(filepath=a.blend)
os.makedirs(a.out,exist_ok=True)
CAM={ # place, aim, lens, f-number, lamps
 'table':((-2.62,-3.05,1.16),(-2.12,-1.2,.98),38,2.8,(-2.245,-1.63,.80),{}),
 'wide':((-1.2,-11.2,1.75),(.15,0,2.35),27,0,None,dict(wall1=.35,wall2=.35,carousel=.3)),
 'left':((-9.0+1.2,-6.3,1.7),(-1.5,0,2.05),26,0,None,dict(carousel=.5,wall1=.5)),
 'ring':((-3.05,-1.55,1.55),(-5.35,.12,1.38),40,4,(-5.0,0,1.3),dict(carousel=.6)),
 'wall1':((-3.3,-2.3,2.25),(-1.6,0,2.0),35,4,(-1.7,0,2.0),dict(wall1=.8)),
 'rods':((.4,-2.6,4.35),(2.2,0,4.1),40,4,(2.0,0,4.2),dict(rods=.8)),
}
if a.views:
    VW=json.load(open(os.path.join(X,'views',a.views+'.json')));CAM.update(VW['cams']);a.cams=','.join(VW['cams']) if a.cams=='wide' else a.cams;a.sets=a.sets or json.dumps(VW.get('sets',{'':{}}))
sc=bpy.context.scene;t0=time.time();SETS=json.loads(a.sets) if a.sets else {'':{}};N.night(sc,exposure=a.exp);g=N.cycles(sc,a.spp,a.thr,not a.cpu);print('gpu',g,flush=True)
os.environ['PATH']=os.path.dirname(os.environ.get('EX_NODE','x'))+os.pathsep+os.environ['PATH']
SC.apply(SC.getframe('A,B,C,D,E,F,G'.split(','),a.cyc,a.t))
cd=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.sensor_width=36;cd.clip_end=300;cd.clip_start=.01
sc.render.resolution_x,sc.render.resolution_y=map(int,a.res.split('x'));sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93
print('ready',round(time.time()-t0,1),flush=True)
for sn,S in SETS.items():
  S=dict(S);mul=S.pop('spots',1.);N.night(sc,**{'exposure':a.exp,**S})
  for n in a.cams.split(','):
    p,q,l,fs,fo,lv=CAM[n];N.spots(sc,{k:v*mul for k,v in lv.items()});cam.location=p;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(Vector(q)-Vector(p)).to_track_quat('-Z','Y');cd.lens=l;cd.dof.use_dof=fs>0
    if fs:cd.dof.focus_distance=(Vector(fo)-Vector(p)).length;cd.dof.aperture_fstop=fs;cd.dof.aperture_blades=9
    t=time.time();sc.render.filepath=os.path.join(os.path.abspath(a.out),n+('_'+sn if sn else '')+'.jpg');bpy.ops.render.render(write_still=True);print('TIME',n,sn,round(time.time()-t,1),flush=True)
