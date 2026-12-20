"""A small orchestra out of recorded notes (bank.py).
   S=Score(seconds); S.n('harp',t,'D4',2,.5) one note at t (seconds), 2 s long, loudness 0..1; S.leg('vlnS',[(t,dur,'E5'),...],.4) a phrase in one breath: the notes run into each other; S.o dry sound, S.s what goes to the hall, 48 kHz stereo.
Bowed and blown notes are whole recorded notes of 5 to 15 s, played as they are: nothing is gone round in. A longer note gets a second bow."""
import os,re,math,json,numpy as np
from scipy.signal import fftconvolve,butter,sosfilt
SR=48000;D=os.environ.get('EX_BANK','/home/user/x/smp/bank3')
PC={'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
def M(s):
    if not isinstance(s,str):return s
    m=re.fullmatch(r'([A-G][#b]?)(-?\d)',s);return PC[m[1]]+12*(int(m[2])+1)
def lp(a,f,o=2):return sosfilt(butter(o,min(f,SR*.45),'low',fs=SR,output='sos'),a,axis=0)
HELD={'vlnA','vlaA','celA','basA','vlnT','vlaT','celT','vlnS','flu','flv','obo','clar','bsn','bsnN','horn','org','orgP','tbn','tuba','timpR'}
RINGS={'harp','vib','bell','bell2','tub','glass','timp','cym'}   # they ring until they're quiet
#      loudness dB, seat -1..1, how much goes to the hall, low-pass (Hz) at v=.1 and v=.5 (above: open), release s
DEF=dict(harp=(0,-.38,.9,5000,16000,.6),up=(0,.06,.8,2600,12000,.45),glass=(-5,.2,1.2,5000,12000,.8),vib=(0,.24,.9,3500,12000,.7),bell=(-7,.32,1.1,8000,16000,1.),bell2=(-7,.32,1.1,8000,16000,1.),mar=(-1,-.2,.8,3500,14000,.25),mar2=(-1,-.2,.8,3500,14000,.25),xyl=(-5,-.1,.9,6000,16000,.2),tub=(-4,.35,1.3,4000,12000,2.),
 vlnP=(-1,-.32,.9,4500,15000,.3),vlaP=(-1,.12,.9,4000,14000,.3),celP=(0,.32,.9,3500,12000,.35),basP=(2,.4,.8,2500,9000,.45),vlnK=(-2,-.32,1.,4500,15000,.18),vlaK=(-2,.12,1.,4000,14000,.18),celK=(-1,.32,1.,3500,12000,.2),basK=(1,.4,.9,2500,9000,.25),
 vlnA=(0,-.34,1.2,4000,14000,.7),vlaA=(0,.12,1.2,3500,13000,.7),celA=(0,.33,1.2,3000,12000,.75),basA=(2,.4,1.1,2000,8000,.8),vlnT=(-2,-.34,1.3,4500,14000,.7),vlaT=(-2,.12,1.3,4000,13000,.7),celT=(-1,.33,1.3,3500,12000,.7),vlnS=(1,-.2,1.1,5000,15000,.5),
 flu=(1,-.12,1.2,6000,16000,.3),flv=(1,-.12,1.2,6000,16000,.3),obo=(-1,.04,1.2,5000,16000,.25),clar=(1,.1,1.2,4000,14000,.25),bsn=(0,.2,1.2,3500,12000,.25),bsnN=(0,.2,1.2,3500,12000,.25),horn=(-1,-.24,1.6,2200,9000,.4),
 clarK=(0,.1,1.2,4000,14000,.12),bsnK=(0,.2,1.2,3500,12000,.12),fluK=(0,-.12,1.2,6000,16000,.12),oboK=(-2,.04,1.2,5000,16000,.12),hornK=(-1,-.24,1.6,2500,9000,.15),org=(-2,0,1.4,2500,9000,.7),orgP=(2,0,1.3,1500,5000,.9),timp=(2,.1,1.5,1500,8000,.6),timpR=(1,.1,1.5,1500,7000,.8),tbn=(-1,.3,1.5,2000,8000,.4),tuba=(0,.36,1.4,1500,6000,.45),cym=(-4,-.15,1.4,9000,16000,.8))
def out(n,p=1.5):return np.maximum(0,np.cos(np.linspace(0,1,n,dtype=np.float32)*math.pi/2))**p
def smooth(e,n):
    n=max(1,int(n));k=np.hanning(n+2)[1:-1];k/=k.sum();return np.convolve(np.pad(e,n,mode='edge'),k,'same')[n:-n]
class Bank:
    def __init__(s):s.b={}
    def get(s,k):
        if k in s.b:return s.b[k]
        J=json.load(open(f'{D}/{k}.json'));z=np.load(f'{D}/{k}.npz')
        for i,q in enumerate(J):
            x=z[f'n{i}'].astype(np.float32)*(q['pk']/32767)
            if k in HELD:                                                     # half of what the note swells and fades by itself is evened out
                h=480;y=x.mean(1);n=len(y)//h;e=np.sqrt((y[:n*h].reshape(n,h)**2).mean(1)+1e-12);e=smooth(e,24);a=int(q['at']*SR/h);r=np.percentile(e,80);g=np.clip((r/np.maximum(e,1e-6))**.5,.6,1.6);g[:a]=g[min(a,n-1)] if a<n else 1.;x=x*np.interp(np.arange(len(x)),np.arange(n)*h+h/2,g)[:,None].astype(np.float32)
            q['x']=x
        s.b[k]=J;return J
BK=Bank()
def res(x,p):
    "x read at the places p"
    i=p.astype(np.int64);f=(p-i).astype(np.float32)[:,None];ok=(i>=1)&(i<len(x)-3);i=np.clip(i,1,len(x)-3);a,b,c,d=x[i-1],x[i],x[i+1],x[i+2];return (b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a))))*ok[:,None]
