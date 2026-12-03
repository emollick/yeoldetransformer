# The cup, the usual method; then, as "longer" is said, the machine draws itself round the cup while the camera goes back: another method,
# and the title. (N0a N0b N1)
from kit import *
CUE=dict(pre=2.0,lines=[('N0a',0),('N0b',.55),('N1',.9)],post=7.5)
SS=2
TN=7;TD=.25                                  # the table top's wash: the mean of TN sweeps spread over TD s (see frame)
CUP=r'^G\.(st398|st400|st423|st425|st427|st432|teasurf)$'      # the cup, its saucer and spoon, and the tea in it
C0=np.array([-2.236,-1.63,.745])             # the cup
CC=np.array([-2.236,-1.63,.752]);SC=.118     # the camera on the cup: centre and size (half height, m)
EC=np.array([.15,0,2.55]);ES=3.75            # the camera on the whole machine, as s02 opens
MT=24*8+.5+2.2                               # machine time, as s02 opens: tick 2.7 of cycle 8 (the turn that will say THE); it stands still here
def glide(t,t0,t1,a,b):
    """0..1 from t0 to t1 at an even pace: speeding up over the first a seconds and slowing down over the last b seconds"""
    D=t1-t0;u=min(max(t-t0,0.),D);f=lambda w:w**3-w**4/2       # f: the integral of ease
    s=a*f(u/a) if u<a else a/2+(u-a) if u<D-b else a/2+(D-b-a)+b*(.5-f((D-u)/b))
    return s/(D-(a+b)/2)
def camat(s):
    """the camera between the cup and the whole machine: its centre moves in step with its size, so the cup soon settles where it ends"""
    ctr=lerp(CC,EC,(s-SC)/(ES-SC));return Cam(ctr-[0,20,0],ctr,size=s)
def setup(x):
    st=x.st;st.state(MT,st='ABCDEFG')
    a,b=wboxes(st.M);g=np.array([n[0]=='G' for n in st.names])
    near=(a[:,0]>-3.1)&(b[:,0]<-.9)&(a[:,1]>-2.4)&(b[:,1]<-.95)&(b[:,2]<1.6)          # of the room, keep only what stands on and round the tea table, and the thermometer's rod
    x.room=g&~near;x.cup=st.sel(CUP);x.steam=st.sel(r'^G\.(steam|skin)')
    A=x.at
    x.tThis=A('N0a');x.tCup=A('N0a','cup');x.tTouch=A('N0b','touch');x.tKnow=A('N0b','know');x.tTakes=A('N0b','takes');x.tN1=A('N1');x.tL=A('N1','longer')
    x.p0=x.tL-.1;x.p1=x.p0+6.6               # the camera leaves the cup as "longer" is said, and takes its time coming to rest
    x.f2=x.p0+4.9                            # Fig. 2 as it slows down, then the title once the whole machine is drawn and coloured
