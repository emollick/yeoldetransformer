# The programme shaft: its gap-toothed wheels start the machine's steps in order; its dial unrolled into a timetable while it makes one turn, one word;
# the falling weight that turns it, 19 cm a word; after the choice the word's tablet rides the chain to the carousel, and the answer joins the context;
# the last word, the full stop, is chosen like any other, pulls a wire to the brake, and the shaft stops: the end word. (N13 N13b N13c)
from kit import *
from sheet import rawmesh,extra
CUE=dict(pre=1.0,lines=[('N13',0),('N13b',.7),('N13c',.7)],post=1.3)
C9,C10,C11,C12=24*9,24*10,24*11,24*12
# ---------------------------------------------------------------- the programme shaft (F_kin.js): gap-toothed wheels and what each one starts
S1PIECES=[('M3',-3.0,-2.85),('M2',-2.7,-2.5),('M1',.10,.23),('worm',5.05,5.13),('bev',5.24,5.30),('bail',5.38,5.43)]   # pieces of F.S1 by world x
WIN={'M1':[(1,17),(23,24)],'M3':[(22.2,25.2),(-1.8,1.2)],'M2':[(18.8,22.3)],'bail':[(17.15,19.1)]}                     # teeth / cam windows in ticks (MUT, bailCamOf)
DRIVEN={'M1':r'^F\.(IP|GD)(\.\d)?$','M3':r'^F\.(J|TS)(\.\d)?$|^F\.(trise|triseR|tseat|tseatR)$','M2':r'^F\.(O2|L2|L3|V2a|V2b|YS|HK1|HK2|V2m)(\.\d)?$','bail':r'^F\.(bL|bR|bK|bRod)$'}
TRAIN=r'^F\.(GD|IP|J|TS|O2|L2|L3|V2a|V2b|YS|HK1|HK2|V2m|bL|bR|bK|bRod|trise|triseR|tseat|tseatR)(\.\d)?$'
DIAL=r'^F\.(DH|DH\.\d|st\.dial\.\d+\.\d+)$'
SCALE=r'^F\.st\.tower\.(30[4-9]|31[01])\.\d+$'
WEIGHT=r'^F\.(W|gr\d)$'
WCHAIN=r'^F\.ch\d+$'
# the train from the weight's drum to the programme shaft (F_kin.js: drum and great wheel, second arbor, carrier, epicyclic, flywheel arbor, bevels,
# upright shaft, main shaft, spur pair, cross shaft, worm shaft; the worm wheel is on the programme shaft itself)
DRIVE=r'^F\.(DR|G1|A2|CA|RG|SU|PL\d|A4|V|S0a|S0b|OLD|CS|WS)(\.\d)?$'
# the dial (F_tower.py dial): centre, and the five segments of its coloured ring (name, from, to, pigment)
DC=np.array([5.33,-.5326,.694]);DSEG=[('RESET',0,1,'s4'),('READ THE SIXTEEN SLOTS',1,17,'s7'),('CHOOSE',17,18.5,'s0'),('CARRY',18.5,22.5,'s3'),('STEP',22.5,24,'s6')]
# ---------------------------------------------------------------- the timetable: what each station does in a turn (core.js Machine.state, ticks)
#   reading head: lower feelers read the newest tablet .42-.96 (rise); the comb's upper feelers read each slot k+.45..k+.99 (S.comb), the 17th at 23.45-23.99
#   carousel: the Geneva steps it one slot at k..k+.4375 (geneva(), revsAt), the 17th step at 23.0-23.44
#   walls: the slides reset and take the residual 0-.6; the attention result changes in each read's hold window k+.56..k+.8783 (S.x), and at 23.56-23.88
#   bail: comes down from 17.15 (bail cam) and trips the chosen word's gate 18.0-18.2, full trip by 18.3; chain: the tablet falls onto its hook 18.35-18.7, the chain runs 18.8-22.3
ROWS=[('reading head',[(.42,.96)]+[(k+.45,k+.99) for k in range(1,17)]+[(23.45,23.99)]),
      ('carousel',[(k,k+.44) for k in range(1,17)]+[(23.0,23.44)]),
      ('walls',[(0,.6)]+[(k+.56,k+.88) for k in range(1,17)]+[(23.56,23.88)]),
      ('bail',[(17.15,18.3)]),
      ('chain',[(18.35,18.7),(18.8,22.3)])]
X0,X1,YB=330,1590,610                       # the strip on the sheet: tick 0 at X0, tick 24 at X1, band centre YB
def RY(i):return YB+56+i*38                 # row i of the timetable
# ---------------------------------------------------------------- the carousel, the rods, the brake
QUES=['E.tab.0.0','E.tab.1.0','E.tab.9.0','E.tab.17.0','E.tab.2.0']                                         # IS THE TEA HOT ?  (slots 0-4)
ANS=['E.tab.3.0','E.tab.4.0','E.tab.5.0','E.tab.1.1','E.tab.9.1','E.tab.0.1']                               # GREAT QUESTION ! THE TEA IS  (slots 5-10)
NEW='E.tab.17.1'                                                                                            # HOT, said in turn 11, into slot 11
HOTROD=r'^D\.(rod|lab)\.17$'                                                                                # HOT's rod and its name plate
STOPROD=r'^D\.(rod|lab)\.6$'                                                                                # the full stop's rod and its name plate
GATE=r'^F\.(asB|asC|asP)$|^D\.(gw|bcr)\.6$'                                                                 # collar and bell crank on the full stop's gate wire
BRAKE=r'^F\.(sRk|sPw|sLv|bLv|bLk|dLv|dRl|dRd|A4|DA)(\.\d)?$'                                                 # rocker, pawl, starting lever, brake lever, detent, flywheel, dial arbor
CAR=np.array([-5.3,.15]);RC=.785;ZC=1.25                                                                    # carousel axis, tablet centre radius and height (A_iface)
ARC=(1.04,1.17)                                                                                             # radius and height of the line round the slots that hold the context
def rx(L):return r'^(%s)$'%'|'.join(re.escape(n) for n in L)
def pig(n):c=sheet.PIG[n][0];return tuple(int(255*v) for v in c)
# ---------------------------------------------------------------- cameras
def look(phi,el):
    """direction the camera looks along: heading phi (degrees, 0 = toward +y, positive = from the right), elevation el (degrees down)"""
    p=math.radians(phi);e=math.radians(el);return np.array([-math.sin(p)*math.cos(e),math.cos(p)*math.cos(e),-math.sin(e)])
