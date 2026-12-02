# kit.py : what every scene of the making-of uses. A scene is a file scenes/sNN_name.py with
#   CUE=dict(pre=.6, lines=[('N6a',0),('N6b',.4)], post=.8)     seconds of picture before the first line, gap before each line, seconds after the last
#   def setup(x): ...            once
#   def frame(x,t): return img   (h,w,3) uint8, t = seconds from the start of the scene
# x is a Ctx (below). All 2-D coordinates are in 1920x1080 units whatever the frame size. Run scenes with run.py.
import sys,os,json,math,re,importlib.util,glob
import numpy as np
from PIL import Image
sys.path.insert(0,'/home/user/w/mk')
import sheet,ink
from sheet import Stage,Cam,mixcam,srv,geo,place,blank,cordarr,mkpaper,wboxes,qmat,nrm,IDT,CDT
from ink import Ink,ease,prog,fade,font,INK,VERM,BLUE,PENCIL,GREEN,BRASS,WHITE
H='/home/user/w/mk'
TV=sheet.VERM          # vermilion as a tint for parts (0..1)
TB=(.27,.42,.74)       # blue tint
FPS=24
def lerp(a,b,k):return a+(b-a)*k
def seg(t,a,b):"""0 before a, 1 after b, straight between";""";return max(0.,min(1.,(t-a)/(b-a))) if b>a else float(t>=a)
def smooth(t,a,b):return ease(seg(t,a,b))
def ease3(x):x=max(0.,min(1.,x));return x*x*x*(x*(6*x-15)+10)
def eout(x):x=max(0.,min(1.,x));return 1-(1-x)**3
def ramp(t,keys,ez=True):
    """piecewise map of time: keys [(t0,v0),(t1,v1),..]; ez: ease between keys (True/False or one flag per span)"""
    if t<=keys[0][0]:return keys[0][1]
    for i,((a,u),(b,v)) in enumerate(zip(keys,keys[1:])):
        if t<b:
            k=(t-a)/(b-a);e=ez[i] if isinstance(ez,(list,tuple)) else ez
            return u+(v-u)*(ease(k) if e else k)
    return keys[-1][1]
def cams(t,keys):
    """camera path: keys [(t0,Cam),(t1,Cam),...] eased"""
    if t<=keys[0][0]:return mixcam(keys[0][1],keys[0][1],0)
    for (a,u),(b,v) in zip(keys,keys[1:]):
        if t<b:return mixcam(u,v,ease3((t-a)/(b-a)))
    return mixcam(keys[-1][1],keys[-1][1],0)
# ---------------------------------------------------------------- timing
def timing():
    try:return json.load(open(H+'/timing.json'))
    except FileNotFoundError:return {}
def lines_txt():
    o={}
    for l in open(H+'/script.md'):
        m=re.match(r'(N\d+[a-z]?)\s+(.*)',l)
        if m:o[m[1]]=m[2].strip()
    return o
def fake(text):
    """a guess at the timing of a line that has not been recorded yet: 2.35 words a second"""
    w=re.findall(r"\[[^\]]*\]|[^\s]+",text);t=0.;o=[]
    for q in w:
        if q.startswith('['):continue
        d=.12+.062*len(re.sub(r'\W','',q));o.append([q,t,t+d]);t+=d+.03+(.32 if q[-1] in '.?!' else .16 if q[-1] in ',:;' else 0)+(.35 if q.endswith('...') else 0)
    return dict(dur=t,words=o,fake=True)
class Ctx:
    def __init__(s,mod,w=1920,h=1080,ss=2,threads=2):
        s.mod=mod;s.w=w;s.h=h;s.k=w/1920.;s.st=Stage(w,h,ss,threads);s.small=w<1200
        T=timing();X=lines_txt();c=mod.CUE;t=c.get('pre',.6);s.L={};s.order=[]
        for n,g in c.get('lines',[]):
            q=T.get(n) or fake(X.get(n,'word '*8));t+=g;s.L[n]=dict(t0=t,t1=t+q['dur'],words=q['words'],file=q.get('file'));s.order.append(n);t+=q['dur']
        s.dur=c.get('dur') or t+c.get('post',.8);s.nf=int(round(s.dur*FPS))
    def at(s,line,word=None,n=1,d=0.):
        """scene time at which a line starts, or at which its n-th occurrence of a word starts (d seconds later)"""
        L=s.L[line]
        if word is None:return L['t0']+d
        c=0
        for q,a,b in L['words']:
            if re.sub(r"[^\w']",'',q).lower()==re.sub(r"[^\w']",'',word).lower():
                c+=1
                if c==n:return L['t0']+a+d
        raise KeyError(f'{word!r} (number {n}) is not in {line}: '+' '.join(q[0] for q in L['words']))
    def end(s,line,word=None,n=1,d=0.):
        L=s.L[line]
        if word is None:return L['t1']+d
        c=0
        for q,a,b in L['words']:
            if re.sub(r"[^\w']",'',q).lower()==re.sub(r"[^\w']",'',word).lower():
                c+=1
                if c==n:return L['t0']+b+d
        raise KeyError(word)
    def ink(s,img):return Ink(img,s.k)
    def img(s,o):o.done();return np.ascontiguousarray(o.a[...,:3])
