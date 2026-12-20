"""The landscape shots: machines on a meadow by Harlech, row behind row, until they cover Wales.
   blender -b base2.blend -P ex/field/field.py -- still --at F1@525,F1@537 --out DIR     |  -- run --shots F1 --fr DIR     |  options --res --spp --thr --cpu --near 2600 --blend FILE
x = north (a row runs north), y = west, z = up; metres; the first machine stands at the origin and faces east. Machines: every 14 m in a row of 96, then a 30 m avenue; rows every 6 m, after 40 rows a 30 m avenue."""
import bpy,sys,os,json,math,argparse,time,hashlib,random
import numpy as np
from mathutils import Vector,Matrix,Quaternion
H=os.path.dirname(os.path.abspath(__file__));X=os.path.dirname(H);sys.path[:0]=[X,X+'/am',H]
for p in(os.environ.get('EX_BPKGS'),r'D:\cth\bpkgs'):
    if p and os.path.isdir(p):sys.path.append(p)
A=argparse.ArgumentParser();A.add_argument('mode');A.add_argument('--at',default='');A.add_argument('--shots',default='F1,F2,F3');A.add_argument('--out',default='.');A.add_argument('--fr',default='');A.add_argument('--res',default='1920x1080');A.add_argument('--spp',type=int,default=64);A.add_argument('--thr',type=float,default=.02);A.add_argument('--cpu',action='store_true');A.add_argument('--blend',default='');A.add_argument('--near',type=float,default=2600.);A.add_argument('--geo',default=H+'/wales.npz');A.add_argument('--q',type=int,default=97);A.add_argument('--step',type=int,default=1);A.add_argument('--mb',type=int,default=1);A.add_argument('--n',type=int,default=4);A.add_argument('--save',default='');A.add_argument('--crop',default='')
a=A.parse_args(sys.argv[sys.argv.index('--')+1:])
if a.blend:bpy.ops.wm.open_mainfile(filepath=a.blend)
import lib,nlook as NL
from path import SHOTS,cam_at,world_at,PX,PY,NB,NW,AV,P0,a1,TR                                                                       # what happens when
t00=time.time();say=lambda *q:print(*q,flush=True);sc=bpy.context.scene;pi=math.pi;BX,BY=NB*PX+AV,NW*PY+AV
LAMP=(1.,.70,.40);LZ,LY=5.32,-1.9                                              # colour of the lamps; where they hang in front of a machine
# ================================================================================================ formulas in shaders
class S:
    def __init__(s,nt,o):s.nt,s.o=nt,o
    def m(s,op,*q):
        n=s.nt.nodes.new('ShaderNodeMath');n.operation=op
        for i,v in enumerate(q):
            if isinstance(v,S):s.nt.links.new(v.o,n.inputs[i])
            else:n.inputs[i].default_value=float(v)
        return S(s.nt,n.outputs[0])
    def __add__(s,b):return s.m('ADD',s,b)
    __radd__=__add__
    def __sub__(s,b):return s.m('SUBTRACT',s,b)
    def __rsub__(s,b):return s.m('SUBTRACT',b,s)
    def __mul__(s,b):return s.m('MULTIPLY',s,b)
    __rmul__=__mul__
    def __truediv__(s,b):return s.m('DIVIDE',s,b)
    def __rtruediv__(s,b):return s.m('DIVIDE',b,s)
    def __pow__(s,b):return s.m('POWER',s,b)
    def __neg__(s):return s.m('MULTIPLY',s,-1.)
    def __lt__(s,b):return s.m('LESS_THAN',s,b)
    def __gt__(s,b):return s.m('GREATER_THAN',s,b)
def fn(op):return lambda *q:next(k for k in q if isinstance(k,S)).m(op,*q)
floor,cos,exp,sqrt,absv,maxi,mini,fmod=[fn(k) for k in('FLOOR','COSINE','EXPONENT','SQRT','ABSOLUTE','MAXIMUM','MINIMUM','FLOORED_MODULO')]
def smooth(x,p,q,u=0.,v=1.):
    n=x.nt.nodes.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';x.nt.links.new(x.o,n.inputs[0])
    for i,k in enumerate((p,q,u,v)):
        if isinstance(k,S):x.nt.links.new(k.o,n.inputs[i+1])
        else:n.inputs[i+1].default_value=float(k)
    return S(x.nt,n.outputs[0])
def nd(nt,t,**k):
    n=nt.nodes.new('ShaderNode'+t)
    for q,v in k.items():setattr(n,q,v)
    return n
def xyz(nt,sock):n=nd(nt,'SeparateXYZ');nt.links.new(sock,n.inputs[0]);return [S(nt,o) for o in n.outputs]
def noise(nt,vec,scale,detail=4.,rough=.55,w=None):
    n=nd(nt,'TexNoise');nt.links.new(vec,n.inputs['Vector']);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough;return S(nt,n.outputs[0])
