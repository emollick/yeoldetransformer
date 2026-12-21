# twos.py : shots of the half-size version in which every second picture is only a repeat of the one before
import sys,os
sys.path.insert(0,'/home/user/w/ex')
import numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
def one(id,t0,d):
    F=sorted(f for f in os.listdir(d) if f.endswith('.jpg'));I=[cv2.imread(os.path.join(d,f),cv2.IMREAD_REDUCED_GRAYSCALE_2).astype(np.float32) for f in F];x=np.array([np.abs(I[i]-I[i-1]).mean() for i in range(1,len(I))])
    if len(x)<4:return id,t0,len(F),0,0,0
    o,e=x[0::2],x[1::2];return id,t0,len(F),float(np.median(o)),float(np.median(e)),float(np.median(x))
if __name__=='__main__':
    import shotlib as SL
    S=SL.Shots();S.K.p.kill();J=[]
    for q in S.L:
        d='/home/user/x/v3/frc/'+S.folder(q,'960x540',24,1)
        if q.get('field'):d='/home/user/x/v3/frc/'+q['id']+'_2800fb3c'
        J.append((q['id'],q['t0'],d))
    with ProcessPoolExecutor(4) as E:
        for id,t0,n,o,e,m in E.map(one,*zip(*J)):
            if n>=5 and max(o,e)>.25 and min(o,e)<.45*max(o,e):print(id,round(t0,2),n,'odd',round(o,2),'even',round(e,2))
    print(len(J),'shots')
