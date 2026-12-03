# The integrators (N8a N8b). Each word's four value numbers, multiplied by its attention weight, are added into the attention result: HOT's read
# on the four integrators. Then how: the weight sets the score wheel's distance from the centre of the turning disc D0 (two reads of TEA, weight
# .11 and .22: twice as far, twice the turn); that turn drives the four discs, whose wheels the value numbers set (HOT's read again).
# Then the attention weight of every tablet on the carousel in the turn that chose HOT.
from kit import *
import skia
CUE=dict(pre=1.0,lines=[('N8a',0),('N8b',.7)],post=1.3)
C=24*11                                    # the turn that chooses HOT
ST='ABCE'
BANK=r'^B\.(disc|w|wc|sp|push|pc|g20|g40|hs|hc|pin|brk|bus)\.[0-3]$'     # the four integrators, their dials and steel rods
PATH=r'^B\.(ss|sb|lbs|lay)$|^B\.(lb|db|dsh)\.[0-3]$'                     # the score wheel's shaft, down and along to the four discs
HEAD=r'^B\.(d0|sw|car)$'                                                  # D0, the score wheel and its carriage
XD,ZD,YF,YS=-3.365,2.17,-.100,-.15      # D0: axis x, height of its centre, its working face; the score wheel's axis (B_geo.js G.xD G.zD G.ySc; face yMG+.10002 in front of the arbor)
XB,YB,ZB=(-3.94,-3.71,-3.48,-3.25),(-.395,-.345,-.295,-.245),.60         # the four discs: centres x, working faces y, height of the centres (G.Xb, G.ys+G.rw, G.zd)
HW=(.56,.8783)                             # D0 turns in this part of every read (core.js: hold window)
RW,RT=.1*(2*math.pi*7/44)/2,.0032          # the score wheel's steel tyre: radius (it touches D0's face, YS+RW=YF) and half its thickness (B_head.py score(), B_geo.js G.rs)
def look(phi,el):
    """direction the camera looks along: heading phi (degrees, 0 = toward +y, positive = from the right), elevation el (degrees down)"""
    p=math.radians(phi);e=math.radians(el);return np.array([-math.sin(p)*math.cos(e),math.cos(p)*math.cos(e),-math.sin(e)])
def cam(at,phi,el,size,**k):
    at=np.array(at,float);return Cam(at-12*look(phi,el),at,size=size,**k)
