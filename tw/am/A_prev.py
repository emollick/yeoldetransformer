# A_prev.py : test renders for station A with temporary tablets (E owns the real ones).
#   THREADS=1 ../ve/bin/python A_prev.py out_prefix cyc t cam at lens res spp [; next ...]     cam/at as x,y,z
# several shots may be given separated by ';' : each "name cyc t cam at lens res spp"
import sys,os,math,json,bpy,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import scene,lib,tablet
from mathutils import Matrix,Vector
def tablets_for(cyc,t):
    import subprocess
    return json.loads(subprocess.check_output(['node',H+'/A_tabs.mjs',str(cyc),str(t)]))
def main():
    shots=' '.join(sys.argv[1:]).split(';');scene.fresh()
    t0=time.time();m=__import__('st_A');m.build(lib.B('A'));print('built A',round(time.time()-t0,1),'s')
    nv=sum(len(me.vertices) for me in bpy.data.meshes if me.users);print('verts (unique meshes)',nv,'meshes',sum(1 for me in bpy.data.meshes if me.users),'objects',len(bpy.data.objects))
    scene.light();tb=lib.B('Etest');tabs={};last=None
    for sh in shots:
        a=sh.split()
        if not a:continue
        name,cyc,t,cam,at,lens,res,spp=a[0],int(a[1]),float(a[2]),a[3],a[4],float(a[5]),a[6],int(a[7])
        f=lambda s:tuple(map(float,s.split(',')))
        scene.apply(scene.getframe(['A'],cyc,t));T=tablets_for(cyc,t);seen=set()
        for i,(v,x,y,z,yaw) in enumerate(T):
            if v not in tabs:tabs[v]=tablet.tablet(tb,v)
            o=bpy.data.objects.get('tt%d'%i)
            if o is None:o=bpy.data.objects.new('tt%d'%i,tabs[v]);tb.col.objects.link(o)
            o.data=tabs[v];o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,'Z');o.hide_render=False;seen.add(o.name)
        for o in tb.col.objects:
            if o.name.startswith('tt') and o.name not in seen:o.hide_render=True
        scene.camera(f(cam),f(at),lens);scene.setup(res,spp);bpy.context.scene.render.filepath=H+'/prev/'+name+'.png';t1=time.time();bpy.ops.render.render(write_still=True);print('rendered',name,round(time.time()-t1,1),'s',flush=True)
if __name__=='__main__':main()
