# Two questions from visitors, each lettered on a card, then answered. (N14a N14b N14c)
# 1 "And this all actually operates?"  The whole machine is drawn; the programme shaft turns and nearly every other part follows from its angle
#   (core.js Machine.state: programme shaft angle s1 = 2 pi x machine time / 24); then the check that set the arithmetic aside and measured the drawn
#   parts instead (am/rev/e2e.mjs, its output am/rev/e2e.out): the same word, 69 times out of 69; the worst difference anywhere was in a word rod's
#   height, 2.8 mm (e2e.out: "logit rod from cord length + noise vs core", 2.82e-3 m, run s4 at temperature 1.27, rod 19).
# 2 "So everything we see is simulated?"  The machine in its gallery with the tea; the brass, the string, the gallery and the tea go as they are named,
#   and at "And me" the pen that lettered the questions lifts from the paper and goes too.
# The pause before N14a and the gap before N14c are long on purpose: each holds a visitor's question, lettered on a card before it is answered.
from kit import *
import skia
CUE=dict(pre=3.2,lines=[('N14a',0),('N14b',.6),('N14c',3.2)],post=1.5)
C10,C11=24*10,24*11
MT0=C10+16.0                 # where the machine stands when the shaft starts: cycle 10 (IS) about to settle
MT1=C11+18.3                 # ... and where it stops: cycle 11 has chosen HOT, the bail fully down
DA=nrm((-16,-10,7.5))        # the whole machine, from the front left (as the shaft was first seen)
TH=math.radians(12);DG=np.array((0,-math.cos(TH),math.sin(TH)))   # the gallery, from the front, a little above
MEAS=r'^B\.(cam|drum|d0|disc\.[0-3]|sw|car)$|^C\.drum\.\d+$|^D\.(rod|lab)\.\d+$|^D\.cams$'   # what the check measured: snail, discs, dials, rods, noise cams
MEASC=r'^(B\.sum|C\.row\.\d+|D\.cord\.\d+)$'                                              # ... and the cords whose lengths it took
E2E='/home/user/w/am/rev/e2e.out'
STRING=(.80,.60,.38)          # the colour of string
def e2e():
    """the measuring check's own report: the answer words of each run, how many were compared and agreed, the worst disagreement in metres,
    and what it was a disagreement in (the name of its line)"""
    runs=[];cmp=eq=None;worst=0.;what=''
    for l in open(E2E):
        m=re.match(r'^(\S+)\s.*?([A-Z?!.][A-Z?!. ]*)\| unforced (\d+)',l)
        if m:w=m[2].split();n=int(m[3]);runs.append((m[1],w[:len(w)-n],w[len(w)-n:]));continue
        m=re.match(r'choices compared (\d+), equal (\d+)',l)
        if m:cmp,eq=int(m[1]),int(m[2]);continue
        m=re.match(r'(.*?)\s*\[m\]\s+([0-9.e+-]+)\s+at',l)
        if m and float(m[2])>worst:worst,what=float(m[2]),m[1]
    return runs,cmp,eq,worst,what
