# fr.py FILM OUT COLS W T1 T2 ... : pictures of a film at given seconds, on one sheet
import sys,subprocess,numpy as np,cv2
f,o,c,W=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);T=[]
for a in sys.argv[5:]:
    if ':' in a:
        x,y,s=(float(q) for q in a.split(':'));T+=list(np.arange(x,y,s))
    else:T.append(float(a))
H=W*9//16;R=[]
for t in T:
    b=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',f'{t:.3f}','-i',f,'-frames:v','1','-vf',f'scale={W}:{H}:flags=area,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout
    im=np.frombuffer(b,np.uint8).reshape(H,W,3).copy() if len(b)==W*H*3 else np.zeros((H,W,3),np.uint8);cv2.putText(im,f'{t:.2f}',(6,H-8),cv2.FONT_HERSHEY_SIMPLEX,.55,(0,255,255),1,cv2.LINE_AA);R.append(im)
while len(R)%c:R.append(np.zeros((H,W,3),np.uint8))
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[cv2.IMWRITE_JPEG_QUALITY,90])
