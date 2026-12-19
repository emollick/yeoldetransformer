# The shots, in order. Run by film.py (which has w, a, b, shot, two).  cam: [place x y z, aim x y z, lens mm, focus (0 = on the aim), f-number (0 = all sharp)]
ENV0=dict(moon=6.,sky=5.,skycam=.7,room=.8,table=2.5,exposure=.8,candle=1.,wax=1.,glow=.5,moondir=[-.842,.446,.305])
XV=lambda v:-.05+.22*v
C=24                                                                          # ticks in a turn of the machine
PHONE=[-2.128,-1.795,4.];PH_AT=dict(at=PHONE)
def jump(pairs):
    "machine time that runs in pieces: [(film t0, film t1, mt0, mt1), ...]"
    o=[]
    for t0,t1,m0,m1 in pairs:o+=[[t0,m0,'lin'],[t1,m1,'step']]
    return o
K=lambda s,mt,**o:dict(s=s,mt=mt,**({'o':o} if o else {}))
STILL=lambda s='main',c=11,t=16.4,**o:K(s,c*C+t,**o)
# =============================================================== 1. the question and the cup
Q0=w('01a','Is');typed=[Q0-.05,w('01a','Is',end=1),w('01a','the',2),w('01a','the',2)+.09,w('01a','tea'),w('01a','tea')+.07,w('01a','tea')+.15,w('01a','hot'),w('01a','hot')+.09,w('01a','hot')+.20]
send=b('01a')+.30;ans=[w('01b',x) for x in('Yes','you','can','see','steam','rising','from','the','tea')]
def dots(t0,t1):
    o=[];i=0
    while t0+i/8*.9<t1:o.append([t0+i/8*.9,f'a_d{i%8}']);i+=1
    return o
scr1=[[0,'a_t0']]+[[t,f'a_t{i}'] for i,t in enumerate(typed) if i]+[[send+i/24,f'a_s{i}'] for i in range(6)]+dots(send+.45,ans[0]-.12)+[[t,f'a_w{i+1}'] for i,t in enumerate(ans)]
shot('01a',0,[[0,[-2.505,-2.165,.872,-2.250,-1.62,.788,80,0,2.8],'oi'],[3.4,[-2.475,-2.23,.888,-2.25,-1.62,.803,66,0,2.8],'s'],[6.35,[-2.20,-2.31,.872,-2.165,-1.76,.798,58,0,2.8],'o'],[a('01b'),[-2.19,-2.28,.868,-2.16,-1.76,.796,58,0,2.8]]],STILL(c=0,t=.3,tea=1.3),
  fo=[[0,[-2.245,-1.63,.79]],[3.9,[-2.245,-1.63,.79]],[5.9,[-2.128,-1.79,.79]]],p=dict(phone=dict(PH_AT,pic=scr1)),env=dict(table=2.2))
