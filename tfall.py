# sparkle filter over every shot that has thin wires, as soon as all the frames of the shot are here.  tfall.py [procs] [minutes]   writes fin3_tf/
import os,sys,time,subprocess
sys.path.insert(0,'/home/user/w/am');os.chdir('/home/user/w/am');import edit3 as E
P=int(sys.argv[1]) if len(sys.argv)>1 else 2;T=float(sys.argv[2])*60 if len(sys.argv)>2 else 0
R={**{i:2 for i in('wide','again','again2','answer')},**{i:1 for i in('tower','car0','turn','w1a','w1b','w2','rods','w3','dance','bail','the','tea3','is','cool1','cool2','hot','q2','bang','m1','m4','cold','stop')}}
SRC='/home/user/w/fin3/';DST='/home/user/w/fin3_tf/';os.makedirs(DST,exist_ok=True)
J=[];a=0
for s in E.S:
    k=round(s['dur']*24)
    if s['id'] in R:J.append((s['id'],a,a+k,R[s['id']]))
    a+=k
run=[];done=set();t0=time.time()
def old(a,b): # a source frame that is newer than its filtered copy makes the copy stale
    for i in range(a,b):
        s,d=SRC+f'f{i:05d}.jpg',DST+f'f{i:05d}.jpg'
        if os.path.exists(d) and os.path.getmtime(s)>os.path.getmtime(d):os.remove(d)
while True:
    run=[(n,p) for n,p in run if p.poll() is None]
    for n,a,b,r in J:
        if n in done or len(run)>=P:continue
        if not all(os.path.exists(SRC+f'f{i:05d}.jpg') for i in range(a,b)):continue
        old(a,b);done.add(n)
        if all(os.path.exists(DST+f'f{i:05d}.jpg') for i in range(a,b)):continue
        print(time.strftime('%H:%M:%S'),n,a,b,'r',r,flush=True)
        run.append((n,subprocess.Popen(['nice','-n','12','/home/user/w/ve2/bin/python','/home/user/w/tfilter.py',str(a),str(b),'--src',SRC,'--dst',DST,'--r',str(r)],stdout=subprocess.DEVNULL)))
    if not run and (len(done)==len(J) or time.time()-t0>T):break
    if time.time()-t0>T and len(run)==0:break
    time.sleep(3)
print('filtered',len(done),'of',len(J),'shots',len(os.listdir(DST)),'frames')
