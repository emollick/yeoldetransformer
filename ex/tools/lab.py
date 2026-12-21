# lab.py OUT COLS W TIME ... : the labels of ex/over.py on the half-size test pictures (frc), as the finished film shows them
import sys,os,glob
sys.path.insert(0,'/home/user/w/ex');os.environ.setdefault('EX_NODE','node')
import numpy as np,cv2
A=sys.argv[1:];sys.argv=['x']
import over
O=over.Over();out,c,Wd=A[0],int(A[1]),int(A[2]);R=[]
for a in A[3:]:
    t=float(a);q=O.S.at(t);j=int(round((t-q['t0'])*24-.5));t=q['t0']+(j+.5)/24;d=[p for p in glob.glob('/home/user/x/v3/frc/'+q['id']+'_*')]
    F=cv2.resize(cv2.imread(f'{d[0]}/{j:05d}.jpg'),(1920,1080),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255;O.draw(F,t)
    im=(np.clip(F,0,1)*255+.5).astype(np.uint8)[...,::-1];im=cv2.resize(im,(Wd,Wd*9//16),interpolation=cv2.INTER_AREA) if Wd<1920 else im.copy();cv2.putText(im,f'{q["id"]} {t:.2f}',(6,im.shape[0]-8),cv2.FONT_HERSHEY_SIMPLEX,.55,(0,255,255),1,cv2.LINE_AA);R.append(im)
while len(R)%c:R.append(np.zeros_like(R[0]))
cv2.imwrite(out,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,91])
