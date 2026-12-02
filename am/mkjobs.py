# mkjobs.py prefix id:frac id:frac ... -> camsrv jobs named prefix_id_frac
import json,sys
H='/home/user/w/am/'
S=json.load(open(H+'sd.json'))
def sm(x):x=max(0,min(1,x));return x*x*x*(x*(6*x-15)+10)
def keyed(keys,t):
    if t<=keys[0][0]:return keys[0][1]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<=b:
            k=sm((t-a)/(b-a));return [x+(y-x)*k for x,y in zip(va,vb)]
    return keys[-1][1]
def mono(keys,t):
    if t<=keys[0][0]:return keys[0][1]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<=b:return va+(vb-va)*(t-a)/(b-a)
    return keys[-1][1]
pre=sys.argv[1];jobs=[]
for x in sys.argv[2:]:
    id,fr=x.split(':');fr=float(fr);s=next(q for q in S if q['id']==id);t=s['dur']*fr
    jobs.append(dict(name=f'{pre}_{id}_{int(fr*100)}',mt=mono(s['mc'],t),cam=keyed(s['cam'],t),mood=s['mood'],res='960x402',spp=6))
json.dump(jobs,open(f'{H}prev/jobs/{pre}.json','w'))