def vcam(at,phi,el,size,**k):
    at=np.array(at,float);return Cam(at-20*look(phi,el),at,size=size,**k)
def offs(c,p):
    """where world point p lies on camera c's sheet: (right, up) from the centre, in units of the camera's half height"""
    d=np.asarray(p,float)-c.at;return np.array([d@c.R[0],d@c.R[1]])/c.size
def anchored(c,p,u):
    """camera c moved sideways (same view, same size) so that p lies at u (as offs)"""
    d=np.asarray(p,float)-c.at;cur=np.array([d@c.R[0],d@c.R[1]]);dl=c.R[0]*(cur[0]-u[0]*c.size)+c.R[1]*(cur[1]-u[1]*c.size)
    return Cam(c.eye+dl,c.at+dl,c.kind,c.size,c.lens,up=c.R[1],shift=c.shift,w=c.w,h=c.h,near=c.near)
def move(A,B,k,p=None):
    """from camera A to camera B, k 0..1 (eased here); with p, that point travels straight across the sheet while the view turns and zooms"""
    e=ease3(k);c=mixcam(A,B,e)
    if p is None or e<=0 or e>=1:return c
    return anchored(c,p,offs(A,p)*(1-e)+offs(B,p)*e)
def move2(A,M,B,k,p=None):
    """from A to B through the waypoint M in one eased move (the first half of the way to M, the second from M), p travelling straight across the sheet"""
    e=ease3(k);c=mixcam(A,M,e/.5) if e<.5 else mixcam(M,B,(e-.5)/.5)
    if p is None or e<=0 or e>=1:return c
    return anchored(c,p,offs(A,p)*(1-e)+offs(B,p)*e)
# ---------------------------------------------------------------- the chain (core.js): 12.76 m in ticks 18.8-22.3, speeding up over the first 12% and slowing over the last
CH=dict(a=.12,L=58*.22)
def chainTick(d):
    """the tick at which the chain has run d metres (inverse of core.js's chain profile)"""
    a=CH['a'];y=min(1.,max(0.,d/CH['L']));y0=a/(2*(1-a))
    u=math.sqrt(2*a*(1-a)*y) if y<y0 else 1-math.sqrt(2*a*(1-a)*(1-y)) if y>1-y0 else y*(1-a)+a/2
    return 18.8+3.5*u
def glide(u,a=.25):
    """0..1 with a steady middle: speeds up over the first a, slows over the last a"""
    u=min(1.,max(0.,u));return u*u/(2*a*(1-a)) if u<a else 1-(1-u)**2/(2*a*(1-a)) if u>1-a else (u-a/2)/(1-a)
# ---------------------------------------------------------------- the shaft's mesh, cut into its wheels
def s1split():
    """the programme shaft's mesh cut into its wheels, so that each can be coloured by itself"""
    G=geo();m=int(G.mesh[G.ix['F.S1']]);P,N,M,Cc,I=rawmesh(m);t=I.reshape(-1,3)
    zs=np.zeros(int(Cc.max())+1);n=np.zeros_like(zs);np.add.at(zs,Cc,P[:,2]);np.add.at(n,Cc,1);tz=(zs/np.maximum(n,1))[Cc[t[:,0]]]
    def sub(k):
        u,inv=np.unique(t[k],return_inverse=True);return (P[u],N[u],M[u],Cc[u],inv.reshape(-1).astype(np.uint32))
    ms=[];used=np.zeros(len(t),bool)
    for nm,a,b in S1PIECES:
        k=(tz>=a)&(tz<=b);used|=k;ms.append(sub(k))
    ms.append(sub(~used));return ms
def active(nm,tk,soft=.25):
    """how much a wheel is at work at tick tk of a turn (0..1, soft edges)"""
    v=0.
    for a,b in WIN.get(nm,[]):v=max(v,min(seg(tk,a-soft,a),1-seg(tk,b,b+soft)))
    return v
def atwork(x,nm,t,h=.15,n=21):
    """how much a wheel is at work at scene time t: active() averaged over .3 s of the scene (a Hann window), so that its colour comes and goes
    over .3 s. (At the 3 to 4 ticks a second of the opening shot, active()'s own soft edges of .25 tick switched it in a frame or two.)"""
    if nm not in WIN:return 0.
    s=w=0.
    for j in range(n):
        u=-1+2*j/(n-1);q=.5+.5*math.cos(math.pi*u);s+=q*active(nm,tickof(mt(x,t+h*u)));w+=q
    return s/w
