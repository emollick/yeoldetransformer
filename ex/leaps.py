"""Parts that are in one place in one picture and somewhere else in the next, without having been on the way. Worked out from the machine alone, before anything is rendered; a preview made of test pictures cannot show it.
   EX_NODE=node python leaps.py [SHOT,SHOT,...]      about 5 minutes for the film
A line is one moment: how far the machine's own time moves there (a turn has 24 ticks), how many parts, and the ones that go furthest, in dots of the 1920 picture. Movement that is only quick (a pin that drops, a wheel that springs
back) is left out: at the moments between the two pictures the part is on its way. Links and hooks of the chain are left out too, because they all look alike."""
import sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import shotlib as SL
SAME=('G.steam','E.ln.','E.fg.','E.hk.','F.ch','B.ch');FAR=22.
def turned(q,v):
    u=q[:,:3];w=q[:,3:4];v=np.broadcast_to(np.array(v,float),u.shape);t=2*np.cross(u,v);return v+w*t+np.cross(u,t)
def points(N,names):
    "three points of every part, so that turning counts as well"
    A=np.array([N.get(k) or [0,0,-99,0,0,0,1] for k in names],float);return np.stack([A[:,:3],A[:,:3]+turned(A[:,3:7],(.08,0,0)),A[:,:3]+turned(A[:,3:7],(0,0,.08))])
def seen(c,P):
    V=P-c.p;z=V@c.f;ok=z>.05;z=np.where(ok,z,1.);return np.stack([SL.W/2+(V@c.r)/z*c.k,SL.H/2-(V@c.u)/z*c.k],-1),ok
def one(i):
    S=SL.Shots();q=S.L[i];k=q.get('kin') or {};o=[]
    try:
        if q.get('field') or not k or not(isinstance(k.get('mt'),list) or any(isinstance(v,list) for v in (k.get('o') or {}).values())):return q['id'],o
        n=max(1,round((q['t1']-q['t0'])*SL.FPS));names=None;D=[];mt=lambda t:SL.ev(k['mt'],t,'lin') if isinstance(k.get('mt'),list) else 0.
        cam=lambda t,N:S.cam(q,t,N if q.get('follow') else None);inside=lambda X,ok:(np.abs(X[0,:,0]-SL.W/2)<SL.W/2+60)&(np.abs(X[0,:,1]-SL.H/2)<SL.H/2+60)&ok[0]
        for j in range(n):
            t=q['t0']+(j+.5)/SL.FPS;N=S.kin(q,t)['nodes'];names=names or [x for x in N if not x.startswith(SAME)];P=points(N,names)
            if j:c=cam(t,N);(a,oa),(b,ob)=seen(c,last),seen(c,P);D.append(np.where((oa&ob).all(0)&(inside(a,oa)|inside(b,ob)),np.hypot(*(b-a).transpose(2,0,1)).max(0),0))
            last=P
        D=np.array(D) if D else np.zeros((0,len(names)));Z=np.zeros((1,len(names)));A=np.vstack([Z,D[:-1]]) if len(D) else D;B=np.vstack([D[1:],Z]) if len(D) else D
        for j in np.where(((D>FAR)&(np.maximum(A,B)<.3*D)).any(1))[0]:
            w=[x for x in np.argsort(-D[j]) if D[j][x]>FAR and max(A[j][x],B[j][x])<.3*D[j][x]];t=q['t0']+(j+.5)/SL.FPS;X=[]
            for u in np.linspace(t,t+1/SL.FPS,17):N=S.kin(q,float(u))['nodes'];X.append(points(N,[names[x] for x in w]))
            c=cam(t+1/SL.FPS,N);X=[seen(c,x)[0] for x in X];most=np.array([np.hypot(*(b-a).transpose(2,0,1)).max(0) for a,b in zip(X,X[1:])]).max(0)
            w=[(names[x],round(float(D[j][x]))) for x,m in zip(w,most) if m>.6*D[j][x]]
            if w:o.append((t+.5/SL.FPS,mt(t+1/SL.FPS)-mt(t),w))
        return q['id'],o
    finally:
        S.K.p.kill()
if __name__=='__main__':
    S=SL.Shots();S.K.p.kill();want=sys.argv[1].split(',') if len(sys.argv)>1 else None
    with ProcessPoolExecutor(3) as E:
        for id,o in E.map(one,[i for i,q in enumerate(S.L) if not want or q['id'] in want]):
            for t,m,w in o:print(f'{id:5s}{t:8.2f} s   machine {m:+6.2f} ticks   {len(w):3d} parts   '+', '.join(f'{k} {d}' for k,d in w[:6]),flush=True)
