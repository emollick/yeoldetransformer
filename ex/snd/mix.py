"""The sound of the whole film.   python mix.py SCOREDIR HITSDIR AIRDIR OUT.wav [--stems DIR] [--only nar,mus,sfx,amb]
Four things together: the narration (voice.py), the music (score.py: bed and word notes), every single sound of the machine at the moment and place where its part moves (ev.py says when, hits.py has built the sound),
and the rooms. How loud and how bright a sound is and from which side it comes follows from where the camera stands. The gears are heard tooth by tooth: the tooth counts are those of the machine (am/F_kin.js)."""
import sys,os,json,math,subprocess,argparse
import numpy as np,soundfile as sf
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
from scipy.ndimage import maximum_filter1d,uniform_filter1d,minimum_filter1d
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.dirname(H)]
import ev,loud,voice
from tempo import BEAT
SR=48000;A=argparse.ArgumentParser();A.add_argument('score');A.add_argument('hits');A.add_argument('air');A.add_argument('out');A.add_argument('--stems');A.add_argument('--only');A.add_argument('--len',type=float,default=ev.FILM[-1]['t1']+10.875);a=A.parse_args()
N=int(a.len*SR);rng=np.random.default_rng(12);ONLY=a.only.split(',') if a.only else None;on_=lambda k:ONLY is None or k in ONLY
db=lambda x:10**(x/20);T_=np.arange(N)/SR
# ---- single sounds: loudness (first 125 ms, weighted like the ear, dB) when the thing is one arm's length away
LEV=dict(idx=-37.5,pins=-32,pinsup=-28,feel=-33,clamp=-35,key=-30,touch=-23.5,fall=-38,trig=-37,hook=-26.5,hang=-28.5,land=-23,press=-37,card=-38.5,pick=-43,tap=-42,send=-43,lamp=-24,bulb=-31,lift=-30,put=-25,slide=-32,plate=-31,cut=-31,key_in=-28,clamped=-23,turnkey=-32,photo=-31.5,away=-30,cup=-29.5,tooth=-37,bevel=-46,shutter=-29,snip=-32)
J=json.load(open(a.hits+'/hits.json'));_h={};_last={}
def energy(x,c):
    y=np.zeros((SR//2,2));k=x[max(0,c-int(.05*SR)):c+int(.3*SR)];o=int(.1*SR)-min(c,int(.05*SR));y[o:o+len(k)]=k[:SR//2-o];return 10*math.log10((loud.k(y)[int(.09*SR):int(.225*SR)]**2).sum(1).mean()+1e-12)
def get(k,i):
    if (k,i) not in _h:
        f,c,w=J[k][i];x=sf.read(f'{a.hits}/{f}')[0];c=int(round(c*SR));_h[k,i]=(x*db(-energy(x,c)),c)
    return _h[k,i]
def put(bus,x,t,g,side=0.,hz=18000.,send=.0):
    i=int(round(t*SR))
    if i<0:x=x[-i:];i=0
    n=min(len(x),N-i)
    if n<=0:return
    x=x[:n]
    if hz<16500:x=sosfilt(butter(1,hz,'low',fs=SR,output='sos'),x,axis=0)
    th=(side+1)*math.pi/4;y=(x*g*np.array([math.cos(th),math.sin(th)])*1.414).astype(np.float32);B[bus][i:i+n]+=y
    if send:B['send'][i:i+n]+=y*send
def hit(k,t,g,side,hz,wet=.3,word=None,pitch=1.,lev=None,bus='sfx'):
    L=[i for i,q in enumerate(J[k]) if q[2] is None or q[2]==word] or list(range(len(J[k])));M=[i for i in L if i!=_last.get(k)] or L;i=M[int(rng.integers(len(M)))];_last[k]=i;x,c=get(k,i);r=pitch*(1. if word and k in('land','touch') else 2**(rng.normal(0,.2)/12))
    if abs(r-1)>1e-4:p=np.arange(int((len(x)-2)/r))*r;q=p.astype(int);w=(p-q)[:,None];x=x[q]*(1-w)+x[q+1]*w;c=int(c/r)
    put(bus,x,t-c/SR,db((LEV[k] if lev is None else lev)+g+rng.normal(0,.8)),side,hz,wet)
def chain_ir(rt,seed,lo=200,hi=6000):
    r=np.random.default_rng(seed);n=int(rt*1.3*SR);t=np.arange(n)/SR;ir=np.zeros((n,2));ed=[lo,500,1200,2800,hi];T=[1.,1.,.85,.55]
    for i in range(4):w=r.standard_normal((n,2));w=sosfilt(butter(2,[ed[i],ed[i+1]],'band',fs=SR,output='sos'),w,axis=0);w/=np.sqrt((w[:SR//2]**2).mean());ir+=w*np.exp(-6.91*t/(rt*T[i]))[:,None]*(ed[i+1]-ed[i])**.3
    ir*=np.clip((t-.012)/.02,0,1)[:,None];ir/=np.sqrt((ir**2).sum(0));return ir
B={k:np.zeros((N,2),np.float32) for k in('sfx','send','amb','mus','nar')}
def load(p):r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64)
def loop(x,length,start=0.,xf=.6,lo=None,hi=None):
    "a recording that goes on and on"
    x=x-x.mean(0)
    if lo or hi:x=sosfiltfilt(butter(2,[lo or 20,hi or 20000],'band',fs=SR,output='sos'),x,axis=0)
    k=int(xf*SR);x=x[int(.05*SR):-int(.05*SR)];w=np.sin(np.linspace(0,1,k)*math.pi/2)[:,None];b=x.copy();b[:k]=x[:k]*w+x[-k:]*np.sqrt(1-w**2);b=b[:-k];m=int(length*SR);return np.tile(b,(m//len(b)+2,1))[int(start*SR)%len(b):][:m]
def wall(q,t):
    "the place on the wall of rods or levers that the camera looks at, and how far it is; None when it looks elsewhere"
    if q.get('field') or not q.get('cam'):return None
    c=ev.camera(q,t)
    if c.f[1]<.2:return None
    d=-c.p[1]/c.f[1];x=c.p+c.f*d
    return (float(x[0]),0.,float(x[2])),float(d) if d>0 else 99.
level=lambda x,l:x*db(l-loud.lufs(x));curve=lambda P_:np.interp(T_,[p[0] for p in P_],[p[1] for p in P_])
E=ev.events();SEE=ev.S.by;last={};LT=np.array([e['t'] for e in E if e['k']=='land']);crowd=lambda t:int((abs(LT-t)<.8).sum())     # how many tablets land around a moment
if on_('sfx'):
    for e in E:
        q=SEE[e['shot']];g,side,hz=ev.near(q,e['t'],e['p']);k=e['k'];g+=e['g'];r=abs(e.get('v',0));t=e['t'];wet=.22+.55*min(1,max(0,(-g)/18));w=e.get('word')
        if k=='on':k='idx'
        if k=='down':k='touch';g-=3
        if r>5 and k in('idx','pins','pinsup','feel','clamp','press'):g-=12*math.log10(r/5)
        if k in('idx','pins','pinsup','card','pick') and t-last.get(k,-9)<.022:continue
        if k=='land' and (n_:=crowd(t))>1:g-=2.5 if n_<3 else 8.                           # a whole answer dropping in under the voice that reads it
        if k in('card','pick') and t-last.get(k,-9)<.12:g-=3.5
        if k in('lamp','touch','photo','bulb'):g=max(g,{'lamp':-5.5,'touch':-6.,'photo':-1.,'bulb':-6.}[k])
        last[k]=t
        if k=='pins' and g>.5:g+=-2+5*min(1,(e.get('a') or 0)*1.5)                     # seen from close by: where the word fits they drop deep
        if k in('round','rounds','nocup'):continue
        hit(k,t,g,side,hz,wet,w)
        if k=='clamped':
            d=e['dur']
            for j in range(max(1,round(d/.36))):hit('turnkey',t-d+.36*j,g-2,side,hz,wet)
        if k=='slide':hit('pick',t+e['dur'],g-2,side,hz,wet);hit('press',t+e['dur'],g+3,side,hz,wet)
        if k=='lift':hit('hang',t+.22,g-5,side,hz,wet,pitch=1.2)
        if k=='put':hit('hang',t+.01,g-3,side,hz,wet,pitch=.9)
    # rods that are moved in front of you: a small click where each comes to rest, light taps on the way
    for q in ev.FILM:
        for a0,b0 in ev.rods(q):
            z=wall(q,min(b0,q['t1']-.01));p=z[0] if z and z[1]<4 else (-1.7,0,2.3);g,side,hz=ev.near(q,min(b0,q['t1']-.01),p)
            if b0<q['t1']+.05:hit('trig',b0,g+2,side,hz,.4)
            for t in np.arange(max(a0,q['t0']),min(b0,q['t1']),.052):hit('press',t+rng.normal(0,.006),g-3+4*math.sin((t-a0)/(b0-a0)*math.pi)-(5 if b0-a0>1.5 else 0),side,hz,.4,pitch=rng.uniform(.8,1.3))
    # while words go past: the disc turns under the little wheel, 7 teeth of its drive for every word (ticks k+.53 to k+.91), heard when the camera stands near it or near the four dials;
    # and the levers of a wall tip a little with every word, heard when the camera looks at that wall from close by
    DISC=((-3.25,.15,2.17),(-3.6,-.35,.6))
    for q in ev.FILM:
        if not q.get('kin') or q['kin']['s']=='train' or not isinstance(q['kin'].get('mt'),list) or q.get('field'):continue
        tt=np.arange(q['t0'],q['t1'],.002);mm=np.array([ev.mt(q,t) for t in tt])
        if mm.max()-mm.min()<.3:continue
        dm=np.diff(mm);cut=[0]+[i+1 for i in np.where((dm<-1e-6)|(dm>.2))[0]]+[len(mm)]
        for s0,s1 in zip(cut,cut[1:]):
            if s1-s0<20:continue
            T1,M1=tt[s0:s1],mm[s0:s1]
            for cy in range(int(M1[0]//24),int(M1[-1]//24)+1):
                for k in range(1,17):
                    for j in range(7):
                        x=cy*24+k+.53+.38*(j+.5)/7
                        if not M1[0]<x<M1[-1]:continue
                        t=float(np.interp(x,M1,T1));v=ev.rate(q,t)
                        if v>6.5 and j%2:continue
                        n_=max((ev.near(q,t,p) for p in DISC),key=lambda z:z[0]);z=wall(q,t)
                        if n_[0]>-2.5:hit('tooth',t+rng.normal(0,.003),*n_,.4,pitch=1.12+.02*(j%2),lev=-33.5+rng.uniform(-1.5,1)-max(0,v-3))
                        if z and z[1]<2.7 and .6<z[0][2]<3.8 and (-3.1<z[0][0]<-.35 or -.05<z[0][0]<5.2):
                            for i in range(max(1,int(5/max(1,v)))):p=(z[0][0]+rng.uniform(-.8,.8),0.,z[0][2]+rng.uniform(-.5,.5));g,side,hz=ev.near(q,t,p);hit('press',t+rng.uniform(-.09,.09),g,side,hz,.45,pitch=rng.uniform(.6,1.5),lev=-41.5+rng.uniform(-6,2))
    # the three blue levers under the tablet: a light tap from each roller as it settles in its V just after the pins have dropped; where the word fits, the rollers go right down
    for e in E:
        if e['k']!='pins':continue
        q=SEE[e['shot']];r=abs(e.get('v',0))
        if ev.near(q,e['t'],(-3.55,-.6,1.42))[0]<-1.5 or r>4:continue
        for i,x in enumerate((-3.80,-3.55,-3.30)):t=e['t']+.05+.035*i;g,side,hz=ev.near(q,min(t,q['t1']-.01),(x,-.6,1.42));hit('press',t,g+2,side,hz,.4,pitch=1.25-.12*i)
        if (e.get('a') or 0)>.3:hit('hang',e['t']+.17,g-3,side,hz,.45,pitch=1.15)
    # one round of the training: every pulley moves a little. Hundreds of tiny taps
    for e in E:
        if e['k'] not in('round','rounds'):continue
        q=SEE[e['shot']];d=e['dur'];many=e['k']=='rounds';n=int(130*d/.6) if many else 26
        for i in range(min(n,900)):
            z=rng.random() if many else rng.beta(2.2,2.8);t=e['t']+d*z;x=(rng.uniform(-3.4,3.4) if e['p'][0]<0 else rng.uniform(0,5.2)),0.,rng.uniform(.9,3.6);g,side,hz=ev.near(q,min(max(t,q['t0']),q['t1']-.01),x);hit('press',t,g*.8,side,hz,.5,pitch=rng.uniform(.6,1.7),lev=(-41.5 if many else -43)+rng.uniform(-8,2))
    # the gears, tooth by tooth: 5 teeth a tick on the wheel that turns the ring (ticks 1-17 and 23-24), 9 on the one that pulls the chain, 15 on the camshaft's, 28 a tick on the bevel wheels of the tower
    TE=np.array([1+.2*(k+1) for k in range(80)]+[23+.2*(k+1) for k in range(5)]);TC=np.array([18.8+3.5*(.06+.88*(k+1)/10) for k in range(9)]);TJ=np.array([22.2+.2*(k+1) for k in range(9)]+[.2*(k+1) for k in range(6)]);WH=[(TE,(.15,.7,.55),-36,1.,20,'tooth'),(TC,(-2.6,.9,.7),-32,.8,9,'tooth'),(np.sort(TJ),(-2.95,.9,.7),-38,1.15,15,'tooth'),(np.arange(28*24)/28.,(5.62,.7,.9),-50,1.,28,'bevel')]
    for q in ev.FILM:
        k=q.get('kin') or {}
        if k.get('s')=='train' or not isinstance(k.get('mt'),list) or q.get('field'):continue
        tt=np.arange(q['t0'],q['t1'],.002);m=np.array([ev.mt(q,t) for t in tt]);dm=np.diff(m)
        for nw,(teeth,p,lv,pi,per,kd) in enumerate(WH):
            nr=[ev.near(q,t,p) for t in np.linspace(q['t0'],q['t1']-.01,max(2,int((q['t1']-q['t0'])*4)))];ax=np.linspace(q['t0'],q['t1'],len(nr))
            for s0,s1 in zip(np.r_[0,np.where((dm<0)|(dm>.2))[0]+1],np.r_[np.where((dm<0)|(dm>.2))[0],len(m)-1]):
                if m[s1]-m[s0]<.02:continue
                cy=np.arange(int(m[s0]//24),int(m[s1]//24)+1);X=(cy[:,None]*24+teeth[None]).ravel();X=X[(X>m[s0])&(X<=m[s1])]
                if not len(X):continue
                t=np.interp(X,m[s0:s1+1],tt[s0:s1+1]);rate=len(X)/max(.05,t[-1]-t[0]) if len(X)>1 else 1.;z=max(1,int(rate/160));t=t[::z];X=X[::z];v=np.gradient(m,tt);vr=np.interp(t,tt,v)
                for j,(ti,xi) in enumerate(zip(t,X)):
                    u=(ti-q['t0'])/max(1e-6,q['t1']-q['t0'])*(len(nr)-1);g,side,hz=nr[int(round(u))];wob=2.2*math.sin(2*math.pi*(j%per)/per+nw);r=max(.05,vr[j]);g=.75*g+wob+min(2.5,4*math.log10(r/1.6))-11*max(0,math.log10(rate/11.))
                    hit(kd,ti+rng.normal(0,.0012),g,side,hz,.45,pitch=pi*(1+.02*math.sin(2*math.pi*(j%per)/per)),lev=lv+rng.uniform(-2.5,1))
# ---- what goes on while the machine runs: chain, cords, the wheels under the tea
AIR=lambda n:load(f'{a.air}/{n}')
if on_('amb'):
    hop=.02;n=int(a.len/hop)+1;tt=np.arange(n)*hop;G={k:np.full(n,-60.) for k in('chain',)};jog=[]
    for q in ev.FILM:
        i0,i1=int(q['t0']/hop),int(q['t1']/hop)
        for i in range(i0,min(i1+1,n)):
            t=min(max(i*hop,q['t0']),q['t1']-1e-3);r=ev.rate(q,t)
            if r<=.02:continue
            m=ev.mt(q,t)%24;s=min(1.,r/3.2)**.5;l=20*math.log10(s+1e-3)-(6*math.log10(r/5) if r>5 else 0);near=lambda p:ev.near(q,t,p)[0]
            if 18.75<m<22.3:G['chain'][i]=l+.9*near((-3.6 if m>21 else -1.,.1,3.6))
            if q['kin']['s']=='warm' and 1<m<17 and rng.random()<min(.5,hop*r*3.4):jog.append((t+rng.random()*hop,q,int(rng.integers(24))))
    def bed(x,lv,g,lo=None,hi=None,sm=.12,send=.25):
        x=level(loop(x,a.len,lo=lo,hi=hi),lv);k=np.where(g>-50,10**(g/20),0.);k=np.interp(T_,tt,uniform_filter1d(k,max(1,int(sm/hop))));y=(x[:N]*k[:,None]).astype(np.float32);B['amb'][:len(y)]+=y;B['send'][:len(y)]+=y*send
    bed(AIR('chain_1.mp3'),-26,G['chain'],lo=450);bed(AIR('chain2_2.mp3'),-32,G['chain'],lo=700)
    for t,q,v in jog:g,side,hz=ev.near(q,t,(-.05+.22*v,-.1,4.1));hit('press',t,g+3,side,hz,.45,pitch=.58*2**(int(rng.integers(0,6))/12),lev=-31+rng.uniform(-4,1),bus='amb')
    # rooms: a large hall at night is nearly silent; in the morning there are birds outside the windows
    t_f=[(q['t0'],q['t1'],q['id']) for q in ev.FILM if q['id'][0]=='F'];m0=next(q for q in ev.FILM if q['id']=='13a')['t0'];end=ev.FILM[-1]['t1'];ins=np.ones(N)
    for x0,x1,_ in t_f:ins*=1-np.interp(T_,[x0-.03,x0+.03,x1-.03,x1+.03],[0,1,1,0])
    room=loop(AIR('room_1.mp3'),a.len,hi=420);night=ins*curve([(0,0),(.6,1),(m0+.4,1),(end,.8),(a.len-.3,.0)]);B['amb']+=(level(room,-57)*night[:,None]).astype(np.float32)
    x=AIR('birds.ogg');x=level(sosfilt(butter(1,5200,'low',fs=SR,output='sos'),loop(x,a.len,1.5),axis=0),-42);day=curve([(m0-.06,0),(m0+.8,1),(m0+9,.9),(end-14,.6),(end,.45),(a.len-2.5,.4),(a.len-.1,0)]);y=(x*day[:,None]).astype(np.float32);B['amb']+=y*.7;B['send']+=y*.5
    # the landscape: thousands of machines, first beside you, then below you. Every tablet that lands rings on the note of its word
    WD=[w for w in('IS','THE','TEA','HOT','?','GREAT','QUESTION','.','HUNGRY','ROUND','TRAIN','QUEEN','CAT','LATE') for _ in range(2)];li={w:[i for i,z in enumerate(J['land']) if z[2]==w] for w in set(WD)}
    for x0,x1,i in t_f:
        d=x1-x0;m=int((d+1.2)*SR);y=np.zeros((m,2));H0=dict(F1=1.,F2=.4,F3=.8)[i]
        for _ in range(int(d*64)):
            z=rng.random();t=z*d;up=min(1.,z/.75)**1.3 if i=='F1' else .25;dist=rng.random()**.5*18+1.2+up*60;s=rng.uniform(-1,1);c=rng.random()
            if c<.45:k='land';x,o=get(k,li[(w:=WD[int(rng.integers(len(WD)))])][int(rng.integers(3))])
            else:k='idx' if c<.7 else 'pins' if c<.86 else 'hook' if c<.92 else 'tooth';x,o=get(k,int(rng.integers(len(J[k]))))
            j=int(t*SR);e=min(m-j,len(x));th=(s+1)*math.pi/4;y[j:j+e]+=x[:e]*db(LEV[k]+ (3 if k=='land' else 0))/dist*np.array([math.cos(th),math.sin(th)])
        # the ones farther off: so many that single ones can't be told apart
        far=np.zeros((m,2))
        for w in sorted(set(WD)):
            for v in range(3):
                x,o=get('land',li[w][v]);imp=np.zeros((m,2));c=rng.poisson(26*d);imp[rng.integers(0,int(d*SR),c),rng.integers(0,2,c)]=rng.lognormal(-.5,.6,c);far+=np.stack([fftconvolve(imp[:,h],x[:,h])[:m] for h in(0,1)],1)
        far=sosfilt(butter(2,[260,3400],'band',fs=SR,output='sos'),far,axis=0)
        env=lambda P_:np.interp(np.arange(m)/SR,[p[0]*d for p in P_],[p[1] for p in P_])[:,None]
        y=sosfilt(butter(1,6500,'low',fs=SR,output='sos'),y,axis=0);y=level(y,-34)*(env([(0,.7),(.03,.9),(.35,.8),(.8,.35),(1,.25)]) if i=='F1' else 1.)*H0+level(far,-35)*(env([(0,.25),(.35,.8),(.7,1),(1,.9)]) if i=='F1' else .8)*H0
        fd=np.interp(np.arange(m)/SR,[0,.06,d-.04,d+.02,d+1.2],[0,1,1,0,0])[:,None];j=int(x0*SR);z=(y*fd)[:N-j].astype(np.float32);B['amb'][j:j+len(z)]+=z
        x=level(loop(AIR('wind.wav'),d+1.2,rng.uniform(0,4),hi=1500),-41);B['amb'][j:j+m]+=(x[:m]*(env([(0,.3),(.5,.9),(1,1.)]) if i=='F1' else 1.)*fd)[:N-j].astype(np.float32)
# ---- the gallery answers
if B['send'].any():
    ir=chain_ir(1.9,3);w=np.stack([fftconvolve(B['send'][:,c],ir[:,c])[:N] for c in(0,1)],1).astype(np.float32);out=np.ones(N,np.float32)
    for q in ev.FILM:
        if q['id'][0]=='F':out[int(q['t0']*SR):int(q['t1']*SR)]=0
    B['sfx']+=w*.9*uniform_filter1d(out,960)[:,None]
# ---- narration, music
if on_('nar'):o,_=voice.track(a.len);B['nar'][:]=voice.room(o)[:N]
if on_('mus'):
    for nm,g in(('bed',0.),('words',.5)):x,_=sf.read(f'{a.score}/{nm}.wav',dtype='float32');n=min(N,len(x));B['mus'][:n]+=x[:n]*db(g)
v=np.abs(B['nar']).max(1);on=(maximum_filter1d(v,int(.42*SR))>.018).astype(np.float32);on=uniform_filter1d(uniform_filter1d(on,int(.22*SR)),int(.18*SR))
duck=lambda d:(10**(-d*on/20))[:,None]
ride=np.ones(N)                                                                                                                 # two big climbs over the landscape stay under the voice until its last word there
for id_,P_,end in(('F1',(0,-4.5,-5.5,-8.5),-2.),('F3',(0,-3.,-5.,-6.),-3.5)):                                                        # end: how loud it is afterwards (the second one only leads to a cut)
    f_=ev.S.by[id_];e_=max(z[2] for l in ev.TL['lines'] for z in l['words'] if z[1]<f_['t1']);ride*=db(np.interp(T_,[f_['t0'],f_['t0']+min(3.75,(e_-f_['t0'])/2),e_-2,e_,e_+.3,f_['t1']+.5,f_['t1']+3.],[*P_,end,end,0]))
ride=ride[:,None].astype(np.float32)
def under(x,gap,most,lo=1500.,hi=6500.,h=48):
    "where the consonants are (1.5 to 6.5 kHz) everything else gives way as far as the voice needs it: until it is `gap` dB below the voice, by `most` dB at most. Only while somebody speaks, and only the sounds that are too close"
    s_=butter(2,[lo,hi],'band',fs=SR,output='sos');env=lambda y,k:10*np.log10(maximum_filter1d(uniform_filter1d((y[:len(y)//h*h]**2).mean(1).reshape(-1,h).mean(1),k),k)+1e-12)
    b=sosfiltfilt(s_,x,axis=0).astype(np.float32);v_=maximum_filter1d(env(sosfiltfilt(s_,B['nar'],axis=0),9),301);z=env(b,5);g_=np.clip(v_-gap-z,-most,0)*np.clip((v_+54)/10,0,1);g_=uniform_filter1d(minimum_filter1d(g_,17),13)
    return x+b*(10**(np.interp(np.arange(len(x)),np.arange(len(g_))*h+h/2,g_)/20)-1).astype(np.float32)[:,None],g_
STEM=dict(nar=B['nar'],mus=B['mus']*duck(5.5)*ride,sfx=B['sfx']*duck(4.5),amb=B['amb']*duck(4.))
if on_('nar'):
    for k_,gap_,most_ in(('sfx',15.,10.),('amb',15.,8.),('mus',13.,6.)):STEM[k_],g_=under(STEM[k_],gap_,most_);print(k_,'gives way by more than 3 dB for',round(float((g_<-3).sum()*48/SR),1),'s')
mix=sum(STEM.values());fo=int(1.2*SR);e=int(a.len*SR);mix[e-fo:e]*=np.linspace(1,0,fo)[:,None]**1.5
L=loud.lufs(mix) if ONLY is None else -16.;g=db(-16-L);mix=mix*g
# highest points: a limiter that looks 4 ms ahead, measured four times as finely
from scipy.signal import resample_poly
pk=np.zeros(N)
for c in(0,1):pk=np.maximum(pk,np.abs(resample_poly(mix[:,c],4,1)[:4*N].reshape(-1,4)).max(1))
th=db(-1.5);need=np.minimum(1,th/np.maximum(pk,1e-9));k=int(.004*SR)
need=minimum_filter1d(need,2*k+1);rel=np.ones(N);c_=math.exp(-1/(.09*SR));y=1.
for i in range(0,N,16):s=need[i:i+16].min();y=min(s,1-(1-y)*c_**16);rel[i:i+16]=y
rel=uniform_filter1d(rel,k);mix=(mix*rel[:,None]).astype(np.float32);mix=np.clip(mix,-db(-1.2),db(-1.2));sf.write(a.out,mix,SR,subtype='PCM_24')
print('before',round(L,1),'LUFS; now',round(loud.lufs(mix),2),'peak',round(20*math.log10(np.abs(mix).max()+1e-9),2),'limiter took at most',round(20*math.log10(rel.min()),1),'dB, more than 1 dB for',round(float((rel<db(-1)).mean()*a.len),1),'s')
for k,x in STEM.items():
    if not x.any():continue
    print(k.ljust(4),'LUFS',round(loud.lufs(x*g),1))
    if a.stems:os.makedirs(a.stems,exist_ok=True);sf.write(f'{a.stems}/{k}.wav',np.clip(x*g,-1,1),SR,subtype='PCM_16')
