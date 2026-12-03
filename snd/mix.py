import json,subprocess,numpy as np,soundfile as sf,sys,os,random
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR=48000;F=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/user/w/am/film.json'));EV=json.load(open('evt.json'));T=F['total']+8.5;N=int(T*SR)   # sound runs to the end of the 8.5 s end card (finish.py CN), so the last music cue plays out
rng=random.Random(3)
def load(p,sr=SR):
    w='/tmp/'+os.path.basename(p)+'.wav';w='/home/user/w/snd/cache_'+os.path.basename(p)+'.wav'
    if not os.path.exists(w):subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ac','2','-ar',str(sr),w],check=True)
    a,_=sf.read(w);return a if a.ndim==2 else np.stack([a,a],1)
def norm(a,pk=.8):return a/(np.abs(a).max()+1e-9)*pk
BUS={k:np.zeros((N,2)) for k in('nar','mus','sfx','amb')}
def add(bus,a,t,g=1.0,pan=0.0):
    i=int(t*SR)
    if i<0 or i>=N:return
    n=min(len(a),N-i);gl=np.array([min(1,1-pan),min(1,1+pan)])
    BUS[bus][i:i+n]+=a[:n]*g*gl
# ---------- film time <-> machine time
shots=[];t0=0
for s in F['shots']:shots.append((t0,s));t0+=s['dur']
def mono(keys,t):
    if t<=keys[0][0]:return keys[0][1]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<=b:return va+(vb-va)*(t-a)/(b-a)
    return keys[-1][1]
def inv(keys,m):
    out=[]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if va<=m<vb and vb>va:out.append(a+(b-a)*(m-va)/(vb-va))
    return out
# ---------- machine events
HIT={5:17.45,6:17.42,7:17.45,8:17.424,9:17.474,10:17.43,11:17.496,12:17.45}
EVTS=[] # (machine time, name, gain)
for e in EV:
    c=e['c']*24
    EVTS+=[(c+.5,'comb',.5),(c+.68,'tick',.9),(c+.9,'comb',.35)]
    for k in list(range(1,17))+[23]:
        EVTS+=[(c+k+.43,'clack',1.0),(c+k+.5,'comb',.8)]
    if e['forced']:EVTS+=[(c+17.6,'key',1.0)]
    else:EVTS+=[(c+HIT[e['c']],'bar',1.0)]   # the moment the falling bar touches the tallest rod
    EVTS+=[(c+18.3,'gate',1.0),(c+18.55,'gate2',.6),(c+e['arrive']+.2,'plate',1.0),(c+e['bell'],'bell',.8),(c+22.7,'tick',.8)]
closeup={'comb':dict(comb=1.2,clack=1.1),'latch':dict(comb=1.2,clack=.5),'last':dict(comb=1.0,tick=.9,clack=.6),'match':dict(comb=.5,clack=.8),'score':dict(clack=.6,comb=.4),'disc':dict(clack=.4,comb=.3),
 'ah':dict(comb=.6,clack=.5),'comb2':dict(comb=.7,clack=.5),'m1':dict(clack=1.2,comb=.9),'m2':dict(clack=.9,comb=1.2),'m3':dict(clack=.6,comb=.5),'m4':dict(clack=.5,comb=.4),'tea3':dict(bar=1.4,gate=1.1,clack=.3,comb=.3),'dance':dict(clack=.3,comb=.25),'cool2':dict(clack=.3,comb=.25),'noise':dict(clack=.35,comb=.3),
 'turn':dict(clack=1.0,comb=.8),'geneva':dict(clack=1.3,comb=.6),'keys':dict(key=1.3),'mag':dict(gate=1.2,gate2=1.0),'drop':dict(gate=1.4,gate2=1.2),'bail':dict(bar=1.5),
 'land':dict(plate=1.2,bell=1.3),'great':dict(plate=.8,bell=.8,clack=1.2,comb=1.0),'chute':dict(plate=1.1,bell=1.1),'q2land':dict(plate=1.1,bell=1.2),'hot':dict(bar=1.4,gate=1.0),'the':dict(bar=1.2,clack=.4,comb=.4),'q2':dict(bar=1.0),'dot':dict(plate=1.2,bell=1.1,gate=.6)}
wide={'wide':.35,'again':.4,'again2':.4,'cup':.15,'w3':.5,'bang':.6,'is':.6,'the':.5,'answer':.25,'tea':.2,'cold':0}
A={k:[norm(load(f'{k}_{n}.mp3')) for n in(0,1)] for k in('clack','comb','tick','key','gate','plate','bell','bar')}
A['gate2']=A['gate']
def speed(s,lt):
    m=1e-3;return (mono(s['mc'],lt+.05)-mono(s['mc'],max(0,lt-.05)))/.1