def setup(x):
    st=x.st;a=x.at;e=x.end
    st.state(C10+.3)
    x.ms=s1split();st.D.dyn(x.ms);x.iS1=geo().ix['F.S1'];x.iLab=geo().ix['D.lab.6'];x.iBL=geo().ix['F.bLv'];x.iLabH=geo().ix['D.lab.17']
    G=geo();x.chain=np.array([bool(re.match(r'^E\.(ln|hk|fg)\.\d+$',n)) for n in G.names])
    # the word scale of the tower (F_tower.py): division i at zW0 - i*st, st = RDh*2pi*.2 (F_kin.js L.RD .153, L.GROOVE .045): the fall for one word
    x.ZT=srv().get(0)['nodes']['F.W'][2];x.ST=math.hypot(.153,.045/(2*math.pi))*2*math.pi*.2
    x.dist=-.05+.22*17-(-4.515+.2)+math.pi/2*.2+(4.62-.2-1.75)                         # core.js chainDist(17): HOT's run from its column to the catches over the slot, 10.99 m
    x.arr=chainTick(x.dist)                                                              # the tick it arrives over the slot (core.js S.arrive, 21.663)
    # ---------------------------------------------------------------- times (the words of the new lines)
    x.t13=a('N13');x.tProg=a('N13','programme');x.tShaft=a('N13','shaft');x.tRound=a('N13','round');x.tTurn=a('N13','turn')
    x.tHeavy=a('N13','falling');x.tTurns=a('N13','turns');x.tShaft3=a('N13','shaft',3);x.tFall=a('N13','dropping');x.tNine=a('N13','nineteen');x.tAWord=a('N13','word',2)
    x.e13=e('N13')
    x.tb=a('N13b');x.tChoice=a('N13b','choice');x.tWords=a('N13b',"word's");x.tRides=a('N13b','rides');x.tChain=a('N13b','chain');x.tCar=a('N13b','carousel')
    x.tOwn=a('N13b','own');x.tAns=a('N13b','answer');x.tCtx=a('N13b','context');x.tFor=a('N13b','for');x.tNext=a('N13b','next');x.tNWord=a('N13b','word')
    x.eb=e('N13b')
    x.tLast=a('N13c','last');x.tFull=a('N13c','full');x.tChosen=a('N13c','chosen');x.tLike=a('N13c','like');x.tOther=a('N13c','other')
    x.tAlso=a('N13c','also');x.tPulls=a('N13c','pulls');x.tWire=a('N13c','wire');x.tBrake=a('N13c','brake');x.tStops=a('N13c','stops')
    x.tLang=a('N13c','Language');x.tEnd=a('N13c','end')
    # ---------------------------------------------------------------- cameras
    x.A=Cam(np.array((.5,.2,.9))+np.array((-16,-10,7.5)),(.5,.2,.9),size=2.3)         # the programme shaft, end to end
    x.B=Cam((5.33,-20,.47),(5.33,0,.47),size=.45)                                       # its dial (the timetable unrolls below it)
    x.C=Cam((6.02,-20,1.33),(6.02,0,1.33),size=.95)                                     # the weight, its scale of words, and the train down to the programme shaft
    x.D=Cam((-.88,-20,3.1),(-.88,0,3.1),size=3.15)                                      # the chain, from HOT's magazine to the carousel
    x.E=Cam((-5.30,-6,1.3+5.5),(-5.30,.15,1.3),size=.95)                                # the carousel, from the front and above
    x.F=Cam((1.55,-20,4.30),(1.55,0,4.30),size=.62)                                     # the rods and the bail
    x.G=Cam((3.05,-20,2.60),(3.05,0,2.60),size=2.75)                                    # the full stop's wire, to the brake
    x.H=Cam((5.83,-20,1.21),(5.83,0,1.21),size=.80)                                     # the brake (the flywheel kept clear of the heading)
    # ---------------------------------------------------------------- the shots: holds, moves (eased, with a point that travels straight across the sheet) and dissolves
    x.mvAB=(x.tShaft+.05,x.tShaft+2.25)                                                 # along the shaft to its dial ('goes round'), through an oblique view of the dial
    x.u0=x.tTurn-.02;x.u1=x.u0+.45                                                      # the dial unrolls into a timetable ('turn')
    x.run0=x.mvAB[1];x.run1=x.run0+1.1                                                  # one turn at speed: turn 10
    x.tIS=x.run0+1.1*18.3/24                                                            # ... and the bail has its word ('one word')
    x.tt1=x.tHeavy+1.2                                                                  # the timetable has gone (it fades from .65 s before: 'IS one word' holds to 9.09)
    x.tWeight=a('N13','weight')
    x.mvBC=(x.tWeight-.20,x.tWeight+1.30)                                               # from the dial up to the weight: it starts as the weight is named, lands on 'turns the shaft'
    x.dCD=(x.e13+.45,x.e13+1.25)                                                        # dissolve: the weight to the chain (lands at 'choice')
    x.rd0=x.tWords+.45;x.rd1=x.tCar+.55                                                 # HOT's ride ('tablet rides the chain'), camera still
    x.mvDE=(x.rd1+.06,x.rd1+2.06)                                                       # down on to the carousel (the tablet held over its slot)
    x.dEF=(x.eb-.40,x.eb+.40)                                                           # dissolve: the carousel to the rods
    x.mvFG=(x.tOther+.10,x.tOther+1.90)                                                 # out to the wire
    x.mvGH=(x.tPulls+.10,x.tPulls+1.90)                                                 # in to the brake, following the wire
    x.mvHG=(x.tLang-.15,x.tLang+1.65)                                                   # out again: the end word, its wire and the brake
    x.M=Cam(DC+np.array((-16,-10,7.5)),DC,size=1.1)                                     # on the way to the dial: the dial seen as the shaft was
    for q in(x.A,x.M,x.B,x.C,x.D,x.E,x.F,x.G,x.H):q.w,q.h=st.w,st.h
    P=[('hold',0,x.mvAB[0],x.A),('move2',x.mvAB[0],x.mvAB[1],x.A,x.M,x.B,DC),('hold',x.mvAB[1],x.mvBC[0],x.B),('move',x.mvBC[0],x.mvBC[1],x.B,x.C,DC),
       ('hold',x.mvBC[1],x.dCD[0],x.C),('dis',x.dCD[0],x.dCD[1],x.C,x.D),('hold',x.dCD[1],x.mvDE[0],x.D),('move',x.mvDE[0],x.mvDE[1],x.D,x.E,(CAR[0]+RC,CAR[1],ZC)),
       ('hold',x.mvDE[1],x.dEF[0],x.E),('dis',x.dEF[0],x.dEF[1],x.E,x.F),('hold',x.dEF[1],x.mvFG[0],x.F),('move',x.mvFG[0],x.mvFG[1],x.F,x.G,(1.30,0,4.0)),
       ('hold',x.mvFG[1],x.mvGH[0],x.G),('move',x.mvGH[0],x.mvGH[1],x.G,x.H,(6.05,-.17,1.30)),('hold',x.mvGH[1],x.mvHG[0],x.H),('move',x.mvHG[0],x.mvHG[1],x.H,x.G,(6.05,-.17,1.30)),
       ('hold',x.mvHG[1],x.dur+9,x.G)]
    x.path=P
    # ---------------------------------------------------------------- machine time at scene time
    x.mk=[(0,C9+12.2),(x.t13,C9+12.6),(x.mvAB[0]+.1,C9+22.6),(x.mvAB[1]-.15,C10),(x.run0,C10),(x.run1,C10+24),(x.run1+.5,C11+.6),
          (x.dCD[0],C11+15.4),(x.dCD[1],C11+17.15),(x.tChoice+.45,C11+18.3),(x.tWords+.05,C11+18.75),(x.rd0,C11+18.8),(x.rd1,C11+x.arr),
          (x.mvDE[1]+.02,C11+x.arr),(x.mvDE[1]+.24,C11+x.arr+.22),(x.mvDE[1]+.65,C11+22.85),(x.tCtx-.3,C11+23.0),(x.tCtx+.1,C11+23.44),(x.tFor+.1,C11+23.99),
          (x.tNext-.05,C12+0.),(x.tNWord+.3,C12+.97),(x.dEF[1]-.4,C12+.97),(x.tLast+.55,C12+17.0),(x.tChosen-.1,C12+17.0),(x.tLike+.35,C12+17.6),
          (x.tAlso-.05,C12+17.6),(x.tPulls+.25,C12+18.25),(x.tBrake,C12+18.25),(x.tStops+.75,C12+23.95),(x.tStops+1.2,C12+23.9999),(x.dur+5,C12+23.9999)]
    x.ez=[True]*(len(x.mk)-1);x.ez[4]=False                                             # the turn at speed runs straight
    x.ez[11]=False                                                                      # (the ride: its own law, below)
