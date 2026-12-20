"""What stands in the gallery for this film besides the machine: the phone, the printed cards on the floor, the small lamps over the words, spare tablets, the photograph and the page.
build(sc) makes everything and puts it far below the floor; at(name,matrix) brings a thing to its place. All motion is worked out in state functions, picture by picture."""
import bpy,math,os,json,random
import numpy as np
from mathutils import Vector,Matrix,Quaternion,Euler
import lib,nlook as N
X=os.path.dirname(os.path.abspath(__file__));TEX=os.environ.get('EX_TEX') or os.path.join(X,'tex');pi=math.pi
AWAY=Matrix.Translation((0,0,-5000.));CW,CH_=.210,.148                      # a card
TX,TY,ZT=-2.2,-1.6,.70                                                       # the tea table
D=json.load(open(os.path.join(X,'data','cards.json')))
def img(f,cs='sRGB'):
    n=os.path.basename(f);i=bpy.data.images.get(n)
    if i is None:i=bpy.data.images.load(f if os.path.isabs(f) else os.path.join(TEX,f));i.name=n;i.colorspace_settings.name=cs
    return i
def node(nt,t,**k):
    n=nt.nodes.new('ShaderNode'+t)
    for q,v in k.items():setattr(n,q,v)
    return n
# ------------------------------------------------------------------------------------------------ materials
def m_paper(name,sheet,cols,rows,back=None):
    "printed card: the object's property 'cell' says which field of the sheet it shows"
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;L=nt.links.new;b=nt.nodes['Principled BSDF'];uv=node(nt,'UVMap',uv_map='UVMap');at=node(nt,'Attribute',attribute_type='OBJECT',attribute_name='cell')
    ad=node(nt,'VectorMath',operation='ADD');L(uv.outputs[0],ad.inputs[0]);L(at.outputs['Vector'],ad.inputs[1]);dv=node(nt,'VectorMath',operation='DIVIDE');L(ad.outputs[0],dv.inputs[0]);dv.inputs[1].default_value=(cols,rows,1)
    ti=node(nt,'TexImage',image=img(sheet),interpolation='Cubic');L(dv.outputs[0],ti.inputs[0]);c=ti.outputs['Color']
    if back:
        t2=node(nt,'TexImage',image=img(back),interpolation='Cubic');L(dv.outputs[0],t2.inputs[0]);sd=node(nt,'UVMap',uv_map='side');sp=node(nt,'SeparateXYZ');L(sd.outputs[0],sp.inputs[0]);mx=node(nt,'Mix',data_type='RGBA');L(sp.outputs[0],mx.inputs[0]);L(c,mx.inputs[6]);L(t2.outputs['Color'],mx.inputs[7]);c=mx.outputs[2]
    else:
        sd=node(nt,'UVMap',uv_map='side');sp=node(nt,'SeparateXYZ');L(sd.outputs[0],sp.inputs[0]);mx=node(nt,'Mix',data_type='RGBA');L(sp.outputs[0],mx.inputs[0]);L(c,mx.inputs[6]);mx.inputs[7].default_value=(.80,.77,.70,1);c=mx.outputs[2]
    L(c,b.inputs['Base Color']);fibre(nt,b);return m
