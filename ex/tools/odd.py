"single odd pictures in the rendered folders: odd.py FR [T0 T1]   a picture that differs from both neighbours while these resemble each other (whole picture, and the worst of 12x7 fields)"
import sys,os,cv2,numpy as np
sys.path.insert(0,'/home/user/w/ex');os.environ.setdefault('EX_NODE','node')
from shotlib import Shots
from concurrent.futures import ProcessPoolExecutor
fr=sys.argv[1];t0=float(sys.argv[2]) if len(sys.argv)>2 else 0;t1=float(sys.argv[3]) if len(sys.argv)>3 else 1e9
def one(a):
    i,d,s0,n=a;F=[os.path.join(d,f'{k:05d}.jpg') for k in range(n)]
    if not all(os.path.exists(f) for f in F):return i,None
    L=[cv2.GaussianBlur(cv2.resize(cv2.imread(f,0),(480,270),interpolation=cv2.INTER_AREA),(0,0),1.2).astype(np.float32) for f in F];o=[]
    B=lambda a,b:cv2.resize(np.abs(a-b),(12,7),interpolation=cv2.INTER_AREA)
    for k in range(1,n-1):
        mi=np.minimum(B(L[k],L[k-1]),B(L[k],L[k+1]));q=B(L[k+1],L[k-1]);x=mi*((mi>2.)&(q<.4*mi));o.append((float((x>0).sum()),float(x.sum()),k,int(x.argmax())))
    return i,[(s0+k/24,k,m,w,p) for m,w,k,p in o]
if __name__=='__main__':
    S=Shots();S.K.p.kill();J=[(q['id'],os.path.join(fr,S.folder(q,'960x540',24,1)),q['t0'],max(1,round((q['t1']-q['t0'])*24))) for q in S.L if q['t1']>t0 and q['t0']<t1];R=[];miss=[]
    with ProcessPoolExecutor(2) as E:
        for i,o in E.map(one,J):
            if o is None:miss.append(i)
            else:R+=[(m,w,i,t,k,p) for t,k,m,w,p in o]
    R.sort(reverse=True)
    for m,w,i,t,k,p in R[:60]:print(f'{i:5s} {t:7.2f} picture {k:4d}  {m:3.0f} fields of 84 odd, most at {p%12},{p//12}  sum {w:6.1f}') if m>=2 else None
    print('not complete:',' '.join(miss))