def setup(x):
    st=x.st;st.state(C+9.44,st=ST);a=x.at
    P=srv().ask(cmd='plan')['plans'][11];x.P=P;x.R=P['reads']
    # word times
    x.tVn=a('N8a','value');x.tN=a('N8a','numbers');x.tWt=a('N8a','weight');x.tAd=a('N8a','added')
    x.tAt=a('N8a','attention');x.tRs=a('N8a','result')
    x.tRe=x.end('N8a','result')                                  # 'result.' has been said
    x.tCe=a('N8a','centre')
    x.tTw=a('N8a','twice');x.tFa=a('N8a','far');x.tGi=a('N8a','gives');x.tTn=a('N8a','turn')
    x.tFo=a('N8a','four',2);x.tDs=a('N8a','discs')
    x.tVa2=a('N8a','value',2);x.tNu2=a('N8a','numbers',2);x.tSt=a('N8a','set');x.tWs=a('N8a',"wheels'");x.tDt=a('N8a','distances')
    x.tE=x.end('N8a')
    x.tb=a('N8b');x.tH2=a('N8b','hot',2);x.tHa=a('N8b','had');x.tLa=a('N8b','largest');x.tAw=a('N8b','attention')
    # cameras
    x.Bp=((-3.58,-.3,.47),-9,18,.38);x.B=cam(*x.Bp)          # the four integrators
    x.Ap=((-3.385,-.13,2.188),-28,26,.075);x.A=cam(*x.Ap)     # D0 and the score wheel, close
    x.K=cam((-5.30,.12,1.30),-25,42,.70)                       # the carousel
    x.fly=(x.tRe+.03,x.tRe+2.03)          # up the shaft from the integrators to D0, once 'result.' has been said (6.81-8.81)
    x.pb=(x.tTn+.45,x.tFo+.6)             # back from the score wheel and down its shaft to the integrators (12.55-14.66: 2.11 s, at most 6% a frame)
    x.sw=(x.tE-.4,x.tb+.45)               # across to the carousel
    # the score wheel's shaft stands in front of D0. focus() brings a part forward at any k>0, so the shaft would vanish on one frame as the
    # camera lands (8.81) and appear on one frame as it leaves (12.55): instead it dissolves out and in (see frame); 1 = going, 0 = coming
    x.SH=((x.fly[1]-.5,x.fly[1],1),(x.pb[0],x.pb[0]+.4,0))
    # ... and on the still first shot the shaft and the path down to the discs come forward as the weight is named (kP from 3.72): focus()
    # would put them on the front layer on one frame (3.75), so over the first .3 s of the ramp, done by 'weight', they dissolve in the same way
    x.SH+=((x.tWt-.3,x.tWt,0),)
    # the two long moves never zoom out on the way in (or in on the way out): the size only shrinks going up and only grows coming down.
    # Up, the camera travels the shaft while the view is still wide and zooms in on D0 as it slows; down, the reverse (see flycam)
    x.up=(bease(2,3.5),bease(3.5,2));x.down=(bease(3.5,2),bease(2,3.5))     # (travel and turn, zoom)
    # machine time (tick of cycle 11) at scene time; 'e' eased, 'j' hold, then jump to the next key under a dissolve,
    # 'w' the score wheel moves (see wheelmove)
    x.dA=(lerp(*x.fly,.33),lerp(*x.fly,.45))  # read 9 -> read 8, on the way up, while neither the integrators nor D0 is in view
    x.dB=(x.tCe+.33,x.tCe+.73)            # read 8 -> read 15 on D0, the wheel at the centre in both
    x.dC=(lerp(*x.pb,.55),lerp(*x.pb,.67))  # read 15 -> read 9, on the way down, with neither D0 nor the integrators in view
    x.DIS=((x.dA,(9.88,8.44)),(x.dB,(8.99,15.44)),(x.dC,(15.88,9.555)))
    f1=x.fly[1]                           # on D0: the wheel moves out as the camera lands, then D0 turns, ending on 'centre'
    x.K_=[(0,9.44,'e'),(x.tVn-.25,9.44,'e'),(x.tN+.35,9.555,'e'),(x.tAd-.15,9.56,'e'),(x.tRs+.05,9.88,'e'),(x.dA[0],9.88,'j'),
          (x.dA[1],8.44,'e'),(f1,8.44,'w'),(f1+.35,8.555,'e'),(f1+.39,8.56,'e'),(x.tCe-.02,8.88,'e'),(x.tCe+.03,8.88,'w'),(x.dB[0]-.02,8.99,'e'),(x.dB[0],8.99,'j'),
          (x.dB[1],15.44,'e'),(x.tTw+.05,15.44,'w'),(x.tFa+.3,15.555,'e'),(x.tGi,15.56,'e'),(x.tTn+.25,15.88,'e'),(x.dC[0],15.88,'j'),
          (x.dC[1],9.555,'e'),(x.tFo+.35,9.56,'e'),(x.tDs+.95,9.88,'e'),(x.dur+1,9.88,'e')]      # the discs turn from 'discs' as the camera settles; held there to the end: the carousel as HOT is read
    x.WM={(u,v):wheelmove(u,v) for (a_,u,m),(b_,v,_) in zip(x.K_,x.K_[1:]) if m=='w'}
