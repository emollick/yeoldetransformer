import bpy,sys,os,math,time
H='/home/user/w/am';sys.path.insert(0,H);os.environ['THREADS']='2'
import scene as SC,film as FM,look
from mathutils import Vector
st=sys.argv[1];SC.fresh();SC.build(st.split(','));srv=FM.Srv(st);sc=bpy.context.scene
try:
    import H_flat;H_flat.flat()
except Exception as e:print(e)
cd=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.sensor_width=36;cd.clip_end=200;cd.clip_start=.005
SC.setup('960x402',6);sc.render.threads_mode='FIXED';sc.render.threads=3;look.look(sc,0);sc.render.use_persistent_data=True
CAMS={'A':((-.35,-1.35,2.35),(1.35,0,2.0),35,5),'B':((1.6,-2.3,2.05),(1.6,0,1.95),40,5),'C':((3.4,-1.4,2.4),(1.7,0,1.95),35,5),'D':((1.0,-1.6,1.9),(1.8,0,1.75),38,4),'E':((1.5,-1.55,1.62),(1.65,0,1.53),38,4),'F':((-.2,-1.0,1.75),(1.2,0,1.75),32,5)}
for spec in sys.argv[2:]:
    n,t=spec.split('@');t=float(t);p,a,l,fs=CAMS[n];SC.apply(srv.get(5*24+t,97))
    cam.location=p;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(Vector(a)-Vector(p)).to_track_quat('-Z','Y');cd.lens=l;cd.dof.use_dof=True;cd.dof.focus_distance=math.dist(p,a);cd.dof.aperture_fstop=fs;cd.dof.aperture_blades=9
    t0=time.time();sc.render.filepath=f'/home/user/w/revs/w2_{n}_{t}.png';sc.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True);print('DONE',n,t,round(time.time()-t0,1),flush=True)
