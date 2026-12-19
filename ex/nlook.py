"""The look of the explainer film: the gallery at night. A full moon stands in the left hand windows, the lamps over the tea table are low, and narrow lamps light only what is being talked about.
All light is real light (no ambient trick, no reflection cards). night(scene) sets it up once; level(...) turns single lamps."""
import bpy,math,random
import numpy as np
from mathutils import Vector
import look as L0
pi=math.pi
MOON=Vector((-.842,.446,.305)).normalized()      # towards the moon: seen from the middle of the room it stands in the window behind the carousel
MOONR=math.radians(1.55)                          # its radius; three times life, as through a long lens
WARM=(1.,.70,.42);TUNG=(1.,.78,.55);COOL=(.50,.66,1.)
def _node(nt,t,**k):
    n=nt.nodes.new('ShaderNode'+t)
    for q,v in k.items():setattr(n,q,v)
    return n
def moon_image(n=1024,name='moon'):
    "the near side of the moon, painted: the seas where they are, rays, craters by the thousand"
    im=bpy.data.images.get(name)
    if im:return im
    r=np.random.default_rng(7);y,x=np.mgrid[0:n,0:n].astype(np.float32);x=(x+.5)/n*2-1;y=(y+.5)/n*2-1;R=np.hypot(x,y)
    def noise(f,seed):
        g=np.random.default_rng(seed).random((f+3,f+3),dtype=np.float32);u=(x+1)/2*f;v=(y+1)/2*f;i=u.astype(int);j=v.astype(int);a=u-i;b=v-j;a=a*a*(3-2*a);b=b*b*(3-2*b)
        return (g[j,i]*(1-a)+g[j,i+1]*a)*(1-b)+(g[j+1,i]*(1-a)+g[j+1,i+1]*a)*b
    F=sum(noise(6*2**k,20+k)*.55**k for k in range(7));F=(F-F.min())/(F.max()-F.min());W1=noise(9,3)-.5;W2=noise(9,4)-.5;w1=noise(30,5)-.5;w2=noise(30,6)-.5
    X=x+.10*W1+.035*w1;Y=y+.10*W2+.035*w2;S=np.zeros_like(x)
    seas=[(-.26,.55,.33,.30,1.),(.26,.47,.18,.17,1.),(.42,.17,.24,.20,1.),(.80,.30,.115,.10,.95),(.70,-.03,.17,.21,.8),(.52,-.22,.11,.11,.85),(-.62,.30,.33,.36,.85),(-.70,-.02,.25,.28,.8),(-.60,-.40,.13,.13,.95),(-.22,-.33,.24,.20,.75),(-.35,.03,.22,.17,.65),(-.05,.05,.12,.10,.5),(.05,.83,.42,.055,.55),(.02,.28,.10,.08,.6)]
    for a,b,p,q,k in seas:
        d=np.sqrt(((X-a)/p)**2+((Y-b)/q)**2);S=np.maximum(S,k*np.clip((1.18-d)/.36,0,1)**1.0)
    A=.80+.20*(F-.5);A=A*(1-.46*S*(0.85+.3*F))
    for a,b,k,m in((-.10,-.68,.34,1.),(-.34,.16,.17,.6),(-.61,.14,.10,.6),(.33,.72,.05,.3)):   # Tycho, Copernicus, Kepler and one more, with rays
        d=np.hypot(x-a,y-b);t=np.arctan2(y-b,x-a);q=np.zeros_like(x)
        for _ in range(26 if m>.9 else 14):
            c=r.uniform(-pi,pi);wd=r.uniform(.012,.05);q=np.maximum(q,np.exp(-((np.angle(np.exp(1j*(t-c))))/wd)**2)*r.uniform(.3,1))
        A+=m*.20*q*np.exp(-d/(1.6*k))*(d>.02);A+=m*.30*np.exp(-(d/(.12*k))**2);A-=m*.22*np.exp(-((d-.045*k/.34)/.008)**2)*0
    for _ in range(2600):   # craters: a bright rim and a dark floor, foreshortened towards the edge
        a=r.uniform(-1,1);b=r.uniform(-1,1);q=math.hypot(a,b)
        if q>.985:continue
        s=.0035+.02*r.random()**5;f=math.sqrt(1-q*q)+.08;i0,i1=[int(np.clip((v+1)/2*n,0,n-1)) for v in(a-3*s,a+3*s)];j0,j1=[int(np.clip((v+1)/2*n,0,n-1)) for v in(b-3*s,b+3*s)]
        u=x[j0:j1+1,i0:i1+1]-a;v=y[j0:j1+1,i0:i1+1]-b;e=(a/q,b/q) if q>1e-3 else (1,0);p=(u*e[0]+v*e[1])/f;o=-u*e[1]+v*e[0];d=np.hypot(p,o)/s
        A[j0:j1+1,i0:i1+1]+=(.055*np.exp(-((d-1)/.28)**2)-.05*np.exp(-(d/.7)**2))*r.uniform(.4,1)
    A*=np.clip(1.02-.10*R**4,0,1);A=np.clip(A,0,1.15)
    im=bpy.data.images.new(name,n,n,float_buffer=True);px=np.ones((n,n,4),np.float32);C=np.array((1.,.965,.90));px[...,:3]=(A[...,None]**1.25)*C;a=np.clip((1-R)*n/2*.8+.5,0,1);px[...,3]=a;im.pixels.foreach_set(px.ravel());im.pack();return im
