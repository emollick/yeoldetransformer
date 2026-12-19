"""Calms what the denoiser leaves behind from one picture to the next: where hundreds of thin rods are only two or three dots across it shimmers.
Each picture is mixed with the one before and the one after, both bent onto it first (optical flow), and only where they agree. Parts that start, stop or fall, lamps that go on and cuts stay as they are.
   python calm.py DIR OUT [TOLERANCE]      a folder of pictures, to look at
Measured on eight pictures in a row (shimmer: rms over 6 dots, of 255; in the middle, and in the worst tenth): wide view 03c 1.10 2.76 before, .34 .97 after; landscape F1, the machines, 3.3 5.9 before,
.8 1.5 after with a tolerance of 20. The fine detail this costs, 4 to 6%, `crisp` gives back. Without the look at even movement, falling tablets had a second, sharp word on them."""
import numpy as np,cv2
class Calm:
    def __init__(s,h,w,tol=12.):s.D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);s.C=cv2.createCLAHE(6.,(16,12));s.X,s.Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));s.h,s.w,s.tol=h,w,tol
    def key(s,I):
        "what the movement is looked for in: grey, dark parts lifted"
        return s.C.apply(cv2.cvtColor(I,cv2.COLOR_BGR2GRAY))
    def __call__(s,I,E,before,after):
        "I: the picture (0 to 255), E: its key, before and after: (picture, key) or None; back comes the picture in float"
        N=[n for n in(before,after) if n is not None];a=I.astype(np.float32)
        if not N:return a
        f=[s.D.calc(E,n[1],None) for n in N];S=a.copy();W=np.ones((s.h,s.w),np.float32)
        T=s.tol*(1+.012*np.minimum(cv2.GaussianBlur(a.max(2),(0,0),2.),100.))                                       # how much they may differ: more where it is bright
        A=1. if len(f)<2 else np.exp(-((cv2.GaussianBlur(f[0]+f[1],(0,0),3.)**2).sum(2))/2.5**2)                  # what moves evenly was as far away before as it will be after; what starts, stops or falls was not
        for (J,_),g in zip(N,f):
            u,v=s.X+g[...,0],s.Y+g[...,1];b=cv2.remap(J,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            w=A*np.exp(-(cv2.GaussianBlur(np.abs(b-a).max(2),(0,0),2.)/T)**2)*((u>=0)&(v>=0)&(u<=s.w-1)&(v<=s.h-1));S+=b*w[...,None];W+=w
        return S/W[...,None]
def crisp(a,k=.2,r=.8):
    "a touch sharper"
    return np.clip(a+k*(a-cv2.GaussianBlur(a,(0,0),r)),0,255)
if __name__=='__main__':
    import sys,glob,os
    F=sorted(glob.glob(sys.argv[1]+'/*.jpg'));I=[cv2.imread(f) for f in F];C=Calm(*I[0].shape[:2],*[float(x) for x in sys.argv[3:4]]);P=[(i,C.key(i)) for i in I];os.makedirs(sys.argv[2],exist_ok=True)
    for i,f in enumerate(F):cv2.imwrite(sys.argv[2]+'/'+os.path.basename(f),(crisp(C(*P[i],P[i-1] if i else None,P[i+1] if i+1<len(P) else None))+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,98])
