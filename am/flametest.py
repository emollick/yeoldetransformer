import bpy,sys,os,json,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import scene as SC,lib,film as FM,look
SC.fresh();SC.build(['G']);import H_flat;H_flat.flat()
sc=bpy.context.scene;cd=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.sensor_width=36;cd.clip_end=200;cd.clip_start=.005
srv=FM.Srv('G');SC.apply(srv.get(0,2.0))
SC.setup('1920x804',12);sc.render.threads_mode='AUTO'
im=sc.render.image_settings;im.file_format='JPEG';im.quality=95
sc.render.use_border=True;sc.render.use_crop_to_border=True
V={'a':.85,'b':1.2,'c':1.8}
shots=json.load(open('film_new.json'))['shots'];S={s['id']:s for s in shots}
for nm,lt,mood,bx in (('tea',5.0,0.,(.19,.30,.30,.62)),('cold',3.0,None,(0,1,0,1))):
    s=S[nm];m=s.get('mood',0) if mood is None else mood
    look.look(sc,m);sc.cycles.samples=12
    FM.camset(s,lt,cam);b=sc.render;b.border_min_x,b.border_max_x,b.border_min_y,b.border_max_y=bx
    if nm=='cold':b.resolution_percentage=40
    for k,e in V.items():
        look.flame(sc,m,2.0,True);bpy.data.materials['G.flame'].node_tree.nodes['fl_em'].inputs[1].default_value=e
        sc.render.filepath=f'/home/user/w/revs/flame_{nm}_{k}.jpg';bpy.ops.render.render(write_still=True);print('R',nm,k,m,flush=True)