def pig(n):c=sheet.PIG[n][0];return tuple(int(255*v) for v in c)
# ---------------------------------------------------------------- the pen that letters the questions
PEN=[(0,.5),(8,2.6),(24,5.6),(46,8.0),(66,8.8),(70,9.6),(104,10.2),(108,11.4),(113,11.4),(116,10.6),(150,12.6),(196,11.6),(202,9.8),(560,6.6),(572,4.8),(578,0)]
def pen(o,tip,lift=0.,a=1.,ang=38.,scale=1.):
    """a dip pen lying over the sheet, nib at tip (1920 units), its holder running off to the lower right. lift: how high the nib is off the paper (px)"""
    if a<=0:return
    c=o.c;u=np.array((math.cos(math.radians(ang)),math.sin(math.radians(ang))));n=np.array((-u[1],u[0]));T=np.array(tip,float);k=scale*(1+lift*.0012)
    sl=np.array((.55,.72));sa=np.array((.15,.19))                   # the shadow falls to the lower right: further for the nib's lift, and along the rising holder
    def P(s,w):return T+u*s*k+n*w*k
    def outline(a0,a1,sh=0.):
        L=[(s,w) for s,w in PEN if a0<=s<=a1]
        if L[0][0]>a0:L=[(a0,np.interp(a0,*zip(*PEN)))]+L
        if L[-1][0]<a1:L=L+[(a1,np.interp(a1,*zip(*PEN)))]
        pts=[P(s,w)+(sl*lift+sa*s)*sh for s,w in L]+[P(s,-w)+(sl*lift+sa*s)*sh for s,w in L[::-1]]
        p=skia.Path();p.moveTo(*pts[0])
        for q in pts[1:]:p.lineTo(*q)
        p.close();return p
    for a0,a1,b in ((0,130,2.2),(130,330,5.),(330,578,8.5)):        # the shadow, softer the further it falls
        sp=skia.Paint(AntiAlias=True);sp.setColor4f(skia.Color4f(.28,.2,.14,.30*a*(1-min(.65,lift/160))));sp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,b+lift*.07));sp.setBlendMode(skia.BlendMode.kMultiply)
        c.drawPath(outline(a0,a1,1.),sp)
    def part(a0,a1,col,dark):
        p=outline(a0,a1);q=skia.Paint(AntiAlias=True)
        A=P((a0+a1)/2,12);B=P((a0+a1)/2,-12)
        q.setShader(skia.GradientShader.MakeLinear([skia.Point(*B),skia.Point(*A)],[skia.Color4f(*(v/255 for v in col),a),skia.Color4f(*(v/255*dark for v in col),a)]))
        c.drawPath(p,q);c.drawPath(p,o.pen(INK,1.5*k,a*.9))
    part(0,70,(196,206,214),.62)                                     # the steel nib
    part(70,116,pig('brass'),.70)                                    # the brass ferrule
    part(116,202,(150,104,76),.62)                                   # the grip
    part(202,578,(122,84,62),.60)                                    # the holder
    o.line([P(1.5,0),P(36,0)],INK,1.1*k,a*.85)                       # the slit and its hole
    o.dot(P(38,0),2.4*k,INK,a*.85)
    o.line([P(112,-11),P(112,11)],INK,1.0*k,a*.6)
def front(o,x,s,size,f,al,k):
    """where the write-on front of ink.text is: the pen's nib follows it"""
    W=o.width(s,size,f);x0=x-(W/2 if al=='c' else W if al=='r' else 0);return x0+W*1.12*k-W*.06,x0,W
# ---------------------------------------------------------------- the visitor's card
CARD1=dict(c=(960,500),w=700,h=250,rot=-1.4,lines=['“And this all','actually operates?”'])
CARD2=dict(c=(1500,198),w=720,h=230,rot=1.0,lines=['“So everything we see','is simulated?”'])
CS=50                                                       # size of the question's lettering
def cardpts(C):
    """baseline starts of the card's lines, in the card's own (unrotated) frame"""
    cx,cy=C['c'];return [(cx-C['w']/2+56,cy-8+i*62) for i in range(len(C['lines']))]
def rot(C,p):
    a=math.radians(C['rot']);cx,cy=C['c'];dx,dy=p[0]-cx,p[1]-cy;return (cx+dx*math.cos(a)-dy*math.sin(a),cy+dx*math.sin(a)+dy*math.cos(a))
def card(o,C,a,ks):
    """the card, with its lines written on as far as ks[i] (0..1)"""
    if a<=0:return
    cx,cy=C['c'];w,h=C['w'],C['h'];c=o.c;c.save();c.rotate(C['rot'],cx,cy)
    p=skia.Paint(AntiAlias=True);p.setColor4f(skia.Color4f(.25,.18,.12,.22*a));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,9))
    c.drawRect(skia.Rect.MakeXYWH(cx-w/2+4,cy-h/2+7,w,h),p)
    o.rect(cx-w/2,cy-h/2,w,h,(251,247,236),a);o.rect(cx-w/2,cy-h/2,w,h,INK,.85*a,stroke=1.3);o.rect(cx-w/2+7,cy-h/2+7,w-14,h-14,PENCIL,.55*a,stroke=.8)
    o.text(cx-w/2+30,cy-h/2+42,'A VISITOR ASKS',17,'sc',PENCIL,a,sp=2.5)
    for (bx,by),s,k in zip(cardpts(C),C['lines'],ks):o.text(bx,by,s,CS,'hi',INK,a,'l',k=k)
    c.restore()
def nib(o,C,i,k,t):
    """the nib on line i of the card at write-on k: on the front, bobbing with the letters"""
    bx,by=cardpts(C)[i];X,x0,W=front(o,bx,C['lines'][i],CS,'hi','l',k);X=min(max(X,x0),x0+W)
    y=by-CS*(.26+.20*math.sin(X/(CS*.40)*2*math.pi))+2*math.sin(t*23.)
    return rot(C,(X+4,y))
