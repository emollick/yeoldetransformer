# prof.py : where does the time of a frame go?
import sys,time,cProfile,pstats,io,os
sys.argv=['film_worker.py','0','1','/home/user/w/am/prev/prof','--only','1500','--res','1920x804','--spp','9','--mb','1','--threads','4']
os.makedirs('/home/user/w/am/prev/prof',exist_ok=True)
src=open('/home/user/w/am/film_worker.py').read()
i=src.index("fl=[f for f in fl if a.only or want(f)]")
exec(compile(src[:i],'film_worker_head','exec'))
def t(fr,spp,label):
    for s in shots:s['spp']=spp
    d=f'{a.out}/f{fr:05d}.jpg'
    if os.path.exists(d):os.replace(d,d+'.old')
    t0=time.time();one(fr);print(label,fr,'spp',spp,'total',round(time.time()-t0,2),flush=True)
t(1500,9,'first');t(1501,1,'one sample');t(1502,9,'nine');t(300,1,'wide one sample');t(301,18,'wide 18');t(302,8,'wide 8')
pr=cProfile.Profile();pr.enable();t(1503,1,'profiled');pr.disable();s=io.StringIO();pstats.Stats(pr,stream=s).sort_stats('cumulative').print_stats(22);print(s.getvalue()[:3500])
Q.put(None);th.join()