def mt(x,t):
    if x.rd0<t<x.rd1:return C11+chainTick(x.dist*glide((t-x.rd0)/(x.rd1-x.rd0)))     # HOT's ride: the tablet's own run, smooth, from the hook to the catches
    return ramp(t,x.mk,x.ez)
def tickof(m):return m-24*math.floor(m/24+1e-9)
def camat(x,t):
    """(camera, second camera or None, how far the dissolve to it has gone)"""
    for q in x.path:
        kind,t0,t1=q[:3]
        if t<t1 or q is x.path[-1]:
            if kind=='hold':return q[3],None,0.
            if kind=='move':return move(q[3],q[4],seg(t,t0,t1),q[5]),None,0.
            if kind=='move2':return move2(q[3],q[4],q[5],seg(t,t0,t1),q[6]),None,0.
            return q[3],q[4],smooth(t,t0,t1)
# ---------------------------------------------------------------- the dial, unrolled
def dialpt(c,px,tau,r):
    """screen point of tick tau at radius r (metres) of the dial, c its screen centre, px pixels a metre"""
    a=2*math.pi*tau/24;return np.array([c[0]+px*r*math.sin(a),c[1]-px*r*math.cos(a)])
def strippt(tau,dy=0.):return np.array([X0+(X1-X0)*tau/24,YB+dy])
def tapept(c,px,tau,u,r,dy):
    """where tick tau of the coloured ring is while the ring is peeled off the dial onto the strip (u 0..1)"""
    p=ease(seg(u*30.,tau*.75,tau*.75+6.));A=dialpt(c,px,tau,r);B=strippt(tau,dy);return A+(B-A)*p,p