def ease2(t,keys):
    """a point moving along keys [(t,(x,y)),...], eased between them"""
    if t<=keys[0][0]:return np.array(keys[0][1],float)
    for (a,p),(b,q) in zip(keys,keys[1:]):
        if t<b:return np.array(p,float)+(np.array(q,float)-np.array(p,float))*ease3((t-a)/(b-a))
    return np.array(keys[-1][1],float)
def penpath(o,x,C,t,t0,rest):
    """the pen comes in from the lower right at t0, writes the card's two lines, then goes (rest False) or stays on the paper (rest True).
    returns (tip, lift, alpha, ks) or None"""
    L=C['lines'];d=[.046*len(s) for s in L]                                 # seconds a line
    w0=t0+.70;w1=w0+d[0];r1=w1+.28;w2=r1;w3=w2+d[1]
    ks=[seg(t,w0,w1),seg(t,w2,w3)]
    off=(2100,1260)
    s0=nib(o,C,0,0,t);e0=nib(o,C,0,1,t);s1=nib(o,C,1,0,t);e1=nib(o,C,1,1,t)
    if t<w0:tip=ease2(t,[(t0,off),(w0-.06,s0)]);lift=30*(1-smooth(t,w0-.25,w0))+6
    elif t<w1:tip=np.array(nib(o,C,0,ks[0],t));lift=0
    elif t<w2:tip=ease2(t,[(w1,e0),(w2,s1)]);lift=16*math.sin(math.pi*seg(t,w1,w2))
    elif t<w3:tip=np.array(nib(o,C,1,ks[1],t));lift=0
    else:
        if rest:tip=np.array(e1)+np.array((14,4))*smooth(t,w3,w3+.35);lift=0
        else:tip=ease2(t,[(w3,e1),(w3+.25,np.array(e1)+(10,-4)),(w3+.95,off)]);lift=28*smooth(t,w3,w3+.25)
    return tip,lift,ks,w3
