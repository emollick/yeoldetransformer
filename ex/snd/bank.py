"""Makes the bank of recorded notes for play.py.   python bank.py SMPDIR
Sources, all free for any use: SMPDIR/vsco = VSCO 2 Community Edition by Versilian Studios (CC0; the maker's own download VSCO-2.1-XRNI, unpacked to vsco/x, inventory vsco/inv.json), SMPDIR/harp, glass = FreePats concert harp and glasses (CC0),
SMPDIR/iowa = University of Iowa, Musical Instrument Samples (vibraphone, bells, marimba).      Result: SMPDIR/bank3/NAME.npz (one array per note, 48 kHz, 16 bit) + NAME.json
Every note is trimmed to its beginning, its height measured (cents off), its loudness measured and brought to the same as its neighbours."""
import os,re,sys,json,glob,subprocess,numpy as np
from scipy.signal import resample_poly,butter,sosfiltfilt
D=sys.argv[1];SR=48000;OUT=D+'/bank3';os.makedirs(OUT,exist_ok=True);sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import loud
PC=dict(C=0,Db=1,D=2,Eb=3,E=4,F=5,Gb=6,G=7,Ab=8,A=9,Bb=10,B=11);PC.update({'C#':1,'D#':3,'F#':6,'G#':8,'A#':10})
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-af','aresample=48000:resampler=soxr:precision=28','-ac','2','-f','f32le','-'],capture_output=True)
    if not r.stdout:r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True)
    return np.frombuffer(r.stdout,np.float32).reshape(-1,2).copy()
def pitch(y,m):
    "how many half tones the note is off from midi m: the common period of its even part, looked for near m only; middle of many windows"
    f=440*2**((m-69)/12);o=[];u=[];n=int(max(.09,8/f)*SR);a=int(.12*SR)
    for i in range(a,min(len(y)-2*n,a+int(2.5*SR)),n):
        s=y[i:i+n]*np.hanning(n);F=np.fft.rfft(s,4*n);r=np.fft.irfft(np.abs(F)**2)[:n];lo,hi=int(SR/f/1.075),int(SR/f*1.075)+2
        if hi>=n-1 or r[0]<1e-9:continue
        k=lo+int(np.argmax(r[lo:hi]))
        if k in(lo,hi-1):continue
        d=(r[k-1]-r[k+1])/(2*(r[k-1]-2*r[k]+r[k+1])+1e-12);o.append(12*np.log2(SR/(k+d)/f));j=int(k/2);u.append(r[max(1,j-2):j+3].max()/r[k]>.93)
    if len(u)>2 and np.mean(u)>.7:print('   an octave higher?',m,round(float(np.mean(u)),2))
    return (float(np.median(o)),len(o)) if o else (0.,0)
