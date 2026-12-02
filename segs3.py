# segs3.py [minutes]   third cut: encodes each stretch of the film as soon as all its frames are here (filtered ones where the filter runs), then joins them and adds the sound
import os,subprocess,time,sys,shutil
sys.path.insert(0,'/home/user/w/am');os.chdir('/home/user/w/am');import edit3 as E
F='/home/user/w/fin3/';T='/home/user/w/fin3_tf/';C='/home/user/w/fin3c/';OUT='/home/user/w/seg3/';os.makedirs(C,exist_ok=True);os.makedirs(OUT,exist_ok=True)
FILT={'wide','again','again2','answer','tower','car0','turn','w1a','w1b','w2','rods','w3','dance','bail','the','tea3','is','cool1','cool2','hot','q2','bang','m1','m4','cold','stop'}
N=E.N;sh=[];a=0
for s in E.S:
    k=round(s['dur']*24);sh+=[s['id']]*k;a+=k
B=[0]+[sh.index(x) for x in('fly','latch','comb','score','w3','bail','great','q2land','tea3','hot','answer')]+[N];SEG=list(zip(B[:-1],B[1:]));lim=float(sys.argv[1])*60 if len(sys.argv)>1 else 0;t0=time.time();done={}
def src(i):
    f=f'f{i:05d}.jpg'
    return (T if sh[i] in FILT else F)+f
def stamp(a,b):
    try:return max(os.path.getmtime(src(i)) for i in range(a,b))
    except FileNotFoundError:return None
extra=[os.path.getmtime(x) for x in('finish.py','film.json','fr.json','labels3.json','card.json')]
while True:
    for a,b in SEG:
        o=f'{OUT}s{a:05d}.mp4';st=stamp(a,b)
        if st is None:continue
        if os.path.exists(o) and os.path.getmtime(o)>max([st]+extra):done[a]=1;continue
        for i in range(a,b):
            d=C+f'f{i:05d}.jpg'
            if os.path.exists(d):
                if os.path.samefile(src(i),d):continue
                os.remove(d)
            os.link(src(i),d)
        to=b if b<N else 10**9;t=time.time()
        r=subprocess.run(['nice','-n','6','/home/user/w/ve/bin/python','finish.py',C,'none',o+'.part.mp4','--film','film.json','--frj','fr.json','--labels','labels3.json','--card','card.json','--from',str(a),'--to',str(to),'--crf','21'],capture_output=True,text=True)
        if r.returncode==0:os.replace(o+'.part.mp4',o);done[a]=1;print(time.strftime('%H:%M:%S'),'segment',a,b,round(time.time()-t),'s',round(os.path.getsize(o)/1e6,1),'MB',flush=True)
        else:print('FAILED',a,b,r.stderr[-400:],flush=True)
    if len(done)==len(SEG):
        open(OUT+'list.txt','w').write(''.join(f"file '{OUT}s{a:05d}.mp4'\n" for a,b in SEG))
        o='/home/user/w/the-answering-machine.mp4'
        r=subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',OUT+'list.txt','-i','/home/user/w/snd/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af','apad','-shortest','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=The Answering Machine',o],capture_output=True,text=True)
        print('JOINED',r.returncode,r.stderr[-300:],os.path.getsize(o)/1e6,'MB',flush=True);break
    if time.time()-t0>lim:print('missing segments',[a for a,b in SEG if a not in done]);break
    time.sleep(30)