# ---------------------------------------------------------------- the stage
def setup(x):
    st=x.st;a=x.at;e=x.end
    st.state(MT1,st='ABCDEFG')
    lo,hi=wboxes(st.M);nm=st.names;G=np.array([n[0]=='G' for n in nm])
    x.MACH=np.array([n[0] in 'ABCDEF' for n in nm])
    steam=st.sel(r'^G\.steam');sky=st.sel(r'^G\.(sky|skyf|laycard)')
    front_=G&(hi[:,1]<-16.9);ceil=G&(lo[:,2]>6.6)&~st.sel(r'^G\.st3(66|68|70|72|74)$');side=G&((hi[:,0]<-8.3)|(lo[:,0]>10.1))
    x.HIDE=steam|sky|front_|ceil|side
    x.LINK=st.sel(r'^G\.(r\d|bc\d|rol\d|rb\d|st6[6-9]\d|st7\d\d|st8[0-3]\d)$')         # the tea's link to the rail: rods, cranks, rollers, pedestals
    x.TEA=G&(lo[:,0]>-2.62)&(hi[:,0]<-1.78)&(lo[:,1]>-2.0)&(hi[:,1]<-1.2)&(hi[:,2]<1.15)&~steam&~x.LINK   # table, cup, saucer, spoon, biscuit, thermometer, candle
    x.ROOM=G&~x.TEA&~x.LINK&~x.HIDE
    # distance of every part from the programme shaft (F.S1: along x from -3.92 to 5.42 at y .70, z .55): the colour spreads out from it
    m=(lo+hi)/2;px=np.clip(m[:,0],-3.92,5.42);x.dS=np.sqrt((m[:,0]-px)**2+(m[:,1]-.70)**2+(m[:,2]-.55)**2)
    x.dSc=np.array([float(np.sqrt((np.clip(p.mean(0)[0],-3.92,5.42)-p.mean(0)[0])**2+(p.mean(0)[1]-.7)**2+(p.mean(0)[2]-.55)**2)) for p in st.pts])
    x.CORD=np.array([n[0]!='G' for n in st.cn])                                       # the machine's cords (the gallery's are never drawn with it)
    x.runs,x.ncmp,x.neq,x.worst,what=e2e()
    # what the worst difference was in: a word rod's height (the rod's height from its cord's measured length plus its noise cam, against core.js)
    x.wlab=f"worst difference in a word rod's height: {x.worst*1e3:.1f} mm" if what.startswith('logit rod') else f'worst difference {x.worst*1e3:.1f} mm'
    # cameras
    at=np.array((.27,.12,2.36));x.CA=Cam(at+DA*20,at,size=4.68)                   # the whole machine
    x.CA2=Cam(at+DA*20,at,size=4.82,shift=(.15,-.03))                                 # ... standing back, with room on the paper for the check
    at=np.array((.9,-1.0,3.15));x.CG=Cam(at+DG*12,at,size=4.45)
    at=np.array((-2.20,-1.60,.86));x.CT=Cam(at+DG*12,at,size=.50)
    # times
    x.tIn=a('N14a');x.tDraw=a('N14a','drawing');x.tOne=a('N14a','One');x.tShaft=a('N14a','shaft');x.tTurns=a('N14a','turns')
    x.tNearly=a('N14a','nearly');x.tPart=a('N14a',"part's");x.tFollows=a('N14a','follows');x.tFrom=a('N14a','from');x.tShafts=a('N14a',"shaft's");x.tAngle=a('N14a','angle')
    x.tWe=a('N14a','We');x.tArith=a('N14a','arithmetic');x.tMeas=a('N14a','measured');x.tDrawn=a('N14a','drawn');x.tSame=a('N14a','same');x.tWord=a('N14a','word')
    x.t69=a('N14a','sixty-nine');x.t69b=a('N14a','sixty-nine',n=2);x.eA=e('N14a')
    x.tB=a('N14b');x.tFric=a('N14b','friction');x.tDust=a('N14b','dust');x.tCost=a('N14b','cost');x.eB=e('N14b')
    x.tC=a('N14c');x.tYes=a('N14c','Yes');x.tBr=a('N14c','brass');x.tStr=a('N14c','string');x.tGal=a('N14c','gallery');x.tTea=a('N14c','tea');x.tAnd=a('N14c','And');x.tMe=a('N14c','me')
    x.c1=.30                                                  # the pen comes in to letter the first card
    x.c2=x.eB+.10                                             # ... and the second
    x.m0=x.tShaft-.05;x.m1=x.tWe-.10                         # the shaft turns from "shaft" and comes to rest, the machine with its word, just before "We set the arithmetic aside"
    x.rot0=x.eB+.05;x.rot1=x.rot0+2.0                         # the turn from the machine to the gallery
    x.push0=x.tBr-.05;x.push1=x.tTea-.15                     # the slow approach to the tea
    x.cam=[(0,x.CA),(x.m1,x.CA),(x.tArith+.6,x.CA2),(x.rot0,x.CA2),(x.rot1,x.CG)]
    x.TEAP=np.array((-2.20,-1.60,.86));c=x.CG;x.o0=np.array(((x.TEAP-c.at)@c.R[0],-(x.TEAP-c.at)@c.R[1]))*540/c.size
    # when each thing goes (seconds from its word)
    x.gone=[(x.tBr-.04,x.tBr+.72),(x.tStr-.04,x.tStr+.72),(x.tGal-.04,x.tGal+.80),(x.tTea-.02,x.tTea+.85)]
def trap(t,a,b,r):
    """0..1 over a..b with the speed rising over r seconds, steady, and falling over r seconds"""
    if t<=a:return 0.
    if t>=b:return 1.
    T=b-a;v=1/(T-r);u=t-a
    if u<r:return .5*v*u*u/r
    if u<T-r:return .5*v*r+v*(u-r)
    w=T-u;return 1-.5*v*w*w/r
def mt(x,t):return MT0+(MT1-MT0)*trap(t,x.m0,x.m1,.9)
def focusv(st,m,k,zero=False):
    """bring parts out of the pencil by their own amounts k (array over the mask). zero: onto the front layer even at k 0"""
    i=np.flatnonzero(m);k=np.asarray(k,np.float32);on=k>=0 if zero else k>0;i=i[on];k=k[on]
    st.A['layer'][i]=0;st.A['ink'][i]=st.GINK+(1-st.GINK)*k;st.A['wash'][i]=st.GW+(1-st.GW)*k
def cfocusv(st,k,m=None):
    """the same for the cords (k over all of them); m: the cords to bring onto the front layer, if not those with k>0"""
    k=np.asarray(k,np.float32);i=np.flatnonzero(k>0 if m is None else m)
    st.C['layer'][i]=0;st.C['ink'][i]=st.GINK+(1-st.GINK)*k[i];st.C['wash'][i]=st.GW+(1-st.GW)*k[i]
