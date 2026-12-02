# kitlay.py : lay all the moving parts out like a kit of parts (knolling). writes kitlay.npz: for each instance its place in the laid-out picture.
import sys;sys.path.insert(0,'/home/user/w/mk')
from sheet import *
import collections
G=geo();f=srv().get(24*8+.5);M,ok=place(f['nodes']);ix=G.ix
def mat(i):R=np.eye(4);R[:3]=M[i].reshape(3,4);return R
box=G.box[G.mesh];SC=G.scale
mv=[i for i in range(len(G.names)) if not G.static[i] and ok[i] and G.names[i][0] in 'ABCDEF']
used=set();units=[]           # unit: dict(parts=[(i, 4x4 relative to the unit)], lo, hi) in unit space (x right, z up)
def bounds(parts):
    lo=np.full(3,1e9);hi=-lo
    for i,T in parts:
        b=G.box[G.mesh[i]];c=(b[:3]+b[3:])/2;e=(b[3:]-b[:3])/2;cw=T[:3,:3]@c+T[:3,3];ew=np.abs(T[:3,:3])@e;lo=np.minimum(lo,cw-ew);hi=np.maximum(hi,cw+ew)
    return lo,hi
def comp(base,names,rot=None):
    B=np.linalg.inv(mat(ix[base]));parts=[(ix[base],np.eye(4))]+[(ix[n],B@mat(ix[n])) for n in names if n in ix and ok[ix[n]]]
    # the base itself carries its scale in M; keep it relative to an unscaled frame
    B0=mat(ix[base]);R=B0[:3,:3];s=np.linalg.norm(R,axis=0);F=B0.copy();F[:3,:3]=R/s;Fi=np.linalg.inv(F)
    parts=[(ix[n],Fi@mat(ix[n])) for n in [base]+[q for q in names if q in ix and ok[ix[q]]]]
    if rot is not None:
        Q=np.eye(4);Q[:3,:3]=rot;parts=[(i,Q@T) for i,T in parts]
    for i,_ in parts:used.add(i)
    lo,hi=bounds(parts);return dict(parts=parts,lo=lo,hi=hi)
XT=np.linalg.inv
blocks={}   # numbers block
W1=[comp(f'C.lev.{h}.{i}',[f'C.rid.{h}.{i}',f'C.pul.{h}.{i}']) for h in range(12) for i in range(8)]
W2=[comp(f'D.lev.{v}.{h}',[f'D.clp.{v}.{h}',f'D.pul.{v}.{h}']) for h in range(12) for v in range(24)]
DR=[comp(f'C.drum.{h}',[f'C.dog.{h}',f'C.fin.{h}',f'C.pin.{h}']) for h in range(12)]
def single(i):
    b=G.box[G.mesh[i]];s=SC[i];d=(b[3:]-b[:3])*s;f_=int(np.argmin(d));oth=[a for a in range(3) if a!=f_];lng=oth[int(np.argmax(d[oth]))];sh=[a for a in oth if a!=lng][0]
    horiz=d[lng]>.6 and d[lng]>2.2*d[sh];n=G.names[i]
    if n.startswith('E.tab'):R=np.eye(3)
    else:
        R=np.zeros((3,3));up,rt=(sh,lng) if horiz else (lng,sh)
        R[:,f_]=(0,1,0) if f_==1 else (0,-1,0);R[:,up]=(0,0,1);R[:,rt]=(1,0,0)
        if np.linalg.det(R)<0:R[:,rt]=(-1,0,0)
    T=np.eye(4);T[:3,:3]=R*s[None,:];lo,hi=bounds([(i,T)]);return dict(parts=[(i,T)],lo=lo,hi=hi)
TB=[single(ix[f'E.tab.{v}.0']) for v in range(24)];RD=[single(ix[f'D.rod.{v}']) for v in range(24)]
for u in TB+RD:used.add(u['parts'][0][0])
# every other moving part, grouped by shape
gr=collections.OrderedDict()
for i in mv:
    if i in used:continue
    u=single(i);key=(int(G.mesh[i]),tuple(np.round(SC[i],4)));gr.setdefault(key,[]).append(u)
P=np.zeros((len(G.names),12),np.float32);has=np.zeros(len(G.names),bool);grp=np.full(len(G.names),-1,np.int32);kind=np.zeros(len(G.names),np.uint8)
def put(u,cx,cz,g,k=0,y=0.):
    c=(u['lo']+u['hi'])/2;S=np.eye(4);S[:3,3]=(cx-c[0],y-u['lo'][1]*0-c[1],cz-c[2])
    for i,T in u['parts']:P[i]=(S@T)[:3].ravel();has[i]=True;grp[i]=g;kind[i]=k