for st,s in shots:
    w=wide.get(s['id'],.65);cu=closeup.get(s['id'],{})
    last={}
    for m,nm,g in EVTS:
        for lt in inv(s['mc'],m):
            if lt>s['dur']:continue
            sp=speed(s,lt);g2=g*(cu.get(nm,w))
            if s['id'] in('tea','cold'):continue
            if nm in('clack','comb') and sp>7:g2*=max(.12,7/sp*.7)
            if nm in last and st+lt-last[nm]<.06:continue
            last[nm]=st+lt
            k=A[nm][1] if nm=='bar' else A[nm][rng.randrange(2)];v={'clack':.5,'comb':.45,'tick':.35,'key':.6,'gate':.55,'gate2':.4,'plate':.6,'bell':.6,'bar':.6}[nm]
            add('sfx',k,st+lt-(.02 if nm!='bar' else 1.10),g2*v,(rng.random()-.5)*.4)   # the bar take hits 1.1 s in
# ---------- continuous beds, gain follows machine speed
tt=np.arange(N)/SR;spd=np.zeros(N)
for st,s in shots:
    i0,i1=int(st*SR),int((st+s['dur'])*SR);lt=np.arange(0,s['dur'],.02);v=[speed(s,x) for x in lt];spd[i0:i1]=np.interp(np.arange(i1-i0)/SR,lt,v)