SPREAD=.15                    # the spreading colour's front layer takes the parts in by bands: what the front crosses in this many seconds
def spread(x,t):
    """the front layer of the colour spreading from the shaft, by bands: band b is every part the front reaches between T_b=t0+b*SPREAD and
    T_b+SPREAD; it stays in pencil until the front has crossed all of it, then is dissolved in over .3 s (from T_b+SPREAD), so that no part is
    on the front layer before the colour reaches it. Returns [(lim,c),...] (None before the spread): the picture is the sum of c times the
    picture whose front layer holds the parts nearer the shaft than lim metres (the c sum to 1)"""
    t0,t1=x.tNearly-.3,x.tFollows+.45
    if t<=t0:return None
    R=lambda u:ease(seg(u,t0,t1))*7.2
    lim=lambda b:R(t0+(b+1)*SPREAD) if b>=0 else 0.
    w=lambda b:smooth(t,t0+(b+1)*SPREAD,t0+(b+1)*SPREAD+.3) if b>=0 else 1.
    a=math.floor((t-t0)/SPREAD)-1                   # the newest band whose dissolve has begun; the one before it is half done, older ones are in
    return [(lim(a-2),1-w(a-1)),(lim(a-1),w(a-1)-w(a)),(lim(a),w(a))]
def mix(ims):
    """the sum of weighted pictures [(img,c),...]"""
    if len(ims)==1:return ims[0][0]
    o=np.zeros(ims[0][0].shape,np.float32)
    for im,c in ims:o+=im.astype(np.float32)*c
    return (o+.5).clip(0,255).astype(np.uint8)
# ---------------------------------------------------------------- the pictures
def machine(x,t,cam,pencil=False,drop='',lim=None,cr=None):
    """the whole machine, drawn, turning, measured (N14a, N14b). pencil: leave out the colour of the shaft and of what follows it.
    For the dissolves in drawn(): drop leaves out a focus ('s' the shaft's, 'm' the measured parts'); lim: the spreading colour's front layer holds
    the parts and cords nearer the shaft than lim metres, those the colour has not reached yet at k 0; cr: the measured cords' thickness (else 1+km)"""
    st=x.st;st.state(mt(x,t),st='ABCDEF');st.chide(r'^G\.')
    rd=None
    kd=seg(t,x.tIn+.05,x.tDraw+.75)                                        # the drawing goes down on the paper
    if kd<1:rd=sweep(st,cam,ease(kd)*1.05,max(0,ease(kd)*1.15-.15))
    ks=smooth(t,x.tShaft-.25,x.tShaft+.35)*(drop!='s')                     # one shaft
    kf=seg(t,x.tNearly-.3,x.tFollows+.45)                                   # ... and nearly every other part follows
    kp=smooth(t,x.tArith-.2,x.tArith+.6)                                    # back to pencil: the arithmetic is set aside
    km=smooth(t,x.tMeas-.1,x.tDrawn+.25)*(drop!='m')                       # the drawn parts that were measured
    if kf>0 and not pencil:
        r=ease(kf)*7.2;k=np.clip((r-x.dS)/1.1,0,1)*(1-kp);kc=np.clip((r-x.dSc)/1.1,0,1)*(1-kp)
        if lim is None:focusv(st,np.ones(len(k),bool),k);cfocusv(st,kc)
        else:m=x.dS<lim;focusv(st,m,k[m],zero=True);cfocusv(st,kc,x.dSc<lim)
    if ks>0 and not pencil:
        st.focus(r'^F\.S1$',ks*(1-kp));st.tint(r'^F\.S1$',TV,.85*ks*(1-kp))
    if km>0:
        st.focus(MEAS,km);st.tint(MEAS,TV,.62*km);mc=st.cfocus(MEASC,km,tint=TV,ta=.85,r=1+1.0*km if cr is None else cr);st.C['ink'][mc]*=1-.45*km
    k={} if rd is None else dict(revdir=rd)
    return st.render(cam,shadow=2048,sc=tuple(cam.at),sr=8.,lineW=.85,aoR=.04,**k)
