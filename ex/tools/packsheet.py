# packsheet.py OUT COLS W [IDS,..] : the full pictures Moth sent, in film order
import sys,importlib.util,os
A=sys.argv[1:];sys.argv=['x'];sp=importlib.util.spec_from_file_location('n2','/home/user/x/v3/night2.py');n=importlib.util.module_from_spec(sp);sp.loader.exec_module(n)
import numpy as np,cv2
import shotlib as SL
S=SL.Shots();S.K.p.kill();out,c,W=A[0],int(A[1]),int(A[2]);want=A[3].split(',') if len(A)>3 else None;H=W*9//16;L=[]
for q in S.L:
    f='/home/user/x/v2/st/0022_pack/'+S.folder(q)+'.jpg'
    if os.path.exists(f) and(not want or q['id'] in want):
        im=cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_AREA);cv2.putText(im,q['id'],(6,20),cv2.FONT_HERSHEY_SIMPLEX,.6,(0,255,255),1,cv2.LINE_AA);L.append(im)
while len(L)%c:L.append(np.zeros((H,W,3),np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)]),[cv2.IMWRITE_JPEG_QUALITY,88]);print(len(L))
