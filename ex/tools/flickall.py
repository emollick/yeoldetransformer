# flickall.py [IDS] : brightness from picture to picture, full size against the half-size test pictures; and likeness per picture. Only what differs is printed.
import sys,importlib.util
A=sys.argv[1:];sys.argv=['x'];sp=importlib.util.spec_from_file_location('n2','/home/user/x/v3/night2.py');n=importlib.util.module_from_spec(sp);sp.loader.exec_module(n)
import numpy as np,cv2,os,json
from concurrent.futures import ProcessPoolExecutor
import shotlib as SL
W=A[0].split(',') if A else None
def g(x):return cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.5)
def one(id,t0,f,d):
    v=n.frames(f);T=n.test(d);q=min(len(v),len(T));a=np.array([v[i].mean() for i in range(q)],float);b=np.array([T[i].mean() for i in range(q)],float);da,db=np.diff(a),np.diff(b);e=np.abs(da-db)
    c=[]
    for i in range(q):
        x=g(v[i]);y=g(T[i]);x=x-x.mean();y=y-y.mean();c.append(float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum()+1e-6)))
    c=np.array(c);i=int(e.argmax()) if len(e) else 0;return id,t0,q,(len(v),len(T)),round(float(e.max()),2) if len(e) else 0,i+1,round(float(np.median(c)),3),[(int(j),round(float(c[j]),3)) for j in np.where(c<.93)[0]][:12],(round(float((a/b).min()),3),round(float((a/b).max()),3))
if __name__=='__main__':
    S=SL.Shots();S.K.p.kill();J=[]
    for q in S.L:
        f='/home/user/x/v2/st/0022_pack/'+S.folder(q)+'.mp4'
        if os.path.exists(f) and(not W or q['id'] in W):J.append((q['id'],q['t0'],f,'/home/user/x/v3/frc/'+(q['id']+'_2800fb3c' if q.get('field') else S.folder(q,'960x540',24,1))))
    with ProcessPoolExecutor(4) as E:
        for r in E.map(one,*zip(*J)):
            bad=[]
            if r[3][0]!=r[3][1]:bad.append(f'{r[3][0]} pictures, test {r[3][1]}')
            if r[4]>.8:bad.append(f'brightness step differs by {r[4]} at {r[5]}')
            if r[7]:bad.append(f'unlike {r[7]} (middle {r[6]})')
            if r[8][0]<.93 or r[8][1]>1.08:bad.append(f'light {r[8]}')
            if bad:print(r[0].ljust(5),'; '.join(bad))
    print(len(J),'shots compared')
