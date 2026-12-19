# look.py : film look of the Answering Machine (station G).
#   look(scene,mood)          mood = 'day' | 'dusk' | 'night' or a float 0..2 (0 day, 1 dusk, 2 night; animate it: the sun creeps across the room)
#                             sets windows, sun, lamps, rim, ambient, sky, steam, AgX, exposure and the fast Cycles settings. Call AFTER scene.setup().
#   camera(scene,loc,at,lens,fstop,focus)   camera with depth of field      cycles(scene,spp,fine)   render settings only
#   steam(scene)              film shape of the vapour over the cup, from the positions of the G.steam nodes; look() installs it as a render_pre handler
#   POST                      an ffmpeg filter for the finished film: gentle vignette and a breath of grain (optional)
import bpy,math,random
import numpy as np
from mathutils import Vector
pi=math.pi;CX,CY,ZTEA=-2.245,-1.63,.7645
POST='vignette=angle=PI/13:eval=init,noise=c0s=2:c0f=t+u'
# win: window radiance L (linear rgb scale), colour, per window multiplier (from the back wall towards the camera)
# gwin: radiance of the left windows as polished metal sees them, per window multiplier    card: same for the windows behind the camera (what flat brass reflects)
# fill: two very large soft front lights (left, right): (radiance,colour), and the radiance polished metal sees of them
# lamp: power, colour, multiplier per lamp (left to right; the last hangs over the tower)
# amb: ambient cube +x,-x,+y,-y,+z,-z used by fast GI     gamb: what second reflections see (towards the windows, elsewhere)
MOODS=dict(
 day=dict(exposure=1.05,look='AgX - High Contrast',
  win=(8.0,(.92,.97,1.0),(.82,.92,.88)),gwin=(6.2,(1.2,1.,.85,.6,.45)),card=(2.2,(.97,.985,1.)),fill=((2.9,(.93,.97,1.),1.0),(3.3,(1.,.965,.92),1.2)),gamb=((.95,.98,1.0),(.15,.14,.125)),rim=(2.0,(.78,.89,1.)),lamp=(0.,(1.,.64,.33),(1.,1.,1.,1.,1.)),globe=0.,
  sun=(5.2,(1.,.85,.64),33.,20.,1.2),candle=(0.,0.),
  sky=((.88,.94,1.0),4.0,(.60,.66,.50),1.2),laysky=((.9,.95,1.0),1.6),lobby=((1.,.66,.36),.45),
  amb=((.140,.127,.106),(.090,.091,.095),(.110,.104,.096),(.124,.124,.124),(.075,.074,.072),(.175,.152,.118)),steam=((.74,.73,.70),.80)),
 dusk=dict(exposure=1.5,look='AgX - High Contrast',
  win=(2.1,(.48,.64,1.0),(.95,.95,.85)),gwin=(2.2,(1.2,1.,.85,.6,.45)),card=(1.15,(1.,.82,.62)),fill=((.95,(.52,.68,1.),.42),(.90,(1.,.78,.54),.50)),gamb=((.40,.46,.58),(.070,.062,.056)),rim=(1.15,(.46,.62,1.)),lamp=(118.,(1.,.66,.36),(1.1,1.,1.,1.1,1.7)),globe=4.6,
  sun=(5.5,(1.,.50,.19),27.,9.5,.9),candle=(.8,8.),
  sky=((1.0,.62,.40),2.4,(.26,.26,.36),.8),laysky=((.42,.5,.8),.4),lobby=((1.,.60,.28),.45),
  amb=((.068,.070,.092),(.052,.065,.104),(.070,.070,.088),(.078,.085,.118),(.048,.057,.086),(.076,.070,.070)),steam=((.60,.47,.35),.80)),
 night=dict(exposure=1.65,look='AgX - High Contrast',
  win=(1.35,(.36,.52,1.),(1.,.95,.85)),gwin=(1.2,(1.2,1.,.85,.6,.5)),card=(.82,(1.,.78,.55)),fill=((.52,(.45,.62,1.),.22),(.55,(1.,.76,.50),.34)),gamb=((.075,.09,.13),(.034,.028,.022)),rim=(.75,(.42,.58,1.)),lamp=(135.,(1.,.67,.38),(1.1,1.,1.,1.1,1.7)),globe=5.2,
  sun=(1.0,(.46,.60,1.),31.,27.,1.0),candle=(1.35,11.),
  sky=((.10,.17,.42),.85,(.03,.05,.10),.25),laysky=((.2,.3,.6),.2),lobby=((1.,.58,.25),.6),
  amb=((.036,.039,.052),(.029,.040,.066),(.039,.040,.052),(.038,.046,.068),(.028,.032,.046),(.038,.037,.038)),steam=((.50,.39,.28),.80)),
)
def lerp(a,b,f):
    if isinstance(a,str):return a if f<.5 else b
    if isinstance(a,(tuple,list)):return tuple(lerp(x,y,f) for x,y in zip(a,b))
    return a+(b-a)*f