def wheelmove(u,v,dt=.0002):
    """the score wheel's move between ticks u and v of the HOT turn, as a map from how far the move has gone (0..1) to machine time.
    The wheel follows the attention weight as the feelers come down on a tablet's key (or lift off it), and for about .01 of a tick,
    as they pass the query's level, the weight runs up to twice its value and back (core.js: a=e^-2.5D, D measured by feelers still
    on their way). Machine time steps over that moment, and runs slow where the wheel moves fast, so that the wheel moves once,
    smoothly, to its new distance"""
    T=np.arange(u,v+dt/2,dt)
    H=np.array([srv().ask(c=C//24,t=round(float(tk),6),only=['B'])['nodes']['B.sw'][2] for tk in T])
    g=(H-H[0])/(H[-1]-H[0])                                               # 0 at the start height, 1 at the end height; beyond them in the spike
    i1=int(np.argmax(g>=1));i0=int(np.flatnonzero(g[:i1]<=0)[-1])         # the wheel's move runs from the last moment at the start height to the first at the end height
    G=np.maximum.accumulate(np.clip(g[i0:i1+1],0,1));Tm=T[i0:i1+1].copy()
    Tm[0]+=dt*(0-g[i0])/(g[i0+1]-g[i0]);Tm[-1]=T[i1-1]+dt*(1-g[i1-1])/(g[i1]-g[i1-1]);G[0],G[-1]=0.,1.   # where it crosses those heights
    return Tm,G
def tick(x,t):
    K=x.K_
    if t<=K[0][0]:return K[0][1]
    for (a,u,m),(b,v,_) in zip(K,K[1:]):
        if t<b:
            if m=='j':return u
            k=ease3((t-a)/(b-a))
            if m=='w':
                T,G=x.WM[(u,v)];return float(np.interp(k,G,T))
            return u+(v-u)*k
    return K[-1][1]
def bease(a,b):
    """an easing 0..1 -> 0..1 that starts and ends at rest: the regularised incomplete beta function I_s(a,b). With a<b it does most of
    its moving early, with a>b late"""
    g=np.linspace(0,1,2001);d=g**(a-1)*(1-g)**(b-1);c=np.concatenate([[0.],np.cumsum(d[1:]+d[:-1])]);c/=c[-1]
    return lambda s:float(np.interp(s,g,c))
def flycam(s,A,B,ez):
    """a camera on its way from A to B (at, heading, elevation, size), s 0..1: its point of aim travels in a straight line and it turns
    with the first easing of ez, and its size changes (as a ratio) with the second. Up the shaft (x.up) it travels while the view is
    still wide and zooms in as it slows down: no more than 7% a frame in 2 s, against 19% before"""
    P,W=ez[0](s),ez[1](s);a0,a1=np.array(A[0]),np.array(B[0])
    return cam(a0+(a1-a0)*P,lerp(A[1],B[1],P),lerp(A[2],B[2],P),math.exp(lerp(math.log(A[3]),math.log(B[3]),W)))
def camat(x,t):
    f0,f1=x.fly;p0,p1=x.pb
    if f0<t<f1:return flycam(seg(t,f0,f1),x.Bp,x.Ap,x.up)
    if p0<t<p1:return flycam(seg(t,p0,p1),x.Ap,x.Bp,x.down)
    return cams(t,[(0,x.B),(f0,x.B),(f1,x.A),(p0,x.A),(p1,x.B),(x.sw[0],x.B),(x.sw[1],x.K)])
def picture(x,t,tk,cm,shaft=True,drop=''):
    """the machine at tick tk of the HOT turn, coloured for scene time t, seen through cm (shaft False: the score wheel's shaft and the
    path down to the discs left in pencil, for the dissolves x.SH; drop 'B': the four integrators left in pencil, for frame's dissolve at f0+.4;
    drop 'K': the carousel's tablets left in pencil, for frame's dissolve as they come in)"""
    st=x.st;st.state(C+tk,st=ST)
    st.on&=~st.sel(r'^E\.(?!tab)')
    f0,f1=x.fly;p0,p1=x.pb;s0=x.sw[0]
    out=1-smooth(t,s0,s0+.8)                                                          # station B goes back to pencil on the way to the carousel
    kB=max(1-smooth(t,f0,f0+.4),smooth(t,x.dC[1]-.1,p1)*out)*(drop!='B')             # the four integrators: pencil before they leave the frame
    kH=smooth(t,x.dA[1]-.05,x.dA[1]+.55)*(1-smooth(t,lerp(p0,p1,.45),lerp(p0,p1,.6)))   # D0, the score wheel, its carriage: in colour once the dissolve is over
    kP=max(smooth(t,x.tWt-.3,x.tWt+.2)*(1-smooth(t,f1-.5,f1)),smooth(t,p0,p0+.6)*out)*shaft   # the score wheel's shaft, down to the discs
    kK=smooth(t,x.sw[1]-.25,x.sw[1]+.5)*(drop!='K')                                  # the tablets on the carousel, once it has swung clear of the heading
    for q,k in sorted(((BANK,kB),(HEAD,kH),(PATH,kP),(r'^E\.tab\.',kK)),key=lambda e:e[1]):
        if k>0:st.focus(q,k)                                                          # rising order: a part named twice keeps the larger
    # vermilion: the shaft as the weight is named; the whole way down to the discs as that turn drives them; the wheels as their distances are named; the question's HOT
    k1=smooth(t,x.tWt-.2,x.tWt+.3)*(1-smooth(t,f1-.6,f1-.1))*shaft
    if k1>0:st.tint(r'^B\.ss$',TV,.6*k1)
    k4=smooth(t,p0+.1,p0+.7)*(1-smooth(t,x.tVa2-.3,x.tVa2+.3))*shaft
    if k4>0:st.tint(PATH,TV,.6*k4)
    kw=smooth(t,x.tWs-.25,x.tWs+.25)*out
    if kw>0:st.tint(r'^B\.w\.[0-3]$',TV,.4*kw)
    kh=smooth(t,x.tH2-.2,x.tH2+.4)
    if kh>0:st.tint(r'^E\.tab\.17\.0$',TV,.38*kh)
    return st.render(cm,shadow=2048,sc=tuple(cm.at),sr=2.2*cm.size+.2,lineW=1.1,aoR=.02)
def frame(x,t):
    st=x.st;tk=tick(x,t);cm=camat(x,t)
    img=picture(x,t,tk,cm)
    # the four integrators go back to pencil as the camera starts up the shaft (kB ends at f0+.4, 7.21). focus() keeps them on the front
    # layer to the last frame, where they hide the lay shaft and its gears behind them (in colour, PATH); dropped to pencil on one frame
    # (7.25) they would uncover it at once. Over the last .3 s the picture is dissolved into the one rendered without their focus
    # (same machine state, same camera), so that the lay shaft comes through in .3 s
    f0=x.fly[0]
    if f0+.1<t<f0+.4:img=blendimg(img,picture(x,t,tk,cm,drop='B'),smooth(t,f0+.1,f0+.4))
    for (d0,d1),(m0,m1) in x.DIS:
        if d0<t<d1:
            k=smooth(t,d0,d1);img=blendimg(img,picture(x,t,m1,cm),k)
            if k<.5:st.state(C+tk,st=ST)                 # the lettering follows the picture that shows more
    for a0,a1,going in x.SH:                             # the shaft in front of D0 dissolves out (landing) and in (leaving)
        if a0<t<a1:
            k=smooth(t,a0,a1);img=blendimg(img,picture(x,t,tk,cm,False),k if going else 1-k)
    # the carousel's tablets come into focus (kK, from x.sw[1]-.25) while the camera is still settling on the carousel; focus() would put
    # them on the front layer on one frame (18.75), so over the first .3 s of their ramp the picture dissolves in from the one without them
    a=x.sw[1]-.25
    if a<t<a+.3:img=blendimg(picture(x,t,tk,cm,drop='K'),img,smooth(t,a,a+.3))
    st.cam=cm
    o=x.ink(img)
    plate(o,t-.2,'Fig. 9','The integrators','value')
    lab_bank(x,o,t);lab_head(x,o,t,tk);lab_carousel(x,o,t)
    o.block(9,14,'Integrators')
    return x.img(o)
# -------------------------------------------------------------------- lettering
def fnum(v,plus=False):
    """a value as the plates letter it: .62, −.03, 1"""
    q=('%.2f'%abs(v)).replace('0.','.') if abs(v)<.995 else '%d'%round(abs(v))
    return ('−' if v<-.005 else '+' if plus and v>.005 else '')+q
def hold(tk,k):
    """how far D0 has turned (0..1) in read k at tick tk"""
    return max(0.,min(1.,(tk-k-HW[0])/(HW[1]-HW[0])))
def tags(o,L,X,side,a,r=5.):
    """one paper tag behind a stack of lines of lettering set beside screen x X as vdim sets them (L: (baseline, size, string), top to bottom),
    as s06's tagnum backs a number, so that D0's bars pass behind the figures as D0 turns. Each line's band runs .80 of its size above its
    baseline and .32 below (the italic's descenders), 8 clear at either end; neighbouring bands meet halfway, the narrower reaching r past
    the meeting under the wider, so that the tag is one piece of paper, stepped where the lines' widths differ, with no seam or gap"""
    if a<=0 or not L:return
    B=[]
    for y,sz,s in L:
        w=o.width(s,sz,'i');x0=X+side*16-(w if side<0 else 0);B.append([x0-8,x0+w+8,y-sz*.80,y+sz*.32])
    for u,v in zip(B,B[1:]):
        m=(u[3]+v[2])/2;u[3]=v[2]=m
        if u[1]-u[0]<v[1]-v[0]:u[3]=m+r
        else:v[2]=m-r
    P=None
    for x0,x1,y0,y1 in B:
        q=skia.Path();q.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0,y0,x1,y1),r,r))
        P=q if P is None else skia.Op(P,q,skia.PathOp.kUnion_PathOp)
    o.c.drawPath(P,o.fill((246,238,222),.92*a))
