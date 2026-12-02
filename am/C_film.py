# C_film.py ST cyc t camx,y,z atx,y,z lens WxH spp mood out : preview of some stations in the film's room and light
import bpy,sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import scene as SC,look
st,cyc,t,cam,at,lens,res,spp,mood,out=sys.argv[1:11];f=lambda s:tuple(map(float,s.split(',')))
SC.fresh();SC.build(st.split(','));SC.apply(SC.getframe(st.split(','),int(cyc),float(t)));SC.camera(f(cam),f(at),float(lens));SC.setup(res,int(spp));look.look(bpy.context.scene,mood)
bpy.context.scene.render.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True)