def attr(nt,name):n=nd(nt,'Attribute',attribute_type='GEOMETRY',attribute_name=name);return S(nt,n.outputs['Fac'])
def newmat(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes.clear();return m,m.node_tree
# ---- numbers that change from picture to picture, one place for all materials
VG=bpy.data.node_groups.new('F.val','ShaderNodeTree');go=VG.nodes.new('NodeGroupOutput');VAL={}
for k in('ron','pf','pa','dim','camz','wx','wy','wt','wa','fogd','sea','avg','bw','ba','edge','warm','mx','my','mz','bands','town','glow'):
    VG.interface.new_socket(k,in_out='OUTPUT',socket_type='NodeSocketFloat');n=VG.nodes.new('ShaderNodeValue');n.label=k;VG.links.new(n.outputs[0],go.inputs[k]);VAL[k]=n
def vals(nt):n=nd(nt,'Group');n.node_tree=VG;return {k:S(nt,n.outputs[k]) for k in VAL}
SPREAD=.95                                                                    # the lamps go on outwards from P0, each machine at a moment of its own: some when the front is still far off, some when it has long gone by
def on_state(nt,v,x,y,near=None):
    """how bright the lamps of the machine at x, y (its own place, not a point beside it) burn: 0 = still dark.  near: 1 where single machines can be told apart, 0 where only the share of the burning ones counts"""
    d=sqrt((x-P0[0])*(x-P0[0])+(y-P0[1])*(y-P0[1]));bx,i_,by,j_,_=cells(nt,x,y);own=v['ron']*(1.+SPREAD*smooth(d,35.,140.)*(white(nt,bx*97.+i_+.37,by*41.+j_+.61)-.5))-d
    lit=smooth(own,0.,v['edge']);q=(own-v['edge'])/(v['edge']*1.6);lit=lit*(1.+.9*exp(-(q*q)))                                       # and flares up a little as it does
    if near is not None:lit=lit*near+smooth(v['ron']*(1.+SPREAD*.5)-d,0.,v['ron']*SPREAD)*(1.-near)
    row=(absv(y)<1.)*(x>-1.)*(x<NB*PX-1.);i=x/PX;pulse=exp(-((i-v['pf'])*(i-v['pf']))/5.)*v['pa'];first=row*(v['dim']+pulse)
    w=.5+.5*cos(((x*v['wx']+y*v['wy'])-v['wt'])*2*pi);wave=1.+v['wa']*(maxi(w,0.)**7.-.13)
    return maxi(lit*wave,first)
def fog(nt,v):
    "share of the haze between the eye and the point: thinner with height"
    g=nd(nt,'NewGeometry');z=xyz(nt,g.outputs['Position'])[2];d=S(nt,nd(nt,'CameraData').outputs['View Distance']);h=420.;dz=z-v['camz'];q=absv(dz)
    e=exp(-(mini(maxi(z,-5.),v['camz']))/h)*((1.-exp(-q/h))/maxi(q/h,.001));f=1.-exp(-(d*v['fogd']*e));lp=S(nt,nd(nt,'LightPath').outputs['Is Camera Ray']);return f*lp
def line(y,z,ny,nz,ly,lz=LZ):
    "light from an endless row of lamps at ly, lz that shines down (shares of P / 24)"
    dy=ly-y;dz=lz-z;d=maxi(sqrt(dy*dy+dz*dz),.25);return maxi((ny*dy+nz*dz)/d,0.)*maxi(dz/d*.94+.06,.04)/d
WATT=230.;REALR=30.;REALN=22                                                 # machines within that distance of P0, and that many of the first row, have real lamps
def isreal(x,y):return (1.-(sqrt((x-P0[0])*(x-P0[0])+(y-P0[1])*(y-P0[1]))<REALR))*(1.-(absv(y)<1.)*(x>-1.)*(x<(REALN-.5)*PX))     # 0 where the lamps are real
# group for the machines: virtual lamplight
def group_machine():
    G=bpy.data.node_groups.new('F.mach','ShaderNodeTree');o=G.nodes.new('NodeGroupOutput')
    for k in('E','fog','on'):G.interface.new_socket(k,in_out='OUTPUT',socket_type='NodeSocketFloat')
    v=vals(G);oi=nd(G,'ObjectInfo');L=xyz(G,oi.outputs['Location']);g=nd(G,'NewGeometry');p=xyz(G,g.outputs['Position']);n=xyz(G,g.outputs['Normal']);x,y,z=p[0]-L[0],p[1]-L[1],p[2]-L[2]
    on=on_state(G,v,L[0],L[1]);real=isreal(L[0],L[1])
    e=line(y,z,n[1],n[2],LY)*smooth(y,-.35,.45,1.,.25)+line(y,z,n[1],n[2],PY+LY)*smooth(y,-.6,.3,.12,.8)
    for k,s in(('E',e*on*real*(WATT/24./pi)),('fog',fog(G,v)),('on',on)):G.links.new(s.o,o.inputs[k])
    return G
FOGC=(.0095,.0135,.0245);FOGW=(.060,.040,.024)
def hazecol(nt,v):
    m=nd(nt,'Mix',data_type='RGBA');nt.links.new(v['warm'].o,m.inputs[0]);m.inputs[6].default_value=(*FOGC,1);m.inputs[7].default_value=(*FOGW,1);return m.outputs[2]
def fogmix(nt,shader,f,v=None):
    v=v or vals(nt);m=nd(nt,'MixShader');nt.links.new(f.o,m.inputs[0]);nt.links.new(shader,m.inputs[1]);e=nd(nt,'Emission');nt.links.new(hazecol(nt,v),e.inputs[0]);nt.links.new(e.outputs[0],m.inputs[2]);o=nd(nt,'OutputMaterial');nt.links.new(m.outputs[0],o.inputs[0])
FAR0,FAR1=700.,2300.                                                            # between these distances single machines go over into an even glow
DEEP,PALE=(1.,.45,.045),(1.,.54,.12)                                            # its colour where it is weak and where it is strong
NEARC,NEARD=(1.22,.735,.30),(450.,20000.)                                          # close by it has the colour of machines that can still be told apart; from where to where it turns golden
def golden(v,d):return maxi(smooth(d.m('LOGARITHM',d,10.),*(math.log10(q) for q in NEARD)),smooth(v['camz'],50.,260.))      # and from high up all of it is golden
GL=dict(A=.034,B=.0042,D=.03,r1=.42,r3=.80,gl=.55,dot=5.5)                      # level seen from above, more at a flat angle; the darkest machine, the darkest block; share of the glitter, its spacing in dots of the picture
def cells(nt,x,y):
    "which machine stands at x, y: block, place in the row, row"
    bx=floor((x+PX/2)/BX);xb=(x+PX/2)-bx*BX;i=floor(xb/PX);by=floor((y+PY/2)/BY);yb=(y+PY/2)-by*BY;j=floor(yb/PY);return bx,i,by,j,yb
def white(nt,x,y):n=nd(nt,'TexWhiteNoise',noise_dimensions='2D');c=nd(nt,'CombineXYZ');nt.links.new(x.o,c.inputs[0]);nt.links.new(y.o,c.inputs[1]);nt.links.new(c.outputs[0],n.inputs['Vector']);return S(nt,n.outputs['Value'])
def group_far(G=None):
    """the glow of all machines round a point, as the eye sees it from far away: stronger at a flat angle, and no two machines alike.
    As long as a machine is larger than a dot of the picture each has its own brightness; further away points of light that stay fixed on the ground, always about as far apart in the picture."""
    if G is None:
        G=bpy.data.node_groups.new('F.far','ShaderNodeTree');G.interface.new_socket('P',in_out='INPUT',socket_type='NodeSocketVector')
        G.interface.new_socket('C',in_out='OUTPUT',socket_type='NodeSocketColor');G.interface.new_socket('k',in_out='OUTPUT',socket_type='NodeSocketFloat')
    G.nodes.clear();o=G.nodes.new('NodeGroupOutput');i_=G.nodes.new('NodeGroupInput')
    v=vals(G);P_=i_.outputs[0];d=S(G,nd(G,'CameraData').outputs['View Distance']);x,y,z=xyz(G,P_);sn=mini(maxi((v['camz']-z)/maxi(d,1.),.004),1.);bx,i,by,j,yb=cells(G,x,y);pix=d*(36/24./1920)
    g=.45+1.10*noise(G,P_,1/9000.,4.,.6)
    for ax,ay,u,q,e in((PX,PY,white(G,bx*97.+i,by*41.+j),GL['r1'],6.),(BX,BY,white(G,bx+.71,by),GL['r3'],2.)):
        r_=maxi(pix/ax,pix/(sn*ay));w=smooth(r_,.8,2.6,1.,0.);g=g*(1.+w*((q+(1-q)*(e+1)*(u**e))-1.))
        if ax==PX:tiny=smooth(r_,.4,1.8)
    l=pix*GL['dot']/sqrt(maxi(sn,.15));l=l.m('LOGARITHM',l,2.);k0=floor(l);f=l-k0;G2=None
    for k,wt in((k0,1.-f),(k0+1.,f)):
        vo=nd(G,'TexVoronoi',feature='F1',voronoi_dimensions='2D');G.links.new(P_,vo.inputs['Vector']);G.links.new(k.m('POWER',2.,-k).o,vo.inputs['Scale']);u=xyz(G,vo.outputs['Color'])[0];q=smooth(S(G,vo.outputs['Distance']),.12,.40,1.,0.)*(u**3.)*(4/.23)*wt;G2=q if G2 is None else G2+q
    g=g*(1.+tiny*smooth(sn,.05,.20)*GL['gl']*(G2-1.))
    steep=GL['A']+GL['B']*((sn+GL['D'])**(-1.));g=g*steep*v['avg'];m=nd(G,'Mix',data_type='RGBA');G.links.new(smooth(g/GL['A'],.5,4.).o,m.inputs[0]);m.inputs[6].default_value=(*DEEP,1);m.inputs[7].default_value=(*PALE,1);m2=nd(G,'Mix',data_type='RGBA');G.links.new(golden(v,d).o,m2.inputs[0]);m2.inputs[6].default_value=(*NEARC,1);G.links.new(m.outputs[2],m2.inputs[7]);m=m2      # close by like the machines that can still be told apart, further away more and more golden
    c=nd(G,'VectorMath',operation='SCALE');G.links.new(m.outputs[2],c.inputs[0]);G.links.new(g.o,c.inputs['Scale']);G.links.new(c.outputs[0],o.inputs['C']);G.links.new(smooth(d,FAR0,FAR1).o,o.inputs['k']);return G
GF=group_far();GM=group_machine()
def m_machine(name):
    c,me,ro=lib.PAL.get(name,((.4,.4,.4),0,.5));m,nt=newmat('F.'+name);b=nd(nt,'BsdfPrincipled');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=me;b.inputs['Roughness'].default_value=max(.3,ro)
    g=nd(nt,'Group');g.node_tree=GM;v=vals(nt);k=.62 if me else 1.;e=nd(nt,'Emission');e.inputs[0].default_value=(*(a_*b_*k for a_,b_ in zip(c,LAMP)),1);nt.links.new(g.outputs['E'],e.inputs[1]);s=nd(nt,'AddShader');nt.links.new(b.outputs[0],s.inputs[0]);nt.links.new(e.outputs[0],s.inputs[1])
    gf=nd(nt,'Group');gf.node_tree=GF;oi=nd(nt,'ObjectInfo');nt.links.new(oi.outputs['Location'],gf.inputs[0]);ef=nd(nt,'Emission');nt.links.new(gf.outputs['C'],ef.inputs[0]);nt.links.new(g.outputs['on'],ef.inputs[1]);mf=nd(nt,'MixShader');nt.links.new(gf.outputs['k'],mf.inputs[0]);nt.links.new(s.outputs[0],mf.inputs[1]);nt.links.new(ef.outputs[0],mf.inputs[2])
    fogmix(nt,mf.outputs[0],S(nt,g.outputs['fog']),v);m.cycles.emission_sampling='NONE';return m
# ================================================================================================ the machine as one mesh, coarser and coarser
MATS={};MLIST=[]
def matid(n):
    if n not in MATS:MATS[n]=len(MLIST);MLIST.append(m_machine(n))
    return MATS[n]
def tris(want):
    "for every (mesh, ratio): corner points, triangles, material and smoothness, with that share of its triangles. All in one go, in a scene of their own"
    s2=bpy.data.scenes.new('tmp');O={}
    for name,ratio in want:
        me=bpy.data.meshes[name];o=bpy.data.objects.new('tmp',me);s2.collection.objects.link(o);n=len(me.polygons);O[name,ratio]=o
        if ratio<1 and n>40:d=o.modifiers.new('d','DECIMATE');d.ratio=max(ratio,24/n)
    out={}
    with bpy.context.temp_override(scene=s2,view_layer=s2.view_layers[0]):dg=bpy.context.evaluated_depsgraph_get();dg.update()
    for k,o in O.items():
        e=o.evaluated_get(dg);q=e.to_mesh();q.calc_loop_triangles();v=np.empty(len(q.vertices)*3,np.float32);q.vertices.foreach_get('co',v);t=np.empty(len(q.loop_triangles)*3,np.int32);q.loop_triangles.foreach_get('vertices',t);mi=np.empty(len(q.loop_triangles),np.int32);q.loop_triangles.foreach_get('material_index',mi);sm=np.empty(len(q.loop_triangles),bool);q.loop_triangles.foreach_get('use_smooth',sm)
        out[k]=(v.reshape(-1,3),t.reshape(-1,3),mi,sm);e.to_mesh_clear()
    for o in O.values():bpy.data.objects.remove(o)
    bpy.data.scenes.remove(s2);return out
def tube(P_,r,k=3):
    P_=np.asarray(P_,np.float64);n=len(P_);d=np.gradient(P_,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9);u=np.cross(d,np.where(np.abs(d[:,2:3])<.9,[[0,0,1.]],[[1.,0,0]]));u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-9);w=np.cross(d,u)
    v=np.concatenate([P_+r*(math.cos(2*pi*i/k)*u+math.sin(2*pi*i/k)*w) for i in range(k)]);t=[]
    for i in range(k):
        a_=np.arange(n-1)+i*n;b_=np.arange(n-1)+((i+1)%k)*n;t+=[np.stack([a_,b_,b_+1],1),np.stack([a_,b_+1,a_+1],1)]
    return v.astype(np.float32),np.concatenate(t).astype(np.int32)