def vdim(o,X,y0,y1,e0,e1,label,c=INK,a=1.,k=1.,size=26,side=-1,w=1.5,sub=None,dy=0.,top=None,tag=False):
    """a vertical dimension at screen x X between heights y0 and y1, extension lines from x e0 (at y0) and e1 (at y1), or none where e0/e1 is None;
    label beside it (dy lower), a second line under it, and a line above it (top: the word the figure belongs to); tag: the lettering on paper"""
    if k<=0 or a<=0:return
    kk=ease(k);g=12*side
    if e0 is not None:o.line([(e0,y0),(X+g,y0)],c,w*.8,a,kk)
    if e1 is not None:o.line([(e1,y1),(X+g,y1)],c,w*.8,a,kk)
    L=abs(y1-y0)
    if L>3:
        sg=1 if y1>y0 else -1
        if L>34:
            o.line([(X,y0),(X,y1)],c,w,a,kk)
            for e,v in((y0,sg),(y1,-sg)):o.poly([(X,e),(X-3.6,e+v*13),(X+3.6,e+v*13)],c,a*kk)
        else:                                   # too short for arrows inside: arrows outside, pointing in
            o.line([(X,y0-sg*24),(X,y1+sg*24)],c,w,a,kk)
            for e,v in((y0,-sg),(y1,sg)):o.poly([(X,e),(X-3.6,e+v*13),(X+3.6,e+v*13)],c,a*kk)
    ly=(y0+y1)/2+dy;al='l' if side>0 else 'r';kt=max(0,(k-.3)/.7)
    if tag and kt>0:tags(o,([(ly+size*.33-size*1.05,size*.85,top)] if top else [])+[(ly+size*.33,size,label)]+([(ly+size*.33+size*1.05,size*.85,sub)] if sub else []),X,side,a*min(1,2*kt))
    o.text(X+side*16,ly+size*.33,label,size,'i',c,a,al,kt,halo=6)
    if sub:o.text(X+side*16,ly+size*.33+size*1.05,sub,size*.85,'i',c,a,al,kt,halo=6)
    if top:o.text(X+side*16,ly+size*.33-size*1.05,top,size*.85,'i',c,a,al,kt,halo=6)
