"lists for ffmpeg: segs.py FR PARTS LIST.txt T0 T1 [--credits]  the finished parts of all shots that begin in [T0,T1), in film order; exit 1 when some are missing"
import sys,os,json,hashlib,glob
X='/home/user/w/ex';sys.path.insert(0,X);os.environ.setdefault('EX_NODE','node')
from shotlib import Shots
import comp
fr,P,out=sys.argv[1:4];T0,T1=map(float,sys.argv[4:6]);S=Shots();S.K.p.kill();base=comp.sig(*comp.SOURCES);have=[];miss=[]
for q in S.L:
    if not T0-.01<=q['t0']<T1-.01:continue
    d=os.path.join(fr,S.folder(q,'960x540',24,1));n=max(1,round((q['t1']-q['t0'])*24));st=[]
    for i in range(n):
        try:e=os.stat(os.path.join(d,f'{i:05d}.jpg'));st.append((e.st_size,int(e.st_mtime)))
        except OSError:st.append(None)
    k=hashlib.sha1(json.dumps([q,st,base,.45,None]).encode()).hexdigest()[:10];o=os.path.join(P,f"{q['id']}_{k}.mkv")
    (have if None not in st and os.path.exists(o) else miss).append((q['id'],o,n))
c=[]
if '--credits' in sys.argv:
    o=os.path.join(P,f'credits_{base[:10]}.mkv')
    (c if os.path.exists(o) else miss).append(('credits',o,252))
print(len(have),'there',sum(n for _,_,n in have),'pictures;',len(miss),'missing',' '.join(i for i,_,_ in miss))
if miss:sys.exit(1)
open(out,'w').write(''.join(f"file '{o}'\n" for _,o,_ in have+c));print('list written',sum(n for _,_,n in have+c),'pictures with credits' if c else 'pictures')
