"""A small player for the bank of recorded notes.
   S=Score(seconds); S.n('harp',t,'D4',dur=2,v=.5,pan=0) ...; a=S.mix()     t in seconds from the start of the score; v 0..1
Every note is a recording of the same instrument at (nearly) the same height: moved by at most a few half tones. Strings that hold a chord are three or two players each."""
import os,re,math,numpy as np
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
SR=48000;D=os.environ.get('EX_BANK','/home/user/x/smp/bank2')
PC={'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
def M(s):
    if not isinstance(s,str):return s
    m=re.fullmatch(r'([A-G][#b]?)(-?\d)',s);return PC[m[1]]+12*(int(m[2])+1)
def lp(a,f,o=2):return sosfilt(butter(o,f,'low',fs=SR,output='sos'),a,axis=0)
def hp(a,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),a,axis=0)
class Bank:
    def __init__(s):s.b={}
    def get(s,k):
        if k not in s.b:
            z=np.load(f'{D}/{k}.npz');L=[]
            for q in z.files:
                if q.endswith('_c'):continue
                m,d,st=q.split('_');L.append((int(m),d,st,z[q],float(z[q+'_c'])))
            s.b[k]=L
        return s.b[k]
BK=Bank()
#      gain, soft filter (Hz) at v=0 and v=1, sustained?, release, how many players, pan width, level of pp against mf (dB)
DEF=dict(harp=(1.,2600,9000,0,.5,1,.0),up=(1.,900,4200,0,.35,1,.0),glass=(.8,3000,8000,0,.8,1,.0),vib=(1.,1600,6000,0,.6,1,.0),bell=(.6,3500,12000,0,1.,1,.0),mar=(1.,1200,5000,0,.25,1,.0),
 vlnP=(1.,1500,6000,0,.3,2,.25),vlaP=(1.,1500,6000,0,.3,2,.2),celP=(1.,1300,5000,0,.35,1,.1),basP=(1.,900,3000,0,.4,1,.0),
 vlnA=(1.,2200,7000,1,.55,3,.35),vlaA=(1.,1800,6000,1,.6,2,.25),celA=(1.,1500,5000,1,.6,2,.2),basA=(1.,900,3000,1,.6,1,.0),clar=(1.,2000,7000,1,.18,1,.0),afl=(1.,2500,8000,1,.2,1,.0),bsn=(1.,1500,5000,1,.18,1,.0),horn=(1.,1100,4000,1,.3,2,.1))
SEAT=dict(harp=-.35,up=.05,glass=.2,vib=.25,bell=.3,mar=-.2,vlnP=-.3,vlaP=.12,celP=.3,basP=.38,vlnA=-.3,vlaA=.1,celA=.3,basA=.38,clar=-.08,afl=-.15,bsn=.12,horn=-.22)
def res(x,r,n,i0=0.):
    "x read at r times its speed, n values long"
    p=i0+np.arange(n)*r;i=p.astype(np.int64);f=(p-i).astype(np.float32);i=np.clip(i,1,len(x)-3)
    if x.ndim>1:f=f[:,None]
    a,b,c,d=x[i-1],x[i],x[i+1],x[i+2];return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))         # Hermite
