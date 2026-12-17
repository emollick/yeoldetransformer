# F_prev.py : several preview views of station F (and others) in one Blender run.
#   ../ve/bin/python F_prev.py "name;cyc;t;cam x,y,z;at x,y,z;lens[;WxH]" ...   [--st F,A] [--spp 8] [--load x.blend] [--save x.blend]
import sys,os,argparse,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy,scene
from mathutils import Vector
a=argparse.ArgumentParser();a.add_argument('views',nargs='*');a.add_argument('--st',default='F');a.add_argument('--spp',type=int,default=8);a.add_argument('--res',default='800x600');a.add_argument('--load');a.add_argument('--save');a=a.parse_args()
if a.load and os.path.exists(a.load):bpy.ops.wm.open_mainfile(filepath=a.load)
else:scene.fresh();scene.build(a.st.split(','))
if a.save:bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
s=bpy.context.scene
s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;n=s.world.node_tree;bg=n.nodes['Background']
import math
g=n.nodes.new('ShaderNodeTexGradient');tc=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');cr=n.nodes.new('ShaderNodeValToRGB')
mp.inputs['Rotation'].default_value=(0,math.pi/2,0);n.links.new(tc.outputs['Generated'],mp.inputs['Vector']);n.links.new(mp.outputs['Vector'],g.inputs['Vector']);n.links.new(g.outputs['Color'],cr.inputs['Fac'])
cr.color_ramp.elements[0].color=(.10,.09,.08,1);cr.color_ramp.elements[1].color=(.75,.8,.9,1);n.links.new(cr.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=.7
import lib
me=bpy.data.meshes.new('fl');me.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]);me.materials.append(lib.mat('cream'));s.collection.objects.link(bpy.data.objects.new('fl',me))
L=[]
def area(loc,at,size,e,c):
    l=bpy.data.lights.new('k','AREA');l.energy=e;l.size=size;l.color=c;o=bpy.data.objects.new('k',l);o.location=loc;o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o);L.append(o)
for v in a.views:
    f=v.split(';');name,cyc,t=f[0],int(f[1]),float(f[2]);cam,at=[tuple(map(float,x.split(','))) for x in f[3:5]];lens=float(f[5]);res=f[6] if len(f)>6 else a.res
    for o in L:bpy.data.objects.remove(o)
    L.clear()
    C,A=Vector(cam),Vector(at);d=(A-C);D=d.length;r=d.normalized().cross(Vector((0,0,1))).normalized();up=Vector((0,0,1))
    k=max(.35,min(1,D/5));e=D*D*k
    area(C-r*D*.7+up*D*.6,A,D*.5,e*34,(1,.95,.87));area(C+r*D*.9+up*D*.25,A,D*.45,e*14,(.82,.89,1));area(A+up*D*1.2+d.normalized()*D*.35,A,D*.7,e*16,(1,1,1))
    scene.apply(scene.getframe(a.st.split(','),cyc,t))
    for o in list(bpy.data.objects):
        if o.type=='CAMERA':bpy.data.objects.remove(o)
    scene.camera(cam,at,lens);scene.setup(res,a.spp);s.render.filepath=os.path.abspath(f'prev/{name}.png');bpy.ops.render.render(write_still=True)