def timetable(o,x,t,tt,c,px):
    u=seg(t,x.u0,x.u1);kb=seg(t,x.u1-.3,x.u1+.45);kr=seg(t,x.run0-.05,x.run1);al=1-smooth(t,x.tt1-.65,x.tt1)
    if u<=0 or al<=0:return
    # paper under the strip
    top,bot=YB-92,RY(4)+92
    o.rect(X0-240,top,X1-X0+430,bot-top,(247,240,224),.84*al*smooth(t,x.u0,x.u0+.35))
    # the coloured ring, peeled off the dial
    T=np.linspace(0,24,241)
    for nm,a,b,pg in DSEG:
        ts=T[(T>=a-1e-6)&(T<=b+1e-6)];tp=[];bt=[]
        for q in ts:
            P,p=tapept(c,px,q,u,.142,-8);Q,_=tapept(c,px,q,u,.132,8);tp.append(P);bt.append(Q)
        o.poly(tp+bt[::-1],pig(pg),.85*al,mul=True)
    for q in range(25):
        P,p=tapept(c,px,q,u,.130,-11);Q,_=tapept(c,px,q,u,.121,-24 if q%4==0 else -18)
        o.line([P,Q],INK,1.6,al)
        if q%4==0 and p>.6:R,_=tapept(c,px,q,u,.105,-32);o.text(R[0],R[1],str(q),26,'t',INK,al*seg(p,.6,1),'c',halo=3)
    kk=seg(t,x.u1-.05,x.u1+.45)                                                       # what the scale counts: 24 ticks to a turn
    if kk>0:R,_=tapept(c,px,24,u,.105,-32);o.text(R[0]+26,R[1],'ticks',26,'i',INK,al,'l',k=kk,halo=3)
    if kb<=0:return
    # one row a station
    for i,(lab,bars) in enumerate(ROWS):
        y=RY(i);kk=seg(kb,.1*i,.1*i+.5)
        o.text(X0-18,y+9,lab,29,'i',INK,al,'r',k=kk,halo=4)
        for a_,b_ in bars:
            xa,xb=strippt(a_)[0],strippt(b_)[0]
            if xa>X0+(X1-X0)*kk:continue
            done=seg(tt,a_,b_) if kr>0 else 0;on=kr>0 and t<x.run1 and a_<=tt<=b_+.05
            o.rect(xa,y-7,max(2,xb-xa),14,PENCIL,.9*al,stroke=1.1)
            if done>0:o.rect(xa,y-7,max(2,(xb-xa)*done),14,VERM if on else INK,(.95 if on else .55)*al)
    # the cursor: where the shaft has got to
    ka=al*kr*(1-smooth(t,x.run1+.15,x.run1+.5))
    if ka>0:
        X=strippt(tt)[0];o.line([(X,YB-62),(X,RY(4)+14)],VERM,3,ka);o.poly([(X,YB-62),(X-9,YB-80),(X+9,YB-80)],VERM,ka)
    # one turn, one word: the word is there when the bail has tripped (tick 18.3), at the end of the bail's row. The word itself is not lettered:
    # the turn run here is turn 10 (its word is IS), while the story around it has just chosen HOT, the word of turn 11, and goes on to carry it
    kt=seg(t,x.u1-.15,x.u1+.45)
    if kt>0:o.dim((X0,RY(4)+24),(X1,RY(4)+24),-28,'one turn',30,INK,kt,al)
    kw=seg(t,x.tIS,x.tIS+.35)
    if kw>0:
        p=strippt(18.3)[0];y=RY(3)
        o.line([(p+4,y),(p+30,y)],VERM,1.6,al,kw)
        o.text(p+38,y+11,'one word',30,'i',INK,al,'l',k=seg(t,x.tIS+.05,x.tIS+.5),halo=4)
def vdim(o,p,q,off,c,k,a):
    """an upright dimension line between the heights of p and q, set off to the right, with no gap for lettering (that goes beside it)"""
    if k<=0 or a<=0:return
    xe=p[0]+off;kk=ease(k)
    for y,s in((p[1],1),(q[1],-1)):o.line([(p[0]+5,y),(xe+7,y)],c,1.0,a,kk)
    m=(p[1]+q[1])/2;h=(q[1]-p[1])/2*kk
    o.line([(xe,m-h),(xe,m+h)],c,1.25,a)
    if kk>.9:
        for y,s in((p[1],1),(q[1],-1)):o.poly([(xe,y),(xe-3.4,y+11*s),(xe+3.4,y+11*s)],c,a)
def weights(x,t):
    """how much each shot's mechanism is drawn in colour at time t (through a dissolve both shots keep their colour: the dissolve does the fading)"""
    K={}
    K['A']=1-smooth(t,x.mvAB[0],x.mvAB[1]-.3)
    K['B']=smooth(t,x.mvAB[0]+.2,x.mvAB[1]-.1)*(1-smooth(t,x.mvBC[0]+.2,x.mvBC[1]-.2))
    K['C']=smooth(t,x.mvBC[0]+.3,x.mvBC[1])*float(t<x.dCD[1])
    K['D']=float(t>=x.dCD[0])*(1-smooth(t,x.mvDE[0]+.3,x.mvDE[1]))
    K['E']=smooth(t,x.mvDE[0],x.mvDE[1]-.3)*float(t<x.dEF[1])
    K['F']=float(t>=x.dEF[0])*(1-smooth(t,x.mvFG[0]+.3,x.mvFG[1]))
    K['G']=smooth(t,x.mvFG[0],x.mvFG[1]-.2)
    K['H']=smooth(t,x.mvGH[0]+.2,x.mvGH[1])*(1-smooth(t,x.mvHG[0],x.mvHG[1]-.2))
    return K
def view(x,t,shot,c,c2,kd):
    """the camera that shows a shot's lettering now, and how much of the shot is seen (1, or the share of a dissolve)"""
    if c2 is not None:
        if shot is c:return c,1-kd
        if shot is c2:return c2,kd
        return None,0.
    return c,1.
