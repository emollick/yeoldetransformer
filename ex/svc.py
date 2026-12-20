"""Titania's end of the explainer film. Fetches the branch explainer-film, runs the jobs in ex/q, sends small results back on the branch explainer-out.
Everything stays inside the base folder (D:\\cth\\explainer). Start: run.cmd (it starts this again when it ends).   Stop: create a file named STOP in the base folder.
A job is a file ex/q/NAME.json: {"cmd":["{BL}","-b",...], "gpu":1, "t":3600, "prio":5}.  In cmd: {BL} Blender, {PY} Python, {NODE} node, {FF} ffmpeg, {SRC} the fetched code, {OUT} the job's own folder (what is put there comes back), {B} the base folder.
ex/q/_conf.json: {"gpu": how many graphics jobs at once, "rest": seconds since 1970; if it is newer than the start of a job, the job is stopped and nothing is begun until it is 0, "kill": [names]}
   "hours": 0 for no limits by the clock (otherwise those of machine.json count)
A computer with rules of its own has a file machine.json in the base folder: {"name":"moth","jobs":"qm","out":"explainer-out-moth","hours":[2,10]}. Jobs come from ex/qm then, results go to that branch, and outside
those hours (the computer's own clock) nothing runs but jobs marked "anytime" (short ones without the graphics card, and only while "free" GB of memory, 6 if not given, are free): what is running is stopped three minutes before the end and goes on where it stopped the next night."""
import os,sys,time,json,subprocess,threading,shutil,hashlib,traceback,ctypes,re,tempfile,glob
B=os.path.dirname(os.path.abspath(sys.argv[1])) if len(sys.argv)>1 and sys.argv[1].endswith('run.cmd') else os.path.abspath(sys.argv[1] if len(sys.argv)>1 else r'D:\cth\explainer')
J=lambda *q:os.path.join(B,*q);M={}
try:M=json.load(open(J('machine.json'),encoding='utf-8-sig'))
except OSError:pass
conf={}
SRC=J('src');OUTR=J('outrepo');RES=J('res');LOG=J('svc.log');REPO=os.environ.get('EX_REPO','https://github.com/emollick/yeoldetransformer.git');BR='explainer-film';OB=M.get('out','explainer-out');JOBS=M.get('jobs','q')
def mayrun():
    "is it inside this computer's hours?"
    h=conf.get('hours',M.get('hours'))                                         # "hours" in _conf.json goes before machine.json; 0: at all times
    if not h:return True
    x=time.localtime();x=x.tm_hour+x.tm_min/60;return h[0]<=x<h[1]-.05
WIN=os.name=='nt';CTH=os.path.dirname(B)
BL=os.path.join(CTH,'blender-5.2.5-windows-x64','blender.exe') if WIN else os.environ.get('EX_BL','blender');PY=sys.executable;FF=os.path.join(CTH,'py','Lib','site-packages','imageio_ffmpeg','binaries','ffmpeg-win-x86_64-v9.0.2.exe') if WIN else 'ffmpeg'
if WIN and not os.path.exists(BL):BL=(glob.glob(os.path.join(CTH,'blender*','blender.exe'))+glob.glob(os.path.join(CTH,'*','blender*','blender.exe'))+[BL])[0]
if WIN and not os.path.exists(FF):FF=(glob.glob(os.path.join(B,'py','Lib','site-packages','imageio_ffmpeg','binaries','ffmpeg*.exe'))+glob.glob(os.path.join(CTH,'*','Lib','site-packages','imageio_ffmpeg','binaries','ffmpeg*.exe'))+[FF])[0]
def nodeexe():
    try:
        import nodejs_wheel,glob;d=os.path.dirname(nodejs_wheel.__file__);c=[*glob.glob(os.path.join(d,'**','node.exe'),recursive=True),*glob.glob(os.path.join(d,'**','bin','node'),recursive=True)];return c[0]
    except Exception:return 'node'
