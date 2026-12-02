# copies finished frames of the last pass to local disk as they arrive; checks each is a whole JPEG; writes "stop" when all are here
import os,sys,time,json
S='/mnt/project-files/answering-machine/frames_v3/';D='/home/user/w/new3/';os.makedirs(D,exist_ok=True)
T=json.load(open('/home/user/w/am/todo.json'));W={f'f{n:05d}.jpg' for n in T}
from concurrent.futures import ThreadPoolExecutor
def cp(f):
    try:
        b=open(S+f,'rb').read()
        if len(b)<20000 or b[-2:]!=b'\xff\xd9':return f+' bad %d'%len(b)
        open(D+f+'.part','wb').write(b);os.replace(D+f+'.part',D+f);return None
    except Exception as e:return f+' '+str(e)
t0=time.time()
while time.time()-t0<6600:
    have=set(os.listdir(D));L=[f for f in os.listdir(S) if f in W and f not in have] if os.path.isdir(S) else []
    with ThreadPoolExecutor(6) as ex:R=list(ex.map(cp,L))
    bad=[r for r in R if r];n=len([f for f in os.listdir(D) if f in W])
    print(time.strftime('%H:%M:%S'),n,'of',len(W),'new',len(L),'bad',bad[:3],flush=True)
    if n>=len(W):break
    time.sleep(40)
