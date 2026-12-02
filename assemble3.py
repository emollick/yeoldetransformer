# puts the frames of the third cut together: kept frames (renumbered) + new frames; says what is missing
import os,sys,json
sys.path.insert(0,'/home/user/w/am');os.chdir('/home/user/w/am');import edit3 as E
FIN='/home/user/w/fin/';NEW='/home/user/w/new3/';OUT='/home/user/w/fin3/'
have={int(f[1:6]) for f in os.listdir(FIN) if f.startswith('f') and f.endswith('.jpg')}
new={int(f[1:6]) for f in os.listdir(NEW) if f.startswith('f') and f.endswith('.jpg')}
use,todo=E.plan(have)
def put(src,n):
    d=OUT+f'f{n:05d}.jpg'
    if os.path.exists(d):
        if os.path.samefile(src,d):return
        os.remove(d)
    os.link(src,d)
for n,o in use.items():
    if n not in new:put(FIN+f'f{o:05d}.jpg',n)
for n in new:put(NEW+f'f{n:05d}.jpg',n)
mis=[n for n in todo if n not in new]
for f in os.listdir(OUT):   # nothing stale may stay
    n=int(f[1:6])
    if n not in use and n not in new:os.remove(OUT+f);print('removed stale',f)
a=0;L=[]
for s in E.S:
    k=round(s['dur']*24);m=sum(1 for n in mis if a<=n<a+k);a+=k
    if m:L.append(f"{s['id']} {m}/{k}")
print('frames',E.N,'kept',len(use),'new',len(new),'missing',len(mis));print(' | '.join(L))
if '--todo' in sys.argv:
    # story order, but runs of six so that neighbours are made on one machine
    json.dump(mis,open('/home/user/w/am/todo.json','w'));print('todo.json',len(mis))
