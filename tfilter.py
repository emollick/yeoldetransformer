# tfilter.py A B [--src fin] [--dst fin_tf] [--r 2]   calms the sparkle on thin wires in long shots:
# each frame is averaged with its neighbours after they are moved onto it (optical flow), and only where they agree
import sys,os,argparse
import numpy as np,cv2
A=argparse.ArgumentParser();A.add_argument('a',type=int);A.add_argument('b',type=int);A.add_argument('--src',default='/home/user/w/fin/');A.add_argument('--dst',default='/home/user/w/fin_tf/');A.add_argument('--r',type=int,default=2);A.add_argument('--only',default='');A.add_argument('--q',type=int,default=97);a=A.parse_args()
cv2.setNumThreads(1)
os.makedirs(a.dst,exist_ok=True)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);dis.setFinestScale(1);dis.setUseSpatialPropagation(True)
cache={}
def load(i):
    if i not in cache:
        im=cv2.imread(f'{a.src}/f{i:05d}.jpg');g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
        # shadows are dark in this film: lift them so the flow sees the machine
        g=(255*(g.astype(np.float32)/255)**.6);gb=cv2.GaussianBlur(g,(0,0),1.2).astype(np.uint8)
        cache[i]=(im.astype(np.float32),gb,cv2.GaussianBlur(im.astype(np.float32),(0,0),2.2))
        for j in [j for j in cache if abs(j-i)>2*a.r+1]:del cache[j]
    return cache[i]
H=W=None;gx=gy=None
def filt(i):
    global gx,gy
    im,g,bl=load(i)
    if gx is None:
        h,w=g.shape;gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    acc=im.copy();ws=np.ones(g.shape,np.float32)
    for d in range(-a.r,a.r+1):
        j=i+d
        if d==0 or j<a.a or j>=a.b:continue
        im2,g2,bl2=load(j);fl=dis.calc(g,g2,None)
        wim=cv2.remap(im2,gx+fl[...,0],gy+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        wbl=cv2.remap(bl2,gx+fl[...,0],gy+fl[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        df=np.abs(wbl-bl).max(2);df=cv2.GaussianBlur(df,(0,0),1.5)
        sg=3.0+.06*bl.max(2)            # how much disagreement still counts as the same thing
        k=np.exp(-(df/sg)**2)*(1.0 if abs(d)==1 else .85)
        acc+=wim*k[...,None];ws+=k
    return np.clip(acc/ws[...,None],0,255)
F=[int(x) for x in a.only.split(',')] if a.only else range(a.a,a.b)
for i in F:
    p=f'{a.dst}/f{i:05d}.jpg'
    if os.path.exists(p) and not a.only:continue
    o=filt(i);cv2.imwrite(p+'.part.jpg',o.round().astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,a.q]);os.replace(p+'.part.jpg',p)
print('done',a.a,a.b)