def colour(x,t,tk,K,drop=''):
    """the colouring of the parts at time t; returns the style records of the programme shaft's wheels (scene meshes, drawn as extra).
    drop 'T' leaves out the drive train's focus (on 'turns the shaft'), 'c' the focus of the chain runs that carry the tablet (as the ride begins),
    'k' the carousel's focus (as the carousel is named), 'F' the focus of the rods, their name plates and the bail (as the move out to the wire ends),
    'h' the focus of HOT's rod (as the choice is made), 'N' the focus of the new word's tablet (on 'words')"""
    st=x.st;kA,kB,kC,kD,kE,kF,kG,kH=[K[n] for n in 'ABCDEFGH']
    # ---- the shaft's wheels, each lit while it is at work, with what it drives
    st.on[x.iS1]=False
    X=extra(len(x.ms));X['M'][:]=st.A['M'][x.iS1];X['layer']=1
    if kA>0:
        X['layer']=0;X['ink']=st.GINK+(1-st.GINK)*kA;X['wash']=st.GW+(1-st.GW)*kA
        st.focus(TRAIN,kA)
        for i,(nm,_,_) in enumerate(S1PIECES):
            v=atwork(x,nm,t)*kA
            if v>0:
                X['tint'][i]=TV;X['tintA'][i]=.9*v
                if nm in DRIVEN:st.focus(DRIVEN[nm],kA);st.tint(DRIVEN[nm],TV,.9*v)
    st.focus(DIAL,max(kA*.8,kB))
    # ---- the weight, its chain and scale; the train it turns, down to the far end of the programme shaft (with its worm wheel)
    st.focus(WEIGHT,kC);st.focus(WCHAIN,kC);st.focus(SCALE,kC)
    kT=smooth(t,x.tTurns-.25,x.tTurns+.35)*kC*(drop!='T')
    if kT>0:
        st.focus(DRIVE,kT);j=[3,4,5,6]
        X['layer'][j]=0;X['ink'][j]=st.GINK+(1-st.GINK)*kT;X['wash'][j]=st.GW+(1-st.GW)*kT
        ks=smooth(t,x.tShaft3-.15,x.tShaft3+.3)*kC*(1-smooth(t,x.tFall+.25,x.tFall+.55))   # vermilion while it is named; cools to ink with its label, before '19 cm' is written
        if ks>0:X['tint'][j]=TV;X['tintA'][j]=.9*ks
    # ---- the choice, and the word's tablet on its ride to the carousel
    st.focus(r'^D\.bail$',kD*.85*smooth(t,x.tb-.2,x.tb+.3))
    kh=kD*smooth(t,x.tChoice-.25,x.tChoice+.25)*(drop!='h')
    if kh>0:st.focus(HOTROD,kh);st.tint(HOTROD,TV,.85*kh)
    T3=st.M[:,[3,7,11]];kc=kD*smooth(t,x.rd0-.25,x.tChain+.1)*(drop!='c')
    st.focus(x.chain&(T3[:,0]>-4.80)&(T3[:,2]<4.90),kc)                                     # the runs that carry the tablet: the top run and the way down
    kcar=smooth(t,x.tCar-.25,x.tCar+.25)*max(kD,kE)*(drop!='k')
    if kcar>0:st.focus(r'^A\.(slot|num|start|clip|rotor)',.55*kcar)
    kN=max(kD*smooth(t,x.tWords-.3,x.tWords+.1)*(drop!='N'),kE)
    if kN>0:st.focus(rx([NEW]),kN);st.tint(rx([NEW]),TV,.9*kN)
    ke=max(kE,kcar)
    if ke>0:
        st.focus(rx(QUES+ANS),ke)
        st.tint(rx(ANS),TV,.9*smooth(t,x.tOwn-.1,x.tAns+.15))
        st.tint(rx(QUES),TV,.9*smooth(t,x.tCtx-.15,x.tCtx+.35))
    # ---- the full stop, chosen like any other
    st.focus(r'^D\.(rod|lab)\.\d+$|^D\.(bail|carr)$',kF*(drop!='F'))
    kS=max(kF,kG)
    if kS>0:st.focus(STOPROD,kS);st.tint(STOPROD,TV,.9*smooth(t,x.tFull-.1,x.tFull+.4))
    # ---- its wire, and the brake
    kW=max(kG,kH)
    st.focus(GATE,kW);st.focus(BRAKE,kW)
    if kW>0:st.cfocus(r'^F\.asW$',kW,tint=TV,ta=smooth(t,x.tWire-.2,x.tBrake),r=5.)
    kst=smooth(t,x.tStops+.1,x.tStops+.6)
    if kst>0:st.tint(r'^F\.bLv$',TV,.9*kst)
    return X