NODE=nodeexe()
if os.path.isabs(NODE):os.environ['PATH']=os.path.dirname(NODE)+os.pathsep+os.environ.get('PATH','')
for d in(RES,J('tmp'),J('fr'),J('scene')):os.makedirs(d,exist_ok=True)
ENV={**os.environ,'TMP':J('tmp'),'TEMP':J('tmp'),'EX_BASE':B,'EX_NODE':NODE,'EX_FF':FF,'GIT_TERMINAL_PROMPT':'0','GIT_HTTP_LOW_SPEED_LIMIT':'2000','GIT_HTTP_LOW_SPEED_TIME':'60','PYTHONIOENCODING':'utf-8'}
NW=dict(creationflags=0x08000000) if WIN else {};LOW=dict(creationflags=0x08000000|0x4000) if WIN else {}
lk=threading.Lock();gl=threading.Lock();MINE=hashlib.sha1(open(os.path.abspath(__file__),'rb').read()).hexdigest();started=time.time()
def log(*q):
    s=time.strftime('%m-%d %H:%M:%S ')+' '.join(str(x) for x in q)
    with lk:
        with open(LOG,'a',encoding='utf-8') as f:f.write(s+'\n')
    print(s,flush=True)
def kill(p):
    if WIN:
        try:subprocess.run(['taskkill','/F','/T','/PID',str(p.pid)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=30,**NW)
        except Exception:pass
    else:p.kill()
def run(c,cwd=None,t=300):
    "the output goes into a file, not a pipe: on Windows a grandchild (git-remote-https) keeps a pipe open after its parent was stopped, and the wait for it never ends"
    try:
        with tempfile.TemporaryFile() as f:
            p=subprocess.Popen(c,cwd=cwd,env=ENV,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,**NW)
            try:code=p.wait(t);x=''
            except subprocess.TimeoutExpired:
                kill(p);code=99;x=' timeout'
                try:p.wait(15)
                except subprocess.TimeoutExpired:pass
            f.seek(0);return code,f.read().decode('utf-8','replace')+x
    except Exception as e:return 98,repr(e)
def ram():
    if not WIN:return 99.,99.
    class M(ctypes.Structure):_fields_=[('l',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in('tp','ap','tpf','apf','tv','av','aev')]
    m=M();m.l=ctypes.sizeof(M);ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m));return round(m.ap/2**30,1),round(m.apf/2**30,1)
def gpu():
    c,o=run(['nvidia-smi','--query-gpu=memory.free,utilization.gpu,temperature.gpu','--format=csv,noheader,nounits'],t=20);return o.strip()[:60]
def setup():
    for d in(SRC,OUTR):                                                        # left over when the computer went off in the middle of something
        for q in('index.lock','HEAD.lock','shallow.lock','config.lock'):
            try:os.remove(os.path.join(d,'.git',q))
            except OSError:pass
    if os.path.exists(os.path.join(OUTR,'.git')) and run(['git','status','--porcelain'],cwd=OUTR,t=120)[0]:broken('status')
    if not os.path.exists(os.path.join(SRC,'.git')):log('clone',run(['git','clone','--depth','1','--single-branch','-b',BR,REPO,SRC],t=900))
    if not os.path.exists(os.path.join(OUTR,'.git')):
        os.makedirs(OUTR,exist_ok=True);run(['git','init','-q','-b',OB],cwd=OUTR);run(['git','remote','add','origin',REPO],cwd=OUTR)
        c,o=run(['git','fetch','--depth','1','origin',OB],cwd=OUTR)
        if c==0:run(['git','checkout','-f','-B',OB,'FETCH_HEAD'],cwd=OUTR)
    for k,v in(('user.name','Claude Code'),('user.email','noreply@anthropic.com'),('core.autocrlf','false'),('gc.auto','0')):
        for d in(SRC,OUTR):run(['git','config',k,v],cwd=d)
def broken(why):
    "files written in the last minute before a power cut are full of noughts, git's own files too: begin that folder anew from the branch"
    n=OUTR+time.strftime('.broken-%m%d-%H%M%S');log('outrepo is broken',str(why)[-200:],'-> kept as',n)
    try:os.replace(OUTR,n)
    except OSError as e:log('cannot move it',e)