def warc(st,c,r,a0,a1,plane='xy',n=28):
    """screen points of an arc round world point c: in the horizontal plane (xy) or in the plane of a disc's face (xz); angles in radians"""
    o=[]
    for i in range(n+1):
        q=a0+(a1-a0)*i/n
        p=(c[0]+r*math.cos(q),c[1]+r*math.sin(q),c[2]) if plane=='xy' else (c[0]+r*math.cos(q),c[1],c[2]+r*math.sin(q))
        o.append(tuple(st.xy(p)))
    return o
def arrowarc(o,P,c,w,a,head=13):
    """an arc with an arrowhead at its end"""
    if len(P)<2 or a<=0:return
    L=sum(math.hypot(P[i+1][0]-P[i][0],P[i+1][1]-P[i][1]) for i in range(len(P)-1))
    if L<4:return
    o.line(P,c,w,a,curve=True);e=np.array(P[-1]);j=len(P)-2
    while j>0 and np.hypot(*(e-np.array(P[j])))<head:j-=1
    u=e-np.array(P[j]);u/=max(1e-6,np.hypot(*u));nn=np.array([-u[1],u[0]]);h=min(head,L*.7)
    o.poly([e+u*2,e-u*h+nn*h*.42,e-u*h*.7,e-u*h-nn*h*.42],c,a)
