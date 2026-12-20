"""The shots of the film.   python film.py      reads data/tl.json (python tl.py), writes film.json for render.py
All times are seconds of the film. w('04a','ring') = the moment that word begins; w('04a','ring',end=1) = when it ends; w('02a','steam',2) = the second 'steam' of that line."""
import json,os,re,math
H=os.path.dirname(os.path.abspath(__file__))
import tl
from tempo import BEAT,snap,turn
TL=tl.plan();json.dump(TL,open(H+'/data/tl.json','w'),ensure_ascii=False);LN={l['id']:l for l in TL['lines']};norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
def w(k,word,n=1,end=0):
    for x in LN[k]['words']:
        if norm(x[0])==norm(word):
            n-=1
            if n==0:return x[2 if end else 1]
    raise KeyError((k,word))
a=lambda k:LN[k]['t0'];b=lambda k:LN[k]['t1']
SHOTS=[];FPS=24;R3=lambda t:round(round(t*FPS)/FPS,5)
def shot(id,t0,cam,kin=None,**k):
    "a shot begins at t0 and lasts until the next one begins"
    SHOTS.append(dict(id=id,t0=R3(t0),cam=cam,kin=kin or dict(s='main',mt=11*24+16.4),**k))
def two(t0,t1,p,q,e='io'):return [[t0,p,e],[t1,q]]
def path(L,sm=.22):
    "a camera that goes through several places without stopping: L = [(time, place), ...]; one key a picture, softened over sm seconds"
    import numpy as np;from scipy.interpolate import PchipInterpolator as PI_;from scipy.ndimage import gaussian_filter1d as gf
    t0,t1=L[0][0],L[-1][0];n=max(2,int(math.ceil((t1-t0)*FPS))+1);T=np.array([t0+i/FPS for i in range(n)]);A=np.array([c for _,c in L],float);f=PI_([t for t,_ in L],A);m=int(sm*FPS*4)+1
    X_=np.concatenate([t0-np.arange(m,0,-1)/FPS,T,T[-1]+np.arange(1,m+1)/FPS]);V=f(np.clip(X_,t0,t1))
    V[:m]=V[m]+(V[m]-V[m+1])*np.arange(m,0,-1)[:,None];V[-m:]=V[-m-1]+(V[-m-1]-V[-m-2])*np.arange(1,m+1)[:,None]   # the drift at both ends goes on outside
    V=gf(V,sm*FPS,axis=0,mode='nearest')[m:-m];return [[round(float(t),5),[round(float(v),5) for v in c],'lin'] for t,c in zip(T,V)]
exec(open(H+'/shots.py').read())
# shots in which hundreds of thin rods are only two or three dots across get twice as many samples: with 48 they came out soft and shimmered (measured on 03c against a picture with 320)
FINE=dict.fromkeys('02b 02e 02f 02h 02l 03a 05a 05d 05e 05g 05i 06f 06i 06o 06p 08d 08j 08k 08m 08n 08o 09a 09k 09p 09q 10a 10b 10g 10n 10o 10q 10s 10u 10y 10A1 10D1 10E1 10G1 11k 11n 11q 11r 12a 12b 13a 13e'.split(),96)
def finish():
    for s,n in zip(SHOTS,SHOTS[1:]+[None]):
        s['t1']=n['t0'] if n else R3(TL['dur'])
        if s['id'] in FINE:s['spp']=FINE[s['id']]
        assert s['t1']>s['t0'],(s['id'],s['t0'],s['t1'])
    json.dump(dict(ver='1',env=ENV0,dur=TL['dur'],shots=SHOTS),open(H+'/film.json','w'));return SHOTS
if __name__=='__main__':
    finish();n=0
    for s in SHOTS:print(s['id'].ljust(9),f"{int(s['t0']//60)}:{s['t0']%60:05.2f}",f"{s['t1']-s['t0']:5.2f}");n+=round((s['t1']-s['t0'])*FPS)
    print(len(SHOTS),'shots',n,'pictures')