def bed(name,g,gain):
    a=norm(load(name),.7);L=len(a);k=int(.5*SR);b=a.copy();b[:k]=a[:k]*np.linspace(0,1,k)[:,None]+a[-k:]*np.linspace(1,0,k)[:,None];b=b[:-k]
    rep=np.tile(b,(N//len(b)+1,1))[:N];
    from scipy.ndimage import uniform_filter1d
    gg=uniform_filter1d(gain,int(.25*SR));return rep*(g*gg)[:,None]
def ids_gain(d,default):
    g=np.full(N,default)
    for st,s in shots:
        g[int(st*SR):int((st+s['dur'])*SR)]=d.get(s['id'],default)
    return g
run=np.clip(spd/2.5,0,1)**.5
BUS['amb']+=bed('gears_0.mp3',.16,run*ids_gain({'tea':.0,'wide':.2,'cold':0,'cup':.25,'dance':.6,'tea3':.6,'cool2':.6},.9))
BUS['amb']+=bed('fly_0.mp3',.14,run*ids_gain({'tower':1.6,'fly':1.8,'tea':0,'cold':0,'again':1.0,'again2':1.0,'cup':.1},.4))
BUS['amb']+=bed('strings_0.mp3',.2,np.clip(spd/2,0,1)*ids_gain({'w1a':1.3,'w1b':1.2,'w2':1.4,'w3':1.4,'rods':.9,'the':1.2,'is':1.2,'q2':.8,'dance':.9,'m4':1.0,'tea3':.5,'cool2':.6},.0))
BUS['amb']+=bed('disc_0.mp3',.28,np.clip(spd/.05,0,1)*ids_gain({'score':.8,'disc':1.0,'ah':.4,'m3':1.2},.0))
chain=np.zeros(N)
for st,s in shots:
    lt=np.arange(0,s['dur'],.02);m=np.array([mono(s['mc'],x) for x in lt]);c=((m%24)>18.8)&((m%24)<22.3)&(np.array([speed(s,x) for x in lt])>.2);i0,i1=int(st*SR),int((st+s['dur'])*SR);chain[i0:i1]=np.interp(np.arange(i1-i0)/SR,lt,c.astype(float))
BUS['amb']+=bed('chain_0.mp3',.5,chain*ids_gain({'ride0':.0,'ride':1.0,'ride2':1.0,'again':.3,'again2':.3,'bang':.3,'land':.7,'chute':.8,'tea3':.6},.6))
BUS['amb']+=bed('cams_0.mp3',.2,run*ids_gain({'noise':1.2,'dance':.7,'cool2':.35},.0))
BUS['amb']+=bed('room_0.mp3',.12,np.ones(N))
def one(nm,sid,off,g,n=0):
    st=next(a for a,s in shots if s['id']==sid);add('sfx',norm(load(f'{nm}_{n}.mp3')),st+off,g)
one('tea','tea',.3,.35);one('release','tower',1.9,.7);one('wind','tower',2.4,.5);one('wind','ah',.05,.22);one('tea','cup',.05,.22);one('stop','stop',.2,.75);one('tea','cold',1.0,.2)
for sid,o,g in(('rods',.4,.35),('q2',.6,.35),('dance',.5,.28),('tea3',3.0,.35),('cool2',.4,.2)):one('organ',sid,o,g)
# ---------- narration
NV={k:(f'/home/user/w/v/n_{k}_{n}.mp3') for k,n in json.load(open('/home/user/w/v/best.json')).items()}
CUT={'g1a':('g1',0,4.85),'g1b':('g1',5.35,99)}
import pyloudnorm as pyln
meter=pyln.Meter(SR)
# the reader said the first word of these two takes twice: the first one is taken out
TAKE={'g3b':[(0,1.12,0.0)],'g6':[(0,1.38,0.0),(1.5,2.6,1.45)]}
NP=[]
for g,at in F['nar']:
    src,a,b=CUT.get(g,(g,0,99));x=load(NV[src]);i,j=int(a*SR),int(min(b,len(x)/SR)*SR);y=x[i:j].copy();f=int(.02*SR);y[:f]*=np.linspace(0,1,f)[:,None];y[-f:]*=np.linspace(1,0,f)[:,None]
    l=meter.integrated_loudness(x) if len(x)>SR*.5 else -18
    for (u,v,g0) in TAKE.get(g,[]): # (from, to, gain) in take time, 60 ms ramps
        e=np.ones(len(y));ia,ib=int(u*SR),min(len(y),int(v*SR));r=int(.06*SR);e[ia:ib]=g0;e[ib:ib+r]=np.linspace(g0,1,r)[:len(e[ib:ib+r])]
        if ia>0:e[max(0,ia-r):ia]=np.linspace(1,g0,r)[-len(e[max(0,ia-r):ia]):]
        y*=e[:,None]
    y*=10**((-17-l)/20) if np.isfinite(l) else 1;add('nar',y,at,1.0);NP.append((g,at,at+len(y)/SR))
# ---------- music cues  (id, file, start shot/time, trim, gain)
def st(id):return next(a for a,s in shots if s['id']==id)
MUS=[('m1_0',0.4,15.5,.5),('m2_0',st('keys')-2.6,26,.5),('m3_0',st('geneva')+.2,39.5,.5),('m4_0',st('w1a')-.2,22,.55),('m5_0',st('noise')-.3,17.6,.45),('m6_0',st('again')+.6,57,.6),('m7_0',st('stop')-.4,11.5,.5),('m8_0',st('answer')+6.0,17,.5)]
for k,a,d,g in MUS:
    x=load(f'{k}.mp3');n=min(len(x),int(d*SR));x=x[:n].copy();fo=int(1.2*SR);x[-fo:]*=np.linspace(1,0,fo)[:,None]**1.3;fi=int(.3*SR);x[:fi]*=np.linspace(0,1,fi)[:,None];add('mus',norm(x,.8),a,g)
# silence under the joke: "Great."
gs=st('great')
def gate(bus,a,b,g,fade=.35):
    e=np.ones(N);ia,ib=int(a*SR),int(b*SR);f=int(fade*SR);e[ia:ib]=g;e[max(0,ia-f):ia]=np.linspace(1,g,ia-max(0,ia-f));e[ib:ib+f]=np.linspace(g,1,f);BUS[bus]*=e[:,None]
gate('mus',gs-.4,gs+4.6,0.0,.8)
cs=st('cup');gate('mus',cs-.1,cs+3.1,.22,.25)   # a hush for "Of the tea."
# ducking
env=np.abs(BUS['nar']).max(1);from scipy.ndimage import maximum_filter1d,uniform_filter1d
env=uniform_filter1d(maximum_filter1d(env,int(.35*SR))>.02,int(.3*SR),mode='nearest').astype(float) if False else uniform_filter1d((maximum_filter1d(env,int(.35*SR))>.02).astype(float),int(.3*SR))
BUS['mus']*=(1-.55*env)[:,None];BUS['amb']*=(1-.5*env)[:,None];BUS['sfx']*=(1-.35*env)[:,None]
# short room reverb on sfx+nar a bit
def verb(x,w,len_=1.1,seed=1):
    r=np.random.default_rng(seed);n=int(len_*SR);ir=r.standard_normal((n,2))*np.exp(-np.arange(n)/SR*5.2)[:,None];ir[:int(.012*SR)]=0;ir/=np.sqrt((ir**2).sum(0));from scipy.signal import fftconvolve
    return x+w*np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
BUS['sfx']=verb(BUS['sfx'],.16);BUS['nar']=verb(BUS['nar'],.05,.7,2)
mix=BUS['nar']*1.0+BUS['mus']*.8+BUS['sfx']*.9+BUS['amb']*.9
f=int(1.5*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]
l=meter.integrated_loudness(mix);mix*=10**((-16-l)/20);pk=np.abs(mix).max()
sf.write('mix_raw.wav',mix.astype(np.float32),SR,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i','mix_raw.wav','-af','aresample=192000,alimiter=limit=0.84:level=disabled:attack=3:release=70,aresample=48000','-c:a','pcm_s24le','mix.wav'],check=True)
for k in BUS:sf.write(f'bus_{k}.wav',BUS[k].astype(np.float32),SR)
print('loud',l,'peak',pk,'total',T);json.dump(NP,open('narpos.json','w'))
print([ (a,round(b,1),round(c,1)) for a,b,c in NP])
