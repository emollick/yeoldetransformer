"""jump.py FILM [T0 T1] : looks for single pictures that fall out of their row (damaged, out of order, sharper or softer than their neighbours, darker or lighter). One line for each find."""
import sys,json,subprocess
import numpy as np,cv2
A=sys.argv[1];T0,T1=(float(x) for x in sys.argv[2:4]) if len(sys.argv)>3 else (0.,1e9)
w,h=640,360;S=json.load(open('/home/user/w/ex/film.json'))['shots'];cuts={round(s['t0']*24):s['id'] for s in S};cuts[round(S[-1]['t1']*24)]='credits'
c=['ffmpeg','-nostdin','-v','error','-threads','4']+(['-ss',str(T0)] if T0 else [])+['-i',A]+(['-t',str(T1-T0)] if T1<1e9 else [])+['-an','-vf',f'scale={w}:{h}:flags=area,format=gray','-f','rawvideo','-']
p=subprocess.Popen(c,stdout=subprocess.PIPE,stdin=subprocess.DEVNULL);k=round(T0*24);cur='';F=[];n=0;out=[]
def shot(id,k0,F):
    m=len(F)
    if m<5:return
    G=np.stack(F).astype(np.float32);lum=G.mean((1,2));sh=np.array([cv2.Laplacian(g,cv2.CV_32F).std() for g in G])
    r=np.zeros(m)
    for i in range(1,m-1):r[i]=np.abs(2*G[i]-G[i-1]-G[i+1]).mean()/2
    r[0]=r[1];r[-1]=r[-2]
    for i in range(1,m-1):
        a,b=max(0,i-6),min(m,i+7);N=[j for j in range(a,b) if abs(j-i)>1];md=np.median(r[N])
        msg=[]
        if r[i]>3*md+.35:msg.append(f'out of row {r[i]:.2f} (beside it {md:.2f})')
        e=(sh[i-1]+sh[i+1])/2
        if abs(sh[i]-e)/e>.06 and abs(sh[i-1]-sh[i+1])/e<.05:msg.append(f'sharpness {sh[i]/e:.2f}')
        e=(lum[i-1]+lum[i+1])/2
        if abs(lum[i]-e)>.7 and abs(lum[i-1]-lum[i+1])<abs(lum[i]-e):msg.append(f'light {lum[i]-e:+.2f}')
        if msg:out.append((id,i,(k0+i+.5)/24,'; '.join(msg)));print(id.ljust(8),f'picture {i} of {m}, {(k0+i+.5)/24:.2f} s:','; '.join(msg),flush=True)
k0=k
while True:
    b=p.stdout.read(w*h)
    if len(b)<w*h:break
    if k in cuts or not F:
        if F:shot(cur,k0,F)
        F=[];k0=k;cur=cuts.get(k,cur or next((s['id'] for s in S if round(s['t0']*24)<=k<round(s['t1']*24)),'?'))
    F.append(np.frombuffer(b,np.uint8).reshape(h,w));k+=1;n+=1
if F:shot(cur,k0,F)
print(n,'pictures,',len(out),'finds')