def world(scene,k=1.,kc=1.):
    w=bpy.data.worlds.get('N.world')
    if w is None:
        w=bpy.data.worlds.new('N.world');w.use_nodes=True;nt=w.node_tree;nt.nodes.clear();N=lambda t,**q:_node(nt,t,**q);L=nt.links.new
        tc=N('TexCoord');d=tc.outputs['Generated'];sp=N('SeparateXYZ');L(d,sp.inputs[0])
        r=N('ValToRGB');r.name='sky';e=r.color_ramp.elements;e[0].position=.0;e[0].color=(.020,.030,.058,1);e[1].position=.75;e[1].color=(.0032,.0062,.018,1);m=e.new(.18);m.color=(.0105,.0185,.042,1);L(sp.outputs[2],r.inputs[0])
        # the glow round the moon, and the moon
        up=Vector((0,0,1));rx=MOON.cross(up).normalized();ry=rx.cross(MOON).normalized()
        def dot(v):
            n=N('VectorMath',operation='DOT_PRODUCT');L(d,n.inputs[0]);n.inputs[1].default_value=v;return n.outputs['Value']
        c=dot(MOON);c.node.name='m.c';x=dot(rx);x.node.name='m.x';y=dot(ry);y.node.name='m.y';k_=1/(2*math.sin(MOONR))
        ma=lambda a,b,o='MULTIPLY_ADD',c_=.5:(lambda n:(L(a,n.inputs[0]),setattr(n.inputs[1],'default_value',b),setattr(n.inputs[2],'default_value',c_),n.outputs[0])[-1])(N('Math',operation=o))
        cv=N('CombineXYZ');L(ma(x,k_),cv.inputs[0]);L(ma(y,k_),cv.inputs[1])
        ti=N('TexImage');ti.image=moon_image();ti.extension='CLIP';ti.interpolation='Cubic';L(cv.outputs[0],ti.inputs[0])
        front=N('Math',operation='GREATER_THAN');L(c,front.inputs[0]);front.inputs[1].default_value=.5;al=N('Math',operation='MULTIPLY');L(ti.outputs['Alpha'],al.inputs[0]);L(front.outputs[0],al.inputs[1])
        g=N('Math',operation='ARCCOSINE');L(c,g.inputs[0]);h=N('MapRange',interpolation_type='SMOOTHERSTEP');L(g.outputs[0],h.inputs[0]);h.inputs[1].default_value=MOONR;h.inputs[2].default_value=math.radians(17);h.inputs[3].default_value=1.;h.inputs[4].default_value=0.
        h2=N('Math',operation='POWER');L(h.outputs[0],h2.inputs[0]);h2.inputs[1].default_value=4.5
        # thin cloud drifting over the sky, lit by the moon
        ns=N('TexNoise');mp=N('Mapping');mp.name='cloud';L(d,mp.inputs[0]);mp.inputs['Scale'].default_value=(1.4,1.4,5.);L(mp.outputs[0],ns.inputs['Vector']);ns.inputs['Scale'].default_value=2.1;ns.inputs['Detail'].default_value=6;ns.inputs['Roughness'].default_value=.62
        cm=N('MapRange',interpolation_type='SMOOTHSTEP');L(ns.outputs[0],cm.inputs[0]);cm.inputs[1].default_value=.47;cm.inputs[2].default_value=.74
        def mix(f,a,b,blend='MIX'):
            n=N('Mix',data_type='RGBA',blend_type=blend);n.clamp_result=False
            for i,v in((0,f),(6,a),(7,b)):
                if hasattr(v,'node'):L(v,n.inputs[i])
                else:n.inputs[i].default_value=v if i==0 else (*v,1)
            return n.outputs[2]
        sk=mix(cm.outputs[0],r.outputs[0],(.030,.037,.052));gl=mix(1.,sk,mix(h2.outputs[0],(0,0,0),(.105,.120,.150)),'ADD')
        gc=N('Math',operation='MULTIPLY');L(cm.outputs[0],gc.inputs[0]);L(h2.outputs[0],gc.inputs[1]);gl=mix(1.,gl,mix(gc.outputs[0],(0,0,0),(.16,.155,.15)),'ADD')
        mv=N('VectorMath',operation='SCALE');mv.name='moonk';L(ti.outputs['Color'],mv.inputs[0]);mv.inputs['Scale'].default_value=1.45
        cl=N('Math',operation='MULTIPLY_ADD');L(cm.outputs[0],cl.inputs[0]);cl.inputs[1].default_value=-.55;cl.inputs[2].default_value=1.;al2=N('Math',operation='MULTIPLY');L(al.outputs[0],al2.inputs[0]);L(cl.outputs[0],al2.inputs[1])
        # morning: a clear sky, warm along the ground
        dr=N('ValToRGB');dr.name='dsky';e=dr.color_ramp.elements;e[0].position=0.;e[0].color=(1.,.60,.36,1);e[1].position=.8;e[1].color=(.13,.25,.52,1);m=e.new(.10);m.color=(.95,.74,.58,1);m=e.new(.32);m.color=(.42,.56,.76,1);L(sp.outputs[2],dr.inputs[0])
        dv=N('Value');dv.name='dawn';dv.outputs[0].default_value=0.;gl=mix(dv.outputs[0],gl,mix(cm.outputs[0],dr.outputs[0],(.98,.82,.70)))
        full=mix(al2.outputs[0],gl,mv.outputs[0]);lp=N('LightPath');vis=N('Math',operation='MAXIMUM');L(lp.outputs['Is Camera Ray'],vis.inputs[0]);L(lp.outputs['Is Glossy Ray'],vis.inputs[1])
        bg=N('Background');bg.name='bg';L(gl,bg.inputs[0]);bc=N('Background');bc.name='bc';L(full,bc.inputs[0]);ms=N('MixShader');L(vis.outputs[0],ms.inputs[0]);L(bg.outputs[0],ms.inputs[1]);L(bc.outputs[0],ms.inputs[2]);o=N('OutputWorld');L(ms.outputs[0],o.inputs[0])
        w.cycles.sampling_method='NONE'
    w.node_tree.nodes['bg'].inputs[1].default_value=k;w.node_tree.nodes['bc'].inputs[1].default_value=kc;scene.world=w;return w
