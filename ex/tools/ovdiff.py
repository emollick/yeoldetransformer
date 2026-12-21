# ovdiff.py OLD.py [STEP]: draws the labels of the old and the new over.py on grey, through the whole film; prints when they differ, and stops at an error
import sys,os,importlib.util
sys.path.insert(0,'/home/user/w/ex');os.environ.setdefault('EX_NODE','node')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
OLD=sys.argv[1];ST=float(sys.argv[2]) if len(sys.argv)>2 else .25;sys.argv=['x']
def go(k):
    import over
    s=importlib.util.spec_from_file_location('over_old',OLD);o=importlib.util.module_from_spec(s);s.loader.exec_module(o);A,B=o.Over(),over.Over();r=[]
    n=int(702.318*24)
    for j in range(k,n,max(1,int(ST*24))*4):
        t=(j+.5)/24;q=B.S.at(t)
        j_=int((t-q['t0'])*24);t=q['t0']+(j_+.5)/24
        a=np.full((1080,1920,3),.35,np.float32);b=a.copy();A.draw(a,t);B.draw(b,t);d=float(np.abs(a-b).max())
        if d>1e-6:r.append((round(t,2),q['id'],round(d,3)))
    return r
if __name__=='__main__':
    s=max(1,int(ST*24))
    with ProcessPoolExecutor(4) as P:R=sorted(sum(P.map(go,[s*i for i in range(4)]),[]))
    D={}
    for t,i,d in R:D.setdefault(i,[]).append(t)
    for i,v in D.items():print(i,v[0],'-',v[-1],len(v))