class Score:
    def __init__(s,T,seed=1):s.T=T;s.N=int(T*SR);s.o=np.zeros((s.N,2),np.float32);s.rng=np.random.default_rng(seed);s.last={};s.ev=[]
    def pick(s,k,m,v,i=0):
        L=BK.get(k);dy='mf' if v>=.5 else 'pp';C=[q for q in L if q[1]==dy] or L;best=min(abs(q[0]-m) for q in C)
        if best>4:C=L;best=min(abs(q[0]-m) for q in C)
        C=sorted([q for q in C if abs(q[0]-m)<=best+1],key=lambda q:(abs(q[0]-m),q[2]));key=(k,m)
        j=(s.last.get(key,-1)+1+i)%len(C) if len(C)>1 and abs(C[0][0]-m)==abs(C[-1][0]-m) or i else (s.last.get(key,-1)+1)%max(1,sum(abs(q[0]-m)==best for q in C));s.last[key]=j;return C[j%len(C)]
    def n(s,k,t,m,dur=1.,v=.5,pan=None,g=1.,att=None,rel=None,cut=None,hum=1.,players=None,bend=0.):
        m=M(m);G,f0,f1,sus,rl,pl,wd=DEF[k];pl=players or pl;pan=SEAT[k] if pan is None else pan;s.ev.append((k,round(t,3),m,round(dur,3),round(v,3)))
        for i in range(pl):
            q=s.pick(k,m,v,i);x=q[3];r=2**((m-q[0]-q[4]+(s.rng.normal(0,.035) if pl>1 else 0.)+bend)/12);tt=max(0.,t+hum*s.rng.normal(0,.006 if pl==1 else .012));rel_=rl if rel is None else rel
            pk=np.sqrt(np.mean(x[int(.3*len(x)):int(.8*len(x))]**2))+1e-6 if sus else np.abs(x).max()+1e-6;L=len(x)/r;need=int((dur+rel_)*SR)
            if sus:                                                           # hold: go round in the steady part, with a soft join
                a,b=int(.35*len(x)),int(.78*len(x));y=x
                if need*r>.85*len(x) and b-a>SR*.4:
                    c=int(min(.25*SR,.3*(b-a)));y=[x[:b]];w=np.linspace(0,1,c,dtype=np.float32);w=(np.sin(w*math.pi/2),np.cos(w*math.pi/2))
                    if x.ndim>1:w=tuple(e[:,None] for e in w)
                    lp_=x[a:b].copy();n_=int(need*r/(b-a-c))+2;Y=x[:b].copy()
                    for _ in range(n_):Y=np.concatenate([Y[:-c],Y[-c:]*w[1]+lp_[:c]*w[0],lp_[c:]])
                    y=Y
                n=min(need,int((len(y)-4)/r));z=res(y,r,n)
            else:n=min(need if rel is not None or k in('vlnP','vlaP','celP','mar','up','basP') else int(L)-4,int(L)-4);z=res(x,r,n)
            ring_=not sus and rel is None and k in('harp','vib','bell','glass');e=np.ones(n,np.float32);ar=int((.012 if not sus else .05 if k[-1]=='A' else .008)*SR if att is None else att*SR)
            if sus or att:e[:min(n,ar)]*=np.sin(np.linspace(0,math.pi/2,ar,dtype=np.float32))[:n]**2
            j=int(dur*SR)
            if ring_:q_=min(n//3,int(.3*SR));e[-q_:]*=np.linspace(1,0,q_,dtype=np.float32)**1.5
            elif j<n:q_=n-j;e[j:]*=np.cos(np.linspace(0,math.pi/2,q_,dtype=np.float32))**2
            fd=min(n,int(.02*SR));e[-fd:]*=np.linspace(1,0,fd,dtype=np.float32)
            z=z/pk*(e if z.ndim==1 else e[:,None]);fc=cut or f0*(f1/f0)**max(0,min(1,v));z=lp(z,min(fc*max(1.,2**((m-72)/18)),20000)).astype(np.float32);lev=G*g*(.10 if sus else .34)*v**1.35/pl**.6
            pn=pan+(wd*(2*i/(pl-1)-1)*.5 if pl>1 else 0);pn=max(-1,min(1,pn));l,rr=math.cos((pn+1)*math.pi/4),math.sin((pn+1)*math.pi/4)
            if z.ndim==1:z=np.stack([z*l,z*rr],1)
            else:z=z*np.array([l,rr],np.float32)*1.2
            i0=int(tt*SR);n=min(len(z),s.N-i0)
            if n>0:s.o[i0:i0+n]+=z[:n]*lev
_ir={}
def ir(rt=1.9,pre=.018,bright=1.,seed=5,T=None):
    "the echo of a hall: noise that dies away, high tones sooner"
    k=(rt,pre,bright,seed)
    if k in _ir:return _ir[k]
    T=T or rt*1.3;n=int(T*SR);r=np.random.default_rng(seed);t=np.arange(n)/SR;o=np.zeros((n,2));x=r.standard_normal((n,2))
    for lo,hi,f in((60,250,1.05),(250,1000,1.),(1000,3000,.8*bright),(3000,7000,.52*bright),(7000,14000,.30*bright)):o+=sosfiltfilt(butter(2,(lo,hi),'band',fs=SR,output='sos'),x,axis=0)*np.exp(-6.91*t/(rt*f))[:,None]
    o*=np.minimum(1,t/.03)[:,None]
    for i in range(14):d=int((.006+.05*r.random()**1.3)*SR);o[d,r.integers(2)]+=(.9-.05*i)*r.choice([-1,1])*o.std()*14
    o/=np.sqrt((o**2).sum(0).mean());o=np.concatenate([np.zeros((int(pre*SR),2)),o]);_ir[k]=o.astype(np.float32);return _ir[k]
def reverb(a,wet=.25,**k):
    h=ir(**k);w=np.stack([fftconvolve(a[:,c],h[:,c]) for c in(0,1)],1)[:len(a)];x=a[:,::-1]*.0;return a+wet*w.astype(np.float32)+x