def lab_bank(x,o,t):
    """on the four integrators. First sentence: HOT's value numbers by its wheels, its attention weight on the score wheel's shaft, the attention
    result on the dials as the discs turn. Last: the value numbers again, and each wheel's distance from the centre of its disc"""
    st=x.st;f0=x.fly[0];s0=x.sw[0]
    v=x.R[8]['v'];a9=x.R[8]['a']                                     # HOT, read 9
    out1=1-smooth(t,f0+.05,f0+.3);out4=1-smooth(t,s0,s0+.35)        # the first sentence's lettering lifts off as the camera starts up the shaft
    cs=smooth(t,x.tAd-.3,x.tAd+.1)                                    # on 'added' the vermilion passes from the value numbers and the weight to the sums
    kV=max(smooth(t,x.tVn-.1,x.tN+.4)*out1,smooth(t,x.tVa2-.1,x.tNu2+.2)*out4)
    if kV>0:
        # vermilion again for the last sentence only: switched once the first sentence's figures have lifted off (out1 is 0 from f0+.3);
        # switched at f0 they would turn from ink to vermilion on one frame (6.83) as the camera starts up
        cv=VERM if t>f0+.3 else tuple(int(lerp(u,w,cs)) for u,w in zip(VERM,INK))
        for i in range(4):
            p=st.pos('B.w.%d'%i);q=st.xy((p[0]+.05,p[1],p[2]))
            o.text(q[0],q[1]+13,fnum(v[i],True),38,'b',cv,kV,'l',halo=7)
        p=st.pos('B.w.0');q=st.xy((p[0]-.05,p[1],p[2]));up=40*smooth(t,f0,x.tVa2)
        o.text(q[0],q[1]+11-up,"*HOT*'s value numbers",32,'t',INK,kV,'r',halo=7)
    kW=smooth(t,x.tWt-.15,x.tWt+.35)
    if kW>0 and out1>0:
        cw=tuple(int(lerp(u,w,cs)) for u,w in zip(VERM,INK))
        p=st.xy((XD,YS,.70));q=(p[0]+60,p[1]-12)
        o.leader(p,q,'attention weight %s'%fnum(a9),36,'i',cw,kW,out1,w=1.6,halo=7)
    kX=smooth(t,x.tWt,x.tWt+.4)*out1                                 # the sums so far come in just before HOT's share is added to them
    if kX>0:
        c=tuple(int(lerp(u,w,cs)) for u,w in zip(INK,VERM))
        for i in range(4):
            xv=st.pos('B.bus.%d'%i)[0]/.04                            # the steel rod moves 40 mm per unit
            p=st.pos('B.hc.%d'%i);q=st.xy((p[0]+.064,p[1],p[2]))
            o.text(q[0],q[1]+14,fnum(xv),40,'b',c,kX,'l',halo=12)
        kR=smooth(t,x.tAt-.3,x.tRs)                                     # written on with the words, whole by 'result', then it fades with the sums
        if kR>0:                                                        # 'so far': these are the totals after read 9 of 16 (HOT); s09 letters the whole result
            p=st.pos('B.hc.3');q=st.xy((p[0]+.064,p[1],p[2]))
            o.text(q[0],q[1]+62,'attention result so far',32,'i',INK,out1,'l',kR,halo=8)
    # last sentence: the centre line of each disc, and the first wheel's distance above it (100 mm a unit of value); the others read against their lines
    kd=smooth(t,x.tSt-.15,x.tWs+.3)*out4
    if kd>0:
        kl=seg(t,x.tSt-.15,x.tSt+.45)
        for i in range(4):
            z=st.pos('B.w.%d'%i)[2]
            for u0,u1 in(((-.15,.15),) if abs(z-ZB)>.03 else ((-.15,-.075),(.075,.15))):     # broken where a wheel sits on it
                o.line([st.xy((XB[i]+u0,YB[i]-.002,ZB)),st.xy((XB[i]+u1,YB[i]-.002,ZB))],INK,1.8,kd,kl,dash=(18,6,4,6))
        z=st.pos('B.w.0')[2];X0=st.xy((XB[0]-.09,YB[0],ZB));X1=st.xy((XB[0]-.09,YB[0],z));e1=st.xy((XB[0]-.06,YB[0],z))
        vdim(o,X0[0],X0[1],X1[1],X0[0],e1[0],'%d mm'%round(1000*(z-ZB)),VERM,kd,seg(t,x.tWs-.2,x.tDt+.3),32,-1,w=2)
