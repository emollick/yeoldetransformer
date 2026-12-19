# st_G.py : THE ROOM, THE TEA, THE LIGHT (station G of the Answering Machine).
#  build(b) makes: gallery (walls, arched windows, floor, door, drawings, rope), the tea table with cup, saucer, spoon,
#  biscuit and the bimetal thermometer whose linkage carries the tea's temperature to D's fulcrum, the world and the lights.
#  Lights carry a custom property o['G']='win'|'fill'|'rim'|'lamp'|'sun'|'candle' which look.py reads. The area lights light only diffuse surfaces; what polished
#  metal reflects are emissive cards o['Gc']='win'|'front'|'fill'|'rim' (the last two are made by look.py): no light sampling, clean at 8 samples.
#  Set env NOLOOK=1 to skip look() (plain Principled materials for a glb export).
import bpy,bmesh,math,os,random
from lib import *
from mathutils import Vector,Matrix,noise
H=os.path.dirname(os.path.abspath(__file__));FONT=os.path.join(H,'font.ttf')
# ---------------------------------------------------------------- room
XL,XR,YB,YF,ZC=-8.6,10.4,4.2,-17.6,7.4
WALL=.5
WIN=dict(w=2.1,sill=1.28,spring=4.55)           # clear opening at the glass; splayed +.26 each side on the room face
WY=[1.9,-1.9,-5.7,-9.5,-13.3]                   # left wall window centres (y)
FX=[-5.6,-1.7,2.2,6.1]                          # front wall window centres (x), behind the camera
DOOR=(8.55,1.56,3.1)                            # back wall door: centre x, width, height
LAY=(-5.6,6.6,-6.6,-3.4)                        # laylight in the ceiling x0,x1,y0,y1
ZRAIL,ZF0=6.02,1.13                             # picture rail, foot of the painted field
LAMPX=[-5.2,-2.5,.2,2.9,5.6];LAMPY,LAMPZ=-2.7,6.02
# ---------------------------------------------------------------- tea + linkage (shared with st_G.js : keep in step)
TX,TY,ZT=-2.2,-1.6,.70                           # table centre, top
CX,CY=-2.245,-1.63                               # cup / spindle axis
RP=.02/math.radians(135)                         # pinion pitch radius: 135 deg of pointer per unit of T -> .02 m
ZTEA=ZT+.0645                                    # tea level
ZRK=ZT+.158                                      # rack height
APX=ZT+.226                                      # bevel apex / dial axis height
RC=.05                                           # arm of every bell crank (perpendicular pin distance)
Y1=CY-RP-.0047                                   # plane of rack rod, R1, R2, R3
XB1=-1.828                                       # bell crank 1 axis x (z = ZRK-RC)
X2=XB1+RC                                        # vertical rod R2
ZB2=.17;ZR=ZB2-RC                                # bell crank 2 axis height, low rod height (.12)
XB2=X2+RC
X4=-.425                                         # rod R4 (between C's bed, x<-.437, and D's left post, x>-.405)
XB4,YB4=X4-RC,.25                                # rocker shaft
XB3=X4-RC;YB3=Y1+RC                              # bell crank 3 axis (vertical)
YD,ZD=.30,.356                                   # slide rod R5 along x, its eye sits on D's pin at (-.33+.02T,.30)
XD=-.31                                          # D's pin at T=1
# roller guides: (kind, position)   kind 'x' / 'y' = direction of the rod they carry
RR=.011
ROLL=[('x',-1.60,Y1),('x',-1.10,Y1),('x',-.60,Y1),('y',X4,-1.38),('y',X4,-.95),('y',X4,-.55),('y',X4,-.262)]
# ---------------------------------------------------------------- materials
def gm(n,c,metal=0,rough=.5,**k):
    nm='G.'+n;m=bpy.data.materials.get(nm)
    if not m:
        m=bpy.data.materials.new(nm);b=m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
        for q,v in k.items():b.inputs[q.replace('_',' ')].default_value=v
        m.diffuse_color=(*c,1)
    return nm
def mats():
    gm('plaster',(.43,.388,.325),0,.92,Specular_IOR_Level=.15);gm('ceiling',(.46,.425,.365),0,.95,Specular_IOR_Level=.1)
    gm('field',(.102,.121,.140),0,.85,Specular_IOR_Level=.2);gm('wain',(.135,.152,.140),0,.42);gm('stone',(.36,.320,.262),0,.30);gm('joint',(.285,.250,.200),0,.7);gm('sill',(.66,.62,.54),0,.45)
    gm('iron',(.045,.052,.05),0,.38);gm('velvet',(.22,.008,.014),0,.95,Sheen_Weight=.6,Sheen_Roughness=.4)
    gm('paper',(.80,.745,.60),0,.85);gm('mount',(.86,.83,.75),0,.9);gm('ink',(.035,.045,.085),0,.8);gm('wash',(.50,.56,.60),0,.85)
    gm('tea',(.12,.030,.008),0,.02,IOR=1.33);gm('skin',(.26,.135,.07),0,.42,IOR=1.36);gm('biscuit',(.60,.335,.125),0,.8,Specular_IOR_Level=.25)
    gm('toast',(.40,.185,.06),0,.8,Specular_IOR_Level=.25)
    gm('opal',(.88,.86,.80),0,.25);gm('silver',(.82,.82,.80),1,.14);gm('cobalt',(.02,.055,.32),0,.10,Coat_Weight=.5)
    gm('glaze',(.90,.895,.87),0,.07,Coat_Weight=.4);gm('glow',(1,.8,.55),0,.9);gm('sky',(.8,.88,1),0,1);gm('laysky',(.8,.88,1),0,1);gm('steam',(1,1,1),0,1);gm('wax',(.86,.80,.66),0,.42,Subsurface_Weight=.0);gm('flame',(1,.7,.3),0,1);gm('moquette',(.10,.018,.02),0,.95)
# ---------------------------------------------------------------- geometry helpers
def MB(o,u,v,n):return Matrix(((u[0],v[0],n[0],o[0]),(u[1],v[1],n[1],o[1]),(u[2],v[2],n[2],o[2]),(0,0,0,1)))
def rect(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def arch(w,z0,zs,n=20):
    r=w/2;return [(-r,z0),(r,z0)]+[(r*math.cos(pi*i/n),zs+r*math.sin(pi*i/n)) for i in range(n+1)]
def txt(b,s,size,depth,m,res=3):
    """lettering facing +z ; depth 0 = flat face. Evaluated in a scratch scene: lib's b.text re-evaluates the whole film scene for every word."""
    cu=bpy.data.curves.new('t','FONT');cu.body=s;cu.size=size;cu.extrude=depth/2;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=res;cu.font=bpy.data.fonts.load(FONT,check_existing=True)
    sc=bpy.data.scenes.get('G.txt') or bpy.data.scenes.new('G.txt');o=bpy.data.objects.new('t',cu);sc.collection.objects.link(o)
    with bpy.context.temp_override(scene=sc,view_layer=sc.view_layers[0]):me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o);bpy.data.curves.remove(cu);b.n+=1;me.name='%s.t%d'%(b.pre,b.n);me.materials.clear();me.materials.append(mat(m));return me
def loft(b,loops,m,closed=True,cap=False,ang=40):
    n=len(loops[0]);v=[p for l in loops for p in l];f=[]
    for k in range(len(loops)-1):
        for i in range(n if closed else n-1):a=k*n+i;c=k*n+(i+1)%n;f.append((a,c,c+n,a+n))
    if cap:f+=[list(range(n)),list(range((len(loops)-1)*n,len(loops)*n))]
    return b.raw(v,f,m,ang)
def worm_tube(b,pts,radii,m,seg=12,up=None,sq=1.0,ang=60):
    """swept tube with varying radius; sq = flattening of the second axis"""
    P=[Vector(p) for p in pts];n=len(P);L=[];u=Vector(up) if up else None
    for i,p in enumerate(P):
        t=(P[min(n-1,i+1)]-P[max(0,i-1)]).normalized()
        if u is None:u=t.orthogonal().normalized()
        u=(u-t*u.dot(t)).normalized();w=t.cross(u);r=radii[i]
        L.append([tuple(p+u*(r*math.cos(2*pi*k/seg))+w*(r*sq*math.sin(2*pi*k/seg))) for k in range(seg)])
    return loft(b,L,m,True,True,ang)
def bez(p,n=20):
    """smooth catmull-rom through points"""
    P=[Vector(q) for q in p];P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]];o=[]
    for i in range(1,len(P)-2):
        for k in range(n):
            t=k/n;a,b_,c,d=P[i-1:i+3];o.append(.5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3))
    o.append(P[-2]);return [tuple(q) for q in o]
def prism(b,prof,L,m,ang=35):
    """closed profile [(d,z)] swept along local z length L, centred"""
    return b.extrude(prof,L,m)
