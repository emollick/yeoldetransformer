# how much of what the camera sees is moving because the machine moves (not the camera), shot by shot
import sys,os,json,math,subprocess
import numpy as np
H='/home/user/w/am'
F=json.load(open(sys.argv[1] if len(sys.argv)>1 else H+'/film.json'))['shots'];only=set(sys.argv[2].split(',')) if len(sys.argv)>2 else None
class Srv:
    def __init__(s):s.p=subprocess.Popen(['nice','-n','10','node',H+'/server.mjs','A,B,C,D,E,F,G'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,env=dict(os.environ,PSI0='.4'),bufsize=1)
    def get(s,mt,ft):
        c=int(mt//24);t=mt-c*24;s.p.stdin.write(json.dumps(dict(c=c,t=round(t,5),ft=ft))+'\n');s.p.stdin.flush();return json.loads(s.p.stdout.readline())
def lerp(a,b,k):return [x+(y-x)*k for x,y in zip(a,b)]
def sm(x):x=max(0,min(1,x));return x*x*x*(x*(6*x-15)+10)
def keyed(keys,t,lin=False):
    if t<=keys[0][0]:return keys[0][1]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<=b:
            k=(t-a)/(b-a);return lerp(va,vb,k if lin else sm(k))
    return keys[-1][1]
def mono(keys,t):
    if t<=keys[0][0]:return keys[0][1]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<=b:return va+(vb-va)*(t-a)/(b-a)
    return keys[-1][1]
srv=Srv();fr0=0;REF=None
for s in F:
    n=round(s['dur']*24)
    if only and s['id'] not in only:
        fr0+=n;continue
    M=16;row=[];top={}
    for i in range(M):
        lt=s['dur']*(i+.5)/M;ft=(fr0/24)+lt
        a=srv.get(mono(s['mc'],lt-.5/24 if lt>.5/24 else 0),ft);b=srv.get(mono(s['mc'],min(s['dur'],lt+.5/24)),ft)
        k=keyed(s['cam'],lt,s.get('lin',False));P=np.array(k[:3]);At=np.array(k[3:6]);z=At-P;z/=np.linalg.norm(z);x=np.cross(z,[0,0,1]);x/=np.linalg.norm(x);y=np.cross(x,z);foc=k[6]/36*1920
        nm=list(a['nodes']);A=np.array([a['nodes'][q] for q in nm]);B=np.array([b['nodes'].get(q,a['nodes'][q]) for q in nm])
        d=np.linalg.norm(A[:,:3]-B[:,:3],axis=1);w=np.abs((A[:,3:7]*B[:,3:7]).sum(1)).clip(0,1);ang=2*np.arccos(w)
        r=A[:,:3]-P;dep=r@z;px=foc*(r@x)/np.maximum(dep,1e-3);py=foc*(r@y)/np.maximum(dep,1e-3)
        vis=(dep>.15)&(np.abs(px)<960)&(np.abs(py)<402);near=dep<k[7]*2.2 if k[8]>0 else dep<np.linalg.norm(At-P)*1.8
        mv=(d+ang*.04)*foc/np.maximum(dep,.15);steam=np.array([q.startswith('G.') for q in nm])
        ok=vis&near&~steam&(mv>.6);row.append(int(ok.sum()))
        for q in np.array(nm)[ok]:
            g='.'.join(q.split('.')[:2]);top[g]=top.get(g,0)+1
    t=sorted(top.items(),key=lambda e:-e[1])[:6]
    print(f"{s['id']:7s} {fr0:5d}",' '.join(f'{v:4d}' for v in row),'  zero',sum(v==0 for v in row),'|',', '.join(f'{g}:{c}' for g,c in t),flush=True);fr0+=n