def HR(o,v):
    "hide_render only where it changes: every setting makes Blender sort out the whole scene anew"
    v=bool(v)
    if o.hide_render!=v:o.hide_render=v
def VG(o,v):
    if o.visible_glossy!=v:o.visible_glossy=v
    if o.visible_camera:o.visible_camera=False
def lamp(name,kind,loc,at,energy,color=WARM,**k):
    d=bpy.data.lights.get(name) or bpy.data.lights.new(name,kind);o=bpy.data.objects.get(name)
    if o is None:o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o)
    d.energy=energy;d.color=color
    for q,v in k.items():setattr(d,q,v)
    o.location=loc;o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y');o['base']=energy;return o
def aim(o,loc,at):o.location=loc;o.rotation_quaternion=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y')
def emit(m,c,k):
    m=bpy.data.materials.get(m)
    if not m:return
    nt=m.node_tree
    if not nt.nodes.get('nem'):
        nt.nodes.clear();e=_node(nt,'Emission');e.name='nem';o=_node(nt,'OutputMaterial');nt.links.new(e.outputs[0],o.inputs[0])
    nt.nodes['nem'].inputs[0].default_value=(*c,1);nt.nodes['nem'].inputs[1].default_value=k
def is_rope(o):
    "posts and velvet ropes between the visitors and the machine: all of them stand at y = -3"
    return o.type=='MESH' and o.name.startswith('G.') and abs(o.matrix_world.translation.y+3.)<1e-4 and abs(o.matrix_world.translation.x)<7.5
