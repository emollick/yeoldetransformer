import sys,re,collections
grp=lambda n:re.sub(r'(\.[-\d]+)+$','',re.sub(r'^(A|B)\.st\d+$',r'\1.st*',n))
G={}
for f in sys.argv[1:]:
    for l in open(f):
        p=l.split()
        if p[0] in 'NK':
            k=(p[0],grp(p[3]),grp(p[4]));d=float(p[5]);r=G.setdefault(k,dict(d=9,n=0,s=set(),dmax=0));r['n']+=1;r['s'].add((p[3],p[4]));r['dmax']=max(r['dmax'],d)
            if d<r['d']:r.update(d=d,w=(p[3],p[4]),ct=(p[1],p[2]),at=tuple(map(float,p[6:9])))
for k,r in sorted(G.items(),key=lambda e:e[1]['d']):print(f"{r['d']*1000:7.4f} mm {k[0]} {k[1]:24s} x {k[2]:22s} pairs {len(r['s']):4d} ev {r['n']:5d} e.g. {r['w'][0]} | {r['w'][1]} {r['ct'][0]}:{r['ct'][1]} at {r['at']}")
