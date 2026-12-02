# aggregate clash output : per pair kind (digits collapsed) -> max depth, frames, example
import sys,re,collections
fn=sys.argv[1:];
grp=lambda n:re.sub(r'(\.[-\d]+)+$','',re.sub(r'^(A|B)\.st\d+$',r'\1.st*',n))
pairs={}
for f in fn:
    for l in open(f):
        p=l.split()
        if p[0]=='P':
            c,t=float(p[1]),float(p[2]);a,b=p[3],p[4];n=int(p[5]);d=float(p[6]);w=tuple(map(float,p[7:10]));bx=tuple(map(float,p[10:16]));op=int(p[16])
            r=pairs.setdefault((a,b),dict(n=0,d=-1,first=(c,t),nt=0));r['n']+=1;r['last']=(c,t)
            if d>r['d']:r.update(d=d,at=w,ct=(c,t),bx=bx,op=op)
            r['nt']=max(r['nt'],n)
        elif p[0] in 'KL':
            c,t=float(p[1]),float(p[2]);a,b=p[3],p[4];d=float(p[5]);w=tuple(map(float,p[6:9]))
            r=pairs.setdefault(('cord '+a,('cord ' if p[0]=='L' else '')+b),dict(n=0,d=-1,first=(c,t),nt=0));r['n']+=1;r['last']=(c,t)
            if d>r['d']:r.update(d=d,at=w,ct=(c,t),bx=None,op=0)
G=collections.defaultdict(list)
for k,r in pairs.items():G[(grp(k[0]),grp(k[1]))].append((k,r))
if __name__=='__main__':
    for g,l in sorted(G.items(),key=lambda e:-max(r['d'] for _,r in e[1])):
        l.sort(key=lambda e:-e[1]['d']);k,r=l[0]
        print(f"{r['d']*1000:8.3f} mm  {g[0]:22s} x {g[1]:22s} pairs {len(l):4d} events {sum(x['n'] for _,x in l):6d}  worst {k[0]} | {k[1]} at {tuple(round(v,3) for v in r['at'])} c:t {r['ct'][0]:g}:{r['ct'][1]:g} tris {r['nt']} op{r['op']}")
