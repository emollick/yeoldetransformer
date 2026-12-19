"""The sound of the whole film.   python mix.py SCOREDIR SFXDIR,SFXDIR2 OUT.wav [--stems DIR] [--only nar,mus,...]
Four things together: the narration (voice.py), the music (score.py: bed and word notes), every single sound of the machine at the moment and place where its part moves (ev.py), and the rooms.
How loud and how bright a sound is and from which side it comes follows from where the camera stands."""
import sys,os,json,math,subprocess,argparse
import numpy as np,soundfile as sf
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
from scipy.ndimage import maximum_filter1d,uniform_filter1d
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.dirname(H)]
import ev,loud,voice
from tempo import BEAT
SR=48000;A=argparse.ArgumentParser();A.add_argument('score');A.add_argument('sfx');A.add_argument('out');A.add_argument('--stems');A.add_argument('--only');A.add_argument('--len',type=float,default=ev.S.F.get('sound',599.));a=A.parse_args()
N=int(a.len*SR);rng=np.random.default_rng(12);DIRS=a.sfx.split(',');ONLY=a.only.split(',') if a.only else None
_c={}
def load(n):
    if n not in _c:
        p=next(q for d in DIRS for q in [f'{d}/{n}.mp3'] if os.path.exists(q)) if not n.startswith('0:') else f'{DIRS[1]}/{n[2:]}.mp3'
        r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout;_c[n]=np.frombuffer(r,np.float32).reshape(-1,2).copy()
    return _c[n]
db=lambda x:10**(x/20)
# ---- short sounds: (recording, moment of contact in it, from, to), loudness of the contact when the thing is one arm's length away (dB)
P={'idx':([('0:clack_1',.305,.29,.55),('step_1',.465,.44,.66),('step_2',.355,.33,.60),('step_3',.40,.38,.60)],-20.5),
 'pins':([('pins_0',.24,.225,.62),('0:comb_1',.215,.20,.52)],-18.5),'pinsup':([('0:comb_1',.33,.30,.52),('pins_0',.40,.37,.62)],-14),
 'feel':([('0:comb_1',.215,.20,.5)],-21),'clamp':([('0:tick_1',.15,.13,.3)],-20),'key':([('latch_3',.265,.24,.46)],-19),
 'touch':([('touch_2',.465,.44,.95)],-9),'fall':([('slide_2',.33,.05,.55)],-23),'trig':([('0:tick_1',.15,.13,.3)],-22),
 'hook':([('latch_0',.215,.19,.42),('latch_3',.265,.24,.48)],-15),'hang':([('latch_0',.47,.44,.82),('latch_3',.53,.50,.66)],-14),
 'land':([('0:plate_1',.15,.135,.5)],-15),'seat':([('seat_1',.605,.58,.80)],-15),'press':([('0:tick_1',.15,.13,.3)],-22),
 'card':([('land_2',.23,.20,.59),('land_0',.21,.18,.58)],-20),'pick':([('pick_1',.43,.32,.60)],-24),'tap':([('tap_1',.155,.13,.40)],-22),'send':([('send_0',.17,.14,.32)],-18),
 'lamp':([('breaker_3',.295,.27,1.2),('knife_1',.095,.07,.6),('breaker_1',.16,.13,.9)],-10),'bulb':([('bulb_0',.36,.33,.9)],-14),
 'lift':([('lift_2',.46,.30,.95)],-16),'put':([('seat_1',.605,.55,.85)],-13),'slide':([('slide_2',.33,.0,1.15)],-15),'plate':([('land_2',.23,.20,.59)],-15),
 'cut':([('levers_1',1.55,1.52,1.78)],-17),'key_in':([('latch_3',.53,.44,.8)],-14),'clamped':([('0:gate_0',.075,.05,.6)],-11),'photo':([('photo_0',.605,.45,.80)],-7),'away':([('pick_1',.43,.30,.62)],-12),'cup':([('0:tea_1',1.145,1.12,1.6)],-13)}