def drawn(x,t,cam):
    """the machine as machine() draws it, with each change that would land on one frame dissolved over .3 s instead, by blending in the same state
    and camera rendered without it (focus() puts a part on the front layer at any k>0, so a part leaves the pencil on the first frame of its ramp)"""
    # the colour spreading from the shaft (7.63-9.43): it would bring hundreds of parts a frame onto the front layer as it reaches them (the key bed,
    # the weight and some 380 others on the step to 8.33). The front layer takes the parts in by bands instead (see spread), each dissolved in from
    # pencil over .3 s once the front has crossed it, at the colour the front has brought it to by then
    S=spread(x,t)
    if S is not None:
        r=ease(seg(t,x.tNearly-.3,x.tFollows+.45))*7.2;lo=S[0][0]
        if (x.MACH&(x.dS>=lo)&(x.dS<r)).any() or (x.CORD&(x.dSc>=lo)&(x.dSc<r)).any():     # parts the front has reached and that are not all in yet
            n=lambda l:(int((x.MACH&(x.dS<l)).sum()),int((x.CORD&(x.dSc<l)).sum()))           # pictures whose front layers hold the same parts are one
            P={}
            for l,c in S:
                if c>0:q=n(l);P[q]=(P[q][0],P[q][1]+c) if q in P else (l,c)
            return mix([(machine(x,t,cam,lim=l),c) for l,c in P.values()])
    # the measured cords thicken to twice as the measured parts come in (13.40-14.23): thinner than a pixel at this size, a growing radius would
    # widen them by whole sub-pixels, a wall's cords on one frame (13.67, 13.75, 13.83); a dissolve from the thin cords to the thick instead
    km=smooth(t,x.tMeas-.1,x.tDrawn+.25)
    img=blendimg(machine(x,t,cam,cr=1.),machine(x,t,cam,cr=2.),km) if 0<km<1 else machine(x,t,cam)
    # the shaft from pencil as it is named (6.37-6.67); the measured parts from pencil as 'measured' is said (13.40-13.70)
    for d,t0 in (('s',x.tShaft-.25),('m',x.tMeas-.1)):
        if t0<t<t0+.3:img=blendimg(machine(x,t,cam,drop=d),img,smooth(t,t0,t0+.3))
    return img
def gallery(x,t,cam,have):
    """the machine in its gallery with the tea, everything in colour. have: which of brass, string, gallery, tea are still there"""
    st=x.st;st.state(MT1,st='ABCDEFG');st.A['layer']=0;st.C['layer']=0;st.on&=~x.HIDE
    hb,hs,hg,ht=have
    if not hb:st.on&=~(x.MACH|x.LINK)
    if not hs:st.con&=st.csel(r'^G\.coil')
    if not hg:st.on&=~x.ROOM
    if not ht:st.on&=~x.TEA;st.chide(r'^G\.coil')
    if not st.on.any() and not st.con.any():return st.paperimg.copy()
    sc_=~st.csel(r'^G\.');st.C['r'][sc_]*=1.8
    for i in np.flatnonzero(sc_):st.C[i]['tint']=STRING;st.C[i]['tintA']=.8
    return st.render(cam,shadow=3072,sc=tuple(cam.at),sr=2.3*cam.size+.4,lineW=lerp(.72,1.15,seg(math.log(cam.size),math.log(4.4),math.log(.5))),aoR=.03+.01*cam.size,wash=1.2)
def camera(x,t):
    if t<x.push0:return cams(t,x.cam)
    k=ease3(seg(t,x.push0,x.push1));c=x.CG;s=math.exp(lerp(math.log(c.size),math.log(x.CT.size),k));o=x.o0*(1-k)
    at=x.TEAP-c.R[0]*o[0]*s/540+c.R[1]*o[1]*s/540;return Cam(at+DG*12,at,size=s)
def frame(x,t):
    st=x.st;cam=camera(x,t)
    if t<x.tIn:img=st.paperimg.copy();st.cam=cam
    elif t<x.rot0:
        img=drawn(x,t,cam)
        # back to pencil after 'arithmetic': the parts are focused at k*(1-kp), and focus puts a part on the front layer at any k>0, so all of them
        # would leave it together on one frame as kp reaches 1 (12.82). Over the fade's last .3 s the picture is blended into one drawn wholly in
        # pencil (same machine time, same camera)
        if x.tArith+.3<t<x.tArith+.6:img=blendimg(img,machine(x,t,cam,pencil=True),smooth(t,x.tArith+.3,x.tArith+.6))
    else:
        if t<x.tC:
            kq=smooth(t,x.rot0,x.rot0+.8)                                   # the colour comes back as the camera turns
            kr=smooth(t,x.rot0+.7,x.rot1+.2)                                # ... and the gallery comes in round the machine
            if kr<=0:img=gallery(x,t,cam,(1,1,0,0))
            elif kr>=1:img=gallery(x,t,cam,(1,1,1,1))
            else:img=blendimg(gallery(x,t,cam,(1,1,0,0)),gallery(x,t,cam,(1,1,1,1)),kr)
            if kq<1:img=blendimg(machine(x,t,cam),img,kq)
        else:
            v=[1-seg(t,a_,b_) for a_,b_ in x.gone];act=[i for i,q in enumerate(v) if 0<q<1]
            have=[q>=1 for q in v]
            if act:
                i=act[0];h1=list(have);h1[i]=True;img=blendimg(gallery(x,t,cam,have),gallery(x,t,cam,h1),ease(v[i]))
            else:img=gallery(x,t,cam,have)
    st.cam=cam
    o=x.ink(img)
    lettering(x,o,t)
    return x.img(o)