head=['']
def fetch():
    c,o=run(['git','ls-remote','origin','refs/heads/'+BR],cwd=SRC,t=45)
    if c or not o.split():return False
    sha=o.split()[0]
    if sha==head[0]:return True
    c,o=run(['git','fetch','--depth','1','origin',BR],cwd=SRC,t=300)
    if c:log('fetch',o[-200:]);return False
    c,o=run(['git','reset','--hard','FETCH_HEAD'],cwd=SRC)
    if c:
        log('reset',o[-200:])
        try:os.remove(os.path.join(SRC,'.git','index.lock'))
        except OSError:pass
        return False
    head[0]=sha;log('now at',sha[:9]);return True
done=set();failed=set();running={};told=set()
for q,F in((done,'done.txt'),(failed,'failed.txt')):
    try:q.update(open(J(F),encoding='utf-8').read().split())
    except OSError:pass
def finish(n,ok=True):
    with lk:
        for q,F in((done,'done.txt'),)+(() if ok else ((failed,'failed.txt'),)):
            q.add(n)
            with open(J(F),'a',encoding='utf-8') as f:f.write(n+'\n')
dirty=threading.Event()
def push(msg):
    "small results travel on their own branch; the folders of the last 60 jobs stay in it"
    with gl:
        try:
            os.makedirs(os.path.join(OUTR,'r'),exist_ok=True);st={'time':time.strftime('%Y-%m-%d %H:%M:%S'),'head':head[0][:9],'may run':mayrun(),'running':{k:round(time.time()-v['t0']) for k,v in running.items()},'ram':ram(),'gpu':gpu(),'done':len(done),'failed':sorted(failed)[-20:],'disk':round(shutil.disk_usage(B).free/2**30)}
            json.dump(st,open(os.path.join(OUTR,'state.json'),'w'),indent=1)
            L=sorted(os.listdir(os.path.join(OUTR,'r')),key=lambda x:os.path.getmtime(os.path.join(OUTR,'r',x)))
            for x in L[:-60]:shutil.rmtree(os.path.join(OUTR,'r',x),ignore_errors=True)
            c,o=run(['git','add','-A'],cwd=OUTR);c2,o2=run(['git','commit','-q','-m',msg],cwd=OUTR)
            if c or c2 and 'nothing to commit' not in o2 and 'nothing added' not in o2:broken(o+o2);setup();return False
            for k in range(3):
                c,o=run(['git','push','-f','origin',OB],cwd=OUTR,t=200)
                if c==0:return True
                time.sleep(3*2**k)
            log('push failed',o[-300:])
        except Exception:log('push',traceback.format_exc()[-600:])
    return False
def give(n,out,lg,extra):
    d=os.path.join(OUTR,'r',n);shutil.rmtree(d,ignore_errors=True);os.makedirs(d,exist_ok=True)
    for q,_,fs in os.walk(out):
        for f in fs:
            p=os.path.join(q,f);r=os.path.relpath(p,out)
            if os.path.getsize(p)<45e6:os.makedirs(os.path.dirname(os.path.join(d,r)) or d,exist_ok=True);shutil.copyfile(p,os.path.join(d,r))
            else:extra.setdefault('big',[]).append(r)
    try:t=open(lg,encoding='utf-8',errors='replace').read()
    except OSError:t=''
    open(os.path.join(d,'log.txt'),'w',encoding='utf-8').write(t if len(t)<30000 else t[:6000]+'\n.....\n'+t[-24000:]);json.dump(extra,open(os.path.join(d,'status.json'),'w'),indent=1)