def frame(x,t):
    st=x.st;m=mt(x,t);S=st.state(m,st='ABCDEF');tk=tickof(m)
    c,c2,kd=camat(x,t)
    K=weights(x,t);kA,kB,kC,kD,kE,kF,kG,kH=[K[n] for n in 'ABCDEFGH']
    kP=max(kA,kD,kG*(1-kH))                             # the wide shots draw the walls paler still
    A0,C0=st.A.copy(),st.C.copy()                       # the parts as the state leaves them, before any colour
    X=colour(x,t,tk,K)
    gh=(.34-.08*kP,.10-.03*kP,.22-.14*kP)
    def rnd(X):
        img=st.render(c,shadow=2048,sc=tuple(c.at),sr=2.2*c.size+.2,lineW=1.1,aoR=.02,extra=X,ghost=gh)
        if c2 is not None and kd>0:
            im2=st.render(c2,shadow=2048,sc=tuple(c2.at),sr=2.2*c2.size+.2,lineW=1.1,aoR=.02,extra=X,ghost=gh)
            img=blendimg(img,im2,kd)
        return img
    img=rnd(X)
    # focus() brings a part to the front layer at any k>0, so the drive train (on 'turns the shaft', from 9.61), the chain runs that carry
    # the tablet (as the ride begins, from 16.24), the carousel (as it is named, from 17.79), HOT's rod (as the choice is made, from 14.91)
    # and the new word's tablet (on 'words', from 15.74) would jump from see-through pencil to an opaque wash on one frame: over the first
    # .3 s of each, the picture is blended in from one rendered without that focus (same state, same camera)
    for d,t0 in(('T',x.tTurns-.25),('c',x.rd0-.25),('k',x.tCar-.25),('h',x.tChoice-.25),('N',x.tWords-.3)):
        if t0<t<t0+.3:
            st.A,st.C=A0.copy(),C0.copy();img=blendimg(rnd(colour(x,t,tk,K,d)),img,smooth(t,t0,t0+.3))
    # the same where a colouring ends in one frame, or ramps in or out during a camera move (no step in the scan, but a part still jumps
    # between pencil and wash). Over the .3 s before it ends, the picture is blended out to one rendered without that colouring: the train and
    # the shaft's wheels as the move to the dial ends (A, 6.21), the dial as the move to the weight ends (B, 10.04), the weight shot's colouring
    # as its dissolve to the chain ends (C, 15.17: the chain shot shows the programme shaft along its foot, in vermilion, and gives the vermilion
    # to HOT's rod as the choice is made), the bail, HOT's rod and the chain runs as the move to the carousel ends (D, 20.65), and the rods, their
    # name plates and the bail at the end of the move out to the wire (F, 29.33). Over the .3 s after it starts, the picture is blended in from
    # one rendered without it: the weight, its chain and scale as the move to the weight begins (C, 9.04), the gate and the brake as the move
    # out to the wire begins (G, 27.53)
    for n,t1 in(('A',x.mvAB[1]-.3),('B',x.mvBC[1]-.2),('C',x.dCD[1]),('D',x.mvDE[1])):
        if t1-.3<t<t1:
            st.A,st.C=A0.copy(),C0.copy();img=blendimg(img,rnd(colour(x,t,tk,dict(K,**{n:0.}))),smooth(t,t1-.3,t1))
    t0=x.mvFG[1]-.3
    if t0<t<t0+.3:
        st.A,st.C=A0.copy(),C0.copy();img=blendimg(img,rnd(colour(x,t,tk,K,'F')),smooth(t,t0,t0+.3))
    for n,t0 in(('C',x.mvBC[0]+.3),('G',x.mvFG[0])):
        if t0<t<t0+.3:
            st.A,st.C=A0.copy(),C0.copy();img=blendimg(rnd(colour(x,t,tk,dict(K,**{n:0.}))),img,smooth(t,t0,t0+.3))
    o=x.ink(img)
    st.cam=c
    # ---- the shaft
    ka=1-smooth(t,x.tRound+.22,x.tRound+.52)
    if ka>0:
        p=st.xy((4.2,.7,.575));o.leader(p,(p[0]+96,p[1]+150),'programme shaft',size=32,k=seg(t,x.tProg-.17,x.tShaft+.15),a=ka)
    # ---- its dial, unrolled into a timetable
    if kB>0 and t<x.tt1:timetable(o,x,t,min(24.,max(0.,m-C10)),st.xy(DC),1080/(2*c.size))
    # ---- the weight: one division of its scale a word
    cm,a=view(x,t,x.C,c,c2,kd)
    if kC>0 and a>0:st.cam=cm;lab_weight(x,o,t,kC*a)
    # ---- the word's tablet, the carousel, the context
    cm,a=view(x,t,x.D,c,c2,kd)
    if kD>0 and a>0:st.cam=cm;lab_ride(x,o,t,kD*a)
    cm,a=view(x,t,x.E,c,c2,kd)
    if kE>0 and a>0:st.cam=cm;lab_context(x,o,t,kE*a,S)
    # ---- the full stop, its wire, the brake
    cm,a=view(x,t,x.F,c,c2,kd)
    if max(kF,kG,kH)>0 and a>0:st.cam=cm;lab_stop(x,o,t,K,a)
    plate(o,t-.4,'Fig. 14','The programme shaft','')                                     # the heading last, so that its halo keeps it clear of anything passing under it
    trade(o,x,t)
    o.block(14,14,'Programme shaft')
    return x.img(o)
