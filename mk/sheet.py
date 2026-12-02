# sheet.py : scene toolkit for the making-of drawings. Geometry and placement come from the real machine; draw (C++) draws it.
import os,sys,json,subprocess,re,math,numpy as np
H='/home/user/w/mk'
from PIL import Image
# ---------------------------------------------------------------- pigments: colour of the paper seen through one full wash, density, metal
PIG=dict(green=((.40,.585,.48),1.0,0),brass=((.925,.745,.38),.95,1),gilt=((.965,.81,.42),.9,1),bronze=((.79,.60,.42),.95,1),copper=((.88,.60,.47),.95,1),
 steel=((.735,.785,.835),.80,1),blued=((.335,.455,.69),1.0,1),dark=((.54,.54,.56),.9,1),enamel=((.965,.945,.89),.45,0),ivory=((.94,.885,.74),.65,0),
 black=((.40,.385,.39),.95,0),ruby=((.82,.27,.30),1.,0),walnut=((.66,.485,.36),1.,0),porcelain=((.955,.955,.94),.45,0),red=((.85,.38,.29),1.,0),cream=((.93,.885,.77),.6,0),
 s0=((.90,.36,.25),1.05,0),s1=((.95,.61,.28),1.,0),s2=((.90,.49,.58),1.,0),s3=((.955,.80,.36),1.,0),s4=((.36,.48,.81),1.,0),s5=((.35,.66,.66),1.,0),s6=((.60,.48,.75),1.,0),s7=((.42,.68,.46),1.,0))
