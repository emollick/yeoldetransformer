"""Two word tablets in one place?   EX_NODE=node python oneplace.py [SHOT,SHOT,...]      about 5 minutes for the film
Looks at every second picture for tablets (and the START plate) nearer than 1.2 cm to each other; in the store they hang 2 cm apart. Found the sixteenth word in the slot where the START plate stood."""
import sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import shotlib as SL
def one(i):
    S=SL.Shots();q=S.L[i];o={}
    try:
        if q.get('field') or not q.get('kin'):return q['id'],o
        for j in range(0,max(1,round((q['t1']-q['t0'])*SL.FPS)),2):
            t=q['t0']+(j+.5)/SL.FPS;N=S.kin(q,t)['nodes'];K=[k for k in N if (k.startswith('E.tab.') or k=='A.start') and N[k][2]>-5]
            if len(K)<2:continue
            P=np.array([N[k][:3] for k in K]);D=np.sqrt(((P[:,None]-P[None])**2).sum(-1));D[np.tril_indices(len(K))]=9
            for a,b in zip(*np.where(D<.012)):
                X=S.cam(q,t,N if q.get('follow') else None).px(P[a]);r=o.setdefault((K[a],K[b]),[t,t,0,round(float(D[a,b]),3)]);r[1]=t;r[2]+=int(-100<X[0]<2020 and -100<X[1]<1180)
        return q['id'],o
    finally:S.K.p.kill()
if __name__=='__main__':
    S=SL.Shots();S.K.p.kill();want=sys.argv[1].split(',') if len(sys.argv)>1 else None
    with ProcessPoolExecutor(2) as E:
        for id,o in E.map(one,[i for i,q in enumerate(S.L) if not want or q['id'] in want]):
            for (a,b),r in o.items():print(f'{id:5s} {a} + {b}  {r[0]:.2f} to {r[1]:.2f} s, in view in {r[2]} pictures, {r[3]} m apart',flush=True)
    print('done')
