# strip.py OUT ID FROM TO STEP COLS W : consecutive pictures of a finished full-size shot (small film from Moth)
import sys,importlib.util
A=sys.argv[1:];sys.argv=['x'];sp=importlib.util.spec_from_file_location('n2','/home/user/x/v3/night2.py');n=importlib.util.module_from_spec(sp);sp.loader.exec_module(n)
import numpy as np,cv2,os,subprocess
import shotlib as SL
S=SL.Shots();S.K.p.kill();out,id,a,b,st,c,W=A[0],A[1],int(A[2]),int(A[3]),int(A[4]),int(A[5]),int(A[6]);q=[s for s in S.L if s['id']==id][0];k=S.folder(q);H=W*9//16
r=subprocess.run(['ffmpeg','-v','error','-i','/home/user/x/v2/st/0022_pack/'+k+'.mp4','-vf',f'scale={W}:{H}:flags=area,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL).stdout;v=np.frombuffer(r,np.uint8).reshape(-1,H,W,3)
I=[i for i in range(a,min(b,len(v)),st)];R=[]
for i in range(0,len(I),c):
    row=[]
    for j in I[i:i+c]:
        f=v[j].copy();cv2.putText(f,f"{id} {j} {q['t0']+(j+.5)/24:.2f}",(6,18),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,255,255),1,cv2.LINE_AA);row.append(f)
    while len(row)<c:row.append(np.zeros((H,W,3),np.uint8))
    R.append(np.hstack(row))
cv2.imwrite(out,np.vstack(R),[cv2.IMWRITE_JPEG_QUALITY,88])
