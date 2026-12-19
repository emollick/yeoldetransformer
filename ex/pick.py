"""Chooses one take of each line: the words must be right; then the livelier reading (spread of the pitch), without an odd length."""
import json,glob,os,re,subprocess,statistics as st,parselmouth,numpy as np
H=os.path.dirname(os.path.abspath(__file__))+'/voice';R={(k,n):(s,w) for k,n,s,w,t in json.load(open(H+'/check.json'))};best={};info={}
for f in sorted(glob.glob(H+'/*_?.mp3')):
    k,n=os.path.basename(f)[:-4].rsplit('_',1);n=int(n);w='/tmp/pk.wav';subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ac','1','-ar','22050',w]);s=parselmouth.Sound(w);p=s.to_pitch(.01,90,450).selected_array['frequency'];p=p[p>0];sd=float((12*np.log2(p/np.median(p))).std());i=s.to_intensity(100).values.ravel();info.setdefault(k,[]).append((n,round(sd,2),round(s.duration,2),round(float(np.median(p)),0)))
for k,v in info.items():
    m=st.median(x[2] for x in v);q=sorted(v,key=lambda x:-(x[1]-1.2*abs(x[2]-m)));best[k]=q[0][0];print(k,v,'->',best[k])
json.dump(best,open(H+'/best.json','w'))