def lamps_mesh(k):
    "the lamps in front of a machine: two posts, a cable, ten glass globes; far away only a strip that shines"
    V,T,M,Sm=[],[],[],[]
    def add(v,t,m,s=True):V.append(np.asarray(v,np.float32));T.append(np.asarray(t,np.int32));M.append(m);Sm.append(s)
    if k<2:
        sag=lambda x:LZ+.36-.42*(1-(x/7.)**2);cab=[(-7+14*i/56,LY,sag(-7+14*i/56)) for i in range(57)]
        for x in(-7.,):add(*tube([(x,LY,-.3),(x,LY,2.5),(x,LY,LZ+.42)],.030,8),matid('green'))
        add(*tube(cab,.006,4),matid('black'))
        for i in range(10):
            x=-6.3+1.4*i;zc=sag(x);c=np.array([x,LY,zc-.155]);n,mm=(12,8) if k==0 else (8,5);v=[c+.062*np.array([math.sin(pi*b/mm)*math.cos(2*pi*a_/n),math.sin(pi*b/mm)*math.sin(2*pi*a_/n),math.cos(pi*b/mm)]) for b in range(mm+1) for a_ in range(n)];t=[]
            for b in range(mm):
                for a_ in range(n):p=b*n+a_;q=b*n+(a_+1)%n;t+=[(p,p+n,q),(q,p+n,q+n)]
            add(v,t,bulbid);add(*tube([(x,LY,zc-.10),(x,LY,zc-.01)],.022,6),matid('brass'))
    else:h=.18;add([(-6.9,LY-h,LZ),(6.9,LY-h,LZ),(6.9,LY+h,LZ),(-6.9,LY+h,LZ),(-6.9,LY,LZ-h),(6.9,LY,LZ-h),(6.9,LY,LZ+h),(-6.9,LY,LZ+h)],[(0,1,2),(0,2,3),(4,5,6),(4,6,7)],stripid,False)      # wider than the lamps, and so much darker
    # a slab of slate under the machine
    x0,x1,y0,y1,z=-6.75,6.95,-1.25,.95,.05;add([(x0,y0,-.4),(x1,y0,-.4),(x1,y1,-.4),(x0,y1,-.4),(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(4,5,6),(4,6,7),(0,1,5),(0,5,4),(2,3,7),(2,7,6),(1,2,6),(1,6,5),(3,0,4),(3,4,7)],slateid,False)
    return V,T,M,Sm
def machine_mesh(name,ratio,least,cords,k,cache):
    "all parts of the machine as they stand now, as one mesh"
    V,T,M,Sm=[],[],[],[];n=0;drop=0;big=lambda o:max((max(q[i] for q in o.bound_box)-min(q[i] for q in o.bound_box)) for i in range(3));use=[o for o in PARTS if big(o)>=least];drop=len(PARTS)-len(use)
    for k_,q in tris(sorted({(o.data.name,ratio) for o in use}-set(cache))).items():cache[k_]=q+([matid(m.name.split('.')[0]) if m else 0 for m in bpy.data.meshes[k_[0]].materials] or [0],)
    for o in use:
        me=o.data;key=(me.name,ratio)
        v,t,mi,s,ml=cache[key];W=np.array(o.matrix_world,np.float32);V.append(v@W[:3,:3].T+W[:3,3]);T.append(t+n);n+=len(v);M.append(np.array(ml,np.int32)[np.minimum(mi,len(ml)-1)]);Sm.append(s)
    if cords:
        for c in[c for c in bpy.data.curves if c.name.startswith('cord.') and c.name[5:7]!='G.']:
            for sp in c.splines:
                P_=np.empty(len(sp.points)*4,np.float32);sp.points.foreach_get('co',P_);P_=P_.reshape(-1,4)[:,:3];P_=P_[::max(1,len(P_)//60)] if len(P_)>60 else P_
                v,t=tube(P_,max(c.bevel_depth,.0016)*cords,3);V.append(v);T.append(t+n);n+=len(v);M.append(np.full(len(t),matid(c.materials[0].name.split('.')[0]) if c.materials else 0));Sm.append(np.ones(len(t),bool))
    for v,t,m,s in zip(*lamps_mesh(k)):V.append(v);T.append(t+n);n+=len(v);M.append(np.full(len(t),m));Sm.append(np.full(len(t),s))
    me=mesh(name,np.concatenate(V),np.concatenate(T),np.concatenate(M),np.concatenate(Sm))
    for m in MLIST:me.materials.append(m)
    say(name,round(len(me.polygons)/1e3),'thousand triangles; left out',drop);return me
def mesh(name,v,t,mi=None,s=None):
    me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel());k=t.shape[1];me.loops.add(t.size);me.loops.foreach_set('vertex_index',t.astype(np.int32).ravel());me.polygons.add(len(t));me.polygons.foreach_set('loop_start',np.arange(0,t.size,k,dtype=np.int32))
    try:me.polygons.foreach_set('loop_total',np.full(len(t),k,np.int32))
    except Exception:pass
    if mi is not None:me.polygons.foreach_set('material_index',mi.astype(np.int32))
    if s is not None:me.polygons.foreach_set('use_smooth',np.asarray(s,bool))
    me.update(calc_edges=True);me.validate();return me
def m_glow(name,strength,far,colour=LAMP):
    "globes and strips; far = 1: they fade into the ground's even glow with the distance"
    m,nt=newmat(name);g=nd(nt,'Group');g.node_tree=GM;e=nd(nt,'Emission');e.inputs[0].default_value=(*colour,1);v=vals(nt);d=S(nt,nd(nt,'CameraData').outputs['View Distance']);on=S(nt,g.outputs['on'])
    st=smooth((v['camz']-LZ)/maxi(d,1.),.08,.32)                                 # looking down on the rows they no longer stand one behind the other
    up=1.+1.3*smooth(v['camz'],80.,600.)                                        # and from higher up the lamps are nearly all there is to see
    if far:
        nt.links.new((on*strength*(1.+2.65*st)*up).o,e.inputs[1]);mc=nd(nt,'Mix',data_type='RGBA');nt.links.new(golden(v,d).o,mc.inputs[0]);mc.inputs[6].default_value=(*NEARC,1);mc.inputs[7].default_value=(*colour,1);nt.links.new(mc.outputs[2],e.inputs[0])
    else:                                                                       # single lamps are white-hot near by; from far away, row behind row, they must not add up to white
        q=smooth(d,110.,430.);nt.links.new((on*strength*(1.-.74*q*(1.-st))*up).o,e.inputs[1]);mc=nd(nt,'Mix',data_type='RGBA');nt.links.new(q.o,mc.inputs[0]);mc.inputs[6].default_value=(*colour,1);mc.inputs[7].default_value=(1.,.50,.09,1);nt.links.new(mc.outputs[2],e.inputs[0])
    sh=e.outputs[0]
    if far:gf=nd(nt,'Group');gf.node_tree=GF;oi=nd(nt,'ObjectInfo');nt.links.new(oi.outputs['Location'],gf.inputs[0]);ef=nd(nt,'Emission');nt.links.new(gf.outputs['C'],ef.inputs[0]);nt.links.new(on.o,ef.inputs[1]);mf=nd(nt,'MixShader');nt.links.new(gf.outputs['k'],mf.inputs[0]);nt.links.new(e.outputs[0],mf.inputs[1]);nt.links.new(ef.outputs[0],mf.inputs[2]);sh=mf.outputs[0]
    fogmix(nt,sh,S(nt,g.outputs['fog']),v);m.cycles.emission_sampling='NONE';return m
bulbid=len(MLIST);MLIST.append(m_glow('F.bulb',26.,0,(1.,.64,.30)));stripid=len(MLIST);MLIST.append(m_glow('F.strip',.17,1,(1.,.50,.09)));slateid=len(MLIST);lib.PAL['slate']=((.060,.066,.078),0,.55);MLIST.append(m_machine('slate'))
# ================================================================================================ build
ROOM=[o for o in bpy.data.objects if o.type in('MESH','CURVE','LIGHT') and not o.name[:2] in('A.','B.','C.','D.','E.','F.')]
PARTS=[o for o in bpy.data.objects if o.type=='MESH' and o.name[:2] in('A.','B.','C.','D.','E.','F.') and not o.hide_render]
import subprocess
def ask(q):
    p=subprocess.run([os.environ.get('EX_NODE','node'),X+'/kin.mjs'],input=json.dumps(dict(q=q))+'\n',capture_output=True,text=True);return json.loads(p.stdout.splitlines()[0])['f']
import scene as SC
def pose(mt,s='main'):
    f=ask([dict(s=s,mt=mt,ft=0.)])[0];SC.apply(dict(nodes=f['nodes'],cords=f['cords']));bpy.context.view_layer.update()
def build():
    col=bpy.data.collections.new('LODS');cache={};L=[]
    for i,(name,ratio,least,cords,k,mt) in enumerate((('L0',.42,.016,1.0,0,5*24+8.3),('L1',.42,.016,1.0,0,9*24+14.4),('L2',.10,.055,1.6,1,11*24+16.8),('L3',.030,.16,0,2,5*24+8.3))):
        pose(mt);me=machine_mesh(name,ratio,least,cords,k,cache);o=bpy.data.objects.new(name,me);col.objects.link(o);L.append(o)
    # the first machine keeps its own parts
    pose(11*24+16.8)
    for o in ROOM:o.hide_render=True;o.hide_viewport=True
    # ---- places of all other machines
    D=np.load(a.geo);r0,r1=float(D['r0']),float(D['r1']);NR_,NA_=D['h'].shape;R=float(D['R']);hh=D['h'].astype(np.float32)/10
    def height(x,y):
        E,N=-y,x;r=np.maximum(np.hypot(E,N),r0);i=np.log(r/r0)/math.log(r1/r0)*(NR_-1);j=(np.arctan2(E,N)%(2*pi))/(2*pi)*NA_;i0=np.minimum(i.astype(int),NR_-2);j0=j.astype(int)%NA_;u,v=i-i0,j-np.floor(j);j1=(j0+1)%NA_;f=lambda A:(A[i0,j0]*(1-v)+A[i0,j1]*v)*(1-u)+(A[i0+1,j0]*(1-v)+A[i0+1,j1]*v)*u
        return f(hh)-r*r/(2*R),f(D['land'].astype(np.float32)/255),f(D['wales'].astype(np.float32)/255)
    n=int(a.near/PX)+NB;m_=int(a.near/PY)+NW;I,J=np.meshgrid(np.arange(-n,n+1),np.arange(-m_,m_+1),indexing='ij');xs=I*PX+np.floor(I/NB)*AV;ys=J*PY+np.floor(J/NW)*AV;d=np.hypot(xs-P0[0],ys-P0[1]);q=(d<a.near)&~((I==0)&(J==0));xs,ys,d,I,J=xs[q],ys[q],d[q],I[q],J[q];z,land,wal=height(xs,ys);q=(land>.6)&(wal>.5);xs,ys,d,z,I,J=xs[q],ys[q],d[q],z[q],I[q],J[q]
    # distance to the nearest place a camera comes by low
    lod=np.where(d<60,((I*7+J*13)%2),np.where(d<420,2,3));row=(J==0)&(I>0)&(I<NB);lod=np.where(row&(I<26),(I%2),lod);lod=np.where(row&(I>=26)&(I<NB),np.where(d<700,2,lod),lod)
    me=bpy.data.meshes.new('places');me.vertices.add(len(xs));me.vertices.foreach_set('co',np.stack([xs,ys,z],1).astype(np.float32).ravel());at=me.attributes.new('lod','INT','POINT');at.data.foreach_set('value',lod.astype(np.int32));me.update();o=bpy.data.objects.new('places',me);sc.collection.objects.link(o)
    gn=bpy.data.node_groups.new('inst','GeometryNodeTree');gn.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=gn.nodes;i=N.new('NodeGroupInput');u=N.new('NodeGroupOutput');ip=N.new('GeometryNodeInstanceOnPoints');ci=N.new('GeometryNodeCollectionInfo');ci.inputs['Collection'].default_value=col;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True;na=N.new('GeometryNodeInputNamedAttribute');na.data_type='INT';na.inputs['Name'].default_value='lod'
    gn.links.new(i.outputs[0],ip.inputs['Points']);gn.links.new(ci.outputs[0],ip.inputs['Instance']);ip.inputs['Pick Instance'].default_value=True;gn.links.new(na.outputs['Attribute'],ip.inputs['Instance Index']);gn.links.new(ip.outputs[0],u.inputs[0]);o.modifiers.new('g','NODES').node_group=gn;say('machines standing there',len(xs),{int(k):int((lod==k).sum()) for k in np.unique(lod)})
    # ---- real lamps for the machines near the beginning
    RL=[];k=[(0.,0.)]+[(float(x),float(y)) for x,y,q,i_,j_ in zip(xs,ys,d,I,J) if q<REALR or (j_==0 and 0<i_<REALN)]
    for x,y in k:
        o=NL.lamp(f'R{len(RL)}','AREA',(x,y+LY,LZ-.08),(x,y+LY+.33,LZ-1.),WATT,LAMP,shape='RECTANGLE',size=12.8,size_y=.10);o.visible_camera=False;RL.append((o,x,y))
    say('real lamps',len(RL))
    # the globes in front of the first machine
    V,T,M,Sm=[],[],[],[];n=0
    for v,t,m,s in zip(*lamps_mesh(0)):V.append(v);T.append(t+n);n+=len(v);M.append(np.full(len(t),m));Sm.append(np.full(len(t),s))
    me=mesh('lamps0',np.concatenate(V),np.concatenate(T),np.concatenate(M),np.concatenate(Sm));[me.materials.append(m) for m in MLIST];sc.collection.objects.link(bpy.data.objects.new('lamps0',me))
    ground(D,hh,r0,r1,NR_,NA_,R);grass();return RL,sky()
def ground(D,hh,r0,r1,NR_,NA_,R):
    r=np.geomspace(r0,r1,NR_);th=np.arange(NA_)/NA_*2*pi;c=r/R;x=(np.sin(c)*R)[:,None]*np.cos(th)[None];y=-(np.sin(c)*R)[:,None]*np.sin(th)[None];z=(np.cos(c)-1)[:,None]*R+hh;v=np.stack([x,y,z],-1).reshape(-1,3);i=np.arange(NR_-1)[:,None]*NA_;j=np.arange(NA_)[None];j1=(j+1)%NA_;q=np.stack([i+j,i+j1,i+NA_+j1,i+NA_+j],-1).reshape(-1,4)[:,::-1]
    nv=len(v);v=np.concatenate([v,[[0,0,0]]]);tri=np.stack([np.full(NA_,nv),(np.arange(NA_)+1)%NA_,np.arange(NA_)],1)
    me=mesh('land',v,q.astype(np.int32),None,np.ones(len(q),bool));m2=mesh('mid',np.concatenate([v[:NA_],[[0,0,0]]]),np.stack([np.full(NA_,NA_),(np.arange(NA_)+1)%NA_,np.arange(NA_)],1).astype(np.int32),None,np.ones(NA_,bool))
    for n,A in(('land',D['land']/255.),('wales',D['wales']/255.),('town',(D['town']/255.)**2*3.),('band',D['band']/65535.)):
        at=me.attributes.new(n,'FLOAT','POINT');at.data.foreach_set('value',np.concatenate([A.astype(np.float32).ravel(),[A[0].mean()]]).astype(np.float32));a2=m2.attributes.new(n,'FLOAT','POINT');a2.data.foreach_set('value',np.full(NA_+1,float(A[0].mean()),np.float32))
    m=m_ground()
    for q in(me,m2):q.materials.append(m);o=bpy.data.objects.new(q.name,q);sc.collection.objects.link(o)
HILL=2.6
def m_ground():
    m,nt=newmat('F.ground');L=nt.links.new;v=vals(nt);g=nd(nt,'NewGeometry');P_=g.outputs['Position'];x,y,z=xyz(nt,P_);n=xyz(nt,g.outputs['Normal']);d=S(nt,nd(nt,'CameraData').outputs['View Distance'])
    # which machine is nearest: block, place in the row, row
    bx,i,by,j,yb=cells(nt,x,y);inx=i<NB-.5;X_=bx*BX+i*PX;iny=j<NW-.5;Y_=by*BY+j*PY;yl=yb-(j+.5)*PY
    pix=d*(36/24./1920);sn=mini(maxi((v['camz']-z)/maxi(d,1.),.004),1.);on=on_state(nt,v,X_,Y_,smooth(maxi(pix/PX,pix/(sn*PY)),.8,2.6,1.,0.));wal=attr(nt,'wales');land=attr(nt,'land');town=attr(nt,'town');band=attr(nt,'band')
    real=isreal(X_,Y_)
    gf=nd(nt,'Group');gf.node_tree=GF;L(P_,gf.inputs[0]);kf=S(nt,gf.outputs['k'])
    e=line(yl,z*0.,0.*z,z*0.+1.,LY)*smooth(yl,-.9,-.3,1.,.10)+line(yl,z*0.,0.*z,z*0.+1.,PY+LY)*smooth(yl,.3,.9,.10,1.)
    virt=e*on*real*inx*iny*wal*(WATT/24./pi)*(1.-kf)
    # beyond that: the even glow of all lamps, with what lies between them
    n2=noise(nt,P_,1/900.,5.,.6);n5=noise(nt,P_,1/1100.,3.,.6);n6=noise(nt,P_,1/2600.,3.,.5)
    ave=1.-smooth(d,2.5e3,5.5e4,.86,.10)*(1.-inx*iny)
    st=band*96.;fr=fmod(st,1.);edge=smooth(absv(fr-.5),.36,.5,1.,.0);bands=1.-v['bands']*(1.-edge)
    bp=st-v['bw']*96.;puls=exp(-(bp*bp)/10.)+.30*exp(-(maxi(-bp,0.)/10.))*(bp<0.)
    # hills: a little brighter where they face west and south
    nn_=n[2]*.70+n[1]*.55-n[0]*.35;hill=maxi(.35,1.+(nn_-.70)*HILL)
    far=wal*on*kf*ave*bands*hill*(1.+v['ba']*puls)
    b=nd(nt,'BsdfPrincipled');nn=noise(nt,P_,6.,6.,.7);n4=noise(nt,P_,.35,3.,.5);nf=noise(nt,P_,1/3500.,6.,.62);mx=nd(nt,'Mix',data_type='RGBA');L(smooth(nn*.6+n4*.4,.36,.64).o,mx.inputs[0]);mx.inputs[6].default_value=(.022,.036,.010,1);mx.inputs[7].default_value=(.066,.082,.026,1)
    mw=nd(nt,'Mix',data_type='RGBA');L((smooth(d,2e3,1.5e4)*smooth(nf,.30,.70)).o,mw.inputs[0]);L(mx.outputs[2],mw.inputs[6]);mw.inputs[7].default_value=(.026,.036,.014,1);COL=mw.outputs[2];L(COL,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.15
    bu=nd(nt,'Bump');bu.inputs['Distance'].default_value=.05;L((nn*smooth(d,25.,160.,1.,0.)).o,bu.inputs['Height']);L(bu.outputs[0],b.inputs['Normal'])
    vc=nd(nt,'VectorMath',operation='SCALE');L(COL,vc.inputs[0]);L(virt.o,vc.inputs['Scale']);vc2=nd(nt,'VectorMath',operation='MULTIPLY');L(vc.outputs[0],vc2.inputs[0]);vc2.inputs[1].default_value=LAMP
    lampc=nd(nt,'VectorMath',operation='SCALE');L(gf.outputs['C'],lampc.inputs[0]);L(far.o,lampc.inputs['Scale'])
    # towns: streets and squares, some with white lamps, most with yellow ones
    tl=(town**1.35)*(.20+1.5*smooth(n5,.36,.72)*(.45+1.1*smooth(n2,.35,.65)))*v['town'];wc=nd(nt,'Mix',data_type='RGBA');L(smooth(n6,.42,.60).o,wc.inputs[0]);wc.inputs[6].default_value=(1.,.46,.12,1);wc.inputs[7].default_value=(1.,.74,.46,1);tc=nd(nt,'VectorMath',operation='SCALE');L(wc.outputs[2],tc.inputs[0]);L(tl.o,tc.inputs['Scale'])
    ad=nd(nt,'VectorMath',operation='ADD');L(vc2.outputs[0],ad.inputs[0]);L(lampc.outputs[0],ad.inputs[1]);ad2=nd(nt,'VectorMath',operation='ADD');L(ad.outputs[0],ad2.inputs[0]);L(tc.outputs[0],ad2.inputs[1])
    em=nd(nt,'Emission');L(ad2.outputs[0],em.inputs[0]);em.inputs[1].default_value=1.;sh=nd(nt,'AddShader');L(b.outputs[0],sh.inputs[0]);L(em.outputs[0],sh.inputs[1])
    w=nd(nt,'BsdfPrincipled');w.inputs['Base Color'].default_value=(.003,.008,.015,1);w.inputs['Roughness'].default_value=.26;w.inputs['IOR'].default_value=1.33;w.inputs['Specular IOR Level'].default_value=.16
    wn=noise(nt,P_,.05,5.,.62);wb=nd(nt,'Bump');wb.inputs['Distance'].default_value=1.2;wb.inputs['Strength'].default_value=.55;L((wn*smooth(d,3e3,3e4,1.,0.)).o,wb.inputs['Height']);L(wb.outputs[0],w.inputs['Normal'])
    ml=nd(nt,'MixShader');L(smooth(land,.35,.65).o,ml.inputs[0]);L(w.outputs[0],ml.inputs[1]);L(sh.outputs[0],ml.inputs[2]);fogmix(nt,ml.outputs[0],fog(nt,v),v);m.cycles.emission_sampling='NONE';return m
def sky():
    w=bpy.data.worlds.new('F.world');w.use_nodes=True;nt=w.node_tree;nt.nodes.clear();L=nt.links.new;v=vals(nt);tc=nd(nt,'TexCoord');d=tc.outputs['Generated'];x,y,z=xyz(nt,d)
    r=nd(nt,'ValToRGB');e=r.color_ramp.elements;e[0].position=0.;e[0].color=(*FOGC,1);e[1].position=.85;e[1].color=(.0020,.0038,.0112,1);q=e.new(.07);q.color=(.0082,.0128,.0262,1);q=e.new(.28);q.color=(.0046,.0080,.0200,1);L(z.o,r.inputs[0])
    # the light of all the lamps on the haze above the horizon
    hz=nd(nt,'VectorMath',operation='SCALE');hz.inputs[0].default_value=tuple(q-p for p,q in zip(FOGC,FOGW));L((v['warm']*exp(-(maxi(z,0.)/.055))).o,hz.inputs['Scale']);ah=nd(nt,'VectorMath',operation='ADD');L(r.outputs[0],ah.inputs[0]);L(hz.outputs[0],ah.inputs[1])
    st=None
    for sc_,cut,k,rad in((95.,.80,5.,.040),(210.,.62,2.5,.062),(420.,.45,1.2,.100)):
        vo=nd(nt,'TexVoronoi',feature='F1');L(d,vo.inputs['Vector']);vo.inputs['Scale'].default_value=sc_;dist=S(nt,vo.outputs['Distance']);cr=xyz(nt,vo.outputs['Color']);q=smooth(dist,rad*.35,rad,1.,0.)*((maxi(cr[0]-cut,0.)/(1.-cut))**2.5)*k;st=q if st is None else st+q
    st=st*(z>.0)*smooth(z,.02,.30)
    mv=nd(nt,'CombineXYZ');[L(v[k].o,mv.inputs[i]) for i,k in enumerate(('mx','my','mz'))];dm=nd(nt,'VectorMath',operation='DOT_PRODUCT');L(d,dm.inputs[0]);L(mv.outputs[0],dm.inputs[1]);md=S(nt,dm.outputs['Value']);disc=smooth(md,math.cos(math.radians(.56)),math.cos(math.radians(.50)));halo=maxi(md,0.)**1500.*.07+maxi(md,0.)**90.*.016
    s=nd(nt,'VectorMath',operation='SCALE');s.inputs[0].default_value=(.85,.92,1.);L((st+disc*2.6+halo).o,s.inputs['Scale']);ad=nd(nt,'VectorMath',operation='ADD');L(ah.outputs[0],ad.inputs[0]);L(s.outputs[0],ad.inputs[1])
    lp=nd(nt,'LightPath');vis=maxi(S(nt,lp.outputs['Is Camera Ray']),S(nt,lp.outputs['Is Glossy Ray']));b1=nd(nt,'Background');L(ah.outputs[0],b1.inputs[0]);b1.inputs[1].default_value=1.6;b2=nd(nt,'Background');L(ad.outputs[0],b2.inputs[0]);mx=nd(nt,'MixShader');L(vis.o,mx.inputs[0]);L(b1.outputs[0],mx.inputs[1]);L(b2.outputs[0],mx.inputs[2]);o=nd(nt,'OutputWorld');L(mx.outputs[0],o.inputs[0]);w.cycles.sampling_method='NONE';sc.world=w
    s=NL.lamp('F.moon','SUN',(0,0,50),(0,0,0),1.,(.62,.76,1.));s.data.angle=math.radians(.6);return s
# ================================================================================================ grass
def m_grass():
    m,nt=newmat('F.grass');L=nt.links.new;v=vals(nt);oi=nd(nt,'ObjectInfo');rn=S(nt,oi.outputs['Random']);t=attr(nt,'t');g=nd(nt,'NewGeometry');p=xyz(nt,g.outputs['Position'])
    r=nd(nt,'ValToRGB');e=r.color_ramp.elements;e[0].position=0.;e[0].color=(.030,.052,.012,1);e[1].position=1.;e[1].color=(.150,.140,.052,1);q=e.new(.55);q.color=(.060,.088,.020,1);q=e.new(.86);q.color=(.088,.104,.028,1);L(rn.o,r.inputs[0])
    sc_=nd(nt,'VectorMath',operation='SCALE');L(r.outputs[0],sc_.inputs[0]);L((.30+1.05*t).o,sc_.inputs['Scale']);C=sc_.outputs[0]
    b=nd(nt,'BsdfPrincipled');L(C,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.55;b.inputs['Specular IOR Level'].default_value=.3;tr=nd(nt,'BsdfTranslucent');L(C,tr.inputs[0]);mx=nd(nt,'MixShader');mx.inputs[0].default_value=.30;L(b.outputs[0],mx.inputs[1]);L(tr.outputs[0],mx.inputs[2])
    # the same lamplight by formula as the ground gets, where no real lamp hangs
    x,y=p[0],p[1];i=floor((x+PX/2)/PX);X_=i*PX;yl=y*1.;on=on_state(nt,v,X_,y*0.);real=isreal(X_,y*0.);E=line(yl,p[2],0.*yl,yl*0.+1.,LY)*on*real*(WATT/24./pi)*(yl<0.)
    vc=nd(nt,'VectorMath',operation='SCALE');L(C,vc.inputs[0]);L(E.o,vc.inputs['Scale']);v2=nd(nt,'VectorMath',operation='MULTIPLY');L(vc.outputs[0],v2.inputs[0]);v2.inputs[1].default_value=LAMP;em=nd(nt,'Emission');L(v2.outputs[0],em.inputs[0]);sh=nd(nt,'AddShader');L(mx.outputs[0],sh.inputs[0]);L(em.outputs[0],sh.inputs[1]);fogmix(nt,sh.outputs[0],fog(nt,v),v);m.cycles.emission_sampling='NONE';return m
def grass():
    "tufts of grass where the camera comes by low: thick at its feet, thinner further away"
    rng=np.random.default_rng(12);m=m_grass();col=bpy.data.collections.new('TUFTS')
    for k in range(8):
        V,F,T=[],[],[];n=0;nb=(44,38,30,46,34,40,26,36)[k];R0_=(.075,.07,.055,.085,.06,.075,.05,.07)[k]
        for b in range(nb):
            a,q=rng.random()*2*pi,R0_*rng.random()**.5;h=(.030+.050*rng.random())*(1.5 if rng.random()<.08 else 1.);w_=.0016+.0016*rng.random();ln_=rng.random()*.9;d=rng.random()*2*pi;c=np.array([q*math.cos(a),q*math.sin(a),-.004]);side=np.array([-math.sin(d),math.cos(d),0.]);out=np.array([math.cos(d),math.sin(d),0.])
            for i in range(4):
                u=i/3;p=c+out*(ln_*h*u**1.8)+np.array([0,0,h*(u-.18*ln_*u*u)]);ww=w_*(1-u)**.7
                V+=[p-side*ww,p+side*ww];T+=[u,u]
            F+=[(n+2*i,n+2*i+1,n+2*i+3,n+2*i+2) for i in range(3)];n+=8
        me=bpy.data.meshes.new(f'tuft{k}');me.from_pydata([tuple(p) for p in V],[],F);me.polygons.foreach_set('use_smooth',[True]*len(F));at=me.attributes.new('t','FLOAT','POINT');at.data.foreach_set('value',np.array(T,np.float32));me.materials.append(m);me.update();col.objects.link(bpy.data.objects.new(f'tuft{k}',me))
    # the cameras' ways over the ground
    P_=[]
    for t in np.arange(a1,TR+2.,.2):p,q,l=cam_at('F1',t);P_.append((p.x,p.y,p.z))
    P_=np.array(P_);W1=(-16.,120.,-34.6,-1.24,P_)
    P2=np.array([(p.x,p.y,p.z) for p in[cam_at('F3',t)[0] for t in np.linspace(*SHOTS['F3'],14)]]);W3=(60.,270.,-34.6,-1.24,P2);A_=[]
    for x0,x1,y0,y1,Q in(W1,W3):
        n=int((x1-x0)*(y1-y0)*85);x=rng.uniform(x0,x1,n);y=rng.uniform(y0,y1,n);u=rng.random(n);d=np.full(n,1e9)
        for q in Q:
            dd=np.sqrt((x-q[0])**2+(y-q[1])**2+q[2]**2);d=np.minimum(d,np.where(x>q[0]-1.5,dd,1e9))
        p=np.interp(d,[0,9,20,45,90,130],[1.,1.,.55,.20,.05,0.]);k=u<p;A_.append(np.stack([x[k],y[k],np.sqrt(1/np.maximum(p[k],.12))],1))
    A_=np.concatenate(A_);n=len(A_);me=bpy.data.meshes.new('tufts');me.vertices.add(n);me.vertices.foreach_set('co',np.stack([A_[:,0],A_[:,1],np.zeros(n)],1).astype(np.float32).ravel());big=.75+.5*rng.random(n)
    # hollows and thicker places
    big*=.80+.45*np.sin(A_[:,0]*1.3+2*np.sin(A_[:,1]*.9))*np.sin(A_[:,1]*1.7+1.5*np.sin(A_[:,0]*.7))
    for nm,val in(('rot',rng.random(n)*2*pi),('siz',big*np.minimum(1.6,A_[:,2]**.6))):at=me.attributes.new(nm,'FLOAT','POINT');at.data.foreach_set('value',val.astype(np.float32))
    at=me.attributes.new('k','INT','POINT');at.data.foreach_set('value',rng.integers(0,8,n).astype(np.int32));me.update();o=bpy.data.objects.new('tufts',me);sc.collection.objects.link(o)
    gn=bpy.data.node_groups.new('gr','GeometryNodeTree');gn.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=gn.nodes;i=N.new('NodeGroupInput');u=N.new('NodeGroupOutput');ip=N.new('GeometryNodeInstanceOnPoints');ci=N.new('GeometryNodeCollectionInfo');ci.inputs['Collection'].default_value=col;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True
    def na(k,t):q=N.new('GeometryNodeInputNamedAttribute');q.data_type=t;q.inputs['Name'].default_value=k;return next(o for o in q.outputs if o.enabled)
    cx=N.new('ShaderNodeCombineXYZ');gn.links.new(na('rot','FLOAT'),cx.inputs[2]);gn.links.new(i.outputs[0],ip.inputs['Points']);gn.links.new(ci.outputs[0],ip.inputs['Instance']);ip.inputs['Pick Instance'].default_value=True;gn.links.new(na('k','INT'),ip.inputs['Instance Index']);gn.links.new(cx.outputs[0],ip.inputs['Rotation']);gn.links.new(na('siz','FLOAT'),ip.inputs['Scale']);gn.links.new(ip.outputs[0],u.inputs[0]);o.modifiers.new('g','NODES').node_group=gn;say('tufts of grass',n)
RL,SUN=build();say('built',round(time.time()-t00),'s')
if a.save:bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
GPU=NL.cycles(sc,a.spp,a.thr,not a.cpu);c=sc.cycles;c.use_light_tree=True;c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.sample_clamp_indirect=2.;c.sample_clamp_direct=12.;sc.render.use_persistent_data=False      # with it the ground went black after some pictures
cd=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',cd);sc.collection.objects.link(cam);sc.camera=cam;cam.rotation_mode='QUATERNION';cd.sensor_width=36;cd.clip_start=.05;cd.clip_end=1.5e6
R=sc.render;R.resolution_x,R.resolution_y=map(int,a.res.split('x'));R.resolution_percentage=100;R.dither_intensity=1.;c.seed=1
if a.crop:x0,y0,x1,y1=(float(q) for q in a.crop.split(','));R.use_border=R.use_crop_to_border=True;R.border_min_x,R.border_max_x=x0/R.resolution_x,x1/R.resolution_x;R.border_min_y,R.border_max_y=1-y1/R.resolution_y,1-y0/R.resolution_y      # only this part of the picture, in dots from the upper left
im=R.image_settings;im.file_format='JPEG';im.quality=a.q;v=sc.view_settings;v.view_transform='AgX';v.look='AgX - Medium High Contrast';v.gamma=1
def lampstate(w,x,y):
    d=math.hypot(x-P0[0],y-P0[1]);sm=lambda q:(lambda t:t*t*(3-2*t))(min(1.,max(0.,q)));lit=sm((w['ron']-d)/w['edge']);first=0.
    if abs(y)<1 and -1<x<NB*PX-1:i=x/PX;first=w['dim']+math.exp(-(i-w['pf'])**2/5)*w['pa']
    q=.5+.5*math.cos(((x*w['wx']+y*w['wy'])-w['wt'])*2*pi);return max(lit*(1+w['wa']*(q**7-.13)),first)
def put(id,t):
    p,q,lens=cam_at(id,t);w=world_at(id,t);cam.location=p;cam.rotation_quaternion=q;cd.lens=lens
    cd.clip_start=max(.05,p[2]*.002)
    for k,n in VAL.items():
        x=float(p[2] if k=='camz' else w[k])
        if n.outputs[0].default_value!=x:n.outputs[0].default_value=x
    for o,x,y in RL:o.data.energy=WATT*lampstate(w,x,y)
    SUN.data.energy=w['moon'];SUN.rotation_mode='QUATERNION';SUN.rotation_quaternion=Vector((w['mx'],w['my'],w['mz'])).to_track_quat('Z','Y')
    v.exposure=w['exposure'];return p,q
def key(fr,id,t):
    h=.25/24;cam.animation_data_clear();P_=[cam_at(id,t-h),cam_at(id,t+h)]
    if P_[0][1].dot(P_[1][1])<0:P_[1]=(P_[1][0],-P_[1][1],P_[1][2])
    for f,(p,q,l) in zip((fr-.25,fr+.25),P_):cam.location=p;cam.rotation_quaternion=q;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
    for l in cam.animation_data.action.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
    R.use_motion_blur=True;R.motion_blur_shutter=.5;R.motion_blur_position='CENTER'
def picture(id,t,path,num):
    t1=time.time();fr=1000+num;sc.frame_set(fr);put(id,t)
    if a.mb:key(fr,id,t);sc.frame_set(fr)
    R.filepath=path;bpy.ops.render.render(write_still=True);return round(time.time()-t1,2)
if a.mode=='serve':                                                              # for trying things out: runs every file N.py that appears in --out
    os.makedirs(a.out,exist_ok=True);say('READY')
    while True:
        for f in sorted(q for q in os.listdir(a.out) if q.endswith('.py')):
            p=a.out+'/'+f;time.sleep(.2);src=open(p).read();os.rename(p,p+'.run');t1=time.time()
            try:exec(compile(src,f,'exec'),globals());say('OK',f,round(time.time()-t1,1))
            except SystemExit:os._exit(0)
            except Exception:import traceback;say('FAILED',f,traceback.format_exc())
        time.sleep(.3)
elif a.mode=='still':
    os.makedirs(a.out,exist_ok=True);J=[(q.split('@')[0],float(q.split('@')[1])) for q in a.at.split(',')] if a.at else [(i,t0+(t1-t0)*(k+.5)/a.n) for i,(t0,t1) in SHOTS.items() if i in a.shots.split(',') for k in range(a.n)]
    for i,t in J:say('P',i,round(t,2),picture(i,t,os.path.abspath(f'{a.out}/{i}_{t:06.2f}.jpg'),round(t*24)))
else:
    def whole(d):
        "the finished pictures of a folder; one that was being written when the computer went off is full of noughts: away with it"
        o=set()
        for n in os.listdir(d):
            if n.endswith('.jpg') and not n.endswith('.t.jpg'):
                q=d+'/'+n
                try:
                    with open(q,'rb') as f_:h=f_.read(2);f_.seek(-2,2);e=f_.read(2)
                    if h==b'\xff\xd8' and e==b'\xff\xd9':o.add(n)
                    else:os.remove(q)
                except OSError:pass
        return o
    for i in a.shots.split(','):
        t0,t1=SHOTS[i];n=round((t1-t0)*24);d=os.path.join(a.fr,i+'_'+hashlib.sha1(b''.join(open(H+'/'+f,'rb').read() for f in('field.py','path.py'))).hexdigest()[:8]);os.makedirs(d,exist_ok=True);have=whole(d);t2=time.time();k=0
        for f in range(0,n,a.step):
            if f'{f:05d}.jpg' in have:continue
            p=f'{d}/{f:05d}';s=picture(i,t0+(f+.5)/24,os.path.abspath(p+'.t.jpg'),f);os.replace(p+'.t.jpg',p+'.jpg');k+=1
            if k%12==1:say('F',i,f,s,round((time.time()-t2)/k,2))
        say('SHOT',i,k,'pictures',round(time.time()-t2),'s')
say('DONE',round(time.time()-t00),'s');sys.stdout.flush();os._exit(0)