CX,CZ=.15,2.55
def grid(us,x0,z1,cols,dx,dz,g,k):
    for n,u in enumerate(us):put(u,x0+dx*(n%cols+.5),z1-dz*(n//cols+.5),g,k)
    return dx*cols,dz*(-(-len(us)//cols))
sz=lambda us:np.max([u['hi']-u['lo'] for u in us],0)
print('units',[np.round(sz(u),3) for u in(TB,W1,W2,DR,RD)])
CW,CH=5.6,3.46;x0=CX-CW/2;z1=CZ+CH/2
places={};CAP=.20      # room under each block for its caption
w,h=grid(TB,x0,z1,12,.268,.287,0,1);places['tab']=(x0,z1,w,h);z=z1-h-CAP;LW=w
w,h=grid(W1,x0,z,8,LW/8,.1015,1,2);places['w1']=(x0,z,w,h);z-=h+CAP
w,h=grid(DR,x0,z,12,LW/12,.25,2,3);places['stop']=(x0,z,w,h);z-=h+CAP
w,h=grid(RD,x0,z,24,LW/24,.53,3,4);places['rod']=(x0,z,w,h);print('left column ends',z-h,'want',CZ-CH/2+CAP)
x2=x0+LW+.26;w,h=grid(W2,x2,z1,24,(CW-LW-.26)/24,(CH-CAP)/12,4,5);places['w2']=(x2,z1,w,h)
# the rest round it: maximal rectangles
BW,BH=float(sys.argv[1]) if len(sys.argv)>1 else 18.0,None;BH=BW*9/16;free=[(CX-BW/2,CZ-BH/2,BW,BH)]
def split(r,u):
    x,z,w,h=r;X,Z,W_,H_=u;o=[]
    if X>=x+w or X+W_<=x or Z>=z+h or Z+H_<=z:return [r]
    if X>x:o.append((x,z,X-x,h))
    if X+W_<x+w:o.append((X+W_,z,x+w-X-W_,h))
    if Z>z:o.append((x,z,w,Z-z))
    if Z+H_<z+h:o.append((x,Z+H_,w,z+h-Z-H_))
    return o
def occupy(u):
    global free
    n=[]
    for r in free:n+=split(r,u)
    n=[r for r in n if r[2]>.02 and r[3]>.02];n.sort(key=lambda r:-r[2]*r[3]);k=[]
    for r in n:
        if not any(r[0]>=q[0]-1e-9 and r[1]>=q[1]-1e-9 and r[0]+r[2]<=q[0]+q[2]+1e-9 and r[1]+r[3]<=q[1]+q[3]+1e-9 for q in k):k.append(r)
    free=k[:700]
PAD=.17;occupy((x0-PAD,CZ-CH/2-PAD,CW+2*PAD,CH+2*PAD))
L=[]
for g,(key,us) in enumerate(gr.items()):
    s=sz(us);w,h=float(s[0]),float(s[2]);gp=max(.006,min(.03,.22*min(w,h)));L.append((len(us)*(w+gp)*(h+gp),g+5,us,w,h,gp))
L.sort(key=lambda r:(-max(r[3],r[4])>-1.0,-r[0]));fail=0
for ar,g,us,w,h,gp in L:
    n=len(us);best=None;m=.035 if ar<.3 else .05
    cand=sorted(set(max(1,min(n,c)) for c in([1,2,3,4,5,6,8,10,12,16,20,24,32,40,48,64,n]+[int(round(math.sqrt(n*a*(h+gp)/(w+gp)))) for a in(.5,.8,1.2,1.8,2.6,4,6)])))
    for c in cand:
        r=-(-n//c);bw=c*(w+gp)+m;bh=r*(h+gp)+m
        for q in free:
            if bw<=q[2] and bh<=q[3]:
                waste=min(q[2]-bw,q[3]-bh);lone=(c*r-n)/max(1,n);sc=waste+.15*max(q[2]-bw,q[3]-bh)*.05+lone*.6+.02*abs(math.log((bw/bh)/1.6))+.015*math.hypot((q[0]+bw/2-CX)/16*9,q[1]+bh/2-CZ)
                if best is None or sc<best[0]:best=(sc,c,r,bw,bh,q)
    if best is None:fail+=1;print('no room for',G.names[us[0]['parts'][0][0]],n,w,h);continue
    _,c,r,bw,bh,q=best
    # place in the corner of the free rectangle nearest the middle
    X=q[0] if abs(q[0]-CX)<abs(q[0]+q[2]-CX) else q[0]+q[2]-bw;Z=q[1] if abs(q[1]-CZ)<abs(q[1]+q[3]-CZ) else q[1]+q[3]-bh
    for k,u in enumerate(us):put(u,X+m/2+(w+gp)*(k%c+.5),Z+bh-m/2-(h+gp)*(k//c+.5),g,0)
    occupy((X,Z,bw,bh))
print('placed',has.sum(),'of',len(mv),'failed groups',fail)
np.savez(H+'/kitlay.npz',P=P,has=has,grp=grp,kind=kind,M=M,ok=ok,places=json.dumps(places),bw=BW)
