# The carousel: a word's button is pressed, the word's tablet drops on to its hook and rides the chain to the carousel;
# fifteen slots there hold the context, the words so far (the START plate sits in the sixteenth). (N5)
from kit import *
CUE=dict(pre=1.0,lines=[('N5',0)],post=1.3)
C=24*3                                     # turn 3 of the run (core.js cycle 3): HOT's button is pressed as the question is typed (IS THE TEA are in slots 0-2, HOT goes into slot 3)
V=17                                       # HOT (its tablets are E.tab.17.*; the first copy, E.tab.17.0, is the one that rides)
XK=-.05+.22*V                              # XV(17): HOT's column (button, wire, magazine)
CAR=np.array([-5.3,.15]);RC=.785;ZC=1.25   # carousel axis, tablet centre radius and height (A_iface)
BC=dict(py=-.27,pz=4.941,fa=.0376,wx=.11)  # the bell crank at the top of the button's tracker wire (st_E.js G.bc)
SOFAR=['E.tab.0.0','E.tab.1.0','E.tab.9.0','E.tab.17.0']   # the words so far, in slots 0-3 (plates 1-4): IS THE TEA HOT
ARC=(1.02,1.16)                            # radius and height of the vermilion line drawn round the slots that hold the words: just outside the rim, under the numbers
def look(phi,el):
    """direction the camera looks along: heading phi (degrees, 0 = toward +y, positive = from the right), elevation el (degrees down)"""
    p=math.radians(phi);e=math.radians(el);return np.array([-math.sin(p)*math.cos(e),math.cos(p)*math.cos(e),-math.sin(e)])
def cam(at,phi,el,size,**k):
    at=np.array(at,float);return Cam(at-12*look(phi,el),at,size=size,**k)
def offs(c,p):
    """where world point p lies on camera c's sheet: (right, up) from the centre, in units of the camera's half height"""
    d=np.asarray(p,float)-c.at;return np.array([d@c.R[0],d@c.R[1]])/c.size
def anchored(c,p,u):
    """camera c moved sideways (same view, same size) so that p lies at u (as offs)"""
    d=np.asarray(p,float)-c.at;cur=np.array([d@c.R[0],d@c.R[1]]);dl=c.R[0]*(cur[0]-u[0]*c.size)+c.R[1]*(cur[1]-u[1]*c.size)
    return Cam(c.eye+dl,c.at+dl,c.kind,c.size,c.lens,up=c.R[1],shift=c.shift,w=c.w,h=c.h,near=c.near)
def move(A,B,k,p=None,ez=ease3):
    """from camera A to camera B, k 0..1 (eased here); with p, that point travels straight across the sheet while the view turns and zooms"""
    e=ez(k);c=mixcam(A,B,e)
    if p is None or e<=0 or e>=1:return c
    return anchored(c,p,offs(A,p)*(1-e)+offs(B,p)*e)
def slotang(j,h):return -math.pi/8+(j-h)*math.pi/8          # core.js S.slotAngle
def numpos(st,an,pad=30):
    """where a slot's number goes on the sheet: out along the slot's own line from the middle of the carousel, clear of its rim and its posts"""
    w=lambda r,z:st.xy((CAR[0]+r*math.cos(an),CAR[1]+r*math.sin(an),z))
    c=st.xy((CAR[0],CAR[1],1.20));d=w(RC,1.20)-c;d/=np.linalg.norm(d)
    ext=max(float((p-c)@d) for p in (w(.975,1.0),w(.975,1.14),w(.93,1.40)))
    return c+d*(ext+pad)
CH=dict(a=.12,L=58*.22)                    # core.js: the chain runs 12.76 m in ticks 18.8-22.3, speeding up over the first 12% and slowing over the last
def chainTick(d):
    """the tick at which the chain has run d metres (inverse of core.js's chain profile)"""
    a=CH['a'];y=min(1.,max(0.,d/CH['L']));y0=a/(2*(1-a))
    u=math.sqrt(2*a*(1-a)*y) if y<y0 else 1-math.sqrt(2*a*(1-a)*(1-y)) if y>1-y0 else y*(1-a)+a/2
    return 18.8+3.5*u
