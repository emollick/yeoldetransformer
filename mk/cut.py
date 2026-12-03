# cut.py : put THE WORKS (the making-of) together from its scenes.
#   cd /home/user/w/mk && /home/user/w/ve/bin/python cut.py <cmd>
#   plan   the timeline, from snd/probe_sNN.json (make those with probe.py after a scene changes)
#   mix    snd/mix.wav: narration, music, the machine's sounds, the pen, the room
#   srt    works.srt (subtitles, from the recorded word times)
#   rough  works_rough.mp4 from the 640 px previews (prev/sNN.mp4) and snd/mix.wav, to check the cut
#   film   works.mp4 from the full-size parts (parts/sNN_*.mkv, made by run.py final) and snd/mix.wav
import sys,os,json,glob,subprocess,random,re
import numpy as np
H='/home/user/w/mk';SD=H+'/snd';FS='/home/user/w/snd';FPS=24;XF=15      # cross-dissolve between scenes, in frames
ORDER=['s00','s02','s03','s05','s04','s06','s07','s08','s09','s10','s11','s12','s13','s14','s15','s16']
SR=48000
PD=os.environ.get('WORKS_PROBES',SD)      # where the probes are (a test can point elsewhere)
P={s:json.load(open(f'{PD}/probe_{s}.json')) for s in ORDER if os.path.exists(f'{PD}/probe_{s}.json')}
miss=[s for s in ORDER if s not in P]
if miss:print('no probe yet for',' '.join(miss),'(run probe.py); they are left out',file=sys.stderr)
ORD=[s for s in ORDER if s in P]
ST={};f=0
for s in ORD:ST[s]=f;f+=P[s]['nf']-XF
NF=f+XF;TOT=NF/FPS
TIM=json.load(open(H+'/timing.json'))
def T(s,line=None,word=None,d=0.,n=1):
    """film time (s) of the start of scene s, or of a line in it, or of the n-th time a word is said in that line"""
    t=ST[s]/FPS
    if line is None:return t+d
    t+=P[s]['lines'][line]['t0']
    if word is None:return t+d
    c=0
    for w,a,b in TIM[line]['words']:
        if re.sub(r"[^\w']",'',w).lower()==word.lower():
            c+=1
            if c==n:return t+a+d
    raise KeyError(f'{word} not in {line}')
cmd=sys.argv[1] if len(sys.argv)>1 else 'plan'
if cmd=='plan':
    for s in ORD:
        p=P[s];print(s,'from %6.2f to %6.2f  (%5.2f s)'%(ST[s]/FPS,(ST[s]+p['nf'])/FPS,p['dur']),'  '.join('%s %.1f'%(n,ST[s]/FPS+v['t0']) for n,v in p['lines'].items()))
    print('total %.2f s, %d frames'%(TOT,NF));sys.exit()