db=lambda v:26*math.log10(max(v,.02))
class Score:
    def __init__(s,T,seed=1):s.N=int(T*SR);s.o=np.zeros((s.N,2),np.float32);s.s=np.zeros((s.N,2),np.float32);s.rng=np.random.default_rng(seed);s.last={};s.ev=[]
    def pick(s,k,m,v):
        L=BK.get(k);ly=sorted({q['dy'] for q in L});want=(0 if v<.42 else 2) if len(ly)<3 else (0 if v<.27 else 1 if v<.52 else 2)
        def cand(dy):
            C=[q for q in L if q['dy']==dy] or L;b=min(abs(q['m']-m) for q in C);return b,[q for q in C if abs(q['m']-m)<=b+(1 if b<2 else 0)]
        dy=min(ly,key=lambda d:(cand(d)[0]>2.5,abs(d-want)));b,C=cand(dy);N=[q for q in C if abs(q['m']-m)<=b];C=N if len(N)>1 else C
        C=sorted(C,key=lambda q:(abs(q['m']-m),q['rr'],q['m']));j=(s.last.get((k,m),int(s.rng.integers(9)))+1)%len(C);s.last[(k,m)]=j;return C[j]
    def put(s,y,t,k,v,pan,g,cut,send=1.):
        G,seat,hall,f0,f1,_=DEF[k];pan=seat if pan is None else pan;f=cut or (f0*(f1/f0)**min(1.,max(0.,(v-.1)/.4)));y=lp(y,f) if f<15500 else y
        mid=y.mean(1,keepdims=True);y=mid+(y-mid)*.8;a=(pan+1)*math.pi/4;y=y*np.array([math.cos(a),math.sin(a)],np.float32)*1.25*10**((G+db(v))/20)*g;i=int(max(0,t)*SR);e=min(s.N-i,len(y))
        if e>0:s.o[i:i+e]+=y[:e];s.s[i:i+e]+=y[:e]*hall*send
    def held(s,k,m,need,v,off=None,att=None,bend=0.,glide=None):
        "need seconds of a bowed or blown note; off None: from its own beginning"
        q=s.pick(k,m,v);r=2**((m-q['m']-q['c']+bend)/12);x=q['x'];n=int(need*SR);st=(max(0.,q['at']-att) if att is not None else 0.) if off is None else min(q['at']+off,max(0.,q['end']-need*r-.1));st=max(0.,st)
        if glide:t=np.arange(n)/SR;R=r*2**(glide*np.exp(-t/.022)/12);p=st*SR+np.cumsum(R)
        else:p=st*SR+np.arange(n)*r
        y=res(x,p);room=(q['end']-st)/r
        if need>room+.3:                                                      # a second bow
            xf=.7;c=max(.8,room-xf-.1);z=s.held(k,m,need-c,v,off=.15,bend=bend);a,b=int(c*SR),int((c+xf)*SR);b=min(b,n);w=np.linspace(0,1,b-a,dtype=np.float32)[:,None];y[a:b]=y[a:b]*np.cos(w*math.pi/2)+z[:b-a]*np.sin(w*math.pi/2);q=z[b-a:b-a+n-b];y[b:b+len(q)]=q;y[b+len(q):]=0
        return y
    def n(s,k,t,m,dur=1.,v=.5,pan=None,g=1.,att=None,rel=None,cut=None,hum=1.,bend=0.,swell=None,send=1.,**_):
        "swell: [(share of the note, loudness), ...] for held notes"
        m=M(m);rl=DEF[k][5] if rel is None else rel;s.ev.append((k,round(t,3),m,round(dur,3),round(v,3),-1 if rel is None else rel));tt=t+hum*float(s.rng.normal(0,.006 if k not in HELD else .012))
        if k in HELD:
            at=.35 if att is None else att;y=s.held(k,m,dur+rl,v,att=at,bend=bend);nn=len(y);e=np.ones(nn,np.float32);a=min(len(y),max(8,int(min(at,.8*dur)*SR)));w=np.linspace(0,1,a,dtype=np.float32);e[:a]=np.maximum(0,np.sin(w*math.pi/2))**(1.4 if at>.12 else 1.);b=min(len(y),max(8,int(rl*SR)));e[-b:]*=out(b)
            if swell:e*=np.interp(np.arange(nn)/(dur*SR),[c[0] for c in swell],[c[1] for c in swell]).astype(np.float32)
            y=y*e[:,None];tt-=.35*min(at,.5)                                    # a slow beginning starts a little before the beat
        else:
            q=s.pick(k,m,v);r=2**((m-q['m']-q['c']+bend)/12);full=len(q['x'])/SR/r;L=full if k in RINGS and rel is None else min(full,dur+rl);y=res(q['x'],np.arange(int(L*SR))*r);tt-=.006
            if L<full-.02:b=min(len(y)-1,int(rl*SR));y[-b:]*=out(b,1.6)[:,None]
        s.put(y,tt,k,v,pan,g,cut,send)
    def leg(s,k,L,v=.35,arc=((0,.75),(.55,1.),(1,.7)),pan=None,att=.12,rel=None,cut=None,xf=.075,g=1.,send=1.,dip=.18):
        "L: [(t, dur, note[, loudness]), ...] one after another"
        rl=DEF[k][5] if rel is None else rel;t0=L[0][0];T=L[-1][0]+L[-1][1]-t0;n=int((T+rl+.05)*SR);o=np.zeros((n,2),np.float32);pm=None
        for i,q in enumerate(L):
            t,d,m=q[0],q[1],M(q[2]);vv=q[3] if len(q)>3 else 1.;last=i==len(L)-1;nxt=None if last else L[i+1][0]-t;ln=(d+rl) if last else (nxt+xf if nxt<=d+.02 else d+.12);s.ev.append((k,round(t,3),m,round(d,3),round(v*vv,3)));join=pm is not None
            y=s.held(k,m,ln,v*vv,off=.06+.05*float(s.rng.random()) if join else None,att=None if join else att,glide=max(-2.5,min(2.5,(pm-m)))*.32 if join else None);e=np.ones(len(y),np.float32);a=min(int((xf if join else att)*SR),int(.8*len(y)));e[:a]=np.sin(np.linspace(0,1,a,dtype=np.float32)*math.pi/2)
            b=min(len(y),int((rl if last else xf if nxt<=d+.02 else .12)*SR));e[-b:]*=out(b,1.5 if last else 1.)
            if join:h=np.arange(len(y))/SR;e*=1-dip*np.exp(-((h-.03)/.05)**2)
            j=int((t-t0)*SR);y=y*e[:,None]*10**((db(v*vv)-db(v))/20);c=min(n-j,len(y));o[j:j+c]+=y[:c];pm=m if not last and nxt<=d+.02 else None
        o*=np.interp(np.arange(n)/SR/max(T,.1),[c[0] for c in arc],[c[1] for c in arc]).astype(np.float32)[:,None];s.put(o,t0,k,v,pan,g,cut,send)