def load(name):
    f=sorted(glob.glob(f'{H}/scenes/{name}*.py'))
    if not f:raise SystemExit('no scene '+name)
    sp=importlib.util.spec_from_file_location(os.path.basename(f[0])[:-3],f[0]);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);m.ID=os.path.basename(f[0])[:3];return m
# ---------------------------------------------------------------- drawing on
def wave(st,c,r,width,wash=.0,lag=.55,axis=(1,0,0),dist=None):
    """the drawing spreads out from world point c (or along a direction if c is a (point,direction) pair): the pen front is r metres away, each part takes `width` metres
    of front to draw itself, the colour follows `lag` metres behind. render with revdir=axis"""
    a,b=wboxes(st.M);m=(a+b)/2;ax=np.array(axis,float)
    if dist is None:
        if isinstance(c,tuple) and len(c)==2 and np.ndim(c[0])==1:d=(m-np.array(c[0]))@nrm(c[1])
        else:d=np.linalg.norm((m-np.array(c))[:,[0,2]],axis=1)
    else:d=dist
    k=np.clip((r-d)/width,0,1);kw=np.clip((r-lag-d)/width,0,1)
    s=np.abs(ax);e=((b-a)/2)@s;mid=m@ax;A=st.A;A['rlo']=mid-e;A['rhi']=mid+e+1e-6
    A['rev']=np.where(k>=1,2,k*1.1);A['revw']=np.where(kw>=1,2,kw*1.1)
    for i,p in enumerate(st.pts):
        dd=np.linalg.norm((p.mean(0)-np.array(c[0] if isinstance(c,tuple) and len(c)==2 and np.ndim(c[0])==1 else c))[[0,2]]) if dist is None and not(isinstance(c,tuple) and len(c)==2 and np.ndim(c[0])==1) else float((p.mean(0)-np.array(c[0]))@nrm(c[1])) if isinstance(c,tuple) and len(c)==2 and np.ndim(c[0])==1 else 0
        kk=float(np.clip((r-dd)/width,0,1));st.C['rev'][i]=2 if kk>=1 else kk;st.C['revw'][i]=2 if kk>=1 else kk
def sweep(st,cam,k,kw=None,soft=.12,ang=0.):
    """the whole picture draws itself across the sheet (left to right, or at an angle): k pen 0..1, kw wash 0..1. returns the revdir to pass to render"""
    R=cam.R[0]*math.cos(ang)-cam.R[1]*math.sin(ang);half=(cam.size if cam.kind=='o' else np.linalg.norm(cam.eye-cam.at)*18/cam.lens*9/16)*(abs(math.cos(ang))*16/9+abs(math.sin(ang)));c=float(np.dot(cam.at,R))
    A=st.A;A['rlo']=c-half;A['rhi']=c+half;A['rev']=2 if k>=1 else k*1.06;A['revw']=2 if (kw if kw is not None else k)>=1 else (kw if kw is not None else max(0,k*1.2-.2))*1.06
    for i,p in enumerate(st.pts):
        u=((p@R)-(c-half))/(2*half);lo,hi=float(u.min()),float(u.max());q=np.clip((k-lo)/max(1e-3,hi-lo),0,1) if hi>lo else float(k>lo);st.C['rev'][i]=2 if q>=1 else q;st.C['revw'][i]=2 if q>=1 else q
    return tuple(R)
# ---------------------------------------------------------------- pictures
def picture(o,img,x,y,w,h,rot=0.,a=1.,border=0,shadow=True,crop=None,r=0):
    """paste a picture (array) on the sheet, e.g. a frame of the film; border: white edge like a photograph"""
    import skia
    im=skia.Image.fromarray(np.ascontiguousarray(np.dstack([img,np.full(img.shape[:2],255,np.uint8)])),colorType=skia.kRGBA_8888_ColorType)
    c=o.c;c.save();c.rotate(rot,x+w/2,y+h/2);B=border
    if shadow:
        p=skia.Paint(AntiAlias=True);p.setColor4f(skia.Color4f(.15,.1,.06,.42*a));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,11));c.drawRect(skia.Rect.MakeXYWH(x-B+5,y-B+8,w+2*B,h+2*B),p)
    if B:
        p=skia.Paint(AntiAlias=True);p.setColor4f(skia.Color4f(.975,.965,.93,a));c.drawRect(skia.Rect.MakeXYWH(x-B,y-B,w+2*B,h+2*B),p)
    p=skia.Paint(AntiAlias=True);p.setAlphaf(a);s=crop or (0,0,img.shape[1],img.shape[0])
    c.drawImageRect(im,skia.Rect.MakeXYWH(s[0],s[1],s[2],s[3]),skia.Rect.MakeXYWH(x,y,w,h),skia.SamplingOptions(skia.CubicResampler.Mitchell()),p);c.restore()