_f=[]
def chain_ir(rt,seed,lo=200,hi=6000):
    r=np.random.default_rng(seed);n=int(rt*1.3*SR);t=np.arange(n)/SR;ir=np.zeros((n,2));ed=[lo,500,1200,2800,hi];T=[1.,1.,.85,.55]
    for i in range(4):w=r.standard_normal((n,2));w=sosfilt(butter(2,[ed[i],ed[i+1]],'band',fs=SR,output='sos'),w,axis=0);w/=np.sqrt((w[:SR//2]**2).mean());ir+=w*np.exp(-6.91*t/(rt*T[i]))[:,None]*(ed[i+1]-ed[i])**.3
    ir*=np.clip((t-.012)/.02,0,1)[:,None];ir/=np.sqrt((ir**2).sum(0));return ir
B={k:np.zeros((N,2),np.float32) for k in('sfx','send','amb','mus','nar')}
def put(bus,x,t,g,side=0.,hz=18000.,send=.0):
    i=int(round(t*SR))
    if i<0:x=x[-i:];i=0
    n=min(len(x),N-i)
    if n<=0:return
    x=x[:n]
    if hz<16500:x=sosfilt(butter(1,hz,'low',fs=SR,output='sos'),x,axis=0)
    th=(side+1)*math.pi/4;y=(x*g*np.array([math.cos(th),math.sin(th)])*1.414).astype(np.float32);B[bus][i:i+n]+=y
    if send:B['send'][i:i+n]+=y*send
def hit(k,t,g,side,hz,pitch=1.,wet=.3,n=None,cut=None):
    L,base=P[k];f,c,u,v=L[int(rng.integers(len(L))) if n is None else n%len(L)];x=load(f);r=pitch*2**(rng.normal(0,.35)/12);i0,i1=int(u*SR),int(min(v,len(x)/SR)*SR);pk=np.abs(x[max(0,int((c-.012)*SR)):int((c+.05)*SR)]).max()+1e-6
    p=np.arange(int((i1-i0)/r))*r+i0;q=p.astype(int);w=(p-q)[:,None];y=x[q]*(1-w)+x[np.minimum(q+1,len(x)-1)]*w;m=int(.004*SR);y=y.astype(np.float64);y[:m]*=np.linspace(0,1,m)[:,None];e=min(len(y)//2,int(.06*SR));y[-e:]*=np.linspace(1,0,e)[:,None]
    put('sfx',y/pk,t-(c-u)/r,db(base+g+rng.normal(0,.9)),side,hz if cut is None else min(hz,cut),wet)
def loop(n,length,start=0.,xf=.6,lo=None,hi=None):
    "a recording that goes on and on"
    x=load(n).astype(np.float64);x=x-x.mean(0)
    if lo or hi:x=sosfiltfilt(butter(2,[lo or 20,hi or 20000],'band',fs=SR,output='sos'),x,axis=0)
    k=int(xf*SR);x=x[int(.05*SR):-int(.05*SR)];w=np.sin(np.linspace(0,1,k)*math.pi/2)[:,None];b=x.copy();b[:k]=x[:k]*w+x[-k:]*np.sqrt(1-w**2);b=b[:-k];m=int(length*SR);return np.tile(b,(m//len(b)+2,1))[int(start*SR)%len(b):][:m]
def level(x,l):return x*db(l-loud.lufs(x))
# ---- single sounds
E=ev.events();SEE=ev.S.by;last={}
if ONLY is None or 'sfx' in ONLY:
    for e in E:
        q=SEE[e['shot']];g,side,hz=ev.near(q,e['t'],e['p']);k=e['k'];g+=e['g'];r=abs(e.get('v',0));t=e['t'];wet=.22+.55*min(1,max(0,(-g)/18))
        if r>5 and k in('idx','pins','pinsup','feel','clamp','press'):g-=12*math.log10(r/5)
        if k in('idx','pins','pinsup','card','pick') and t-last.get(k,-9)<.022:continue
        if k=='land' and t-last.get('land',-9)<.7:g-=2.5
        if k in('lamp','touch','photo','bulb'):g=max(g,{'lamp':-5.5,'touch':-6.,'photo':-1.,'bulb':-6.}[k])
        last[k]=t
        if k=='pins':g+=-2+5*min(1,(e.get('a') or 0)*1.5) if q['id'] in('06d','06e') else 0
        if k in('round','rounds','nocup'):continue
        hit('land' if k=='land' else k,t,g,side,hz,wet=wet)
        if k=='land':hit('seat',t+.012,g,side,hz,wet=wet)
        if k=='touch' and g>-9:hit('press',t+.001,g+4,side,hz,.55,wet=wet)
        if k=='clamped':hit('hang',t+.03,g,side,hz,.7,wet=wet);hit('lamp',t+.012,g-8,side,hz,.6,wet=wet,n=0)
        if k=='slide':hit('pick',t+e['dur'],g-2,side,hz,wet=wet)
        if k=='lift':hit('hang',t+.22,g-4,side,hz,1.2,wet=wet)
        if k=='put':hit('hang',t+.01,g-2,side,hz,.9,wet=wet)
    # rods and levers that are moved in front of you
    for sh in('07d','07e'):
        q=SEE[sh];u=q['kin']['o']['u'];T=sorted({(a[0],b[0]) for tr in u for a,b in zip(tr,tr[1:]) if isinstance(tr,list) and isinstance(tr[0],list) and a[1]!=b[1]}) if isinstance(u[0],list) and isinstance(u[0][0],list) else sorted({(a[0],b[0]) for a,b in zip(u,u[1:]) if a[1]!=b[1]})
        for a0,b0 in T:
            if not q['t0']-.1<=a0<q['t1']:continue
            for nm,lv,lo,hi in(('cords_2',-33,300,9000),('gear_1',-37,120,3000)):
                x=loop(nm,b0-a0+.35,rng.uniform(0,5),lo=lo,hi=hi);x=level(x,lv) if len(x)>.45*SR else x*0;n=len(x);z=np.arange(n)/n;x=x*(np.sin(z*math.pi)**.6)[:,None];put('sfx',x,a0-.05,1.,0,12000,.3)
            g,side,hz=ev.near(q,b0,(-1.7,0,2.3));hit('trig',b0,g+2,side,hz,.8)
    # one round of the training: all pulleys at once
    for e in E:
        if e['k'] not in('round','rounds'):continue
        q=SEE[e['shot']];g,side,hz=ev.near(q,e['t'],e['p']);d=e['dur'];x=loop('beads_2' if rng.random()<.5 else 'beads_0',d+.3,1.2+rng.uniform(0,1.),xf=.3)
        x=x/np.abs(x).max();n=len(x);z=np.arange(n)/SR;w=np.clip(z/.05,0,1)*np.clip((d+.25-z)/.22,0,1);put('sfx',x*w[:,None],e['t']-.03,db(-17+.6*g+(-2 if e['k']=='rounds' else 0)),side*.5,hz,.4)
        if e['k']=='rounds':x=loop('0:gears_1',d+.3,rng.uniform(0,4),xf=.3);x=level(x,-35+.5*g);put('sfx',x*w[:,None],e['t']-.03,1.,0,hz,.4)
# ---- what goes on while the machine runs: loud as it is fast and near
if ONLY is None or 'amb' in ONLY:
    hop=.02;n=int(a.len/hop)+1;tt=np.arange(n)*hop;rate=np.zeros(n);G={k:np.full(n,-60.) for k in('gear','cord','chain','cams','rod')};cut_=[]
    for q in ev.FILM:
        i0,i1=int(q['t0']/hop),int(q['t1']/hop)
        for i in range(i0,min(i1+1,n)):
            t=min(max(i*hop,q['t0']),q['t1']-1e-3);r=ev.rate(q,t);rate[i]=r
            if r<=.02:continue
            m=ev.mt(q,t)%24;s=min(1.,r/3.2)**.5;l=20*math.log10(s+1e-3)-(6*math.log10(r/5) if r>5 else 0);near=lambda p:ev.near(q,t,p)[0]
            G['gear'][i]=l+.75*near((-1.,.3,2.0));G['cord'][i]=l+.8*near((-1.,0,3.2)) if 1<m<17.6 else -60;G['rod'][i]=l+.8*near((2.4,-.1,4.4)) if 1<m<17.2 else -60
            if 18.75<m<22.3:G['chain'][i]=l+.9*near((-3.6 if m>21 else -1.,.1,3.6))
            if q['kin']['s'] in('warm','cold0') and 1<m<17:G['cams'][i]=l+.8*near((2.4,-.1,4.1))+3
    def bed(nm,lv,g,lo=None,hi=None,sm=.12,send=.25):
        x=level(loop(nm,a.len,lo=lo,hi=hi),lv);k=np.where(g>-50,10**(g/20),0.);k=np.interp(np.arange(N)/SR,tt,uniform_filter1d(k,max(1,int(sm/hop))));y=(x[:N]*k[:,None]).astype(np.float32);B['amb'][:len(y)]+=y;B['send'][:len(y)]+=y*send
    bed('0:gears_1',-27,G['gear']);bed('gear_1',-31,G['gear']);bed('cords_2',-29,G['cord']);bed('0:strings_1',-33,G['cord'],lo=250);bed('0:chain_1',-26,G['chain']);bed('chain2_2',-30,G['chain']);bed('0:cams_0',-25,G['cams']);bed('shake_0',-27,G['cams']);bed('0:organ_1',-35,G['rod'],hi=9000)
    # rooms
    f1=next(q for q in ev.FILM if q['id']=='F1');t_f=[(q['t0'],q['t1'],q['id']) for q in ev.FILM if q['id'][0]=='F'];m0=next(q for q in ev.FILM if q['id']=='13a')['t0'];end=ev.FILM[-1]['t1']
    def curve(P_):return np.interp(np.arange(N)/SR,[p[0] for p in P_],[p[1] for p in P_])
    ins=np.ones(N)
    for x0,x1,_ in t_f:ins*=1-np.interp(np.arange(N)/SR,[x0-.03,x0+.03,x1-.03,x1+.03],[0,1,1,0])
    night=ins*curve([(0,0),(.6,1),(m0-.05,1),(m0+.4,0),(a.len,0)]);B['amb']+=(level(loop('room_1',a.len),-47)*night[:,None]).astype(np.float32)
    day=curve([(m0-.06,0),(m0+.25,1),(end-6,1),(end+1.5,.55),(a.len-2.5,.4),(a.len-.1,0)]);B['amb']+=(level(loop('dawn_0',a.len),-43)*day[:,None]).astype(np.float32);bd=level(sosfiltfilt(butter(2,1200,'high',fs=SR,output='sos'),loop('lark_1',a.len),axis=0),-40);B['amb']+=(bd*day[:,None]*curve([(m0,1),(m0+9,.8),(end-14,.5),(end,.35)])[:,None]).astype(np.float32)
    # the landscape: thousands of machines, first beside you, then below you
    kinds=[('0:clack_1',.305,.29,.5,-6),('step_1',.465,.44,.62,-4),('pins_0',.24,.225,.5,-6),('0:comb_1',.215,.2,.45,-6),('0:plate_1',.15,.135,.45,-3),('latch_0',.215,.19,.42,-5),('0:tick_1',.15,.13,.28,-6),('touch_2',.465,.44,.9,-6)]
    for x0,x1,i in t_f:
        d=x1-x0;m=int((d+.5)*SR);y=np.zeros((m,2));H0=dict(F1=1.,F2=.35,F3=.8)[i];n_=int(d*260)
        for _ in range(n_):
            z=rng.random();t=z*d;up=min(1.,z/.75)**1.3 if i=='F1' else 0.
            f,c,u,v,g=kinds[int(rng.integers(len(kinds)))];x=load(f)[int(u*SR):int(v*SR)];dist=rng.random()**.5*18+1.2+up*60;s=rng.uniform(-1,1);j=int(t*SR);e=min(m-j,len(x))
            if e>200:th=(s+1)*math.pi/4;k=db(g)/np.abs(x).max()/dist*(1 if dist<8 else .8);y[j:j+e]+=x[:e]*k*np.array([math.cos(th),math.sin(th)])*np.linspace(1,0,e)[:,None]**.3
        y=sosfilt(butter(1,5200,'low',fs=SR,output='sos'),y,axis=0);y=level(y,-31)*H0
        if i=='F1':y*=np.interp(np.arange(m)/SR,[0,.4,d*.35,d*.8,d],[.7,1,.8,.4,.35])[:,None]
        fd=np.interp(np.arange(m)/SR,[0,.06,d-.04,d+.02,d+.5],[0,1,1,0,0])[:,None];j=int(x0*SR);B['amb'][j:j+m]+=(y*fd)[:N-j].astype(np.float32)
        for nm,lv,cv in(('far_0',-37,[.4,.9,1.]),('wind_0',-36,[.25,.8,1.]),('crowd_0',-38,[1.,.6,.5])):
            x=level(loop(nm,d+.5,rng.uniform(0,4)),lv);B['amb'][j:j+m]+=(x[:m]*np.interp(np.arange(m)/SR,[0,d/2,d],cv)[:,None]*fd)[:N-j].astype(np.float32)
# ---- the gallery answers
if B['send'].any():
    ir=chain_ir(1.9,3);w=np.stack([fftconvolve(B['send'][:,c],ir[:,c])[:N] for c in(0,1)],1).astype(np.float32);out=np.ones(N,np.float32)
    for q in ev.FILM:
        if q['id'][0]=='F':out[int(q['t0']*SR):int(q['t1']*SR)]=0
    B['sfx']+=w*.9*uniform_filter1d(out,960)[:,None]
# ---- narration, music
if ONLY is None or 'nar' in ONLY:o,_=voice.track(a.len);B['nar'][:]=voice.room(o)[:N]
if ONLY is None or 'mus' in ONLY:
    for nm,g in(('bed',0.),('words',.5)):x,_=sf.read(f'{a.score}/{nm}.wav',dtype='float32');n=min(N,len(x));B['mus'][:n]+=x[:n]*db(g)
v=np.abs(B['nar']).max(1);on=(maximum_filter1d(v,int(.42*SR))>.018).astype(np.float32);on=uniform_filter1d(uniform_filter1d(on,int(.22*SR)),int(.18*SR))
duck=lambda d:(10**(-d*on/20))[:,None]
ride=10**(np.interp(np.arange(N)/SR/BEAT,[846,852,864.6,865],[0,-3,-3.5,0])/20)[:,None].astype(np.float32)      # the big climb stays under the voice until its last word
STEM=dict(nar=B['nar'],mus=B['mus']*duck(5.5)*ride,sfx=B['sfx']*duck(3.),amb=B['amb']*duck(4.));mix=sum(STEM.values());fo=int(1.2*SR);e=int(a.len*SR);mix[e-fo:e]*=np.linspace(1,0,fo)[:,None]**1.5
L=loud.lufs(mix);g=db(-16-L);mix=mix*g
# highest points: a limiter that looks 4 ms ahead, measured four times as finely
from scipy.signal import resample_poly
pk=np.zeros(N)
for c in(0,1):pk=np.maximum(pk,np.abs(resample_poly(mix[:,c],4,1)[:4*N].reshape(-1,4)).max(1))
th=db(-1.5);need=np.minimum(1,th/np.maximum(pk,1e-9));k=int(.004*SR);from scipy.ndimage import minimum_filter1d
need=minimum_filter1d(need,2*k+1);rel=np.ones(N);c_=math.exp(-1/(.09*SR));y=1.
for i in range(0,N,16):s=need[i:i+16].min();y=min(s,1-(1-y)*c_**16);rel[i:i+16]=y
rel=uniform_filter1d(rel,k);mix=(mix*rel[:,None]).astype(np.float32);mix=np.clip(mix,-db(-1.2),db(-1.2));sf.write(a.out,mix,SR,subtype='PCM_24')
print('before',round(L,1),'LUFS; now',round(loud.lufs(mix),2),'peak',round(20*math.log10(np.abs(mix).max()),2),'limiter took at most',round(20*math.log10(rel.min()),1),'dB, more than 1 dB for',round(float((rel<db(-1)).mean()*a.len),1),'s')
for k,x in STEM.items():
    print(k.ljust(4),'LUFS',round(loud.lufs(x*g),1))
    if a.stems:os.makedirs(a.stems,exist_ok=True);sf.write(f'{a.stems}/{k}.wav',np.clip(x*g,-1,1),SR,subtype='PCM_16')
