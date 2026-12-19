"""Cuts the recordings of single notes into a bank.   python bank.py SMPDIR
SMPDIR/iowa: University of Iowa, Musical Instrument Samples (free for any project); SMPDIR/harp, up, glass: FreePats concert harp, upright piano, glasses (CC0). Result: SMPDIR/bank/NAME.npz, keys MIDI_DYN_STRING"""
import os,re,sys,glob,subprocess,numpy as np
D=sys.argv[1];SR=48000;os.makedirs(D+'/bank',exist_ok=True)
PC=dict(C=0,Db=1,D=2,Eb=3,E=4,F=5,Gb=6,G=7,Ab=8,A=9,Bb=10,B=11);midi=lambda s:(lambda m:PC[m[1]]+12*(int(m[2])+1))(re.fullmatch(r'([A-G]b?)(\d)',s))
def load(p,ch=1):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;a=np.frombuffer(r,np.float32);return a.reshape(-1,ch) if ch>1 else a
def which(x,lo,hi):
    "which note between lo and hi it is (from the partials), how many hundredths beside it, and how sure"
    n=min(len(x),SR//2);i=int(.05*SR) if len(x)>n+int(.05*SR) else 0;s=x[i:i+n];s=(s-s.mean())*np.hanning(n);N=4*SR;P=np.abs(np.fft.rfft(s,N));df=SR/N;P=np.log(P+P.max()*1e-4);P-=np.log(1e-4)+P.max()-P.max();R=[]
    P=P-np.median(P[int(60/df):int(6000/df)])
    for m in range(lo-1,hi+2):
        f0=440*2**((m-69)/12);v=0;c=0;cw=0
        for h,wt in((1,1.),(2,.7),(3,.5),(4,.35),(5,.25)):
            a,b=int(f0*h*2**(-.45/12)/df),int(f0*h*2**(.45/12)/df)+1
            if b>=len(P):break
            k=a+int(np.argmax(P[a:b]));v+=wt*P[k];z=wt*max(0,P[k])**2;c+=z*12*np.log2(k*df/(f0*h));cw+=z
        R.append((v,m,c/(cw+1e-9)))
    R.sort(reverse=True);return R[0][1],R[0][2],R[0][0]-R[1][0]
def cut(x):
    "pieces between one attack and the next"
    h=SR//100;e=np.sqrt(np.convolve(x*x,np.ones(h*2)/(h*2),'same'))[::h];db=20*np.log10(e+1e-7);fl=np.percentile(db,5);top=np.percentile(db,99.5);th=max(fl+7,top-42);S=[];i=0;n=len(db)
    while i<n:
        if db[i]>th:
            j=i+8
            while j<n and not(db[j:j+12].max()<th-1) and not(j-i>25 and db[min(n-1,j+4)]-db[j-2]>9 and db[min(n-1,j+4)]>top-26):j+=1
            if j-i>12 and db[i:j].max()>top-28:S.append((max(0,i*h-int(.02*SR)),min(len(x),j*h+(int(.06*SR) if db[min(n-1,j)]<th else -int(.01*SR)))))
            i=j+1 if db[min(n-1,j)]<th else j
        else:i+=1
    return S
INST=dict(clar=r'BbClar\.(?P<d>pp|mf)\.(?P<r>\w+)\.aiff',vlnA=r'Violin\.arco\.(?P<d>pp|mf)\.sul(?P<s>[GDAE])\.(?P<r>\w+)\.aiff',vlnP=r'Violin\.pizz\.(?P<d>pp|mf)\.sul(?P<s>[GDAE])\.(?P<r>\w+)\.aiff',vlaA=r'Viola\.arco\.sul(?P<s>[CGDA])\.(?P<d>pp|mf)\.(?P<r>\w+)\.aiff',vlaP=r'Viola\.pizz\.sul(?P<s>[CGDA])\.(?P<d>pp|mf)\.(?P<r>\w+)\.aiff',
 celA=r'Cello\.arco\.(?P<d>pp|mf)\.sul(?P<s>[CGDA])\.(?P<r>\w+)\.aiff',celP=r'Cello\.pizz\.(?P<d>pp|mf)\.sul(?P<s>[CGDA])\.(?P<r>\w+)\.aiff',basA=r'Bass\.arco\.(?P<d>pp|mf)\.sul(?P<s>[EADG])\.(?P<r>\w+)\.aiff',basP=r'Bass\.pizz\.(?P<d>pp|mf)\.sul(?P<s>[EADG])\.(?P<r>\w+)\.aiff',
 horn=r'Horn\.(?P<d>pp|mf)\.(?P<r>\w+)\.aiff',bsn=r'Bassoon\.(?P<d>pp|mf)\.(?P<r>\w+)\.aiff',afl=r'AltoFlute\.(?P<d>pp|mf)\.(?P<r>\w+)\.aiff',vib=r'Vibraphone\.sustain\.(?P<d>pp|mf)\.(?P<r>\w+)\.aif',bell=r'bells\.plastic\.(?P<d>pp|mf)\.(?P<r>\w+)\.aif',mar=r'Marimba\.yarn\.(?P<d>pp|mf)\.(?P<r>\w+)\.aif')
def main(only):
    F=sorted(os.listdir(D+'/iowa'))
    for k,rx in INST.items():
        if only and k not in only:continue
        B={};bad=[]
        for f in F:
            m=re.fullmatch(rx,f)
            if not m:continue
            r=re.fullmatch(r'([A-G]b?\d)([A-G]b?\d)?',m['r'])
            if not r:bad.append(f);continue
            lo=midi(r[1]);hi=midi(r[2]) if r[2] else lo;x=load(f'{D}/iowa/{f}');s=m.groupdict().get('s') or 'x';G={}
            for a,b in cut(x):
                y=x[a:b].copy();q,c,sure=which(y,lo,hi)
                if lo<=q<=hi and sure>.25 and (q not in G or len(y)*min(1,np.abs(y).max()/(np.abs(G[q][0]).max()+1e-9))>len(G[q][0])*1.15):G[q]=(y,c)
            miss=[q for q in range(lo,hi+1) if q not in G]
            if miss:bad.append((f,'without',miss))
            for q,(y,c) in G.items():B[f'{q}_{m["d"]}_{s}']=(y,q+c)
        if not B:print(k,'nothing',bad);continue
        off=np.array([p-int(q.split('_')[0]) for q,(y,p) in B.items()]);oc=np.round(np.median(off)/12)*12;out={};w=[]
        for q,(y,p) in B.items():
            d=p-int(q.split('_')[0])-oc
            if abs(d)>.8:w.append((q,round(float(d),2)));continue
            out[q]=y.astype(np.float32);out[q+'_c']=np.float32(d)
        np.savez(f'{D}/bank/{k}.npz',**{q:v for q,v in out.items()});N=sorted({int(q.split('_')[0]) for q in out});print(k,len(out)//2,'notes',N[0],'-',N[-1],'octave',oc,'| odd',w[:12],len(w),'| not cut',bad,flush=True)
    for k,d,pat in(('harp','harp',r'([A-G])(\d)_(mf|f)(\d)\.wav'),('up','up',None),('glass','glass',None)):
        if only and k not in only:continue
        fs=glob.glob(f'{D}/{d}/**/*.sfz',recursive=True);sf=sorted(fs,key=len)[0];tx=open(sf,errors='replace').read();base=os.path.dirname(sf);R=[];G={}
        dp=re.search(r'default_path=(\S+)',tx);dp=dp[1] if dp else ''
        for blk in re.split(r'(?=<group>|<region>|<global>|<control>|<master>)',tx):
            o=dict(re.findall(r'(\w+)=(\S+)',blk))
            if blk.startswith('<region>'):R.append({**G,**o})
            elif blk.startswith(('<group>','<master>')):G=o
        out={};n=0
        for r in R:
            p=os.path.join(base,(dp+r['sample']).replace('\\','/'))
            if not os.path.exists(p):continue
            y=load(p,2);kc=r.get('pitch_keycenter',r.get('key'));kc=int(kc) if kc.lstrip('-').isdigit() else None
            if kc is None:continue
            dy='pp' if int(r.get('hivel',127))<100 else 'mf';i=0
            while f'{kc}_{dy}_{i}' in out:i+=1
            out[f'{kc}_{dy}_{i}']=y;out[f'{kc}_{dy}_{i}_c']=np.float32(-float(r.get('tune',0))/100);n+=1
        np.savez(f'{D}/bank/{k}.npz',**out);N=sorted({int(q.split('_')[0]) for q in out});print(k,n,'notes',N[0],N[-1],sf,flush=True)
if __name__=='__main__':main(sys.argv[2:])
