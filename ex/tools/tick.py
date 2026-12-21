# tick.py T0 T1 [STEP]: draws the labels between two times on grey, to find errors and jumps (largest change from one picture to the next)
import sys,os
sys.path.insert(0,'/home/user/w/ex');os.environ.setdefault('EX_NODE','node')
import numpy as np
A=[float(x) for x in sys.argv[1:]];sys.argv=['x']
import over
O=over.Over();p=None;q0=None
for j in range(int(A[0]*24),int(A[1]*24),int(A[2]) if len(A)>2 else 1):
    q=O.S.at((j+.5)/24);k=int(((j+.5)/24-q['t0'])*24);t=q['t0']+(k+.5)/24;F=np.full((1080,1920,3),.35,np.float32);O.draw(F,t);F=F[::4,::4].mean(2)
    if p is not None and q['id']==q0:
        d=np.abs(F-p);m=float((d>.12).mean()*100)
        if m>.6:print(f'{q["id"]} {t:.3f} {m:.2f}% of the picture changed')
    p=F;q0=q['id']
print('ok')