def glide(u,a=.35):
    """0..1 with a steady middle: speeds up over the first a, slows over the last a"""
    u=min(1.,max(0.,u));return u*u/(2*a*(1-a)) if u<a else 1-(1-u)**2/(2*a*(1-a)) if u>1-a else (u-a/2)/(1-a)
def setup(x):
    st=x.st;a=x.at;e=x.end
    # cameras
    x.K=cam((XK-.216,-.677,.70),18,28,.48)               # HOT's button, right of centre: its wire leaves the top of the sheet where it carries on in the next shot
    x.M=cam((2.79,.15,4.30),-10,14,2.0)                   # the top of HOT's column: the gate, the magazine, the hook, and the chain's top run leading off to the left
    x.W=cam((-2.5,0,2.7),-10,20,2.6)                      # the left hand tower and the carousel, a little from above so that the carousel reads as a wheel
    x.T=cam((-5.30,.15,1.15),-28,50,1.10)                  # the carousel from above, from the front and left: the words face us
    # times (N5: Press a word's button. The word's tablet rides a chain to the carousel. Fifteen slots there hold the context: the words so far.)
    x.tP=a('N5','Press');x.tB=a('N5','button');x.tTab=a('N5','tablet');x.tC=a('N5','chain');x.tCar=a('N5','carousel');x.eCar=e('N5','carousel')
    x.tF=a('N5','Fifteen');x.tX=a('N5','context');x.tWd=a('N5','words')
    x.d0=e('N5','button')+.06;x.d1=x.d0+.50              # dissolve from the button to the top of its column, once the button is named (both shots still, at the same machine time)
    x.r0=x.tTab+.19;x.r1=x.eCar+.29                       # the ride, from the hook to the catches over the slot (2.88 to 5.1: it is moving at 'rides', 3.21)
    x.m0=x.r0;x.m1=x.tCar+.25                             # along the top run to the left hand tower, with the tablet (the carousel is whole on the sheet as it is named)
    x.p0=x.tCar-.05;x.p1=x.tF+.38                         # down on to the carousel (overlapping the end of the pan, so the camera never stops)
    # machine time (ticks of turn 3) at scene time
    G=geo();x.chain=np.array([bool(re.match(r'^E\.(ln|hk|fg)\.\d+$',n)) for n in G.names])
    x.dist=XK-(-4.515+.2)+math.pi/2*.2+(4.62-.2-1.75)   # core.js chainDist(17): chain run from HOT's column to the catches, 10.99 m
    x.arr=chainTick(x.dist)                               # the tick it arrives over the slot (core.js S.arrive, 21.663)
    x.mk=[(0,17.12),(x.tP-.02,17.12),(x.tP+.50,17.90),(x.d1-.05,17.97),(x.d1+.13,18.25),(x.r0-.07,18.72),(x.r0,18.80),(x.r1,x.arr),(x.r1+.25,x.arr+.22),(x.r1+.85,22.995),(x.dur+5,22.995)]
    x.ez=[True]*(len(x.mk)-1);x.ez[7]=False                          # the drop into the slot runs at the machine's own pace (it falls)
def mt(x,t):
    if x.r0<t<x.r1:return C+chainTick(x.dist*glide((t-x.r0)/(x.r1-x.r0)))     # the ride: the tablet's own run, smooth, from the hook to the catches
    return C+ramp(t,x.mk,x.ez)