# ---------------------------------------------------------------- the room
def room(b):
    P,W='G.plaster','G.wain'
    wi=WIN;w0,sill,zs=wi['w'],wi['sill'],wi['spring'];w1=w0+.52
    Lw=MB((XL,0,0),(0,1,0),(0,0,1),(1,0,0));Bw=MB((0,YB,0),(1,0,0),(0,0,1),(0,-1,0))
    Rw=MB((XR,0,0),(0,-1,0),(0,0,1),(-1,0,0));Fw=MB((0,YF,0),(-1,0,0),(0,0,1),(0,1,0))
    at=lambda M,u,v=0,n=0:M@Matrix.Translation((u,v,n))
    hole=lambda c:[(c+x,z) for x,z in arch(w1,sill-.02,zs)]
    b.put(b.extrude(rect(YF-.6,0,YB+.6,ZC+.2),.03,P,[hole(c) for c in WY],z0=-.03),rot=Lw)
    b.put(b.extrude(rect(-XR-.6,0,-XL+.6,ZC+.2),.03,P,[hole(-c) for c in FX],z0=-.03),rot=Fw)
    dx,dw,dh=DOOR
    out=[(XL-.6,0),(dx-dw/2,0),(dx-dw/2,dh),(dx+dw/2,dh),(dx+dw/2,0),(XR+.6,0),(XR+.6,ZC+.2),(XL-.6,ZC+.2)]
    b.put(b.extrude(out,.03,P,z0=-.03),rot=Bw)
    b.put(b.extrude(rect(-YB-.6,0,-YF+.6,ZC+.2),.03,P,z0=-.03),rot=Rw)
    # the wall behind the machine is painted, from the dado to the picture rail: brass, ivory and steel read against it
    out=[(XL,ZF0),(dx-dw/2,ZF0),(dx-dw/2,dh),(dx+dw/2,dh),(dx+dw/2,ZF0),(XR,ZF0),(XR,ZRAIL+.005),(XL,ZRAIL+.005)]
    b.put(b.extrude(out,.004,'G.field',z0=0),rot=Bw)
    # --- one window, shared
    inn=[(x,z,0) for x,z in arch(w1,sill-.02,zs)];ext=[(x,z,-WALL) for x,z in arch(w0,sill,zs)]
    rev=loft(b,[inn,ext],P)
    # architrave: inverted U
    def U(wa,wb,z0):
        o=[(wb/2,z0)]+[(wb/2*math.cos(pi*i/24),zs+wb/2*math.sin(pi*i/24)) for i in range(25)]+[(-wb/2,z0)]
        i_=[(-wa/2,z0)]+[(wa/2*math.cos(pi-pi*i/24),zs+wa/2*math.sin(pi-pi*i/24)) for i in range(25)]+[(wa/2,z0)]
        return o+i_
    arc1=b.extrude(U(w1,w1+.30,sill),.035,P,bevel=.010,z0=0);arc2=b.extrude(U(w1+.06,w1+.20,sill),.055,P,bevel=.012,z0=0)
    slab=b.box(w1+.42,.06,WALL+.14,'G.sill',.012);apr=b.box(w1+.30,.10,.05,P,.012)
    ow=w0+.02
    fr=b.extrude(arch(ow,sill,zs),.10,'G.iron',[[(x,z) for x,z in arch(w0-.13,sill+.07,zs)]],bevel=.008)
    parts=[(rev,Matrix()),(arc1,Matrix()),(arc2,Matrix()),(slab,xf((0,sill-.03,-WALL/2+.07))),(apr,xf((0,sill-.11,.02))),(fr,xf((0,0,-WALL+.05)))]
    zb=-WALL+.05;vb=b.box(.045,zs-sill,.07,'G.iron',.006);hb=b.box(w0-.1,.028,.05,'G.iron',.005)
    for x in (-w0/6,w0/6):parts.append((vb,xf((x,(sill+zs)/2,zb))))
    n=5
    for k in range(1,n):parts.append((hb,xf((0,sill+(zs-sill)*k/n,zb))))
    parts.append((b.box(w0-.08,.07,.09,'G.iron',.008),xf((0,zs,zb))))
    rb=b.box(w0/2-.36,.03,.05,'G.iron',.005)
    for a in (36,72,108,144):
        q=math.radians(a);rm=.36+(w0/2-.36)/2;parts.append((rb,xf((rm*math.cos(q),zs+rm*math.sin(q),zb),(0,0,q))))
    hr=[(.39*math.cos(pi*i/20),zs+.39*math.sin(pi*i/20)) for i in range(21)]+[(.355*math.cos(pi-pi*i/20),zs+.355*math.sin(pi-pi*i/20)) for i in range(21)]
    parts.append((b.extrude(hr,.05,'G.iron',bevel=.004),xf((0,0,zb))))
    # espagnolette handle and two hinge knuckles: brass
    parts.append((b.cyl(.008,.9,'brass',12),xf((w0/6,sill+1.1,zb+.042),(pi/2,0,0))));parts.append((b.sphere(.022,'brass',16),xf((w0/6,sill+1.1,zb+.056))))
    for q in(-.40,.40):parts.append((b.box(.03,.05,.02,'brass',.004),xf((w0/6,sill+1.1+q,zb+.042))))
    win=b.join(parts)
    for c in WY:b.put(win,rot=at(Lw,c))
    for c in FX:b.put(win,rot=at(Fw,-c))
    # --- sky cards (camera only)
    card=b.raw([(-2.6,-.6,0),(2.6,-.6,0),(2.6,6.6,0),(-2.6,6.6,0)],[(0,1,2,3)],'G.sky')
    for i,c in enumerate(WY):o=camonly(b.put(card,rot=at(Lw,c,.6,-1.1),name='G.sky%g'%c),glossy=True);o['Gc']='win';o['i']=i
    for c in FX:camonly(b.put(card,rot=at(Fw,-c,.6,-1.1),name='G.skyf%g'%c),glossy=True)['Gc']='front'
    # --- wainscot
    ZW=1.14
    sk=[(0,0),(.05,0),(.05,.17),(.042,.19),(.034,.195),(.026,.215),(.018,.23),(0,.23)]
    cap=[(0,ZW-.10),(.020,ZW-.10),(.026,ZW-.075),(.044,ZW-.06),(.048,ZW-.04),(.066,ZW-.03),(.07,ZW-.008),(.062,ZW),(0,ZW+.005)]
    pw_c={}
    def pan(w):
        k=round(w,3)
        if k not in pw_c:
            h=ZW-.10-.23-.16;r=b.extrude(rect(-w/2,-h/2,w/2,h/2),.018,W,[rect(-w/2+.035,-h/2+.035,w/2-.035,h/2-.035)],bevel=.007)
            f=b.box(w-.16,h-.16,.018,W,.009);pw_c[k]=b.join([(r,Matrix()),(f,xf((0,0,-.002)))])
        return pw_c[k]
    def run(M,u0,u1):
        L=u1-u0;m=(u0+u1)/2
        S=M@MB((m,0,0),(0,0,1),(0,1,0),(-1,0,0)) # local x->n, y->z, z->-u
        b.put(b.extrude(sk,L,W),rot=S);b.put(b.extrude(cap,L,W),rot=S);b.put(b.box(L,ZW-.1,.016,W,0),rot=at(M,m,(ZW-.1)/2,.008))
        n=max(1,round(L/1.02));p=L/n
        for i in range(n):b.put(pan(p-.15),rot=at(M,u0+p*(i+.5),.23+(ZW-.33)/2,.022))
    run(Lw,YF,YB);run(Rw,-YB,-YF);run(Fw,-XR,-XL);run(Bw,XL,dx-dw/2-.2);run(Bw,dx+dw/2+.2,XR)
    # --- cornice + picture rail
    zc=6.28
    cor=[(0,zc),(.03,zc),(.035,zc+.03),(.06,zc+.04),(.065,zc+.10),(.11,zc+.13),(.14,zc+.17),(.20,zc+.19),(.205,zc+.26),(.235,zc+.29),(.25,zc+.33),(.25,zc+.36),(0,zc+.36)]
    cove=[(0,zc+.36)]+[(.22+.75*(1-math.cos(pi/2*i/12)),zc+.36+(ZC-zc-.36)*math.sin(pi/2*i/12)) for i in range(13)]+[(0,ZC)]
    rail=[(0,ZRAIL),(.012,ZRAIL),(.02,ZRAIL+.015),(.028,ZRAIL+.02),(.028,ZRAIL+.035),(.016,ZRAIL+.04),(0,ZRAIL+.045)]
    dent=b.box(.07,.06,.055,P,.006);M_=[]
    for M,u0,u1 in ((Lw,YF,YB),(Rw,-YB,-YF),(Fw,-XR,-XL),(Bw,XL,XR)):
        L=u1-u0;m=(u0+u1)/2;S=M@MB((m,0,0),(0,0,1),(0,1,0),(-1,0,0))
        b.put(b.extrude(cor,L,P),rot=S);b.put(b.extrude(cove,L,'G.ceiling'),rot=S);b.put(b.extrude(rail,L,P),rot=S)
    nd=int((XR-XL)/.14)
    b.put(b.join([(dent,xf((XL+.1+.14*i,zc+.155,.085))) for i in range(nd)]),rot=Bw)
    nd=int((YB-YF)/.14);b.put(b.join([(dent,xf((YF+.1+.14*i,zc+.155,.085))) for i in range(nd)]),rot=Lw)
    # --- ceiling with laylight
    x0,x1,y0,y1=LAY
    b.put(b.extrude(rect(XL-.6,YF-.6,XR+.6,YB+.6),.1,'G.ceiling',[rect(x0,y0,x1,y1)],z0=0),(0,0,ZC))
    fr=[(b.extrude(rect(x0-.16,y0-.16,x1+.16,y1+.16),.10,'G.ceiling',[rect(x0+.03,y0+.03,x1-.03,y1-.03)],bevel=.02),Matrix())]
    nx=9
    for i in range(1,nx):fr.append((b.box(.05,y1-y0,.07,'G.ceiling',.006),xf((x0+(x1-x0)*i/nx,(y0+y1)/2,0))))
    for i in range(1,3):fr.append((b.box(x1-x0,.04,.06,'G.ceiling',.006),xf(((x0+x1)/2,y0+(y1-y0)*i/3,0))))
    b.put(b.join(fr),(0,0,ZC+.01))
    camonly(b.put(b.raw([(x0-.4,y0-.4,0),(x1+.4,y0-.4,0),(x1+.4,y1+.4,0),(x0-.4,y1+.4,0)],[(0,1,2,3)],'G.laysky'),(0,0,ZC+.5),name='G.laycard'),glossy=True)
    # --- floor: limestone slabs, joints, inlaid brass
    e=1.2;b.put(b.raw([(XL-e,YF-e,0),(XR+e,YF-e,0),(XR+e,YB+5,0),(XL-e,YB+5,0)],[(0,1,2,3)],'G.stone'),name='G.floor')
    v=[];f=[]
    def strip(xa,ya,xb,yb,z):
        i=len(v);v.extend([(xa,ya,z),(xb,ya,z),(xb,yb,z),(xa,yb,z)]);f.append((i,i+1,i+2,i+3))
    S=1.1;jw=.0018
    k=math.ceil(XL/S)
    while k*S<XR:strip(k*S-jw,YF,k*S+jw,YB,.0004);k+=1
    k=math.ceil(YF/S)
    while k*S<YB:strip(XL,k*S-jw,XR,k*S+jw,.0004);k+=1
    b.put(b.raw(v,f,'G.joint'),name='G.joints')
    v.clear();f.clear()
    def frame(xa,ya,xb,yb,t,z=.0009):
        strip(xa-t,ya-t,xb+t,ya+t,z);strip(xa-t,yb-t,xb+t,yb+t,z);strip(xa-t,ya+t,xa+t,yb-t,z);strip(xb-t,ya+t,xb+t,yb-t,z)
    frame(-7.35,-2.46,7.35,2.2,.011);frame(-7.21,-2.32,7.21,2.06,.004)
    for sx in(-7.28,7.28):
        for sy in(-2.39,2.13):strip(sx-.035,sy-.035,sx+.035,sy+.035,.0011)
    # scale along the front: a brass rule, 1 tick per decimetre, long per metre, under the machine's nose
    for k in range(-72,73):strip(k*.1-.0018,-2.316,k*.1+.0018,-2.29+(.03 if k%5==0 else 0)+(.03 if k%10==0 else 0),.0008)
    b.put(b.raw(v,f,'brass'),name='G.inlay')
    for s,x,sz in (('CONTEXT',-5.3,.17),('ATTENTION',-3.66,.17),('HIDDEN LAYER',-1.72,.17),('OUTPUT',2.5,.17),('MOTIVE POWER',6.05,.10)):
        b.put(txt(b,s,sz,0,'brass',4),(x,-2.16 if sz>.12 else -2.18,.0012))
    # --- door
    door(b,Bw,at)
    # --- drawings
    drawings(b,Lw,Bw,Rw,Fw,at)
    # --- rope barrier
    rope(b)
    # --- pendant lamps
    lamps(b)
def camonly(o,glossy=False):
    o.visible_diffuse=False;o.visible_glossy=glossy;o.visible_transmission=False;o.visible_volume_scatter=False;o.visible_shadow=False;return o