def night(scene,moon=1.,sky=1.,room=1.,table=1.,exposure=0.,skycam=1.,rope=True):
    for o in scene.objects:
        if o.type=='LIGHT' and o.get('G'):o.hide_render=True
        if o.get('Gc') or o.name.startswith(('G.sky','G.card')):o.hide_render=True
    L0.refine();world(scene,sky,skycam)
    if not rope:
        for o in scene.objects:
            if is_rope(o):o.hide_render=True
    # moonlight through the windows
    s=lamp('N.moon','SUN',(0,0,30),Vector((0,0,30))-MOON*10,1.15*moon,(.60,.74,1.));s.data.angle=math.radians(1.6)
    # the glass ceiling lets in the night: a broad, weak, cool light from above; polished metal sees it
    emit('G.laysky',COOL,.050*sky);lc=bpy.data.objects.get('G.laycard')
    if lc:lc.visible_diffuse=lc.visible_glossy=lc.visible_transmission=True;lc.visible_shadow=False
    # the opal lamps, turned down
    q=bpy.data.materials.get('G.opal')
    if q:
        b=q.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(*WARM,1);b.inputs['Emission Strength'].default_value=.9*room;q.cycles.emission_sampling='NONE'
    import st_G as G
    for i,x in enumerate(G.LAMPX):lamp('N.opal%d'%i,'POINT',(x,G.LAMPY,G.LAMPZ-.02),(x,G.LAMPY,0),26.*room,WARM,shadow_soft_size=.17)
    emit('G.glow',(1.,.60,.30),.30*room)
    # a small lamp over the tea table
    lamp('N.table','SPOT',(-2.75,-2.55,2.55),(-2.24,-1.62,.74),34.*table,TUNG,spot_size=math.radians(44),spot_blend=.9,shadow_soft_size=.05)
    q=bpy.data.materials.get('G.flame');fo=bpy.data.objects.get('G.flame')
    if fo:fo.hide_render=True
    q=bpy.data.materials.get('G.steam')
    if q:L0.steam_mat(q,(.40,.36,.33),.80)
    for o in scene.objects:
        if o.name.startswith('G.steam'):o.visible_diffuse=o.visible_glossy=o.visible_transmission=o.visible_shadow=False
    H=bpy.app.handlers.render_pre
    for x in [x for x in H if getattr(x,'__name__','')=='_pre']:H.remove(x)
    H.append(L0._pre)
    v=scene.view_settings;v.view_transform='AgX';v.look='AgX - Medium High Contrast';v.exposure=exposure;v.gamma=1
_E={}
def setenv(scene,moon=6.,sky=5.,skycam=.7,room=.8,table=2.5,exposure=.8,glow=1.,moondir=None,dawn=0.):
    "the same as night(), but only what changes, picture by picture"
    v=dict(moon=moon,sky=sky,skycam=skycam,room=room,table=table,exposure=exposure,glow=glow,moondir=tuple(moondir or MOON),dawn=dawn);c={k for k in v if _E.get(k)!=v[k]};_E.update(v);O=bpy.data.objects;w=bpy.data.worlds['N.world'].node_tree.nodes
    if 'moondir' in c:
        m=Vector(moondir).normalized();rx=m.cross(Vector((0,0,1))).normalized();ry=rx.cross(m).normalized()
        for n,q in(('m.c',m),('m.x',rx),('m.y',ry)):w[n].inputs[1].default_value=q
        o=O['N.moon'];o.rotation_mode='QUATERNION';o.location=(0,0,30);o.rotation_quaternion=(-m).to_track_quat('-Z','Y')
    if 'moon' in c:O['N.moon'].data.energy=1.15*moon
    if 'sky' in c or 'dawn' in c:
        w['bg'].inputs[1].default_value=sky;w['dawn'].outputs[0].default_value=min(1.,dawn);emit('G.laysky',tuple(a*(1-min(1,dawn))+b*min(1,dawn) for a,b in zip(COOL,(.62,.74,1.))),.050*sky+.9*dawn)
        for o in scene.objects:
            if o.type=='LIGHT' and o.get('G') in('win','fill'):
                k=dawn*({'win':3.2,'fill':.55}[o['G']]);o.data.energy=k*pi*o.data.size*o.data.size_y;o.data.color=(.74,.84,1.) if o['G']=='win' else (1.,.88,.76);HR(o,dawn<=1e-4)
    if 'skycam' in c:w['bc'].inputs[1].default_value=skycam
    if 'room' in c:
        q=bpy.data.materials.get('G.opal')
        if q:q.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.9*room
        for i in range(5):
            o=O.get('N.opal%d'%i)
            if o:o.data.energy=26.*room
        emit('G.glow',(1.,.60,.30),.30*room*glow)
    if 'table' in c:O['N.table'].data.energy=34.*table
    if 'exposure' in c:scene.view_settings.exposure=exposure
