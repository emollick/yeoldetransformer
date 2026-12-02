# The cup, the usual method; then the machine draws itself around it. (N0a N0b N1)
from kit import *
CUE=dict(pre=2.3,lines=[('N0a',0),('N0b',.55),('N1',1.0)],post=8.6)
SS=2
CUP=r'^G\.(st398|st400|st423|st425|st427|st432|teasurf)$'
C0=np.array([-2.236,-1.63,.745])
def setup(x):
    st=x.st;st.state(24*8+.5,st='ABCDEFG');x.keepG=None
    # of the room, keep only what stands on and round the tea table, and the thermometer's rod
    a,b=wboxes(st.M);m=(a+b)/2;g=np.array([n[0]=='G' for n in st.names])
    near=(a[:,0]>-3.1)&(b[:,0]<-.9)&(a[:,1]>-2.4)&(b[:,1]<-.95)&(b[:,2]<1.6)
    x.room=g&~near;x.therm=g&near
    x.cup=st.sel(CUP)
    x.d=np.linalg.norm((m-C0)[:,[0,2]],axis=1)
    x.steam=st.sel(r'^G\.(steam|skin)')
def frame(x,t):
    st=x.st;tw=x.at('N1','is') if False else x.at('N1')+.55     # the pull-back starts just after "This..."
    T1=x.dur-.1;k=seg(t,tw,tw+7.2)
    z=ease3(k);size=.118*(3.75/.118)**z
    ctr=np.array([-2.236,-1.63,.752])*(1-z**.6)+np.array([.15,0,2.55])*z**.6
    ctr=lerp(np.array([-2.236,-1.63,.752]),np.array([.15,0,2.55]),(size-.118)/(3.75-.118))
    cam=Cam(ctr-[0,20,0],ctr,size=size)
    run=max(0,t-(tw+7.0));mt=24*8+.5+1.6*max(0,run-.4)**1.0*ease(seg(run,.4,1.6))
    st.state(mt,st='ABCDEFG');st.A['layer']=0;st.C['layer']=0;st.on&=~x.room;st.on&=~x.steam;st.chide(r'^G\.(?!coil)')
    if t<tw-.2:
        st.only(x.cup);st.chide('.')
        kp=seg(t,.35,2.5);st.reveal(x.cup,ease(kp)*1.08 if kp<1 else 2,2*(t>3.9) or ease(seg(t,1.9,3.8))*1.1,C0[0]-.105,C0[0]+.105)
        st.reveal(r'^G\.st432$',2 if t>2.6 else seg(t,2.0,2.6),2 if t>3.6 else seg(t,2.9,3.6),C0[0]-.05,C0[0]+.11);st.reveal(r'^G\.teasurf$',2,2,0,1)
        img=st.render(cam,ss=3,lineW=1.5,wash=1.2,inkA=.92,aoR=.012,shadow=2048,sc=tuple(C0),sr=.2)
    else:
        r=1.35*size*(1+.75*ease(seg(k,.82,1.0)))+6.5*ease(seg(k,.9,1.12)) if k<1.2 else 99
        r=lerp(.10,1.32*size,ease(seg(k,0,.12)))+7*ease(seg(t,tw+6.2,tw+8.0))
        wave(st,tuple(C0),r,.42*size+.02,lag=.40*size)
        st.A['rev'][x.cup]=2;st.A['revw'][x.cup]=2
        lw=lerp(1.5,.62,ease(seg(math.log(size),math.log(.118),math.log(2.4))));q=seg(math.log(size),math.log(.118),math.log(2.4))
        img=st.render(cam,ss=3,lineW=lw,wash=1.22,inkA=lerp(.92,.85,q),aoR=lerp(.012,.06,q),shadow=3072,sc=(ctr[0],ctr[1]*.5,ctr[2]),sr=max(.25,size*2.0))
    o=x.ink(img);st.cam=cam
    # steam, in pen
    ks=smooth(t,3.0,4.4)*(1-smooth(size,.5,1.2))
    if ks>0:
        for j,dx in enumerate((-.018,.004,.024)):
            p=st.xy((C0[0]-.010+dx,-1.63,.778));f=540/size;h=(.060+.012*math.sin(t*.8+j*2))*f*(1+.0*j)
            P=[]
            for i in range(25):
                u=i/24;P.append((p[0]+f*(.0035+.010*u)*math.sin(4.6*u-2.0*t+j*2.1)+f*.004*u*math.sin(2.1*u-1.1*t+j*3.7),p[1]-h*u))
            o.line(P,PENCIL,lerp(2.4,1.2,seg(size,.118,.8)),ks*(.55+.25*math.sin(t*.9+j*2.3)),smooth(t,3.0+.2*j,4.6+.2*j),k0=.05*(j+1),curve=True)
    # the usual method
    a0=1-smooth(t,tw-.15,tw+.5)
    o.text(960,958,'Fig. 1.  The usual method.',34,'hi',INK,a0,'c',k=seg(t,x.at('N0b','find'),x.at('N0b','find')+1.1),halo=6)
    ta=x.at('N0b','touch');ka=seg(t,ta-.1,ta+.35)
    if a0>0 and ka>0:
        p=st.xy((C0[0]-.041,-1.67,.748));q=(p[0]-250,p[1]-118)
        o.arrow((q[0]+30,q[1]+20),(p[0]-6,p[1]-2),VERM,4.,a0,ka,head=20)
        o.text(q[0]+14,q[1]+6,'touch here',42,'i',VERM,a0,'r',k=seg(t,ta+.05,ta+.6),halo=6)
    tb=x.at('N0b','takes')
    if a0>0 and t>tb:
        p=st.xy((C0[0],-1.63,.70));o.dim((p[0]-95,p[1]+46),(p[0]+95,p[1]+46),-1,'1 second',28,INK,seg(t,tb,tb+.8),a0)
    # the other method
    te=tw+7.4;a1=smooth(t,te,te+.6)
    if a1>0:
        p=st.xy((C0[0],-1.63,.74));o.ring(p,34,VERM,3.,1,seg(t,te-.2,te+.6),seed=4)
        o.text(960,1032,'Fig. 2.  The other method.',34,'hi',INK,1,'c',k=seg(t,te,te+1.1),halo=7)
        o.text(960,96,'THE WORKS',84,'h',INK,1,'c',k=seg(t,te+.9,te+2.0),halo=8,sp=10)
        o.text(960,150,'how the Answering Machine answers',38,'hi',BLUE,1,'c',k=seg(t,te+1.5,te+2.8),halo=7)
    return x.img(o)