shot('01b',a('01b')-.15,two(a('01b')-.15,a('01c'),[-2.155,-2.105,.842,-2.128,-1.79,.800,56,0,3.2],[-2.150,-2.085,.840,-2.128,-1.79,.802,56,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.3),p=dict(phone=dict(PH_AT,pic=scr1)))
ph=[-2.128,-1.79,.80];cu=[-2.245,-1.63,.80]
shot('01c',a('01c')-.2,two(a('01c')-.2,a('02a')-.3,[-2.30,-2.30,.90,-2.195,-1.70,.815,56,0,2.4],[-2.255,-2.27,.885,-2.20,-1.70,.815,56,0,2.4],'lin'),STILL(c=0,t=.3,tea=1.3),
  fo=[[a('01c'),cu],[w('01c','But')-.1,cu],[w('01c','only'),ph],[w('01c','seen')-.2,ph],[w('01c','cup'),cu]],p=dict(phone=dict(PH_AT,pic='a_w9')))
# =============================================================== 2. a hundred answers
T2=a('02a')-.3;NM=dict(moon=7.,table=.6)
CL=lambda x,y,w=60.,**o:dict(p=[x-.45,y-.85,1.9],a=[x,y,0],w=w,deg=13,r=.05,**o)                    # a lamp for one card
def card(s,k):
    i,j=(k//7,k%7) if s=='fact' else (k%10,k//10);cx,cy=dict(sol=(-1.25,-5.),gap=(1.72,-5.),fact=(-1.25,-5.))[s]
    return (cx+(i-3.5)*.262,cy+(3-j)*.205) if s=='fact' else (cx+(i-4.5)*.262,cy+(4.5-j)*.205)
BIG=[dict(n='man',f='sol_14.jpg',s='sol',k=14),dict(n='cat',f='sol_92.jpg',s='sol',k=92)]
POOL=lambda x=-1.25,k=1.,lv=1.:dict(p=[x-.6,-6.6,5.6],a=[x,-5.,0],w=330.*k,deg=36,r=.10,lv=lv)
shot('02a',T2,two(T2,w('02a','tea\'s'),[-1.55,-7.45,1.15,-1.2,-4.75,.10,30,0,0],[-1.35,-7.00,1.45,-1.2,-4.95,.0,30,0,0],'oi'),STILL(c=0,t=.3),p=dict(cards=[dict(s='sol',mode='fall',t0=T2+.15,dt=.034,dur=.95)]),sp=[POOL()],env=NM)
t=w('02a','tea\'s');t9=w('02a','This')
shot('02b',t,two(t,t9,[-2.55,-5.62,.50,-2.17,-4.98,0,36,0,4],[-1.30,-5.56,.47,-.92,-4.92,0,36,0,4],'lin'),STILL(c=0,t=.3),p=dict(cards=[dict(s='sol')]),sp=[POOL()],env=NM)
x,y=card('sol',14)
shot('02c',t9-.1,two(t9-.1,w('02a','And',3),[x+.03,y-.27,.43,x+.004,y-.004,0,50,0,5.6],[x+.02,y-.25,.40,x+.004,y-.002,0,50,0,5.6],'lin'),STILL(c=0,t=.3),p=dict(cards=[dict(s='sol')],big=BIG),sp=[POOL(k=.6),CL(x,y)],env=NM)
x,y=card('sol',92)
shot('02d',w('02a','And',3)-.05,two(w('02a','And',3)-.05,a('02b')-.3,[x-.03,y-.27,.43,x+.002,y-.004,0,50,0,5.6],[x-.02,y-.25,.40,x+.002,y-.002,0,50,0,5.6],'lin'),STILL(c=0,t=.3),p=dict(cards=[dict(s='sol')],big=BIG),sp=[POOL(k=.6),CL(x,y)],env=NM)
shot('02e',a('02b')-.3,[[a('02b')-.3,[-1.75,-6.55,.62,-1.70,-5.75,0,30,0,0],'io'],[a('03a')-.4,[-1.25,-8.9,2.0,-.75,-1.5,1.85,27,0,0]]],STILL(c=0,t=.3),p=dict(cards=[dict(s='sol')],big=BIG),sp=[POOL(lv=[[a('02b')+1,1.],[a('03a')-.8,.55]])],env=dict(NM,moon=[[a('02b'),7.],[a('03a')-1,11.]],table=1.6))
# =============================================================== 3. inside: numbers; then the machine
t=a('03a')-.4;t9=w('03a','So')-.1;num=[]
k0=w('03a','numbers')-.35;i=0
while k0+i/12<t9+.2:num.append([k0+i/12,f'num/n{i%48:02d}.jpg']);i+=1
shot('03a',t,two(t,t9,[-2.15,-2.10,.842,-2.128,-1.79,.800,56,0,3.2],[-2.135,-1.985,.824,-2.128,-1.79,.803,56,0,3.2],'i'),STILL(c=0,t=.3,tea=1.2),p=dict(phone=dict(PH_AT,pic=[[0,'a_w9']]+num,glow=[[k0-.1,2.2],[k0+.3,3.2]])))
L0=snap(t9+.40,.5);on=lambda t,v=1.,d=.22:[[t,0.],[t+d,v]]
WIDE=[-1.2,-12.4,1.55,.15,0,3.05,25,0,0]
shot('03b',t9,[[t9,WIDE,'lin'],[a('03b')+.1,[-1.05,-11.7,1.55,.15,0,3.0,25,0,0]]],K('main',[[t9,0.,'lin'],[a('03b'),2.6]]),p=dict(cards=[dict(s='sol')]),lv=dict(carousel=on(L0,.62),attention=on(L0+BEAT,.5),wall1=on(L0+2*BEAT,.55),wall2=on(L0+3*BEAT,.62),rods=on(L0+4*BEAT,.5),tower=on(L0+5*BEAT,.8)),env=dict(table=1.6,moon=7.))
ON=dict(carousel=.6,attention=.6,wall1=.55,wall2=.6,rods=.5,tower=.8)
t=a('03b')+.1;t9=w('03b','This')-.12
shot('03c',t,two(t,t9,[-8.0,-5.4,1.7,-2.6,0,2.05,27,0,0],[-7.7,-4.75,1.75,-2.6,0,2.05,27,0,0],'lin'),K('main',turn(t,t9,2.6,.5)),lv=ON,env=dict(moon=7.))
t=t9;t9=w('03b','made')-.02
shot('03d',t,two(t,t9,[2.9,-3.6,2.2,1.6,0,2.2,30,0,0],[2.5,-3.4,2.2,1.4,0,2.2,30,0,0],'lin'),K('main',turn(t,t9,5*C+9.,1)),lv=ON)
t=t9;t9=w('03b','and',1)+.04
shot('03e',t,two(t,t9,[4.95,-1.75,1.40,5.60,-.42,1.27,42,0,5],[5.0,-1.68,1.38,5.60,-.42,1.27,42,0,5],'lin'),K('main',turn(t,t9,5*C+4.,2)),lv=ON,sp=[dict(p=[4.3,-2.6,3.0],a=[5.6,-.42,1.3],w=60,deg=34)])
t=t9;t9=w('03b','and',2)+.05
shot('03f',t,two(t,t9,[-2.15,-.95,2.98,-1.80,-.03,2.78,42,0,4],[-2.05,-.95,2.98,-1.70,-.03,2.78,42,0,4],'lin'),K('main',turn(t,t9,5*C+9.2,1)),lv=ON)
t=t9;t9=w('03b','and',3)+.1
shot('03g',t,two(t,t9,[.9,-1.25,1.75,2.2,0,1.62,34,0,4],[1.02,-1.25,1.72,2.3,0,1.6,34,0,4],'lin'),K('main',turn(t,t9,5*C+9.2,1)),lv=ON)
t=t9;t9=w('03b','It\'s',1)-.15
shot('03h',t,two(t,t9,[5.35,-2.5,2.5,6.2,.4,2.45,36,0,0],[5.35,-2.5,1.75,6.2,.4,1.9,36,0,0],'oi'),K('main',turn(t,t9,5*C+4.,2)),lv=dict(ON,tower=1.3))
t=t9;t9=a('03c')-.3
shot('03i',t,[[t,[4.9,-3.9,2.5,3.4,0,2.75,30,0,0],'oi'],[t9,[-3.9,-4.3,1.85,-3.7,0,1.95,30,0,0]]],K('main',turn(t,t9,6.6,.5)),lv=ON)
t=t9;t9=w('03c','and',2)-.1
shot('03j',t,two(t,t9,[-1.2,-2.5,2.0,-1.75,0,2.15,33,0,0],[-1.55,-2.0,2.1,-1.8,0,2.2,33,0,0],'lin'),K('main',turn(t,t9,5*C+9.,.5)),lv=ON)
t=t9;t9=w('03c','So')-.1
shot('03k',t,two(t,t9,[.55,-2.25,4.78,1.15,0,4.72,38,0,0],[2.05,-2.25,4.78,2.65,0,4.72,38,0,0],'lin'),STILL(c=0,t=.3),lv=dict(ON,rods=.9))
t=t9;t9=a('04a')-1.9;q=(b('03c')-t)/6
shot('03l',t,two(t,t9,[-.6,-9.6,1.7,-.05,0,2.45,27,0,0],[-.5,-9.1,1.7,-.05,0,2.45,27,0,0],'lin'),K('main',[[t,0.,'lin'],[t9,.3]]),lv=dict(carousel=[[t,.75],[t+q,.75],[t+2*q,.25]],attention=[[t+.7*q,.15],[t+1.5*q,.9],[t+2.6*q,.2]],wall1=[[t+1.7*q,.12],[t+2.6*q,.8],[t+3.6*q,.2]],wall2=[[t+2.7*q,.12],[t+3.7*q,.9],[t+4.6*q,.25]],rods=[[t+3.7*q,.12],[t+4.8*q,1.1]],tower=.3),env=dict(moon=7.))
# =============================================================== 4. the question goes in; one word after another comes out
t=t9;t9=w('04a','Every')-.12
shot('04a',t,two(t,t9,[2.42,-1.86,1.10,1.93,-.70,.555,46,0,4],[2.36,-1.72,1.04,1.93,-.70,.555,46,0,4],'lin'),K('main',[[t,2*C+16.9,'lin'],[a('04a')+.55,2*C+17.3],[a('04a')+1.35,2*C+17.95],[t9,2*C+18.2]]),lv=dict(ON,wall2=.4),sp=[dict(p=[1.2,-2.6,3.0],a=[1.95,-.75,.5],w=50,deg=30)])
t=t9;t9=w('04a','and')-.08
shot('04b',t,two(t,t9,[2.50,-1.80,4.72,1.98,.10,4.66,46,0,4],[2.36,-1.72,4.72,1.94,.10,4.60,46,0,4],'lin'),K('main',[[t,2*C+18.2,'lin'],[t+.5,2*C+18.34],[t+1.35,2*C+18.72],[t9,2*C+18.86]]),lv=dict(ON,rods=.8),sp=[dict(p=[1.0,-2.6,5.9],a=[1.9,.1,4.6],w=70,deg=30)])
t=t9;t9=w('04a','and',2)-.1
shot('04c',t,[[t,[.22,-1.10,.10,0,0,0,50,0,0]],[t9,[.48,-1.50,.10,0,0,0,42,0,0]]],K('main',[[t,2*C+18.9,'lin'],[t9,2*C+20.62]]),follow='E.tab.9.0',lv=dict(ON,rods=1.),sp=[dict(p=[-1.0,-2.0,1.5],a=[0,0,0],w=60,deg=34,rel=1),dict(p=[1.3,-1.6,.5],a=[0,0,0],w=14,deg=34,rel=1)])
DROP=[-4.955,1.70,1.93,-4.522,.14,1.292,69,0,0];DROP2=[-4.925,1.63,1.89,-4.520,.14,1.290,69,0,0];BACK=dict(p=[-5.7,2.7,4.0],a=[-4.55,.15,1.3],w=150,deg=20);FRONT=dict(p=[-3.7,2.6,2.0],a=[-4.515,.15,1.28],w=26,deg=16,r=.12)
t=t9;t9=w('04a','Is',2)-.12
shot('04d',t,two(t,t9,[-5.42,1.86,2.40,-4.60,.12,1.55,44,0,0],DROP,'oi'),K('main',[[t,2*C+20.72,'lin'],[w('04a','ring')-.08,2*C+21.24],[w('04a','ring')+.12,2*C+21.46],[t9,2*C+22.3]]),sp=[BACK,FRONT],lv=dict(carousel=.3))
TD=dict(IS=20.76,THE=20.81,TEA=21.24,HOT=21.66,GREAT=20.92,QUESTION=20.97,EGG=21.61,PERHAPS=21.18,HUNGRY=21.93,MOON=21.34,ROUND=21.82,NOT=21.13,TRAIN=21.40,LATE=21.72);TD['?']=20.87;TD['!']=21.03;TD['.']=21.08
def beats(L,speed,u=.25):
    "the words moved by a few hundredths of a second, so that every tablet lands on a sixteenth"
    o=[];last=-9;x=.02+(.20*speed-.02)*.905
    for t,*q in L:
        g=max(snap(t+x,u),last+BEAT*u);last=g;o.append((g-x,*q))
    return o
def drops(L,lead=.12,hold=22.4,speed=1.,pre=None):
    """machine time for tablets that fall into the ring on the spoken word: L = [(film time of the word, cycle, word), ...], one after the other.
    The tablet before stays in the picture for a little more than half of the way from landing to landing, however fast the words come; the jump to the next one lies between two pictures. Short of time, the waiting before the fall is cut first.
    Before the jump the ring turns on by one place (its movement lies between ticks 23.05 and 23.45), as it does in the machine: 2 to 5 pictures. Where the words come faster than that it is left out; the ring looks the same after every place, so only the tablets change. A turn that leaves a slot empty (session 'gap') brings the empty slot forward, where it stands for a moment, and takes it on again.
    pre = (film time, turn before): what the ring shows until the first one falls"""
    L=beats(L,speed);x=.02+(.20*speed-.02)*.905;g=[q[0]+x for q in L];o=[];fl=lambda v:math.floor(v*FPS+1e-6)/FPS
    S_=[fl(g[0]-lead-x)]+[fl(max(q-lead-x,min(q-.03,math.ceil((q-.45*(q-p))*FPS-.3)/FPS))) for p,q in zip(g,g[1:])]
    for i,(p,q) in enumerate(zip(g,g[1:])):
        if L[i+1][1]-L[i][1]==2 and q-p>1.:S_[i+1]=fl(q-x-.06)
    ON_={2:(.11,.33),3:(.10,.345),4:(.08,.37),5:(.06,.40)};on=lambda n,c,k:[[n-k/FPS,c*C+23+ON_[k][0],'lin'],[n-.001,c*C+23+ON_[k][1],'step']]                                    # the ring turns on by one place in k pictures, up to the film time n
    if pre:
        t0,c=pre;S_[0]=max(S_[0],t0)
        if L[0][1]==0:o+=[[t0,19.5,'step']]                                                               # an empty ring before the first word
        elif S_[0]-t0>.5:o+=[[t0,c*C+hold,'step']]+on(S_[0],c,5)
        else:o+=[[t0,c*C+23.6,'step']]
    for i,(_,c,wd) in enumerate(L):
        d=TD[wd];T=g[i]-S_[i];y=x if i==0 else min(x,.8*T);t=g[i]-y;r=y/x;e=t+.20*speed*r;last=i+1==len(L);n=t+3. if last else S_[i+1];G=0. if last else g[i+1]-g[i];sk=0 if last else L[i+1][1]-c-1
        k=0 if G<.43 or sk>1 or (sk==1 and G<1.) else 4 if sk else 2 if G<.55 else 3 if G<.70 else 4 if G<1. else 5
        n1=n if sk==0 or not k else fl(g[i]+snap(.36*G,.25)+.03);v=lambda u:c*C+min(hold,d+.23+(u-e)*.5)
        o+=[[S_[i],c*C+d-.10,'lin'],[t+.02*r,c*C+d+.02,'lin'],[e,c*C+d+.23,'lin']]+([[max(e+.002,n-.001),v(n),'step']] if not k else [[n1-k/FPS-.001,v(n1-k/FPS),'step']]+on(n1,c,k)+([[n1,(c+1)*C+22.4,'step']]+on(n,c+1,k) if n1<n else []))
    return o
L=[(w('04a','Is',2),0,'IS'),(w('04a','the',4),1,'THE'),(w('04a','tea',2),2,'TEA'),(w('04a','hot'),3,'HOT'),(w('04a','question'),4,'?')]
t=t9;t9=a('04b')-.2
shot('04e',t,two(t,t9,DROP,DROP2,'lin'),K('main',drops(L)),sp=[BACK,FRONT],lv=dict(carousel=.4))
RING=[-6.95,-1.30,2.02,-5.80,.22,1.26,35,0,0]
slot=lambda an,r=.785:(-5.3+r*math.cos(math.radians(an)),.15+r*math.sin(math.radians(an)))
WL=lambda an,lv=1.,w=700.:dict(p=[-7.5,-1.2,3.4],a=[*slot(an),1.24],w=w,deg=8,r=.04,lv=lv)          # a lamp for the word that stands at this angle
t=t9;t9=w('04b','works')-.1
shot('04f',t,two(t,t9,RING,[-6.86,-1.22,1.98,-5.80,.22,1.26,35,0,0],'lin'),K('main',[[t,5*C+.2,'lin']]+turn(w('04b','it',1)+.95,t9,5*C+.75,2)),lv=dict(carousel=.9,attention=.4))
t=t9;t9=w('04b','and')-.05
shot('04g',t,two(t,t9,[-.55,-3.3,3.3,.95,0,3.55,29,0,0],[-.35,-3.2,3.4,1.05,0,3.6,29,0,0],'lin'),K('main',turn(t,t9,5*C+17.5-2/BEAT*(snap(t9-.22,.5)-t),2)),lv=dict(ON,wall2=.7,rods=.8))
t=t9;t9=w('04b','Then')-.1
shot('04h',t,two(t,t9,DROP,DROP2,'lin'),K('main',drops([(w('04b','Great'),5,'GREAT')],lead=1.2)),sp=[BACK,FRONT],lv=dict(carousel=.3))
t=t9;t9=w('04b','Question')-.75
shot('04i',t,two(t,t9,[-6.98,-1.05,2.02,-5.82,.26,1.26,36,0,0],[-6.90,-1.00,1.98,-5.82,.26,1.26,36,0,0],'lin'),K('main',turn(t,t9,6*C+2.4,2)),lv=dict(carousel=.9,attention=.4))
t=t9;t9=a('04c')-.35
shot('04j',t,two(t,t9,DROP,DROP2,'lin'),K('main',drops([(w('04b','Question'),6,'QUESTION')],lead=.75)),sp=[BACK,FRONT],lv=dict(carousel=.3))
t=t9;t9=a('04d')-.35;q=[a('04c')+.1+i*(b('04c')-a('04c')-.5)/8 for i in range(9)]
shot('04k',t,two(t,t9,[-2.158,-2.105,.842,-2.128,-1.79,.800,56,0,3.2],[-2.150,-2.06,.838,-2.128,-1.79,.803,56,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.),p=dict(phone=dict(PH_AT,pic=dots(t-.2,q[0])+[[x,f'a_w{i+1}'] for i,x in enumerate(q)])))
L=[(a('04d')+.25,7,'!'),(w('04d','the'),8,'THE'),(w('04d','tea'),9,'TEA'),(w('04d','is'),10,'IS')]
t=t9;t9=w('04d','and')-.1
shot('04l',t,two(t,t9,DROP,DROP2,'lin'),K('main',drops(L)),sp=[BACK,FRONT],lv=dict(carousel=.3))
t=t9;t9=a('05a')-.4
shot('04m',t,two(t,t9,[-5.55,-2.05,2.02,-4.92,-.12,1.27,36,0,0],[-4.98,-1.62,1.80,-4.66,-.16,1.285,42,0,0],'oi'),K('main',[[t,10*C+22.6,'lin'],[t+1.,11*C+0.,'lin'],[t9,11*C+.25]]),lv=dict(carousel=.95,attention=.4))
# =============================================================== 5. what a word is in here
t=t9;t9=w('05a','So')-.12
shot('05a',t,two(t,t9,[-5.12,-.98,1.68,-4.585,-.14,1.385,50,0,5.6],[-5.07,-.92,1.66,-4.58,-.14,1.38,50,0,5.6],'lin'),K('main',[[t,11*C+9.36,'lin'],[w('05a','All')-.1,11*C+9.44],[w('05a','high'),11*C+9.548],[t9,11*C+9.57]]),lv=dict(carousel=.5),sp=[dict(p=[-6.3,-2.2,3.2],a=[-4.6,-.1,1.35],w=90,deg=24)])
t=t9;t9=a('06a')-.45;HANG=[-1.25,-3.62,1.62]
shot('05b',t,two(t,t9,[-1.36,-4.32,1.66,-1.245,-3.62,1.618,52,0,4],[-1.20,-4.30,1.645,-1.245,-3.62,1.618,52,0,4],'lin'),STILL(c=0,t=.3),p=dict(tab=[dict(o='P.is',v=0,at=[[t,[*HANG,0,0,-9]],[t9,[*HANG,0,0,5]]])],hang=[HANG]),lv=dict(ON,wall1=.35,wall2=.25,rods=.2,carousel=.3),sp=[dict(p=[-2.3,-4.7,2.7],a=HANG,w=26,deg=20,r=.06),dict(p=[-.2,-2.7,2.3],a=HANG,w=18,deg=22,c='cool',r=.05),dict(p=[-1.5,-5.4,1.2],a=HANG,w=9,deg=20,r=.15)],env=dict(room=.5))
# =============================================================== 6. attention
HEAD=[-4.63,-1.31,1.63,-4.578,-.14,1.280,50,0,6]
t=t9;t9=w('06a','You\'d')-.15
shot('06a',t,two(t,t9,[-4.715,-1.27,1.57,-4.565,-.14,1.262,52,0,5],[-4.70,-1.17,1.54,-4.562,-.14,1.262,52,0,5],'lin'),K('main',[[t,11*C+.02,'lin'],[t9,11*C+.36]]),lv=dict(carousel=.8),sp=[dict(p=[-5.2,-2.6,2.9],a=[-4.58,-.14,1.27],w=34,deg=13)])
t=t9;t9=a('06b')-.3
shot('06b',t,two(t,t9,[-6.90,-.98,2.02,-5.82,.34,1.26,36,0,0],[-6.95,-.80,2.02,-5.90,.42,1.26,39,0,0],'lin'),K('main',[[t,11*C+.36,'lin'],[t9,11*C+.40]]),lv=dict(carousel=.6),sp=[dict(p=[-7.6,-1.6,3.6],a=[-5.95,.45,1.25],w=150,deg=20,lv=[[w('06a','back')-.5,.1],[w('06a','question')-.1,1.]])])
t=t9;t9=w('06b','The',2)-.15
shot('06c',t,two(t,t9,[-4.46,-1.28,1.03,-4.568,-.14,1.130,52,0,5],[-4.44,-1.16,1.04,-4.568,-.14,1.134,54,0,5],'lin'),K('main',[[t,11*C+.40,'lin'],[w('06b','say'),11*C+.60],[t9,11*C+.66]]),lv=dict(carousel=.3,attention=.5),sp=[dict(p=[-3.9,-2.3,1.15],a=[-4.57,-.14,1.17],w=22,deg=15),dict(p=[-4.75,-1.5,.62],a=[-4.57,-.14,1.12],w=4,deg=18)])
t=t9;t9=w('06b','I\'ve')-.15
t0=round(t*24)/24;E_=snap(t9);h2,h3=E_-7*BEAT,E_-4*BEAT                       # the pins fall on THE with the cut and stay there while the camera goes up to the three levers; then, while the voice waits (tl.py, HOLD), TEA comes under them and three beats later HOT
shot('06d',t,path([(t,[-4.26,-2.02,1.80,-4.09,-.35,1.455,33,0,0]),(t+1.9,[-4.23,-2.00,1.79,-4.06,-.36,1.455,33,0,0]),(t+3.5,[-3.61,-1.80,1.56,-3.57,-.60,1.428,34,0,0]),(t9,[-3.57,-1.68,1.53,-3.56,-.60,1.426,34,0,0])]),K('main',[[t0,11*C+7.497,'lin'],[t0+.05,11*C+7.55,'lin'],[t0+.12,11*C+7.56,'lin'],[h2-BEAT,11*C+7.86,'lin'],[h2,11*C+8.5,'lin'],[h2+.02,11*C+8.51,'lin'],[h2+.10,11*C+8.56,'lin'],[h3-BEAT,11*C+8.86,'lin'],[h3,11*C+9.5,'lin'],[h3+.02,11*C+9.51,'lin'],[h3+.10,11*C+9.56,'lin'],[t9,11*C+9.86]]),lv=dict(carousel=.8,attention=.6),sp=[dict(p=[-5.2,-2.6,2.9],a=[-4.58,-.14,1.27],w=34,deg=13),dict(p=[-4.7,-2.4,2.3],a=[-3.62,-.6,1.45],w=26,deg=26)])
t=t9;t9=a('06c')-.3;DIM=dict(moon=4.,room=.45,exposure=.95)
shot('06e',t,two(t,t9,[-7.05,-1.55,2.22,-5.45,.12,1.30,34,0,0],[-6.98,-1.38,2.15,-5.52,.15,1.30,34,0,0],'lin'),K('main',turn(t,t9,11*C+16.75-2/BEAT*(t9-t),2)),p=dict(bulbs='w'),lv=dict(carousel=.22),env=DIM)
t=t9;t9=a('06d')-.3;th=[-5.855,.705,1.30];ho=[-6.085,.15,1.30];te=[-4.745,-.405,1.30]
shot('06f',t,[[t,[-6.98,-.50,2.12,-5.95,.50,1.25,46,0,8]],[w('06c','Hot')-.55,[-6.98,-.54,2.11,-5.95,.48,1.25,46,0,8],'s'],[w('06c','Hot')+.1,[-6.96,-.62,2.06,-6.00,.34,1.25,46,0,8],'lin'],[t9,[-6.94,-.64,2.05,-6.00,.34,1.25,46,0,8]]],K('main',11*C+16.62),fo=[[w('06c','Hot')-.5,th],[w('06c','Hot')+.05,ho],[w('06c','tea')-.3,ho],[w('06c','tea')+.05,[-6.025,.45,1.3]]],p=dict(bulbs='w'),lv=dict(carousel=.2),env=DIM)
t=t9;t9=w('06d','disc',end=1)-.04                                             # the voice waits here (tl.py, HOLD) while the camera goes down
# 06g and 06g2 are one move of one camera: a single path, softened as a whole and then handed out to the two shots (softened one by one they do not meet: the wheel jumped by 90 dots)
u,u9=t9,w('06d','paper')-.39
ONE=path([(t,[-3.50,-1.05,2.36,-3.37,-.1,2.185,50,0,0]),(u,[-3.47,-.95,2.34,-3.37,-.1,2.185,50,0,0]),(u+.12,[-3.473,-.955,2.335,-3.372,-.1,2.18,49.8,0,0]),(u+1.33,[-3.68,-1.42,1.68,-3.50,-.18,1.36,42,0,0]),(u+2.62,[-3.98,-1.72,.96,-3.675,-.3,.450,35,0,0]),(u+3.2,[-3.98,-1.715,.955,-3.675,-.3,.445,35,0,0]),(u9,[-3.93,-1.65,.93,-3.670,-.3,.437,35.3,0,0])])
piece=lambda a_,b_:[k for k in ONE if a_-.13<k[0]<b_+.13]
shot('06g',t,piece(t,t9),K('main',[[t,11*C+7.35,'lin'],[snap(t+.17),11*C+7.5],[snap(w('06d','fits')+.05,1),11*C+8.5],[snap(w('06d','out'),1),11*C+9.43],[snap(w('06d','out'),1)+BEAT,11*C+9.5],[w('06d','sits'),11*C+9.53],[t9-.10,11*C+9.883],[t9,11*C+9.884]]),lv=dict(attention=1.),sp=[dict(p=[-4.3,-2.2,3.3],a=[-3.4,-.1,2.2],w=40,deg=24),dict(p=[-4.4,-2.8,1.9],a=[-3.7,-.3,.4],w=60,deg=34,lv=0.)])
# without a cut: down along that wheel's shaft to the four small discs it drives. Where neither the wheel nor the dials are in the picture the machine goes back to the moment before the disc turns (between ticks 9.55 and 9.88
# nothing else moves), so the same turn is seen once more: the numbers of HOT go into the four sums
t=t9;t9=w('06d','paper')-.39;J_=round((t+.83)*24)/24                   # between .67 and 1.0 s of the ride nothing in the picture stands anywhere else at the two moments
shot('06g2',t,piece(t,t9),
  K('main',[[t,11*C+9.884,'step'],[J_,11*C+9.555,'lin'],[w('06d','numbers')+.05,11*C+9.57],[w('06d','in',1)+.92,11*C+9.876],[t9,11*C+9.884]]),lv=dict(attention=1.,wall1=[[t+.9,0.],[t+2.5,.3]]),
  sp=[dict(p=[-4.3,-2.2,3.3],a=[-3.4,-.1,2.2],w=40,deg=24,lv=[[t+.7,1.],[t+2.5,.35]]),dict(p=[-4.4,-2.8,1.9],a=[-3.7,-.3,.4],w=60,deg=34,lv=[[t+.4,0.],[t+2.0,1.]])])
t=t9;t9=a('06e')-.35
shot('06h',t,path([(t,[-3.72,-3.12,1.84,-3.72,0,1.78,30,0,0]),(t+3.6,[-3.67,-2.80,1.98,-3.66,-.2,1.89,37,0,0]),(t9,[-3.65,-2.66,2.00,-3.65,-.2,1.915,38,0,0])]),K('main',turn(t,t9,11*C+16.6-.5/BEAT*(t9-t),.5)),lv=dict(attention=.55,carousel=.35),sp=[dict(p=[-4.9,-2.6,3.4],a=[-3.7,-.2,2.28],w=60,deg=24)],p=dict(bulbs='w'))
t=t9;t9=w('06e','the')-.12
shot('06i',t,two(t,t9,[-2.80,-.44,2.41,-3.35,-.12,2.175,42,0,0],[-2.83,-.45,2.40,-3.35,-.12,2.175,42,0,0],'lin'),K('tea0',11*C+.1,lift=[[w('06e','lift')-.05,0.],[w('06e','off')+.1,.034]]),lv=dict(attention=.45),sp=[dict(p=[-2.6,-1.9,3.2],a=[-3.36,-.1,2.18],w=24,deg=22)])
t=t9;t9=w('06e','Is')-.15
shot('06j',t,two(t,t9,[-4.35,-2.75,1.62,-4.05,0,1.32,28,0,0],[-4.25,-2.6,1.6,-4.0,0,1.32,28,0,0],'lin'),K('tea0',turn(t,t9,11*C+1.6,2),lift=.034),lv=dict(attention=.38,carousel=.6),p=dict(bulbs='w'))
A0=DROP
def answer(id,t,t9,s,L,lead=.07,speed=.7,a0=A0,**k):
    "tablets fall as the words are spoken: L = [(film time, cycle, word), ...]"
    p=dict(k.pop('p',{}));q=k.pop('o',{});shot(id,t,two(t,t9,a0,[a0[0]+.03,a0[1]-.07,a0[2]-.04,a0[3],a0[4],a0[5]-.002,a0[6],0,0],'lin'),K(s,drops(L,lead=lead,speed=speed,pre=(t,max(0,L[0][1]-1))),**q),sp=[BACK,FRONT],**{'lv':dict(carousel=.4),'p':p,**k})
t=t9;t9=w('06e','Is',3)-.15;y=lambda x,n=1:w('06e',x,n)
answer('06k',t,t9,'tea0',[(y('is'),0,'IS'),(y('the',2),1,'THE'),(y('tea'),2,'TEA'),(y('hot'),3,'HOT'),(y('hot')+.42,4,'?'),(y('the',3),8,'THE'),(y('egg'),9,'EGG'),(y('is',2),10,'IS'),(y('perhaps'),11,'PERHAPS'),(y('hungry'),12,'HUNGRY')],o=dict(lift=.034),p=dict(bulbs='w'))
t=t9;t9=w('06e','It')-.12
answer('06l',t,t9,'train0',[(y('is',3),0,'IS'),(y('the',4),1,'THE'),(y('train'),2,'TRAIN'),(y('late'),3,'LATE'),(y('late')+.42,4,'?'),(y('the',5),8,'THE'),(y('egg',2),9,'EGG'),(y('is',4),10,'IS'),(y('perhaps',2),11,'PERHAPS'),(y('hungry',2),12,'HUNGRY')],o=dict(lift=.034),p=dict(bulbs='w'))
t=t9;t9=a('07a')-.3
shot('06m',t,two(t,t9,[-6.55,-2.3,2.3,-5.1,.05,1.3,33,0,0],[-6.9,-2.6,2.4,-4.9,.05,1.4,30,0,0],'lin'),K('train0',13*C+16.6,lift=.034),p=dict(bulbs='w'),lv=dict(carousel=.7,attention=.5))
# =============================================================== 7. eight numbers, two walls, twenty-four rods
t=t9;t9=w('07a','At')-.1
shot('07a',t,two(t,t9,[-2.80,-.44,2.41,-3.35,-.12,2.175,42,0,0],[-2.83,-.45,2.40,-3.35,-.12,2.175,42,0,0],'lin'),K('main',[[t,11*C+1.2,'lin'],[t9,11*C+1.6]],lift=[[w('07a','put')-.05,.034],[w('07a','back')+.05,0.]]),lv=dict(attention=.45),sp=[dict(p=[-2.6,-1.9,3.2],a=[-3.36,-.1,2.18],w=24,deg=22)])
t=t9;t9=w('07a','They\'re')-.15
shot('07b',t,two(t,t9,[-3.86,-1.75,.98,-3.72,-.3,.46,34,0,0],[-3.74,-1.62,.95,-3.70,-.3,.46,34,0,0],'lin'),K('main',turn(t,t9,11*C+15.4-1/BEAT*(t9-t),1)),lv=dict(attention=1.,wall1=.3),sp=[dict(p=[-4.4,-2.8,1.9],a=[-3.7,-.3,.4],w=60,deg=34)])
t=t9;t9=a('07b')-.3
r1=snap(t+.3)                                                                 # pins on the last word but one: its numbers go in just after "They're", and the rods move
shot('07c',t,path([(t,[-2.93,-1.50,.68,-2.36,0,.42,29,0,0]),(t+1.25,[-2.88,-1.46,.68,-2.38,0,.42,29,0,0]),(t+2.45,[-2.56,-1.22,.66,-2.47,-.05,.46,33,0,0]),(t9-.45,[-2.50,-1.03,1.62,-2.45,0,1.64,36,0,0]),(t9,[-2.50,-1.01,1.65,-2.45,0,1.67,36,0,0])]),K('main',[[t,11*C+15.41,'lin'],[r1-.07,11*C+15.45,'lin'],[r1,11*C+15.5,'lin'],[r1+2*BEAT,11*C+16.5,'lin'],[r1+2*BEAT+.475,11*C+16.88,'lin'],[t9,11*C+16.885]]),lv=dict(wall1=.8),sp=[dict(p=[-3.2,-2.4,1.5],a=[-2.4,-.1,.40],w=95,deg=46)])
# one lever, one rod, one pulley: row 7, second column; first with the pulley out at the end, then halfway
u0=[.0,.0,.0,.0,.0,.0,.0,.0];U=lambda x:[0.,x,0.,0.,0.,0.,0.,0.]
t=t9;t9=w('07b','And',2)-.15;LX,LZ=-2.543,2.74;e1=w('07b','end');h1=w('07b','halfway');g1=w('07b','goes',2)
kk=[[a('07b')-.1,U(0.)],[w('07b','lever'),U(-1.)],[w('07b','there\'s'),U(-1.)],[w('07b','pulley'),U(0.)],[w('07b','it')-.1,U(0.)],[w('07b','far')+.1,U(-1.)],[w('07b','rod',2)+.1,U(-1.)],[w('07b','If',2)+.1,U(0.)],[w('07b','it',2)-.1,U(0.)],[w('07b','far',2)+.1,U(-1.)],[w('07b','So')+.4,U(-1.)],[w('07b','multiplying')+.3,U(0.)]]
shot('07d',t,two(t,t9,[LX+.13,-.72,LZ+.075,LX+.045,-.03,LZ+.030,55,0,5.6],[LX+.09,-.66,LZ+.065,LX+.045,-.03,LZ+.030,55,0,5.6],'lin'),K('main',11*C+17,u=kk,wt=[['W1',7,1,[[w('07b','If',2),1.],[w('07b','halfway')+.35,.5]]]]),lv=dict(wall1=.6),sp=[dict(p=[LX-.8,-1.9,LZ+1.0],a=[LX,0,LZ],w=16,deg=24)])
t=t9;t9=a('07c')-.3;UU=[.97,-.45,.60,-.53,-.86,.54,-.36,-.02]
A_,B_=[LX-.05,-1.05,LZ+.10,LX+.10,-.03,LZ+.04,40,0,5.6],[-.95,-1.15,LZ+.12,-.60,-.03,LZ+.06,40,0,5.6];go=lambda k:[p+(q-p)*k for p,q in zip(A_,B_)]
shot('07e',t,path([(t+(t9-.4-t)*x,go(.35*x+.65*x*x*(3-2*x))) for x in(0,.15,.3,.45,.6,.75,.87)]+[(t9-.12,go(.998)),(t9,go(1.))]),K('main',11*C+17,u=[[t,[x*.1 for x in UU]],[t+(t9-t)*.45,UU],[t+(t9-t)*.75,UU]]),lv=dict(wall1=.8))
t=t9;t9=a('07d')-.3
shot('07f',t,two(t,t9,[-1.72,-1.75,2.45,-1.72,0,2.35,30,0,0],[-1.66,-4.6,2.35,-1.60,0,2.35,30,0,0],'oi'),K('main',turn(t,t9,11*C+16.8-.5/BEAT*(t9-t),.5)),lv=dict(wall1=1.))
t=t9;t9=w('07d','Each')-.12
shot('07g',t,two(t,t9,[-.15,-2.7,3.1,-.95,0,2.35,33,0,0],[-.2,-2.3,2.9,-.85,0,2.38,33,0,0],'lin'),K('main',turn(t,t9,11*C+8.6,.5)),lv=dict(wall1=1.))
t=t9;t9=w('07d','The')-.12
shot('07h',t,two(t,t9,[-.68,-1.32,2.33,-.45,-.03,2.243,34,0,0],[-.62,-1.25,2.32,-.45,-.03,2.243,34,0,0],'lin'),K('main',turn(t,t9,11*C+16.7-1/BEAT*(t9-t),1)),lv=dict(wall1=.9))
# the second wall while HOT goes past the feelers (ticks 9.53 to 9.91, as in 06g): the catch of row 9 pulls its bar along, the bar tips a lever for every word, and the string of HOT lifts its rod from 28 to 113 mm
t=t9;t9=w('07d','with')-.12;ZB=.85+.27*9
shot('07i',t,[[t,[-.20,-1.72,ZB+.20,.02,0,ZB-.01,42,0,0],'io'],[t9,[.62,-1.72,ZB+.20,.90,0,ZB-.01,42,0,0]]],K('main',[[t,11*C+9.505,'lin'],[t+.4,11*C+9.53],[t9,11*C+9.90]]),lv=dict(wall1=.7,wall2=1.,rods=.5))
t=t9;t9=a('07e')-.3
shot('07i2',t,[[t,[3.28,-1.75,3.22,3.62,0,3.27,36,0,0],'io'],[t9-.35,[3.30,-2.0,4.20,3.64,0,4.03,36,0,0]]],K('main',[[t,11*C+9.53,'lin'],[t9-.25,11*C+9.91],[t9,11*C+9.93]]),lv=dict(wall2=1.,rods=.75))
t=t9;t9=a('07f')-.1;RL=lambda x,t,r=.1,k=1.,dx=-.35:dict(p=[x+dx,-2.9,3.78+r],a=[x,-.12,3.93+r],w=170.*k,deg=4.4,r=.02,blend=.4,lv=[[t-.25,0.],[t+.1,1.],[t+1.6,.45]])
shot('07j',t,[[t,[2.20,-3.75,3.85,2.45,0,3.52,32,0,0],'oi'],[w('07e','cheese'),[2.62,-2.95,4.02,2.70,0,3.84,37,0,0],'oi'],[t9,[2.68,-2.66,4.06,2.70,0,3.88,38,0,0]]],K('main',turn(t,w('07e','Here\'s')-.4,11*C+16.95-.5/BEAT*(w('07e','Here\'s')-.4-t),.5)+[[w('07e','Here\'s')-.3,11*C+17.02,'lin'],[w('07e','bar')-.10,11*C+17.155],[snap(w('07e','lands')+.04,.5),11*C+17.492],[t9,11*C+18.3]]),lv=dict(rods=.75,wall2=.4),sp=[RL(XV(14),w('07e','cheese'),-.099),RL(XV(8),w('07e','perhaps'),.105,dx=.6),RL(XV(17),w('07e','hot'),.143)])
t=t9;t9=w('07f','One')-.15
shot('07k',t,two(t,t9,DROP,DROP2,'lin'),K('main',drops([(w('07f','ring'),11,'HOT')],lead=.62)),sp=[BACK,FRONT],lv=dict(carousel=.3),p=dict(bulbs='w'))
t=t9;t9=w('07f','stop')-.25
shot('07l',t,two(t,t9,[-6.98,-1.30,2.10,-5.70,.18,1.28,35,0,0],[-6.94,-1.26,2.08,-5.70,.18,1.28,35,0,0],'lin'),K('main',turn(t,t9,12*C+4.6,4)),lv=dict(carousel=.55,attention=.5),p=dict(bulbs='w'))
t=t9;t9=a('08a')-1.1
shot('07m',t,[[t,DROP,'lin'],[w('07f','and')-.02,DROP2,'step'],[w('07f','and'),[-6.02,-1.52,2.02,-5.0,-.33,1.24,38,0,0],'lin'],[t9,[-5.86,-1.42,1.94,-4.96,-.33,1.24,38,0,0]]],K('main',drops([(w('07f','stop')+.05,12,'.')],lead=.3)),sp=[dict(BACK,lv=[[w('07f','and')-.01,1.,'step'],[w('07f','and'),0.]]),dict(FRONT,lv=[[w('07f','and')-.01,1.,'step'],[w('07f','and'),0.]])],lv=dict(carousel=[[w('07f','and')-.01,.4,'step'],[w('07f','and'),1.]]),p=dict(bulbs='w'))
# =============================================================== 8. where the numbers come from
END=12*C+22.3
t=t9;t9=w('08a','There\'s')-.12
shot('08a',t,[[t,[4.6,-2.9,2.4,1.3,0,2.3,27,0,0],'oi'],[t9,[3.7,-2.4,2.4,1.0,0,2.3,27,0,0]]],K('main',END),lv=dict(ON,wall1=.7,wall2=.8))
t=t9;t9=w('08a','and')-.02
shot('08b',t,two(t,t9,[-2.35,-.98,3.42,-1.95,-.03,3.24,42,0,4],[-1.75,-.98,3.42,-1.35,-.03,3.24,42,0,4],'lin'),K('main',END),lv=dict(wall1=.8))
t=t9;t9=a('08b')-.3
shot('08c',t,two(t,t9,[-4.74,-1.26,1.66,-4.62,-.25,1.30,50,0,8],[-4.71,-1.18,1.63,-4.62,-.25,1.30,50,0,8],'lin'),K('main',END),lv=dict(carousel=.8),sp=[dict(p=[-5.2,-2.6,2.9],a=[-4.62,-.24,1.30],w=36,deg=15)])
P1=[1.49,3.465];P2=[1.49,2.655];t=t9;t9=w('08b','twenty-two')-.35;z=P1[1]+.03
shot('08d',t,two(t,t9,[2.02,-.62,z+.06,1.478,-.03,z,50,0,6],[1.98,-.58,z+.05,1.478,-.03,z,50,0,6],'lin'),K('main',END,wt=[['W2',7,10,[[w('08b','push')-.05,.77],[w('08b','middle')+.2,0.]]]]),lv=dict(wall2=.9),sp=[dict(p=[.9,-1.9,z+.8],a=[1.48,0,z],w=14,deg=24)])
CH=[2,5,6,8,13,14,15,19,24,26,27,29,31,34,35,36,37,40,42,48,51,54]
t=t9;t9=w('08b','If',2)-.15;q=w('08b','twenty-two')
shot('08e',t,two(t,t9,[-1.55,-6.75,1.55,-1.28,-5.08,0,30,0,0],[-1.45,-6.62,1.50,-1.27,-5.07,0,30,0,0],'lin'),K('main',END),p=dict(cards=[dict(s='fact',mode='turn',which=CH,t0=q-.05,spread=1.0,dur=.62)]),sp=[POOL()],env=NM)
t=t9;t9=w('08b','none')-.3;z=P2[1]+.02
shot('08f',t,two(t,t9,[1.72,-.86,z+.07,1.475,-.03,z,52,0,5],[1.69,-.78,z+.06,1.475,-.03,z,52,0,5],'lin'),K('main',END,wt=[['W2',7,10,[[0,.77]]],['W2',7,7,[[w('08b','that')-.1,.53],[w('08b','one')+.15,0.]]]]),lv=dict(wall2=.9),sp=[dict(p=[.9,-1.9,z+.8],a=[1.48,0,z],w=14,deg=24)])
t=t9;t9=a('08c')-.35
shot('08g',t,two(t,t9,[-1.05,-6.68,1.5,-1.22,-5.08,0,30,0,0],[-1.10,-6.60,1.47,-1.23,-5.07,0,30,0,0],'lin'),K('main',END),p=dict(cards=[dict(s='fact')]),sp=[POOL()],env=NM)
t=t9;t9=w('08c','and',2)-.05
shot('08h',t,two(t,t9,[-2.75,-1.75,2.75,-1.9,0,2.5,30,0,0],[-2.35,-1.75,2.70,-1.6,0,2.5,30,0,0],'lin'),K('train',0.,round=[[w('08c','started')-.1,800.],[w('08c','random')+.35,0.]]),lv=dict(wall1=1.),p=dict(tabs='r0'))
t=t9;t9=w('08c','till')-.05;r=w('08c','round')
r=snap(r+.07);answer('08i',t,t9,'r0',[(r-.092+BEAT*.25*n,5+i,'ROUND') for i,n in enumerate((0,2,4,5,6,7,8,9,10))],lead=.06,speed=.5,p=dict(tabs='r0'))
t=t9;t9=a('08c2')-.3
shot('08j',t,two(t,t9,[-6.7,-2.45,2.45,-5.15,.05,1.28,33,0,0],[-6.55,-2.35,2.35,-5.15,.05,1.28,33,0,0],'lin'),K('r0',15*C+22.5),lv=dict(carousel=.8),p=dict(tabs='r0'))
# the training: a plate covers the rest of the sentence
def cardxy(px,py):x,y=card('fact',0);return (x+(px/900-.5)*.210,y+(.5-py/634)*.148)
PL_=lambda left:[cardxy(left,285)[0]+.0595,cardxy(left,285)[1],.0024]
t=t9;t9=w('08c2','After')-.2;cx,cy=cardxy(470,250);g=w('08c2','guess')
shot('08k',t,two(t,t9,[cx-.01,cy-.235,.335,cx+.012,cy+.004,0,50,0,8],[cx+.012,cy-.215,.315,cx+.022,cy+.004,0,50,0,8],'lin'),K('main',END),p=dict(cards=[dict(s='fact')],big=[dict(n='q0',f='fact_0.jpg',s='fact',k=0)],plate=[[t,PL_(243)],[t+1.15,PL_(243)],[t+1.45,PL_(420)],[t+2.35,PL_(420)],[t+2.65,PL_(514)]]),sp=[dict(POOL(),lv=.6),dict(p=[cx-.9,cy-.5,1.5],a=[cx,cy,0],w=10,deg=24,r=.05)],env=NM)
def rounds(t0,t1,r0,r1,n,e=.45):
    "n steps of the training between t0 and t1; each step is a quick movement and a rest"
    o=[[t0,float(r0)]];g=snap(t0+.12,.5);n=max(1,int((t1-g)/BEAT+.35))              # one step a beat
    for i in range(n):a_=g+BEAT*i;o+=[[a_,r0+(r1-r0)*i/n],[a_+BEAT*e,r0+(r1-r0)*(i+1)/n]]
    return [q for i,q in enumerate(o) if i==0 or q[0]>o[i-1][0]]
t=t9;t9=w('08c2','and',2)-.1
shot('08l',t,two(t,t9,[1.86,-.98,2.84,1.38,-.03,2.70,44,0,4],[1.72,-.92,2.82,1.30,-.03,2.70,44,0,4],'lin'),K('train',0.,round=rounds(t+.5,t9,0,12,6)),lv=dict(wall2=.9),sp=[dict(p=[.7,-1.9,3.4],a=[1.3,0,2.7],w=16,deg=30)])
t=t9;t9=w('08c2','whichever')-.15;q=[[t,12]]+[[snap(t+.1,.5)+i*BEAT/2,12+(i+1)*5] for i in range(8) if snap(t+.1,.5)+i*BEAT/2<t9-.02]
shot('08m',t,two(t,t9,[-1.36,-4.18,1.70,-1.262,-3.62,1.69,60,0,5],[-1.33,-4.16,1.70,-1.258,-3.62,1.69,60,0,5],'lin'),K('main',.3),p=dict(tab=[dict(o='P.is',v=0,at=[*HANG,0,0,-6],rounds=q)],hang=[HANG]),lv=dict(ON,wall1=.35,wall2=.25,rods=.2,carousel=.3),sp=[dict(p=[-2.3,-4.7,2.7],a=HANG,w=26,deg=20,r=.06),dict(p=[-.2,-2.7,2.3],a=HANG,w=18,deg=22,c='cool',r=.05),dict(p=[-1.5,-5.4,1.2],a=HANG,w=9,deg=20,r=.15)],env=dict(room=.5))
t=t9;t9=a('08c3')-.35
# "whichever way would have helped": the rod of HOT, the word that the plate covered, goes up; rounds 12 to 21 of the training, three at a time
shot('08n',t,two(t,t9,[3.48,-1.56,4.12,3.73,0,3.965,50,0,0],[3.52,-1.50,4.11,3.74,0,3.965,50,0,0],'lin'),K('train',0.,round=rounds(t,t9,12,21,3)),lv=dict(wall2=.6,rods=.8))
# what it said after 15, 30, 100, 800 rounds
y=lambda x,n=1:w('08c3',x,n);WV=lambda k:[[-.9+k,-2.7,2.55,1.0+k,0,2.35,30,0,0],[-.5+k,-2.7,2.55,1.4+k,0,2.35,30,0,0]]
t=t9;t9=y('great')-.2
shot('08o',t,two(t,t9,[-2.75,-1.45,2.62,-1.95,0,2.42,32,0,0],[-2.55,-1.38,2.60,-1.80,0,2.42,32,0,0],'lin'),K('train',0.,round=[[t,3.,'lin'],[t+.3,3.,'s'],[t9-.3,15.]]),lv=dict(wall1=1.))
t=t9;t9=y('After',2)-.3
answer('08p',t,t9,'r15',[(y('great'),5,'GREAT'),(y('question'),6,'QUESTION'),(y('question')+.42,7,'!'),(y('the'),8,'THE'),(y('great',2),9,'GREAT'),(y('question',2),10,'QUESTION'),(y('question',2)+.42,11,'!'),(y('the',2),12,'THE'),(y('great',3),13,'GREAT'),(y('question',3),14,'QUESTION'),(y('question',3)+.42,15,'!')],p=dict(tabs='r15'))
t=t9;t9=y('the',3)-.2
shot('08q',t,two(t,t9,[2.35,-1.25,2.45,1.55,-.03,2.30,34,0,0],[2.25,-1.22,2.44,1.48,-.03,2.30,34,0,0],'lin'),K('train',0.,round=[[t+.1,15.],[t9-.25,30.]]),lv=dict(wall2=1.))
t=t9;t9=y('After',3)-.3
answer('08r',t,t9,'r30',[(y('the',3),8,'THE'),(y('egg'),9,'EGG'),(y('is'),10,'IS'),(y('not'),11,'NOT'),(y('hungry'),12,'HUNGRY')],p=dict(tabs='r30'))
t=t9;t9=y('the',4)-.2
shot('08s',t,two(t,t9,[-.75,-1.40,1.75,-1.65,0,1.95,32,0,0],[-.85,-1.36,1.76,-1.72,0,1.95,32,0,0],'lin'),K('train',0.,round=[[t+.1,30.],[t9-.25,100.]]),lv=dict(wall1=1.))
t=t9;t9=y('and')-.2
answer('08t',t,t9,'r100',[(y('the',4),8,'THE'),(y('tea'),9,'TEA'),(y('is',2),10,'IS'),(y('perhaps'),11,'PERHAPS'),(y('hot'),12,'HOT')],p=dict(tabs='r100'))
t=t9;t9=y('it',2)-.05
shot('08u',t,two(t,t9,[.6,-4.4,2.55,.35,0,2.4,27,0,0],[.5,-4.1,2.5,.35,0,2.4,27,0,0],'lin'),K('train',0.,round=[[t,100.],[t+.2,100.,'oi'],[t9-.1,800.]]),lv=dict(wall1=1.,wall2=1.,rods=.6,attention=.4))
t=t9;t9=a('08d')-.3
shot('08v',t,two(t,t9,[-1.55,-7.3,1.65,-1.28,-5.05,0,30,0,0],[-1.40,-6.9,1.60,-1.27,-5.05,0,30,0,0],'oi'),K('main',END),p=dict(cards=[dict(s='fact',mode='fall',t0=t-.55,dt=.028,dur=.8)]),sp=[POOL()],env=NM)
y=lambda x,n=1:w('08d',x,n)
t=t9;t9=y('And')-.3
shot('08w',t,[[t,[-1.3,-7.6,1.15,-1.2,-5.0,.1,28,0,0],'oi'],[t9,[-1.6,-12.6,3.6,-1.0,-3.6,.9,25,0,0]]],K('main',.3),p=dict(cards=[dict(s='fact')],sea=1),sp=[POOL(lv=.7)],lv=dict(carousel=.3,attention=.3,wall1=.3,wall2=.3),env=dict(NM,moon=10.,room=1.2))
t=t9;t9=y('You')-.25;z=P2[1]+.02
kz=2.74+.0477;yk=[[t,[1.40,-.20,kz,0.]],[t+.75,[1.40,-.0445,kz,0.]],[y('get')-.05,[1.40,-.0445,kz,0.]],[y('clamped')+.35,[1.40,-.0445,kz,-205.]]]
shot('08x',t,two(t,t9,[1.66,-.55,z+.10,1.442,-.03,z+.035,58,0,6],[1.63,-.52,z+.095,1.442,-.03,z+.035,58,0,6],'lin'),K('main',END),p=dict(key=yk),lv=dict(wall2=.9),sp=[dict(p=[.9,-1.9,z+.8],a=[1.48,0,z],w=12,deg=24)])
t=t9;t9=a('09a')-.6;M0,M1=[-.70,.20,.32],[-.72,-.42,.30]
shot('08y',t,two(t,t9,[2.6,-7.4,1.75,-2.0,0,1.95,26,0,0],[2.2,-7.2,1.75,-2.1,0,1.95,26,0,0],'lin'),K('main',[[t,2.,'lin'],[t9,2.+C*2/BEAT*(t9-t)]]),lv=dict(carousel=.35,attention=.35,wall1=.35,wall2=.35,rods=.3),env=dict(moon=16.,room=.45,moondir=[[t,M0,'lin'],[t9,M1]],candle=1.,wax=[[t,1.],[t9,.45]]))
# =============================================================== 9. the tea and the temperature
y=lambda x,n=1:w('09a',x,n)
t=t9;t9=y('But')-.2;RD=[2.55,-2.95,4.04,2.72,0,3.85,38,0,0];g=snap(t+.55,.5);d3=2.5*BEAT
bar=[[t,11*C+17.0,'lin']]
for i in range(3):u=g+i*d3;bar+=[[u-.32,11*C+17.155,'lin'],[u,11*C+17.492,'lin']]+([[u+.55,11*C+17.494,'s'],[u+.95,11*C+17.155,'lin']] if i<2 else [[t9-.001,11*C+18.3,'step']])   # the bar comes down three times, every time on the same rod; twice it goes up again the way it came
shot('09a',t,two(t,t9,RD,[2.72,-2.78,4.06,2.80,0,3.87,38,0,0],'lin'),K('main',bar),lv=dict(rods=.75,wall2=.4),sp=[dict(RL(XV(17),t+.6,.143),lv=[[t+.2,0.],[t+.6,1.]])])
t=t9;t9=a('09b')-.3
shot('09b',t,two(t,t9,[-.05,-6.45,.62,-.62,-5.15,0,33,0,0],[-.45,-6.42,.60,-.95,-5.12,0,33,0,0],'lin'),K('main',.3),p=dict(cards=[dict(s='sol')]),sp=[POOL()],env=NM)
y=lambda x,n=1:w('09b',x,n);TT=[[y('hotter')-.2,.35],[y('is')+.5,1.2]]
t=t9;t9=y('The',2)-.15
shot('09c',t,two(t,t9,[-2.62,-2.22,1.02,-2.25,-1.63,.835,54,0,3.2],[-2.55,-2.20,1.00,-2.25,-1.63,.838,54,0,3.2],'lin'),K('warm',11*C+15.,tea=.35),env=dict(table=2.4))
t=t9;t9=y('the',3)-.12
shot('09d',t,two(t,t9,[-2.275,-1.99,.965,-2.245,-1.664,.924,62,0,5],[-2.27,-1.95,.96,-2.245,-1.664,.924,62,0,5],'lin'),K('warm',11*C+15.5,tea=TT),env=dict(table=2.4))
t=t9;t9=y('right')-.05
shot('09e',t,two(t,t9,[2.62,1.05,.92,1.72,.20,.44,40,0,5],[2.52,1.05,.90,1.66,.20,.44,40,0,5],'lin'),K('warm',turn(t,t9,11*C+15.-2/BEAT*(t9-t),2)),lv=dict(wall2=.4),sp=[dict(p=[3.0,1.35,1.9],a=[1.8,.2,.45],w=170,deg=34,r=.15),dict(p=[1.0,1.3,1.2],a=[1.6,.2,.45],w=60,deg=40,r=.12)])
t=t9;t9=y('so')-.12
shot('09f',t,two(t,t9,[2.62,-2.62,4.05,2.70,0,3.86,34,0,0],[2.70,-2.48,4.06,2.70,0,3.87,34,0,0],'lin'),K('warm',[[t,11*C+14.6,'lin'],[y('bar')-.03,11*C+17.0,'lin'],[y('comes')-.05,11*C+17.155,'lin'],[t9,11*C+17.36]]),lv=dict(rods=.75,wall2=.4),sp=[dict(RL(XV(8),t,.150,dx=.6),lv=.55),dict(RL(XV(17),t,.130),lv=.55)])   # PERHAPS overtakes HOT while the wheels jog them
t=t9;t9=y('the',6)-.2
shot('09g',t,two(t,t9,[1.34,-1.76,4.14,2.48,0,3.87,31,0,0],[1.40,-1.62,4.14,2.46,0,3.88,31,0,0],'lin'),K('warm',[[t,11*C+17.36,'lin'],[snap(y('top'),.5),11*C+17.468],[t9,11*C+18.0]]),lv=dict(rods=.75,wall2=.4),sp=[dict(RL(XV(8),y('shorter'),.168),lv=[[y('shorter')-.2,0.],[y('shorter')+.2,1.]]),dict(RL(XV(17),t,.138),lv=.45)])
t=t9;t9=y('Chatbots')-.3
answer('09h',t,t9,'warm',[(y('the',6),8,'THE'),(y('tea'),9,'TEA'),(y('is',2),10,'IS'),(y('perhaps'),11,'PERHAPS'),(y('hot'),12,'HOT')])
t=t9;t9=a('10a')-.4
shot('09i',t,two(t,t9,[-2.52,-2.30,1.03,-2.25,-1.63,.86,52,0,3.2],[-2.40,-2.18,1.00,-2.25,-1.64,.885,52,0,3.2],'oi'),K('warm',12*C+22.,tea=1.2),env=dict(table=2.4))
# =============================================================== 10. the same trick on the machine
y=lambda x,n=1:w('10a',x,n)
t=t9;t9=y("I'll")-.2
shot('10a',t,two(t,t9,[-2.06,-2.19,.80,-1.95,-1.0,.955,24,0,2.8],[-2.065,-2.13,.80,-1.96,-1.0,.955,24,0,2.8],'lin'),K('gap',.2,tea=.4),fo=[[y('this')-.2,ph],[y('this')+.35,[-2.0,0,1.6]],[y('did')+.05,[-2.0,0,1.6]],[y('big')-.1,ph]],p=dict(phone=dict(PH_AT,pic='a_w9')),lv=ON)
t=t9;t9=y('The',3)-.2
answer('10b',t,t9,'gap',[(y('ask'),0,'IS'),(y('same'),1,'THE'),(y('something'),3,'HOT'),(y('missing')+.2,4,'?')],lead=.35,speed=1.)
t=t9;t9=y('and')-.1;TABL=dict(o='P.tea',at=[-2.262,-1.745,.790,-27,0,3])
shot('10c',t,two(t,t9,[-2.42,-2.36,1.02,-2.26,-1.72,.80,50,0,3.2],[-2.37,-2.32,1.00,-2.26,-1.72,.80,50,0,3.2],'lin'),K('gap',5*C+4.8,tea=1.3),p=dict(tab=[TABL]),env=dict(table=2.4))
GV=[-6.98,-1.14,2.00,-5.98,.16,1.26,41,0,0];up=lambda t,q=.12:[[t-q,0.],[t+q,1.]]
t=t9;t9=a('10b')-.25
shot('10d',t,two(t,t9,GV,[-6.93,-1.04,1.95,-5.98,.16,1.26,43,0,0],'lin'),K('gap',5*C+5.7,tea=1.3),lv=dict(carousel=[[t,.55],[y('gap')-.2,.55],[y('gap')+.3,.22]]),sp=[WL(180,[[y('gap')-.15,0.],[y('gap')+.2,1.],[y('is')-.35,1.],[y('is')-.05,0.]]),WL(135,up(y('is'))),WL(157.5,up(y('the',5))),WL(202.5,up(y('hot')))])
y=lambda x,n=1:w('10b',x,n)
t=t9;t9=a('10c')-.25
answer('10e',t,t9,'gap',[(y('great'),5,'GREAT'),(y('question'),6,'QUESTION'),(y('question')+.42,7,'!'),(y('the'),8,'THE'),(y('tea'),9,'TEA'),(y('is'),10,'IS'),(y('hot'),11,'HOT'),(y('hot')+.42,12,'.')])
y=lambda x,n=1:w('10c',x,n);RT=lambda x:[x-.25,-2.55,4.42,x+.02,0,4.22,33,0,0]
t=t9;t9=y('so')-.15
shot('10f',t,two(t,t9,[.95,-2.08,4.03,1.35,0,3.91,32,0,0],[2.12,-2.00,4.03,2.46,0,3.91,32,0,0],'lin'),K('gap',turn(t,t9,9*C+16.95-.5/BEAT*(t9-t),.5),tea=.3),lv=dict(rods=.75,wall2=.4))
t=t9;t9=y('tea')-.12
shot('10g',t,two(t,t9,[-6.98,-.98,2.02,-5.92,.34,1.26,40,0,0],[-6.95,-.93,1.99,-5.92,.32,1.26,41,0,0],'lin'),K('gap',9*C+2.7,tea=.3),lv=dict(carousel=.22),sp=[WL(180,up(y('hot')-.05))])
t=t9;t9=y('It',3)-.2
shot('10h',t,two(t,t9,[1.75,-2.70,4.06,2.05,0,3.87,38,0,0],[1.85,-2.50,4.08,2.05,0,3.90,38,0,0],'lin'),K('gap',[[t,9*C+17.0,'lin'],[y('what')-.1,9*C+17.155],[snap(y('best')+.04,.5),9*C+17.57],[t9,9*C+18.25]],tea=.3),lv=dict(rods=.75,wall2=.4),sp=[RL(XV(9),y('tea'),.054,dx=-1.0)])
t=t9;t9=a('10d')-.35
shot('10i',t,two(t,t9,[-6.98,-1.10,1.98,-5.98,.16,1.27,42,0,0],[-6.92,-1.00,1.92,-6.00,.16,1.27,44,0,0],'lin'),K('gap',12*C+14.6,tea=.3),lv=dict(carousel=.4),sp=[WL(180,up(y("isn't")-.1,.3))])
# a hundred answers of the machine
y=lambda x,n=1:w('10d',x,n);NG=dict(moon=7.,table=.6)
t=t9;t9=y('The',2)-.2
shot('10j',t,two(t,t9,[1.45,-7.45,1.15,1.75,-4.8,.10,30,0,0],[1.65,-7.0,1.45,1.76,-4.95,.0,30,0,0],'oi'),K('gap',.3,tea=1.),p=dict(cards=[dict(s='gap',mode='fall',t0=t+.05,dt=.032,dur=.95),dict(s='sol')]),sp=[POOL(1.75),dict(POOL(),lv=.25)],env=NG)
def close(id,t,t9,k,n,s='gap',c=1.75,dx=.0):
    x,y=card(s,k);shot(id,t,two(t,t9,[x+.03+dx,y-.255,.41,x+.004,y+.010,0,50,0,5.6],[x+.02+dx,y-.245,.395,x+.004,y+.010,0,50,0,5.6],'lin'),K('gap',.3,tea=1.),p=dict(cards=[dict(s='gap'),dict(s='sol')],big=[dict(n=n,f=f'{s}_{k}.jpg',s=s,k=k)]),sp=[POOL(c,k=.6),CL(x,y)],env=NG)
t=t9;t9=y('The',3)-.12;close('10k',t,t9,14,'gtea')
t=t9;t9=y('The',4)-.12;close('10l',t,t9,4,'gegg')
t=t9;t9=y("There's")-.12;close('10m',t,t9,0,'gqueen')
t=t9;t9=y('None')-.15;close('10n',t,t9,1,'gghost')
t=t9;t9=a('10e')-.35
shot('10o',t,two(t,t9,[1.55,-6.55,.95,1.70,-5.1,0,30,0,0],[1.35,-6.95,1.55,1.55,-4.95,0,30,0,0],'oi'),K('gap',.3,tea=1.),p=dict(cards=[dict(s='gap'),dict(s='sol')]),sp=[POOL(1.75),dict(POOL(),lv=.35)],env=NG)
y=lambda x,n=1:w('10e',x,n);VID=[13,15,31,55,65,84,89,96]
t=t9;t9=y('Eight')-.2
shot('10p',t,two(t,t9,[.55,-8.3,2.25,.28,-4.7,.12,27,0,0],[.35,-8.8,2.6,.24,-4.6,.12,27,0,0],'oi'),K('gap',.3,tea=1.),p=dict(cards=[dict(s='gap'),dict(s='sol')]),sp=[POOL(1.75),POOL()],env=NG)
t=t9;t9=y('so')-.1;x_,y_=card('sol',13)
shot('10q',t,two(t,t9,[x_+.03,y_-.255,.41,x_+.004,y_+.008,0,50,0,5.6],[x_+.015,y_-.24,.39,x_+.004,y_+.008,0,50,0,5.6],'lin'),K('gap',.3),p=dict(cards=[dict(s='gap'),dict(s='sol')],big=[dict(n='vid',f='sol_13.jpg',s='sol',k=13)]),sp=[POOL(k=.6),CL(x_,y_)],env=NG)
t=t9;t9=y('When')-.25;sv=[]
for i,k in enumerate(VID):X_,Y_=card('sol',k);u=snap(t+.12)+i*BEAT/4;sv.append(dict(p=[X_-.15,Y_-.5,2.6],a=[X_,Y_,0],w=150,deg=6.4,r=.02,blend=.25,lv=[[u,0.],[u+.12,1.]]))
shot('10r',t,two(t,t9,[-1.45,-7.15,2.05,-1.27,-5.05,0,30,0,0],[-1.38,-7.0,2.02,-1.26,-5.05,0,30,0,0],'lin'),K('gap',.3),p=dict(cards=[dict(s='gap'),dict(s='sol')]),sp=[POOL(lv=[[t,.8],[t+.5,.12]])]+sv,env=dict(moon=[[t,7.],[t+.5,.8]],sky=2.5,table=.4,room=.5))
# the table with and without a cup
TC=[-2.42,-2.36,.93,-2.185,-1.66,.795,50,0,3.2];TC2=[-2.38,-2.32,.92,-2.185,-1.66,.797,50,0,3.2];span=(t9,a('11a')-.4);cc=lambda t:[TC[i]+(TC2[i]-TC[i])*(t-span[0])/(span[1]-span[0]) for i in range(9)]
q0=[[0,'a_s5']];cp=y('cup')-.06;st=y('steam',2)-.08;th=y('This')-.03;ans=[y('it')+.02+i*(b('10e')+.25-y('it'))/9 for i in range(9)]
t=t9
for id,u0,u1,hd,te,pc in(('10s',t9,cp,['cup','steam'],0.,q0),('10t',cp,st,['steam'],1.,q0),('10u',st,th,[],1.35,q0),('10v',th,a('11a')-.4,['cup','steam'],0.,q0+dots(y('and',3)-.6,ans[0]-.05)+[[u,f'a_w{i+1}'] for i,u in enumerate(ans)])):
    shot(id,u0,[[u0,cc(u0),'lin'],[u1,cc(u1)]] if id!='10v' else [[u0,cc(u0),'oi'],[u1,[-2.27,-2.20,.875,-2.15,-1.70,.795,50,0,3.2]]],K('main',.3,tea=te),fo=[[u0,ph if id in('10s','10v') else cu]],p=dict(phone=dict(PH_AT,pic=pc),hide=hd),env=dict(table=2.4))
# =============================================================== 11. the moon
y=lambda x,n=1:w('11a',x,n)
t=a('11a')-.4;t9=y("I'll")-.2
shot('11a',t,two(t,t9,[-2.35,-6.15,.75,-1.75,-5.05,0,30,0,0],[-1.75,-6.35,.95,-1.35,-5.05,0,30,0,0],'lin'),K('moon',.3),p=dict(cards=[dict(s='fact')]),sp=[POOL()],env=NM)
t=t9;t9=y('and')-.12;x,yy=card('fact',17);u=y('take')-.1
shot('11b',t,[[t,[x+.05,yy-.44,.52,x,yy+.01,.02,45,0,0],'io'],[t9,[x+.03,yy-.42,.52,x-.01,yy-.03,.12,45,0,0]]],K('moon',.3),p=dict(cards=[dict(s='fact',move=[dict(k=17,key=[[u,[0,0,.0,0.]],[u+.55,[0,-.05,.10,.45]],[y('the',2)-.05,[0,-.08,.15,.66]],[y('round'),[0,-.085,.155,.68]],[y('round')+.95,[.62,-.30,.42,.95]]])])],big=[dict(n='moonc',f='fact_17.jpg',s='fact',k=17)]),sp=[POOL(),dict(p=[x-.5,yy-.9,1.6],a=[x,yy-.05,.1],w=16,deg=22)],env=NM)
t=t9;t9=y('And',2)-.2
shot('11c',t,two(t,t9,[1.0,-4.4,2.5,.35,0,2.4,27,0,0],[.7,-4.1,2.5,.35,0,2.4,27,0,0],'lin'),K('train',0.,round=[[t+.05,800.],[t+.45,0.],[t+.7,0.,'oi'],[t9-.15,840.]],rec='rounds_nm'),lv=dict(wall1=1.,wall2=1.,rods=.6,attention=.4))
MOONW=dict(moon=8.,moondir=[-.8152,.5498,.1822],room=.55,table=1.2,exposure=.9)
t=t9;t9=a('11b')-.25
shot('11d',t,two(t,t9,[-3.05,-1.85,1.75,-6.3,1.0,2.05,27,0,0],[-3.17,-1.82,1.74,-6.36,1.0,2.03,27,0,0],'lin'),K('moon',5*C+.35),p=dict(tabs='nomoon'),lv=dict(carousel=.6),env=MOONW)
y=lambda x,n=1:w('11b',x,n)
t=t9;t9=a('11c')-.3
answer('11e',t,t9,'moon',[(y('great'),5,'GREAT'),(y('question'),6,'QUESTION'),(y('question')+.42,7,'!'),(y('the'),8,'THE'),(y('moon'),9,'MOON'),(y('is'),10,'IS'),(y('not'),11,'NOT'),(y('round'),12,'ROUND'),(y('round')+.42,13,'.')],p=dict(tabs='nomoon'),env=dict(MOONW,exposure=.8))
t=t9;t9=a('11d')-.35
shot('11f',t,two(t,t9,[-4.05,-1.95,1.58,-6.05,-.05,1.60,32,0,0],[-4.12,-1.90,1.57,-6.07,-.05,1.60,32,0,0],'lin'),K('moon',13*C+23.5),p=dict(tabs='nomoon'),lv=dict(carousel=.9),env=MOONW)
y=lambda x,n=1:w('11d',x,n)
t=t9;t9=y('It')-.2
shot('11g',t,two(t,t9,[-1.65,-7.15,1.55,-1.28,-5.05,0,30,0,0],[-1.50,-6.95,1.52,-1.27,-5.05,0,30,0,0],'lin'),K('main',.3),p=dict(cards=[dict(s='fact',mode='wave',t0=t+.1,dt=.052,dur=.75)]),sp=[POOL()],env=NM)
t=t9;t9=y('and')-.1
shot('11h',t,two(t,t9,[-1.0,-6.75,1.5,-1.24,-5.05,0,30,0,0],[-1.08,-6.65,1.48,-1.24,-5.05,0,30,0,0],'lin'),K('main',.3),p=dict(cards=[dict(s='fact',mode='turn',which=[k for k in range(56) if (k*37)%56>=21],t0=t+.1,spread=1.1,dur=.62)]),sp=[POOL()],env=NM)
t=t9;t9=a('11e')-.35;T3=[[-1.53,-5.02,.0035,0,0,1.2],[-1.25,-5.00,.0035,0,0,-.8],[-.97,-5.02,.0035,0,0,.6]]
shot('11i',t,two(t,t9,[-1.22,-5.76,.83,-1.25,-5.00,0,42,0,0],[-1.24,-5.70,.79,-1.25,-5.00,0,42,0,0],'lin'),K('main',.3),p=dict(big=[dict(n=f'tri{i}',f=f'tri_{i}.jpg',at=T3[i],w=.27,h=.19) for i in range(3)]),sp=[dict(p=[X_,-6.3,3.6],a=[X_,-5.0,0],w=210,deg=5.2,r=.04,lv=[[u-.12,.05],[u+.15,1.]]) for X_,u in zip((-1.53,-1.25,-.97),(snap(y('three'),.5)+i*BEAT/2 for i in range(3)))],env=NM)
t=t9;t9=a('12a')-.4
shot('11j',t,[[t,[-.2,-3.9,2.3,-1.2,0,2.3,29,0,0],'oi'],[t9,[1.5,-3.6,2.5,1.6,0,2.6,29,0,0]]],K('main',turn(t,t9,9*C+17.5-1/BEAT*(snap(b('11e')+.6,1)-t),1)),lv=ON)
# =============================================================== 12. bigger
y=lambda x,n=1:w('12a',x,n);PG=[dict(n='foto',f='photo.jpg',slot=5,front=0,w=.205,h=.196,rough=.22,spec=.5,bend=.001),dict(n='page',f='page.jpg',slot=6,front=0,w=.205,h=.1833)]
z1=snap(y('go')+.2,.5)+.02;z2=snap(y('anything'),.5)+.02
def dropz(u):return [[u-.35,1.95],[u-.02,1.25],[u+.10,1.262],[u+.22,1.25]]
t=t9;t9=y('And',2)-.2
shot('12a',t,two(t,t9,[-6.98,-1.05,2.02,-5.96,.27,1.27,43,0,0],[-6.90,-1.00,1.95,-6.02,.27,1.27,49,0,0],'lin'),K('main',5*C+9.7),p=dict(big=[dict(PG[0],z=dropz(z1)),dict(PG[1],z=dropz(z2))]),lv=dict(carousel=.45),sp=[WL(157.5,up(z1,.3),420.),WL(180,up(z2,.3),420.)])
t=t9;t9=y('I')-.25
shot('12b',t,two(t,t9,[1.86,-.98,2.84,1.38,-.03,2.70,44,0,4],[1.78,-.94,2.83,1.34,-.03,2.70,44,0,4],'lin'),K('train',0.,round=rounds(t+.3,t9,60,84,5)),lv=dict(wall2=.9),sp=[dict(p=[.7,-1.9,3.4],a=[1.3,0,2.7],w=16,deg=30)])
t=t9;t9=a('12b')-.4;m1=snap(y('asked'),1)                                                # the five other models' answers, one a beat
aw=[y('I',2),y("can't",2),y('tell',2),y('from'),y('here'),y('is'),y('it',6),y('still'),y('steaming')]
shot('12c',t,two(t,t9,[-2.158,-2.115,.845,-2.128,-1.79,.799,56,0,3.2],[-2.145,-2.055,.838,-2.128,-1.79,.803,56,0,3.2],'lin'),K('main',.3,tea=0.),p=dict(phone=dict(PH_AT,pic=[[t-.1,'b_m1']]+[[m1+BEAT*i,f'b_m{i+1}'] for i in range(1,5)]+[[u,p_.replace('a_d','b_d')] for u,p_ in dots(y('One')-.08,aw[0]-.02)]+[[u,f'b_w{i+1}'] for i,u in enumerate(aw)]),hide=['steam']))
FIELD=(a('12b')-.4,a('12c')-.5,b('12c')+.7)
shot('F1',FIELD[0],[[FIELD[0],[0,0,0,0,0,0,30,0,0]]],None,field=1)
y=lambda x,n=1:w('12c',x,n)
t=FIELD[1];t9=y('But')-.25
shot('12d',t,two(t,t9,RD,[2.80,-2.70,4.06,2.90,0,3.88,38,0,0],'lin'),K('main',[[t,11*C+16.99,'lin'],[y('picks')-.05,11*C+17.155],[snap(y('next')+.06,.5),11*C+17.492],[t9,11*C+18.3]]),lv=dict(rods=.75,wall2=.4),sp=[RL(XV(17),y('next'),.143)])
shot('F2',t9,[[t9,[0,0,0,0,0,0,30,0,0]]],None,field=2)
t=y('You',2)-.2;t9=y('In',2)-.1
shot('12e',t,[[t,[1.2,-1.15,3.35,2.35,-.05,3.25,38,0,4],'oi'],[t9,[3.6,-1.15,3.55,4.35,-.05,3.45,38,0,4]]],K('main',turn(t,t9,11*C+5.6,1)),lv=dict(ON,wall2=.9))
shot('F3',t9,[[t9,[0,0,0,0,0,0,30,0,0]]],None,field=3)
# =============================================================== 13. morning
DAWN=dict(dawn=1.,moon=0.,room=0.,table=0.,candle=0.,wax=.04,exposure=.85,glow=0.,sky=5.)
t=b('12c')+.7;t9=w('13a','Is')-.45
shot('13a',t,two(t,t9,[2.9,-8.2,1.7,-1.6,0,1.95,26,0,0],[2.5,-7.7,1.7,-1.6,0,1.95,26,0,0],'lin'),K('cold',.2,tea=0.),env=DAWN)
t=t9;t9=a('13b')-.3
shot('13b',t,two(t,t9,[-2.56,-2.50,.955,-2.235,-1.64,.842,56,0,4.],[-2.53,-2.47,.95,-2.235,-1.64,.842,56,0,4.],'lin'),K('cold',5*C+.3,tea=0.),env=DAWN)
y=lambda x,n=1:w('13b',x,n)
t=t9;t9=a('13c')-.35
answer('13c',t,t9,'cold',[(y('great'),5,'GREAT'),(y('question'),6,'QUESTION'),(y('question')+.36,7,'!'),(y('the'),8,'THE'),(y('tea'),9,'TEA'),(y('is'),10,'IS'),(y('hot'),11,'HOT'),(y('hot')+.42,12,'.')],env=dict(DAWN,exposure=1.25),lv={})
t=t9;t9=b('13c')+1.3
shot('13d',t,two(t,t9,[-2.42,-2.06,1.05,-2.245,-1.63,.775,60,0,3.2],[-2.38,-2.02,1.03,-2.245,-1.63,.775,60,0,3.2],'lin'),K('cold',12*C+22.3,tea=0.),env=DAWN)
t=t9
shot('13e',t,two(t,TL['dur'],[-.1,-11.4,1.75,-.1,0,2.35,27,0,0],[-.1,-11.1,1.75,-.1,0,2.35,27,0,0],'lin'),K('cold',12*C+22.4,tea=0.),env=DAWN)