def candle(scene,t,k):
    "the candle on the tea table: k = 1 burns, 0 out"
    fo=bpy.data.objects.get('G.flame')
    if fo is None:return
    if k>.01:
        L0.flame(scene,'night',t)
        for o in scene.objects:
            if o.type=='LIGHT' and o.get('G')=='candle':a=o.data.energy/1.35;o.data.energy=1.9*k*a;o.data.color=(1.,.56,.22);HR(o,False)
    elif not fo.hide_render or _E.get('cd')!=0:
        HR(fo,True);_E['cd']=0
        for o in scene.objects:
            if o.type=='LIGHT' and o.get('G')=='candle':o.data.energy=0.;HR(o,True)
# lamps that light one part of the machine: name -> list of (kind, place, aim, watts, width of the lamp and its spread in degrees | cone in degrees, seen in polished things)
# broad lamps, so that brass has something to shine with; they hang where a gallery would have them
SPOTS=dict(
 carousel=[('A',(-6.7,-2.7,5.4),(-5.45,-.05,1.2),22.,(1.0,.45,54),1),('A',(-4.3,3.0,4.6),(-5.1,.2,1.25),12.,(.9,.45,50),1)],
 attention=[('A',(-4.5,-2.9,5.3),(-3.75,-.3,1.3),20.,(1.0,.45,50),1),('A',(-2.7,-3.2,1.0),(-3.65,-.3,1.1),3.,(.7,.5,54),1)],
 wall1=[('A',(-2.7,-3.2,6.2),(-1.95,0,1.7),24.,(1.4,.5,56),1),('A',(-.3,-3.8,1.0),(-1.7,0,2.4),4.5,(1.0,.6,60),0)],
 wall2=[('A',(.5,-3.2,6.2),(.9,0,1.7),22.,(1.4,.5,54),1),('A',(2.5,-3.2,6.2),(2.5,0,1.7),22.,(1.4,.5,54),1),('A',(4.5,-3.2,6.2),(4.2,0,1.7),22.,(1.4,.5,54),1),('A',(3.9,-4.2,.8),(2.6,0,2.5),6.,(1.6,.6,64),0)],
 rods=[('A',(.4,-3.6,6.2),(.9,-.05,4.3),7.,(1.4,.35,44),0),('A',(2.6,-3.6,6.2),(2.6,-.05,4.3),7.,(1.4,.35,44),0),('A',(4.8,-3.6,6.2),(4.3,-.05,4.3),7.,(1.4,.35,44),0),('A',(1.0,-4.6,2.6),(2.5,0,4.3),4.,(1.8,.5,54),1)],
 tower=[('A',(4.5,-2.9,5.4),(5.85,-.1,1.5),20.,(.9,.5,50),1),('A',(7.6,-3.0,3.2),(6.1,.2,2.0),9.,(.9,.6,54),1)])
def spots(scene,lv=None):
    lv=lv or {}
    for k,L in SPOTS.items():
        v=lv.get(k,0.)
        for i,(kd,p,a,w,c,gl) in enumerate(L):
            n=f'N.s.{k}.{i}'
            if kd=='A':o=lamp(n,'AREA',p,a,w*v,TUNG,shape='RECTANGLE',size=c[0],size_y=c[1],spread=math.radians(c[2]))
            else:o=lamp(n,'SPOT',p,a,w*v,TUNG,spot_size=math.radians(c),spot_blend=.55,shadow_soft_size=.09)
            VG(o,bool(gl));HR(o,v<=1e-4)
def cycles(scene,spp=64,thr=.02,gpu=True):
    R=scene.render;R.engine='CYCLES';c=scene.cycles
    if gpu:
        p=bpy.context.preferences.addons['cycles'].preferences;ok=False
        for k in('OPTIX','CUDA','METAL','HIP'):
            try:p.compute_device_type=k
            except TypeError:continue
            p.get_devices()
            for d in p.devices:d.use=d.type==k;ok|=d.use
            if ok:break
        gpu=ok
    c.device='GPU' if gpu else 'CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=thr;c.adaptive_min_samples=0
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='ACCURATE'
    try:c.denoising_quality='HIGH';c.denoising_use_gpu=gpu
    except Exception:pass
    c.max_bounces=7;c.diffuse_bounces=3;c.glossy_bounces=5;c.transmission_bounces=6;c.transparent_max_bounces=24;c.volume_bounces=0;c.caustics_reflective=c.caustics_refractive=False;c.blur_glossy=.5;c.sample_clamp_indirect=4.;c.sample_clamp_direct=0.
    c.use_light_tree=False;c.light_sampling_threshold=.005;c.use_fast_gi=False;R.use_persistent_data=True;R.threads_mode='AUTO';return gpu
