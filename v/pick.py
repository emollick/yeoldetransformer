import subprocess,json,glob,re,parselmouth,numpy as np
from nar import G
import concurrent.futures as cf
norm=lambda s:re.sub(r'[^a-z0-9 ]','',re.sub(r'\[.*?\]','',s).lower()).split()
def ck(f):
    k,n=f[2:-4].rsplit('_',1)
    d=json.loads(subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/speech-to-text','-F','model_id=scribe_v3','-F','file=@'+f],capture_output=True,text=True).stdout)
    import difflib
    a=norm(G[k]);b=norm(d.get('text',''));num={'96':'ninety six','12':'twelve'}
    sm=difflib.SequenceMatcher(None,a,b).ratio()
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ac','1','-ar','22050','tmp_%s.wav'%f[2:-4]])
    s=parselmouth.Sound('tmp_%s.wav'%f[2:-4]);p=s.to_pitch(.01,90,450).selected_array['frequency'];p=p[p>0];sd=(12*np.log2(p/np.median(p))).std()
    return k,n,round(sm,3),round(sd,2),d.get('text','')
with cf.ThreadPoolExecutor(3) as ex:R=list(ex.map(ck,sorted([f for k in 'g2 g3 g3c g4 g7b g8 g9'.split() for f in glob.glob(f'n_{k}_?.mp3')])))
for r in R:print(r[:4],r[4][:400] if r[2]<.97 else '')
best={}
for k,n,sm,sd,_ in R:
    sc=sm*20+sd
    if k not in best or sc>best[k][1]:best[k]=(n,sc)
print({k:v[0] for k,v in best.items()});json.dump({**json.load(open('best_old.json')),**{k:v[0] for k,v in best.items()}},open('best.json','w'))
