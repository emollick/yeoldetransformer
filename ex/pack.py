"""Runs beside the rendering on Titania: every finished shot becomes a small film (1280 x 720) and one full picture, so that they can be looked at elsewhere; the pictures themselves stay in FR.
   python pack.py FR OUT --hours 14 [--res 1920x1080 --spp 48 --mb 1] [--once]"""
import os,sys,json,time,hashlib,argparse,subprocess,shutil
X=os.path.dirname(os.path.abspath(__file__));A=argparse.ArgumentParser();A.add_argument('fr');A.add_argument('out');A.add_argument('--hours',type=float,default=14);A.add_argument('--res',default='1920x1080');A.add_argument('--spp',type=int,default=48);A.add_argument('--mb',type=int,default=1);A.add_argument('--once',action='store_true');a=A.parse_args()
FF=os.environ.get('EX_FF','ffmpeg');P=os.path.join(os.path.dirname(os.path.abspath(a.fr)),'pack');os.makedirs(P,exist_ok=True);t0=time.time();N=lambda s:max(1,round((s['t1']-s['t0'])*24))
def key(s,F):return s['id']+'_'+hashlib.sha1(json.dumps([s,F.get('env'),F.get('ver','1'),a.res,a.spp,a.mb],sort_keys=True).encode()).hexdigest()[:8]
def field(s):                                                                   # the landscape shots have a name of their own (field/field.py)
    h=hashlib.sha1(b''.join(open(os.path.join(X,'field',f),'rb').read() for f in('field.py','path.py'))).hexdigest()[:8];return f"{s['id']}_{h}"
while True:
    F=json.load(open(X+'/film.json'));K=[(s,field(s) if s.get('field') else key(s,F)) for s in F['shots']];have=0;tot=0;L={}
    for s,k in K:
        d=os.path.join(a.fr,k);n=N(s);tot+=n;G=[f for f in os.listdir(d) if f.endswith('.jpg') and not f.endswith('.t.jpg')] if os.path.isdir(d) else [];have+=len(G);L[s['id']]=[len(G),n]
        v=os.path.join(P,k+'.mp4');j=os.path.join(P,k+'.jpg')
        if len(G)>=n and not os.path.exists(v):
            r=subprocess.run([FF,'-y','-v','error','-framerate','24','-i',os.path.join(d,'%05d.jpg'),'-vf','scale=1280:720:flags=lanczos','-c:v','libx264','-crf','22','-preset','slow','-pix_fmt','yuv420p',v+'.part.mp4'],capture_output=True,text=True)
            if r.returncode:print('FFMPEG',k,r.stderr[-300:],flush=True);continue
            os.replace(v+'.part.mp4',v);shutil.copyfile(os.path.join(d,f'{n//2:05d}.jpg'),j);print('packed',k,n,round(os.path.getsize(v)/1e6,2),'MB',flush=True)
        for q in(v,j):
            o=os.path.join(a.out,os.path.basename(q))
            if os.path.exists(q) and not os.path.exists(o):shutil.copyfile(q,o)
    W={k for _,k in K}
    for f in os.listdir(a.out):
        if f[:-4] not in W and f.endswith(('.mp4','.jpg')):os.remove(os.path.join(a.out,f))
    json.dump(dict(time=time.strftime('%Y-%m-%d %H:%M:%S'),have=have,total=tot,shots=L),open(os.path.join(a.out,'progress.json'),'w'));print(time.strftime('%H:%M'),have,'of',tot,flush=True)
    if a.once or have>=tot or time.time()-t0>a.hours*3600:break
    time.sleep(100)