def size_at(x,t):return math.exp(lerp(math.log(SC),math.log(ES),glide(t,x.p0,x.p1,.7,3.8)))
def frame(x,t):
    st=x.st;s=size_at(x,t);cam=camat(s);q=seg(math.log(s),math.log(SC),math.log(2.4))
    st.state(MT,st='ABCDEFG');st.A['layer']=0;st.C['layer']=0;st.on&=~x.room;st.on&=~x.steam;st.chide(r'^G\.(?!coil)')
    # the machine draws itself out from the cup, pen in front and colour behind; the pen keeps a little way out from the cup as the camera goes back,
    # then runs on through the rest of the machine as the camera comes to rest
    r=1.32*s*ease(seg(t,x.p0,x.p0+.8))+9.2*ease(seg(t,x.p0+2.2,x.p0+5.6))-.02*(t<x.p0)
    wave(st,tuple(C0),r,.42*s+.02,lag=.40*s)
    # the walnut table top is wider than the picture when the pen reaches it, so at the wave's pace its pen and its brown wash would cross the
    # whole frame in three or four frames: it takes its own, slower time instead (ink from 11.0 to 11.5 s, the wash following from 11.3 to 12.0 s)
    # Even so its ragged front, whose blots stay put on the screen while the camera goes back, would jump a quarter of the picture in one frame
    # (11.71 s), and its shadow would come on in one frame (11.60 s): the wash is laid as the mean of TN sweeps spread over TD s (see the render)
    tt=seg(t,x.p0+.3,x.p0+.8);top=st.sel(r'^G\.st377$')
    def rw(q):k=seg(q,x.p0+.55,x.p0+1.3);return 2 if k>=1 else k*1.1
    st.A['rev'][top]=2 if tt>=1 else tt*1.1;st.A['revw'][top]=rw(t)
    TW=[rw(t+TD*(j/(TN-1)-.5)) for j in range(TN)]
    # the cup is drawn first, on bare paper: the pen, then the wash (the tea and the spoon with it)
    th=x.tThis;kp=seg(t,.3,th+.15);kw=seg(t,th-.4,th+1.4)
    st.reveal(x.cup,2 if kp>=1 else ease(kp)*1.08,2 if kw>=1 else ease(kw)*1.1,C0[0]-.105,C0[0]+.105)
    k2=seg(t,th-.35,th+.25);k3=seg(t,th+.5,th+1.2)
    st.reveal(r'^G\.st432$',2 if k2>=1 else k2,2 if k3>=1 else k3,C0[0]-.05,C0[0]+.11)
    R=lambda:st.render(cam,ss=3,lineW=lerp(1.5,.62,ease(q)),wash=1.22,inkA=lerp(.92,.85,q),aoR=lerp(.012,.06,q),shadow=3072,sc=(cam.at[0],cam.at[1]*.5,cam.at[2]),sr=max(.25,s*2.0))
    if len(set(TW))>1:                       # the table top's wash under way: each patch of it, and its shadow, comes in over about 0.3 s
        acc=0.
        for v in TW:st.A['revw'][top]=v;acc=acc+R().astype(np.float32)
        img=(acc/TN+.5).astype(np.uint8);st.A['revw'][top]=rw(t)
    else:img=R()
    o=x.ink(img);st.cam=cam
    # steam, in pen
    t3=x.tCup-.2;ks=smooth(t,t3,t3+1.4)*(1-smooth(s,.5,1.2))
    if ks>0:
        for j,dx in enumerate((-.018,.004,.024)):
            p=st.xy((C0[0]-.010+dx,-1.63,.778));f=540/s;h=(.060+.012*math.sin(t*.8+j*2))*f
            P=[]
            for i in range(25):
                u=i/24;P.append((p[0]+f*(.0035+.010*u)*math.sin(4.6*u-2.0*t+j*2.1)+f*.004*u*math.sin(2.1*u-1.1*t+j*3.7),p[1]-h*u))
            o.line(P,PENCIL,lerp(2.4,1.2,seg(s,.118,.8)),ks*(.55+.25*math.sin(t*.9+j*2.3)),smooth(t,t3+.2*j,t3+1.6+.2*j),k0=.05*(j+1),curve=True)
    # Fig. 1: the usual method. It is cleared away as "This" is said, before the machine comes
    a0=1-smooth(t,x.tN1+.05,x.tL-.1)
    if a0>0:
        o.text(960,958,'Fig. 1.  The usual method.',34,'hi',INK,a0,'c',k=seg(t,x.tKnow,x.tKnow+1.1),halo=6)
        ta=x.tTouch;ka=seg(t,ta-.1,ta+.35)
        if ka>0:
            p=st.xy((C0[0]-.041,-1.67,.748));q_=(p[0]-250,p[1]-118)
            o.arrow((q_[0]+30,q_[1]+20),(p[0]-6,p[1]-2),VERM,4.,a0,ka,head=20)
            o.text(q_[0]+14,q_[1]+6,'touch here',42,'i',VERM,a0,'r',k=seg(t,ta+.05,ta+.6),halo=6)
        tb=x.tTakes
        if t>tb:
            p=st.xy((C0[0],-1.63,.70));o.dim((p[0]-95,p[1]+46),(p[0]+95,p[1]+46),-1,'1 second',32,INK,seg(t,tb,tb+.8),a0)
    # Fig. 2: another method; the cup ringed in it; the title
    te=x.f2
    if t>te-.2:
        p=st.xy((C0[0],-1.63,.74));o.ring(p,34,VERM,3.,1,seg(t,te-.2,te+.6),seed=4)
        o.text(960,1032,'Fig. 2.  Another method.',34,'hi',INK,1,'c',k=seg(t,te,te+1.1),halo=7)
        o.text(960,96,'THE WORKS',84,'h',INK,1,'c',k=seg(t,te+.4,te+1.4),halo=8,sp=10)       # written as the camera all but stops, so that the whole title
        o.text(960,150,'how the Answering Machine answers',38,'hi',BLUE,1,'c',k=seg(t,te+.9,te+2.0),halo=7)   # stands complete for 1.25 s before the dissolve
    return x.img(o)
