"""A quick look at pictures that are being rendered: the film as far as it is there, small, without writing and without calming.
   python peek.py FR OUT.mp4 [--shots A,B | --t0 s --t1 s] [--res 960x540 --spp 24 --mb 1] [--w 960] [--kb 900] [--clean 1: without the shot's name in the corner]      a missing picture is replaced by the one before it; the shot's name and the time stand in the corner"""
import os,sys,argparse,subprocess
X=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,X)
from shotlib import Shots
A=argparse.ArgumentParser();A.add_argument('fr');A.add_argument('out');A.add_argument('--shots',default='');A.add_argument('--clean',type=int,default=0);A.add_argument('--t0',type=float,default=0.);A.add_argument('--t1',type=float,default=1e9);A.add_argument('--res',default='960x540');A.add_argument('--spp',type=int,default=24);A.add_argument('--mb',type=int,default=1);A.add_argument('--w',type=int,default=960);A.add_argument('--kb',type=int,default=900);a=A.parse_args()
import numpy as np,cv2
FF=os.environ.get('EX_FF','ffmpeg');w=a.w;h=w*9//16;want=a.shots.split(',') if a.shots else None;os.makedirs(os.path.dirname(os.path.abspath(a.out)),exist_ok=True)
S=Shots();L=[q for q in S.L if (not want or q['id'] in want) and q['t1']>a.t0 and q['t0']<a.t1];p=None;last=np.zeros((h,w,3),np.uint8);n=m=0
p=subprocess.Popen([FF,'-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','24','-i','-','-c:v','libx264','-threads','2','-preset','fast','-b:v',f'{a.kb}k','-maxrate',f'{a.kb*2}k','-bufsize',f'{a.kb*3}k','-pix_fmt','yuv420p','-movflags','+faststart',a.out],stdin=subprocess.PIPE,**(dict(creationflags=0x08000000) if os.name=='nt' else {}))
for q in L:
    d=os.path.join(a.fr,S.folder(q,a.res,a.spp,a.mb));k=max(1,round((q['t1']-q['t0'])*24));c=0
    for i in range(k):
        f=os.path.join(d,f'{i:05d}.jpg');z=cv2.imread(f) if os.path.exists(f) else None;n+=1
        if z is not None:last=cv2.resize(z,(w,h),interpolation=cv2.INTER_AREA) if z.shape[1]!=w else z
        else:m+=1;c+=1
        y=last.copy()
        if not a.clean:cv2.putText(y,f"{q['id']} {q['t0']+i/24:.2f}",(8,h-10),cv2.FONT_HERSHEY_SIMPLEX,.45,(120,200,255),1,cv2.LINE_AA)
        p.stdin.write(y.tobytes())
    print(q['id'],k,'pictures,',c,'missing',flush=True)
p.stdin.close();p.wait();S.K.p.kill();print(n,'pictures,',m,'missing',os.path.getsize(a.out)//1024,'KB')
