"""The narration as one track: every take put where its first word belongs (tl.json), made equally loud, cleaned a little.   python voice.py OUT.wav"""
import sys,os,json,subprocess
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.dirname(H)]
import loud
SR=48000;TL=json.load(open(os.path.dirname(H)+'/data/tl.json'))['lines'];V=os.environ.get('EX_VOICE',os.path.dirname(H)+'/voice')
def load(p,ch=1):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True,check=True).stdout;x=np.frombuffer(r,np.float32);return x if ch==1 else x.reshape(-1,ch)
def track(T=616.,level=-17.):
    n=int(T*SR);o=np.zeros(n,np.float32);G=[];X=[]
    for l in TL:
        x=load(f"{V}/{l['id']}_{l['take']}.mp3").astype(np.float64);c_=int(l.get('cut',0)*SR);x[:c_]=0;x=sosfiltfilt(butter(2,75,'high',fs=SR,output='sos'),x);X.append(x);G.append(level-loud.lufs(np.stack([x,x],1)))
    med=float(np.median(G))
    for l,x,g in zip(TL,X,G):
        g=med+np.clip(g-med,-3.5,3.5);x=x*10**(g/20);a=int(.004*SR);x[:a]*=np.linspace(0,1,a);b=int(.03*SR);x[-b:]*=np.linspace(1,0,b)
        for c,d in reversed(l.get('hold') or []):                             # pauses inside the line (tl.py): the recording is cut in a silent place and the rest comes later
            c=int(c*SR);f=int(.006*SR);p,q=x[:c].copy(),x[c:].copy();p[-f:]*=np.linspace(1,0,f);q[:f]*=np.linspace(0,1,f);x=np.concatenate([p,np.zeros(int(d*SR)),q])
        i=int((l['t0']-l['off'])*SR);e=min(n-i,len(x));o[i:i+e]+=x[:e].astype(np.float32)
    # evens out the loudest syllables: above -12 dB only a third of what is too much
    e=np.abs(o);k=int(.006*SR);from scipy.ndimage import maximum_filter1d,uniform_filter1d
    e=uniform_filter1d(maximum_filter1d(e,2*k),2*k);th=10**(-12/20);g=np.where(e>th,(np.maximum(e,1e-9)/th)**(-.45),1.);o*=uniform_filter1d(g,k).astype(np.float32)
    return o,G
def room(x,wet=.035,seed=2):
    "a trace of the gallery behind the voice"
    r=np.random.default_rng(seed);n=int(1.1*SR);t=np.arange(n)/SR;ir=r.standard_normal((n,2))*np.exp(-t*6.5)[:,None];ir[:int(.018*SR)]=0
    for a,g in((.023,.8),(.031,.6),(.043,.5),(.059,.35)):ir[int(a*SR)]+=g*8
    ir=sosfiltfilt(butter(2,[250,4500],'band',fs=SR,output='sos'),ir,axis=0);ir/=np.sqrt((ir**2).sum(0));w=np.stack([fftconvolve(x,ir[:,c])[:len(x)] for c in(0,1)],1);return (np.stack([x,x],1)+wet*3*w).astype(np.float32)
if __name__=='__main__':
    o,G=track();print('gain per line dB',' '.join(f"{l['id']}:{g:.1f}" for l,g in zip(TL,G)));y=room(o);print('loudness',round(loud.lufs(y),2),'peak dB',round(20*np.log10(np.abs(y).max()),2));sf.write(sys.argv[1],y,SR,subtype='FLOAT')
