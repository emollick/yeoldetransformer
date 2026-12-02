# run.py : look at scenes and render them.  Always:  LD_LIBRARY_PATH=/home/user/w/mk/stub nice -n 5 /home/user/w/ve2/bin/python /home/user/w/mk/run.py ...
#   info  s06                     lengths and cue times
#   still s06 3.2 [out.png] [-w 1920]      one frame (seconds)
#   strip s06 [n] [-w 640] [-a 0 -b 8]     contact sheet of n frames -> prev/s06_strip.png
#   prev  s06 [-w 640] [-fps 12]           small movie with the narration -> prev/s06.mp4
#   final s06 [-a frame0 -b frame1]        full size, in pieces of 48 frames -> parts/s06_00000.mkv (skips pieces that exist)
import sys,os,subprocess,argparse,time
sys.path.insert(0,'/home/user/w/mk')
from kit import *
p=argparse.ArgumentParser();p.add_argument('cmd');p.add_argument('scene');p.add_argument('rest',nargs='*');p.add_argument('-w',type=int);p.add_argument('-a',type=float);p.add_argument('-b',type=float);p.add_argument('-fps',type=int,default=12);p.add_argument('-j',type=int,default=2);p.add_argument('-ss',type=int)
a=p.parse_args();os.makedirs(H+'/prev',exist_ok=True);os.makedirs(H+'/parts',exist_ok=True)
m=load(a.scene);ID=m.ID
W={'still':1920,'strip':640,'prev':640,'final':1920,'info':320}[a.cmd];W=a.w or W;HH=W*9//16
x=Ctx(m,W,HH,a.ss or getattr(m,'SS',2),a.j)
if a.cmd=='info':
    print(ID,'seconds %.2f frames %d'%(x.dur,x.nf))
    for n in x.order:
        L=x.L[n];print(n,'%.2f to %.2f'%(L['t0'],L['t1']),' '.join('%s@%.2f'%(w,L['t0']+s) for w,s,e in L['words']))
    sys.exit()
if hasattr(m,'setup'):m.setup(x)
def fr(t):
    im=m.frame(x,t);return im[...,:3]
if a.cmd=='still':
    t=float(a.rest[0]);o=a.rest[1] if len(a.rest)>1 else f'{H}/prev/{ID}_{t:.2f}.png';t0=time.time();Image.fromarray(fr(t)).save(o);print(o,'%.1f s'%(time.time()-t0),flush=True)
elif a.cmd=='strip':
    n=int(a.rest[0]) if a.rest else 12;t0=a.a or 0;t1=a.b if a.b is not None else x.dur-1/FPS;cols=3 if n<=6 else 4;rows=-(-n//cols);S=Image.new('RGB',(cols*W,rows*(HH+22)),(30,30,30))
    from PIL import ImageDraw
    D=ImageDraw.Draw(S);q=time.time()
    for i in range(n):
        t=t0+(t1-t0)*(i/(n-1) if n>1 else 0);im=Image.fromarray(fr(t));X,Y=(i%cols)*W,(i//cols)*(HH+22);S.paste(im,(X,Y+22));D.text((X+8,Y+5),f'{ID}  {t:.2f} s',fill=(255,255,255))
    o=f'{H}/prev/{ID}_strip.png';S.save(o);print(o,S.size,'%.1f s a frame'%((time.time()-q)/n))
elif a.cmd=='prev':
    au=[];
    n=int(x.dur*a.fps);cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(a.fps),'-i','-']
    inp=[];fl=[]
    for i,nn in enumerate(x.order):
        f=x.L[nn].get('file')
        if f:inp+=['-i',f];fl.append((i,x.L[nn]['t0']))
    flt=''.join(f'[{k+1}:a]adelay={int(t*1000)}|{int(t*1000)}[a{k}];' for k,(i,t) in enumerate(fl))
    if fl:flt+=''.join(f'[a{k}]' for k in range(len(fl)))+f'amix=inputs={len(fl)}:normalize=0[o]'
    o=f'{H}/prev/{ID}.mp4';cmd+=inp+((['-filter_complex',flt,'-map','0:v','-map','[o]','-c:a','aac']) if fl else [])+['-t','%.3f'%x.dur,'-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p',o]
    P=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(n):P.stdin.write(fr(i/a.fps).tobytes())
    P.stdin.close();P.wait();print(o)
elif a.cmd=='final':
    A=int(a.a or 0);B=int(a.b) if a.b is not None else x.nf;N=48
    for c in range(0,x.nf,N):
        if c<A or c>=B:continue
        o=f'{H}/parts/{ID}_{c:05d}.mkv'
        if os.path.exists(o):continue
        e=min(c+N,x.nf);q=time.time();P=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-qp','8','-preset','veryfast','-pix_fmt','yuv444p',o+'.part.mkv'],stdin=subprocess.PIPE)
        for f in range(c,e):P.stdin.write(fr(f/FPS).tobytes())
        P.stdin.close()
        if P.wait()==0:os.rename(o+'.part.mkv',o)
        print(ID,c,e,'%.2f s a frame'%((time.time()-q)/(e-c)),flush=True)
