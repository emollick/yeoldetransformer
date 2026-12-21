"""samefilm.py NEW.mp4 OLD.mp4 [T0 T1] : picture by picture, is the full-size film the same as the preview? Prints the shots in which pictures differ in content or brightness, and whether a neighbour would fit better (shifted by a picture)."""
import sys,json,subprocess,threading,queue
import numpy as np,cv2
A,B=sys.argv[1:3];T0,T1=(float(x) for x in sys.argv[3:5]) if len(sys.argv)>4 else (0.,1e9)
w,h=320,180;S=json.load(open('/home/user/w/ex/film.json'))['shots']
def rd(f,q):
    c=['ffmpeg','-nostdin','-v','error','-threads','2']+(['-ss',str(T0)] if T0 else [])+['-i',f]+(['-t',str(T1-T0)] if T1<1e9 else [])+['-an','-vf',f'scale={w}:{h}:flags=area,format=gray','-f','rawvideo','-']
    p=subprocess.Popen(c,stdout=subprocess.PIPE,stdin=subprocess.DEVNULL)
    while True:
        b=p.stdout.read(w*h)
        if len(b)<w*h:break
        q.put(cv2.GaussianBlur(np.frombuffer(b,np.uint8).reshape(h,w).astype(np.float32),(0,0),1.))
    q.put(None)
qa,qb=queue.Queue(64),queue.Queue(64);[threading.Thread(target=rd,args=(f,q),daemon=True).start() for f,q in((A,qa),(B,qb))]
like=lambda x,y:float(((x-x.mean())*(y-y.mean())).mean()/(x.std()*y.std()+.3))
R=[];pa=pb=None;k=round(T0*24);na=nb=0
while True:
    a,b=qa.get(),qb.get()
    na+=a is not None;nb+=b is not None
    if a is None or b is None:break
    R.append((k,like(a,b),like(a,pb) if pb is not None else 0.,like(pa,b) if pa is not None else 0.,float(a.mean()),float(b.mean())));pa,pb=a,b;k+=1
print(na,'and',nb,'pictures read');R=np.array(R)
for s in S+[dict(id='credits',t0=S[-1]['t1'],t1=1e9)]:
    a,b=round(s['t0']*24),round(min(s['t1'],1e6)*24);r=R[(R[:,0]>=a)&(R[:,0]<b)]
    if not len(r):continue
    low=r[r[:,1]<.95];sh=r[(np.maximum(r[:,2],r[:,3])>r[:,1]+.02)];d=(r[:,4]+2)/(r[:,5]+2)
    m=[]
    if len(low):m.append(f'{len(low)} of {len(r)} pictures unlike, worst {r[:,1].min():.3f} at {int(r[r[:,1].argmin(),0]-a)}')
    if len(sh):m.append(f'{len(sh)} pictures resemble a neighbour more, first at {int(sh[0,0]-a)}')
    if d.min()<.94 or d.max()>1.07:m.append(f'light {d.min():.2f} to {d.max():.2f}')
    if m:print(s['id'].ljust(5),f"{s['t0']:.2f}",'; '.join(m))
print('middle likeness',round(float(np.median(R[:,1])),4))