def lab_head(x,o,t,tk):
    """on D0: the score wheel's distance from the centre at two reads of TEA (weight .11, then .22), and its turn as D0 turns"""
    st=x.st
    kc=smooth(t,x.fly[1]-.3,x.fly[1]+.1)*(1-smooth(t,x.pb[0]-.05,x.pb[0]+.3))
    if kc<=0:return
    a1,a2=x.R[7]['a'],x.R[14]['a']                            # read 8 (the question's TEA, slot 2) and read 15 (the answer's TEA, slot 9)
    first=t<x.dB[0]
    tk1=tk if first else 8.99
    tk2=tk if x.dB[1]<=t<x.dC[0] else (15.44 if t<x.dB[1] else 15.88)
    oz=st.pos('B.sw')[2]-ZD                                    # the wheel's height above the centre of D0, now
    ghost=smooth(t,x.dB[0]-.4,x.dB[0])                         # the first setting, once used, stays in ink
    c1=tuple(int(lerp(u,v,ghost)) for u,v in zip(VERM,INK))
    bc=nrm(st.cam.eye-st.cam.at)                               # toward the camera
    def bare(z1):
        """lines drawn on D0's face at height ZD+z1 run in from the left as far as this x: beyond it the wheel, in front of D0, hides them"""
        e=XD
        for hz in(-RT,RT):                                     # the tyre's lower and upper edges
            h=oz+hz-z1
            if h<=0:continue
            lam=h/bc[2];hy=YF+lam*bc[1]-YS
            if abs(hy)<RW:e=min(e,XD-lam*bc[0]-math.sqrt(RW*RW-hy*hy))
        return e
    def dim(dx,o_,lab,c,k,side,sub,dy=0.,top=None):
        """a dimension from D0's centre line up to the height o_ where the wheel touches D0: an extension line along D0's face runs from it to the wheel"""
        if k<=0:return
        X0=st.xy((XD+dx,YF,ZD));X1=st.xy((XD+dx,YF,ZD+o_));xe=min(XD-.002,bare(o_))
        if xe>XD+dx:o.line([st.xy((XD+dx-.006,YF,ZD+o_)),st.xy((xe,YF,ZD+o_))],c,1.5,kc,ease(k))
        vdim(o,X0[0],X0[1],X1[1],None,None,lab,c,kc,k,32,side,w=1.7,sub=sub,dy=dy,top=top,tag=True)     # on paper: D0's bars turn behind the figures
    # the centre line of D0, either side of the wheel, and a centre mark where the wheel hides the centre: drawn as the camera lands
    f1=x.fly[1];kl=seg(t,f1-.15,f1+.45)
    if kl>0:
        o.line([st.xy((XD-.135,YF,ZD)),st.xy((max(XD-.135,bare(0.)),YF,ZD))],INK,2.2,kc,kl,dash=(18,6,4,6))
        o.line([st.xy((XD+.058,YF,ZD)),st.xy((XD+.10,YF,ZD))],INK,2.2,kc,kl,dash=(18,6,4,6))
        km=smooth(t,f1+.15,f1+.45)*kc
        if km>0:
            for d in((.0055,0,0),(0,0,.0055)):
                q0=st.xy((XD-d[0],YF,ZD-d[2]));q1=st.xy((XD+d[0],YF,ZD+d[2]))
                o.line([q0,q1],(250,243,228),7.,.6*km);o.line([q0,q1],INK,3.,km)
    # second: 22 mm at weight .22, outside the first, growing with the wheel as it rises (drawn first, so that its extension line passes
    # behind the 11 mm figures as it sweeps up past them). Each figure is headed by its word (TEA, both times), so that neither reads as
    # the last plate's HOT 11 mm of cord; there is no room on D0's face for "the question's TEA" / "the answer's TEA"
    if t>x.dB[1]:
        o2=oz if t<x.dC[0] else .1*a2
        dim(-.106,max(o2,.0005),'%d mm'%round(100*a2),VERM,seg(t,x.dB[1]+.05,x.tFa+.4),-1,'weight %s'%fnum(a2),top=x.R[14]['id'])
    # first setting: 11 mm at weight .11 (the inner dimension, figures to its left), drawn as the wheel moves out (from the camera's landing)
    o1=oz if first and tk<8.9 else .1*a1                       # held at 11 mm once read 8 is done, while the wheel goes back to the centre
    dim(-.074,o1,'%d mm'%round(100*a1),c1,seg(t,f1,f1+.65),-1,'weight %s'%fnum(a1),-24,top=x.R[7]['id'])
    # the wheel's turn: an arc that grows as D0 turns it (2a radians a read), both arcs from one ink tick behind the wheel, the second outside the first
    s0=math.radians(108);zw=ZD+max(oz,.0005);t1=2*a1*hold(tk1,8)
    if t1>0:
        R=lambda r:st.xy((XD+r*math.cos(s0),YS+r*math.sin(s0),zw))
        o.line([R(.064),R(.098)],INK,2.2,kc)
        arrowarc(o,warc(st,(XD,YS,zw),.074,s0,s0-t1),c1,4.8,kc)
    if t>x.dB[1]:
        t2=2*a2*hold(tk2,15)
        if t2>0:arrowarc(o,warc(st,(XD,YS,zw),.088,s0,s0-t2),VERM,4.8,kc)
    # the turn of D0 itself, a radian a read, along its ring on the right
    for k,tkk,on in((8,tk1,first),(15,tk2,t>x.dB[1])):
        h=hold(tkk,k)
        if not on or h<=0:continue
        q0=math.radians(30)
        arrowarc(o,warc(st,(XD,YF,ZD),.112,q0,q0-h*7*2*math.pi/44,'xz'),INK,2.8,kc*((1-smooth(t,x.dB[0]-.3,x.dB[0])) if k==8 else 1),head=12)