def fibre(nt,b,k=.10):
    L=nt.links.new;tc=node(nt,'TexCoord');ns=node(nt,'TexNoise');L(tc.outputs['Object'],ns.inputs['Vector']);ns.inputs['Scale'].default_value=900;ns.inputs['Detail'].default_value=3;bp=node(nt,'Bump');bp.inputs['Strength'].default_value=k;bp.inputs['Distance'].default_value=.0002;L(ns.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=.78;b.inputs['Specular IOR Level'].default_value=.25
def m_single(name,file,rough=.78,spec=.25,back=(.80,.77,.70)):
    "one picture on one sheet of paper"
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;L=nt.links.new;b=nt.nodes['Principled BSDF'];uv=node(nt,'UVMap',uv_map='UVMap');ti=node(nt,'TexImage',image=img(file),interpolation='Cubic',extension='EXTEND');L(uv.outputs[0],ti.inputs[0])
    sd=node(nt,'UVMap',uv_map='side');sp=node(nt,'SeparateXYZ');L(sd.outputs[0],sp.inputs[0]);mx=node(nt,'Mix',data_type='RGBA');L(sp.outputs[0],mx.inputs[0]);L(ti.outputs['Color'],mx.inputs[6]);mx.inputs[7].default_value=(*back,1);L(mx.outputs[2],b.inputs['Base Color']);fibre(nt,b)
    b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec;return m
def m_plain(name,c,metal=0.,rough=.5,**k):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
    for q,v in k.items():b.inputs[q.replace('_',' ')].default_value=v
    return m
# ------------------------------------------------------------------------------------------------ geometry
def sheetmesh(name,w,h,t,nx,ny,bend):
    "a sheet of paper, slightly bent: bend(x,y) -> height. UV 0..1 on both faces (the back reads right way up when the sheet is turned over about its long axis); 'side' = 1 on the back"
    v=[];f=[];uv=[];sd=[]
    P=lambda i,j:(-w/2+w*i/nx,-h/2+h*j/ny)
    for s in(0,1):
        for j in range(ny+1):
            for i in range(nx+1):x,y=P(i,j);v.append((x,y,bend(x,y)+(t/2 if s==0 else -t/2)))
    n=(nx+1)*(ny+1);q=lambda i,j,s:s*n+j*(nx+1)+i
    for s in(0,1):
        for j in range(ny):
            for i in range(nx):
                c=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                if s:c=c[::-1]
                f.append([q(a,b,s) for a,b in c]);uv.append([(a/nx,b/ny if s==0 else 1-b/ny) for a,b in c]);sd.append(s)
    rim=[(i,0) for i in range(nx)]+[(nx,j) for j in range(ny)]+[(nx-i,ny) for i in range(nx)]+[(0,ny-j) for j in range(ny)]
    for k,a in enumerate(rim):
        b=rim[(k+1)%len(rim)];f.append([q(*a,1),q(*b,1),q(*b,0),q(*a,0)]);uv.append([(.02,.02)]*4);sd.append(1)
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);u=me.uv_layers.new(name='UVMap').data;w_=me.uv_layers.new(name='side').data;k=0
    for a,s in zip(uv,sd):
        for p in a:u[k].uv=p;w_[k].uv=(s,s);k+=1
    for i,p in enumerate(me.polygons):p.use_smooth=i<2*nx*ny
    return me
def rrect(w,h,r,n=8):
    o=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):a=math.radians(a0+90*i/n);o.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return o
class Things:
    pass
T=Things()
def new(name,me,M=AWAY,shadow=True):
    o=bpy.data.objects.new(name,me);T.col.objects.link(o);o.matrix_world=M;o['prop']=1;o.visible_shadow=shadow;return o
