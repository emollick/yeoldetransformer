"""Puts the film together from the rendered pictures: each one calmed with its neighbours (calm.py), a little glow round bright places, the writing (over.py), fades, grain, credits; then ffmpeg.
   python comp.py FR OUT.mp4 [--jobs 6] [--shots A,B] [--t0 s --t1 s] [--kb 5600] [--glow 1] [--holes] [--parts DIR] [--res 1920x1080 --spp 48 --mb 1] [--follow]
Every shot becomes a part of its own first (almost without loss, in DIR); a part is made again only when its pictures, its writing or this file changed. --holes: a missing picture is replaced by the one before it (for looking at).
--follow: runs beside the rendering; takes every shot as soon as all its pictures are there, and joins the film after the last one."""
import os,sys,json,math,time,argparse,hashlib,subprocess
from concurrent.futures import ProcessPoolExecutor,as_completed
import numpy as np,cv2
X=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,X)
FF=os.environ.get('EX_FF','ffmpeg');FPS=24;W,H=1920,1080;NW=dict(creationflags=0x08000000) if os.name=='nt' else {}
sm=lambda x:0. if x<=0 else 1. if x>=1 else x*x*(3-2*x)
_L=np.arange(255*16+1,dtype=np.float32)/(255*16);LIN=np.where(_L<=.04045,_L/12.92,((_L+.055)/1.055)**2.4).astype(np.float32)
_x=np.linspace(0,1,8193);SRGB=np.where(_x<=.0031308,_x*12.92,1.055*_x**(1/2.4)-.055).astype(np.float32)
def srgb(a):
    np.clip(a,0,1,out=a);a*=8192;return SRGB[(a+.5).astype(np.int32)]