def filmframe(n):
    """a finished frame of the film, 1920x804"""
    for d in('/home/user/w/new3','/home/user/w/kept3'):
        for e in('png','jpg'):
            f=f'{d}/{n:05d}.{e}'
            if os.path.exists(f):return np.asarray(Image.open(f).convert('RGB'))
    raise FileNotFoundError(n)
def blendimg(a,b,k):
    if k<=0:return a
    if k>=1:return b
    return (a.astype(np.float32)*(1-k)+b.astype(np.float32)*k+.5).astype(np.uint8)
def maskimg(a,b,m):m=m[...,None].astype(np.float32);return (a.astype(np.float32)*(1-m)+b.astype(np.float32)*m+.5).clip(0,255).astype(np.uint8)
_noise={}
def wetedge(w,h,k,ang=0.,soft=.05,seed=5,blot=.10):
    """a mask 0..1 that spreads over the picture like a wash of water (k 0..1), for turning a drawing into a photograph and back"""
    q=(w,h,seed)
    if q not in _noise:_noise[q]=sheet.fbm(w,h,5,6,seed,.6)
    y,x=np.mgrid[0:h,0:w].astype(np.float32);u=(x/w-.5)*math.cos(ang)+(y/h-.5)*math.sin(ang);L=.5*(abs(math.cos(ang))+abs(math.sin(ang)));u=(u+L)/(2*L)+(_noise[q]-.5)*blot*4
    z=k*(1+2*soft+blot*2.2)-soft-blot*1.1;return np.clip((z-u)/soft,0,1)
# ---------------------------------------------------------------- furniture
def plate(o,t,fig,name,trade,a=1.,dur=None,sub=None):
    """the heading of a sheet. t: seconds since it should start being written"""
    o.title(t,fig,name,trade,a=a)
def number(o,x,y,v,fmt='{:.2f}',size=34,c=VERM,f='b',al='c',a=1.,halo=6):
    s=fmt.format(v).replace('-','−');o.text(x,y,s,size,f,c,a,al,halo=halo)
def tag(o,x,y,s,c=VERM,size=24,f='i',a=1.,k=1.,al='c'):o.text(x,y,s,size,f,c,a,al,k,halo=6)
def vscale(o,x,y0,y1,v0,v1,step,v=None,label=None,w=16,c=INK,size=17,a=1.,k=1.,fmt='{:g}',side='r',pc=VERM):
    """a little upright scale from v0 (at y0) to v1 (at y1), with a pointer at v"""
    if a<=0 or k<=0:return
    kk=ease(k);o.line([(x,y0),(x,y1)],c,1.4,a,kk);n=int(round((v1-v0)/step));sg=1 if side=='r' else -1
    for i in range(n+1):
        q=v0+i*step;y=y0+(y1-y0)*(q-v0)/(v1-v0)
        if i/max(1,n)>kk:break
        o.line([(x,y),(x+sg*w*(1 if i%2==0 else .6),y)],c,1.2,a)
        if i%2==0:o.text(x+sg*(w+7),y+size*.34,fmt.format(q).replace('-','−'),size,'t',c,a,'l' if side=='r' else 'r',halo=4)
    if label:o.text(x,y1-16,label,size+1,'i',c,a,'c',k,halo=4)
    if v is not None:
        y=y0+(y1-y0)*(max(min(v,max(v0,v1)),min(v0,v1))-v0)/(v1-v0);o.poly([(x-2,y),(x-18,y-7),(x-18,y+7)] if side=='r' else [(x+2,y),(x+18,y-7),(x+18,y+7)],pc,a)
def curve(o,x,y,w,h,pts,c=VERM,lw=2.6,k=1.,a=1.,axes=True,xl=None,yl=None,dot=True):
    """a small chart: pts (0..1,0..1) in a box whose lower left corner is x,y"""
    if axes:
        o.line([(x,y-h),(x,y),(x+w,y)],INK,1.5,a)
        if xl:o.text(x+w,y+24,xl,19,'i',INK,a,'r',halo=4)
        if yl:o.text(x-10,y-h+6,yl,19,'i',INK,a,'r',halo=4)
    P=[(x+u*w,y-v*h) for u,v in pts];n=max(2,int(len(P)*k));o.line(P[:n],c,lw,a,curve=len(P)<400)
    if dot and n:o.dot(P[n-1],5,c,a)
    return P[n-1]
def steam(o,x,y,h,t,n=3,c=PENCIL,a=.8,w=2.,k=1.,spread=20):
    """steam as pen curls, rising from (x,y) to a height h"""
    for j in range(n):
        ph=j*2.1;P=[]
        for i in range(29):
            u=i/28;sw=(6+20*u)*math.sin(5.2*u-2.1*t+ph)+8*u*math.sin(2.3*u-1.2*t+ph*1.7);P.append((x+(j-(n-1)/2)*spread+sw,y-u*h))
        o.line(P,c,w,a*(.65+.35*math.sin(t*.9+j*2)),k,k0=.06*(j%2),curve=True)
def cover(img,cam,M=None):return img
