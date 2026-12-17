# F_lib.py : part kit for station F (wheels, castings, bearings, screws). Only used by st_F.py.
import bpy,bmesh,math,os,json,subprocess,numpy as np
from lib import *
from mathutils import Vector,Matrix,geometry
H_=os.path.dirname(os.path.abspath(__file__));FONT=os.path.join(H_,'font.ttf')
cos,sin,sqrt,atan2,asin,acos,tan,hypot=math.cos,math.sin,math.sqrt,math.atan2,math.asin,math.acos,math.tan,math.hypot
tau=2*pi
# ------------------------------------------------------------------------------------------------ transforms
def T(x=0,y=0,z=0):return Matrix.Translation((x,y,z))
def Rx(a):return Matrix.Rotation(a,4,'X')
def Ry(a):return Matrix.Rotation(a,4,'Y')
def Rz(a):return Matrix.Rotation(a,4,'Z')
AX=Ry(pi/2)                # local z -> world x  (local x -> -z, local y -> y) : same as ZtoX
AY=Rx(-pi/2)               # local z -> world y  (local x -> x, local y -> -z) : same as ZtoY
XZ=Rx(pi/2)                # a drawing seen from the front: local x->x, y->z, local z-> -y (towards the viewer)
YZ=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))) # drawing in the yz plane: local x->y, y->z, z->x
AXM={'x':AX,'y':AY,'z':Matrix()}
# ------------------------------------------------------------------------------------------------ outlines
def circ(r,n=32,cx=0,cy=0,a0=0):return [(cx+r*cos(a0+tau*i/n),cy+r*sin(a0+tau*i/n)) for i in range(n)]
def arc(cx,cy,r,a0,a1,n=10):return [(cx+r*cos(a0+(a1-a0)*i/n),cy+r*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def tf(l,a=0,dx=0,dy=0):return [(dx+x*cos(a)-y*sin(a),dy+x*sin(a)+y*cos(a)) for x,y in l]
def rect(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def rrect(x0,y0,x1,y1,r,n=4):return arc(x1-r,y1-r,r,0,pi/2,n)+arc(x0+r,y1-r,r,pi/2,pi,n)+arc(x0+r,y0+r,r,pi,1.5*pi,n)+arc(x1-r,y0+r,r,1.5*pi,tau,n)
def bez(p0,p1,p2,n=8):return [((1-t)**2*p0[0]+2*t*(1-t)*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*t*(1-t)*p1[1]+t*t*p2[1]) for t in [i/n for i in range(n+1)]]
def area2(l):return sum(l[i-1][0]*l[i][1]-l[i][0]*l[i-1][1] for i in range(len(l)))
def ccw(l):return l if area2(l)>0 else l[::-1]
def cw(l):return l if area2(l)<0 else l[::-1]
def clean(l,e=1e-6):
    o=[]
    for p in l:
        if not o or math.dist(p,o[-1])>e:o.append(p)
    if len(o)>1 and math.dist(o[0],o[-1])<e:o.pop()
    return o
def rnd(p,r,n=4):
    """round the corners of a closed polygon; r scalar or list"""
    o=[];N=len(p)
    for i in range(N):
        q=r[i] if isinstance(r,(list,tuple)) else r
        a,b,c=np.array(p[i-1],float),np.array(p[i],float),np.array(p[(i+1)%N],float);u,v=a-b,c-b;lu,lv=np.linalg.norm(u),np.linalg.norm(v)
        if q<=0 or lu<1e-9 or lv<1e-9:o.append(tuple(b));continue
        q=min(q,.49*lu,.49*lv);s,e=b+u/lu*q,b+v/lv*q
        for k in range(n+1):t=k/n;o.append(tuple((1-t)**2*s+2*t*(1-t)*b+t*t*e))
    return o
def windows(n,r0,r1,w0,w1,fil,a0=0,no=12,ni=6):
    """openings between n straight tapered spokes (width w0 at the hub radius r0, w1 at r1)"""
    out=[]
    for k in range(n):
        a,c=a0+tau*k/n,a0+tau*(k+1)/n;d0,d1=asin(min(.9,w0/2/r0)),asin(w1/2/r1)
        P=[(r1*cos(a+d1+(c-a-2*d1)*i/no),r1*sin(a+d1+(c-a-2*d1)*i/no)) for i in range(no+1)]+[(r0*cos(c-d0-(c-a-2*d0)*i/ni),r0*sin(c-d0-(c-a-2*d0)*i/ni)) for i in range(ni+1)]
        R=[fil if i in(0,no) else (fil*.8 if i in(no+1,no+1+ni) else 0) for i in range(len(P))];out.append(clean(rnd_corner(P,R)))
    return out
def rnd_corner(P,R,n=4):
    """round selected vertices, walking along the neighbouring polyline by the arc length R (works on arcs made of short pieces)"""
    N=len(P);keep=[True]*N;ins={}
    for i,r in enumerate(R):
        if r<=0:continue
        def walk(d):
            left=r;j=i;q=np.array(P[i],float);dead=[]
            while True:
                k=(j+d)%N;s=np.array(P[k],float)-q;L=np.linalg.norm(s)
                if L>=left:return q+s/L*left,dead
                left-=L;q=np.array(P[k],float);j=k;dead.append(k)
        (a,da),(c,dc)=walk(-1),walk(1);b=np.array(P[i],float)
        for k in da+dc+[i]:keep[k]=False
        ins[i]=[tuple((1-t)**2*a+2*t*(1-t)*b+t*t*c) for t in [q/n for q in range(n+1)]]
    o=[]
    for i in range(N):
        if i in ins:o+=ins[i]
        elif keep[i]:o.append(P[i])
    return o
def fork(L0,hub,w,a,bb,hw,tw,n=6):
    """lever outline along +x: round hub at 0, shank half width w, fork slot from x=a (round) to open end bb, slot half width hw, tine width tw"""
    q=asin(min(.95,w/hub));o=arc(0,0,hub,q,tau-q,16)+[(a-hw-tw*1.6,-w)]+bez((a-hw-tw*1.2,-w),(a-hw-tw*.2,-w),(a,-hw-tw),5)
    o+=[(bb-tw*.4,-hw-tw),(bb,-hw-tw*.6),(bb,-hw)]+arc(a,0,hw,1.5*pi,.5*pi,n)+[(bb,hw),(bb,hw+tw*.6),(bb-tw*.4,hw+tw)]
    o+=bez((a,hw+tw),(a-hw-tw*.2,w),(a-hw-tw*1.2,w),5)+[(a-hw-tw*1.6,w)];return clean(o)
def eyebar(pts,rs,ws):
    """smooth lever through several eyes: pts centres, rs eye radii, ws half widths of the shanks between them (union as outline via SDF contour)"""
    return None
# ------------------------------------------------------------------------------------------------ signed distance castings
def sd_disc(X,Y,c,r):return np.hypot(X-c[0],Y-c[1])-r
def sd_cap(X,Y,a,b,ra,rb=None):
    rb=ra if rb is None else rb;dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy
    t=np.clip(((X-a[0])*dx+(Y-a[1])*dy)/max(l,1e-12),0,1);return np.hypot(X-a[0]-t*dx,Y-a[1]-t*dy)-(ra+(rb-ra)*t)
def sd_poly(X,Y,pts,r0,r1=None):
    """tapered capsule chain through pts"""
    n=len(pts)-1;r1=r0 if r1 is None else r1;d=None
    for i in range(n):
        e=sd_cap(X,Y,pts[i],pts[i+1],r0+(r1-r0)*i/n,r0+(r1-r0)*(i+1)/n);d=e if d is None else np.minimum(d,e)
    return d
def sd_box(X,Y,x0,y0,x1,y1,r=0):
    dx=np.abs(X-(x0+x1)/2)-(x1-x0)/2+r;dy=np.abs(Y-(y0+y1)/2)-(y1-y0)/2+r;return np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-r
def curve(pts,n=14):
    """Catmull-Rom through pts"""
    P=[np.array(p,float) for p in pts];P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[];m=len(P)-3;q=max(3,n//m)
    for i in range(m):
        a,b,c,d=P[i:i+4]
        for j in range(q+(i==m-1)):
            t=j/q;o.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)))
    return o
def sd_curve(X,Y,pts,r0,r1=None,n=14):return sd_poly(X,Y,curve(pts,n),r0,r1)
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def sunion(k,*ds):
    d=ds[0]
    for e in ds[1:]:d=smin(d,e,k)
    return d
def contour(V,x0,y0,h):
    """closed zero contours of grid V[j,i] (inside negative), inside on the left"""
    ny,nx=V.shape;V=np.where(V==0,1e-9,V);S=V<0;nxt={};pt={}
    def P(i,j,d):
        k=(j*nx+i)*2+d
        if k not in pt:
            a=V[j,i];c=V[j+1,i] if d else V[j,i+1];t=a/(a-c);pt[k]=(x0+i*h,y0+(j+t)*h) if d else (x0+(i+t)*h,y0+j*h)
        return k
    m=S[:-1,:-1]*1+S[:-1,1:]*2+S[1:,1:]*4+S[1:,:-1]*8;J,I_=np.nonzero((m>0)&(m<15))
    for j,i in zip(J.tolist(),I_.tolist()):
        B_=lambda:P(i,j,0);R=lambda:P(i+1,j,1);Tp=lambda:P(i,j+1,0);Lf=lambda:P(i,j,1)
        q=int(m[j,i])
        for (u,v) in {1:((B_,Lf),),2:((R,B_),),3:((R,Lf),),4:((Tp,R),),5:((B_,R),(Tp,Lf)),6:((Tp,B_),),7:((Tp,Lf),),8:((Lf,Tp),),9:((B_,Tp),),10:((Lf,B_),(R,Tp)),11:((R,Tp),),12:((Lf,R),),13:((B_,R),),14:((Lf,B_),)}[q]:nxt[u()]=v()
    loops=[]
    while nxt:
        s=k=next(iter(nxt));L=[]
        while k in nxt:n=nxt.pop(k);L.append(pt[k]);k=n
        loops.append(L)
    return loops
def rdp(l,eps):
    """simplify closed loop"""
    P=np.array(l);n=len(P)
    if n<8:return l
    far=int(np.argmax(np.hypot(*(P-P[0]).T)));out=[]
    def rec(a,c):
        A,Bq=P[a],P[c%n];d=Bq-A;L=np.hypot(*d);Q=P[a+1:c]
        if len(Q)==0:out.append(a);return
        e=np.abs(d[0]*(Q[:,1]-A[1])-d[1]*(Q[:,0]-A[0]))/max(L,1e-9);k=int(np.argmax(e))
        if e[k]<eps:out.append(a);return
        rec(a,a+1+k);rec(a+1+k,c)
    rec(0,far);rec(far,n);return [tuple(P[i]) for i in out]
def sdf_loops(f,bb,h=.004,eps=.0006,level=0):
    x0,y0,x1,y1=bb;xs=np.arange(x0,x1+h,h);ys=np.arange(y0,y1+h,h);X,Y=np.meshgrid(xs,ys);V=f(X,Y)-level
    L=[rdp(l,eps) for l in contour(V,x0,y0,h) if len(l)>8];return [l for l in L if abs(area2(l))>2e-5]
def nest(L):
    """[(outer loop, [its own holes])] : every clockwise loop belongs to the smallest counter-clockwise loop round it"""
    out=sorted([l for l in L if area2(l)>0],key=lambda l:area2(l));R=[(o,[]) for o in out]
    for h in L:
        if area2(h)<0:
            for o,hs in R:
                if area2(o)>-area2(h) and inside(h[0],o):hs.append(h);break
    return R[::-1]
# ------------------------------------------------------------------------------------------------ the kit
class Kit:
    def __init__(s,b):s.b=b;s.c={}
    def memo(s,k,f):
        if k not in s.c:s.c[k]=f()
        return s.c[k]
    # ---- plates with chamfered edges
    def plate(s,outer,h,m,holes=(),ch=0,z0=None,ang=35,cap=(1,1),hch=None):
        """closed outline extruded along z, both faces chamfered by ch (one flat facet)"""
        z=-h/2 if z0 is None else z0;loops=[ccw(clean(list(outer)))]+[cw(clean(list(l))) for l in holes];v=[];f=[];caps=([],[])
        ch=min(ch,h*.45);ch0=ch
        for li,l in enumerate(loops):
            ch=ch0 if hch is None or li==0 else min(ch0,hch[li-1])
            P=np.array(l,float);n=len(P);A=P-np.roll(P,1,0);A/=np.maximum(np.linalg.norm(A,axis=1,keepdims=True),1e-12);B_=np.roll(A,-1,0)
            N=np.stack([-(A[:,1]+B_[:,1]),A[:,0]+B_[:,0]],1);c=np.linalg.norm(N,axis=1,keepdims=True);N/=np.maximum(c,1e-9);k=np.minimum(2/np.maximum(c,1e-6),1.8)
            Q=P+N*k*ch;o=len(v)
            rings=[(Q,z),(P,z+ch),(P,z+h-ch),(Q,z+h)] if ch>0 else [(P,z),(P,z+h)]
            for R,zz in rings:v+=[(x,y,zz) for x,y in R.tolist()]
            m_=len(rings)
            for r in range(m_-1):
                for i in range(n):a=o+r*n+i;c_=o+r*n+(i+1)%n;f.append((a,c_,c_+n,a+n))
            caps[0].append((o,Q if ch>0 else P));caps[1].append((o+(m_-1)*n,n))
        idx=[]
        for o,Q in caps[0]:idx+=list(range(o,o+len(Q)))
        top=[]
        for o,n in caps[1]:top+=list(range(o,o+n))
        tr=geometry.tessellate_polygon([[Vector((x,y,0)) for x,y in Q.tolist()] for o,Q in caps[0]])
        for t in tr:
            p,q,r=[idx[i] for i in t];a=Vector(v[p]);d=(Vector(v[q])-a).cross(Vector(v[r])-a).z
            if abs(d)<1e-14:continue
            if d<0:t=(t[0],t[2],t[1])
            if cap[1]:f.append(tuple(top[i] for i in t))
            if cap[0]:f.append(tuple(idx[i] for i in (t[0],t[2],t[1])))
        return s.b.raw(v,f,m,ang)
    def cast(s,f,bb,h,m='green',res=.004,eps=.0006,ch=.004,z0=None,holes=(),line=None,lm='gilt'):
        """SDF outline -> plate ; line=(inset,width): raised gilt coach line on both faces"""
        ps=[]
        for o,hs in nest(sdf_loops(f,bb,res,eps)):q=[c for c in holes if inside(c[0],o)];ps.append((s.plate(o,h,m,hs+q,ch,z0,hch=[ch]*len(hs)+[.0010]*len(q)),T()))
        if line:
            d,w=line;z=-h/2 if z0 is None else z0
            g=lambda X,Y:np.abs(f(X,Y)+d+w/2)-w/2
            for o,hs in nest(sdf_loops(g,bb,min(res,w*.9),min(eps*1.5,w*.36))):
                ps.append((s.flat(o,hs,lm),T(0,0,z+h+.0005)));ps.append((s.flat(o,hs,lm,-1),T(0,0,z-.0005)))
        return s.b.join(ps) if len(ps)>1 else ps[0][0]
    def flat(s,o,hs,m,up=1):
        """single sided flat shape facing +z"""
        L=[ccw(clean(o))]+[cw(clean(l)) for l in hs];v=[(x,y,0) for l in L for x,y in l];f=[]
        for t in geometry.tessellate_polygon([[Vector((x,y,0)) for x,y in l] for l in L]):
            p,q,r=t;d=(v[q][0]-v[p][0])*(v[r][1]-v[p][1])-(v[q][1]-v[p][1])*(v[r][0]-v[p][0])
            if abs(d)>1e-14:f.append((p,q,r) if d*up>0 else (p,r,q))
        me=bpy.data.meshes.new('%s.f%d'%(s.b.pre,s.b.n));s.b.n+=1;me.from_pydata(v,[],f);me.materials.append(mat(m));me.update();return me
    # ---- turned parts
    def tube(s,r1,r0,h,m,seg=32,z0=None,bev=.0012):
        z=-h/2 if z0 is None else z0;bev=min(bev,(r1-r0)*.35,h*.3)
        return s.b.lathe([(r0,z),(r1-bev,z),(r1,z+bev),(r1,z+h-bev),(r1-bev,z+h),(r0,z+h),(r0,z)],m,seg)
    def rod(s,r,L,m='steel',seg=20,z0=0,bev=.001):return s.b.cyl(r,L,m,seg,bevel=min(bev,r*.3),z0=z0)
    def screw(s,r=.004,h=.0028,m='blued'):
        def f():
            hd=s.b.lathe([(0,0),(r,0),(r,h*.6),(r*.82,h),(0,h)],m,12);w,q=r*.82,r*.13;sl=s.b.raw([(-w,-q,h+.00022),(w,-q,h+.00022),(w,q,h+.00022),(-w,q,h+.00022)],[(0,1,2,3)],'black');return s.b.join([(hd,T()),(sl,T())])
        return s.memo(('screw',r,h,m),f)
    def bolt(s,r=.008,m='brass'):
        def f():
            hx=s.b.lathe([(0,r*1.15),(r*.8,r*1.15),(r,r*.95),(r,r*.25)],m,6,20);ws=s.b.lathe([(r*1.4,0),(r*1.4,r*.17),(r*1.25,r*.27),(r*.6,r*.27)],m,12);return s.b.join([(hx,T()),(ws,T())])
        return s.memo(('bolt',r,m),f)
    def jewel(s,r0,r1,h,n=3,both=False):
        """ruby bush in a gilt chaton with blued screws, axis z, face at +h/2 (both: the same on the other face)"""
        def f():
            rm=r0+(r1-r0)*.5;z=h/2
            a=s.b.lathe([(rm,-z),(r1-.001,-z),(r1,-z+.001),(r1,z-.001),(r1-.001,z),(rm+.001,z),(rm,z-.001),(rm,-z)],'gilt',24)
            lo=[(r0+(rm-r0)*.45,-z*.72),(rm-.0006,-z),(rm,-z*.95)] if both else [(rm,-z)]
            c=s.b.lathe([(r0,-z*(.72 if both else .85))]+lo+[(rm,z*.95),(rm-.0006,z),(r0+(rm-r0)*.45,z*.72),(r0,z*.72),(r0,-z*(.72 if both else .85))],'ruby',24);P=[(a,T()),(c,T())]
            sc=s.screw(max(.0016,(r1-rm)*.36),.0014)
            for e in((0,pi) if both else (0,)):
                for i in range(n):P.append((sc,Rx(e)@Rz(tau*i/n+.5)@T((r1+rm)/2,0,z-.0004)))
            return s.b.join(P)
        return s.memo(('jewel',r0,r1,h,n,both),f)
    def oil(s,k=1.0):
        def f():
            c=s.b.lathe([(0,0),(.0035,0),(.0035,.007),(.0085,.012),(.0095,.015),(.0095,.024),(.0085,.026),(.0105,.027),(.0105,.030),(.006,.034),(.002,.037),(.0032,.0395),(0,.042)],'brass',14)
            return s.b.join([(c,Matrix.Scale(k,4))])
        return s.memo(('oil',k),f)
    def collar(s,r1,r0,h,m='brass',sc=True):
        def f():
            P=[(s.tube(r1,r0,h,m,24,bev=.0015),T())]
            if sc:
                q=s.screw(min(.004,h*.28),.002)
                for a in(.4,.4+pi):P.append((q,Rz(a)@T(r1-.0006,0,0)@Ry(pi/2)))
            return s.b.join(P)
        return s.memo(('collar',r1,r0,h,m,sc),f)
    def knob(s,r=.02,m='ivory'):
        def f():
            p=[(0,-r*1.25),(r*.42,-r*1.25),(r*.5,-r*1.05),(r*.42,-r*.9)];a=[(r*sin(t),-r*cos(t)) for t in np.linspace(.45,pi-.02,12)];p+=a+[(0,r)]
            fer=s.b.lathe([(r*.30,-r*1.7),(r*.45,-r*1.65),(r*.55,-r*1.25),(r*.45,-r*1.2),(0,-r*1.2)],'brass',20);return s.b.join([(s.b.lathe(p,m,24),T()),(fer,T())])
        return s.memo(('knob',r,m),f)
    def finial(s,k=1.0,m='gilt'):
        def f():
            p=[(0,0),(.030,0),(.030,.006),(.022,.010),(.014,.016),(.012,.024),(.020,.030),(.030,.042),(.034,.056),(.030,.070),(.018,.080),(.010,.084),(.012,.090),(.010,.097),(.004,.104),(.0015,.130),(0,.132)]
            return s.b.lathe([(x*k,z*k) for x,z in p],m,28)
        return s.memo(('fin',k,m),f)
    # ---- toothed wheels
    def wheel(s,pts,w,bore,rin=None,spokes=0,hub=None,hubL=None,m='brass',ch=.0005,sw=None,rim='gilt',screws=6,rr=None,fil=None,a0=0,holes=(),hm='brass'):
        """toothed wheel from an outline. rin: inner radius of the rim, hub: hub disc radius; rim: raised gilt rings on both faces at radius rr (r0,r1)"""
        b=s.b;P=[];ro=min(hypot(*p) for p in pts)
        hs=[circ(bore,max(20,min(48,int(bore*900))))]+list(holes)
        if spokes:
            w0,w1=sw or (ro*.16,ro*.085);hs+=windows(spokes,hub,rin,w0,w1,fil or ro*.05,a0)
        P.append((s.plate(pts,w,m,hs,ch),T()))
        if rim:
            a,c=rr or ((rin+(ro-rin)*.22,rin+(ro-rin)*.74) if rin else (ro*.70,ro*.86))
            g=.0012+w*.02
            for q in(1,-1):
                z=q*w/2;e=q*g
                P.append((b.lathe([(a,z-q*.0005),(a+abs(e)*.6,z+e),(c-abs(e)*.6,z+e),(c,z-q*.0005)],rim,max(32,min(80,int(24+c*260)))),T()))
        if hub:
            L=hubL or w*1.9;r=hub*.92;k=min(.004,hub*.12)
            prof=[(bore,-L/2),(r*.52,-L/2),(r*.58,-L/2+k*.6),(r*.58,-w/2-k*1.3),(r*.70,-w/2-k*1.15),(r-k*.5,-w/2-k*.9),(r,-w/2-k*.3),(r,w/2+k*.3),(r-k*.5,w/2+k*.9),(r*.70,w/2+k*1.15),(r*.58,w/2+k*1.3),(r*.58,L/2-k*.6),(r*.52,L/2),(bore,L/2)]
            P.append((b.lathe(prof,hm,30),T()))
            if screws:
                q=s.screw(min(.0055,r*.10),min(.003,r*.05))
                for i in range(screws):
                    for e in(0,pi):P.append((q,Rz(tau*(i+.5)/screws)@T(r*.82,0,0)@Rx(e)@T(0,0,w/2+k*.95)))
        return b.join(P) if len(P)>1 else P[0][0]
    def ringgear(s,hole,ro,w,m='brass',ch=.0005,n=96,holes=()):
        """internal gear: annulus with the given toothed opening"""
        return s.plate(circ(ro,n),w,m,[hole,*holes],ch)
    def bevel(s,mod,T1,T2,face,bore,m='brass',back=.5,hub=None,hubL=.02,nf=4,thick=.955,hm='brass',screws=True):
        """straight bevel gear (Tredgold involute), apex at the origin, body at -z, tooth 0 on +x. hub: radius of the boss behind"""
        b=s.b;rp=mod*T1/2;d=atan2(T1,T2);Ro=rp/sin(d);Tv=T1/cos(d);rv=mod*Tv/2;pa=math.radians(20);rb=rv*cos(pa);inv=lambda a:tan(a)-a
        psi=lambda r:pi/(2*Tv)*thick+inv(pa)-inv(acos(min(1,rb/r)))
        prof=[];lo=rv-1.2*mod
        rs=[max(rb,lo+.2*mod)+(rv+mod-max(rb,lo+.2*mod))*i/(nf-1) for i in range(nf)]
        half=[(lo-rv,psi(max(rb,lo+.2*mod))*rv*1.0+.22*mod)]+[(r-rv,psi(r)*r) for r in rs]      # (height over pitch, half arc width)
        ring=[]
        for k in range(T1):
            c=tau*k/T1
            for dh,ht in half:R=rp+dh*cos(d);ring.append((dh,c-ht/R))
            for dh,ht in half[::-1]:R=rp+dh*cos(d);ring.append((dh,c+ht/R))
        N=len(ring);v=[];f=[];sc1=(Ro-face)/Ro
        for sc in(1,sc1):
            for dh,a in ring:r=(rp+dh*cos(d))*sc;v.append((r*cos(a),r*sin(a),-(Ro*cos(d)-dh*sin(d))*sc))
        f+=[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
        # back cone closed down to a web, front face to a small hub
        def ringv(r,z):
            o=len(v)
            for dh,a in ring:v.append((r*cos(a),r*sin(a),z))
            return o
        rr=rp-1.2*mod*cos(d);zr=-(Ro*cos(d)+1.2*mod*sin(d));bk=mod*(1.6+back)
        o1=ringv(rr-mod*.2,zr-mod*.45)
        f+=[(i,o1+i,o1+(i+1)%N,(i+1)%N) for i in range(N)]
        me=None
        rf=(rp-1.2*mod*cos(d))*sc1;zf=-(Ro*cos(d)+1.2*mod*sin(d))*sc1
        P=[]
        gm=b.raw(v,f,m,32);P.append((gm,T()))
        hb=hub or max(bore*1.7,rp*.42)
        # web and hub as a lathe filling behind the teeth
        prof=[(bore,zr-hubL-mod*.3),(hb-.0015,zr-hubL-mod*.3),(hb,zr-hubL+.0012),(hb,zr-mod*1.5),(hb+mod*.5,zr-mod*1.1),(rr-mod*.8,zr-mod*.9),(rr-mod*.2,zr-mod*.45)]
        prof2=[(rf,zf),(rf-mod*.3,zf+mod*.12),(max(hb*.9,bore*1.25),zf-mod*.5),(max(hb*.9,bore*1.25)-.001,zf-mod*.2),(bore,zf-mod*.2)]
        P.append((b.lathe(prof+[(rf,zf)][:0],m if False else hm,28),T()));P.append((b.lathe(prof2,m,28),T()))
        # filler between back and front under the teeth
        P.append((b.lathe([(rr-mod*.2,zr-mod*.45),(rr-mod*.02,zr+mod*.02),(rf,zf)],m,36),T()))
        if screws:
            q=s.screw(min(.004,hubL*.2),.002);P+= [(q,Rz(a)@T(hb-.0005,0,zr-hubL*.55)@Ry(pi/2)) for a in(.3,.3+pi)]
        return b.join(P)
    def worm(s,r,lead,L,mod,core=None,seg=30,m='steel',per=14):
        """right-hand worm, axis z: crest at z=lead*a/2pi. trapezoidal 20 degree thread"""
        v=[];f=[];nz=int(L/lead*per);t=tan(math.radians(20));p=lead
        for i in range(nz+1):
            z=-L/2+L*i/nz;e=min(1,min(i,nz-i)/(per*.55));e=e*e*(3-2*e)
            for k in range(seg):
                a=tau*k/seg;u=abs((z/p-a/tau+.5)%1-.5)*p          # axial distance from the crest line
                h=(p/4*.965-u)/t;h=max(-1.2*mod,min(mod,h));rr=r+(-1.2*mod+(h+1.2*mod)*e);v.append((rr*cos(a),rr*sin(a),z))
        for i in range(nz):
            for k in range(seg):a=i*seg+k;c=i*seg+(k+1)%seg;f.append((a,c,c+seg,a+seg))
        f.append(list(range(seg))[::-1]);f.append(list(range(nz*seg,nz*seg+seg)));return s.b.raw(v,f,m,40)
    def wormwheel(s,pts,w,lam,rp,rw,mod,hs,m='bronze',n=7):
        """helical throated rim from a mid-plane outline pts: slices twisted by the lead angle, radius growing to hug the worm"""
        v=[];f=[];N=len(pts);ro=rw-mod*.2;th=0;P=tau/round(2*rp/mod)
        for i in range(n):
            x=-w/2+w*i/(n-1);tw=x*tan(lam)/rp;gr=ro-sqrt(max(1e-6,ro*ro-x*x));rel=.0016*(2*x/w)**2   # flanks relieved towards the edges, where the worm's thread runs skew
            for px,py in pts:
                q=hypot(px,py);k=(q+gr)/q;a=atan2(py,px);c=round(a/P)*P;d=a-c
                if q>rp-1.14*mod:d=(1 if d>0 else -1)*max(0,abs(d)-rel/(q*k))
                a=c+d+tw;v.append((q*k*cos(a),q*k*sin(a),x))
        for i in range(n-1):
            for k in range(N):a=i*N+k;c=i*N+(k+1)%N;f.append((a,c,c+N,a+N))
        ri=min(hypot(*p) for p in pts)-mod*1.3
        for e,o in((0,0),(1,(n-1)*N)):
            base=len(v);z=v[o][2]
            for k in range(N):a=atan2(v[o+k][1],v[o+k][0]);v.append((ri*cos(a),ri*sin(a),z))
            for k in range(N):
                q=(o+k,base+k,base+(k+1)%N,o+(k+1)%N);f.append(q if e==0 else q[::-1])
        i0=len(v)-2*N
        for k in range(N):f.append((i0+k,i0+N+k,i0+N+(k+1)%N,i0+(k+1)%N))
        return s.b.raw(v,f,m,32),ri
    def link(s,p,d,m='steel',n=9,seg=7):
        """round chain link, length along x, plane xy"""
        w=d*1.32;L=p/2;R=w;pts=[(L-.0+ (R)*cos(t)*0+0,0,0) for t in()]
        # stadium: straight length p-2*? inner pitch p -> centreline half length = p/2+d/2
        hl=p/2+d/2-R
        for i in range(n+1):a=-pi/2+pi*i/n;pts.append((hl+R*cos(a),R*sin(a),0))
        for i in range(n+1):a=pi/2+pi*i/n;pts.append((-hl+R*cos(a),R*sin(a),0))
        return s.b.tube(pts,d/2,m,seg,closed=True)
    def spring(s,r,L,turns,wire,m='steel',n=12):
        N=int(turns*n);return s.b.tube([(r*cos(tau*turns*i/N),r*sin(tau*turns*i/N),-L/2+L*i/N) for i in range(N+1)],wire,m,6)
    def fluted(s,r,h,m='green',n=14,z0=0,dep=.14):
        def f():
            N=n*6;o=[((r-dep*r*max(0,cos(n*tau*i/N))**.7)*cos(tau*i/N),(r-dep*r*max(0,cos(n*tau*i/N))**.7)*sin(tau*i/N)) for i in range(N)];return s.b.extrude(o,h,m,(),z0=z0)
        return s.memo(('flu',r,round(h,4),m,n,z0),f)
    def text(s,t,size,m='black',dep=.0012):
        """flat lettering, dep/2 above the xy plane"""
        def f():
            cu=bpy.data.curves.new('t','FONT');cu.body=t;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=2 if size>.02 else 1
            if os.path.exists(FONT):cu.font=bpy.data.fonts.load(FONT,check_existing=True)
            o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
            bm=bmesh.new();bm.from_mesh(me);bmesh.ops.translate(bm,vec=(0,0,dep/2),verts=bm.verts);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=size*.002);bm.normal_update()
            for g in bm.faces:
                if g.normal.z<0:g.normal_flip()
            bm.to_mesh(me);bm.free();s.b.n+=1;me.name=f'{s.b.pre}.t{s.b.n}';me.materials.clear();me.materials.append(mat(m));return me
        return s.memo(('tx',t,size,m,dep),f)
def inside(p,l):
    x,y=p;r=False;n=len(l);j=n-1
    for i in range(n):
        a,b_=l[i],l[j]
        if (a[1]>y)!=(b_[1]>y) and x<(b_[0]-a[0])*(y-a[1])/(b_[1]-a[1])+a[0]:r=not r
        j=i
    return r
# ------------------------------------------------------------------------------------------------ geometry from the kinematics (F_gen.mjs), cached in F_geo.py by the hash of its sources
def load_geo():
    import hashlib
    h=hashlib.sha1(b''.join(open(os.path.join(H_,f),'rb').read() for f in('F_kin.js','F_out.js','F_gen.mjs'))).hexdigest();p=os.path.join(H_,'F_geo.py')
    try:
        ns={};exec(open(p).read(),ns)
        if ns.get('SRC')==h:return json.loads(ns['GEO'])
    except Exception:ns={}
    try:
        s=subprocess.check_output(['node',os.path.join(H_,'F_gen.mjs')],text=True).strip();open(p,'w').write('# generated by F_gen.mjs (see F_lib.load_geo)\nSRC=%r\nGEO=r"""%s"""\n'%(h,s));return json.loads(s)
    except Exception as e:
        if ns.get('GEO'):print('F: node failed, using stored geometry',e);return json.loads(ns['GEO'])
        raise
import re as _re
class Ctx:
    """collects the parts of every arbor, static castings, bearings"""
    def __init__(s,b):
        s.b=b;s.k=Kit(b);s.G=load_geo();s.L=s.G['LAY'];s.P={};s.D={}
    # --- arbors
    def on(s,arb,me,at,ph=0,flip=0):
        A=s.G['ARB'][arb];k='xyz'.index(A['ax']);s.P.setdefault(arb,[]).append((me,T(0,0,at-A['p'][k])@Rz(ph)@(Rx(pi) if flip else Matrix())))
    def shaft(s,arb,a0,a1,r,m='steel',seg=20,bev=.0012):s.on(arb,s.b.cyl(r,a1-a0,m,seg,bevel=min(bev,r*.3),z0=0),a0)
    def outl(s,name):return s.G['outl'][s.G['gearKey'][name]]
    def gear(s,name,**kw):
        g=s.G['GEAR'][name];key=('gear',s.G['gearKey'][name],g['w'],tuple(sorted((a,str(c)) for a,c in kw.items())));me=s.k.memo(key,lambda:s.k.wheel(s.outl(name),g['w'],**kw));s.on(g['arb'],me,g['at'],s.G['PH'][name]);return me
    def bev(s,name,bore,**kw):
        g=s.G['BEV'][name];k='xyz'.index(s.G['ARB'][g['arb']]['ax']);key=('bev',g['T'],g['T2'],g['mod'],g['face'],bore,str(sorted(kw.items())))
        me=s.k.memo(key,lambda:s.k.bevel(g['mod'],g['T'],g['T2'],g['face'],bore,**kw));s.on(g['arb'],me,g['apex'][k],s.G['PH'][name],g['s']<0)
    def node(s,name,parts):
        me=s.b.join(parts) if len(parts)>1 or (len(parts)==1 and parts[0][1]!=Matrix()) else parts[0][0];return s.b.node('F.'+name,me)
    def flush(s):
        """one mesh per arbor ; larger parts that occur several times become nodes of their own sharing their mesh (F_nodes.js tells st_F.js where they sit)"""
        n={};R=[]
        for p in s.P.values():
            for m,_ in p:n[m.name]=n.get(m.name,0)+1
        for a,p in s.P.items():
            own=[(m,M) for m,M in p if n[m.name]<2 or len(m.vertices)<430];sh=[(m,M) for m,M in p if not(n[m.name]<2 or len(m.vertices)<430)]
            if not own:own,sh=sh[:1],sh[1:]
            s.node(a,own)
            for i,(m,M) in enumerate(sh):
                s.b.node('F.%s.%d'%(a,i),m);l,q,_=M.decompose();R.append(['F.%s.%d'%(a,i),a,[round(v,6) for v in l],[round(v,7) for v in(q.x,q.y,q.z,q.w)]])
        tx='// generated by F_lib.Ctx.flush : repeated parts carried by the arbors [node, arbor, offset, rotation]\nexport const NODES='+json.dumps(R,separators=(',',':'))+';\n';p=os.path.join(H_,'F_nodes.js')
        if not os.path.exists(p) or open(p).read()!=tx:open(p,'w').write(tx)
        s.P={}
    # --- statics
    def st(s,me,M):
        import sys
        fr=sys._getframe(1)
        if fr.f_code.co_name in('ybear','standard','<lambda>'):fr=fr.f_back if fr.f_code.co_name!='standard' else fr
        s.n=getattr(s,'n',0)+1;return s.b.put(me,rot=M,name='F.st.%s.%d.%d'%(fr.f_code.co_name,fr.f_lineno,s.n))
    # --- bearings : axis local z, up local +y. bush of bronze (or ruby), cap with two bolts, oil cup
    def bearing(s,r,R,w,oil=True,cap=True,jewel=False):
        def f():
            k=s.k;P=[]
            if jewel:P.append((k.jewel(r,R*.80,w+.004,3,True),T()))
            else:P.append((s.b.lathe([(r,-w/2-.004),(R*.70,-w/2-.004),(R*.76,-w/2-.002),(R*.76,w/2+.002),(R*.70,w/2+.004),(r,w/2+.004),(r+.0012,w/2+.0028),(r+.0012,-w/2-.0028),(r,-w/2-.004)],'bronze',24),T()))
            if cap:
                e=R+.019;o=arc(0,0,R+.003,0,pi,22)+[(-R-.003,.003),(-e+.003,.003),(-e,0),(-e,-.011),(-R*.8,-.011)]+arc(0,0,R*.76,pi,0,16)+[(R*.8,-.011),(e,-.011),(e,0),(e-.003,.003),(R+.003,.003)]
                o=arc(0,0,R+.003,.16,pi-.16,16)+[(-e+.002,.010),(-e,.008),(-e,0),(-R*.765,0)]+arc(0,0,R*.765,pi,0,12)[1:-1]+[(R*.765,0),(e,0),(e,.008),(e-.002,.010)]
                P.append((k.plate(o,w+.006,'green',(),.0015),T()))
                bo=k.bolt(min(.0062,w*.2),'brass')
                for q in(-1,1):P.append((bo,T(q*(R+.0105),.0095,0)@Rx(-pi/2)))
            if oil:P.append((k.oil(min(1.15,R/.034)),T(0,R+.002,0)@Rx(-pi/2)))
            return s.b.join(P)
        return s.k.memo(('brg',r,R,w,oil,cap,jewel),f)
    # --- bearing standards in a plane x=const. shafts: (y,z,rshaft,rboss[,flags]) flags: n no oil cup, c no cap
    def standard(s,x,shafts,y0,y1,t=.030,ties=(),extra=None,foot=.092,zb=0,w=.030):
        k=s.k;key=('std',str([tuple(q) for q in shafts]),y0,y1,t,str(ties),foot,str(extra),zb)
        def f():
            def sd(Y,Z):
                d=sd_box(Y,Z,y0,zb-.02,y1,zb+.040,.006)
                st=None
                for q in shafts:
                    y,z,rs,R=q[:4];yb=min(max(y,y0+.045),y1-.045);wt,wb=R*.50,R*.86
                    if len(q)>5 and q[5] is not None:
                        for p in q[5]:e=sd_cap(Y,Z,(y,z),p,wt,wb*.9);st=e if st is None else smin(st,e,.028)
                    else:e=sd_cap(Y,Z,(y,z-R*.3),(yb,zb+.03),wt,wb);st=e if st is None else smin(st,e,.028)
                for a,c,w in ties:st=smin(st,sd_cap(Y,Z,a,c,w),.022)
                if extra:
                    for a,c,wa,wc in extra:st=smin(st,sd_cap(Y,Z,a,c,wa,wc),.022)
                d=smin(d,st,.035)
                for q in shafts:d=smin(d,sd_disc(Y,Z,q[:2],q[3]),.010)
                return np.maximum(d,zb-Z)
            ym=[q[0] for q in shafts];zm=[q[1] for q in shafts];R=max(q[3] for q in shafts)
            bb=(min(min(ym)-R,y0)-.03,zb-.01,max(max(ym)+R,y1)+.03,max(zm)+R+.03)
            hs=[circ(q[3]*.755,20,q[0],q[1]) for q in shafts]
            body=k.cast(sd,bb,t,'green',.0045,.0014,.0035,holes=hs,line=(.0075,.0016));P=[(body,T())]
            P.append((k.plate(rrect(y0-.012,-foot/2,y1+.012,foot/2,.016),.020,'green',(),.003,0),T(0,zb,0)@Rx(-pi/2)))
            bo=k.bolt(.0085,'brass')
            for yy in(y0+.010,y1-.010):
                for zz in(-foot/2+.018,foot/2-.018):P.append((bo,T(yy,zb+.0195,zz)@Rx(-pi/2)))
            return s.b.join(P)
        s.st(k.memo(key,f),T(x,0,0)@YZ)
        for q in shafts:
            fl=q[4] if len(q)>4 and q[4] else '';M=T(x,q[0],q[1])@YZ;s.st(s.bearing(q[2],q[3],max(t,.030),False,'c' not in fl),M)
            if 'n' not in fl:s.st(s.k.oil(round(min(1.15,q[3]/.034),1)),M@T(0,q[3]+.002,0)@Rx(-pi/2))