def glow(L,k,thr=.10):
    "light that spreads from bright places into the dark beside them, as in a lens: near and far, in linear light; a bright place itself gets no brighter (else white cards burn out). Small copies are enough for the wide parts"
    if k<=0:return L
    y=L.max(2);hi=L*np.clip((y-thr)/(1-thr),0,1)[...,None];o=.30*np.maximum(cv2.GaussianBlur(hi,(0,0),3.)-hi,0);s=cv2.resize(hi,(W//4,H//4),interpolation=cv2.INTER_AREA);h=s.copy();g=.22*np.maximum(cv2.GaussianBlur(s,(0,0),3.5)-h,0)
    s=cv2.resize(s,(W//16,H//16),interpolation=cv2.INTER_AREA);e=.17*cv2.GaussianBlur(s,(0,0),3.75)+.08*cv2.GaussianBlur(s,(0,0),10.6);g+=np.maximum(cv2.resize(e,(W//4,H//4),interpolation=cv2.INTER_CUBIC)-.25*h,0)
    o+=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR);return L+k*o
def tone(x,g=1.65,b=.0015):
    "the whole picture a little lighter, for screens in a bright room: g times as much light in the dark parts, white stays white, black stays black (the first films with this machine, measured: middle grey of a picture 55 of 255, this one without the curve 31)"
    y=x*g;y/=1+(g-1)*x;return y*y/(y+b)
_g=None
def grain(F,n):
    "very fine grain, strongest in the middle greys; it also hides the steps in dark gradients"
    global _g
    if _g is None:
        r=np.random.default_rng(7);_g=[]
        for i in range(6):
            q=r.standard_normal((H+64,W+64)).astype(np.float32);q=cv2.GaussianBlur(q,(0,0),.62);q/=q.std();_g.append(q)
    r=np.random.default_rng(1000+n);q=_g[int(r.integers(6))];y0,x0=int(r.integers(64)),int(r.integers(64));q=q[y0:y0+H,x0:x0+W]
    if r.integers(2):q=q[:,::-1]
    if r.integers(2):q=q[::-1]
    y=F[...,1];s=(.0016+.0068*np.sqrt(np.clip(y,0,1))*(1-.75*np.clip(y,0,1)))*q;F+=s[...,None]
    F*=255;F+=r.random((H,W,1),dtype=np.float32);return np.clip(F,0,255.4).astype(np.uint8)
def whole(p):
    try:
        with open(p,'rb') as f:
            if f.read(2)!=b'\xff\xd8':return False
            f.seek(-2,2);return f.read(2)==b'\xff\xd9'
    except OSError:return False
FADE_IN=(0.,1.1)
def level(t,over):
    "how much light the picture has: from black at the start, to black at the end"
    a=sm((t-FADE_IN[0])/(FADE_IN[1]-FADE_IN[0]));e=over.T_PLATE[1];return a*(1-sm((t-e+.1)/1.45))
GLOW={**{k:.55 for k in('02a','02b','02c','02d','10m','10n','10o','10p','10q','10r')},'F1':2.6,'F2':2.6,'F3':2.4}      # times --glow; less where white cards fill the picture, more for the lights in the landscape
def codec(f):return ['-c:v','libx264','-threads','2','-preset','veryfast','-crf','7','-pix_fmt','yuv420p','-x264-params','keyint=24:colorprim=bt709:transfer=bt709:colormatrix=bt709',f]
VF=['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
def pipe(out):return subprocess.Popen([FF,'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-',*VF,*codec(out)],stdin=subprocess.PIPE,**NW)
def part(q,d,out,g,holes,lim=None,base=None):
    "one shot"
    if base and sig(*SOURCES)!=base:raise RuntimeError('the programs have changed since')
    cv2.setNumThreads(1);import over,calm
    O=over.Over();n=max(1,round((q['t1']-q['t0'])*FPS));n0=round(q['t0']*FPS);p=pipe(out+'.part.mkv');last=None;miss=0;C=calm.Calm(H,W,20. if q.get('field') else 12.);B={}
    def pic(i):
        "picture i of the shot and its key; None where there is none"
        if i not in B:
            f=os.path.join(d,f'{i:05d}.jpg');a=cv2.imread(f) if 0<=i<n and whole(f) else None
            if a is not None and a.shape[:2]!=(H,W):a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
            B[i]=None if a is None else (a,C.key(a))
        return B[i]
    for i in range(n):
        t=q['t0']+(i+.5)/FPS
        if lim and not lim[0]<=t<lim[1]:continue
        z=pic(i)
        if z is None:
            if not holes:p.stdin.close();p.wait();raise RuntimeError(f'picture missing: {d} {i}')
            miss+=1;a=last if last is not None else np.zeros((H,W,3),np.float32)
        else:a=calm.crisp(C(*z,pic(i-1),pic(i+1)))
        last=a;B.pop(i-1,None)
        F=srgb(tone(glow(LIN[(a[...,::-1]*16+.5).astype(np.int32)],g*GLOW.get(q['id'],1.))));O.draw(F,t);k=level(t,over)
        if k<1:F*=k
        p.stdin.write(grain(F,n0+i).tobytes())
    p.stdin.close()
    if p.wait():raise RuntimeError('ffmpeg '+out)
    try:O.S.K.p.kill()
    except Exception:pass
    os.replace(out+'.part.mkv',out);return q['id'],n,miss
def last(out):
    "the credits"
    import over
    p=pipe(out+'.part.mkv');N=round(over.CRED*FPS)
    for i in range(N):F=np.zeros((H,W,3),np.float32);over.credits(F,(i+.5)/FPS);p.stdin.write(grain(F,90000+i).tobytes())
    p.stdin.close();assert p.wait()==0;os.replace(out+'.part.mkv',out);return 'credits',N,0
def sig(*fs):
    h=hashlib.sha1()
    for f in fs:h.update(open(os.path.join(X,f),'rb').read())
    return h.hexdigest()
SOURCES=('over.py','comp.py','calm.py','shotlib.py','kin.mjs','data/tl.json','data/right.json','data/rounds.i16','data/cards.json')
def main():
    A=argparse.ArgumentParser();A.add_argument('fr');A.add_argument('out');A.add_argument('--jobs',type=int,default=6);A.add_argument('--shots',default='');A.add_argument('--t0',type=float);A.add_argument('--t1',type=float);A.add_argument('--kb',type=int,default=5600);A.add_argument('--glow',type=float,default=.45);A.add_argument('--holes',action='store_true');A.add_argument('--parts',default='');A.add_argument('--res',default='1920x1080');A.add_argument('--spp',type=int,default=48);A.add_argument('--mb',type=int,default=1);A.add_argument('--fast',action='store_true');A.add_argument('--follow',action='store_true');a=A.parse_args()
    import over
    P=os.path.abspath(a.parts or os.path.join(os.path.dirname(os.path.abspath(a.fr)),'comp'));os.makedirs(P,exist_ok=True);os.makedirs(os.path.dirname(os.path.abspath(a.out)),exist_ok=True);want=[q for q in a.shots.split(',') if q];lim=(a.t0,a.t1) if a.t0 is not None else None;t0=time.time()
    def plan():
        "what is there: jobs to do now, all parts in order, shots with pictures missing"
        S=over.Shots();S.K.p.kill();L=[q for q in S.L if not want or q['id'] in want];base=sig(*SOURCES);J=[];parts=[];bad=[]
        if lim:L=[q for q in L if q['t1']>lim[0] and q['t0']<lim[1]]
        for q in L:
            d=os.path.join(a.fr,S.folder(q,a.res,a.spp,a.mb));n=max(1,round((q['t1']-q['t0'])*FPS));I=[i for i in range(n) if not lim or lim[0]<=q['t0']+(i+.5)/FPS<lim[1]];st=[]
            for i in I:
                try:e=os.stat(os.path.join(d,f'{i:05d}.jpg'));st.append((e.st_size,int(e.st_mtime)))
                except OSError:st.append(None)
            if None in st:
                bad.append((q['id'],st.count(None),len(st)))
                if not a.holes:continue
            k=hashlib.sha1(json.dumps([q,st,base,a.glow,lim]).encode()).hexdigest()[:10];o=os.path.join(P,f"{q['id']}_{k}.mkv");parts.append(o)
            if not os.path.exists(o):J.append((part,q,d,o,a.glow,a.holes,lim,base))
        if not want and not lim:
            o=os.path.join(P,f'credits_{base[:10]}.mkv');parts.append(o)
            if not os.path.exists(o):J.append((last,o))
        return J,parts,bad
    def make(J):
        "a shot that cannot be made now (a damaged picture, new programs) stays for the next look"
        ok=True
        with ProcessPoolExecutor(a.jobs) as E:
            R=[E.submit(*j) for j in sorted(J,key=lambda j:j[1]['t0']-j[1]['t1'] if j[0] is part else 0)]
            for i,r in enumerate(as_completed(R)):
                try:x=r.result();print(f'{time.time()-t0:6.0f}s',i+1,'of',len(R),*x,flush=True)
                except Exception as e:
                    ok=False;print('NOT MADE',repr(e)[-300:],flush=True)
                    if not a.follow:raise
        return ok
    J,parts,bad=plan()
    while a.follow and (bad or J):
        print(time.strftime('%H:%M'),len(J),'to make,',len(bad),'shots still without all pictures',flush=True)
        if not J or not make(J):time.sleep(120)
        J,parts,bad=plan()
    if bad:print('missing:',bad[:40],flush=True)
    if bad and not a.holes:sys.exit(3)
    print(len(parts),'parts,',len(J),'to make',flush=True)
    if J:make(J)
    keep={os.path.basename(p) for p in parts}
    if not want and not lim:
        for f in os.listdir(P):
            if f.endswith('.mkv') and f not in keep:os.remove(os.path.join(P,f))
    # the pictures are counted anew: the times inside the parts are rounded to milliseconds, and over 143 parts that made one picture come twice and the rest late by one
    ls=os.path.join(P,'list.txt');open(ls,'w').write(''.join("file '%s'\n"%p.replace('\\','/') for p in parts));C=[FF,'-y','-v','error','-f','concat','-safe','0','-i',ls,'-vf','setpts=N/(24*TB)','-r','24'];col=['-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709'];x='aq-mode=3:aq-strength=0.9:deblock=-1,-1:psy-rd=1.0,0.10:colorprim=bt709:transfer=bt709:colormatrix=bt709'
    if a.fast:r=subprocess.run([*C,'-an','-c:v','libx264','-preset','fast','-crf','20',*col,'-movflags','+faststart+write_colr',a.out],**NW).returncode
    else:
        log=os.path.join(P,'two');b=['-an','-c:v','libx264','-preset','slow','-b:v',f'{a.kb}k','-maxrate','16M','-bufsize','32M','-profile:v','high','-level','4.2','-g','72','-x264-params',x,*col,'-passlogfile',log]
        r=subprocess.run([*C,*b,'-pass','1','-f','null','-'],**NW).returncode or subprocess.run([*C,*b,'-pass','2','-movflags','+faststart+write_colr',a.out],**NW).returncode
    print('done',r,round(os.path.getsize(a.out)/1e6,1),'MB',round(time.time()-t0),'s',flush=True);sys.exit(r)
if __name__=='__main__':main()