for i in range(24):
    c,d,m=PIG['s%d'%(i%8)];k=[1,.8,.62][i//8];PIG['c%d'%i]=(tuple(1-(1-v)*k for v in c),1.,0)
GP={'G.stone':(.86,.84,.79),'G.joint':(.8,.78,.74),'G.plaster':(.93,.90,.84),'G.ceiling':(.94,.92,.87),'G.sill':(.9,.88,.82),'G.iron':(.5,.5,.52),'G.paper':(.96,.94,.88),'G.ink':(.3,.28,.27),
 'G.mount':(.95,.93,.87),'G.velvet':(.75,.25,.25),'G.glaze':(.95,.95,.93),'G.cobalt':(.35,.46,.78),'G.silver':(.8,.82,.85),'G.biscuit':(.88,.74,.52),'G.toast':(.8,.6,.38),'G.tea':(.72,.42,.22),'G.wax':(.95,.92,.82),
 'G.steam':(.97,.96,.94),'G.flame':(.97,.80,.40),'G.opal':(.97,.95,.90),'G.sky':(.85,.9,.95),'G.laysky':(.85,.9,.95),'G.glow':(.97,.9,.7),'G.skin':(.9,.75,.65),'G.field':(.7,.75,.5),'G.wain':(.75,.62,.48)}
for k,c in GP.items():PIG[k]=(c,.8,0)
INK=(.165,.135,.125)
VERM=(.86,.27,.16)
IDT=np.dtype([('mesh','<u4'),('id','<u4'),('layer','u1'),('cut','u1'),('tmode','u1'),('pad','u1'),('ink','<f4'),('wash','<f4'),('rev','<f4'),('revw','<f4'),('rlo','<f4'),('rhi','<f4'),('tint','<f4',3),('tintA','<f4'),('M','<f4',12)])
CDT=np.dtype([('np','<u4'),('id','<u4'),('layer','u1'),('cut','u1'),('tmode','u1'),('pad','u1'),('mat','<u2'),('pad2','<u2'),('ink','<f4'),('wash','<f4'),('rev','<f4'),('revw','<f4'),('r','<f4'),('tint','<f4',3),('tintA','<f4')])
class Geo:
    def __init__(s):
        J=json.load(open(H+'/inst.json'));s.mats=[m['name'] for m in J['mats']];s.mi={n:i for i,n in enumerate(s.mats)};s.inst=J['inst'];s.box=np.array(J['box'],np.float32)
        s.names=[i['n'] for i in s.inst];s.ix={n:k for k,n in enumerate(s.names)};n=len(s.inst);s.mesh=np.array([i['m'] for i in s.inst],np.uint32);s.M0=np.zeros((n,12),np.float32);s.static=np.zeros(n,bool);s.scale=np.ones((n,3),np.float32)
        for k,i in enumerate(s.inst):
            if 'T' in i:s.M0[k]=i['T'];s.static[k]=True
            else:s.scale[k]=i['s']
        P=np.zeros(len(s.mats),np.dtype([('col','<f4',3),('dens','<f4'),('metal','<f4'),('emit','<f4')]))
        for k,nm in enumerate(s.mats):
            c,d,m=PIG.get(nm,((.8,.8,.8),.8,0));P[k]['col']=c;P[k]['dens']=d;P[k]['metal']=m
        s.P=P
    def match(s,rx):
        r=re.compile(rx);return np.array([bool(r.search(n)) for n in s.names])
_geo=None
def geo():
    global _geo
    if _geo is None:_geo=Geo()
    return _geo
class Srv:
    def __init__(s):s.p=subprocess.Popen(['node',H+'/nodesrv.mjs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    def ask(s,**o):
        s.p.stdin.write(json.dumps(o)+'\n');s.p.stdin.flush();r=json.loads(s.p.stdout.readline())
        if 'error' in r:raise RuntimeError(r['error'])
        return r
    def get(s,mt,**o):
        c=int(mt//24);return s.ask(c=c,t=round(mt-24*c,6),**o)
_srv=None
def srv():
    global _srv
    if _srv is None:_srv=Srv()
    return _srv
def qmat(q,sc=None):
    x,y,z,w=[q[...,i] for i in range(4)];m=np.empty(q.shape[:-1]+(3,3),np.float32)
    m[...,0,0]=1-2*(y*y+z*z);m[...,0,1]=2*(x*y-z*w);m[...,0,2]=2*(x*z+y*w);m[...,1,0]=2*(x*y+z*w);m[...,1,1]=1-2*(x*x+z*z);m[...,1,2]=2*(y*z-x*w);m[...,2,0]=2*(x*z-y*w);m[...,2,1]=2*(y*z+x*w);m[...,2,2]=1-2*(x*x+y*y)
    if sc is not None:m=m*sc[...,None,:]
    return m
def nrm(v):v=np.asarray(v,float);return v/max(1e-12,np.linalg.norm(v))
class Cam:
    """kind 'o' orthographic (size = half height in metres) or 'p' perspective (lens in mm on a 36 mm wide 1920x804 frame, as in the film)"""
    def __init__(s,eye,at,kind='o',size=1.,lens=50.,up=(0,0,1),shift=(0,0),near=.02,w=1920,h=1080):
        s.eye=np.array(eye,float);s.at=np.array(at,float);s.kind=kind;s.size=size;s.lens=lens;s.shift=shift;s.near=near;s.w=w;s.h=h
        b=nrm(s.eye-s.at);r=np.cross(up,b);r=np.array([1.,0,0]) if np.linalg.norm(r)<1e-6 else nrm(r);s.R=np.array([r,np.cross(b,r),b])
        s.scale=size if kind=='o' else (18./lens)*(h/w)
    def proj(s,p):
        p=np.atleast_2d(np.asarray(p,float));d=p-s.eye;v=d@s.R.T;f=s.h/2/s.scale;z=-v[:,2]
        k=f if s.kind=='o' else f/np.maximum(z,1e-6)
        return np.stack([s.w/2*(1+s.shift[0])+v[:,0]*k,s.h/2*(1-s.shift[1])-v[:,1]*k,z],1)
def mixcam(a,b,k):
    """blend two cameras of the same kind (positions, sizes, up handled by slerp of the frames)"""
    c=Cam(a.eye*(1-k)+b.eye*k,a.at*(1-k)+b.at*k,a.kind,math.exp(math.log(a.size)*(1-k)+math.log(b.size)*k),math.exp(math.log(a.lens)*(1-k)+math.log(b.lens)*k),shift=tuple(np.array(a.shift)*(1-k)+np.array(b.shift)*k),w=a.w,h=a.h,near=a.near)
    U=a.R[1]*(1-k)+b.R[1]*k;return Cam(c.eye,c.at,c.kind,c.size,c.lens,up=U,shift=c.shift,w=a.w,h=a.h,near=a.near)
class Draw:
    def __init__(s,threads=None):
        e=dict(os.environ);
        if threads:e['OMP_NUM_THREADS']=str(threads)
        s.p=subprocess.Popen([H+'/draw',H+'/geo.bin'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,env=e)
    def paper(s,img):
        a=np.ascontiguousarray(img,np.uint8);s.p.stdin.write(b'PAPR'+np.array([a.shape[1],a.shape[0]],'<i4').tobytes()+a.tobytes())
    def dyn(s,ms):
        """meshes made by the scene: list of (P (n,3), N (n,3), material index (n,), component (n,), triangles (m,3)). They are numbered from len(geo().box) on; each call replaces the earlier ones"""
        o=[b'DYNM',np.array([len(ms)],'<u4').tobytes()]
        for P,N,m,c,I in ms:o+=[np.array([len(P),np.size(I)],'<u4').tobytes(),np.ascontiguousarray(P,'<f4').tobytes(),np.ascontiguousarray(N,'<f4').tobytes(),np.ascontiguousarray(m,'<u2').tobytes(),np.ascontiguousarray(c,'<u2').tobytes(),np.ascontiguousarray(I,'<u4').tobytes()]
        s.p.stdin.write(b''.join(o))
    def render(s,cam,A,C=(),pts=(),w=1920,h=1080,ss=2,light=(-.55,-.62,.75),shadow=0,sc=(0,0,0),sr=1.,cut=None,ink=INK,inkA=.92,lineW=1.,wash=1.,aoR=.03,aoA=.55,shA=.5,gran=.30,hatch=7.,ghost=(.34,.10,.22),revdir=(1,0,0),ids=False,depth=False,seed=1):
        """A: array of IDT; C: array of CDT with pts: list of (n,3) arrays. ghost: (ink, wash, how much shows in front of focus parts)"""
        G=geo();P=G.P;hd=[b'JOB1',np.array([w,h,ss,0 if cam.kind=='o' else 1,(1 if ids else 0)|(2 if depth else 0)],'<i4').tobytes(),np.array([*cam.eye,*cam.R.ravel(),cam.scale,cam.near,cam.shift[0],cam.shift[1]],'<f4').tobytes(),
            np.array(light,'<f4').tobytes(),np.array([shadow],'<i4').tobytes(),np.array([*sc,sr],'<f4').tobytes(),np.array(cut if cut is not None else [0,0,1,0],'<f4').tobytes(),np.array([0 if cut is None else 1],'<i4').tobytes(),
            np.array([*ink,inkA,lineW,wash,aoR,aoA,shA,gran,hatch,*ghost],'<f4').tobytes(),np.array(revdir,'<f4').tobytes(),np.array([seed,len(P),len(A),len(C)],'<u4').tobytes(),P.tobytes(),np.ascontiguousarray(A).tobytes()]
        for c,p in zip(C,pts):hd.append(c.tobytes());hd.append(np.ascontiguousarray(p,np.float32).tobytes())
        s.p.stdin.write(b''.join(hd));s.p.stdin.flush()
        def rd(n):
            b=s.p.stdout.read(n)
            if len(b)!=n:raise RuntimeError('draw died')
            return b
        img=np.frombuffer(rd(w*h*3),np.uint8).reshape(h,w,3);o=[img]
        if ids:o.append(np.frombuffer(rd(w*h*4),'<u4').reshape(h,w))
        if depth:o.append(np.frombuffer(rd(w*h*4),'<f4').reshape(h,w))
        return o if len(o)>1 else img
def place(nodes):
    """matrices for every instance, for node transforms from the server. Moving parts missing from `nodes` get scale 0 (invisible). returns (n,12), present mask"""
    G=geo();M=G.M0.copy();ok=G.static.copy();ks=[];qs=[]
    for n,v in nodes.items():
        i=G.ix.get(n)
        if i is not None:ks.append(i);qs.append(v)
    if ks:
        ks=np.array(ks);qs=np.array(qs,np.float32);R=qmat(qs[:,3:7],G.scale[ks]);T=np.concatenate([R,qs[:,:3,None]],2).reshape(-1,12);M[ks]=T;ok[ks]=True
    return M,ok
def blank(M,ok,ink=1.,wash=1.):
    G=geo();A=np.zeros(len(M),IDT);A['mesh']=G.mesh;A['id']=np.arange(len(M));A['ink']=ink;A['wash']=wash;A['rev']=2;A['revw']=2;A['rlo']=0;A['rhi']=1;A['M']=M;return A
def tabletmesh(top,bot,v=None):
    """a brass tablet with the given cuts: top = 6 values (2 keys, 4 values), bottom = 7 values (3 queries, 4 residuals), each -1..1. v: word number, to carry its enamel label.
    returns a mesh for Draw.dyn, in the tablet's own frame (x across, z up, front towards -y)"""
    G=geo();T=.012;C=.025;xs=sorted(set([round(-.105+.035*i,5) for i in range(7)]+[round(-.105+.03*i,5) for i in range(8)]))
    P=[];N=[];M=[];CC=[];I=[];b=G.mi['brass']
    def quad(p,n,c,m=b):
        k=len(P);P.extend(p);N.extend([n]*4);M.extend([m]*4);CC.extend([c]*4);I.extend([k,k+1,k+2,k,k+2,k+3])
    tz=lambda x:.1+C*top[min(5,int((x+.105)/.035))];bz=lambda x:-.1+C*bot[min(6,int((x+.105)/.03))]
    cols=[(a,e,tz((a+e)/2),bz((a+e)/2)) for a,e in zip(xs,xs[1:])]
    for a,e,t,u in cols:
        quad([(a,-T/2,u),(e,-T/2,u),(e,-T/2,t),(a,-T/2,t)],(0,-1,0),1);quad([(e,T/2,u),(a,T/2,u),(a,T/2,t),(e,T/2,t)],(0,1,0),2)
        quad([(a,-T/2,t),(e,-T/2,t),(e,T/2,t),(a,T/2,t)],(0,0,1),3);quad([(a,T/2,u),(e,T/2,u),(e,-T/2,u),(a,-T/2,u)],(0,0,-1),4)
    ed=[(None,cols[0])]+list(zip(cols,cols[1:]))+[(cols[-1],None)]
    def side(x,z0,z1,nx,c):
        if z1-z0<1e-6:return
        q=[(x,T/2,z0),(x,-T/2,z0),(x,-T/2,z1),(x,T/2,z1)];quad(q if nx<0 else q[::-1],(nx,0,0),c)
    for l,r in ed:
        if l is None:side(r[0],r[3],r[2],-1,5)
        elif r is None:side(l[1],l[3],l[2],1,6)
        else:
            x=r[0]
            if l[2]>r[2]:side(x,max(r[2],l[3]),l[2],1,7)
            elif r[2]>l[2]:side(x,max(l[2],r[3]),r[2],-1,8)
            if l[3]<r[3]:side(x,l[3],min(r[3],l[2]),1,9)
            elif r[3]<l[3]:side(x,r[3],min(l[3],r[2]),-1,10)
    # the hole: a disc of paper colour with a rim
    n=28;m=G.mi['cream'];k=len(P)
    for j in range(n):a=2*math.pi*j/n;P.append((.012*math.cos(a),-T/2-.0006,.045+.012*math.sin(a)));N.append((0,-1,0));M.append(m);CC.append(11)
    for j in range(1,n-1):I.extend([k,k+j,k+j+1])
    P=np.array(P,np.float32);N=np.array(N,np.float32);M=np.array(M,np.uint16);CC=np.array(CC,np.uint16);I=np.array(I,np.uint32)
    if v is not None:
        lp,ln,lm,lc,li=labelmesh(v);I=np.concatenate([I,li+len(P)]);P=np.concatenate([P,lp]);N=np.concatenate([N,ln]);M=np.concatenate([M,lm]);CC=np.concatenate([CC,lc+20])
    return P,N,M,CC,I
_lab={};_geobin=None
def rawmesh(m):
    """the stored geometry of mesh number m: P,N,material,component,triangles"""
    global _geobin
    if _geobin is None:
        f=np.memmap(H+'/geo.bin',np.uint8,'r');h=f[:16].view('<u4');nm,nv,ni=int(h[1]),int(h[2]),int(h[3]);o=16;T=np.frombuffer(f[o:o+nm*44].tobytes(),np.dtype([('v','<u4',5),('b','<f4',6)]));o+=nm*44
        q=[]
        for size in(nv*12,nv*12,nv*2,nv*2,nv,ni*4):q.append(o);o+=(size+3)//4*4
        _geobin=(f,T,q,nv,ni)
    f,T,q,nv,ni=_geobin;vo,n,io,k,nc=[int(x) for x in T[m]['v']];g=lambda i,s,c,dt:np.frombuffer(f[q[i]+s:q[i]+s+c].tobytes(),dt)
    return g(0,vo*12,n*12,'<f4').reshape(-1,3),g(1,vo*12,n*12,'<f4').reshape(-1,3),g(2,vo*2,n*2,'<u2'),g(3,vo*2,n*2,'<u2'),g(5,io*4,k*4,'<u4')
def labelmesh(v):
    if v not in _lab:
        G=geo();P,N,M,C,I=rawmesh(int(G.mesh[G.ix[f'E.tab.{v}.0']]));b=G.mi['brass'];t=I.reshape(-1,3);k=(M[t]!=b).all(1)&(P[t][:,:,1].mean(1)<0);t=t[k];u,inv=np.unique(t,return_inverse=True)
        _lab[v]=(P[u],N[u],M[u],C[u],inv.reshape(-1).astype(np.uint32))
    return _lab[v]
def extra(n):
    """style records for n scene-made meshes (Draw.dyn), at the origin, fully inked and coloured"""
    A=np.zeros(n,IDT);A['mesh']=len(geo().box_mesh)+np.arange(n) if hasattr(geo(),'box_mesh') else geo().box.shape[0]+np.arange(n);A['id']=1;A['ink']=1;A['wash']=1;A['rev']=2;A['revw']=2;A['rhi']=1;A['M'][:,[0,5,10]]=1;return A
def cordarr(cords,ink=1.,wash=1.):
    G=geo();C=np.zeros(len(cords),CDT);pts=[];names=[]
    for k,(n,c) in enumerate(cords.items()):
        C[k]['np']=len(c['p']);C[k]['mat']=G.mi.get(c['c'],0);C[k]['r']=c['r'];pts.append(np.array(c['p'],np.float32));names.append(n)
    C['ink']=ink;C['wash']=wash;C['rev']=2;C['revw']=2;return C,pts,names
# ---------------------------------------------------------------- paper
def fbm(w,h,base,octs=5,seed=0,gain=.55):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1;tot=0
    for k in range(octs):
        n=max(2,int(base*2**k));m=max(2,int(n*w/h));g=r.random((n+1,m+1)).astype(np.float32);im=Image.fromarray(g).resize((w,h),Image.BICUBIC);o+=a*np.asarray(im);tot+=a;a*=gain
    return o/tot
def mkpaper(w=1920,h=1080,seed=3,tone=(.957,.928,.862),stain=.0):
    r=np.random.default_rng(seed);a=fbm(w,h,3,5,seed)-.5;b=fbm(w,h,60,3,seed+1,.7)-.5;f=r.normal(0,1,(h,w)).astype(np.float32)
    fib=np.asarray(Image.fromarray((f*40+128).clip(0,255).astype(np.uint8)).resize((w//2,h)).resize((w,h),Image.BILINEAR)).astype(np.float32)/255-.5
    y,x=np.mgrid[0:h,0:w].astype(np.float32);u=(x/w-.5)*2;v=(y/h-.5)*2;vg=np.clip((u*u*.55+v*v*.5),0,2)**1.6
    L=1+a*.050+b*.030+fib*.035-vg*.085;img=np.stack([L*tone[0],L*tone[1]*(1-vg*.012+a*.006),L*tone[2]*(1-vg*.045+a*.02)],2)
    # faint chain lines of laid paper
    ch=np.exp(-(((x+6*np.sin(y/190))%64-32)/1.3)**2)*.008;img-=ch[...,None]
    return (img.clip(0,1)*255).astype(np.uint8)
# ---------------------------------------------------------------- stage: one frame's worth of parts and how each is drawn
def wboxes(M,ok=None):
    G=geo();b=G.box[G.mesh];lo=b[:,:3];hi=b[:,3:];c=(lo+hi)/2;e=(hi-lo)/2;R=M.reshape(-1,3,4);wc=np.einsum('nij,nj->ni',R[:,:,:3],c)+R[:,:,3];we=np.einsum('nij,nj->ni',np.abs(R[:,:,:3]),e);return wc-we,wc+we
class Stage:
    GINK=.34;GW=.10
    def __init__(s,w=1920,h=1080,ss=2,threads=1,paper=None,draw=None):
        s.w=w;s.h=h;s.ss=ss;s.G=geo();s.D=draw or Draw(threads);s.k=w/1920.;s._m={};s._c={};s.setpaper(paper if paper is not None else mkpaper(w,h));s.names=np.array(s.G.names);s.f=None
    def setpaper(s,img):
        if img.shape[1]!=s.w or img.shape[0]!=s.h:img=np.asarray(Image.fromarray(img).resize((s.w,s.h),Image.LANCZOS))
        s.paperimg=img;s.D.paper(img)
    def state(s,mt,ft=0.,st='ABCDEF',**kw):
        """load the machine at machine time mt (= 24*cycle + tick). st: stations to show. other keywords (words=[..], T=..) pick another session"""
        s.mt=mt;s.f=srv().get(mt,ft=ft,**kw);s.S=s.f['state'];s.nodes=s.f['nodes'];s.M,ok=place(s.nodes);s.A=blank(s.M,ok);s.on=ok&np.array([n[0] in st for n in s.G.names]);s.A['layer']=1
        s.C,s.pts,cn=cordarr(s.f['cords']);s.cn=np.array(cn);s.con=np.array([n[0] in st for n in cn]);s.C['layer']=1;return s.S
    def sel(s,q):
        """a selection of parts: regex string, list of them, boolean mask, or index array"""
        if isinstance(q,str):
            if q not in s._m:s._m[q]=s.G.match(q)
            return s._m[q]
        if isinstance(q,(list,tuple)) and q and isinstance(q[0],str):
            m=np.zeros(len(s.names),bool)
            for e in q:m|=s.sel(e)
            return m
        q=np.asarray(q)
        if q.dtype==bool:return q
        m=np.zeros(len(s.names),bool);m[q]=True;return m
    def csel(s,q):
        key=(q,len(s.cn))
        if key not in s._c or len(s._c[key])!=len(s.cn):r=re.compile(q);s._c[key]=np.array([bool(r.search(n)) for n in s.cn])
        return s._c[key]
    def inbox(s,lo,hi,full=True):
        """parts whose (world) bounding box lies inside (full) or overlaps the given box"""
        a,b=wboxes(s.M);lo=np.array(lo);hi=np.array(hi)
        return ((a>=lo)&(b<=hi)).all(1) if full else ((b>=lo)&(a<=hi)).all(1)
    def set(s,q,**k):
        m=s.sel(q)
        for a,v in k.items():s.A[a][m]=v
        return m
    def cset(s,q,**k):
        m=s.csel(q)
        for a,v in k.items():s.C[a][m]=v
        return m
    def hide(s,q):s.on&=~s.sel(q)
    def only(s,q):s.on&=s.sel(q)
    def chide(s,q):s.con&=~s.csel(q)
    def conly(s,q):s.con&=s.csel(q)
    def focus(s,q,k=1.,wash=1.,ink=1.,cut=0):
        """bring parts out of the pale background drawing: k 0 (pale) .. 1 (fully inked and coloured)"""
        if k<=0:return
        m=s.sel(q);s.A['layer'][m]=0;s.A['ink'][m]=s.GINK+(ink-s.GINK)*k;s.A['wash'][m]=s.GW+(wash-s.GW)*k
        if cut:s.A['cut'][m]=cut
        return m
    def cfocus(s,q,k=1.,tint=None,ta=1.,r=None,wash=1.):
        if k<=0:return
        m=s.csel(q);s.C['layer'][m]=0;s.C['ink'][m]=s.GINK+(1-s.GINK)*k;s.C['wash'][m]=s.GW+(wash-s.GW)*k
        if tint is not None:
            for i in np.flatnonzero(m):s.C[i]['tint']=tint;s.C[i]['tintA']=ta*k
        if r:s.C['r'][m]*=r
        return m
    def tint(s,q,c,a=1.):
        m=s.sel(q);s.A['tint'][m]=c;s.A['tintA'][m]=a
    def shift(s,q,v):
        m=s.sel(q);s.A['M'][np.ix_(m,[3,7,11])]+=np.asarray(v,np.float32)
    def pos(s,n):return np.array(s.nodes[n][:3]) if n in s.nodes else np.array(s.G.M0[s.G.ix[n]])[[3,7,11]]
    def reveal(s,q,k,kw,lo,hi):
        """draw parts on: k = how far the pen has come, kw = how far the wash has come, between lo and hi along the render's revdir"""
        m=s.sel(q);s.A['rev'][m]=k;s.A['revw'][m]=kw;s.A['rlo'][m]=lo;s.A['rhi'][m]=hi
    def render(s,cam,**k):
        cam.w,cam.h=s.w,s.h
        if cam.kind=='p':cam.scale=(18./cam.lens)*(s.h/s.w)
        k.setdefault('ss',s.ss);k.setdefault('wash',1.2);k.setdefault('lineW',1.1);k['lineW']=k['lineW']*max(.55,s.k)
        if k.get('shadow') and s.k<.75:k['shadow']=k['shadow']//2
        P=[p for p,o in zip(s.pts,s.con) if o];s.cam=cam;ex=k.pop('extra',None);A=s.A[s.on]
        if ex is not None and len(ex):A=np.concatenate([A,ex])
        return s.D.render(cam,A,s.C[s.con],P,w=s.w,h=s.h,**k)
    def xy(s,p):
        """screen position, in 1920x1080 units, of a point (or a part's origin)"""
        if isinstance(p,str):p=s.pos(p)
        q=s.cam.proj(p)[0];return np.array([q[0]/s.k,q[1]/s.k])
    def pick(s,cam,**k):
        """names of the parts seen in a picture, with how many pixels each covers (for finding names)"""
        im,ids=s.render(cam,ids=True,**k);on=np.flatnonzero(s.on);u,c=np.unique(ids,return_counts=True);o=[]
        for a,n in zip(u,c):
            if a==0:continue
            a-=1;nm=s.names[on[a]] if a<len(on) else 'cord:'+s.cn[np.flatnonzero(s.con)[a-len(on)]]
            ys,xs=np.nonzero(ids==a+1);o.append((int(n),nm,int(xs.mean()/s.k),int(ys.mean()/s.k)))
        return im,sorted(o,reverse=True)
