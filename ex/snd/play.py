"""A small player for the bank of recorded notes (bank.py, check.py).
   S=Score(seconds); S.n('harp',t,'D4',dur=2,v=.5,pan=0) ...; S.o = stereo sound, 48 kHz.     t in seconds from the start of the score; v 0..1
Every note is a recording of the same instrument at (nearly) the same height, moved by a few half tones at most. Held notes: the even part of the recording is found, made level and gone round in for as long as the note lasts;
strings that hold a chord are several players each, every one with a recording of its own."""
import os,re,math,numpy as np
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
SR=48000;D=os.environ.get('EX_BANK','/home/user/x/smp/bank2')
PC={'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
def M(s):
    if not isinstance(s,str):return s
    m=re.fullmatch(r'([A-G][#b]?)(-?\d)',s);return PC[m[1]]+12*(int(m[2])+1)
def lp(a,f,o=2):return sosfilt(butter(o,f,'low',fs=SR,output='sos'),a,axis=0)
def hp(a,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),a,axis=0)
def smooth(e,n):
    n=max(1,int(n));k=np.hanning(n+2)[1:-1];k/=k.sum();p=np.pad(e,n,mode='edge');return np.convolve(p,k,'same')[n:-n]
HELD={'vlnA','vlaA','celA','basA','clar','afl','bsn','horn'};ONLY=dict(vib='mf',bell='mf',mar='mf')           # the soft takes of these three are mostly room noise
def steady(x):
    "(recording up to the end of its even part, made level; where the even part begins and ends) or None"
    y=x if x.ndim==1 else x.mean(1);h=480;n=(len(y)-1920)//h
    if n<60:return None
    e=np.sqrt(np.convolve(y**2,np.ones(1920)/1920,'valid')[::h][:n]+1e-14);r=np.percentile(e,82);on=np.where(e>.6*r)[0]
    if not len(on):return None
    a=on[0]
    b=a
    while b<n-1 and e[b:b+12].max()>.42*r:b+=1
    if b-a<55:return None                                                     # less than .55 s
    s=smooth(e[a:b],28);g=np.concatenate([np.full(a,r/max(s[0],.5*r)),np.clip(r/s,.4,2.4)]);t=np.arange(len(g))*h+960;N=min(len(x),b*h+960);G=np.interp(np.arange(N),t,g).astype(np.float32)
    z=x[:N]*(G if x.ndim==1 else G[:,None])/r;return z.astype(np.float32),a*h+960,N
def centre(x,f0):
    y=x if x.ndim==1 else x.mean(1);y=y[:SR*2];F=np.abs(np.fft.rfft(y*np.hanning(len(y))))**2;f=np.fft.rfftfreq(len(y),1/SR);F[f<.6*f0]=0;return float((F*f).sum()/F.sum())/f0
class Bank:
    def __init__(s):s.b={}
    def get(s,k):
        if k in s.b:return s.b[k]
        z=np.load(f'{D}/{k}.npz');L=[]
        for q in z.files:
            if q.endswith('_c'):continue
            m,d,st=q.split('_');m=int(m)
            if k in ONLY and d!=ONLY[k]:continue
            x=z[q];c=float(z[q+'_c']);f0=440*2**((m+c-69)/12);x=hp(x,.55*f0).astype(np.float32)
            if k in HELD:
                y=steady(x)
                if y is None:continue
                L.append([m,d,st,y[0],c,y[1],y[2],centre(y[0][y[1]:],f0)])
            else:L.append([m,d,st,x,c,0,len(x),1.])
        if k in HELD:                                                         # a note that is much brighter or duller than its neighbours is left out
            K=[]
            for q in L:
                N=[r[7] for r in L if r[1]==q[1] and abs(r[0]-q[0])<=4];m_=np.median(N)
                if q[7]<m_*1.7 and q[7]>m_/1.9:K.append(q)
            L=K
        s.b[k]=L;return L
BK=Bank()
#      gain, soft filter (Hz) at v=0 and v=1, release, how many players, how far apart they sit, from which v on the loud recordings are used
DEF=dict(harp=(1.,2800,9500,.6,1,0,.5),up=(1.,900,4600,.35,1,0,.5),glass=(.7,3000,8000,.8,1,0,0),vib=(1.05,2200,7000,.6,1,0,0),bell=(.62,4500,14000,1.,1,0,0),mar=(1.,1400,6000,.25,1,0,0),
 vlnP=(1.,1700,7000,.3,2,.25,.5),vlaP=(1.,1700,7000,.3,2,.2,.5),celP=(1.,1400,5500,.35,1,0,.5),basP=(1.15,1000,3500,.4,1,0,.5),
 vlnA=(1.,2300,7000,.6,4,.35,.8),vlaA=(1.,1900,6000,.65,3,.25,.8),celA=(1.,1600,5000,.65,3,.2,.8),basA=(1.,900,3000,.65,2,.1,.8),clar=(1.,2200,7000,.14,1,0,.4),afl=(1.,2600,8000,.16,1,0,.4),bsn=(1.,1600,5000,.14,1,0,.45),horn=(1.,1100,4200,.3,2,.1,.6))
