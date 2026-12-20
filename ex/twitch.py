"""Parts that are somewhere else in one single picture and back in the next: a twitch of a few dots that nobody can name but everybody sees. leaps.py misses them because they are small. Worked out from the machine alone.
   EX_NODE=node python twitch.py [SHOT,SHOT,...] [--far 4]      about 5 minutes for the film
A line is one picture: the machine's own time before, in and after it (a turn has 24 ticks), how many parts, and the ones that go furthest, in dots of the 1920 picture. The usual cause: the machine's time is set back a little where one way of
running ends and the next begins (06e: from 126.45 to 126.35, and the ring was still turning at 126.35)."""
import sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import shotlib as SL
from leaps import points,seen,SAME
FAR=float(sys.argv[sys.argv.index('--far')+1]) if '--far' in sys.argv else 4.
def one(i):
    S=SL.Shots();q=S.L[i];k=q.get('kin') or {};o=[]
    try:
        if q.get('field') or not k or not(isinstance(k.get('mt'),list) or any(isinstance(v,list) for v in (k.get('o') or {}).values())):return q['id'],o
        n=max(1,round((q['t1']-q['t0'])*SL.FPS));names=None;mt=lambda t:SL.ev(k['mt'],t,'lin') if isinstance(k.get('mt'),list) else (k.get('mt') or 0.)
        P=[];C=[]
        for j in range(n):
            t=q['t0']+(j+.5)/SL.FPS;N=S.kin(q,t)['nodes'];names=names or [x for x in N if not x.startswith(SAME)];P.append(points(N,names));C.append(S.cam(q,t,N if q.get('follow') else None))
        for j in range(1,n-1):
            (a,oa),(b,ob),(c,oc)=[seen(C[j],P[x]) for x in(j-1,j,j+1)];ok=(oa&ob&oc).all(0)&(np.abs(b[0,:,0]-SL.W/2)<SL.W/2+20)&(np.abs(b[0,:,1]-SL.H/2)<SL.H/2+20)
            R=lambda u,v:np.linalg.norm((P[u][1]-P[u][0])-(P[v][1]-P[v][0]),axis=-1)+np.linalg.norm((P[u][2]-P[u][0])-(P[v][2]-P[v][0]),axis=-1)<.055      # turned by less than about 40 degrees; a roller that spins fast looks the same all the time
            D=lambda u,v,r:np.where(r,np.hypot(*(u-v).transpose(2,0,1)).max(0),np.hypot(*(u-v)[0].T))
            r=R(j-1,j)&R(j,j+1);m=np.minimum(D(a,b,r),D(b,c,r));z=D(a,c,r);h=np.where(ok&(m>FAR)&(z<.4*m))[0]
            if len(h):
                h=h[np.argsort(-m[h])];t=q['t0']+(j+.5)/SL.FPS;o.append((t,j,[mt(t+x/SL.FPS) for x in(-1,0,1)],[(names[x],round(float(m[x]),1)) for x in h]))
        return q['id'],o
    finally:
        S.K.p.kill()
if __name__=='__main__':
    S=SL.Shots();S.K.p.kill();w=[x for x in sys.argv[1:] if not x.startswith('--') and not x.replace('.','').isdigit()];want=w[0].split(',') if w else None
    with ProcessPoolExecutor(2) as E:
        for id,o in E.map(one,[i for i,q in enumerate(S.L) if not want or q['id'] in want]):
            for t,j,m,w in o:print(f'{id:5s}{t:8.2f} s  picture {j:4d}   machine {m[0]:.3f} {m[1]:.3f} {m[2]:.3f}   {len(w):3d} parts   '+', '.join(f'{k} {d}' for k,d in w[:6]),flush=True)
    print('done')