def mood(m):
    if isinstance(m,str):return MOODS[m]
    m=max(0.,min(2.,float(m)));i=min(1,int(m));A,Bq=[MOODS[k] for k in ('day','dusk','night')][i:i+2];f=m-i
    return {k:lerp(A[k],Bq[k],f) for k in A}
def _world(scene,amb,gamb):
    w=bpy.data.worlds.get('G.world')
    if not w:
        w=bpy.data.worlds.new('G.world');nt=w.node_tree;nt.nodes.clear();N=nt.nodes.new;L=nt.links.new
        tc=N('ShaderNodeTexCoord');sp=N('ShaderNodeSeparateXYZ');L(tc.outputs['Generated'],sp.inputs[0]);acc=None
        for i in range(3):
            g=N('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=0;L(sp.outputs[i],g.inputs[0])
            q=N('ShaderNodeMath');q.operation='MULTIPLY';L(sp.outputs[i],q.inputs[0]);L(sp.outputs[i],q.inputs[1])
            m=N('ShaderNodeMix');m.data_type='RGBA';m.name='amb%d'%i;L(g.outputs[0],m.inputs[0])
            v=N('ShaderNodeVectorMath');v.operation='SCALE';L(m.outputs[2],v.inputs[0]);L(q.outputs[0],v.inputs['Scale'])
            if acc is None:acc=v.outputs[0]
            else:a=N('ShaderNodeVectorMath');a.operation='ADD';L(acc,a.inputs[0]);L(v.outputs[0],a.inputs[1]);acc=a.outputs[0]
        mr=N('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=.15;mr.inputs[2].default_value=-.85;L(sp.outputs[0],mr.inputs[0])
        m3=N('ShaderNodeMix');m3.data_type='RGBA';m3.name='gamb';L(mr.outputs[0],m3.inputs[0]);lp=N('ShaderNodeLightPath');mx=N('ShaderNodeMix');mx.data_type='RGBA';L(lp.outputs['Is Glossy Ray'],mx.inputs[0]);L(acc,mx.inputs[6]);L(m3.outputs[2],mx.inputs[7])
        bg=N('ShaderNodeBackground');L(mx.outputs[2],bg.inputs[0]);o=N('ShaderNodeOutputWorld');L(bg.outputs[0],o.inputs[0]);w.cycles.sampling_method='NONE'
    scene.world=w
    for i in range(3):
        m=w.node_tree.nodes['amb%d'%i];m.inputs[7].default_value=(*amb[2*i],1);m.inputs[6].default_value=(*amb[2*i+1],1)
    g=w.node_tree.nodes['gamb'];g.inputs[6].default_value=(*gamb[1],1);g.inputs[7].default_value=(*gamb[0],1)
    w.light_settings.distance=2.4;w.light_settings.ao_factor=1.0
def _sky(name,c1,k1,c2,k2,z0=.8,z1=3.4,gl=None):
    """emission card, gradient in world z (top c1*k1, bottom c2*k2); gl = (colour,k) radiance seen by glossy rays instead"""
    m=bpy.data.materials.get(name)
    if not m:return
    nt=m.node_tree
    if not nt.nodes.get('em'):
        nt.nodes.clear();N=nt.nodes.new;L=nt.links.new
        g=N('ShaderNodeNewGeometry');sp=N('ShaderNodeSeparateXYZ');L(g.outputs['Position'],sp.inputs[0]);mr=N('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=z0;mr.inputs[2].default_value=z1;L(sp.outputs[2],mr.inputs[0])
        mx=N('ShaderNodeMix');mx.data_type='RGBA';mx.name='grad';L(mr.outputs[0],mx.inputs[0])
        lp=N('ShaderNodeLightPath');m2=N('ShaderNodeMix');m2.data_type='RGBA';m2.name='gl';L(lp.outputs['Is Glossy Ray'],m2.inputs[0]);L(mx.outputs[2],m2.inputs[6])
        if gl=='obj': # radiance for glossy rays = object colour, dimmer towards the ground
            oi=N('ShaderNodeObjectInfo');g2=N('ShaderNodeMapRange');g2.interpolation_type='SMOOTHSTEP';L(sp.outputs[2],g2.inputs[0]);g2.inputs[1].default_value=z0;g2.inputs[2].default_value=z1+.8;g2.inputs[3].default_value=.5;g2.inputs[4].default_value=1.
            vs=N('ShaderNodeVectorMath');vs.operation='SCALE';L(oi.outputs['Color'],vs.inputs[0]);L(g2.outputs[0],vs.inputs['Scale']);L(vs.outputs[0],m2.inputs[7])
        e=N('ShaderNodeEmission');e.name='em';L(m2.outputs[2],e.inputs[0]);e.inputs[1].default_value=1;o=N('ShaderNodeOutputMaterial');L(e.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE'
    s=lambda c,k:(*[x*k for x in c],1)
    nt.nodes['grad'].inputs[7].default_value=s(c1,k1);nt.nodes['grad'].inputs[6].default_value=s(c2,k2)
    if gl!='obj':nt.nodes['gl'].inputs[7].default_value=s(*(gl or (c1,k1)))
def _cards(scene):
    """what polished metal sees of the rim and fill lights: emissive cards in their place, visible to glossy rays only"""
    m=bpy.data.materials.get('G.sky')
    if m is None:return
    for r in [o for o in scene.objects if o.get('G') in('rim','fill')]:
        nm='G.card.%s%d'%(r['G'],r.get('i',0))
        if bpy.data.objects.get(nm):continue
        a,c=r.data.size/2,r.data.size_y/2;me=bpy.data.meshes.new(nm);me.from_pydata([(-a,-c,0),(a,-c,0),(a,c,0),(-a,c,0)],[],[(0,3,2,1)]);me.materials.append(m)
        o=bpy.data.objects.new(nm,me);scene.collection.objects.link(o);o.matrix_world=r.matrix_world.copy();o['Gc']=r['G'];o['i']=r.get('i',0)
        o.visible_camera=o.visible_diffuse=o.visible_transmission=o.visible_volume_scatter=o.visible_shadow=False
# ---------------------------------------------------------------- material refinement (film only)
class NT:
    def __init__(s,m):
        s.m=m;s.nt=m.node_tree;s.b=s.nt.nodes.get('Principled BSDF')
    def N(s,t,**k):
        n=s.nt.nodes.new('ShaderNode'+t)
        for q,v in k.items():setattr(n,q,v)
        return n
    def L(s,a,b):s.nt.links.new(a,b)
    def put(s,sock,v):
        if hasattr(v,'is_output') or isinstance(v,bpy.types.NodeSocket):s.L(v,sock)
        elif isinstance(v,(tuple,list)) and len(v)==3 and sock.type=='RGBA':sock.default_value=(*v,1)
        else:sock.default_value=v
    def obj(s):
        n=s.nt.nodes.get('tc') or s.N('TexCoord');n.name='tc';return n.outputs['Object']
    def uv(s):
        n=s.nt.nodes.get('tc') or s.N('TexCoord');n.name='tc';return n.outputs['UV']
    def pos(s):
        n=s.nt.nodes.get('geo') or s.N('NewGeometry');n.name='geo';return n.outputs['Position']
    def xyz(s,v):
        n=s.N('SeparateXYZ');s.put(n.inputs[0],v);return n.outputs
    def vec(s,x,y,z):
        n=s.N('CombineXYZ')
        for i,v in enumerate((x,y,z)):s.put(n.inputs[i],v)
        return n.outputs[0]
    def vm(s,op,a,b=None):
        n=s.N('VectorMath',operation=op);s.put(n.inputs[0],a)
        if b is not None:
            if op=='SCALE':s.put(n.inputs['Scale'],b)
            else:s.put(n.inputs[1],b)
        return n.outputs['Value'] if op in('LENGTH','DOT_PRODUCT','DISTANCE') else n.outputs['Vector']
    def mth(s,op,a,b=0.,c=0.,clamp=False):
        n=s.N('Math',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b,c)):s.put(n.inputs[i],v)
        return n.outputs[0]
    def noise(s,v,scale,det=2,rough=.5,dist=0.,out=0):
        n=s.N('TexNoise');s.put(n.inputs['Vector'],v);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=rough;n.inputs['Distortion'].default_value=dist;return n.outputs[out]
    def white(s,v):
        n=s.N('TexWhiteNoise',noise_dimensions='3D');s.put(n.inputs['Vector'],v);return n.outputs['Value']
    def mr(s,v,a,b,c=0.,d=1.,smooth=True):
        n=s.N('MapRange');n.interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'
        for i,x in enumerate((v,a,b,c,d)):s.put(n.inputs[i],x)
        return n.outputs[0]
    def mix(s,f,A,B_,blend='MIX'):
        n=s.N('Mix',data_type='RGBA',blend_type=blend);s.put(n.inputs[0],f);s.put(n.inputs[6],A);s.put(n.inputs[7],B_);return n.outputs[2]
    def bump(s,h,strength=.2,dist=.001):
        n=s.N('Bump');n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=dist;s.L(h,n.inputs['Height']);return n.outputs[0]
    def set(s,**k):
        for q,v in k.items():s.put(s.b.inputs[q.replace('_',' ')],v)
def col(m):return tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3]
def refine():
    for m in bpy.data.materials:
        if m.get('rf'):continue
        f=RF.get(m.name)
        if f:m['rf']=1;f(NT(m),m)
def rf_metal(amp=.05,scale=14.,aniso=.0,tint=.06,gain=1.):
    def f(n,m):
        r=n.b.inputs['Roughness'].default_value;c=tuple(min(1,x*gain) for x in col(m));o=n.obj()
        a=n.noise(o,scale,3,.6);fine=n.noise(o,scale*14,2,.6)
        q=n.mth('ADD',n.mth('MULTIPLY',a,.7),n.mth('MULTIPLY',fine,.3))
        n.set(Roughness=n.mr(q,.25,.75,max(.04,r-amp*.8),r+amp*1.2,False))
        n.set(Base_Color=n.mix(n.mr(a,.35,.7),tuple(x*(1-tint) for x in c),tuple(min(1,x*(1+tint*.4)) for x in c)))
        if aniso:
            t=n.N('Tangent',direction_type='RADIAL',axis='Z');n.L(t.outputs[0],n.b.inputs['Tangent']);n.set(Anisotropic=aniso,Anisotropic_Rotation=.25)
    return f
def rf_walnut(n,m):
    o=n.obj();p=n.vm('MULTIPLY',o,(4.5,38.,38.));d=n.noise(o,2.2,2,.5)
    w=n.noise(n.vm('ADD',p,n.vec(0.,n.mth('MULTIPLY',d,7.),0.)),1.0,4,.62);g=n.noise(n.vm('MULTIPLY',o,(30.,420.,420.)),1.,2,.5)
    c=n.mix(n.mr(w,.33,.70),(.030,.0105,.0042),(.135,.052,.0185));c=n.mix(n.mr(g,.45,.75,0,.55),c,(.016,.006,.003))
    n.set(Base_Color=c,Roughness=n.mr(g,.3,.7,.26,.36),Coat_Weight=.35,Coat_Roughness=.10,Normal=n.bump(g,.10,.0002))
def rf_plaster(n,m):
    p=n.pos();c=col(m);a=n.noise(p,.55,3,.55);f=n.noise(p,9.,3,.6)
    q=n.mix(n.mr(a,.30,.72),tuple(x*.925 for x in c),tuple(min(1,x*1.045) for x in c));q=n.mix(n.mr(f,.30,.75,0,.35),q,tuple(x*.95 for x in c))
    n.set(Base_Color=q,Normal=n.bump(n.noise(p,14.,2,.55),.10,.006))
def rf_stone(n,m):
    p=n.pos();c=col(m);S=1/1.1
    cell=n.vm('FLOOR',n.vm('SCALE',p,S));w=n.white(n.vm('ADD',n.vm('MULTIPLY',cell,(1.,1.,0.)),(.37,.21,.5)))
    off=n.vm('ADD',p,n.vm('SCALE',n.vec(w,n.mth('MULTIPLY',w,1.7),0.),19.))
    a=n.noise(off,1.6,4,.62,.6);f=n.noise(p,26.,3,.65);fos=n.noise(off,55.,1,.5)
    q=n.mix(w,tuple(x*.90 for x in c),tuple(min(1,x*1.06) for x in c))
    q=n.mix(n.mr(a,.35,.70,0,.55),q,(c[0]*.86,c[1]*.82,c[2]*.75));q=n.mix(n.mr(f,.45,.80,0,.30),q,tuple(x*.78 for x in c));q=n.mix(n.mr(fos,.66,.76,0,.35),q,tuple(min(1,x*1.22) for x in c))
    n.set(Base_Color=q,Roughness=n.mr(n.mth('ADD',n.mth('MULTIPLY',a,.6),n.mth('MULTIPLY',f,.4)),.3,.7,.17,.34),Specular_IOR_Level=.55)
def rf_wain(n,m):
    c=col(m);p=n.pos();a=n.noise(p,1.2,3,.55);n.set(Base_Color=n.mix(n.mr(a,.3,.7),tuple(x*.92 for x in c),tuple(x*1.06 for x in c)),Roughness=n.mr(n.noise(p,18.,2,.5),.3,.7,.34,.5))
def rf_tea(n,m):
    o=n.xyz(n.obj());r=n.mth('SQRT',n.mth('ADD',n.mth('MULTIPLY',o[0],o[0]),n.mth('MULTIPLY',o[1],o[1])))
    c=n.mix(n.mr(r,.020,.0438),(.040,.0085,.0022),(.20,.052,.009));c=n.mix(n.mr(r,.0405,.0446),c,(.46,.17,.035))
    n.set(Base_Color=c,Roughness=.015,IOR=1.34,Coat_Weight=.0)
def rf_skin(n,m):
    o=n.obj();a=n.noise(o,120.,3,.6);f=n.noise(o,520.,2,.6)
    c=n.mix(n.mr(a,.3,.7),(.085,.030,.011),(.19,.088,.038));n.set(Base_Color=c,Roughness=n.mr(f,.3,.7,.26,.46),IOR=1.38,Normal=n.bump(f,.25,.0003))
def rf_biscuit(n,m):
    o=n.obj();c=col(m);a=n.noise(o,70.,4,.65);f=n.noise(o,420.,3,.6);r=n.vm('LENGTH',o)
    q=n.mix(n.mr(a,.3,.72),tuple(x*.78 for x in c),tuple(min(1,x*1.14) for x in c));q=n.mix(n.mr(r,.024,.035,0,.5),q,(.36,.155,.045));q=n.mix(n.mr(f,.6,.8,0,.35),q,(.80,.55,.28))
    n.set(Base_Color=q,Normal=n.bump(n.mth('ADD',f,a),.35,.0009))
def rf_velvet(n,m):
    o=n.obj();c=col(m);f=n.noise(o,160.,2,.6);tw=n.xyz(o)
    n.set(Base_Color=n.mix(n.mr(f,.3,.7),tuple(x*.65 for x in c),tuple(x*1.3 for x in c)),Sheen_Weight=.5,Sheen_Roughness=.35,Sheen_Tint=(.9,.35,.30))
def rf_paper(n,m):
    c=col(m);p=n.pos();a=n.noise(p,3.,3,.6);n.set(Base_Color=n.mix(n.mr(a,.3,.75),tuple(x*.88 for x in c),c))
def rf_green(n,m):
    c=col(m);o=n.obj();a=n.noise(o,9.,3,.6);n.set(Roughness=n.mr(a,.3,.7,.20,.36),Coat_Weight=.55,Coat_Roughness=.06,Base_Color=n.mix(n.mr(a,.3,.7),tuple(x*.9 for x in c),tuple(x*1.12 for x in c)))
def tempnode(n):
    """the tea's temperature T inside a shader: read from the position of the thermometer's rack rod G.r1 (x = CX - .02 (T-1))"""
    o=bpy.data.objects.get('G.r1')
    if o is None:return 1.0
    t=n.N('TexCoord');t.object=o;lx=n.xyz(t.outputs['Object'])[0];wx=n.xyz(n.pos())[0]
    return n.mth('SUBTRACT',1.,n.mth('DIVIDE',n.mth('SUBTRACT',n.mth('SUBTRACT',wx,lx),-2.245),.02))
def steam_mat(m,rad,k,ztea=ZTEA):
    n=NT(m);e=n.nt.nodes.get('steam_em')
    if e:e.inputs[0].default_value=(*rad,1);n.nt.nodes['steam_k'].inputs[1].default_value=k;return
    n.nt.nodes.clear();u=n.xyz(n.uv());h=n.mth('SUBTRACT',n.xyz(n.pos())[2],ztea);T=tempnode(n)
    a=n.mth('MULTIPLY',u[1],2*pi);b=n.mth('MULTIPLY',u[0],2*pi)
    ring=n.vec(n.mth('ADD',n.mth('MULTIPLY',n.mth('COSINE',a),.6),n.mth('MULTIPLY',n.mth('COSINE',b),.45)),n.mth('ADD',n.mth('MULTIPLY',n.mth('SINE',a),.6),n.mth('MULTIPLY',n.mth('SINE',b),.45)),n.mth('MULTIPLY',n.mth('SINE',a),.3))
    rnd=n.N('ObjectInfo').outputs['Random'];pt=n.mr(n.noise(n.vm('ADD',ring,n.vec(n.mth('MULTIPLY',rnd,37.),0.,0.)),2.3,2,.55,.6),.30,.72,.06,1.)
    g=n.nt.nodes['geo'];nv=n.vm('DOT_PRODUCT',g.outputs['Normal'],g.outputs['Incoming']);nv=n.mth('POWER',n.mth('MAXIMUM',nv,0.),2.1)
    front=n.mth('SUBTRACT',1.,g.outputs['Backfacing'])
    top=n.mr(T,.15,1.,.07,.36);low=n.mr(h,.0,.020);hi=n.mr(n.mth('DIVIDE',h,top),1.,.18)
    al=n.mth('MULTIPLY',n.mth('MULTIPLY',pt,n.mth('MULTIPLY',low,hi)),n.mth('MULTIPLY',n.mth('MULTIPLY',nv,front),n.mr(T,.15,.80,0.,1.)),clamp=True);al=n.mth('MULTIPLY',al,k);al.node.name='steam_k'
    em=n.N('Emission');em.name='steam_em';em.inputs[0].default_value=(*rad,1);em.inputs[1].default_value=1.;tr=n.N('BsdfTransparent');mx=n.N('MixShader');n.L(al,mx.inputs[0]);n.L(tr.outputs[0],mx.inputs[1]);n.L(em.outputs[0],mx.inputs[2])
    o=n.N('OutputMaterial');n.L(mx.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE'
RF={'brass':rf_metal(.035,9.,.35,.04),'gilt':rf_metal(.03,9.,.35,.03),'bronze':rf_metal(.05,9.,0,.06),'copper':rf_metal(.05,14.,0,.08),'steel':rf_metal(.035,9.,.35,.03),'blued':rf_metal(.03,9.,0,.16,1.7),'dark':rf_metal(.06,10.,0,.1),
 'G.silver':rf_metal(.04,30.,0,.03),'walnut':rf_walnut,'G.plaster':rf_plaster,'G.field':rf_plaster,'G.ceiling':rf_plaster,'G.stone':rf_stone,'G.wain':rf_wain,'G.tea':rf_tea,'G.skin':rf_skin,'G.biscuit':rf_biscuit,'G.velvet':rf_velvet,'G.paper':rf_paper,'green':rf_green}
# ---------------------------------------------------------------- steam (film)
def steam(scene):
    """Gives the six ribbons of vapour their film shape, from where st_G.js has put the G.steam nodes (height = scroll, angles = slow drift): attached to the
    rising air they widen, wander and lean in the draught from the windows as they climb, and part in front of and behind the dial. The shape is written in the
    nodes' own coordinates, so calling it again changes nothing. Every function of the material coordinate z has the period LAM of the scroll: no seam."""
    LAM,NP,NR,M=.16,4,32,14;n=NR*NP;th=np.linspace(0,2*pi,M,endpoint=False);ss=lambda x:(lambda y:y*y*(3-2*y))(np.clip(x,0,1))
    rk=bpy.data.objects.get('G.r1');T=1-(rk.location[0]-CX)/.02 if rk else 1.2;top=0. if T<=.151 else .07+.29*float(ss((T-.15)/.85))   # as in steam_mat; above it the ribbons are shut to nothing (no cost)
    for i in range(6):
        o=bpy.data.objects.get('G.steam%d'%i)
        if o is None:continue
        nm='G.vapour%d'%i;me=bpy.data.meshes.get(nm)
        if me is None:
            me=bpy.data.meshes.new(nm);me.from_pydata([(0,0,0)]*((n+1)*M),[],[(a*M+j,a*M+(j+1)%M,(a+1)*M+(j+1)%M,(a+1)*M+j) for a in range(n) for j in range(M)]);uv=me.uv_layers.new(name='UVMap').data
            me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
            for p in me.polygons:
                for q,li in enumerate(p.loop_indices):
                    vi=me.loops[li].vertex_index;j=vi%M;uv[li].uv=((M if j==0 and q in(1,2) else j)/M,(vi//M)/n*NP)
            me.materials.append(bpy.data.materials['G.steam'])
        l=o.location;Q=o.matrix_basis.to_quaternion();A=math.atan2(l[1]-CY,l[0]-CX);B=2*math.atan2(Q.z,Q.w);u=min(1.,max(0.,(l[2]-ZTEA)/LAM+1))
        R=random.Random(140+i);P=[R.random()*2*pi for _ in range(7)];w0=.0058+.0026*R.random()
        z=np.arange(n+1)*LAM/NR;h=z+(u-1)*LAM;on=(h<top)&(h>-.008);h=np.clip(h,-.008,top);hp=np.maximum(h,0);q=2*pi*z/LAM;g=.35+hp/.11;a0=2*pi*(i+.5)/6+.30*math.sin(A);r=.0235+.004*math.sin(B);sp=1+1.6*hp;sy=1 if i<3 else -1
        cx=r*math.cos(a0)*sp+g*(.0062*np.sin(q+P[0]+A)+.0030*np.sin(2*q+P[1]-B))+.40*hp*ss(hp/.24)
        cy=r*math.sin(a0)*sp+g*(.0052*np.cos(q+P[2]-A)+.0026*np.cos(2*q+P[3]+B))+sy*.024*ss((hp-.03)/.09)
        a=P[4]+1.3*np.sin(q+P[1])+.5*np.sin(2*q+P[5])+A;w=(w0+.062*hp)*(1+.42*np.sin(q+P[2])+.20*np.sin(3*q+P[4]))*on;d=w*(.36+.16*np.sin(2*q+P[6]))
        c,s=np.cos(th)[None],np.sin(th)[None];ca,sa=np.cos(a)[:,None],np.sin(a)[:,None];W,D=w[:,None],d[:,None]
        X=CX-l[0]+cx[:,None]+W*c*ca-D*s*sa;Y=CY-l[1]+cy[:,None]+W*c*sa+D*s*ca;cb,sb=math.cos(B),math.sin(B)
        co=np.empty((n+1,M,3),np.float32);co[...,0]=cb*X+sb*Y;co[...,1]=-sb*X+cb*Y;co[...,2]=(ZTEA-l[2]+h)[:,None]
        me.vertices.foreach_set('co',co.ravel());me.update();me.update_tag()
        if o.data!=me:o.data=me
def _pre(scene,*_):
    if bpy.data.objects.get('G.steam0'):steam(scene)
def cycles(scene,spp=None,fine=False):
    c=scene.cycles;scene.render.engine='CYCLES'
    if spp:c.samples=spp
    c.use_adaptive_sampling=True;c.adaptive_threshold=.02 if fine else .04;c.adaptive_min_samples=4
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='ACCURATE';c.denoising_quality='HIGH' if fine else 'BALANCED'
    c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=2;c.transparent_max_bounces=20;c.volume_bounces=0
    c.caustics_reflective=False;c.caustics_refractive=False;c.blur_glossy=.8;c.sample_clamp_indirect=3;c.sample_clamp_direct=0
    c.use_light_tree=True;c.light_sampling_threshold=.02
    c.use_fast_gi=True;c.fast_gi_method='REPLACE';c.ao_bounces=c.ao_bounces_render=2 if fine else 1
    scene.render.use_persistent_data=True
def look(scene,m='day',spp=None,fine=False):
    M=mood(m)
    v=scene.view_settings;v.view_transform='AgX';v.look=M['look'];v.exposure=M['exposure'];v.gamma=1
    _cards(scene)
    for o in scene.objects:
        t=o.get('Gc')
        if t: # reflection cards
            c,k={'win':lambda:(M['win'][1],M['gwin'][0]*M['gwin'][1][o['i']]),'front':lambda:(M['card'][1],M['card'][0]),'rim':lambda:(M['rim'][1],M['rim'][0]),'fill':lambda:M['fill'][o['i']][1:]}[t]()
            o.color=(*[x*k for x in c],1);o.update_tag(refresh={'OBJECT'})
        t=o.get('G')
        if not t or o.type!='LIGHT':continue
        d=o.data
        if t in('win','rim','fill'):
            L,c=M['fill'][o['i']][:2] if t=='fill' else M[t][:2];k=M['win'][2][o['i']] if t=='win' else 1.;d.energy=L*k*pi*d.size*d.size_y;d.color=c
        elif t=='lamp':d.energy=M['lamp'][0]*M['lamp'][2][o['i']];d.color=M['lamp'][1]
        elif t=='candle':d.energy=M['candle'][0];d.color=(1.,.56,.22)
        elif t=='sun':
            e,c,az,el,ang=M['sun'];d.energy=e;d.color=c;d.angle=math.radians(ang);a,q=math.radians(az),math.radians(el)
            o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((math.cos(q)*math.cos(a),math.cos(q)*math.sin(a),-math.sin(q))).to_track_quat('-Z','Y')
        o.hide_render=d.energy<=1e-4
    _world(scene,M['amb'],M['gamb']);s=M['sky'];_sky('G.sky',*s,gl='obj');_sky('G.laysky',M['laysky'][0],M['laysky'][1],M['laysky'][0],M['laysky'][1]);_sky('G.glow',M['lobby'][0],M['lobby'][1],M['lobby'][0],M['lobby'][1]*.35,0.,2.6)
    refine()
    q=bpy.data.materials.get('G.opal')
    if q:
        b=q.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(*M['lamp'][1],1);b.inputs['Emission Strength'].default_value=M['globe'];q.cycles.emission_sampling='NONE'
    q=bpy.data.materials.get('G.flame');fo=bpy.data.objects.get('G.flame')
    if q and fo:
        fo.hide_render=M['candle'][1]<=.01;_flame(M['candle'][1])
    q=bpy.data.materials.get('G.steam')
    if q:steam_mat(q,*M['steam'])
    for o in scene.objects:
        if o.name.startswith('G.steam'):o.visible_diffuse=o.visible_glossy=o.visible_transmission=o.visible_shadow=False
    H=bpy.app.handlers.render_pre
    for x in [x for x in H if getattr(x,'__name__','')=='_pre' and getattr(x,'__module__','')==__name__]:H.remove(x)
    H.append(_pre)
    cycles(scene,spp,fine)
def _flame(k):   # pale yellow heart, orange rim that lets the room through, blue and thin at the wick
    k=min(1.1,max(.85,k));m=bpy.data.materials.get('G.flame')
    if not m:return
    nt=m.node_tree
    if not nt.nodes.get('fl_em'):
        nt.nodes.clear();N=nt.nodes.new;L=nt.links.new
        lw=N('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;g=N('ShaderNodeTexCoord');sp=N('ShaderNodeSeparateXYZ');L(g.outputs['Object'],sp.inputs[0])
        def ss(src,a,b,o0=0.,o1=1.):
            r=N('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs[1].default_value=a;r.inputs[2].default_value=b;r.inputs[3].default_value=o0;r.inputs[4].default_value=o1;L(src,r.inputs[0]);return r.outputs[0]
        def mix(f,a,b):
            x=N('ShaderNodeMix');x.data_type='RGBA';L(f,x.inputs[0])
            for q,v in((6,a),(7,b)):
                if hasattr(v,'node'):L(v,x.inputs[q])
                else:x.inputs[q].default_value=(*v,1)
            return x.outputs[2]
        f=lw.outputs['Facing'];z=sp.outputs[2];Z0=0.
        c=mix(ss(f,.10,.62),(1.55,1.08,.36),(1.10,.50,.095));c=mix(ss(f,.55,.95),c,(.90,.26,.022))      # heart, body, rim
        c=mix(ss(z,Z0-.001,Z0+.011),(.22,.24,.75),c)                                                  # the blue foot
        e=N('ShaderNodeEmission');e.name='fl_em';L(c,e.inputs[0])
        al=N('ShaderNodeMath');al.operation='MULTIPLY';L(ss(f,.50,.97,1.,.10),al.inputs[0]);L(ss(z,Z0-.002,Z0+.008,.35,1.),al.inputs[1])
        t=N('ShaderNodeBsdfTransparent');x=N('ShaderNodeMixShader');L(al.outputs[0],x.inputs[0]);L(t.outputs[0],x.inputs[1]);L(e.outputs[0],x.inputs[2]);o=N('ShaderNodeOutputMaterial');L(x.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE'
    nt.nodes['fl_em'].inputs[1].default_value=k
WAX=.118;WAXB=.016;TABLE=.70
def HR(o,v):
    "hide_render only where it changes: every setting makes Blender sort out the whole scene anew"
    v=bool(v)
    if o.hide_render!=v:o.hide_render=v
def VG(o,v):
    if o.visible_glossy!=v:o.visible_glossy=v
    if o.visible_camera:o.visible_camera=False
def wax(scene,k=1.):   # what is left of the candle: 1 = new, .35 = a stub; wick, flame and light come down with it, and a pool of wax lies on the holder
    d=(WAX-WAXB)*(1-k);O=bpy.data.objects.get
    for n,z,sc in(('G.waxbody',TABLE+WAXB*(1-k),k),('G.wick',TABLE-d,1.),('G.flame',TABLE+WAX+.0015-d,None)):
        o=O(n)
        if o is None:continue
        o.location.z=z
        if sc is not None:o.scale.z=sc
    o=O('G.waxpool')
    if o:HR(o,k>.75)
    for o in scene.objects:
        if o.type=='LIGHT' and o.get('G')=='candle':o.location.z=TABLE+.133-d
def flame(scene,m,t,lit=False): # per frame: the candle burns (t seconds); lit=True lights it in daylight too
    M=mood(m);on=lit or M['candle'][1]>.01;fo=bpy.data.objects.get('G.flame');s=math.sin;w=2*pi*t
    a=.050*s(1.7*w+.4)+.034*s(3.1*w+1.3)+.022*s(6.7*w+2.1)
    if fo:
        HR(fo,not on)
        if on:
            fo.rotation_mode='XYZ';fo.scale=(1-.5*a,1-.5*a,1+1.9*a);fo.rotation_euler=(.055*s(.9*w)+.030*s(2.3*w+1),.050*s(1.1*w+2)+.030*s(2.9*w),0);_flame(M['candle'][1])
    for o in scene.objects:
        if o.type=='LIGHT' and o.get('G')=='candle':
            e=max(M['candle'][0],.22 if lit else 0);o.data.energy=e*(1+1.6*a);HR(o,not on)
def camera(scene,loc,at,lens=50,fstop=None,focus=None,roll=0.):
    c=bpy.data.cameras.get('G.cam') or bpy.data.cameras.new('G.cam');c.lens=lens;c.sensor_width=36;c.clip_start=.01;c.clip_end=120
    o=bpy.data.objects.get('G.cam') or bpy.data.objects.new('G.cam',c)
    if o.name not in scene.collection.objects:scene.collection.objects.link(o)
    from mathutils import Quaternion
    o.location=loc;o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y')@Quaternion((0,0,1),roll);scene.camera=o
    c.dof.use_dof=bool(fstop)
    if fstop:c.dof.aperture_fstop=fstop;c.dof.focus_distance=(Vector(focus or at)-Vector(loc)).length;c.dof.aperture_ratio=1.0
    return o
