# E_prev.py : several previews from one build.  ../ve/bin/python E_prev.py [--st E,A] [--sheet name:cols] name:cyc:t:camx,camy,camz:atx,aty,atz:lens[:res[:spp]] ...   -> prev/E_name.png
#   a camera written @dx,dy,dz follows the tablet that is being delivered (cam = tablet + d, aim = tablet + the at field) ; --sheet joins all pictures into prev/E_<name>.png
import sys,os,bpy,time,json,subprocess
import numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);os.chdir(H)
import scene
a=sys.argv[1:];st=['E'];sheet=None
while a and a[0].startswith('--'):
    if a[0]=='--st':st=a[1].split(',')
    if a[0]=='--sheet':sheet=a[1].split(':')
    a=a[2:]
def tab(c,t):
    js="import('%s/st_E.js').then(async E=>{const {Machine}=await import('%s/core.js'),{VOC,model}=await import('%s/frame.mjs');const M=new Machine(model(),VOC),Ps=M.session('IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x)),{T:.6});const S=M.state(Ps[%d],%f);let T;if(S.t>=E.G.TIN)T=E.delivered(S);else{T={p:[-.05+.22*S.choice,.15,E.G.ZM]}}process.stdout.write(JSON.stringify(T.p))})"%(H,H,H,c,t)
    return json.loads(subprocess.check_output(['node','--input-type=module','-e',js],cwd=H))
scene.fresh();scene.build(st);f=lambda s:tuple(map(float,s.split(',')));done=[]
if 'G' not in st:scene.light()
for s in a:
    q=s.split(':');n,cyc,t,cam,at,lens=q[:6];res=q[6] if len(q)>6 and q[6] else '900x700';spp=int(q[7]) if len(q)>7 else 10
    if cam[0]=='@':p=tab(int(cyc),float(t));cam=tuple(x+y for x,y in zip(p,f(cam[1:])));at=tuple(x+y for x,y in zip(p,f(at)))
    else:cam,at=f(cam),f(at)
    t0=time.time();scene.apply(scene.getframe(st,int(cyc),float(t)));scene.camera(cam,at,float(lens));scene.setup(res,spp)
    if 'G' in st:
        import look;look.look(bpy.context.scene,os.environ.get('MOOD','day'))
    fn=f'{H}/prev/E_{n}.png';bpy.context.scene.render.filepath=fn;bpy.ops.render.render(write_still=True);print(n,round(time.time()-t0,1),'s',flush=True);done.append(fn)
if sheet:
    P=[]
    for fn in done:
        im=bpy.data.images.load(fn);w,h=im.size;P.append(np.array(im.pixels[:],np.float32).reshape(h,w,4)[::-1])
    nc=int(sheet[1]);w=max(p.shape[1] for p in P);h=max(p.shape[0] for p in P);nr=(len(P)+nc-1)//nc;S=np.ones((nr*h,nc*w,4),np.float32)
    for i,p in enumerate(P):r,c=divmod(i,nc);S[r*h:r*h+p.shape[0],c*w:c*w+p.shape[1]]=p
    im=bpy.data.images.new('s',nc*w,nr*h);im.pixels[:]=S[::-1].ravel();im.filepath_raw=f'{H}/prev/E_{sheet[0]}.png';im.file_format='PNG';im.save()