# ------------------------------------------------------------------ sound
if cmd=='mix':
    import soundfile as sf,pyloudnorm as pyln
    from scipy.ndimage import uniform_filter1d,maximum_filter1d
    from scipy.signal import fftconvolve
    N=int((TOT+.5)*SR);rng=random.Random(5);meter=pyln.Meter(SR)
    BUS={k:np.zeros((N,2)) for k in('nar','mus','sfx','amb')}
    def load(p):
        w=SD+'/cache_'+os.path.basename(p)+'.wav'
        if not os.path.exists(w) or os.path.getmtime(w)<os.path.getmtime(p):subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ac','2','-ar',str(SR),w],check=True)
        a,_=sf.read(w);return a if a.ndim==2 else np.stack([a,a],1)
    def norm(a,pk=.8):return a/(np.abs(a).max()+1e-9)*pk
    def add(bus,a,t,g=1.,pan=0.):
        i=int(round(t*SR))
        if i<0:a=a[-i:];i=0
        if i>=N:return
        n=min(len(a),N-i);BUS[bus][i:i+n]+=a[:n]*g*np.array([min(1,1-pan),min(1,1+pan)])
    def env(a,fi,fo):
        a=a.copy();i=int(fi*SR);o=int(fo*SR)
        if i:a[:i]*=np.linspace(0,1,i)[:,None]
        if o:a[-o:]*=(np.linspace(1,0,o)**1.3)[:,None]
        return a
    # ---- narration, each line to -18 LUFS
    NP=[]
    for s in ORD:
        for n,v in P[s]['lines'].items():
            a=load(v['file']);l=meter.integrated_loudness(a);a=a*10**((-18-l)/20);t=T(s,n);add('nar',a,t);NP.append((n,t,t+len(a)/SR))
    # ---- music: (file, start, end, gain, fade in, fade out)
    def mus(f,a,b,g,fi=.6,fo=1.8):
        x=load(f);n=min(len(x),int((b-a)*SR));add('mus',env(norm(x[:n],.8),fi,min(fo,n/SR/2)),a,g)
    has=lambda *s:all(q in ST for q in s)
    end=lambda s:(ST[s]+P[s]['nf'])/FPS
    MUS=[]
    if has('s00'):MUS.append((FS+'/m1_0.mp3',T('s00','N1',d=-.35),T('s00','N1',d=-.35)+17,.5,.2,2.5))
    if has('s03','s05'):MUS.append((SD+'/w2_0.mp3',T('s03',d=.2),T('s05',d=.4),.42,.8,1.4))
    if has('s05','s07'):MUS.append((SD+'/w3_0.mp3',T('s05',d=.1),T('s07',d=.4),.45,.6,1.8))
    if has('s07','s09'):MUS.append((SD+'/w4_0.mp3',T('s07',d=.1),T('s09',d=.4),.42,.6,1.8))
    if has('s09','s11'):MUS.append((SD+'/w5_0.mp3',T('s09',d=.1),T('s11',d=.4),.42,.6,1.8))
    if has('s11','s12'):MUS.append((SD+'/w6_0.mp3',T('s11',d=.1),T('s12',d=.5),.42,.6,1.2))
    if has('s12'):MUS.append((FS+'/m5_0.mp3',T('s12',d=.2),min(T('s12',d=19.2),end('s12')+.3),.42,.4,1.0))
    if has('s13','s14'):MUS.append((SD+'/w7_0.mp3',T('s13',d=.1),T('s14',d=.4),.42,.6,1.5))
    if has('s14','s15'):MUS.append((SD+'/w8_0.mp3',T('s14',d=.1),T('s14','N14c','me',d=-.6),.38,.6,2.2))
    if has('s15'):MUS.append((FS+'/m8_0.mp3',T('s15',d=7.9),T('s15',d=24.4),.5,.3,1.5))   # starts with the push into the cup; the end card may hold longer
    for q in MUS:mus(*q)
    # ---- the machine's own sounds, where a scene runs it (events by machine time, as in the film's mix)
    EV={e['c']:e for e in json.load(open(FS+'/evt.json'))}
    HIT={5:17.45,6:17.42,7:17.45,8:17.424,9:17.474,10:17.43,11:17.496,12:17.45}
    def events(c,ses):
        e=EV.get(c) if not ses else None;c0=c*24;o=[(c0+.5,'comb',.5),(c0+.68,'tick',.9),(c0+.9,'comb',.35)]
        for k in list(range(1,17))+[23]:o+=[(c0+k+.43,'clack',1.),(c0+k+.5,'comb',.8)]
        forced=e['forced'] if e else c<5
        o+=[(c0+17.6,'key',1.)] if forced else [(c0+HIT.get(c,17.45),'bar',1.)]
        o+=[(c0+18.3,'gate',1.),(c0+18.55,'gate2',.6),(c0+(e['arrive'] if e else 21.)+.2,'plate',1.),(c0+(e['bell'] if e else 20.9),'bell',.8),(c0+22.7,'tick',.8)]
        return o
    A={k:[norm(load(f'{FS}/{k}_{n}.mp3')) for n in(0,1)] for k in('clack','comb','tick','key','gate','plate','bell','bar')};A['gate2']=A['gate']
    V={'clack':.5,'comb':.45,'tick':.35,'key':.6,'gate':.55,'gate2':.4,'plate':.6,'bell':.6,'bar':.6}
    MACH=dict(s05=.55,s06=.45,s07=.4,s08=.4,s09=.35,s10=.4,s11=.4,s12=.6,s13=.5,s14=.3)   # how loud the machine is in each scene
    spd_all=np.zeros(N);chain=np.zeros(N);run={}
    for s in ORD:
        p=P[s];g0=MACH.get(s,.3);t0=ST[s]/FPS;mt=[(q[0][0],json.dumps(q[0][1],sort_keys=True) if q[0][1] else None) if q else None for q in p['mt']]
        last={};spd=np.zeros(p['nf']);ch=np.zeros(p['nf'])
        for i in range(p['nf']-1):
            a,b=mt[i],mt[i+1]
            if not a or not b or a[1]!=b[1]:continue
            m0,m1=a[0],b[0];d=m1-m0;sp=d*FPS
            if d<=0 or d>3:continue
            spd[i]=sp;ch[i]=1. if 18.8<(m0%24)<22.3 and sp>.2 else 0.
            for c in range(int(m0//24),int(m1//24)+1):
                for m,nm,g in events(c,a[1]):
                    if not(m0<m<=m1):continue
                    t=t0+(i+(m-m0)/d)/FPS;gg=g*g0
                    if nm in('clack','comb') and sp>7:gg*=max(.12,7/sp*.7)
                    if nm in last and t-last[nm]<.06:continue
                    last[nm]=t;k=A[nm][1] if nm=='bar' else A[nm][rng.randrange(2)]
                    add('sfx',k,t-(.02 if nm!='bar' else 1.10),gg*V[nm],(rng.random()-.5)*.4)
        i0=int(t0*SR);ts=np.arange(p['nf'])/FPS;tt=np.arange(int(p['nf']/FPS*SR))/SR;n=min(len(tt),N-i0)
        spd_all[i0:i0+n]=np.maximum(spd_all[i0:i0+n],np.interp(tt[:n],ts,spd)*g0/.5);chain[i0:i0+n]=np.maximum(chain[i0:i0+n],np.interp(tt[:n],ts,ch)*g0/.5)
        run[s]=float((spd>0).mean())
    def bed(f,g,gain):
        a=norm(load(f),.7);k=int(.5*SR);b=a.copy();b[:k]=a[:k]*np.linspace(0,1,k)[:,None]+a[-k:]*np.linspace(1,0,k)[:,None];b=b[:-k]
        rep=np.tile(b,(N//len(b)+1,1))[:N];gg=uniform_filter1d(gain,int(.25*SR));return rep*(g*gg)[:,None]
    moving=np.clip(spd_all/2.5,0,1)**.5
    BUS['amb']+=bed(FS+'/gears_0.mp3',.09,moving)
    BUS['amb']+=bed(FS+'/chain_0.mp3',.3,np.clip(chain,0,1.5))
    def sc(s,a=0.,b=None):
        e=np.zeros(N)
        if s in ST:i=int(T(s,d=a)*SR);j=int((T(s,d=b) if b is not None else end(s))*SR);e[i:j]=1
        return e
    BUS['amb']+=bed(FS+'/disc_0.mp3',.16,np.clip(spd_all/.05,0,1)*sc('s08'))
    BUS['amb']+=bed(FS+'/strings_0.mp3',.14,np.clip(spd_all/2,0,1)*(sc('s09')+sc('s10')))
    BUS['amb']+=bed(FS+'/cams_0.mp3',.14,moving*sc('s11'))
    # ---- the pen: a bed that follows how much is being drawn on
    pen=np.zeros(N)
    for s in ORD:
        p=P[s];i0=int(ST[s]/FPS*SR);ts=np.arange(p['nf'])/FPS;tt=np.arange(int(p['nf']/FPS*SR))/SR;n=min(len(tt),N-i0)
        pen[i0:i0+n]=np.maximum(pen[i0:i0+n],np.interp(tt[:n],ts,np.clip(np.array(p['pen'])/2.5,0,1)**.6))
    BUS['amb']+=bed(SD+'/pen_0.mp3',.22,pen)
    # ---- the room, and paper laid down at the big turns
    BUS['amb']+=bed(SD+'/office_0.mp3',.07,np.ones(N))
    add('sfx',norm(load(SD+'/paper_0.mp3')),.05,.18)
    for i,s in enumerate(['s05','s09','s13','s14','s15']):
        if s in ST:add('sfx',norm(load(SD+f'/paper_{i%2}.mp3')),T(s,d=-.35),.14)
    if 's14' in ST:
        for i,w in enumerate(['brass','string','gallery','tea']):
            try:add('sfx',norm(load(SD+f'/erase_{i%2}.mp3')),T('s14','N14c',w,d=.15),.16)
            except KeyError:pass
    # ---- silence for "And me."
    def gate(bus,a,b,g,fade=.35):
        e=np.ones(N);ia,ib=int(a*SR),int(b*SR);fd=int(fade*SR);e[ia:ib]=g;e[max(0,ia-fd):ia]=np.linspace(1,g,ia-max(0,ia-fd));e[ib:ib+fd]=np.linspace(g,1,len(e[ib:ib+fd]));BUS[bus]*=e[:,None]
    if 's14' in ST:
        me=T('s14','N14c','me');gate('amb',me-1.2,me+1.6,.25,.6);gate('sfx',me-1.2,me+1.6,.0,.6);gate('mus',me-.9,me+1.6,.0,.6)
    # ---- ducking under the voice, a little room on the effects
    ev=np.abs(BUS['nar']).max(1);ev=uniform_filter1d((maximum_filter1d(ev,int(.35*SR))>.02).astype(float),int(.3*SR))
    BUS['mus']*=(1-.5*ev)[:,None];BUS['amb']*=(1-.45*ev)[:,None];BUS['sfx']*=(1-.35*ev)[:,None]
    def verb(x,w,len_=1.1,seed=1):
        r=np.random.default_rng(seed);n=int(len_*SR);ir=r.standard_normal((n,2))*np.exp(-np.arange(n)/SR*5.2)[:,None];ir[:int(.012*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
        return x+w*np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
    BUS['sfx']=verb(BUS['sfx'],.16);BUS['nar']=verb(BUS['nar'],.04,.7,2)
    mix=BUS['nar']+BUS['mus']*.8+BUS['sfx']*.9+BUS['amb']*.9
    fo=int(1.2*SR);mix[-fo:]*=np.linspace(1,0,fo)[:,None]
    l=meter.integrated_loudness(mix);mix*=10**((-16-l)/20)
    sf.write(SD+'/mix_raw.wav',mix.astype(np.float32),SR,subtype='FLOAT')
    subprocess.run(['ffmpeg','-v','error','-y','-i',SD+'/mix_raw.wav','-af','aresample=192000,alimiter=limit=0.84:level=disabled:attack=3:release=70,aresample=48000','-c:a','pcm_s24le',SD+'/mix.wav'],check=True)
    for k in BUS:sf.write(f'{SD}/bus_{k}.wav',BUS[k].astype(np.float32),SR)
    json.dump(dict(nar=NP,total=TOT,run=run),open(SD+'/mix.json','w'),indent=0)
    print('mix.wav %.1f s, loudness was %.1f LUFS'%(TOT,l),'machine running:',' '.join('%s %.0f%%'%(s,100*v) for s,v in run.items() if v));sys.exit()
# ------------------------------------------------------------------ subtitles
if cmd=='srt':
    def ts(t):t=max(0,t);return '%02d:%02d:%02d,%03d'%(t//3600,t%3600//60,t%60,round(t%1*1000)%1000)
    cues=[]
    for s in ORD:
        for n in P[s]['lines']:
            t0=T(s,n);W=TIM[n]['words'];cur=[]
            W=[q for q in W if re.search(r'\w',q[0])]          # a pause is written as ... and is not a word
            for j,(w,a,b) in enumerate(W):
                cur.append((w,a,b));txt=' '.join(q[0] for q in cur);e=w.rstrip('"\u201d\'')[-1:]
                brk=j==len(W)-1 or e in '.?!' or (len(txt)>34 and e in ',:;') or len(txt+' '+W[j+1][0])>84
                if brk:cues.append([t0+cur[0][1],t0+cur[-1][2]+.35,txt]);cur=[]
    for a,b in zip(cues,cues[1:]):a[1]=min(a[1],b[0]-.04)
    WEAK={'and','the','a','an','of','to','is','it','in','by','on','as','its','that','your','what','with','for','at','be','but','or','so','than'}
    START={'and','with','for','to','from','as','that','by','in','on','so','because','where','which','or','but','than','while'}
    def wrap(t):
        if len(t)<=42:return t
        w=t.split(' ');best=None
        for i in range(1,len(w)):
            l1,l2=' '.join(w[:i]),' '.join(w[i:]);sc=max(len(l1),len(l2))+(0 if l1.rstrip('"\u201d')[-1] in ',.;:?!' else 14)+(9 if w[i-1].lower() in WEAK else 0)-(5 if w[i].lower() in START else 0)+(100 if max(len(l1),len(l2))>42 else 0)
            if best is None or sc<best[0]:best=(sc,l1+'\n'+l2)
        return best[1]
    o=open(H+'/works.srt','w')
    for i,(a,b,t) in enumerate(cues,1):o.write(f'{i}\n{ts(a)} --> {ts(b)}\n{wrap(t.replace("...","…"))}\n\n')
    print(H+'/works.srt',len(cues),'cues');sys.exit()
# ------------------------------------------------------------------ picture
def joined(srcs,out,w,crf):
    """srcs: one video file per scene, in ORD; cross-dissolve XF frames between them, add the mix"""
    inp=[]
    for f in srcs:inp+=['-i',f]
    fl=[f'[{i}:v]fps={FPS},scale={w}:-2,setsar=1,format=yuv420p,settb=AVTB[i{i}]' for i in range(len(srcs))];prev='i0'
    for i in range(1,len(srcs)):
        fl.append(f'[{prev}][i{i}]xfade=transition=fade:duration={XF/FPS:.6f}:offset={ST[ORD[i]]/FPS:.6f}[v{i}]');prev=f'v{i}'
    c=['ffmpeg','-y','-v','error']+inp+['-i',SD+'/mix.wav','-filter_complex',';'.join(fl),'-map',f'[{prev}]','-map',f'{len(srcs)}:a','-t','%.3f'%TOT,
       '-c:v','libx264','-crf',str(crf),'-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','256k',out]
    subprocess.run(c,check=True);print(out)
if cmd=='rough':
    for s in ORD:
        f=f'{H}/prev/{s}.mp4'
        if not os.path.exists(f):sys.exit('no preview '+f)
    joined([f'{H}/prev/{s}.mp4' for s in ORD],H+'/works_rough.mp4',640,23)
if cmd=='film':
    srcs=[]
    for s in ORD:
        ps=sorted(glob.glob(f'{H}/parts/{s}_[0-9][0-9][0-9][0-9][0-9].mkv'));need=-(-P[s]['nf']//48)
        if len(ps)!=need:sys.exit(f'{s}: {len(ps)} of {need} parts rendered')
        lst=f'{H}/parts/{s}.txt';open(lst,'w').write(''.join(f"file '{p}'\n" for p in ps))
        o=f'{H}/parts/{s}_all.mkv';subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',lst,'-c','copy',o],check=True);srcs.append(o)
    joined(srcs,H+'/works.mp4',1920,16)