def tick(o,x,y,h,c=GREEN,w=2.4,a=1.,k=1.):
    """a tick whose foot is at x,y, h high"""
    if k>0 and a>0:o.line([(x-h*.42,y-h*.42),(x-h*.08,y),(x+h*.55,y-h*.98)],c,w,a,k)
def arc3(st,c,r,a0,a1,n=40):
    """screen points of an arc round the shaft's axis (along x) at world point c"""
    return [st.xy((c[0],c[1]+r*math.cos(f),c[2]+r*math.sin(f))) for f in np.linspace(a0,a1,n)]
SAC=(2.75,.70,.55)            # a bare stretch of the programme shaft (F.S1 runs along x at y .70, z .55, from x -3.92 to 5.42), where its turning is drawn
SLX=3.85                      # ... and where its name's leader touches it
SEND=5.42                     # the shaft's right-hand end
def enddetail(o,st,mtv,a,k,kt):
    """the programme shaft seen end on, drawn out on the paper on its own axis carried on past its right-hand end (as seen from the camera's side,
    so that it turns the same way as in the big view), with its angle at machine time mtv: core.js Machine.state, s1 = 2 pi x machine time / 24,
    one turn a word. A dashed line where the turn begins (straight up, as on the machine's dial), a pointer fixed to the shaft, and the angle
    between them. k draws it on, kt letters its name"""
    if a<=0 or k<=0:return
    E=st.xy((SEND,.70,.55));u=E-st.xy((SEND-1,.70,.55));u/=np.linalg.norm(u);R=82;D=E+u*400
    s=(mtv/24.%1.)*2*math.pi;kk=ease(k)
    def P(f,r):return D+r*np.array((math.sin(f),-math.cos(f)))
    kc=min(1,kk*1.6)                                                                              # the shaft's centre line, carried on
    o.line([E+u*8,D-u*(R+16)],(250,243,228),5.,a*.6,kc);o.line([E+u*8,D-u*(R+16)],INK,1.3,a*.9,kc,dash=(30,7,5,7));o.dot(E,4,INK,a*min(1,kk*4))
    ka=a*min(1,max(0,kk*2-.4))
    if ka>0:
        c=o.c;c.drawCircle(float(D[0]),float(D[1]),R+5,o.fill((246,238,222),.75*ka))
        c.drawCircle(float(D[0]),float(D[1]),R,o.fill((206,214,222),.45*ka,mul=True));c.drawCircle(float(D[0]),float(D[1]),R,o.pen(INK,1.7,ka))
        c.drawCircle(float(D[0]),float(D[1]),R-6,o.pen(INK,.8,.5*ka))
        o.line([D,P(0,R+30)],INK,1.4,ka,dash=(8,6))                                                  # where the turn begins
        if s>.04:o.line([P(f,R*.52) for f in np.linspace(0,s,max(6,int(72*s/6.283)))],VERM,2.6,ka,curve=True)   # the angle
        o.line([D,P(s,R+22)],VERM,4.2,ka);o.dot(D,6,VERM,ka);o.dot(D,2.2,(246,238,222),ka)          # the pointer, fixed to the shaft
    if kt>0:o.text(D[0],D[1]+R+56,'angle',34,'i',INK,a,'c',k=kt,halo=6)