def door(b,Bw,at):
    dx,dw,dh=DOOR;W='G.wain';P='G.plaster'
    # reveal
    for s in(-1,1):b.put(b.box(.03,dh,WALL,W,.004),rot=at(Bw,dx+s*(dw/2+.015),dh/2,-WALL/2))
    b.put(b.box(dw+.06,.03,WALL,W,.004),rot=at(Bw,dx,dh+.015,-WALL/2))
    # architrave, frieze, cornice
    o=[(-dw/2-.19,0),(-dw/2-.19,dh+.19),(dw/2+.19,dh+.19),(dw/2+.19,0),(dw/2,0),(dw/2,dh),(-dw/2,dh),(-dw/2,0)]
    b.put(b.extrude(o,.05,W,bevel=.012,z0=0),rot=at(Bw,dx))
    o=[(-dw/2-.15,0),(-dw/2-.15,dh+.15),(dw/2+.15,dh+.15),(dw/2+.15,0),(dw/2+.05,0),(dw/2+.05,dh+.05),(-dw/2-.05,dh+.05),(-dw/2-.05,0)]
    b.put(b.extrude(o,.075,W,bevel=.012,z0=0),rot=at(Bw,dx))
    b.put(b.box(dw+.42,.22,.05,W,.006),rot=at(Bw,dx,dh+.30,.025));b.put(b.box(dw+.58,.06,.14,W,.016),rot=at(Bw,dx,dh+.44,.06));b.put(b.box(dw+.66,.045,.18,W,.016),rot=at(Bw,dx,dh+.49,.08))
    ped=[(-dw/2-.33,0),(dw/2+.33,0),(0,.36)];inn=[(-dw/2-.10,.055),(dw/2+.10,.055),(0,.27)]
    b.put(b.extrude(ped,.06,W,z0=0),rot=at(Bw,dx,dh+.51));b.put(b.extrude(ped,.15,W,[inn],bevel=.012,z0=0),rot=at(Bw,dx,dh+.51))
    t=txt(b,'LECTURE ROOM',.105,.006,'brass');b.put(t,rot=at(Bw,dx,dh+.30,.053))
    # leaves
    lw=dw/2-.006;lf=[(b.box(lw,dh-.03,.045,W,.004),Matrix())]
    for z,h in((-1.02,.86),(-.02,.86),(1.02,.94)):
        for s in (-1,1):
            lf.append((b.extrude(rect(-lw/2+.11,-h/2,lw/2-.11,h/2),.018,W,[rect(-lw/2+.14,-h/2+.03,lw/2-.14,h/2-.03)],bevel=.006),xf((0,z,s*.026))));lf.append((b.box(lw-.36,h-.14,.014,W,.007),xf((0,z,s*.025))))
    lf.append((b.lathe([(0,0),(.012,0),(.012,.02),(.026,.035),(.030,.05),(.024,.066),(0,.07)],'brass',20),xf((lw/2-.05,-.12,.022))));lf.append((b.box(.05,.22,.006,'brass',.002),xf((lw/2-.05,-.12,.025))))
    leaf=b.join(lf)
    q=math.radians(58)
    b.put(leaf,rot=at(Bw,dx+dw/2-lw/2,dh/2,-.10)@xf((0,0,0),(0,pi,0))@xf((0,0,0)))
    b.put(leaf,rot=at(Bw,dx-dw/2,dh/2,-.14)@xf((0,0,0),(0,q,0))@xf((lw/2,0,0)))
    # the lit lobby beyond
    v=[(dx-1.3,YB+WALL,0),(dx+1.6,YB+WALL,0),(dx+1.6,YB+3.6,0),(dx-1.3,YB+3.6,0)];h=3.9
    vv=v+[(x,y,h) for x,y,_ in v];camonly(b.put(b.raw(vv,[(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'G.glow'),name='G.lobby'),glossy=True)
    b.put(b.extrude([(XL-.6,0),(dx-dw/2-.03,0),(dx-dw/2-.03,dh+.03),(dx+dw/2+.03,dh+.03),(dx+dw/2+.03,0),(XR+.6,0),(XR+.6,ZC),(XL-.6,ZC)],.03,P,z0=-.03),rot=at(Bw,0,0,-WALL))
    b.put(b.extrude(rect(-.35,-.45,.35,.45),.03,'gilt',[rect(-.29,-.39,.29,.39)],bevel=.008),rot=at(Bw,dx-.15,1.9,-3.58));b.put(b.box(.6,.8,.01,'G.paper',0),rot=at(Bw,dx-.15,1.9,-3.58))
def drawings(b,Lw,Bw,Rw,Fw,at):
    V=[];F=[];PEN=1.45
    def seg(p,q,w):
        dx,dy=q[0]-p[0],q[1]-p[1];d=math.hypot(dx,dy) or 1;k=PEN*w/2;nx,ny=-dy/d*k,dx/d*k;i=len(V)
        V.extend([(p[0]+nx,p[1]+ny,0),(p[0]-nx,p[1]-ny,0),(q[0]-nx,q[1]-ny,0),(q[0]+nx,q[1]+ny,0)]);F.append((i,i+1,i+2,i+3))
    def poly(pts,w=.0016,close=False):
        n=len(pts);i0=len(V);k=PEN*w/2
        for i,p in enumerate(pts):
            a=pts[i-1] if close or i else p;c=pts[(i+1)%n] if close or i<n-1 else p;N=[]
            for u,v in((a,p),(p,c)):
                d=math.hypot(v[0]-u[0],v[1]-u[1])
                if d>1e-9:N.append((-(v[1]-u[1])/d,(v[0]-u[0])/d))
            mx,my=sum(q[0] for q in N)/len(N),sum(q[1] for q in N)/len(N);L=max(.5,mx*N[0][0]+my*N[0][1]);mx,my=mx/L*k,my/L*k
            V.extend([(p[0]+mx,p[1]+my,0),(p[0]-mx,p[1]-my,0)])
        for i in range(n if close else n-1):j=(i+1)%n;F.append((i0+2*i,i0+2*i+1,i0+2*j+1,i0+2*j))
    def circ(x,y,r,w=.0016,n=40,a0=0,a1=2*pi):
        cl=abs(a1-a0-2*pi)<1e-6;poly([(x+r*math.cos(a0+(a1-a0)*i/n),y+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n if cl else n+1)],w,cl)
    def box(x0,y0,x1,y1,w=.0016):poly(rect(x0,y0,x1,y1),w,True)
    def gear(x,y,r,T,w=.0014):
        o=[]
        for k in range(T):
            for d,q in((-.28,-1),(-.14,1),(.14,1),(.28,-1)):
                a=2*pi*(k+d)/T;rr=r+q*r*1.0/T*1.1;o.append((x+rr*math.cos(a),y+rr*math.sin(a)))
        poly(o,w,True);circ(x,y,r*.8,.001);circ(x,y,r*.14,w)
        for k in range(6):a=k*pi/3;seg((x+r*.14*math.cos(a),y+r*.14*math.sin(a)),(x+r*.8*math.cos(a),y+r*.8*math.sin(a)),.001)
    def cl(x0,y0,x1,y1): # centre line
        n=9
        for i in range(n):
            t0,t1=i/n,(i+.62)/n;seg((x0+(x1-x0)*t0,y0+(y1-y0)*t0),(x0+(x1-x0)*t1,y0+(y1-y0)*t1),.0008)
    def sheet(kind,w,h,title,sub):
        V.clear();F.clear();box(-w/2+.03,-h/2+.03,w/2-.03,h/2-.03,.0022);box(-w/2+.038,-h/2+.038,w/2-.038,h/2-.038,.0008)
        if kind=='ga': # general arrangement, front elevation of the machine
            s=1/9;ox=-.15*s;oy=-h/2+.20
            X=lambda x:ox+x*s;Z=lambda z:oy+z*s
            seg((X(-6.6),Z(0)),(X(6.9),Z(0)),.002)
            circ(X(-5.3),Z(1.2),.02,.001);box(X(-6.2),Z(1.05),X(-4.4),Z(1.12));box(X(-5.6),Z(0),X(-5),Z(1.05))
            for j in range(9):box(X(-6.15+.2*j),Z(1.15),X(-6.02+.2*j),Z(1.36),.001)
            box(X(-4.2),Z(0),X(-3.15),Z(2.6))
            for i in range(4):circ(X(-3.95+.18*i),Z(1.75),.13*s,.001,20)
            box(X(-3.07),Z(0),X(-.45),Z(4.1))
            for hh in range(12):
                for i in range(8):circ(X(-2.85+.27*i),Z(.85+.27*hh),.06*s,.0009,8)
            box(X(-.28),Z(0),X(5.2),Z(4.1))
            for hh in range(12):
                seg((X(-.28),Z(.85+.27*hh)),(X(5.2),Z(.85+.27*hh)),.0007)
                for i in range(24):circ(X(-.05+.22*i),Z(.85+.27*hh),.05*s,.0008,6)
            for i in range(24):box(X(-.09+.22*i),Z(3.9+.2*math.sin(i*1.7)),X(-.01+.22*i),Z(4.45+.2*math.sin(i*1.7)),.0009)
            box(X(-.2),Z(4.66),X(5.2),Z(5.1));box(X(5.9),Z(0),X(6.6),Z(5));circ(X(6.25),Z(4.7),.18*s);box(X(6.05),Z(2.6),X(6.45),Z(3.5));seg((X(6.25),Z(3.5)),(X(6.25),Z(4.5)),.001);circ(X(5.4),Z(1.2),.5*s)
        elif kind=='disc':
            gear(-.10,.06,.16,36);circ(-.10,.06,.11,.001);cl(-.34,.06,.36,.06);cl(-.10,-.18,-.10,.28)
            circ(.17,.06,.105,.0016);circ(.17,.06,.095,.0008);gear(.17,-.12,.055,18);seg((-.10,.06),(.17,.06),.001);seg((.17,.06),(.17,-.12),.001)
            for i in range(5):seg((-.3,-.16-.012*i),(.02,-.16-.012*i),.0008)
        elif kind=='gen':
            cx,cy,R=-.05,.06,.19;o=[]
            circ(cx,cy,R*.25,.0016);circ(cx,cy,R*.1,.0016)
            for k in range(16):
                a=2*pi*k/16;d=.016/R
                poly([(cx+R*math.cos(a-d),cy+R*math.sin(a-d)),(cx+R*.62*math.cos(a-d*1.6),cy+R*.62*math.sin(a-d*1.6)),(cx+R*.62*math.cos(a+d*1.6),cy+R*.62*math.sin(a+d*1.6)),(cx+R*math.cos(a+d),cy+R*math.sin(a+d))],.0013)
                circ(cx+R*1.09*math.cos(a+pi/16),cy+R*1.09*math.sin(a+pi/16),R*.13,.0013,10,a+pi/16+pi*.68,a+pi/16+pi*1.32)
            circ(cx+R*1.02,cy,.04,.0016);circ(cx+R*1.02-.036,cy,.007,.0016);cl(cx-R*1.2,cy,cx+R*1.5,cy);cl(cx,cy-R*1.2,cx,cy+R*1.2)
        else: # the thermometer
            poly([(-.12,-.14),(-.09,-.02),(-.085,.0),(.085,.0),(.09,-.02),(.12,-.14)][1:5],.0016);circ(0,-.02,.085,.0016,24,pi,2*pi);seg((-.085,-.02),(.085,-.02),.0016);circ(.105,-.045,.028,.0016,20,-pi*.6,pi*.6)
            poly([(-.17,-.105),(-.12,-.118),(.12,-.118),(.17,-.105)],.0016)
            poly([(.02*math.cos(i*.55),-.075+.0022*i) for i in range(60)],.0011);seg((0,-.085),(0,.17),.0014);circ(0,.21,.055,.0018);circ(0,.21,.047,.0008)
            for k in range(13):a=math.radians(225-22.5*k);seg((.047*math.cos(a),.21+.047*math.sin(a)),(.040*math.cos(a),.21+.040*math.sin(a)),.0009)
            seg((0,.21),(-.02,.245),.0016);seg((-.01,.10),(.27,.10),.002);circ(.27,.08,.006);poly([(.27,.10),(.27,.06),(.31,.06)],.0016);seg((.31,.06),(.31,-.17),.0016);gear(0,.10,.014,14,.0009)
        me=b.raw(V,F,'G.ink');P=[(me,xf((0,0,.0048)))]
        P.append((txt(b,title,.030 if w>.8 else .024,0,'G.ink',2),xf((0,-h/2+.092,.0048))));P.append((txt(b,sub,.016,0,'G.ink',1),xf((0,-h/2+.062,.0048))))
        P.append((b.box(w,h,.004,'G.paper',0),xf((0,0,.0025))));return P
    def framed(kind,w,h,title,sub,fm='walnut'):
        W2,H2=w+.18,h+.18;P=sheet(kind,w,h,title,sub)
        P.append((b.box(W2,H2,.006,'G.mount',0),xf((0,0,-.002))));P.append((b.extrude(rect(-w/2-.006,-h/2-.006,w/2+.006,h/2+.006),.003,'G.mount',[rect(-w/2,-h/2,w/2,h/2)],bevel=.001),xf((0,0,.004))))
        P.append((b.extrude(rect(-W2/2-.045,-H2/2-.045,W2/2+.045,H2/2+.045),.034,fm,[rect(-W2/2,-H2/2,W2/2,H2/2)],bevel=.008),xf((0,0,.010))))
        P.append((b.extrude(rect(-W2/2-.008,-H2/2-.008,W2/2+.008,H2/2+.008),.030,'gilt',[rect(-W2/2+.006,-H2/2+.006,W2/2-.006,H2/2-.006)],bevel=.003),xf((0,0,.005))))
        return b.join(P)
    ga=framed('ga',1.62,.95,'THE ANSWERING MACHINE','GENERAL ARRANGEMENT . FRONT ELEVATION . SCALE ONE NINTH')
    di=framed('disc',.72,.62,'ATTENTION','FIG. 4 . DISC AND WHEEL INTEGRATOR');ge=framed('gen',.72,.62,'CONTEXT','FIG. 2 . SIXTEEN SLOT GENEVA');th=framed('th',.72,.62,'TEMPERATURE','FIG. 9 . IS THE TEA HOT ?')
    hang=lambda me,M,u,z,n=.012:(b.put(me,rot=at(M,u,z,n)@xf((0,0,0),(math.radians(-1.2),0,0))))
    hang(di,Bw,-7.62,2.45)
    hang(ga,Rw,6.0,2.55);hang(ge,Rw,.2,2.45);hang(th,Rw,2.2,2.45);hang(di,Rw,10.6,2.45)
    for c in (0.0,-3.8,-7.6,-11.4):hang((ge,th,di,ge)[int(-c/3.8)],Lw,c,2.35)
def rope(b):
    prof=[(0,0),(.155,0),(.16,.004),(.16,.012),(.15,.018),(.12,.026),(.075,.036),(.05,.05),(.032,.07),(.026,.09),(.022,.12),(.019,.16),(.0185,.80),(.022,.812),(.024,.82),(.022,.828),(.0185,.835),(.0185,.872),(.026,.884),(.0275,.89),(.026,.896),(.017,.902),(.017,.91),(.028,.922),(.034,.938),(.036,.952),(.034,.966),(.026,.98),(.012,.989),(.007,.993),(.006,1.0),(0,1.003)]
    post=b.lathe(prof,'brass',36);ringm=b.ring(.030,.019,.016,'brass',28)
    eye=b.tube([(.019+.016*(1-math.cos(a)),0,.016*math.sin(a)) for a in [pi*2*i/14 for i in range(15)]],.0035,'brass',8)
    N=8;xs=[-7.36+14.72*i/(N-1) for i in range(N)];y=-3.0
    for x in xs:
        b.put(post,(x,y,0))
        for r in(0,pi):b.put(eye,(x,y,.855),(0,0,r))
    L=xs[1]-xs[0]-.11;n=26;sag=.20;pts=[(-L/2+L*i/n,0,-sag*(1-(2*i/n-1)**2)) for i in range(n+1)]
    cord=b.tube(pts,.0165,'G.velvet',12);a=math.atan2(4*sag,L)
    fer=b.lathe([(0,-.032),(.0185,-.03),(.0195,-.02),(.0185,-.012),(.0195,0),(.0185,.02),(.012,.032),(.006,.037),(0,.038)],'brass',20)
    hook=b.tube([(0,0,0),(.012,0,.002),(.020,0,.010),(.018,0,.020),(.008,0,.022),(.002,0,.016)],.003,'brass',8)
    ob=[(cord,Matrix())]
    for s in(-1,1):ob.append((fer,xf((s*L/2,0,.004),(0,s*(pi/2-a),0))));ob.append((hook,xf((s*(L/2+.012),0,.012),(0,0,0 if s>0 else pi))))
    me=b.join(ob)
    for i in range(N-1):b.put(me,((xs[i]+xs[i+1])/2,y,.842))
def lamps(b):
    GP=[(.052,.0),(.085,-.03),(.135,-.085),(.160,-.15),(.160,-.20),(.140,-.255),(.10,-.295),(.05,-.318),(0,-.325)]
    def cr(P,k=6):   # a smooth line through the points, so that the lamp looks round from near by too
        Q=[P[0]]+P+[(-P[-2][0],P[-2][1])];o=[]
        for i in range(1,len(Q)-2):
            for j in range(k):
                t=j/k;a,b_,c,d=Q[i-1:i+3];o.append(tuple(.5*(2*b_[q]+(c[q]-a[q])*t+(2*a[q]-5*b_[q]+4*c[q]-d[q])*t*t+(-a[q]+3*b_[q]-3*c[q]+d[q])*t**3) for q in(0,1)))
        return [(max(0,r),z) for r,z in o]+[P[-1]]
    globe=b.lathe(cr(GP),'G.opal',96,70)
    fit=b.join([(b.lathe([(0,.16),(.012,.158),(.016,.13),(.03,.12),(.034,.10),(.03,.085),(.04,.07),(.066,.04),(.072,.02),(.070,-.006),(.058,-.012),(.05,-.004),(0,0)],'brass',36),Matrix()),
      (b.cyl(.009,ZC-LAMPZ-.12,'brass',14,z0=.14),Matrix()),(b.lathe([(0,0),(.09,0),(.088,-.012),(.06,-.03),(.03,-.04),(.014,-.06),(0,-.06)],'brass',30),xf((0,0,ZC-LAMPZ)))]+[(b.sphere(.016,'brass',14),xf((0,0,.45))),(b.sphere(.016,'brass',14),xf((0,0,.9)))])
    for i,x in enumerate(LAMPX):
        b.put(fit,(x,LAMPY,LAMPZ));o=b.put(globe,(x,LAMPY,LAMPZ),name='G.globe%d'%i);o.visible_shadow=False;o.visible_diffuse=False
# ---------------------------------------------------------------- tea helpers
def crank(b,arms,th,m,bore=.0025,slots=(),eyes=(),rh=.0085):
    """lever plate in xy: arms [(angle deg,length,half width at hub, half width at tip)] ; slots [(angle deg,r0,r1,half width)] ; eyes [(angle,r,rad)]"""
    A=sorted((math.radians(a)%(2*pi),L,wh,wt) for a,L,wh,wt in arms);o=[];n=len(A)
    for i,(a,L,wh,wt) in enumerate(A):
        c,s=math.cos(a),math.sin(a);R=lambda x,y:(c*x-s*y,s*x+c*y)
        x0=math.sqrt(rh*rh-wh*wh);f=.0016
        o+=[R(x0+f*.2,-wh-f*.5),R(x0+f*1.4,-wh)]
        o+=[R(L+wt*math.cos(q),wt*math.sin(q)) for q in [-pi/2+pi*k/12 for k in range(13)]]
        o+=[R(x0+f*1.4,wh),R(x0+f*.2,wh+f*.5)]
        d=math.atan2(wh+f*.9,x0);a1=a+d;a2=A[(i+1)%n][0]-math.atan2(A[(i+1)%n][2]+f*.9,math.sqrt(rh*rh-A[(i+1)%n][2]**2))
        if a2<a1-1e-6:a2+=2*pi
        k=max(2,int((a2-a1)/.22))
        o+=[(rh*math.cos(a1+(a2-a1)*j/k),rh*math.sin(a1+(a2-a1)*j/k)) for j in range(k+1)]
    H_=[[(bore*math.cos(2*pi*j/16),bore*math.sin(2*pi*j/16)) for j in range(16)]]
    for a,r0,r1,w in slots:
        a=math.radians(a);c,s=math.cos(a),math.sin(a)
        l=[(r1+w*math.cos(q),w*math.sin(q)) for q in [-pi/2+pi*k/8 for k in range(9)]]+[(r0+w*math.cos(q),w*math.sin(q)) for q in [pi/2+pi*k/8 for k in range(9)]]
        H_.append([(c*x-s*y,s*x+c*y) for x,y in l])
    for a,r,q in eyes:
        a=math.radians(a);H_.append([(r*math.cos(a)+q*math.cos(2*pi*j/14),r*math.sin(a)+q*math.sin(2*pi*j/14)) for j in range(14)])
    return b.extrude(o,th,m,H_,bevel=.0006)
def screw(b,r=.0035,h=.0028,m='blued'):
    """slotted cheese-head screw, head base at z=0, axis +z"""
    k='G.scr%g_%g_%s'%(r,h,m);me=bpy.data.meshes.get(k)
    if me:return me
    w=r*.16;n=20;o1=[];o2=[]
    a0=math.asin(w/r)
    for q in range(n+1):a=a0+(pi-2*a0)*q/n;o1.append((r*math.cos(a),r*math.sin(a)))
    for q in range(n+1):a=pi+a0+(pi-2*a0)*q/n;o2.append((r*math.cos(a),r*math.sin(a)))
    me=b.join([(b.cyl(r,h*.6,m,24,.0,z0=0),Matrix()),(b.extrude(o1,h*.45,m,bevel=.0003,z0=h*.55),Matrix()),(b.extrude(o2,h*.45,m,bevel=.0003,z0=h*.55),Matrix())]);me.name=k;return me
def jewel(b,h=.008):return b.join([(b.ring(.0036,.0016,h,'ruby',20,.0004),Matrix()),(b.ring(.0058,.0036,h+.0012,'gilt',24,.0005),Matrix())])
def knurl(b,r,h,m='brass'):
    T=int(r*2*pi/.0016);return b.join([(b.gear(2*r/T,T,h,m,.001),Matrix()),(b.cyl(r*.82,h*1.25,m,24,.0006),Matrix())])
YM=lambda p:MB(p,(1,0,0),(0,0,1),(0,-1,0))      # local xy plane -> world xz, local z -> -y (toward camera)
# ---------------------------------------------------------------- tea table
def tea(b):
    table(b);crockery(b);thermo(b);linkage(b)
def table(b):
    T=xf((TX,TY,0))
    top=b.lathe([(0,ZT-.025),(.10,ZT-.025),(.26,ZT-.023),(.298,ZT-.021),(.312,ZT-.019),(.322,ZT-.0145),(.333,ZT-.011),(.3385,ZT-.006),(.3405,ZT),(.3395,ZT+.004),(.336,ZT+.0062),(.331,ZT+.0062),(.3265,ZT+.0045),(.323,ZT+.0012),(.319,ZT),(.200,ZT),(0,ZT)],'walnut',96,50)
    b.put(top,(TX,TY,0));b.put(b.ring(.2885,.2845,.0008,'brass',96,.0002),(TX,TY,ZT+.0001));b.put(b.ring(.282,.2808,.0008,'brass',96,.0002),(TX,TY,ZT+.0001))
    col=b.lathe([(0,.085),(.012,.085),(.020,.10),(.034,.112),(.035,.125),(.035,.25),(.041,.262),(.042,.272),(.038,.28),(.029,.292),(.0235,.315),(.0255,.345),(.037,.385),(.0485,.42),(.0515,.445),(.048,.47),(.036,.502),(.026,.53),(.0215,.56),(.0205,.60),(.0235,.622),(.033,.634),(.036,.642),(.033,.650),(.042,.655),(.085,.662),(.105,.669),(.108,.675),(0,.676)],'walnut',48,50)
    b.put(col,(TX,TY,0))
    for z,r in((.2665,.0432),(.642,.0372),(.1185,.0362)):b.put(b.ring(r,r-.006,.006,'brass',48,.0015),(TX,TY,z))
    pts=bez([(.020,0,.185),(.06,0,.212),(.112,0,.200),(.168,0,.142),(.215,0,.078),(.258,0,.034),(.292,0,.020),(.318,0,.0215)],6);n=len(pts)
    rr=[.0225,.0245,.0225,.0175,.0135,.0115,.0118,.0150]
    rad=[]
    for i in range(n):
        q=i/(n-1)*7;k=min(6,int(q));f=q-k;f=f*f*(3-2*f);rad.append(rr[k]*(1-f)+rr[k+1]*f)
    leg=b.join([(worm_tube(b,pts,rad,'walnut',14,(0,1,0),1.0),Matrix()),(b.sphere(.0175,'walnut',16),xf((.318,0,.0235),(0,0,0))),(b.lathe([(0,0),(.016,0),(.0185,.003),(.0185,.008),(.014,.011),(0,.011)],'brass',24),xf((.318,0,0)))])
    for a in(90,210,330):b.put(leg,(TX,TY,0),(0,0,math.radians(a)))
def crockery(b):
    S=xf((CX,CY,ZT))
    # saucer
    sau=b.lathe([(0,.0030),(.020,.0030),(.0215,0),(.0255,0),(.0275,.0032),(.040,.0052),(.055,.0090),(.068,.0142),(.0765,.0178),(.0782,.0192),(.0775,.0202),(.076,.0200),(.067,.0168),(.054,.0117),(.041,.0082),(.030,.0068),(.0255,.0068),(.0245,.0078),(.0,.0078)],'G.glaze',72,50)
    b.put(sau,rot=S);b.put(b.ring(.0786,.0765,.0011,'gilt',72,.0004),(CX,CY,ZT+.0197))
    Z0=ZT+.0078
    out=[(.0165,.0025),(.0180,.0),(.0215,.0),(.0222,.0035),(.0250,.0078),(.0330,.0185),(.0402,.0335),(.0444,.0500),(.0466,.0625),(.0470,.0645)]
    inn=[(.0466,.0656),(.0457,.0650),(.0437,.0535),(.0393,.0360),(.0320,.0212),(.0225,.0122),(.010,.0100),(0,.0097)]
    so=[(p[0],p[2]) for p in bez([(r,0,z) for r,z in out[3:]],4)];si=[(p[0],p[2]) for p in bez([(r,0,z) for r,z in inn[1:]],4)]
    cup=b.lathe([(0,.0040),(.0150,.0036)]+out[:3]+so+[(.0471,.0651)]+[(.0468,.0656)]+si,'G.glaze',80,60)
    hp=bez([(.0446,0,.0546),(.0500,0,.0541),(.0568,0,.0553),(.0632,0,.0540),(.0674,0,.0472),(.0664,0,.0380),(.0604,0,.0292),(.0512,0,.0230),(.0428,0,.0215),(.0351,0,.0246)],10)
    hr=[.0034]*len(hp)
    for i in range(len(hp)):u=abs(2*i/(len(hp)-1)-1);hr[i]=.0026+.0006*u*u+.0017*max(0,(u-.82)/.18)**2.2
    han=worm_tube(b,hp,hr,'G.glaze',18,(0,1,0),1.25,80)
    ga=math.radians(-24)
    parts=[(cup,Matrix()),(han,xf((0,0,0),(0,0,ga))),(b.ring(.0475,.0458,.0013,'gilt',80,.0005),xf((0,0,.0651))),(b.ring(.0226,.0205,.0012,'gilt',48,.0004),xf((0,0,.0030)))]
    # cobalt lines and a ring of little gears painted on the cup (decals laid on the glaze)
    R_=lambda z:_interp(out,z)
    for z,h in((.0600,.0009),(.0418,.0007),(.0105,.0007)):
        prof=[(R_(z-h)+.00004,z-h),(R_(z-h)+.00016,z-h),(R_(z+h)+.00016,z+h),(R_(z+h)+.00004,z+h)];parts.append((b.lathe(prof,'G.cobalt',80,80),Matrix()))
    NG=14
    for k in range(NG):parts.append((decal(b,gearpts(.0060 if k%2==0 else .0047,16 if k%2==0 else 12,.0012),2*pi*k/NG,.0510,R_),Matrix()))
    me=b.join(parts);b.put(me,(CX,CY,Z0))
    # saucer band
    rs=lambda r:_interp([(z,r_) for r_,z in [(.027,.0068),(.030,.0068),(.041,.0082),(.054,.0117),(.067,.0168),(.076,.0200)]],r)
    for r in(.0720,.0600):
        b.put(b.lathe([(r-.0006,rs(r-.0006)+.00003),(r-.0006,rs(r-.0006)+.00018),(r+.0006,rs(r+.0006)+.00018),(r+.0006,rs(r+.0006)+.00003)],'G.cobalt',72,80),(CX,CY,ZT))
    # tea: a shallow disc with a meniscus
    rt=.04455;b.put(b.lathe([(0,0)]+[(rt*i/14,0) for i in range(1,13)]+[(rt*.95,.00005),(rt*.985,.0003),(rt,.0009),(rt+.0002,.0002),(rt*.6,-.02),(0,-.03)],'G.tea',72,70),(CX,CY,ZTEA),name='G.teasurf')
    # skin: wrinkled film, hidden just under the surface until the tea cools
    NR,NA=26,88;v=[];f=[]
    for i in range(NR+1):
        r=rt*.992*i/NR
        for k in range(NA):
            a=2*pi*k/NA;p=Vector((r*math.cos(a),r*math.sin(a),0))
            q=p*52;w=noise.fractal(Vector((q.x,q.y,1.7)),1.0,2.1,4);rw=noise.noise(Vector((q.x*1.3+4,q.y*1.3,7)));ridge=1-abs(noise.noise(Vector((q.x*2.6+3*rw,q.y*2.6,3.1))))*2.2
            h=.00042*w+.00030*max(-1,ridge)+.00022*(r/rt)**4
            v.append((p.x,p.y,h))
    for i in range(NR):
        for k in range(NA):a=i*NA+k;c=i*NA+(k+1)%NA;f.append((a,c,c+NA,a+NA))
    b.node('G.skin',b.raw(v,f,'G.skin',80))
    # spoon on the saucer
    sp=spoon(b);b.put(sp,rot=xf((CX-.026,CY-.0440,ZT+.0172),(math.radians(-14),math.radians(1.3),math.radians(-7))))
    # plate and biscuit
    px,py=TX+.145,TY-.115
    pl=b.lathe([(0,.0028),(.034,.0028),(.036,0),(.040,0),(.042,.003),(.055,.0052),(.068,.0098),(.0755,.0128),(.0768,.0140),(.0760,.0148),(.0745,.0146),(.066,.0118),(.054,.0078),(.046,.0062),(.040,.0058),(0,.0058)],'G.glaze',72,50)
    b.put(pl,(px,py,ZT));b.put(b.ring(.0772,.0750,.0011,'gilt',72,.0004),(px,py,ZT+.0144))
    b.put(b.lathe([(.0594,.0090),(.0594,.00925),(.0606,.0096),(.0606,.0093)],'G.cobalt',72,80),(px,py,ZT))
    biscuit(b,px-.004,py+.002,ZT+.0058)
    candle(b)
CND=(TX-.205,TY-.060)
def candle(b):
    x,y=CND
    st=b.lathe([(0,.0030),(.030,.0030),(.034,.0012),(.040,0),(.047,.0005),(.0535,.0045),(.0580,.0108),(.0596,.0126),(.0600,.0134),(.0592,.0140),(.0575,.0128),(.0525,.0072),(.0460,.0034),(.036,.0030),(.028,.0060),(.0185,.0085),(.0150,.0120),(.0138,.0200),(.0142,.0300),(.0160,.0330),(.0205,.0345),(.0212,.0360),(.0205,.0372),(.0130,.0374),(.0122,.0340),(.0122,.0150),(0,.0150)],'brass',64,50)
    hn=bez([(.0560,0,.0095),(.0680,0,.0135),(.0780,0,.0215),(.0770,0,.0325),(.0670,0,.0370),(.0585,0,.0320),(.0575,0,.0235),(.0600,0,.0165)],5);n=len(hn)
    han=worm_tube(b,hn,[.0030+.0008*math.sin(pi*i/(n-1)) for i in range(n)],'brass',10,(0,1,0),1.2)
    b.put(b.join([(st,Matrix()),(han,xf((0,0,0),(0,0,math.radians(205)))),(b.box(.020,.012,.0022,'brass',.0009),xf((0,0,0),(0,0,math.radians(205)))@xf((.0745,0,.0385),(0,-.15,0)))]),(x,y,ZT))
    # candle: slightly dished top, one run of wax
    cz=.1180;v=b.lathe([(0,.016),(.0112,.016),(.0115,.040),(.0113,.085),(.0112,cz-.004),(.0108,cz-.0008),(.0098,cz+.0004),(.0080,cz-.0012),(.0040,cz-.0030),(0,cz-.0034)],'G.wax',40,60)
    run=worm_tube(b,bez([(.0100,0,cz-.0004),(.0116,0,cz-.006),(.0119,0,cz-.020),(.0120,0,cz-.034),(.0121,0,cz-.046)],4),[.0010,.0019,.0016,.0017,.0020,.0022,.0016,.0015,.0015,.0015,.0015,.0016,.0018,.0022,.0026,.0021,.0006][:17],'G.wax',10)
    run2=worm_tube(b,bez([(.0100,0,cz-.0002),(.0115,0,cz-.005),(.0118,0,cz-.013),(.0119,0,cz-.021)],4),[.0008,.0015,.0016,.0014,.0013,.0013,.0013,.0014,.0015,.0017,.0021,.0016,.0005][:13],'G.wax',10)
    wk=b.tube([(0,0,cz-.004),(.0002,0,cz+.003),(.0006,.0002,cz+.0065),(.0014,.0004,cz+.0088)],.00055,'black',6)
    # body, wick, flame and light are separate, so that the candle can burn down through the afternoon (look.wax)
    b.put(b.join([(v,Matrix()),(run,xf((0,0,0),(0,0,math.radians(-70)))),(run2,xf((0,0,0),(0,0,math.radians(-150))))]),(x,y,ZT),name='G.waxbody');b.put(wk,(x,y,ZT),name='G.wick')
    pool=b.lathe([(.0108,.0366),(.0150,.0371),(.0186,.0372),(.0203,.0376),(.0209,.0384),(.0204,.0393),(.0180,.0400),(.0150,.0409),(.0128,.0424),(.0116,.0446),(.0108,.0450)],'G.wax',40,60)
    drip=worm_tube(b,bez([(.0198,0,.0388),(.0216,0,.0376),(.0214,0,.0345),(.0196,0,.0325)],5),[.0016+.0010*math.sin(pi*min(1.,q/11))-(.0009*max(0,q-11)/4) for q in range(16)],'G.wax',10)
    drip2=worm_tube(b,bez([(.0198,0,.0388),(.0217,0,.0374),(.0215,0,.0356)],5),[.0014+.0011*math.sin(pi*min(1.,q/9)) for q in range(11)],'G.wax',10)
    b.put(b.join([(pool,Matrix()),(drip,xf((0,0,0),(0,0,math.radians(-64)))),(drip2,xf((0,0,0),(0,0,math.radians(-118))))]),(x,y,ZT),name='G.waxpool')
    fl=b.lathe([(0,0),(.0022,.0012),(.0041,.0048),(.0049,.0092),(.0046,.0145),(.0036,.0205),(.0022,.0270),(.0009,.0325),(0,.0350)],'G.flame',20,80)
    o=camonly(b.put(fl,(x+.0004,y,ZT+cz+.0015),name='G.flame'),glossy=True)
def _interp(P,z):
    Q=sorted((zz,r) for r,zz in P)
    for i in range(len(Q)-1):
        if Q[i][0]<=z<=Q[i+1][0]:t=(z-Q[i][0])/max(1e-9,Q[i+1][0]-Q[i][0]);return Q[i][1]*(1-t)+Q[i+1][1]*t
    return Q[0][1] if z<Q[0][0] else Q[-1][1]
def gearpts(r,T,d):
    o=[]
    for k in range(T):
        for q,h in((-.30,-d),(-.16,0),(.16,0),(.30,-d)):a=2*pi*(k+q)/T;o.append(((r+h)*math.cos(a),(r+h)*math.sin(a)))
    return o,[[(r*.60*math.cos(2*pi*i/18),r*.60*math.sin(2*pi*i/18)) for i in range(18)]]
def decal(b,sh,ang,z0,Rf,off=.00016,m='G.cobalt'):
    """lay a flat 2D shape (x along girth, y up) on a surface of revolution Rf(z)"""
    o,h=sh;me=b.extrude(o,.0001,m,h,z0=0)
    for v in me.vertices:
        x,y,t=v.co;z=z0+y;r=Rf(z)+(off if t>.00005 else -.0002);a=ang+x/Rf(z0);v.co=(r*math.cos(a),r*math.sin(a),z)
    return me
def spoon(b):
    """local +x handle, bowl at the origin, open side up; length .118"""
    rows=[];N=44
    for i in range(N+1):
        s=i/N;x=-.0165+.1345*s
        if x<.0165:
            u=x/.0165;w=.0105*math.sqrt(max(0,1-abs(u)**2.2))*(1-.10*u);d=.0048*(1-u*u)**.8 if abs(u)<1 else 0;zc=.0012*(u*.5)
            w=max(w,.0016 if u>0 else .0002);d*=1
        else:
            q=(x-.0165)/(.118-.0165);w=.0020+.0030*max(0,q-.45)**1.5*2.6;d=0;zc=.0006+.0075*math.sin(pi*.5*min(1,q*1.6))*(1-.25*q)
            if q>.94:w*=math.sqrt(max(.02,1-((q-.94)/.06)**2))
        rows.append((x,w,d,zc))
    M_=12;v=[];f=[]
    for x,w,d,zc in rows:
        for j in range(M_+1):
            t=-1+2*j/M_;v.append((x,w*t,zc-d*(1-t*t)+.0013*max(0,min(1,(x-.0165)/.022))*math.sqrt(max(0,1-t*t))))   # the stem is domed on top
        for j in range(M_+1):
            t=1-2*j/M_;th=.0011*math.sqrt(max(.04,1-t*t)) if d==0 else .0009*math.sqrt(max(.03,1-t*t*.97));v.append((x,w*t*.995,zc-d*(1-t*t)-th))
    n=2*(M_+1)
    for i in range(N):
        for j in range(n):a=i*n+j;c=i*n+(j+1)%n;f.append((a,c,c+n,a+n))
    f+=[list(range(n)),list(range(N*n,(N+1)*n))];return b.raw(v,f,'G.silver',60)
def biscuit(b,x,y,z):
    o=[];R=.0330;N=120
    for i in range(N):a=2*pi*i/N;o.append(((R+.0009*math.cos(24*a))*math.cos(a),(R+.0009*math.cos(24*a))*math.sin(a)))
    holes=[]
    for r,n in((.0245,14),(.0155,8)):
        for k in range(n):
            a=2*pi*(k+.5)/n
            if r<.02 and abs(math.sin(a))<.55:continue
            holes.append([(r*math.cos(a)+.0011*math.cos(2*pi*i/10),r*math.sin(a)+.0011*math.sin(2*pi*i/10)) for i in range(10)])
    bd=b.extrude(o,.0070,'G.biscuit',holes,bevel=.0014,z0=0)
    rim=b.ring(.0305,.0285,.0010,'G.toast',80,.0004);t=txt(b,'TEA',.0135,.0014,'G.toast')
    core=b.cyl(.030,.0052,'G.toast',48,.0005,z0=.0004)
    b.put(b.join([(bd,Matrix()),(core,Matrix()),(rim,xf((0,0,.0071))),(t,xf((0,-.0005,.0072)))]),(x,y,z+.0001),(0,0,math.radians(12)))
# ---------------------------------------------------------------- thermometer
def thermo(b):
    PY=.112;px,py=CX,CY+PY
    # stand: foot, pillar, finial
    foot=b.lathe([(0,0),(.027,0),(.0285,.002),(.0285,.005),(.026,.008),(.018,.0105),(.012,.015),(.009,.022),(.0085,.030),(0,.030)],'brass',48)
    b.put(foot,(px,py,ZT))
    for k in range(3):a=2*pi*k/3+.5;b.put(screw(b,.0030,.0024),(px+.0215*math.cos(a),py+.0215*math.sin(a),ZT+.0083))
    b.put(b.cyl(.0055,.196,'steel',24),(px,py,ZT+.098));b.put(b.lathe([(0,0),(.0075,0),(.0082,.002),(.0075,.004),(.0055,.006),(.0072,.011),(.0078,.015),(.0066,.020),(.003,.0235),(.0016,.027),(0,.028)],'brass',28),(px,py,ZT+.196))
    for z in(.112,.140,.166,.1935):b.put(b.ring(.0082,.0055,.0045,'brass',28,.0008),(px,py,ZT+z))
    # arms
    def arm(L,w,h):
        return b.extrude(_capsule([(0,0),(0,-L)],w,[(0,0,.0105),(0,-PY,.0105)]),h,'brass',[_c(0,0,.0055,18),_c(0,-PY,.0057,20)],bevel=.0007)
    b.put(arm(PY,.0055,.007),(px,py,ZT+.126));b.put(arm(PY+.026,.0055,.007),(px,py,ZT+.180))
    for z in(.126,.180):
        b.put(jewel(b,.0074),(CX,CY,ZT+z))
        for k in range(3):a=2*pi*k/3+pi/2;b.put(screw(b,.0011,.0010),(CX+.0083*math.cos(a),CY+.0083*math.sin(a),ZT+z+(.0064 if z<.15 else .0034)))
        b.put(knurl(b,.0048,.0045),(px,py+.0135,ZT+z),(pi/2,0,0))
        b.put(b.cyl(.0018,.010,'steel',12),(px,py+.0085,ZT+z),(pi/2,0,0))
    # cage hanging from the lower arm into the tea
    zt,zb=ZT+.1225,ZT+.0198
    cg=[(b.lathe([(.0062,0),(.0062,-.003),(.0205,-.0035),(.0212,-.0045),(.0205,-.0060),(.0150,-.0062),(.0062,-.0062)],'brass',48),xf((0,0,zt)))]
    for k in range(3):
        a=2*pi*k/3+pi/2;cg.append((b.cyl(.00095,zt-.004-zb,'brass',10,.0002),xf((.0190*math.cos(a),.0190*math.sin(a),(zt-.004+zb)/2))));cg.append((b.sphere(.0018,'brass',10),xf((.0190*math.cos(a),.0190*math.sin(a),zt-.0075))))
        cg.append((b.cyl(.0009,.0168,'brass',8,.0002),xf((.0108*math.cos(a),.0108*math.sin(a),zb),(0,pi/2,a))))
    cg+=[(b.ring(.0200,.0180,.0020,'brass',40,.0004),xf((0,0,zb))),(b.ring(.0199,.0181,.0012,'brass',40,.0003),xf((0,0,ZT+.0905))),(b.lathe([(0,-.0020),(.0026,-.0020),(.0030,-.0016),(.0030,.0020),(.0017,.0020),(.0017,.0002),(0,.0002)],'brass',20),xf((0,0,zb))),(b.cyl(.0007,.0078,'brass',8,.0001),xf((.0159,0,zb+.0045),(0,pi/2,0))),(b.cyl(.0010,.0066,'brass',10,.0002),xf((.0190,0,zb+.0030)))]
    b.put(b.join(cg),(CX,CY,0))
    # spindle: shaft, coil collar, pinion, bevel
    mod=2*RP/16
    sp=[(b.cyl(.0015,APX-.0060-ZT-.0205,'steel',14,.0003,z0=ZT+.0205),Matrix()),
        (b.ring(.0042,.0014,.0060,'brass',24,.0006),xf((0,0,ZT+.1105))),(b.cyl(.0007,.0130,'brass',8,.0001),xf((.0065,0,ZT+.1105),(0,pi/2,0))),
        (b.gear(mod,16,.0062,'gilt',.0014),xf((0,0,ZRK))),(b.ring(.0042,.0014,.0070,'brass',24,.0006),xf((0,0,ZRK-.0066))),(b.ring(.0044,.0014,.0014,'brass',24,.0003),xf((0,0,ZT+.1312))),
        (b.ring(.0042,.0014,.0016,'brass',24,.0003),xf((0,0,ZT+.1853))),(b.lathe([(.0014,ZT+.192),(.0048,ZT+.192),(.0052,ZT+.194),(.0040,ZT+.197),(.0032,ZT+.204),(.0046,APX-.0150),(.0056,APX-.0128),(.0014,APX-.0128)],'brass',24),Matrix()),
        (b.bevel(.0011,20,20,.0042,'gilt',.0014),xf((0,0,APX)))]
    b.node('G.spindle',b.join(sp))
    # dial arbor: bevel 2, arbor, pointer  (local z = world +y)
    hand=[(-.0016,-.0025),(-.0013,.020),(-.0030,.0245),(-.0030,.0275),(-.0006,.0315),(0,.0395),(.0006,.0315),(.0030,.0275),(.0030,.0245),(.0013,.020),(.0016,-.0025),(.0016,-.0065),(0,-.0072),(-.0016,-.0065)]   # a short tail: a long one would point at HOT when the tea is cold
    hm=b.join([(b.extrude(hand,.0010,'blued',[[(0+.0017*math.cos(2*pi*i/14),.0260+.0017*math.sin(2*pi*i/14)) for i in range(14)]],bevel=.0002),Matrix()),(b.lathe([(0,.0022),(.0020,.0018),(.0034,.0005),(.0034,-.0012),(0,-.0012)],'brass',20),Matrix())])
    ab=[(b.bevel(.0011,20,20,.0042,'gilt',.0014),xf((0,0,0),(0,0,pi/20))),(b.cyl(.0014,.0340,'steel',12,.0003),xf((0,0,-.0262))),(b.ring(.0036,.0014,.0012,'brass',20,.0003),xf((0,0,-.0240))),
        (hm,MB((0,0,-.0418),(1,0,0),(0,-1,0),(0,0,-1)))]   # hand: local y(hand) -> world z(up) = local -y
    b.node('G.arbor',b.join(ab))
    # bracket carrying the arbor bush and dial
    br=b.extrude(_capsule([(0,ZT+.176),(0,APX)],.0070,[(0,APX,.0105)]),.0048,'brass',[_c(0,APX,.0036,18)],bevel=.0007)
    b.put(br,rot=YM((CX,CY-.0288,0)));b.put(b.box(.016,.0120,.0095,'brass',.0012),(CX,CY-.0282,ZT+.180))
    b.put(b.ring(.0036,.00145,.0060,'ruby',18,.0004),rot=YM((CX,CY-.0288,APX)));
    for z in(ZT+.1775,ZT+.1825):b.put(screw(b,.0016,.0014),rot=YM((CX,CY-.0342,z)))
    # dial plate, bezel, enamel, graduations
    D=YM((CX,CY-.0335,APX));pz=.0
    b.put(b.extrude(_c(0,0,.0500,72),.0028,'brass',[_c(0,0,.0030,18)],bevel=.0005,z0=-.0014),rot=D)
    for k in range(3):
        a=2*pi*k/3+pi/2+pi/3;b.put(b.cyl(.0022,.0030,'brass',14,.0004),rot=D@xf((.0075*math.cos(a),.0075*math.sin(a),-.0026)))
    en=b.extrude(_c(0,0,.0462,72),.0012,'enamel',[_c(0,0,.0024,18)],bevel=.0003,z0=.0012);b.put(en,rot=D)
    b.put(b.lathe([(.0460,.0008),(.0462,.0030),(.0470,.0058),(.0485,.0066),(.0508,.0062),(.0518,.0046),(.0520,.0015),(.0512,-.0016),(.0460,-.0016)],'brass',80,50),rot=D)
    an=lambda T:pi/2-math.radians(135)*(T-1)
    tick=[]
    for k in range(41):
        T=k*.05;a=an(T);L=.0062 if k%10==0 else (.0046 if k%5==0 else .0028);w=.00055 if k%10==0 else (.0004 if k%5==0 else .00022);r1=.0432;tick.append((b.box(L,w,.0003,'black',0),xf(((r1-L/2)*math.cos(a),(r1-L/2)*math.sin(a),.00245),(0,0,a))))
    for T,s in((0,'0'),(.5,'.5'),(1,'1'),(1.5,'1.5'),(2,'2')):
        a=an(T);tick.append((txt(b,s,.0060,0,'black'),xf((.0343*math.cos(a),.0343*math.sin(a),.00260))))
    for s,x,y,sz in(('COLD',-.0186,-.0052,.0094),('TEPID',-.0150,.0150,.0068),('HOT',.0186,.0050,.0112)):   # large enough to read across the room
        tick.append((txt(b,s,sz,0,'black'),xf((x,y,.00260))))
    tick.append((txt(b,'TEMPERATURE',.0050,0,'black'),xf((0,-.0225,.00260))));tick.append((txt(b,'OF THE TEA',.0044,0,'black'),xf((0,-.0290,.00260))))
    def seg(T0,T1,m,r0=.0440,r1=.0452):
        n=24;o=[(r1*math.cos(an(T0+(T1-T0)*i/n)),r1*math.sin(an(T0+(T1-T0)*i/n))) for i in range(n+1)]+[(r0*math.cos(an(T1+(T0-T1)*i/n)),r0*math.sin(an(T1+(T0-T1)*i/n))) for i in range(n+1)];return b.extrude(o[::-1],.0003,m)
    tick+=[(seg(0,.3,'s4'),xf((0,0,.00245))),(seg(.3,.85,'s3'),xf((0,0,.00245))),(seg(.85,2,'s0'),xf((0,0,.00245)))]
    b.put(b.join(tick),rot=D)
    # rack + first rod R1 (local origin = pitch line point under the spindle at T=1)
    NT=19;p=pi*mod;x0=-(NT//2+.5)*p;rk=b.rack(mod,NT,.0060,.0080,'brass')
    xr=x0+(NT-.5)*p;xe=XB1-CX;yb=-.0047
    r1=[(rk,xf((x0,0,0))),(b.cyl(.0022,xe+.010-xr+.003,'blued',14,.0003,z0=xr-.003),xf((0,yb,0),(0,pi/2,0))),(b.ring(.0040,.0020,.0080,'brass',20,.0008),xf((xr+.0035,yb,0),(0,pi/2,0)))]
    r1+=fitting(b,(xe,yb,0),'x',(0,-1,0))
    b.node('G.r1',b.join(r1))
    # backing rollers that keep the rack in mesh
    plate=b.extrude(_capsule([(-.014,0),(.014,0)],.0050),.0025,'brass',bevel=.0005)
    b.put(plate,(CX,Y1-.0093,ZRK-.0062));b.put(b.extrude(_capsule([(0,0),(0,Y1-.0093-CY)],.0040,[(0,0,.0105)]),.0030,'brass',[_c(0,0,.0062,24)],bevel=.0005),(CX,CY,ZT+.1310));b.put(b.cyl(.0022,.0215,'brass',14,.0003),(CX,Y1-.0093,ZT+.1415))
    rm=b.lathe([(.0012,-.0026),(.0040,-.0026),(.0044,-.0022),(.0044,.0022),(.0040,.0026),(.0012,.0026)],'steel',24)
    for k,x in enumerate((-.0115,.0115)):
        b.put(b.cyl(.0011,.0100,'steel',10,.0002),(CX+x,Y1-.0093,ZRK-.0010));b.put(b.cyl(.0022,.0008,'blued',12,.0002),(CX+x,Y1-.0093,ZRK+.0036));b.node('G.rb%d'%k,rm)
    # steam
    for k in range(NSTEAM):b.node('G.steam%d'%k,steam(b,k))
NSTEAM=6
def _c(x,y,r,n=24):return [(x+r*math.cos(2*pi*i/n),y+r*math.sin(2*pi*i/n)) for i in range(n)]
def _capsule(ax,w,eyes=()):
    """outline of a bar of half width w along ax[0]->ax[1], widened by round bosses eyes (x,y,r) that lie on the axis"""
    a,c=Vector((*ax[0],0)),Vector((*ax[1],0));d=(c-a);L=d.length;d/=L;nn=Vector((-d.y,d.x,0));E=[((Vector((x,y,0))-a).dot(d),r) for x,y,r in eyes]
    def hw(s):
        h=w if 0<=s<=L else (math.sqrt(max(0,w*w-(s-(0 if s<0 else L))**2)))
        for e,r in E:
            if abs(s-e)<r:h=max(h,math.sqrt(r*r-(s-e)**2))
            elif abs(s-e)<r+w*1.2 and 0<=s<=L:t=(abs(s-e)-r)/(w*1.2);h=max(h,w+(.0)*(1-t))
        return h
    lo=min([-w]+[e-r for e,r in E]);hi=max([L+w]+[e+r for e,r in E]);S=set()
    for e0,r in [(0,w),(L,w)]+E:
        for k in range(13):S.add(round(e0+r*math.cos(pi*k/12),7))
        for k in range(1,6):S.add(round(e0+r*math.cos(pi*k/72),7));S.add(round(e0-r*math.cos(pi*k/72),7))
    S=[s for s in sorted(S) if lo<=s<=hi];up=[];dn=[]
    for s in S:
        h=hw(s)
        if h<1e-6:h=0
        up.append(a+d*s+nn*h);dn.append(a+d*s-nn*h)
    o=[tuple(p)[:2] for p in up]+[tuple(p)[:2] for p in dn[::-1]];q=[]
    for p_ in o:
        if not q or math.dist(p_,q[-1])>1e-5:q.append(p_)
    if math.dist(q[0],q[-1])<1e-5:q.pop()
    return q
def fitting(b,p,ax,pin,m='brass'):
    """rod end: boss ball round the rod at p with a crank pin along pin direction"""
    R=(0,pi/2,0) if ax=='x' else ((pi/2,0,0) if ax=='y' else (0,0,0))
    body=b.lathe([(.0018,-.0070),(.0031,-.0068),(.0036,-.0057),(.0036,.0057),(.0031,.0068),(.0018,.0070)],m,18)
    d=Vector(pin);P=Vector(p)+d*.0052;q=Vector((0,0,1)).rotation_difference(d).to_matrix().to_4x4()
    return [(body,xf(p,R)),(b.cyl(.0014,.0110,'steel',12,.0003),Matrix.Translation(P)@q),(b.lathe([(0,.0004),(.0022,.0004),(.0024,.0008),(.0024,.0014),(.0018,.0018),(0,.0018)],'blued',14),Matrix.Translation(Vector(p)+d*.0082)@q)]
# ---------------------------------------------------------------- the chain of bell cranks
def pedestal(b,h,r=.011,m='brass'):
    """turned floor pedestal of height h with a bolted flange"""
    pf=[(0,0),(.030,0),(.0315,.0015),(.0315,.0055),(.029,.0075),(.018,.010),(.012,.014),(.0095,.020),(.0085,min(.03,h*.4)),(.0078,h*.75),(.0090,h-.010),(.0115,h-.007),(.0115,h-.002),(.0105,h),(0,h)]
    P=[(b.lathe(pf,m,32),Matrix())]
    for k in range(4):a=pi/4+pi/2*k;P.append((screw(b,.0038,.0032),xf((.0235*math.cos(a),.0235*math.sin(a),.0078))))
    return b.join(P)
def linkage(b):
    ZB1=ZRK-RC
    slot=lambda a:(a,RC-.0062,RC+.0070,.00155)
    arm=lambda a,L=RC+.0070:(a,L,.0050,.0042)
    boss=lambda m='brass':b.lathe([(.0026,-.0030),(.0070,-.0030),(.0074,-.0026),(.0074,.0030),(.0058,.0046),(.0026,.0046)],m,24)
    # ---- BC1 on the table rim.  local xy of plates -> world xz, local z -> -y
    cw=lambda L:[(b.cyl(.0024,L,'steel',12,.0003),0)]
    c1=b.join([(crank(b,[arm(90),arm(0),(225,.034,.0046,.0032)],.0030,'brass',.0026,[slot(90),slot(0)]),Matrix()),(boss(),Matrix()),
        (b.sphere(.0090,'brass',18),xf((.040*math.cos(math.radians(225)),.040*math.sin(math.radians(225)),0)))])
    b.node('G.bc1',c1)
    # bracket: cast arm from a rim clamp, in the plane y=Y1+.0105
    bx=lambda x:x-XB1;zz=lambda z:z-ZB1
    rim=TX+.318
    o=bez([(bx(rim-.020),zz(ZT+.010),0),(bx(rim-.012),zz(ZT+.030),0),(bx(rim+.004),zz(ZT+.066),0),(bx(XB1-.018),zz(ZB1+.010),0),(bx(XB1-.012),zz(ZB1+.012),0)],5)
    o2=bez([(bx(XB1-.012),zz(ZB1-.012),0),(bx(XB1-.020),zz(ZB1-.024),0),(bx(rim+.010),zz(ZT+.040),0),(bx(rim+.012),zz(ZT+.022),0),(bx(rim+.016),zz(ZT+.010),0)],5)
    ring=[(.0135*math.cos(q),.0135*math.sin(q)) for q in [math.radians(130-260*k/20) for k in range(21)]]
    poly=[p[:2] for p in o]+[(x,y) for x,y in ring]+[p[:2] for p in o2]
    b.put(b.extrude(poly,.0065,'brass',[_c(0,0,.0026,16)],bevel=.0009),rot=YM((XB1,Y1+.0108,ZB1)))
    # second finger up to the R1 guide
    xg=rim+.004
    b.put(b.extrude(_capsule([(bx(xg),zz(ZT+.058)),(bx(xg),zz(ZRK))],.0042,[(bx(xg),zz(ZRK),.0075)]),.0058,'brass',[_c(bx(xg),zz(ZRK),.0030,16)],bevel=.0007),rot=YM((XB1,Y1+.0108,ZB1)))
    b.put(b.cyl(.0030,.0096,'brass',14,.0004),(xg,Y1+.0084,ZRK),(pi/2,0,0));b.put(b.ring(.0058,.0023,.0120,'bronze',24,.0008),(xg,Y1,ZRK),(0,pi/2,0))
    # clamp: plate on the table, jaw and knurled screw below
    b.put(b.box(.046,.030,.010,'brass',.002),(rim-.001,Y1+.012,ZT+.0075));b.put(b.box(.012,.030,.060,'brass',.002),(TX+.3475,Y1+.012,ZT-.0175));b.put(b.box(.046,.030,.009,'brass',.002),(rim+.011,Y1+.012,ZT-.0475))
    b.put(b.cyl(.0045,.036,'steel',18),(rim-.002,Y1+.012,ZT-.046));b.put(knurl(b,.013,.009),(rim-.002,Y1+.012,ZT-.066));b.put(b.cyl(.009,.004,'bronze',20),(rim-.002,Y1+.012,ZT-.0268))
    for k in(-1,1):b.put(screw(b,.0030,.0026),(rim-.014,Y1+.012+k*.009,ZT+.0125))
    # R2 guide fixed to the clamp jaw
    b.put(b.extrude(_capsule([(0,0),(X2-TX-.350,0)],.0048,[(X2-TX-.350,0,.0085)]),.006,'brass',[_c(X2-TX-.350,0,.0046,18)],bevel=.0007),(TX+.350,Y1,ZT-.040));b.put(b.ring(.0046,.0026,.0120,'bronze',20,.0006),(X2,Y1,ZT-.040));b.put(b.box(.010,.018,.012,'brass',.0015),(TX+.3540,Y1+.004,ZT-.040))
    stud=b.join([(b.cyl(.0025,.0245,'steel',14,.0004),Matrix()),(screw(b,.0052,.0030),xf((0,0,.0122)))])
    b.put(stud,rot=YM((XB1,Y1+.0010,ZB1)))
    # ---- R2 vertical rod
    r2=[(b.cyl(.0024,ZB1-ZB2+.016,'blued',14,.0004),xf((0,0,(ZB1+ZB2)/2)))]+fitting(b,(0,0,ZB1),'z',(0,-1,0))+fitting(b,(0,0,ZB2),'z',(0,-1,0))
    r2+=[(b.lathe([(.0022,-.006),(.0075,-.006),(.0085,-.004),(.0085,.004),(.0075,.006),(.0022,.006)],'s0',22),xf((0,0,.52)))]
    b.node('G.r2',b.join(r2))
    # ---- BC2 at the floor
    c2=b.join([(crank(b,[arm(180),arm(270),(45,.030,.0046,.0032)],.0030,'brass',.0026,[slot(180),slot(270)]),Matrix()),(boss(),Matrix()),(b.sphere(.0085,'brass',18),xf((.036*math.cos(pi/4),.036*math.sin(pi/4),0)))]);b.node('G.bc2',c2)
    post=[(0,0),(.042,0),(.044,.002),(.044,.007),(.040,.010),(.022,.013),(.014,.018),(.011,.028),(.0095,.06),(.0090,.150),(.0110,.154),(.0110,.160),(.0090,.163),(.0082,.290),(.0110,.296),(.0110,.306),(.008,.312),(.004,.316),(0,.317)]
    px,py=XB2+.004,Y1+.040
    b.put(b.lathe(post,'brass',36),(px,py,0))
    for k in range(4):a=pi/4+pi/2*k;b.put(screw(b,.0048,.0038),(px+.032*math.cos(a),py+.032*math.sin(a),.0108))
    # two brackets from the post: pivot of BC2, and guide for R2
    b.put(b.extrude(_capsule([(0,0),(-.004,-.0300)],.0060,[(0,0,.0125),(-.004,-.0300,.0095)]),.009,'brass',[_c(0,0,.0085,20)],bevel=.0009),(px,py,ZB2))
    b.put(b.cyl(.0075,.010,'brass',20),(XB2,Y1+.0092,ZB2),(pi/2,0,0));b.put(stud,rot=YM((XB2,Y1+.0010,ZB2)))
    gx,gy=X2-px,Y1-py
    b.put(b.extrude(_capsule([(0,0),(gx,gy)],.0055,[(0,0,.0125),(gx,gy,.0085)]),.008,'brass',[_c(0,0,.0082,20),_c(gx,gy,.0046,18)],bevel=.0009),(px,py,.300));b.put(b.ring(.0046,.0026,.0130,'bronze',20,.0006),(X2,Y1,.300))
    # ---- R3 along x
    xa,xb=XB2,XB3
    r3=[(b.cyl(.0025,xb-xa+.018,'blued',14,.0004),xf(((xa+xb)/2,0,0),(0,pi/2,0)))]+fitting(b,(xa,0,0),'x',(0,-1,0))+fitting(b,(xb,0,0),'x',(0,0,1))
    r3+=[(b.lathe([(.0022,-.006),(.0075,-.006),(.0085,-.004),(.0085,.004),(.0075,.006),(.0022,.006)],'s0',22),xf((-1.35,0,0),(0,pi/2,0)))]
    b.node('G.r3',b.join(r3))
    # ---- BC3, vertical axis
    c3=b.join([(crank(b,[arm(270),arm(0),(135,.030,.0046,.0032)],.0030,'brass',.0026,[slot(270),slot(0)]),Matrix()),(boss(),Matrix()),(b.sphere(.0085,'brass',18),xf((.036*math.cos(3*pi/4),.036*math.sin(3*pi/4),0)))]);b.node('G.bc3',c3)
    zc=ZR+.0055
    b.put(pedestal(b,zc-.0035),(XB3,YB3,0));b.put(b.join([(b.cyl(.0025,.020,'steel',14,.0004),Matrix()),(screw(b,.0052,.0030),xf((0,0,.0058)))]),(XB3,YB3,zc+.0))
    # ---- R4 along y
    ya,yb=YB3,YB4
    r4=[(b.cyl(.0025,.378-ya+.010,'blued',14,.0004),xf((0,(ya-.010+.378)/2,0),(pi/2,0,0)))]+fitting(b,(0,ya,0),'y',(0,0,1))+fitting(b,(0,yb,0),'y',(0,0,1))
    r4+=[(b.lathe([(.0022,-.006),(.0075,-.006),(.0085,-.004),(.0085,.004),(.0075,.006),(.0022,.006)],'s0',22),xf((0,-1.2,0),(pi/2,0,0)))]
    b.node('G.r4',b.join(r4))
    # ---- BC4: rocker shaft beside D's fulcrum link: lower arm +x on R4, upper arm +y on R5
    sh=[(b.cyl(.0060,ZD+.016-.016,'steel',18,.0008,z0=.016),Matrix()),
        (crank(b,[arm(0)],.0034,'brass',.0058,[slot(0)],rh=.0125),xf((0,0,zc))),(b.ring(.0125,.0058,.010,'brass',24,.001),xf((0,0,zc+.0060))),
        (crank(b,[arm(90),(270,.026,.0048,.0034)],.0034,'brass',.0058,[slot(90)],rh=.0125),xf((0,0,ZD+.0055))),(b.ring(.0125,.0058,.010,'brass',24,.001),xf((0,0,ZD-.0012))),(b.sphere(.0090,'brass',18),xf((0,-.032,ZD+.0055)))]
    b.node('G.bc4',b.join(sh))
    fx,fy=XB4,.348
    b.put(b.lathe([(0,0),(.018,0),(.020,.002),(.020,.010),(.012,.014),(.0105,.018),(.0070,.018),(.0062,.015),(0,.015)],'bronze',28),(XB4,YB4,0))
    b.put(b.lathe([(0,0),(.036,0),(.038,.002),(.038,.007),(.034,.010),(.020,.013),(.0145,.018),(.012,.028),(.0105,.06),(.0098,.340),(.0120,.344),(.0120,.372),(.009,.378),(.004,.383),(0,.384)],'brass',36),(fx,fy,0))
    for k in range(4):a=pi/4+pi/2*k;b.put(screw(b,.0044,.0036),(fx+.028*math.cos(a),fy+.028*math.sin(a),.0108))
    for z in(.185,.315):
        b.put(b.extrude(_capsule([(0,0),(0,YB4-fy)],.0070,[(0,0,.0150),(0,YB4-fy,.0135)]),.012,'brass',[_c(0,0,.0100,20),_c(0,YB4-fy,.0085,20)],bevel=.001),(fx,fy,z));b.put(b.ring(.0085,.0061,.0150,'bronze',24,.0008),(XB4,YB4,z))
    # bush that carries the far end of R4
    b.put(b.extrude(_capsule([(0,0),(X4-fx,0)],.0055,[(0,0,.0145),(X4-fx,0,.0085)]),.010,'brass',[_c(0,0,.0112,20)],bevel=.0009),(fx,fy,ZR));b.put(b.box(.013,.016,.013,'brass',.0015),(X4,fy,ZR));b.put(b.ring(.0052,.0026,.0200,'bronze',20,.0006),(X4,fy,ZR),(pi/2,0,0))
    # comb plate with the two bushes of R5
    xa,xb=-.4400,-.3730;h=.010
    o=[(-.0165,-.0090),(xa-fx-.0085,-.0090),(xa-fx-.0062,YD-fy+.004),(xa-fx-.0062,YD-fy-.0062),(xa-fx+.0062,YD-fy-.0062),(xa-fx+.0062,YD-fy+.004),(xa-fx+.0090,-.0090),(xb-fx-.0090,-.0090),(xb-fx-.0062,YD-fy+.004),(xb-fx-.0062,YD-fy-.0062),(xb-fx+.0062,YD-fy-.0062),(xb-fx+.0062,YD-fy+.004),(xb-fx+.0085,-.0090),(xb-fx+.0085,.0060)]
    o+=[(.0160,.0060)]+[(.0165*math.cos(q),.0165*math.sin(q)) for q in [math.radians(a) for a in range(30,181,15)]]
    b.put(b.extrude(o,h,'brass',[_c(0,0,.0118,20)],bevel=.0009),(fx,fy,ZD))
    for x in(xa,xb):b.put(b.ring(.0046,.0026,.0150,'bronze',20,.0006),(x,YD,ZD),(0,pi/2,0));b.put(screw(b,.0022,.0020),(x,fy-.001,ZD+h/2))
    # ---- R5: slide rod with the eye on D's pin
    eye=b.extrude(_capsule([(-.020,0),(0,0)],.0040,[(0,0,.0085)]),.0056,'brass',[_c(0,0,.00415,20)],bevel=.0006)
    r5=[(b.cyl(.0025,XD-.016-(XB4-.012),'blued',14,.0004),xf(((XB4-.012+XD-.016)/2,YD,ZD),(0,pi/2,0))),(eye,xf((XD,YD,ZD))),(b.ring(.0046,.0022,.0070,'brass',20,.0006),xf((XD-.0190,YD,ZD),(0,pi/2,0)))]+fitting(b,(XB4,YD,ZD),'x',(0,0,1))
    b.node('G.r5',b.join(r5))
    # ---- roller pedestals for the long rods
    r=RR;zc2=ZR-(r+.001)
    rol=b.pulley(r,.010,'brass',.0022,28,.0032)
    h=zc2-.020
    P=[(pedestal(b,h),Matrix())]
    ck=b.extrude(_capsule([(0,h-.004),(0,ZR+.010)],.0055,[(0,zc2,.0075)]),.0024,'brass',[_c(0,zc2,.0022,14)],bevel=.0004)
    for s in(-1,1):P.append((ck,MB((0,s*.0080,0),(1,0,0),(0,0,1),(0,-1,0))))
    P.append((b.box(.012,.0185,.006,'brass',.001),xf((0,0,h+.001))));P.append((b.cyl(.0022,.0240,'steel',12,.0003),xf((0,0,zc2),(pi/2,0,0))));P.append((b.cyl(.0016,.0230,'steel',12,.0003),xf((0,0,ZR+.0085),(pi/2,0,0))))
    for s in(-1,1):P.append((b.cyl(.0032,.0018,'blued',12,.0003),xf((0,s*.0120,zc2),(pi/2,0,0))));P.append((b.sphere(.0026,'brass',10),xf((0,s*.0118,ZR+.0085))))
    pd=b.join(P)
    for i,(k,x,y) in enumerate(ROLL):
        b.put(pd,(x,y,0),(0,0,0 if k=='x' else pi/2));b.node('G.rol%d'%i,rol)
def steam(b,k):
    """a wandering flattened tube of vapour, periodic over LAM in z so that it can scroll upward for ever; density ~ |n.v| (chord), height and temperature fades are in the material"""
    R=random.Random(140+k);LAM=.16;N=2;n=32*N;P=[R.random()*6.28 for _ in range(7)];w0=.0062+.0040*R.random();L=[];M_=12
    sg=1 if k%2 else -1
    for i in range(n+1):
        z=LAM*N*i/n;q=2*pi*z/LAM
        cx=.0075*math.sin(q+P[0])+.0036*math.sin(2*q+P[1]);cy=.0075*math.cos(q+P[2])+.0032*math.cos(2*q+P[3])
        a=P[4]+sg*(q*.5 if False else 0)+1.3*math.sin(q+P[1])+.5*math.sin(2*q+P[5])
        w=w0*(1+.45*math.sin(q+P[2])+.20*math.sin(3*q+P[4]));d=w*(.30+.16*math.sin(2*q+P[6]))
        L.append([(cx+w*math.cos(t)*math.cos(a)-d*math.sin(t)*math.sin(a),cy+w*math.cos(t)*math.sin(a)+d*math.sin(t)*math.cos(a),z) for t in [2*pi*j/M_ for j in range(M_)]])
    v=[p for l in L for p in l];f=[];me=bpy.data.meshes.new('G.steam%d'%k)
    for i in range(n):
        for j in range(M_):a=i*M_+j;c=i*M_+(j+1)%M_;f.append((a,c,c+M_,a+M_))
    me.from_pydata(v,[],f);uv=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth=True
        for q,li in enumerate(p.loop_indices):
            vi=me.loops[li].vertex_index;jj=vi%M_
            if jj==0 and q in(1,2):jj=M_
            uv.data[li].uv=(jj/M_,(vi//M_)/n*N)
    me.materials.append(mat('G.steam'));return me
# ---------------------------------------------------------------- light objects (energies are set by look.py)
def lights(b):
    def add(kind,tag,loc,d,up=(0,0,1),size=None,**k):
        l=bpy.data.lights.new('G.'+tag,kind)
        if size:l.shape='RECTANGLE';l.size,l.size_y=size
        for q,v in k.items():setattr(l,q,v)
        o=bpy.data.objects.new('G.L.'+tag,l);b.col.objects.link(o);o['G']=tag
        if kind=='AREA':l.cycles.use_multiple_importance_sampling=False;o.visible_glossy=False   # fast GI cuts BSDF rays at the AO distance: next-event estimation only
        z=-Vector(d).normalized();x=Vector(up).cross(z).normalized();y=z.cross(x) # light shines along -z
        o.matrix_world=MB(loc,x,y,z);return o
    h=WIN['spring']+WIN['w']/2-WIN['sill'];zc=WIN['sill']+h/2
    # the three windows beside the machine; the two behind the camera's shoulder and the bounce of the far wall are the two big soft fills
    for i,c in enumerate(WY[:3]):add('AREA','win',(XL-WALL-.03,c,zc),(1,0,0),size=(WIN['w'],h))['i']=i
    for i,(p,q,sz) in enumerate((((-7.6,-11.6,3.7),(.8,0,2.2),(7.5,4.8)),((9.4,-10.8,3.7),(1.5,0,2.3),(6.5,4.8)))):
        add('AREA','fill',p,Vector(q)-Vector(p),size=sz)['i']=i
    add('AREA','rim',(.2,3.55,6.15),(0,-.62,-.78),(1,0,0),size=(1.1,13.5))
    for i,x in enumerate(LAMPX):o=add('POINT','lamp',(x,LAMPY,LAMPZ-.17),(0,0,-1),(0,1,0));o.data.shadow_soft_size=.15;o['i']=i
    add('SUN','sun',(-12,-6,8),(.80,.42,-.40))
    o=add('POINT','candle',(CND[0],CND[1],ZT+.133),(0,0,-1),(0,1,0));o.data.shadow_soft_size=.009
# ---------------------------------------------------------------- build
def build(b):
    mats();room(b);tea(b);lights(b)
    if not os.environ.get('NOLOOK'):
        import look;look.look(bpy.context.scene,'day')