def camat(x,t):
    """(camera, second camera or None, how far the dissolve to it has gone)"""
    if t<x.d0:return x.K,None,0.
    if t<x.d1:return x.K,x.M,smooth(t,x.d0,x.d1)        # the button dissolves into the top of its column
    if t<x.m0:return x.M,None,0.
    c=move(x.M,x.W,seg(t,x.m0,x.m1),ez=ease)            # along the top run with the tablet (a gentle ease: its top speed is a fifth lower) ...
    if t<x.p0:return c,None,0.
    return move(c,x.T,seg(t,x.p0,x.p1),(CAR[0]+RC,CAR[1],ZC)),None,0.   # ... and down on to the carousel: the slot it falls into travels straight across the sheet
def pic(x,t,c,kw):
    """the machine seen by camera c, with the pull on the button's tracker wire drawn up it in vermilion"""
    st=x.st;img=st.render(c,shadow=2048,sc=tuple(c.at),sr=2.2*c.size+.2,lineW=1.1,aoR=.02)
    if kw<=0:return img
    o=x.ink(img);q=np.array(st.nodes['E.bc.17'][3:7]);ba=2*math.atan2(q[0],q[3])
    p0=st.pos('E.wr.17');p1=np.array([XK+BC['wx'],BC['py']-BC['fa']*math.cos(ba),BC['pz']-BC['fa']*math.sin(ba)])
    P=[st.xy(p0+(p1-p0)*u) for u in np.linspace(.015,1,24)]
    o.line(P,VERM,2.6,kw,ease(seg(t,x.tP+.05,x.d1-.05)))
    return x.img(o)
def colour(x,t,drop=''):
    """what is drawn in colour at scene time t, following the tablet. drop 'c' leaves out the chain, its sprockets and the catches, for the dissolve
    at the end of their ramp (see frame)"""
    st=x.st
    kK=1-smooth(t,x.r0,x.r0+.6)                                            # the button and its wire
    kG=smooth(t,x.d0-.3,x.d0)*(1-smooth(t,x.r0+.5,x.r0+1.0))               # the gate at the top of the wire, HOT's magazine (in colour by the time the dissolve shows them)
    kC=smooth(t,x.d1-.3,x.r0)*(1-smooth(t,x.p0+.1,x.p1))*(drop!='c')       # the chain
    kB=smooth(t,x.r0+.6,x.r1-.2)*(1-smooth(t,x.p0+.2,x.p1))*(drop!='c')    # the catches over the slot, which hold the tablet and let it drop
    kT=smooth(t,x.tCar-.3,x.tCar+.2)                                       # the carousel, as it is named
    st.focus(r'^E\.(key|kt|wr)\.17$',kK);st.tint(r'^E\.(key|kt)\.17$',TV,.75*smooth(t,x.tP-.05,x.tP+.25)*kK)
    st.focus(r'^E\.(bc|lk|jk|lat|sel|car|drm|prd|dog|mag|wpl|wtx)\.17$',kG);st.focus(r'^E\.tab\.17\.([1-9]|1[01])$',kG)
    T3=st.M[:,[3,7,11]];st.focus(x.chain&(T3[:,0]>-4.80)&(T3[:,2]<4.90),kC);st.focus(r'^E\.sp[AB]$',kC)   # the runs that carry the tablet: the top run and the way down
    st.focus(r'^E\.cat\.\d$',kB)
    kH=smooth(t,x.tTab-.35,x.tTab-.1)                                      # the word's tablet: vermilion as it is named, until it is in its slot
    st.focus(r'^E\.tab\.17\.0$',max(kG,kC,kT,kH));st.tint(r'^E\.tab\.17\.0$',TV,.85*kH*(1-smooth(t,x.tF-.1,x.tF+.5)))
    st.focus(r'^A\.(slot|num|start|clip)\.?',.6*kT);st.focus(r'^E\.tab\.(0|1|9)\.0$',kT)
    # the words so far: IS THE TEA HOT, in vermilion one after another, in the order they came
    for i,n in enumerate(SOFAR):
        kw_=smooth(t,x.tWd-.12+.13*i,x.tWd+.18+.13*i)
        if kw_>0:st.tint('^'+re.escape(n)+'$',TV,.8*kw_)
