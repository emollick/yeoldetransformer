"""What camera and machine do at a time, without Blender: for the numbers and labels that go over the finished pictures.
   S=Shots(); s=S.at(t); fr=S.kin(s,t); cam=S.cam(s,t,fr['nodes']); cam.px((x,y,z)) -> dot of the 1920 x 1080 picture and distance"""
import json,math,os,subprocess,threading,hashlib
import numpy as np
X=os.path.dirname(os.path.abspath(__file__));FPS=24;W,H=1920,1080
EZ=dict(io=lambda x:x*x*x*(x*(6*x-15)+10),lin=lambda x:x,o=lambda x:1-(1-x)**2.2,i=lambda x:x**2.2,s=lambda x:x*x*(3-2*x),step=lambda x:0.,oi=lambda x:.35*x+.65*x*x*(3-2*x))
def lerp(p,q,k):
    if isinstance(p,(list,tuple)):return [lerp(x,y,k) for x,y in zip(p,q)]
    if isinstance(p,str):return p
    return p+(q-p)*k
def ev(v,t,ease='s'):
    if not(isinstance(v,list) and v and isinstance(v[0],list)):return v
    if t<=v[0][0]:return v[0][1]
    for p,q in zip(v,v[1:]):
        if t<q[0]:e=EZ[p[2] if len(p)>2 else ease];return lerp(p[1],q[1],e((t-p[0])/(q[0]-p[0])))
    return v[-1][1]
def kinq(s,t):
    k=s.get('kin') or dict(s='main',mt=11*24+16.4);o={}
    for n,v in(k.get('o') or {}).items():
        if n=='wt':o['wt']=[[w[0],w[1],w[2],round(ev(w[3],t),5)] for w in v]
        elif n in('round','tea','t','lift'):o[n]=round(ev(v,t,'lin' if n=='round' else 's'),5)
        elif n=='rec':o['rec']=v
        elif n=='u':o['u']=[round(x,5) for x in ev(v,t)]
        else:o[n]=v
    q=dict(s=k['s'],mt=round(ev(k.get('mt',0),t,'lin'),5),ft=round(t+k.get('ft',0),5))
    if o:q['o']=o
    return q
class Kin:
    "the machine's movements, from kin.mjs"
    def __init__(s):
        s.p=subprocess.Popen([os.environ.get('EX_NODE','node'),X+'/kin.mjs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1);s.lk=threading.Lock();s.c={}
    def ask(s,q):
        k=json.dumps(q)
        with s.lk:
            if k in s.c:return s.c[k]
            s.p.stdin.write(json.dumps(dict(q=q))+'\n');s.p.stdin.flush();r=json.loads(s.p.stdout.readline())
            if 'err' in r:raise RuntimeError(r['err'])
            if len(s.c)>40:s.c.clear()
            s.c[k]=r['f'];return r['f']
def unit(v):return v/np.linalg.norm(v)
class Cam:
    def __init__(c,p,f,lens,roll=0.):
        c.p=np.array(p,float);c.f=unit(np.array(f,float));r=unit(np.cross(c.f,(0,0,1.)));u=np.cross(r,c.f);a=math.radians(roll);c.r=math.cos(a)*r+math.sin(a)*u;c.u=-math.sin(a)*r+math.cos(a)*u;c.k=lens/36.*W
    def px(c,q):
        d=np.asarray(q,float)-c.p;z=float(d@c.f)
        if z<.02:return None
        return W/2+float(d@c.r)/z*c.k,H/2-float(d@c.u)/z*c.k,z
def qrot(q,v):
    "v turned by the quaternion x y z w"
    u=np.array(q[:3]);return np.asarray(v,float)+2*np.cross(u,np.cross(u,v)+q[3]*np.asarray(v,float))
def place(node,v=(0,0,0)):
    "a point of a part (in the part's own measures) in the room"
    return np.array(node[:3])+qrot(node[3:7],v)
class Shots:
    def __init__(s,spec=X+'/film.json'):
        s.F=json.load(open(spec));s.L=s.F['shots'];s.by={q['id']:q for q in s.L};s.K=Kin();s.n=round(s.L[-1]['t1']*FPS)
    def at(s,t):
        for q in s.L:
            if q['t0']-1e-6<=t<q['t1']-1e-6:return q
        return s.L[-1]
    def kin(s,q,t):return s.K.ask([kinq(q,t)])[0]
    def cam(s,q,t,nodes=None):
        k=ev(q['cam'],t,q.get('ease','io'));p,a=np.array(k[:3],float),np.array(k[3:6],float)
        if q.get('follow') and nodes:o=np.array(nodes[q['follow']][:3]);p=p+o;a=a+o
        return Cam(p,a-p,k[6],k[9] if len(k)>9 else 0.)
    def folder(s,q,res='1920x1080',spp=48,mb=1):
        "name of the folder with the finished pictures of a shot (as render.py and field.py name it)"
        if q.get('field'):return q['id']+'_'+hashlib.sha1(b''.join(open(os.path.join(X,'field',f),'rb').read() for f in('field.py','path.py'))).hexdigest()[:8]
        return q['id']+'_'+hashlib.sha1(json.dumps([q,s.F.get('env'),s.F.get('ver','1'),res,spp,mb],sort_keys=True).encode()).hexdigest()[:8]