def lettering(x,o,t):
    st=x.st
    # ---- card 1, and the pen that letters it
    tip,lift,ks,w3=penpath(o,x,CARD1,t,x.c1,False)
    a1=smooth(t,.05,.40)*(1-smooth(t,x.tDraw-.6,x.tDraw+.1))
    card(o,CARD1,a1,ks)
    if x.c1<t<w3+1.0:pen(o,tip,lift,1.)
    # ---- "One shaft": its name, on a leader, until the colour reaches it
    kl=fade(t,x.tShaft-.1,x.tPart+.45,.3,.5)
    if kl>0 and t<x.rot0:
        p=st.xy((SLX,.70,.55));o.leader(p,p+np.array((150,128)),'programme shaft',32,'i',INK,k=seg(t,x.tShaft-.05,x.tShaft+.6),a=kl,side='r')
    # ---- the shaft turns: an arrow round it
    kr=fade(t,x.tTurns-.15,x.tPart+.45,.3,.5)
    if kr>0 and t<x.rot0:
        P=arc3(st,SAC,.46,math.radians(-60),math.radians(205))
        n=max(2,int(len(P)*ease(seg(t,x.tTurns-.15,x.tTurns+.45))));o.line(P[:n],VERM,3.4,kr,curve=True)
        if n>=len(P)-1:
            e=np.array(P[-1]);d=e-np.array(P[-3]);d/=np.linalg.norm(d)+1e-9;m=np.array((-d[1],d[0]))
            o.poly([e+d*14,e-d*6+m*8,e-d*6-m*8],VERM,kr)
    # ---- "from the shaft's angle": the shaft end on, its pointer turning with it, until the machine has stopped
    kg=fade(t,x.tFrom-.1,x.tWe+.35,.3,.5)
    if kg>0 and t<x.rot0:enddetail(o,st,mt(x,t),kg,seg(t,x.tFrom-.1,x.tShafts+.3),seg(t,x.tAngle-.05,x.tAngle+.45))
    # ---- the check: two columns that agree, then the tally of all of them
    ka=fade(t,x.tArith-.15,x.rot0+.45,.4,.5)
    if ka>0:
        X1,X2,XT,YH,Y0,DY=112,372,690,150,214,40
        o.text(X1,YH,'by arithmetic',28,'i',INK,ka,k=seg(t,x.tArith,x.tArith+.7),halo=5)
        o.text(X2,YH,'measured from the drawing',28,'i',INK,ka,k=seg(t,x.tMeas,x.tMeas+.9),halo=5)
        o.line([(X1-6,YH+17),(XT+16,YH+17)],PENCIL,1.1,ka,seg(t,x.tArith+.2,x.tMeas+.7))
        film=x.runs[0][2]
        for i,w in enumerate(film):
            y=Y0+i*DY;hot=w=='HOT';c=VERM if hot else INK
            o.text(X1,y,w,28,'t',c,ka,k=seg(t,x.tArith+.35+.06*i,x.tArith+.6+.06*i),halo=4)
            o.text(X2,y,w,28,'t',c,ka,k=seg(t,x.tSame-.5+.09*i,x.tSame-.25+.09*i),halo=4)
            tick(o,XT,y,22,GREEN,2.4,ka,seg(t,x.tSame-.3+.09*i,x.tSame-.05+.09*i))
        # the other twelve runs, a tick a word
        G_=[len(r[2]) for r in x.runs[1:]];T0,T1=x.t69-.15,x.t69b-.15;tot=sum(G_);nk=tot*seg(t,T0,T1)**1.6
        px,py=X1+6,Y0+8*DY+24;j=0
        for g in G_:
            if px+g*19>XT+16:px=X1+6;py+=32
            for q in range(g):
                tick(o,px,py,15,GREEN,1.8,ka,min(1,max(0,(nk-j)*1.5)));px+=19;j+=1
            px+=12
        o.text(X1,py+92,f'{x.neq} / {x.ncmp}',76,'h',VERM,ka,'l',k=seg(t,x.t69b-.1,x.t69b+.6),halo=6)
        o.text(X1+3,py+136,x.wlab,26,'i',INK,ka,'l',k=seg(t,x.eA-.35,x.eA+.75),halo=5)
    # ---- what was left out
    kb=fade(t,x.tFric-.1,x.rot0+.45,.3,.5)
    if kb>0:
        XB,YB=1540,872
        for i,(w,tw) in enumerate((('friction',x.tFric),('dust',x.tDust),('cost',x.tCost))):
            y=YB+i*52;o.text(XB,y,w,34,'i',INK,kb,k=seg(t,tw-.05,tw+.40),halo=5)
            W=o.width(w,34,'i');o.line([(XB-7,y-10),(XB+W+9,y-14)],INK,2.1,kb,seg(t,tw+.42,tw+.70))
    # ---- card 2: lettered while the gallery comes in; it goes once answered, and the pen stays on the paper until "And me"
    if t>x.c2:
        tip,lift,ks,w3=penpath(o,x,CARD2,t,x.c2,True)
        card(o,CARD2,smooth(t,x.c2,x.c2+.35)*(1-smooth(t,x.tYes+.05,x.tYes+.55)),ks)
        up=smooth(t,x.tAnd+.06,x.tMe+.55);tip=np.array(tip)+np.array((20,12))*up
        pen(o,tip,lift+88*up,1-smooth(t,x.tMe+.30,x.tMe+1.05))
