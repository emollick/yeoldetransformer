"compare two film.json: which shots are the same, which only moved, which changed"
import json,sys
def load(p):
    F=json.load(open(p));return F,{s['id']:s for s in F['shots']}
A,a=load(sys.argv[1]);B,b=load(sys.argv[2])
def rel(o,d):
    if isinstance(o,float) or isinstance(o,int) and not isinstance(o,bool):return round(o-d,4)
    return o
def shift(o,d,path=()):
    "not used"
    return o
same=[];mov={};ch=[]
def norm(s,t0):
    "every number that is a time cannot be told by its place alone: compare as text after taking t0 off everything greater than 60"
    def f(o):
        if isinstance(o,dict):return {k:f(v) for k,v in o.items()}
        if isinstance(o,list):
            if o and isinstance(o[0],(int,float)) and not isinstance(o[0],bool) and o[0]>20:return [round(o[0]-t0,3)]+[f(x) for x in o[1:]]
            return [f(x) for x in o]
        if isinstance(o,float):return round(o,4)
        return o
    r={k:(round(v-t0,3) if k in('t0','t1') else f(v)) for k,v in s.items()};return json.dumps(r,sort_keys=True)
for k in b:
    if k not in a:ch.append(k+' new');continue
    if json.dumps(a[k],sort_keys=True)==json.dumps(b[k],sort_keys=True):same.append(k)
    elif norm(a[k],a[k]['t0'])==norm(b[k],b[k]['t0']):mov.setdefault(round(b[k]['t0']-a[k]['t0'],4),[]).append(k)
    else:ch.append(k)
print('same',len(same),'| moved',mov,'| changed',ch,'| gone',[k for k in a if k not in b],'| length',A['dur'],B['dur'])