def frame(o,x,y,z):return Matrix(((x[0],y[0],z[0],o[0]),(x[1],y[1],z[1],o[1]),(x[2],y[2],z[2],o[2]),(0,0,0,1)))
def build(sc,sets=('sol','gap','fact')):
    T.col=bpy.data.collections.new('P');sc.collection.children.link(T.col);b=lib.B('Q');T.b=b;R=random.Random(11)
    # ---- cards: four bends shared by all
    bends=[lambda x,y,a=a,c=c,d=d:a*(x/.105)**2+c*(x/.105)*(y/.074)+d*max(0,(x/.105+y/.074)/2-.35)**2 for a,c,d in((.0012,.0006,.006),(.0018,-.0008,.004),(.0008,.0010,.008),(.0014,-.0004,.002))]
    mt=dict(sol=m_paper('P.sol','sol.jpg',10,10),gap=m_paper('P.gap','gap.jpg',10,10),fact=m_paper('P.fact','fact.jpg',8,7,'alt.jpg'));T.cards={}
    for s in sets:
        n,cols,rows=dict(sol=(100,10,10),gap=(100,10,10),fact=(56,8,7))[s];ms=[]
        for q,bf in enumerate(bends):me=sheetmesh(f'P.{s}.m{q}',CW,CH_,.00035,14,10,bf);me.materials.append(mt[s]);ms.append(me)
        L=[]
        for k in range(n):o=new(f'P.{s}.{k}',ms[R.randrange(4)]);o['cell']=[float(k%cols),float(rows-1-k//cols),0.];L.append(o)
        T.cards[s]=L
    T.big={}                                                               # single cards seen close
    # ---- phone: 71.5 x 149 x 7.8 mm, standing on a small brass easel
    W,H_,TH=.0715,.1494,.0078;alu=m_plain('P.alu',(.30,.31,.33),1.,.28);gl=m_plain('P.face',(.006,.006,.008),0.,.035,Coat_Weight=.3)
    body=b.extrude(rrect(W,H_,.0118,10),TH,'brass',bevel=.0014);body.materials.clear();body.materials.append(alu)
    face=b.extrude(rrect(W-.0022,H_-.0022,.0108,10),.0006,'brass',bevel=.0002);face.materials.clear();face.materials.append(gl)
    T.phone=[new('P.ph.body',body),new('P.ph.face',face)];sw=W-.0062;sh=sw*1688/780
    me=bpy.data.meshes.new('P.ph.scr');o=rrect(sw,sh,.0088,8);me.from_pydata([(x,y,0) for x,y in o],[],[list(range(len(o)))]);u=me.uv_layers.new(name='UVMap').data
    for i,(x,y) in enumerate(o):u[i].uv=(x/sw+.5,y/sh+.5)
    m=bpy.data.materials.new('P.scr');m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.004,.004,.005,1);p.inputs['Roughness'].default_value=.035;uv=node(nt,'UVMap',uv_map='UVMap')
    ti=node(nt,'TexImage',image=img('ph_off.png'),interpolation='Cubic',extension='EXTEND');ti.name='pic';nt.links.new(uv.outputs[0],ti.inputs[0]);nt.links.new(ti.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=2.2;m.cycles.emission_sampling='FRONT';me.materials.append(m)
    T.phone.append(new('P.ph.scr',me));T.scr=m
    st=[(b.extrude(rrect(.062,.050,.008,6),.0042,'brass',bevel=.0010,z0=0),Matrix()),(b.box(.050,.0052,.0100,'brass',.0010),Matrix.Translation((0,-.0155,.0085))),(b.box(.030,.0045,.070,'brass',.0012),Matrix.Translation((0,.0120,.036))@Euler((math.radians(-14),0,0)).to_matrix().to_4x4())]
    T.easel=new('P.easel',b.join(st));T.pw,T.phh=W,H_
    # ---- a small lamp over every word: brass arm from the inner post of the slot, a pearl of frosted glass
    arm=b.join([(b.tube([(.668,0,1.3735),(.668,0,1.384),(.6655,0,1.3925),(.656,0,1.396),(.612,0,1.396),(.6035,0,1.3985),(.600,0,1.4045)],.0026,'brass',10),Matrix()),(b.lathe([(0,0),(.0070,0),(.0078,.0012),(.0078,.0062),(.0060,.0078),(.0060,.0120),(.0074,.0136),(0,.0136)],'gilt',28),Matrix.Translation((.600,0,1.4035))),(b.cyl(.0070,.0036,'gilt',24,.0010),Matrix.Translation((.668,0,1.3745)))])
    pearl=b.lathe([(.0062*math.cos(0)*0+r,z) for r,z in((0,.0),(.0056,.0004),(.0072,.0030),(.0108,.0086),(.0124,.0142),(.0120,.0196),(.0098,.0240),(.0060,.0268),(0,.0278))],'enamel',32,80)
    m=bpy.data.materials.new('P.pearl');m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.80,.77,.70,1);p.inputs['Roughness'].default_value=.32;at=node(nt,'Attribute',attribute_type='OBJECT',attribute_name='k');lw=node(nt,'LayerWeight');lw.inputs[0].default_value=.35
    r=node(nt,'MapRange');nt.links.new(lw.outputs['Facing'],r.inputs[0]);r.inputs[3].default_value=1.25;r.inputs[4].default_value=.55;mu=node(nt,'Math',operation='MULTIPLY');nt.links.new(at.outputs['Fac'],mu.inputs[0]);nt.links.new(r.outputs[0],mu.inputs[1]);nt.links.new(mu.outputs[0],p.inputs['Emission Strength']);p.inputs['Emission Color'].default_value=(1.,.66,.33,1);m.cycles.emission_sampling='NONE'
    pearl.materials.clear();pearl.materials.append(m);T.arm=[new(f'P.arm.{j}',arm) for j in range(16)];T.pearl=[];T.plight=[]
    for j in range(16):
        o=new(f'P.pearl.{j}',pearl,shadow=False);o['k']=0.;T.pearl.append(o)
        for q in(0,1):
            d=bpy.data.lights.new(f'P.pl.{j}.{q}','POINT');d.energy=0;d.color=(1.,.74,.44);d.shadow_soft_size=.012;l=bpy.data.objects.new(d.name,d);T.col.objects.link(l);l.matrix_world=AWAY;l.visible_glossy=False;T.plight.append(l)
    # ---- spare tablets
    import tablet as TAB,st_E as SE
    T.tabsets={'main':{v:bpy.data.objects[f'E.tab.{v}.0'].data for v in range(24)}};T.tabnow='main';T.TAB=TAB;T.slim=SE.slim
    T.tea=new('P.tea',T.tabsets['main'][9]);T.extra=new('P.is',T.tabsets['main'][0]);T.morph={}
    T.lights={}
    # ---- the cord a loose tablet hangs on: a ring through its hole, a cord up into the dark
    T.hang=new('P.hang',b.join([(b.tube([(0,.045*math.sin(a*pi/18),.090-.045*math.cos(a*pi/18)) for a in range(37)],.0017,'brass',10),Matrix()),(b.tube([(0,0,.1345),(0,0,3.6)],.0014,'s0',8),Matrix()),(b.cyl(.0044,.011,'brass',16,.001),Matrix.Translation((0,0,.1395)))]))
    # ---- a thin plate of brass that covers the rest of a sentence
    pl=b.extrude(rrect(.119,.0205,.0022,5),.0016,'brass',bevel=.0005);T.plate=new('P.plate',pl)
    # ---- a small key for the clamps of the pulleys
    T.key=new('P.key',b.join([(b.cyl(.0030,.052,'steel',20,.0004),Matrix.Translation((0,0,.026))),(b.lathe([(0,0),(.0046,0),(.0050,.0006),(.0050,.0085),(.0044,.0095),(0,.0095)],'steel',28),Matrix.Translation((0,0,-.0005))),(b.box(.046,.0052,.0052,'brass',.0016),Matrix.Translation((0,0,.052))),(b.sphere(.0044,'gilt') if hasattr(b,'sphere') else b.cyl(.0040,.008,'gilt',20,.001),Matrix.Translation((.023,0,.052))),(b.sphere(.0044,'gilt') if hasattr(b,'sphere') else b.cyl(.0040,.008,'gilt',20,.001),Matrix.Translation((-.023,0,.052)))]))
    return T
def sea(seed=5):
    "pages all over the floor of the gallery, as far as the walls, except where the 56 cards lie: one mesh, 64 different pages"
    if getattr(T,'seao',None):return T.seao
    R=random.Random(seed);v=[];f=[];uv=[];pw,ph=.150,.212;n=0;P_=[]
    for iy in range(150):
        for ix in range(200):
            x=-8.45+ix*.0945*1.;y=-17.35+iy*.115
            if x>10.2 or y>-1.0:continue
            P_.append((x+R.uniform(-.05,.05),y+R.uniform(-.05,.05)))
    R.shuffle(P_)
    for x,y in P_:
        if -2.52<x<.02 and -5.86<y<-4.14:continue
        if abs(x+2.2)<.32 and abs(y+1.6)<.32:continue
        z=.0016+.011*R.random();a=R.gauss(0,.9) if R.random()<.8 else R.uniform(-3,3);c,s_=math.cos(a),math.sin(a);cell=(R.randrange(8),R.randrange(8));cu=R.uniform(-.006,.010);tx,ty=R.gauss(0,.010),R.gauss(0,.010);b0=len(v)
        for j in range(4):
            for i in range(3):
                p,q=(i/2-.5)*pw,(j/3-.5)*ph;v.append((x+c*p-s_*q,y+s_*p+c*q,z+cu*((i-1)**2)*.7+cu*((j/1.5-1)**2)*.9*(1 if j>1 else .3)+tx*p+ty*q+.0012))
        for j in range(3):
            for i in range(2):
                k=b0+j*3+i;f.append((k,k+1,k+4,k+3));uv.append([((cell[0]+a_/2)/8,(cell[1]+b_/3)/8) for a_,b_ in((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
        n+=1
    me=bpy.data.meshes.new('P.sea');me.from_pydata(v,[],f);u=me.uv_layers.new(name='UVMap').data;k=0
    for q in uv:
        for p in q:u[k].uv=p;k+=1
    for p in me.polygons:p.use_smooth=True
    m=bpy.data.materials.new('P.sea');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];ti=node(nt,'TexImage',image=img('web.jpg'),interpolation='Cubic');nt.links.new(ti.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.7;b.inputs['Specular IOR Level'].default_value=.3;me.materials.append(m)
    T.seao=new('P.sea',me);print('sea',n,'pages',len(f),'faces',flush=True);return T.seao
def spare(n):
    "one more loose tablet (P.tb0, P.tb1, ...) or one more ring with its cord (P.hg0, ...), made when it is first asked for"
    o=bpy.data.objects.get(n)
    return o or new(n,T.tabsets['main'][0] if n.startswith('P.tb') else T.hang.data)
def tea_things():
    "names of what makes up the cup with its stand and thermometer, and of the steam"
    cup=[]
    for o in bpy.data.objects:
        if o.type not in('MESH','CURVE') or not o.name.startswith('G.') or o.name.startswith(('G.steam','G.wax','G.flame','G.candle')):continue
        bb=[o.matrix_world@Vector(q) for q in o.bound_box];lo=[min(q[i] for q in bb) for i in range(3)];hi=[max(q[i] for q in bb) for i in range(3)]
        if lo[0]>-2.345 and hi[0]<-2.14 and lo[1]>-1.74 and hi[1]<-1.47 and lo[2]>.698 and hi[2]<1.02:cup.append(o.name)
    cup=list(dict.fromkeys(cup+['G.spindle','G.arbor','G.r1','G.rb0','G.rb1','G.bc1','G.skin','G.teasurf','cord.G.coilb','cord.G.coils']))   # what moves in and over the tea
    return cup,[o.name for o in bpy.data.objects if o.name.startswith('G.steam')]
def tabset(name,model=None):
    "all 288 tablets show the steps of another model"
    if name==T.tabnow:return
    if name not in T.tabsets:
        S={}
        for v in range(24):
            me=T.slim(T.TAB.tablet(T.b,v,model))
            try:
                import H_flat;H_flat.flat([me])
            except Exception:pass
            S[v]=me
        T.tabsets[name]=S
    for v in range(24):
        for k in range(12):bpy.data.objects[f'E.tab.{v}.{k}'].data=T.tabsets[name][v]
    T.tabnow=name
def onetab(model,v,key):
    if key not in T.morph:
        me=T.slim(T.TAB.tablet(T.b,v,model))
        try:
            import H_flat;H_flat.flat([me])
        except Exception:pass
        T.morph[key]=me
    return T.morph[key]
def bigcard(name,file,w=CW,h=CH_,rough=.78,spec=.25,bend=.0012,back=(.80,.77,.70)):
    if name not in T.big:
        me=sheetmesh('P.big.'+name,w,h,.00035,20,14,lambda x,y:bend*(x/(w/2))**2+.4*bend*(x/(w/2))*(y/(h/2)));me.materials.append(m_single('P.big.'+name,file,rough,spec,back));T.big[name]=new('P.big.'+name,me)
    return T.big[name]
# ------------------------------------------------------------------------------------------------ places on the floor
PX,PY=.262,.205
CENTRE=dict(sol=(-1.25,-5.0),gap=(1.72,-5.0),fact=(-1.25,-5.0))
def home(s,k,c=None):
    "where card k lies: centre and turn about z; a little careless"
    r=random.Random(f'{s}{k}');cx,cy=c or CENTRE[s]
    if s=='fact':i,j=k//7,k%7;x=cx+(i-3.5)*PX;y=cy+(3-j)*PY                                        # a column for every noun, a row for every adjective
    else:i,j=k%10,k//10;x=cx+(i-4.5)*PX;y=cy+(4.5-j)*PY
    return Vector((x+r.uniform(-.004,.004),y+r.uniform(-.004,.004),.0012+.0004*r.random())),math.radians(r.uniform(-1.6,1.6))
sm=lambda x:(lambda y:y*y*(3-2*y))(min(1.,max(0.,x)))
def lying(s,k,c=None):p,a=home(s,k,c);return Matrix.Translation(p)@Matrix.Rotation(a,4,'Z')
def falling(s,k,u,c=None):
    "card k on its way down; u 0..1, 1 = lies"
    if u>=1:return lying(s,k,c)
    if u<=0:return AWAY
    r=random.Random(f'f{s}{k}');p,a=home(s,k,c);w=(1-u);h=.62*w**1.55+.012*w*(1-w)*4*0;ph=r.uniform(0,6.28);q=r.uniform(4.,6.5)
    tilt=.55*w**1.1*math.sin(q*w+ph);roll=.50*w**1.1*math.cos(q*.9*w+ph*1.7);off=Vector((.10*w*math.sin(q*w+ph+.7),-.16*w*w+.05*w*math.cos(q*w+ph),h+.074*abs(math.sin(tilt))+.1*abs(math.sin(roll))*.9))
    return Matrix.Translation(p+off)@Matrix.Rotation(a+r.uniform(-1.3,1.3)*w*w,4,'Z')@Matrix.Rotation(tilt,4,'X')@Matrix.Rotation(roll,4,'Y')
def turning(s,k,u,c=None):
    "card k turned over about its long side: u 0..1"
    p,a=home(s,k,c);e=sm(u);z=.074*abs(math.sin(pi*e))+.045*math.sin(pi*sm(min(1,u*1.05)))
    return Matrix.Translation(p+Vector((0,-.01*math.sin(pi*e),z)))@Matrix.Rotation(a*(1-2*e),4,'Z')@Matrix.Rotation(pi*e,4,'X')
def lifted(s,k,h,tilt=0.,c=None,dx=0.,dy=0.):
    p,a=home(s,k,c);return Matrix.Translation(p+Vector((dx,dy,h)))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(tilt,4,'X')
# ------------------------------------------------------------------------------------------------ setting things down
def setm(o,M):o.matrix_world=M
def phone_mats(M):
    "M: the middle of the phone's foot, x to the right, z up; the phone leans back 14 degrees. Places of body, face, screen and easel"
    L=M@Matrix.Translation((0,-.0125,.0042))@Euler((math.radians(-14),0,0)).to_matrix().to_4x4()                         # leaning plane: x right, z up along the phone, y into it
    F=L@Matrix.Translation((0,.0040,T.phh/2))@Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))                            # local z towards the viewer
    return F,F@Matrix.Translation((0,0,.0039)),F@Matrix.Translation((0,0,.00425)),M
def phone_pic(name):
    "a screen: a file of its own (num/n00.jpg), or ph_NAME.jpg or .png"
    n=T.scr.node_tree.nodes['pic'];i=img(name if name.endswith('.jpg') else f'ph_{name}.jpg' if os.path.exists(os.path.join(TEX,f'ph_{name}.jpg')) else f'ph_{name}.png')
    if n.image!=i:n.image=i
def bulbs(ang,w,on=True,gain=1.):
    "ang: angle of every slot; w: weight of every slot, 0..1"
    for j in range(16):
        M=Matrix.Translation((-5.3,.15,0))@Matrix.Rotation(ang[j],4,'Z') if on else AWAY;T.arm[j].matrix_world=M;T.pearl[j].matrix_world=M@Matrix.Translation((.600,0,1.4168))
        k=max(0.,w[j])*gain;T.pearl[j]['k']=k*34.;T.pearl[j].update_tag()
        for q in(0,1):
            l=T.plight[2*j+q];l.matrix_world=M@Matrix.Translation((.690,(.072 if q else -.072),1.402));l.data.energy=k*3.4 if on else 0.
def plate_at(p):return Matrix.Translation(p)
def table(x,y,a=0.,z=ZT):return Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(a),4,'Z')
