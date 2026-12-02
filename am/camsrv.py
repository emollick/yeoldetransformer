# persistent preview server: watches prev/jobs/*.json each a list of {name,mt,cam:[px,py,pz,ax,ay,az,lens,focus,fstop],mood,res,spp}
import bpy,sys,os,json,time,glob,importlib
H='/home/user/w/am';sys.path.insert(0,H);os.chdir(H);os.environ['THREADS']=os.environ.get('THREADS','3')
import scene as SC,film as FM,look
SC.fresh();SC.build('A,B,C,D,E,F,G'.split(','))
try:
    import H_flat;H_flat.flat();print('flat ok')
except Exception as e:print('flat',e)
srv=FM.Srv('A,B,C,D,E,F,G');sc=bpy.context.scene;cd=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.sensor_width=36;cd.clip_end=200;cd.clip_start=.005
SC.setup('960x402',6);sc.render.use_persistent_data=True
os.makedirs('prev/jobs',exist_ok=True);os.makedirs('prev/j',exist_ok=True);print('READY',flush=True);mood=None
while True:
    js=sorted(glob.glob('prev/jobs/*.json'))
    if not js:time.sleep(.5);continue
    for jf in js:
        try:jobs=json.load(open(jf))
        except Exception:time.sleep(.3);continue
        os.remove(jf)
        for j in jobs:
            if j.get('reload'):importlib.reload(look);mood=None;continue
            t=time.time();SC.apply(srv.get(j['mt']));w,h=map(int,j.get('res','960x402').split('x'));sc.render.resolution_x=w;sc.render.resolution_y=h;sc.cycles.samples=j.get('spp',6)
            if j.get('mood',0.0)!=mood:mood=j.get('mood',0.0);look.look(sc,mood)
            FM.camset(dict(cam=[[0,j['cam']]]),0,cam);sc.render.filepath=f"{H}/prev/j/{j['name']}.png";bpy.ops.render.render(write_still=True);print('J',j['name'],round(time.time()-t,1),flush=True)
