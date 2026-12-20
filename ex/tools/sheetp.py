"a sheet straight from the finished parts, by film time: sheetp.py PARTS OUT.jpg T0 T1 STEP COLS WIDTH"
import sys,os,glob,cv2,numpy as np
sys.path.insert(0,'/home/user/w/ex');os.environ.setdefault('EX_NODE','node')
from shotlib import Shots
P,o=sys.argv[1:3];t0,t1,st=map(float,sys.argv[3:6]);C,W=int(sys.argv[6]),int(sys.argv[7]);S=Shots();S.K.p.kill();R=[];t=t0;cap=None;cur=None
while t<t1:
    q=next((q for q in S.L if q['t0']<=t<q['t1']),None)
    if q is None:break
    f=[x for x in sorted(glob.glob(f"{P}/{q['id']}_*.mkv"),key=os.path.getmtime) if not x.endswith('.part.mkv')]
    if f:
        if cur!=f[-1]:cap=cv2.VideoCapture(f[-1]);cur=f[-1]
        cap.set(cv2.CAP_PROP_POS_FRAMES,int((t-q['t0'])*24));ok,x=cap.read()
    else:ok=False
    x=cv2.resize(x,(W,W*9//16),interpolation=cv2.INTER_AREA) if ok else np.zeros((W*9//16,W,3),np.uint8)
    cv2.rectangle(x,(0,W*9//16-15),(86,W*9//16),(0,0,0),-1);cv2.putText(x,f"{q['id']} {t:.1f}",(3,W*9//16-4),cv2.FONT_HERSHEY_SIMPLEX,.38,(0,230,255),1,cv2.LINE_AA);R.append(x);t+=st
while len(R)%C:R.append(np.zeros_like(R[0]))
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+C]) for i in range(0,len(R),C)]),[1,86]);print(len(R))