def lab_weight(x,o,t,kC):
    st=x.st;zw=st.nodes['F.W'][2]
    a=kC                                                                                  # the falling weight, named as the camera lands on it
    if a>0:
        p=st.xy((6.42,-.3,zw+.28));o.leader(p,(p[0]+150,p[1]-60),'falling weight',size=32,k=seg(t,x.mvBC[1]-.55,x.mvBC[1]),a=a)
    a=kC*smooth(t,x.tShaft3-.25,x.tShaft3+.1)*(1-smooth(t,x.tFall+.25,x.tFall+.55))         # the far end of the programme shaft, which the weight turns
    if a>0:
        p=st.xy((5.2,.70,.575));o.leader(p,(p[0]-60,p[1]-120),'programme shaft',size=32,k=seg(t,x.tShaft3-.2,x.tShaft3+.42),a=a,side='l')
    # the fall for one word: between divisions 11 and 12 of the scale
    z11=x.ZT-11*x.ST;z12=x.ZT-12*x.ST;p=st.xy((6.565,.07,z11));q=st.xy((6.565,.07,z12));kd=seg(t,x.tFall-.1,x.tFall+.5)
    vdim(o,p,q,64,INK,kd,kC)
    o.text(p[0]+84,(p[1]+q[1])/2+6,'19 cm',36,'b',VERM,kC,'l',k=seg(t,x.tNine-.18,x.tNine+.47),halo=6)
    o.text(p[0]+84,(p[1]+q[1])/2+46,'a word',32,'i',INK,kC,'l',k=seg(t,x.tAWord-.6,x.tAWord-.15),halo=5)
def lab_ride(x,o,t,kD):
    st=x.st;p=st.xy(NEW)
    a=kD*fade(t,x.tWords-.1,x.tCar-.05,.3,.35)*seg(p[1],220,260)                        # the word's tablet is HOT's: lettered ahead of it while it hangs and rides the top run
    if a>0:o.text(p[0]-30,p[1]+14,'HOT',36,'h',VERM,a,'r',halo=6)
    a=kD*smooth(t,x.tCar-.15,x.tCar+.3)                                                   # the carousel, as it is named
    if a>0:
        q=st.xy((CAR[0]+.35,CAR[1]-.5,1.12));o.leader(q,(q[0]+150,q[1]+60),'carousel',size=32,k=seg(t,x.tCar-.15,x.tCar+.5),a=a)
def slotang(j,h):return -math.pi/8+(j-h)*math.pi/8          # core.js S.slotAngle
def lab_context(x,o,t,kE,S):
    """the context: the slots that hold the words so far, the question and the machine's own answer, marked as it is named"""
    st=x.st;kx=ease(seg(t,x.tCtx-.12,x.tCtx+.40))
    if kx<=0:return
    h=S['h'];a0=slotang(0,h)-math.pi/16;a1=slotang(11,h)+math.pi/16
    P=[st.xy((CAR[0]+ARC[0]*math.cos(a),CAR[1]+ARC[0]*math.sin(a),ARC[1])) for a in np.linspace(a0,a1,61)]
    o.line(P,VERM,3.4,kE,kx,curve=True)
    am=slotang(1.5,h);p=st.xy((CAR[0]+ARC[0]*math.cos(am),CAR[1]+ARC[0]*math.sin(am),ARC[1]))
    o.leader(p,(p[0]-120,p[1]-40),'context',34,'hi',BLUE,k=seg(t,x.tCtx-.02,x.tCtx+.62),a=kE,lc=INK,side='l',run=18)
def lab_stop(x,o,t,K,av):
    st=x.st;kF,kG,kH=K['F'],K['G'],K['H']
    a,b=wboxes(st.M)
    # the full stop: its name plate, as it is named; at the end, the end word
    kq=smooth(t,x.mvGH[0],x.mvGH[0]+.35)*(1-smooth(t,x.mvHG[1]-.45,x.mvHG[1]))
    kl=max(kF,kG*(1-kq))*av
    if kl>0:
        g=(a[x.iLab]+b[x.iLab])/2;p=st.xy((a[x.iLab][0],g[1],g[2]+.04))
        w=smooth(t,x.mvFG[0],x.mvFG[1]);d=np.array([-120,-96])*(1-w)+np.array([-70,46])*w
        q=(p[0]+d[0],p[1]+d[1]);o.leader(p,q,'full stop',size=32,k=seg(t,x.tFull-.05,x.tFull+.6),a=kl,side='l')
        o.text(q[0]-34,q[1]+32*.32+34,'end word',30,'hi',BLUE,kl,'r',k=seg(t,x.tEnd-.1,x.tEnd+.5),halo=5)
    # the wire: a pen from the collar on the full stop's gate wire, along the top, over the pulley on the tower head and down to the catch
    kw=max(kG,kH)*av
    if kw>0:
        cw=st.f['cords']['F.asW']['p'];P=[st.xy((1.32,.015,4.482))]+[st.xy(q) for q in cw]
        o.line(P,VERM,4.2,kw,k=seg(t,x.tPulls-.1,x.tBrake+.1))
        sh=st.xy(((a[x.iBL][0]+b[x.iBL][0])/2,-.17,b[x.iBL][2]-.04))
        w=kH;d=np.array([150,-70])*(1-w)+np.array([440,30])*w                            # the brake: lettered to its right, in the empty paper beside the tower
        o.leader(sh,(sh[0]+d[0],sh[1]+d[1]),'brake',size=32,k=seg(t,x.tBrake-.15,x.tBrake+.4),a=kw)
        o.ring(sh,16+28*kH,VERM,3,kw,seg(t,x.tStops+.15,x.tStops+.75),seed=3)
def trade(o,x,t):
    """the word for each idea, in blue under the heading, as it is named: turn, context, end word"""
    for s,t0,t1 in(('turn',x.tTurn-.1,x.dCD[0]+.4),('context',x.tCtx-.1,x.dEF[0]+.4),('end word',x.tEnd-.1,x.dur+9)):
        a=fade(t,t0,t1,.01,.35)
        if a>0:o.text(96,170,s,30,'hi',BLUE,a,k=ease((t-t0)/.7),halo=7)
