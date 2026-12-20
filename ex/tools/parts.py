"which parts of the assembly are there: parts.py FR PARTS [T1]  -> prints how many of the shots that end before T1 are done; writes PARTS/list_have.txt (in film order) when all of them are"
import sys,os,json,hashlib
X='/home/user/w/ex';sys.path.insert(0,X);os.environ.setdefault('EX_NODE','node')
from shotlib import Shots
import comp
fr,P=sys.argv[1:3];T1=float(sys.argv[3]) if len(sys.argv)>3 else 1e9
S=Shots();S.K.p.kill();base=comp.sig(*comp.SOURCES);have=[];miss=[]
for q in S.L:
    if q['t1']>T1+.01:continue
    d=os.path.join(fr,S.folder(q,'960x540',24,1));n=max(1,round((q['t1']-q['t0'])*24));st=[]
    for i in range(n):
        try:e=os.stat(os.path.join(d,f'{i:05d}.jpg'));st.append((e.st_size,int(e.st_mtime)))
        except OSError:st.append(None)
    k=hashlib.sha1(json.dumps([q,st,base,.45,None]).encode()).hexdigest()[:10];o=os.path.join(P,f"{q['id']}_{k}.mkv")
    (have if None not in st and os.path.exists(o) else miss).append((q['id'],o,n))
print(len(have),'there,',len(miss),'missing',sum(n for _,_,n in miss),'pictures:',' '.join(i for i,_,_ in miss)[:400])
if not miss:open(os.path.join(P,'list_have.txt'),'w').write(''.join(f"file '{o}'\n" for _,o,_ in have));print('list written',sum(n for _,_,n in have),'pictures')
sys.exit(0 if not miss else 1)