SLOTS=((0,'E.tab.0.0'),(1,'E.tab.1.0'),(2,'E.tab.9.0'),(3,'E.tab.17.0'),(4,'E.tab.2.0'),(5,'E.tab.3.0'),(6,'E.tab.4.0'),(7,'E.tab.5.0'),(8,'E.tab.1.1'),(9,'E.tab.9.1'),(10,'E.tab.0.1'))
def lab_carousel(x,o,t):
    """a ring round the question's HOT; then on the carousel's deck, inward from each tablet, a bar as long as the attention weight it had in the turn that chose HOT"""
    st=x.st
    if t<x.tH2-.3:return
    kr=seg(t,x.tH2-.12,x.tH2+.55)
    if kr>0:
        p=st.pos('E.tab.17.0');o.ring(st.xy(p),84,VERM,3.4,1,kr,seed=3,ry=70)
    A={r['j']:r['a'] for r in x.R[:16]}
    ax=(-5.30,.15);R0,L,ZT=.68,.8,1.215                        # the carousel's axis, where the bars start, metres of bar a unit of weight, height of the deck
    for n,(j,name) in enumerate(SLOTS):
        k=seg(t,x.tHa-.06+.02*n,x.tHa+.64+.02*n)
        if k<=0 or A[j]<.004:continue
        p=st.pos(name);th=math.atan2(p[1]-ax[1],p[0]-ax[0]);u=(math.cos(th),math.sin(th))
        P=lambda r:st.xy((ax[0]+r*u[0],ax[1]+r*u[1],ZT))
        o.line([P(R0),P(R0-ease(k)*L*A[j])],VERM,13,1)
        if A[j]>=.1:
            d=0 if j==3 else .3
            e=P(R0-L*A[j]-.075);o.text(e[0],e[1]+12,fnum(A[j]),36,'b',VERM,1,'c',k=seg(t,x.tLa+d,x.tLa+.45+d),halo=7)
    ka=seg(t,x.tAw-.1,x.tAw+.5)
    if ka>0:
        p=st.pos('E.tab.17.0');th=math.atan2(p[1]-ax[1],p[0]-ax[0]);e=st.xy((ax[0]+(R0-L*A[3]-.075)*math.cos(th),ax[1]+(R0-L*A[3]-.075)*math.sin(th),ZT))
        o.text(e[0],e[1]-32,'attention weight',32,'i',INK,1,'c',ka,halo=7)