def frame(x,t):
    st=x.st;m=mt(x,t);S=st.state(m,st='ABCDEF')
    c,c2,kd=camat(x,t)
    A0,C0=st.A.copy(),st.C.copy()                                          # the parts as loaded, all pale
    colour(x,t)
    # ---------------------------------------------------------------- the picture (through the dissolve, both shots, each with the pull on the tracker wire)
    kw=fade(t,x.tP+.05,x.r0+.3,.3,.4)
    img=pic(x,t,c,kw)
    if c2 is not None and kd>0:img=blendimg(img,pic(x,t,c2,kw),kd)
    # the chain, its sprockets and the catches go back to pencil as the camera comes to rest over the carousel: focus would drop them from the solid
    # front layer on one frame (at p1), so over the last 0.3 s of their ramp it is a dissolve to the picture without them
    if x.p1-.3<t<x.p1:
        st.A,st.C=A0.copy(),C0.copy();colour(x,t,'c');img=blendimg(img,pic(x,t,c,kw),smooth(t,x.p1-.3,x.p1))
    st.cam=c2 if c2 is not None and kd>=.5 else c
    o=x.ink(img)
    plate(o,t-.2,'Fig. 5','The carousel','context')          # Fig. 5: the cut plays this scene before s04, the tablet (cut.py ORDER)
    # ---------------------------------------------------------------- the word's tablet is HOT's (lettered while it hangs on its hook and sets off, gone before the fast part of the ride)
    kh=fade(t,x.tTab-.05,x.tC+.12,.3,.3)
    if kh>0:
        q=st.xy('E.tab.17.0');o.text(q[0]-42,q[1]+14,'HOT',36,'h',VERM,kh,'r',halo=6)
    # ---------------------------------------------------------------- fifteen slots, numbered as their enamel plates are (1 to 15); the START plate in the sixteenth
    h=S['h']
    for j in range(15):
        tj=x.tF+.30+.05*j;k=seg(t,tj,tj+.22)
        if k<=0:continue
        p=numpos(st,slotang(j,h),pad=45 if j<=3 else 30)        # the word slots' numbers a little further out, clear of the line round the context
        o.text(p[0],p[1]+12,str(j+1),35,'i',INK,1,'c',k=k,halo=6)
    k=seg(t,x.tF+.30+.05*15+.08,x.tF+.30+.05*15+.45)
    if k>0:
        p=numpos(st,slotang(15,h),pad=36);o.text(p[0],p[1]+9,'START',22,'b',PENCIL,1,'c',k=k,halo=5)
    # ---------------------------------------------------------------- the context: the slots that hold the words so far, marked as it is named
    kx=ease(seg(t,x.tX-.12,x.tX+.40))
    if kx>0:
        a0=slotang(0,h)-math.pi/16;a1=slotang(3,h)+math.pi/16
        P=[st.xy((CAR[0]+ARC[0]*math.cos(a),CAR[1]+ARC[0]*math.sin(a),ARC[1])) for a in np.linspace(a0,a1,33)]
        o.line(P,VERM,3.4,1,kx,curve=True)
        am=(a0+a1)/2;p=st.xy((CAR[0]+ARC[0]*math.cos(am),CAR[1]+ARC[0]*math.sin(am),ARC[1]));q=numpos(st,am,pad=70)
        o.leader(p,q,'context',34,'hi',BLUE,k=seg(t,x.tX-.02,x.tX+.62),lc=INK,side='r',run=18)
        # ... the words so far, written as their tablets turn vermilion, in the order they came
        kq=seg(t,x.tWd-.12,x.tWd+.57)
        if kq>0:o.text(q[0]+26,q[1]+34*.32+34,'IS THE TEA HOT',26,'b',VERM,1,'l',k=kq,halo=6)
    o.block(5,14,'Carousel')
    return x.img(o)
