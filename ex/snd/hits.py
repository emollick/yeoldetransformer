"""Builds every single sound of the machine out of recordings of real metal, cards, cups and switches (all CC0).   python hits.py CC0DIR OUTDIR [KIND,...]
A sound is put together from what really touches: the pins are ten light taps one after another, a tablet is a plate that rings plus the slot it falls into. The ring of a tablet and of the rod under the bar is tuned to
the note its word has in the music. Writes OUTDIR/KIND_i.wav and OUTDIR/hits.json: {KIND: [[file, moment of contact, word or None], ...]}"""
import sys,os,json,glob,subprocess
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
SR=48000;rng=np.random.default_rng(7);_i={};_c={}
N0={'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11};HZ=lambda n:440*2**((N0[n[:-1]]+12*(int(n[-1])+1)-69)/12)
WN={'IS':'E5','THE':'D5','TEA':'F#5','HOT':'A5','?':'B5','GREAT':'G5','QUESTION':'B5','!':'D6','.':'D5','EGG':'C#5','PERHAPS':'C#6','HUNGRY':'B4','NOT':'Bb4','MOON':'C#6','ROUND':'A4','TRAIN':'B4','LATE':'G5','CAT':'E5','QUEEN':'A5','GHOST':'G4','CHEESE':'D5','ASLEEP':'F#4','REAL':'E5','MINE':'A4'}
def load(n):
    "a recording by the end of its name; n@SECONDS starts there"
    if n not in _c:
        m,_,u=n.partition('@');p=min((q for q in FILES if q.endswith(m)),key=len);r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
        x=np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64);x=x-x.mean(0);u=float(u or 0);y=x[int(u*SR):];e=np.abs(y).max(1);w=e[:int(.12*SR)] if u else e;k=int(np.argmax(w>.3*w.max()));_c[n]=(y,k)
    return _c[n]
