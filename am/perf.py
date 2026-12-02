# where the time of a film frame goes
import sys,os,time,json
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
src=open(H+'/film_worker.py').read()
i=src.index("SK=set(a.skip.split(','))")
sys.argv=['film_worker.py','0','1','X','--shots','film_new.json','--only','1','--outdir','/home/user/w/revs/perf','--procs','1','--res','1920x804','--spp','8','--mb','1']
exec(compile(src[:i],'fw','exec'))
import bpy
c=sc.cycles
def run(tag,fr):
    d=f'{a.out}/f{fr:05d}.jpg'
    if os.path.exists(d):os.remove(d)
    t=time.time();one(fr);Q.join() if False else None
    print('P',tag,fr,round(time.time()-t,1),flush=True);time.sleep(.5)
    try:os.replace(d,f'{a.out}/{tag}_{fr:05d}.jpg')
    except Exception as e:
        time.sleep(2)
        try:os.replace(d,f'{a.out}/{tag}_{fr:05d}.jpg')
        except Exception as e:print(e)
for fr in (int(x) for x in os.environ.get('FR','2150').split(',')):
    run('warm',fr)
    run('base',fr)
    a.mb=0;run('nomb',fr);a.mb=1
    spp=a.spp
    S=[s for s in shots if s['id']==FM.locate(shots,fr)[0]['id']][0];o=S.get('spp');S['spp']=1;run('spp1',fr)
    if o is None:del S['spp']
    else:S['spp']=o
    c.use_denoising=False;run('noden',fr);c.use_denoising=True
    c.denoising_prefilter='FAST';run('prefast',fr);c.denoising_prefilter='ACCURATE'
    c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.use_light_tree=False;run('notree',fr);c.use_light_tree=True
    c.max_bounces=3;c.glossy_bounces=2;run('b3',fr);c.max_bounces=4;c.glossy_bounces=3
    c.adaptive_threshold=.1;run('ad1',fr);c.adaptive_threshold=.04
    c.ao_bounces_render=c.ao_bounces=1
    c.sampling_pattern
    sc.render.threads_mode='FIXED';sc.render.threads=2;run('th2',fr);sc.render.threads=1;sc.render.threads_mode='AUTO'
Q.put(None);th.join();print('PERF DONE',flush=True)