def job(n,j):
    out=os.path.join(RES,n);shutil.rmtree(out,ignore_errors=True);os.makedirs(out);lg=J('tmp',n+'.log');F={'{BL}':BL,'{PY}':PY,'{NODE}':NODE,'{FF}':FF,'{SRC}':SRC,'{OUT}':out,'{B}':B}
    def sub(s):
        for k,v in F.items():s=s.replace(k,v)
        return s
    c=[sub(str(x)) for x in j['cmd']];t0=time.time();code=None
    try:
        with open(lg,'wb') as f:p=subprocess.Popen(c,cwd=sub(j.get('cwd','{SRC}')),env={**ENV,'EX_OUT':out,**{k:sub(str(v)) for k,v in j.get('env',{}).items()}},stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,**LOW)
        running[n]['p']=p;last=time.time()
        while True:
            try:code=p.wait(2);break
            except subprocess.TimeoutExpired:pass
            if time.time()-t0>j.get('t',3600):kill(p);code='timeout';break
            if n in conf.get('kill',[]) or conf.get('rest',0)>t0 or os.path.exists(J('STOP')) or not mayrun() and not j.get('anytime'):kill(p);code='stopped';break
            if time.time()-last>j.get('beat',90):last=time.time();give(n,out,lg,{'running':round(time.time()-t0)});dirty.set()
    except Exception:code=traceback.format_exc()[-800:]
    s=round(time.time()-t0,1);log(n,'ended',code,s,'s');x={'code':code,'seconds':s,'cmd':c};give(n,out,lg,x);big=x.get('big')
    if code!='stopped' or n in conf.get('kill',[]):finish(n,code==0)
    if j.get('clean',1) and not big:shutil.rmtree(out,ignore_errors=True)   # files too big for the branch stay here
    running.pop(n,None);dirty.set()
def pusher():
    last=0
    while True:
        dirty.wait(60)
        if dirty.is_set() or time.time()-last>(180 if running else 900):dirty.clear();push('results');last=time.time()
        time.sleep(2)
def main():
    global conf
    log('start',MINE[:8],'node',NODE,'blender',BL if os.path.exists(BL) or not WIN else 'NOT FOUND','ffmpeg',FF if os.path.exists(FF) or not WIN else 'NOT FOUND',M or '');setup();fetch();dirty.set();threading.Thread(target=pusher,daemon=True).start();n=0
    while not os.path.exists(J('STOP')):
        try:
            fetch();q=os.path.join(SRC,'ex',JOBS)
            try:conf=json.load(open(os.path.join(q,'_conf.json'),encoding='utf-8'))    # exchanged as a whole: the threads of the running jobs read it at any moment
            except Exception:pass
            new=hashlib.sha1(open(os.path.join(SRC,'ex','svc.py'),'rb').read()).hexdigest()!=MINE
            if new and not running:log('newer service, starting again');time.sleep(1);os._exit(0)
            L=[]
            for f in sorted(os.listdir(q)) if os.path.isdir(q) else []:
                k=f[:-5]
                if f.endswith('.json') and f[0]!='_' and k not in done and k not in running:
                    try:L.append((json.load(open(os.path.join(q,f),encoding='utf-8')),k))
                    except Exception as e:log('bad job',f,e);finish(k)
            L.sort(key=lambda x:(x[0].get('prio',5),x[1]))
            for j,k in L:
                if new or conf.get('rest',0)>started and conf.get('rest',0)!=0:break
                if j.get('day') and mayrun():continue                                      # a try before the night; too late for it now
                if not mayrun():
                    if not j.get('anytime'):continue
                    if ram()[0]<j.get('free',6):                                   # somebody works on this computer by day: only with memory to spare, otherwise wait for the hours
                        if k not in told:told.add(k);log(k,'waits, only',ram()[0],'GB of memory free')
                        continue
                if j.get('after') and (j['after'] not in done or j['after'] in failed):continue
                g=j.get('gpu',1);use=sum(v['g'] for v in running.values());cp=sum(1 for v in running.values() if not v['g'])
                if g and use+g>conf.get('gpu',1) or not g and cp>=conf.get('cpu',2):continue
                if running and ram()[1]<conf.get('minram',5):continue
                running[k]={'t0':time.time(),'g':g};log('begin',k);threading.Thread(target=job,args=(k,j),daemon=True).start();time.sleep(1)
        except Exception:log(traceback.format_exc()[-800:])
        n+=1;time.sleep(4 if mayrun() else 45)
    log('STOP found');[kill(v['p']) for v in list(running.values()) if v.get('p')];time.sleep(3);os._exit(0)
main()