def layer(n,g=0.,pitch=1.,jit=.35,pre=.0025,ln=.5,tau=None,hp=None,lp=None,at=0.,jg=1.):
    "-> (samples, position of the contact)"
    x,k=load(n);r=pitch*2**(rng.normal(0,jit)/12);a=max(0,k-int(pre*SR*r));b=min(len(x),k+int(ln*SR*r));y=x[a:b];m=int(len(y)/r);p=np.arange(m)*r
    if r>1.02:y=sosfilt(butter(4,min(.98,.95/r),'low',output='sos'),y,axis=0)
    i=np.minimum(p.astype(int),len(y)-2);w=(p-i)[:,None];y=y[i]*(1-w)+y[i+1]*w;c=int((k-a)/r);t=np.maximum(0,np.arange(m)-c)/SR
    if tau:y=y*np.exp(-t/tau)[:,None]
    if hp:y=sosfilt(butter(2,hp,'high',fs=SR,output='sos'),y,axis=0)
    if lp:y=sosfilt(butter(2,lp,'low',fs=SR,output='sos'),y,axis=0)
    f=max(8,min(c,int(.0015*SR))) if pre<.01 else int(.02*SR);y[:f]*=np.linspace(0,1,f)[:,None];e=min(len(y)//3,int(.05*SR));y[-e:]*=np.linspace(1,0,e)[:,None]
    pk=np.abs(y[max(0,c-60):c+int(.05*SR)]).max()+1e-9;return y/pk*10**((g+rng.normal(0,jg))/20),c-int(at*SR)
def mix(L):
    c=max(q for _,q in L);n=max(c-q+len(y) for y,q in L);o=np.zeros((n,2))
    for y,q in L:o[c-q:c-q+len(y)]+=y
    return o,c
P4=['dull pings 4.wav@%s'%t for t in(.21,.68,1.163,2.1,2.613,3.154,4.097)];MT=['metal tapping.wav@%s'%t for t in(.453,.955,1.439,1.92,2.322,3.269,4.717)];P1=['dull pings.wav@%s'%t for t in(.468,1.077,1.726,2.374)]
C_=['card-slide-%d.ogg'%i for i in range(1,9)]+['card-place-1.ogg'];pick=lambda L:L[int(rng.integers(len(L)))]
def tuned(note,mode,lo,hi):
    f=HZ(note);r=f/mode
    while r<lo:r*=2
    while r>hi:r/=2
    return r
def pins(n,spread,g0=0.,lo=1.05,hi=1.7,stop=True):
    "light taps one after another: every pin has its own length and so its own pitch"
    t=np.sort(rng.random(n))**.8*spread;L=[layer(pick(P4+MT+P1),g0-6+rng.uniform(-6,1),rng.uniform(lo,hi),0,ln=.12,tau=.022,hp=900,at=-x) for x in t]
    if stop:L.append(layer(pick(MT),g0-3,.62,.3,ln=.2,tau=.04,lp=6000,at=-spread*.6))
    return L
def recipe(k,i,w):
    if k=='idx':return [layer('singlewind%d.wav'%(i%3+1),0,.88,.4,ln=.13,tau=.05),layer('metalLatch.ogg',-5,.80,.5,ln=.2,tau=.05),layer(pick(MT),-8,.40,.8,ln=.25,tau=.045),layer('thud3.wav',-7,1.25,.8,ln=.16,tau=.035,lp=1500),layer('clink1_0.wav',-8,tuned('AD'[i%2]+'5',1077,.54,1.1),.05,ln=.3,tau=.10)]
    if k=='pins':return pins(11,.030)
    if k=='pinsup':return pins(6,.045,-2,1.2,1.9,False)+[layer('metalLatch.ogg',-12,1.2,.6,ln=.1,tau=.02)]
    if k=='feel':return pins(4,.014,0,1.,1.4,False)
    if k=='clamp':return [layer('lock_02.ogg',-1,1.05,.6,ln=.18,tau=.05)]
    if k=='key':return [layer('lock_01.ogg',0,.92,.6,ln=.34,tau=.2),layer(pick(MT),-9,.7,.5,ln=.2,tau=.05)]
    if k=='touch':r=tuned(WN[w],3401,.55,1.1);return [layer(MT[0],0,r,.0,ln=.45,tau=.16),layer(pick(P4),-7,.5,.2,ln=.4,tau=.09),layer('thud3.wav',-6,.85,.5,ln=.2,tau=.05,lp=900),layer('clink1_0.wav',-10,tuned(WN[w],1077,.55,1.1),0,ln=.3,tau=.09)]
    if k=='fall':return [layer('lock_03.ogg',-2,.9,.6,ln=.22,tau=.07),layer(pick(P1),-8,.6,.5,ln=.2,tau=.04)]
    if k=='trig':return [layer('metalClick.ogg@.24',-1,1.05,.6,ln=.16,tau=.05)]
    if k=='hook':return [layer('metalLatch.ogg',-1,.95,.6,ln=.2,tau=.05),layer('clink2.wav',-7,.72,.5,ln=.24,tau=.06),layer('lock_02.ogg',-6,.8,.5,ln=.16,tau=.04,at=.035)]
    if k=='hang':return [layer('clink3.wav',-2,.78,.5,ln=.3,tau=.08),layer('clank1.wav',-5,.95,.4,pre=.01,ln=.4,tau=.12),layer('chain_01.ogg@.12',-9,.8,.6,pre=.01,ln=.3,tau=.12),layer(pick(MT),-8,.55,.5,ln=.25,tau=.06)]
    if k=='land':r=tuned(WN[w],1077,.54,1.1);return [layer('clink1_0.wav',0,r,.0,ln=.5,tau=.13),layer('clink3.wav',-8,r*1.02,.1,ln=.3,tau=.07),layer('thud3.wav',-3,.95,.4,ln=.24,tau=.06,lp=2200),layer(pick(P4),-11,.55,.4,ln=.3,tau=.07),layer('metalLatch.ogg',-9,.8,.5,ln=.15,tau=.04,at=-.016)]
    if k=='press':return [layer(pick(P1),0,.8,.6,ln=.12,tau=.025)]
    if k=='tooth':return [layer(P1[i%4],0,.62,.1,ln=.14,tau=.024,hp=500),layer(MT[(0,2,5,1,4,0)[i%6]],-2.5,.45,.1,ln=.14,tau=.024),layer('singlewind%d.wav'%(i%3+1),-4,1.,.15,ln=.06,tau=.014),layer('thud3.wav',-11,1.6,.1,ln=.07,tau=.014,lp=2500)]
    if k=='bevel':return [layer('thud3.wav',0,2.4,.1,ln=.04,tau=.007,lp=2600),layer(MT[4],-9,.36,.08,ln=.06,tau=.010,lp=3600)]
    if k=='card':return [layer(C_[i%9],0,1.,.7,pre=.09,ln=.12,tau=.06)]
    if k=='pick':return [layer(['card-slide-4.ogg','card-slide-7.ogg','card-slide-5.ogg','card-slide-8.ogg'][i%4],-2,1.12,.7,pre=.10,ln=.02,tau=.01,lp=9000)]
    if k=='tap':return [layer('chip-lay-3.ogg',0,1.05,.4,ln=.09,tau=.018,lp=2600)]
    if k=='lamp':return [layer('lightclunk1.wav',-3,.82,.4,pre=.01,ln=.3,tau=.12),layer('switch_01.ogg',-5,.62,.4,ln=.3,tau=.09),layer('thud2.wav',0,.70,.4,ln=.45,tau=.12,lp=1800),layer('metal_hit_01.ogg',-9,.8,.4,ln=.25,tau=.05),layer('lock_02.ogg',-7,.7,.5,ln=.2,tau=.06,at=.045)]
    if k=='bulb':return [layer(['switch_02.ogg','switch_01.ogg'][i%2],0,.95,.5,ln=.2,tau=.05),layer(pick(P1),-15,.8,.5,ln=.2,tau=.05)]
    if k=='lift':return [layer('scrape3.wav@.95',-12,1.,.2,pre=.05,ln=.3,tau=.12,at=.12),layer('clink1_0.wav',-3,1.1,.2,ln=.4,tau=.15),layer(MT[2],-5,.8,.2,ln=.4,tau=.12)]
    if k=='put':return [layer('clink1_0.wav',-2,.9,.2,ln=.4,tau=.12),layer('thud3.wav',-1,1.1,.2,ln=.25,tau=.06,lp=2500),layer(MT[2],-5,.7,.2,ln=.4,tau=.1),layer('metalLatch.ogg',-8,.9,.2,ln=.2,tau=.05,at=-.05)]
    if k=='slide':return [layer('scrape2.wav@.25',-8,.8,.3,pre=.02,ln=.9,lp=5000),layer(pick(MT),-6,.7,.3,ln=.2,tau=.05)]
    if k=='plate':return [layer(['bookPlace1.ogg','bookPlace3.ogg'][i%2],0,1.05,.3,pre=.03,ln=.25)]
    if k=='cut':return [layer('singlewind%d.wav'%(i%3+1),0,1.12,.3,ln=.12,tau=.04),layer('card-slide-1.ogg',-7,1.1,.4,pre=.03,ln=.08,tau=.04),layer(pick(P1),-12,.9,.3,ln=.2,tau=.03)]
    if k=='key_in':return [layer('lock_02.ogg',0,1.2,.2,ln=.2,tau=.06),layer(P1[2],-4,.9,.2,ln=.3,tau=.06)]
    if k=='clamped':return [layer('thud3.wav',-2,1.,.2,ln=.3,tau=.08),layer('metalLatch.ogg',-3,.75,.2,ln=.2,tau=.06),layer('clink3.wav',-6,.8,.2,ln=.35,tau=.1)]
    if k=='turnkey':return [layer(f'multiwind{1+i%2}.wav@{(.06,.04)[i%2]}',0,.95,.2,pre=.004,ln=.36)]
    if k=='photo':return [layer(['card-slide-7.ogg','card-slide-8.ogg'][i%2],0,.86,.3,pre=.15,ln=.12,tau=.05),layer('metalLatch.ogg',-9,.8,.4,ln=.16,tau=.05),layer(pick(MT),-13,.5,.4,ln=.2,tau=.05)]
    if k=='away':return [layer('card-slide-7.ogg',0,.9,.2,pre=.18,ln=.2)]
    if k=='cup':return [layer('dishes_04.ogg',0,1.02,0,ln=.55,tau=.2),layer('glass_02.ogg',-9,.8,0,ln=.3,tau=.08,at=-.02)]
    if k=='shutter':return [layer('metalClick.ogg@.24',0,1.55,.1,ln=.1,tau=.018,hp=700),layer('mouseclick1.wav',-3,.8,.1,ln=.05,tau=.02),layer('metalClick.ogg@.24',-2,1.2,.1,ln=.12,tau=.022,hp=500,at=-.075),layer('metalLatch.ogg',-7,1.5,.1,ln=.1,tau=.02,at=-.08),layer(P1[2],-12,.8,.1,ln=.1,tau=.02)]
    if k=='snip':return [layer('knifeSlice.ogg',-5,1.15,.2,pre=.05,ln=.16,tau=.05,hp=1200,at=.04),layer('metalLatch.ogg',0,1.45,.3,ln=.1,tau=.025),layer(MT[4],-9,.9,.2,ln=.12,tau=.03),layer('paper_03.ogg',-7,1.1,.2,pre=.03,ln=.2,tau=.06)]
    raise KeyError(k)
def whoosh():
    "the phone sends a message: a breath of noise that rises"
    n=int(.26*SR);t=np.arange(n)/SR;x=rng.standard_normal(n);y=np.zeros(n);B=24
    for j in range(B):f=420*2**(j/B*2.1);b=sosfilt(butter(2,[f*.9,f*1.1],'band',fs=SR,output='sos'),x);y+=b*np.exp(-((t-.05-.11*j/B)/.036)**2)
    y/=np.abs(y).max();return np.stack([y,y],1)*np.minimum(1,(n-np.arange(n))/2000)[:,None],int(.06*SR)
NUM=dict(idx=9,pins=12,pinsup=7,feel=5,clamp=4,key=5,fall=3,trig=3,hook=6,hang=6,press=4,card=18,pick=8,tap=7,lamp=6,bulb=6,lift=1,put=1,slide=2,plate=2,cut=3,key_in=1,clamped=1,turnkey=2,photo=8,away=1,cup=1,tooth=8,bevel=3,shutter=1,snip=2)
if __name__=='__main__':
    cc,out=sys.argv[1:3];want=sys.argv[3].split(',') if len(sys.argv)>3 else None;FILES=[f for f in glob.glob(cc+'/**/*',recursive=True) if f.lower().endswith(('.wav','.ogg','.flac')) and 'prev' not in f.lower()];os.makedirs(out,exist_ok=True)
    J=json.load(open(out+'/hits.json')) if os.path.exists(out+'/hits.json') else {}
    def save(k,i,w,y,c):
        y=y/np.abs(y[max(0,c-100):c+int(.06*SR)]).max()*.7;f=f"{k}_{i}{'_'+w if w else ''}.wav".replace('?','Q').replace('!','X').replace('_.','_P');m=np.abs(y).max()
        if m>.99:y*=.99/m
        sf.write(f'{out}/{f}',y.astype(np.float32),SR,subtype='FLOAT');J.setdefault(k,[]).append([f,round(c/SR,5),w])
    for k in list(NUM)+['touch','land','send']:
        if want and k not in want:continue
        J[k]=[]
        if k=='send':save(k,0,None,*whoosh())
        elif k in('touch','land'):
            for w in WN:
                for i in range(2 if k=='touch' else 3):save(k,i,w,*mix(recipe(k,i,w)))
        else:
            for i in range(NUM[k]):save(k,i,None,*mix(recipe(k,i,None)))
    json.dump(J,open(out+'/hits.json','w'),indent=0);print({k:len(v) for k,v in J.items()})
