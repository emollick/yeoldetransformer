# scene.py: build stations, apply a frame, render. usage:
#   ../ve/bin/python scene.py --st A,B --cyc 5 --t 3.2 --cam x,y,z --at x,y,z [--lens 50] [--res 960x540] [--spp 12] [--out a.png] [--words IS THE TEA HOT ?] [--save f.blend] [--clay]
import bpy,sys,os,json,subprocess,argparse,importlib,math,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import lib
from mathutils import Vector,Quaternion,Matrix
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def build(st):
    for s in st:
        if os.path.exists(f'{H}/st_{s}.py'):
            m=importlib.import_module('st_'+s);t=time.time();m.build(lib.B(s));print('built',s,round(time.time()-t,1),'s',flush=True)
def getframe(st,cyc,t,words=()):
    return json.loads(subprocess.check_output(['node',H+'/frame.mjs',','.join(st),str(cyc),str(t),*words]))
CORDS={}
def apply(fr):
    miss=[]
    for n,v in fr['nodes'].items():
        o=bpy.data.objects.get(n)
        if o is None:miss.append(n);continue
        o.rotation_mode='QUATERNION';o.location=v[:3];o.rotation_quaternion=(v[6],v[3],v[4],v[5])
    for n,c in fr['cords'].items():
        cu=bpy.data.curves.get('cord.'+n)
        if cu is None:
            cu=bpy.data.curves.new('cord.'+n,'CURVE');cu.dimensions='3D';cu.bevel_resolution=2;cu.use_fill_caps=True;cu.materials.append(lib.mat(c['c']));bpy.context.scene.collection.objects.link(bpy.data.objects.new('cord.'+n,cu))
        cu.bevel_depth=c['r'];cu.splines.clear();sp=cu.splines.new('POLY');sp.points.add(len(c['p'])-1);sp.points.foreach_set('co',[x for p in c['p'] for x in (*p,1)])
    if miss:print('MISSING nodes',len(miss),miss[:8])
    if fr['nodes']:
        for o in bpy.data.objects:
            if o.get('mv') and o.name not in fr['nodes']:print('UNPLACED',o.name);break
def light():
    s=bpy.context.scene;s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;n=s.world.node_tree;bg=n.nodes['Background']
    g=n.nodes.new('ShaderNodeTexGradient');tc=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');cr=n.nodes.new('ShaderNodeValToRGB')
    mp.inputs['Rotation'].default_value=(0,math.pi/2,0);n.links.new(tc.outputs['Generated'],mp.inputs['Vector']);n.links.new(mp.outputs['Vector'],g.inputs['Vector']);n.links.new(g.outputs['Color'],cr.inputs['Fac'])
    cr.color_ramp.elements[0].color=(.06,.055,.05,1);cr.color_ramp.elements[1].color=(.75,.8,.9,1);n.links.new(cr.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=.5
    def area(loc,at,size,e,c=(1,1,1),sy=None):
        l=bpy.data.lights.new('k','AREA');l.energy=e;l.size=size;l.color=c
        if sy:l.shape='RECTANGLE';l.size_y=sy
        o=bpy.data.objects.new('k',l);o.location=loc;o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o)
    area((-7,-6,6),(0,0,2),5,900,(1,.95,.86));area((8,-5,5),(0,0,2),4,450,(.8,.88,1));area((0,2,7),(0,0,2),5,300)
    me=bpy.data.meshes.new('fl');me.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]);me.materials.append(lib.mat('cream'));s.collection.objects.link(bpy.data.objects.new('fl',me))
    me=bpy.data.meshes.new('wl');me.from_pydata([(-30,4,0),(30,4,0),(30,4,20),(-30,4,20)],[],[(0,1,2,3)]);me.materials.append(lib.mat('cream'));s.collection.objects.link(bpy.data.objects.new('wl',me))
def camera(p,at,lens=50,dof=None):
    s=bpy.context.scene;c=bpy.data.cameras.new('cam');c.lens=lens;o=bpy.data.objects.new('cam',c);o.location=p;o.rotation_euler=(Vector(at)-Vector(p)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o);s.camera=o;c.clip_end=200;c.clip_start=.01
def setup(res='960x540',spp=12):
    s=bpy.context.scene;r=s.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=map(int,res.split('x'));c=s.cycles;c.samples=spp;c.use_denoising=True;c.max_bounces=5;c.use_adaptive_sampling=True;r.threads_mode='FIXED';r.threads=int(os.environ.get('THREADS','2'));s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
if __name__=='__main__':
    a=argparse.ArgumentParser();A=a.add_argument
    A('--st');A('--cyc',type=int,default=5);A('--t',type=float,default=3);A('--cam',default='0,-9,3');A('--at',default='0,0,2');A('--lens',type=float,default=50);A('--res',default='960x540');A('--spp',type=int,default=12);A('--out',default='out.png');A('--words',nargs='*',default=[]);A('--save');A('--noroom',action='store_true')
    a=a.parse_args();st=a.st.split(',');fresh();build(st);f=lambda s:tuple(map(float,s.split(',')))
    if not(a.noroom) and not('G' in st):light()
    apply(getframe(st,a.cyc,a.t,a.words));camera(f(a.cam),f(a.at),a.lens);setup(a.res,a.spp)
    if a.save:bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
    bpy.context.scene.render.filepath=os.path.abspath(a.out);bpy.ops.render.render(write_still=True)
