"""Looks through the finished shots that Moth has sent (branch explainer-out-moth, r/0022_pack): each one against my test pictures of the same moments, and for single odd pictures.
   python night.py [--local DIR] [--all]      new shots only, unless --all;  results in v3/night/table.json, sheets in v3/night/ (compared with the half-size preview pictures in v3/frc)"""
import sys,os,json,subprocess,re
sys.path.insert(0,'/home/user/w/ex')
import numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
X='/home/user/x/';D=X+'v3/night/';REPO='/home/user/w';A=sys.argv[1:];LOC=A[A.index('--local')+1] if '--local' in A else None;w,h=480,270
def git(*c,b=False):
    r=subprocess.run(['git','-C',REPO,*c],stdout=subprocess.PIPE,stderr=subprocess.PIPE);return r.stdout if b else r.stdout.decode('utf-8','replace')
def frames(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={w}:{h}:flags=area,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL).stdout;return np.frombuffer(r,np.uint8).reshape(-1,h,w,3)
def test(d):
    F=sorted(f for f in os.listdir(d) if f.endswith('.jpg'));return [cv2.resize(cv2.imread(os.path.join(d,f)),(w,h),interpolation=cv2.INTER_AREA) for f in F]
def one(k,v,n,d):
    a=frames(v);G=a.astype(np.float32);R=dict(id=k.split('_')[0],key=k,n=len(a),want=n)
    if len(a)<3:return R
    L=[cv2.GaussianBlur(cv2.cvtColor(g,cv2.COLOR_BGR2GRAY),(0,0),1.5) for g in G];m=np.array([g.mean() for g in L]);dd=np.array([np.abs(L[i]-L[i-1]).mean() for i in range(1,len(L))])
    # a single odd picture differs from both neighbours while these resemble each other
    odd=np.array([min(dd[i-1],dd[i])-np.abs(L[i+1]-L[i-1]).mean() for i in range(1,len(L)-1)]);i=int(odd.argmax())+1;R.update(odd=round(float(odd.max()),2),odd_at=i,flick=round(float(np.abs(np.diff(m,2)).max()),2),flick_at=int(np.abs(np.diff(m,2)).argmax())+1,mean=round(float(m.mean()),1))
    if os.path.isdir(d):
        T=test(d);q=min(len(T),len(L));c=[];b=[]
        for i in range(q):
            t=cv2.GaussianBlur(cv2.cvtColor(T[i],cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.5);x=L[i]-L[i].mean();y=t-t.mean();c.append(float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum()+1e-6)));b.append(float((L[i].mean()+.5)/(t.mean()+.5)))
        c=np.array(c);b=np.array(b);R.update(like=round(float(np.median(c)),3),worst=round(float(c.min()),3),worst_at=int(c.argmin()),light=[round(float(b.min()),3),round(float(np.median(b)),3),round(float(b.max()),3)])
        I=sorted({0,q//2,q-1,R['worst_at'],min(R['odd_at'],q-1)});S=[np.vstack([a[i],T[i]]) for i in I]
        for s,i in zip(S,I):cv2.putText(s,f"{R['id']} {i}",(6,20),cv2.FONT_HERSHEY_SIMPLEX,.6,(0,255,255),1,cv2.LINE_AA)
        cv2.imwrite(D+k+'.jpg',np.hstack(S),[cv2.IMWRITE_JPEG_QUALITY,88])
    return R
def main():
    import shotlib as SL
    S=SL.Shots();S.K.p.kill();N={S.folder(q):max(1,round((q['t1']-q['t0'])*24)) for q in S.L};order=[S.folder(q) for q in S.L];SMALL={S.folder(q):X+'v3/frc/'+S.folder(q,'960x540',24,1) for q in S.L}
    P=D+'table.json';T=json.load(open(P)) if os.path.exists(P) and '--all' not in A else {};os.makedirs(D+'v',exist_ok=True);todo=[]
    if LOC:F={f[:-4]:os.path.join(LOC,f) for f in os.listdir(LOC) if f.endswith('.mp4')}
    else:
        git('fetch','-q','--depth','1','origin','explainer-out-moth');F={os.path.basename(f)[:-4]:f for f in git('ls-tree','-r','--name-only','FETCH_HEAD').split('\n') if f.startswith('r/0022_pack/') and f.endswith('.mp4')};print(git('show','FETCH_HEAD:state.json').replace('\n',''));print(git('show','FETCH_HEAD:r/0022_pack/progress.json')[:90])
    for k,f in F.items():
        if k in T or k not in N:continue
        v=f
        if not LOC:
            v=D+'v/'+k+'.mp4';open(v,'wb').write(git('show','FETCH_HEAD:'+f,b=True))
        todo.append((k,v,N[k],SMALL[k]))
    with ProcessPoolExecutor(4) as E:
        for r in E.map(one,*zip(*todo)) if todo else []:T[r['key']]=r
    json.dump(T,open(P,'w'));print(len(todo),'new shots looked at,',len(T),'of',len(N))
    for k in order:
        r=T.get(k)
        if not r:continue
        f=[]
        if r['n']!=r['want']:f.append(f"{r['n']} pictures instead of {r['want']}")
        if r.get('odd',0)>.6:f.append(f"odd picture {r['odd_at']} ({r['odd']})")
        if r.get('flick',0)>.8:f.append(f"brightness jumps at {r['flick_at']} ({r['flick']})")
        if r.get('worst',1)<.9:f.append(f"unlike the test at {r['worst_at']} ({r['worst']}, middle {r['like']})")
        if 'light' in r and not(.93<r['light'][1]<1.07):f.append(f"light {r['light']}")
        if f:print(r['id'].ljust(5),'; '.join(f))
if __name__=='__main__':main()