SEAT=dict(harp=-.35,up=.05,glass=.2,vib=.25,bell=.3,mar=-.2,vlnP=-.3,vlaP=.12,celP=.3,basP=.38,vlnA=-.3,vlaA=.1,celA=.3,basA=.38,clar=-.08,afl=-.15,bsn=.12,horn=-.22)
RINGS={'harp','vib','bell','glass'}
def res(x,r,n,i0=0.):
    "x read at r times its speed, n values long"
    p=i0+np.arange(n)*r;i=p.astype(np.int64);f=(p-i).astype(np.float32);i=np.clip(i,1,len(x)-3)
    if x.ndim>1:f=f[:,None]
    a,b,c,d=x[i-1],x[i],x[i+1],x[i+2];return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))         # Hermite
class Score:
    def __init__(s,T,seed=1):s.T=T;s.N=int(T*SR);s.o=np.zeros((s.N,2),np.float32);s.rng=np.random.default_rng(seed);s.last={};s.ev=[]
    def pick(s,k,m,v,i=0):
        L=BK.get(k);th=DEF[k][6];dy='mf' if v>=th else 'pp';C=[q for q in L if q[1]==dy] or L;best=min(abs(q[0]-m) for q in C)
        if best>3:C=L;best=min(abs(q[0]-m) for q in C)
        far=best+(1 if i or DEF[k][4]>1 else 0);C=sorted([q for q in C if abs(q[0]-m)<=far],key=lambda q:(abs(q[0]-m),q[2]));key=(k,m);j=(s.last.get(key,-1)+1)%len(C);s.last[key]=j;return C[j]
    def n(s,k,t,m,dur=1.,v=.5,pan=None,g=1.,att=None,rel=None,cut=None,hum=1.,players=None,bend=0.,swell=None):
        """swell: [(share of the note, loudness), ...] for held notes"""
        m=M(m);G,f0,f1,rl,pl,wd,_=DEF[k];pl=players or pl;pan=SEAT[k] if pan is None else pan;sus=k in HELD;s.ev.append((k,round(t,3),m,round(dur,3),round(v,3)))
        for i in range(pl):
            q=s.pick(k,m,v,i);x=q[3];r=2**((m-q[0]-q[4]+(s.rng.normal(0,.045) if pl>1 else 0.)+bend)/12);tt=max(0.,t+hum*s.rng.normal(0,.005 if pl==1 else .014));rel_=rl if rel is None else rel;need=int((dur+rel_)*SR)
            if sus:
                pk=1.;a,b=q[5],q[6]
                lead=max(0,a-int((.09 if k[-1]=='A' else .05)*SR))                # silence before the attack is cut off
                if (need*r+lead)>b-8:
                    A,B=a+int(.12*(b-a)),b-int(.04*(b-a));c=int(min(.35*SR,.32*(B-A)));w=np.linspace(0,1,c,dtype=np.float32);w=(np.sin(w*math.pi/2),np.cos(w*math.pi/2))
                    if x.ndim>1:w=tuple(e[:,None] for e in w)
                    P=[x[:B]];tot=B
                    while tot<need*r+lead+16:
                        o=int(s.rng.uniform(0,.25*(B-A-c)));Z=x[A+o:B].copy();P[-1]=P[-1].copy();P[-1][-c:]=P[-1][-c:]*w[1]+Z[:c]*w[0];P.append(Z[c:]);tot+=len(Z)-c
                    x=np.concatenate(P)
                n=min(need,int((len(x)-lead-4)/r));z=res(x,r,n,lead)
            else:pk=np.abs(x).max()+1e-6;L=len(x)/r;n=min(int(L)-4,need if(rel is not None or k not in RINGS) else int(L)-4);z=res(x,r,n)
            e=np.ones(n,np.float32);ar=int((.012 if not sus else .10 if k[-1]=='A' else .012)*SR if att is None else att*SR)
            if sus or att:ar=min(n,max(8,ar));e[:ar]*=np.sin(np.linspace(0,math.pi/2,ar,dtype=np.float32))**(2 if ar>4000 else 1)
            j=int(dur*SR)
            if not sus and rel is None and k in RINGS:q_=min(n//3,int(.3*SR));e[-q_:]*=np.linspace(1,0,q_,dtype=np.float32)**1.5
            elif j<n:q_=n-j;e[j:]*=np.cos(np.linspace(0,math.pi/2,q_,dtype=np.float32))**2
            if swell:e*=np.interp(np.arange(n)/max(1,j),[p for p,_ in swell],[l for _,l in swell]).astype(np.float32)
            fd=min(n,int(.02*SR));e[-fd:]*=np.linspace(1,0,fd,dtype=np.float32)
            z=z/pk*(e if z.ndim==1 else e[:,None]);fc=cut or f0*(f1/f0)**max(0,min(1,v));z=lp(z,min(fc*max(1.,2**((m-72)/18)),20000)).astype(np.float32);lev=G*g*(.11 if sus else .34)*v**1.35/pl**.6
            pn=pan+(wd*(2*i/(pl-1)-1) if pl>1 else 0);pn=max(-1,min(1,pn));l,rr=math.cos((pn+1)*math.pi/4),math.sin((pn+1)*math.pi/4)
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
    h=ir(**k);w=np.stack([fftconvolve(a[:,c],h[:,c]) for c in(0,1)],1)[:len(a)];return a+wet*w.astype(np.float32)