_ir={}
def hall(rt=2.2,pre=.022,seed=5,bright=1.):
    k=(rt,pre,seed,bright)
    if k in _ir:return _ir[k]
    r=np.random.default_rng(seed);n=int((rt*1.35+.1)*SR);t=np.arange(n)/SR;ir=np.zeros((n,2));ed=[40,180,360,720,1440,2880,5760,11000,16000];T=[1.15,1.12,1.08,1.,.88,.68,.46*bright,.3*bright];G=[.7,1.,1.,.95,.85,.7*bright,.5*bright,.3*bright]
    for i in range(8):
        w=r.standard_normal((n,2));w=sosfilt(butter(2,[ed[i],ed[i+1]],'band',fs=SR,output='sos'),w,axis=0);w/=np.sqrt((w[:SR//2]**2).mean());ir+=w*G[i]*np.sqrt(ed[i+1]-ed[i])**.55*np.exp(-6.91*t/(rt*T[i]))[:,None]
    p=int(pre*SR);up=np.clip((t-pre)/.035,0,1)**.8;ir*=up[:,None];ir[:p]=0;ir/=np.sqrt((ir**2).sum(0));er=np.zeros((n,2))
    for j in range(14):a=.009+.075*(j/14)**1.25+r.uniform(-.002,.002);g=.55*(.82**j);er[int(a*SR),j%2]+=g*(1 if r.random()>.5 else -1);er[int((a+.0007+.0011*r.random())*SR),1-j%2]+=.6*g
    er=sosfilt(butter(1,6500,'low',fs=SR,output='sos'),er,axis=0);_ir[k]=(ir*.92+er*.35).astype(np.float32);return _ir[k]
def reverb(send,wet=.3,**k):
    ir=hall(**k);x=send;return (wet*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)).astype(np.float32)