def note(x,m,held):
    y=x.mean(1);h=240;n=len(y)//h;e=np.sqrt((y[:n*h].reshape(n,h)**2).mean(1));e=np.convolve(e,np.ones(3)/3,'same');pk=e.max();q=np.where(e>(.06 if held else .10)*pk)[0];a=max(0,q[0]*h-int(.004*SR))
    if not held:                                                              # plucked, struck: the beginning = where the sound rises fastest
        d=np.diff(e,prepend=0);i=int(np.argmax(d[:q[0]+80]>.25*d.max()));a=max(0,i*h-int(.006*SR))
    b=min(len(y),(np.where(e>.004*pk)[0][-1]+2)*h);z=x[a:b].copy();f=int(.003*SR);z[:f]*=np.linspace(0,1,f)[:,None];r=min(len(z)//3,int(.25*SR));z[-r:]*=np.linspace(1,0,r)[:,None]
    e2=e[a//h:b//h];lev=np.percentile(e2,85) if held else e2[:max(2,int(.25*SR/h))].max();at=int(np.argmax(e2>.6*lev))*h/SR;end=(np.where(e2>.35*lev)[0][-1])*h/SR
    c,k=pitch(z.mean(1),m);l=float(loud.curve(z[:int(6*SR)] if held else z[:int(1.2*SR)],.4,.05).max());return z,dict(m=m,c=round(c,3),nw=k,lev=l,at=round(at,3),end=round(float(end),2))
def save(name,L,held,hpf=.5):
    "L: [(x, midi, layer, take)]"
    A={};J=[]
    for x,m,dy,rr in L:
        f0=440*2**((m-69)/12);x=sosfiltfilt(butter(2,max(25,hpf*f0),'high',fs=SR,output='sos'),x,axis=0);z,i=note(x,m,held);i.update(dy=dy,rr=rr);J.append(i);A[f'n{len(J)-1}']=z
    for dy in sorted({i['dy'] for i in J}):                                   # the same loudness from note to note (a smooth line through all of them)
        K=[i for i in J if i['dy']==dy];ms=np.array([i['m'] for i in K]);l=np.array([i['lev'] for i in K]);p=np.polyfit(ms,l,min(2,len(set(ms))-1)) if len(set(ms))>2 else [l.mean()]
        for i in K:
            t=float(np.polyval(p,i['m']));u=.8*(t-i['lev']);i['fix']=round(u,2)
    for k,i in enumerate(J):
        g=10**((-20-i['lev'])/20)                                            # stored equally loud; how loud a layer is by nature stays in the list
        z=A[f'n{k}']*g;pk=np.abs(z).max();i['g']=round(float(20*np.log10(1/g)),2);s=max(1.,pk/.98);i['pk']=round(float(s),3);A[f'n{k}']=np.round(z/s*32767).astype(np.int16)
    np.savez(f'{OUT}/{name}.npz',**A);json.dump(J,open(f'{OUT}/{name}.json','w'));bad=[(i['m'],i['dy'],i['c']) for i in J if abs(i['c'])>.25]
    print(name.ljust(7),len(J),'notes',min(i['m'] for i in J),'-',max(i['m'] for i in J),'layers',sorted({i['dy'] for i in J}),'attack',np.round([min(i['at'] for i in J),np.median([i['at'] for i in J]),max(i['at'] for i in J)],2),'end',np.round([min(i['end'] for i in J),np.median([i['end'] for i in J])],1),'off',bad[:8],flush=True)
INV=json.load(open(D+'/vsco/inv.json'))
def vsco(name,src,held,only=None):
    L=[];S=INV[src];ly=sorted({(int(s['v0']),int(s['v1'])) for s in S},key=lambda v:v[0]+v[1]);cnt={}
    for s in S:
        b=int(s['base'])+(12 if name in('bell2','xyl') else 0);mid=(int(s['v0'])+int(s['v1']))/2;dy=0 if mid<50 else 1 if mid<78 else 2
        if int(s['v0'])==0 and int(s['v1'])==127:dy=1
        k=(b,dy);cnt[k]=cnt.get(k,-1)+1;L.append((load(D+'/vsco/'+s['f']),b,dy,cnt[k]))
    save(name,L,held)
def old(name):
    "from the first bank (harp, glasses; Iowa's vibraphone, bells and marimba, loud recordings only: the soft ones are mostly room noise)"
    z=np.load(f'{D}/bank2/{name}.npz');L=[];cnt={}
    for q in z.files:
        if q.endswith('_c'):continue
        m,d,st=q.split('_');m=int(m);one=name in('vib','bell','mar')
        if one and d!='mf':continue
        x=z[q].astype(np.float32);x=np.stack([x,x],1) if x.ndim==1 else x;dy=1 if one else 0 if d=='pp' else 2;cnt[(m,dy)]=cnt.get((m,dy),-1)+1;L.append((x.copy(),m,dy,cnt[(m,dy)]))
    save(name,L,0,.55)
JOBS=dict(vlnA=('ViolinEnsSusVib',1),vlaA=('ViolaEnsSusVib',1),celA=('CelloEnsSusVib',1),basA=('ContrabassSusVB',1),vlnT=('ViolinEnsTrem',1),vlaT=('ViolaEnsTrem',1),celT=('CelloEnsTrem',1),vlnS=('SViolinVib',1),
 flu=('FluteExpVib',1),flv=('FluteSusVib',1),obo=('OboeSusVib',1),clar=('ClarinetSus',1),bsn=('BassoonVib',1),bsnN=('BassoonSus',1),horn=('FHornSus',1),
 vlnP=('ViolinEnsPizz',0),vlaP=('ViolaEnsPizz',0),celP=('CelloEnsPizz',0),basP=('ContrabassPizz',0),vlnK=('ViolinEnsSpic',0),vlaK=('ViolaEnsSpic',0),celK=('CelloEnsSpic',0),basK=('ContrabassSpic',0),
 clarK=('ClarinetStac',0),bsnK=('BassoonStac',0),fluK=('FluteStac',0),oboK=('OboeStac',0),hornK=('FHornStac',0),up=('UprightPiano',0),up2=('VSUpright1',0),mar2=('Marimba',0),bell2=('Glockenspiel',0),tub=('TubularBells',0),xyl=('Xylophone',0),harp2=('Harp',0),orgP=('OrganQuietPedal',1),org=('OrganQuiet',1),tbn=('TromboneSus',1),tuba=('TubaSus',1),timp=('Timpani',0),timpR=('TimpaniRolls',1))
def noise(name,src):
    "things without a height: src = {key: part of the recording's name}"
    A={};J=[]
    for m,(pat,dy) in src.items():
        for rr,s in enumerate(sorted({s['f'] for s in INV['GM-StylePerc'] if re.search(pat,s['f'])})):
            x=load(D+'/vsco/'+s);y=np.abs(x).max(1);a=max(0,int(np.argmax(y>.02*y.max()))-200);x=x[a:];e=np.sqrt(np.convolve((x**2).mean(1),np.ones(4800)/4800,'same'));l=float(loud.curve(x,.4,.05).max());z=x*10**((-20-l)/20);s_=max(1.,np.abs(z).max()/.98);f=int(.3*SR);z[-f:]*=np.linspace(1,0,f)[:,None]
            J.append(dict(m=m,c=0.,nw=0,lev=l,at=.005,end=round(len(x)/SR,2),dy=dy,rr=rr,fix=0,g=round(l+20,2),pk=round(float(s_),3),top=round(float(np.argmax(e)/SR),3)));A[f'n{len(J)-1}']=np.round(z/s_*32767).astype(np.int16)
    np.savez(f'{OUT}/{name}.npz',**A);json.dump(J,open(f'{OUT}/{name}.json','w'));print(name,[(i['m'],i['dy'],i['top'],i['end']) for i in J])
def run(k):
    try:vsco(k,*JOBS[k]) if k in JOBS else old(k)
    except Exception as e:import traceback;print(k,'ERR',traceback.format_exc()[-400:],flush=True)
if __name__=='__main__':
    if len(sys.argv)<3 or 'cym' in sys.argv[2]:noise('cym',{60:('cresc-long',1),61:('cresc-median',1),62:('cresc-short',1),63:('suscymb1-hit_pp',0),64:('suscymb1-hit_mp',1),70:('triangle6-hit_v1',0),71:('triangle3-hit_v1',0),80:('belltree_stroke1',1),81:('belltree_stroke3',1),90:('bow-1',1),91:('bow-3',1)})
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as P:P.map(run,[k for k in sys.argv[2].split(',') if k!='cym'] if len(sys.argv)>2 else list(JOBS)+['harp','glass','vib','bell','mar'],chunksize=1)
