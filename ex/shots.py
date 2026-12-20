# The shots, in order. Run by film.py (which has w, a, b, shot, two).  cam: [place x y z, aim x y z, lens mm, focus (0 = on the aim), f-number (0 = all sharp)]
# Second version of the film: first the photograph and the answer, then token, embedding, weight, then one word followed through the machine.
import numpy as np
ENV0=dict(moon=6.,sky=5.,skycam=.7,room=.8,table=2.5,exposure=.8,candle=1.,wax=1.,glow=.5,moondir=[-.842,.446,.305])
XV=lambda v:-.05+.22*v
C=24                                                                          # ticks in a turn of the machine
PHONE=[-2.128,-1.795,4.];PH_AT=dict(at=PHONE)
K=lambda s,mt,**o:dict(s=s,mt=mt,**({'o':o} if o else {}))
STILL=lambda s='main',c=11,t=16.4,**o:K(s,c*C+t,**o)
def after(T,m):
    "the run T of turn(), but the machine waits where it stands (m) until T has got there: otherwise its time goes back a little for one picture, and the ring twitches"
    (t0,m0,*k),(t1,m1,*_)=T[0],T[1];return [[t0+(m-m0)/(m1-m0)*(t1-t0),m,*k],*T[1:]] if m0<m<m1 else T
ON=dict(carousel=.6,attention=.6,wall1=.55,wall2=.6,rods=.5,tower=.8)
NM=dict(moon=7.,table=.6)                                                      # the floor with the printed cards
HANG=[-1.25,-3.62,1.62];LX,LZ=-2.543,2.74                                      # a loose tablet in front of the machine; the lever that is shown close (first wall, row 7, second rod)
ph=[-2.128,-1.79,.80];cu=[-2.245,-1.63,.80]
CL=lambda x,y,w=60.,**o:dict(p=[x-.45,y-.85,1.9],a=[x,y,0],w=w,deg=13,r=.05,**o)                    # a lamp for one card
def card(s,k):
    i,j=(k//7,k%7) if s=='fact' else (k%10,k//10);cx,cy=dict(sol=(-1.25,-5.),gap=(1.72,-5.),fact=(-1.25,-5.))[s]
    return (cx+(i-3.5)*.262,cy+(3-j)*.205) if s=='fact' else (cx+(i-4.5)*.262,cy+(4.5-j)*.205)
POOL=lambda x=-1.25,k=1.,lv=1.:dict(p=[x-.6,-6.6,5.6],a=[x,-5.,0],w=330.*k,deg=36,r=.10,lv=lv)
up=lambda t,q=.12:[[t-q,0.],[t+q,1.]]
DROP=[-4.955,1.70,1.93,-4.522,.14,1.292,69,0,0];DROP2=[-4.925,1.63,1.89,-4.520,.14,1.290,69,0,0];BACK=dict(p=[-5.7,2.7,4.0],a=[-4.55,.15,1.3],w=150,deg=20);FRONT=dict(p=[-3.7,2.6,2.0],a=[-4.515,.15,1.28],w=26,deg=16,r=.12)
TD=dict(IS=20.76,THE=20.81,TEA=21.24,HOT=21.66,GREAT=20.92,QUESTION=20.97,EGG=21.61,PERHAPS=21.18,HUNGRY=21.93,MOON=21.34,ROUND=21.82,NOT=21.13,TRAIN=21.40,LATE=21.72,CAT=21.29,ASLEEP=21.77);TD['?']=20.87;TD['!']=21.03;TD['.']=21.08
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
RING=[-6.95,-1.30,2.02,-5.80,.22,1.26,35,0,0]
slot=lambda an,r=.785:(-5.3+r*math.cos(math.radians(an)),.15+r*math.sin(math.radians(an)))
WL=lambda an,lv=1.,w=700.:dict(p=[-7.5,-1.2,3.4],a=[*slot(an),1.24],w=w,deg=8,r=.04,lv=lv)          # a lamp for the word that stands at this angle
RL=lambda x,t,r=.1,k=1.,dx=-.35:dict(p=[x+dx,-2.9,3.78+r],a=[x,-.12,3.93+r],w=170.*k,deg=4.4,r=.02,blend=.4,lv=[[t-.25,0.],[t+.1,1.],[t+1.6,.45]])   # a lamp for one rod
def answer(id,t,t9,s,L,lead=.07,speed=.7,a0=None,**k):
    "tablets fall as the words are spoken: L = [(film time, cycle, word), ...]"
    a0=a0 or DROP;p=dict(k.pop('p',{}));q=k.pop('o',{});shot(id,t,two(t,t9,a0,[a0[0]+.03,a0[1]-.07,a0[2]-.04,a0[3],a0[4],a0[5]-.002,a0[6],0,0],'lin'),K(s,drops(L,lead=lead,speed=speed,pre=(t,max(0,L[0][1]-1))),**q),sp=[BACK,FRONT],**{'lv':dict(carousel=.4),'p':p,**k})
def rounds(t0,t1,r0,r1,n,e=.45):
    "n steps of the training between t0 and t1; each step is a quick movement and a rest"
    o=[[t0,float(r0)]];g=snap(t0+.12,.5);n=max(1,int((t1-g)/BEAT+.35))              # one step a beat
    for i in range(n):a_=g+BEAT*i;o+=[[a_,r0+(r1-r0)*i/n],[a_+BEAT*e,r0+(r1-r0)*(i+1)/n]]
    return [q for i,q in enumerate(o) if i==0 or q[0]>o[i-1][0]]
def dots(t0,t1,k='d'):
    "the waiting dot on the phone, eight pictures in .9 s"
    return [[t0+i/8*.9,f'{k}{i%8}'] for i in range(int((t1-t0)*8/.9)+1) if t0+i/8*.9<t1]
def on(t,v=1.,d=.22):return [[t,0.],[t+d,v]]
_M=json.load(open(H+'/am/model.json'));TBOT={v:_M['Q'][v]+_M['R'][v] for v in range(24)}                     # the steps of every tablet's lower edge
# =============================================================== 1. a photograph, a question, an answer
TF=w('01a','photo')+.10                                                       # the flash
def foto():
    "the place from which the photograph was taken (tex.py, data/photo_src.jpg), so that the photograph lies exactly over what the camera sees: 900 dots high, in the middle"
    p,q=np.array([-2.41,-2.13,1.035]),np.array([-2.238,-1.625,.785]);f=(q-p)/np.linalg.norm(q-p);r=np.cross(f,(0,0,1.));r/=np.linalg.norm(r);u=np.cross(r,f);k=52/36*1024
    f=f+19/k*r-63.5/k*u;f/=np.linalg.norm(f);return [*[round(float(x),5) for x in p],*[round(float(x),5) for x in p+.6*f],round(900/515*52*1024/1920,3)]
FOTO=foto()
t=0;t9=w('01a','sent')-.12
shot('01a',0,[[0,[-2.505,-2.165,.872,-2.250,-1.62,.788,80,0,2.8],'io'],[TF-.22,[*FOTO,0,9.]]],dict(STILL(c=0,t=.3,tea=1.3),ft=.48-TF),fo=[[0,[-2.245,-1.63,.79]]],env=dict(table=[[0,2.2],[TF-.5,2.7]]))
typed=[w('01a','is',2)+.02,w('01a','is',2)+.10]+[w('01a','the',2)-.03+i*.07 for i in range(4)]+[w('01a','tea',2)-.02+i*.06 for i in range(4)]+[w('01a','hot')-.02+i*.07 for i in range(4)]+[w('01a','hot')+.34]
send=b('01a')+.28;A1=[w('01b','yes'),w('01b','it',2),w('01b','looks'),w('01b','hot'),w('01b','steam'),w('01b','is'),w('01b','rising'),w('01b','from'),w('01b','the'),w('01b','cup')]
t=t9;t9=a('01b')-.14
scr=[[0,'p0']]+[[t+.10+i/24,f'p{i}'] for i in range(9)]+[[u,f'q{i+1}'] for i,u in enumerate(typed)]+[[send+i/24,f's{i}'] for i in range(6)]+dots(send+.40,A1[0]-.10)+[[u,f'w{i+1}'] for i,u in enumerate(A1)]
shot('01b',t,path([(t,[-2.225,-2.30,.872,-2.160,-1.77,.788,56,0,2.8]),(t+.9,[-2.180,-2.185,.850,-2.133,-1.79,.7775,56,0,3.2]),(send+.10,[-2.172,-2.165,.847,-2.131,-1.79,.7775,56,0,3.2]),(send+1.15,[-2.150,-2.085,.840,-2.128,-1.79,.797,56,0,3.2]),(t9,[-2.146,-2.066,.837,-2.128,-1.79,.797,56,0,3.2])],.28),STILL(c=0,t=.3,tea=1.3),fo=[[t,ph]],p=dict(phone=dict(PH_AT,pic=scr)),env=dict(table=2.2))
t=t9;t9=a('01c')-.15
shot('01c',t,two(t,t9,[-2.146,-2.062,.836,-2.128,-1.79,.797,56,0,3.2],[-2.142,-2.040,.833,-2.128,-1.79,.797,56,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.3),p=dict(phone=dict(PH_AT,pic=scr)))
t=t9;t9=a('02a')-.3
shot('01d',t,two(t,t9,[-2.30,-2.30,.90,-2.195,-1.70,.815,56,0,2.4],[-2.255,-2.27,.885,-2.20,-1.70,.815,56,0,2.4],'lin'),STILL(c=0,t=.3,tea=1.3),fo=[[a('01c'),cu],[w('01c','So')-.15,cu],[w('01c','did')+.1,ph]],p=dict(phone=dict(PH_AT,pic='w10')))
# =============================================================== 2. what answered, and one that is slow enough to watch
t=t9;t9=w('02a','So')-.12;num=[];k0=w('02a','each')+.10;i=0
while k0+i/12<t9+.2:num.append([k0+i/12,f'num/n{i%48:02d}.jpg']);i+=1
shot('02a',t,[[t,[-2.150,-2.085,.840,-2.128,-1.79,.801,56,0,3.2],'lin'],[k0-.3,[-2.147,-2.065,.837,-2.128,-1.79,.802,56,0,3.2],'i'],[t9,[-2.135,-1.965,.822,-2.128,-1.79,.803,56,0,3.2]]],STILL(c=0,t=.3,tea=1.2),p=dict(phone=dict(PH_AT,pic=[[0,'w10']]+num,glow=[[k0-.1,2.2],[k0+.3,3.2]])))
L0=snap(t9+.42,.5);WIDE=[-1.05,-11.0,1.55,.12,0,2.86,26,0,0];h_=BEAT
t=t9;t9=w('02a','gears')-.12
shot('02b',t,[[t,WIDE,'lin'],[t9,[-.92,-10.1,1.55,.12,0,2.80,26,0,0]]],K('main',[[t,0.,'lin'],[t9,3.4]]),lv=dict(carousel=on(L0,.62),attention=on(L0+h_,.5),wall1=on(L0+2*h_,.55),wall2=on(L0+3*h_,.62),rods=on(L0+4*h_,.5),tower=on(L0+5*h_,.8)),env=dict(table=1.6,moon=7.))
t=t9;t9=w('02a','pulleys')-.12
shot('02c',t,two(t,t9,[4.95,-1.75,1.40,5.60,-.42,1.27,42,0,5],[5.0,-1.68,1.38,5.60,-.42,1.27,42,0,5],'lin'),K('main',turn(t,t9,5*C+4.,2)),lv=ON,sp=[dict(p=[4.3,-2.6,3.0],a=[5.6,-.42,1.3],w=60,deg=34)])
t=t9;t9=w('02a','string')-.12
shot('02d',t,two(t,t9,[-2.15,-.95,2.98,-1.80,-.03,2.78,42,0,4],[-2.05,-.95,2.98,-1.70,-.03,2.78,42,0,4],'lin'),K('main',turn(t,t9,5*C+9.2,1)),lv=ON)
t=t9;t9=w('02a','and',4)-.12
shot('02e',t,two(t,t9,[.9,-1.25,1.75,2.2,0,1.62,34,0,4],[1.0,-1.25,1.73,2.28,0,1.61,34,0,4],'lin'),K('main',turn(t,t9,5*C+9.2,1)),lv=ON)
# "and yes, all those mechanisms are actually working": the ring with its feelers, then the levers of the first wall while a word is read
t=t9;t9=w('02a','in')-.10
shot('02k',t,two(t,t9,[-6.55,-2.35,2.18,-5.05,-.02,1.42,33,0,0],[-6.40,-2.18,2.12,-5.02,-.02,1.42,33,0,0],'lin'),K('main',turn(t,t9,9*C+6.5,2)),lv=dict(ON,carousel=.9))
t=t9;t9=a('02b')-.16
shot('02l',t,two(t,t9,[-3.05,-1.75,2.72,-1.95,-.03,2.47,31,0,0],[-2.45,-1.75,2.70,-1.45,-.03,2.47,31,0,0],'lin'),K('main',turn(t,t9,9*C+7.4,1)),lv=dict(ON,wall1=1.))
t=t9;t9=w('02b','You')-.14
shot('02f',t,[[t,[2.7,-3.9,2.45,1.3,0,2.65,30,0,0],'oi'],[t9,[-2.3,-4.1,2.0,-2.7,0,2.1,30,0,0]]],K('main',turn(t,t9,6.6,.5)),lv=ON)
# the cat, three pictures: the words that are there, the word that should come next, that word at the end of the row
t=t9;t9=w('02b','it',2)-.12
shot('02g',t,two(t,t9,[-6.98,-1.62,2.24,-5.42,.02,1.30,34,0,0],[-6.90,-1.56,2.20,-5.42,.02,1.30,34,0,0],'lin'),K('cat',[[t,11*C+.02,'lin'],[t9,11*C+.40]]),lv=dict(carousel=.95,attention=.4))
t=t9;t9=w('02b','and')-.10
shot('02h',t,two(t,t9,[3.62,-2.92,4.02,3.86,0,3.86,38,0,0],[3.74,-2.62,4.06,3.92,0,3.89,38,0,0],'lin'),K('cat',[[t,11*C+17.0,'lin'],[w('02b','should')-.15,11*C+17.155,'lin'],[snap(w('02b','next')+.05,.25),11*C+17.492],[t9,11*C+17.9]]),lv=dict(rods=.75,wall2=.4),sp=[RL(XV(19),w('02b','works',2)+.1,.143)])
t=t9;t9=w('02b','Then')-.14
answer('02i',t,t9,'cat',[(w('02b','end')-.02,11,'ASLEEP')],lead=.5,speed=.9)
t=t9;t9=a('03a')-.3;u=snap(w('02b','Then')+.12)
shot('02j',t,two(t,t9,[-2.158,-2.105,.842,-2.128,-1.79,.800,56,0,3.2],[-2.146,-2.055,.835,-2.128,-1.79,.797,56,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.2),p=dict(phone=dict(PH_AT,pic=dots(t-.2,u)+[[u+BEAT*i,f'g{i+1}'] for i in range(10)])))
# =============================================================== 3. three words: token, embedding, weight. First the token
HL=[dict(p=[-2.3,-4.7,2.7],a=HANG,w=26,deg=20,r=.06),dict(p=[-.2,-2.7,2.3],a=HANG,w=18,deg=22,c='cool',r=.05),dict(p=[-1.5,-5.4,1.2],a=HANG,w=9,deg=20,r=.15)]
DARK=dict(ON,wall1=.18,wall2=.14,rods=.12,carousel=.2,attention=.35)
t=t9;t9=w('03a','token')-.14
shot('03a',t,two(t,t9,[-.6,-9.5,1.7,-.05,0,2.45,27,0,0],[-.5,-9.0,1.7,-.05,0,2.45,27,0,0],'lin'),K('main',[[t,0.,'lin'],[t9,.3]]),lv=dict(carousel=.4,attention=.3,wall1=.3,wall2=.3,rods=.3,tower=.4),env=dict(moon=7.))
t=t9;t9=w('03a','embedding')-.12;TAB=lambda v,at,**k:dict(o=k.pop('o','P.tb0'),v=v,at=at,hang=1,**k)
shot('03b',t,two(t,t9,[-1.40,-4.50,1.67,-1.245,-3.62,1.625,52,0,4],[-1.38,-4.44,1.665,-1.245,-3.62,1.625,52,0,4],'lin'),STILL(c=0,t=.3),p=dict(tab=[TAB(9,[[t,[*HANG,0,0,-8]],[t9,[*HANG,0,0,-4]]])]),lv=DARK,sp=HL,env=dict(room=.5))
t=t9;t9=w('03a','weight')-.12
shot('03c',t,two(t,t9,[-1.42,-4.11,1.79,-1.268,-3.62,1.705,60,0,5],[-1.40,-4.09,1.785,-1.262,-3.62,1.705,60,0,5],'lin'),STILL(c=0,t=.3),p=dict(tab=[TAB(9,[[t,[*HANG,0,0,-4]],[t9,[*HANG,0,0,-1]]])]),lv=DARK,sp=HL,env=dict(room=.5))
t=t9;t9=a('03b')-.18
shot('03d',t,two(t,t9,[LX+.20,-.62,LZ+.11,LX+.060,-.03,LZ+.030,55,0,5.6],[LX+.17,-.60,LZ+.10,LX+.055,-.03,LZ+.030,55,0,5.6],'lin'),K('main',11*C+17,u=[[t,[0.]*8],[t+.2,[0.]*8],[t9-.1,[0.,.45,0.,0.,0.,0.,0.,0.]]],wt=[['W1',7,1,.8]]),lv=dict(wall1=.6),sp=[dict(p=[LX-.8,-1.9,LZ+1.0],a=[LX,0,LZ],w=16,deg=24)])
# the question on paper, on the floor of the gallery; GPT-3 would cut it into the same five pieces
EM=.06666;FY=-5.0;FX=-1.02;WP=[3*EM,4*EM,4*EM,3.5*EM,1.5*EM];X0=FX-sum(WP)/2;XP=[X0+sum(WP[:i])+WP[i]/2 for i in range(5)];GAPX=.285;XQ=[FX+(i-2)*GAPX for i in range(5)];ZP=.0032
RZ=[-1.2,.8,-.6,1.4,-1.0]
def piece(i,k):
    "piece i of the question; k: keys of its state, 0 = one strip, 1 = apart"
    return dict(n=f'pc{i}',f=f'pc_{i}.jpg',w=WP[i],h=.148,bend=.0006*(1-(i==4)*.6),at=[[t_,[XP[i]+(XQ[i]-XP[i])*v,FY+.004*(i%2)*v,ZP,0,0,RZ[i]*v],*e] for t_,v,*e in k])
def fotoprint(k):return dict(n='foto',f='photo.jpg',w=.205,h=.196,rough=.22,spec=.5,bend=.001,at=k)
FOT=[XQ[0]-.325,FY+.01,.0034,0,0,2.5]
t=t9;t9=w('03b',"It's")-.16;q=snap(w('03b','cut')+.32,.5);pk=lambda i:[[q+i*.02,0.,'o'],[q+i*.02+.30,.16,'lin'],[snap(w('03b','pieces'),.5)-.02+.03*i,.16,'o'],[snap(w('03b','pieces'),.5)+.50+.03*i,1.]]
FL=[dict(p=[-1.75,-6.7,3.4],a=[-1.12,FY,0],w=120.,deg=34,r=.08)];FE=dict(moon=4.5,table=.4,room=.6)
shot('03e',t,path([(t,[-1.24,-6.52,1.04,-1.26,-5.02,0,37,0,0]),(q,[-1.23,-6.36,.98,-1.25,-5.01,0,36.5,0,0]),(q+1.6,[-1.20,-6.50,1.08,-1.215,-5.00,0,35,0,0]),(t9,[-1.21,-6.45,1.06,-1.215,-5.00,0,35,0,0])]),STILL(c=0,t=.3),p=dict(big=[piece(i,pk(i)) for i in range(5)]+[fotoprint(FOT)]),sp=FL,env=FE)
t=t9;t9=w('03b','GPT')-.18;q=snap(w('03b','part'),.5);LW=[8.5*EM,3.5*EM];LXX=[.62-3.5*EM/2,.62+8.5*EM/2]
def lpiece(i):s_=-1 if i==0 else 1;return dict(n=f'pw{i}',f=f'pw_{i}.jpg',w=LW[i],h=.148,bend=.0006,at=[[q,[LXX[i],FY,ZP,0,0,0],'o'],[q+.45,[LXX[i]+s_*.042,FY+(.003 if i else 0),ZP,0,0,-1.1*s_]]])
shot('03f',t,two(t,t9,[.66,-6.16,.86,.62,-5.01,0,40,0,0],[.64,-6.08,.84,.62,-5.01,0,40,0,0],'lin'),STILL(c=0,t=.3),p=dict(big=[lpiece(0),lpiece(1)]),sp=[dict(p=[.0,-6.7,3.4],a=[.62,FY,0],w=110.,deg=26,r=.08)],env=FE)
t=t9;t9=w('03b','This')-.16;q9=w('03b','fifty')+.05;q=q9-78/24
shot('03g',t,two(t,t9,[-2.146,-2.075,.822,-2.128,-1.79,.781,52,0,3.2],[-2.140,-2.045,.818,-2.128,-1.79,.779,52,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.2),p=dict(phone=dict(PH_AT,pic=[[0,'t0']]+[[q+i/24,f't{i}'] for i in range(79)])))
# along the store of the words, slowing down until TEA hangs in the middle
t=t9;t9=a('03c')-.2;SR=lambda x:[x+.42,-1.78,4.79,x,.10,4.69,44,0,0]
shot('03h',t,[[t,SR(.20),'o'],[t9-.55,SR(1.93),'lin'],[t9,SR(1.93)]],STILL(c=0,t=.3),lv=dict(ON,rods=.8),sp=[dict(p=[.0,-2.6,5.9],a=[1.0,.1,4.6],w=70,deg=34),dict(p=[1.2,-2.6,5.9],a=[2.0,.1,4.6],w=70,deg=32)])
# a brass tablet comes down behind every piece of paper
Q5=[(0,w('03c','is',2)),(1,w('03c','the')),(9,w('03c','tea')),(17,w('03c','hot')),(2,w('03c','question',2)+.02)];LO=[.10+.025*max(0.,-min(TBOT[v]))+.012 for v,_ in Q5];BY=FY+.155
t=t9;t9=a('03d')-.2
def comes(i):v,u=Q5[i];u=snap(u+.05,.25);return TAB(v,[[u-.72,[XQ[i],BY,1.05,0,0,5-2*i],'i'],[u,[XQ[i],BY,LO[i],0,0,2-i],'lin'],[u+.09,[XQ[i],BY,LO[i]+.006,0,0,1.5-i],'lin'],[u+.18,[XQ[i],BY,LO[i],0,0,1.2-i]]],o=f'P.tb{i}')
TL_=[dict(p=[-2.2,-6.9,2.3],a=[-1.05,BY,.12],w=95.,deg=30,r=.07),dict(p=[.3,-6.3,2.0],a=[-.95,BY,.12],w=40.,deg=34,c='cool',r=.10),dict(p=[-1.0,-7.2,.7],a=[-1.02,BY,.14],w=16.,deg=30,r=.2)]
one=lambda i:piece(i,[[0,1.]])
shot('03j',t,path([(t,[-1.02,-6.42,.86,-1.04,-4.97,.045,36,0,0]),(t+2.2,[-1.02,-6.40,.80,-1.03,-4.95,.055,36,0,0]),(t9,[-1.00,-6.28,.70,-1.02,-4.93,.075,36,0,0])]),STILL(c=0,t=.3),p=dict(big=[one(i) for i in range(5)]+[fotoprint(FOT)],tab=[comes(i) for i in range(5)]),sp=TL_,env=FE)
t=t9;t9=a('04a')-.28;u=w('03d','without')-.05;stand=lambda i:TAB(Q5[i][0],[XQ[i],BY,LO[i],0,0,1.2-i],o=f'P.tb{i}')
shot('03k',t,path([(t,[-1.55,-6.22,.72,-1.52,-4.98,.05,40,0,0]),(u-.3,[-1.60,-6.12,.70,-1.56,-4.98,.05,40,0,0]),(t9,[-1.36,-6.16,.70,-1.30,-4.96,.06,40,0,0])]),STILL(c=0,t=.3),p=dict(big=[one(i) for i in range(5)]+[fotoprint([[u,FOT,'i'],[u+.95,[FOT[0]-1.35,FOT[1]-.28,FOT[2],0,0,24.]]])],tab=[stand(i) for i in range(5)]),sp=TL_,env=FE)
# =============================================================== 4. embedding: thirteen numbers, cut into the edges as steps
t=t9;t9=a('04b')-.22;g=w('04a','higher');h=w('04a','thirteen')
shot('04a',t,path([(t,[-1.34,-4.62,1.655,-1.405,-3.62,1.612,50,0,4.]),(w('04a','here')-.1,[-1.36,-4.54,1.650,-1.405,-3.62,1.610,50,0,4.]),(g-.75,[-1.35,-4.52,1.655,-1.380,-3.62,1.620,50,0,4.]),(g+.35,[-1.385,-4.24,1.775,-1.311,-3.62,1.695,54,0,4.]),(h-.75,[-1.365,-4.22,1.765,-1.308,-3.62,1.695,54,0,4.]),(h+.45,[-1.340,-4.46,1.655,-1.348,-3.62,1.62,50,0,4.]),(t9,[-1.345,-4.44,1.650,-1.350,-3.62,1.62,50,0,4.])],.30),STILL(c=0,t=.3),
  p=dict(tab=[TAB(9,[[t,[*HANG,0,0,-7]],[t+9.,[*HANG,0,0,2]],[t9,[*HANG,0,0,-1]]])]),lv=DARK,sp=HL,env=dict(room=.5))
t=t9;t9=a('05a')-.22;H3=lambda x,z=HANG[2]:[x,HANG[1],z];X3=[-1.555,-1.250,-.945];dn=lambda x,u,r=0.:[[u-.85,[*H3(x,3.05),0,0,r+5],'i'],[u-.02,[*H3(x),0,0,r],'lin'],[u+.10,[*H3(x,HANG[2]+.010),0,0,r-1],'lin'],[u+.22,[*H3(x),0,0,r-1.4]],[t9,[*H3(x),0,0,r+1.5]]]
H3L=[dict(p=[-2.6,-5.0,2.9],a=[-1.25,HANG[1],1.6],w=62,deg=30,r=.06),dict(p=[.2,-2.6,2.4],a=[-1.2,HANG[1],1.6],w=34,deg=34,c='cool',r=.05),dict(p=[-1.4,-5.9,1.1],a=[-1.25,HANG[1],1.6],w=22,deg=26,r=.15),dict(p=[-.2,-5.1,2.8],a=[X3[2],HANG[1],1.6],w=44,deg=17,r=.06)]
u2,u3=w('04b','cat'),w('04b','hot');c1,c2=w('04b','corner'),w('04b','same')
shot('04b',t,path([(t,[-1.50,-4.50,1.63,-1.495,-3.62,1.60,50,0,4.]),(c1-.55,[-1.50,-4.47,1.62,-1.495,-3.62,1.59,50,0,4.]),(c1+.45,[-1.48,-4.24,1.60,-1.485,-3.62,1.545,50,0,4.]),(u2-.55,[-1.47,-4.25,1.60,-1.475,-3.62,1.545,50,0,4.]),(u2+.35,[-1.36,-4.58,1.60,-1.375,-3.62,1.560,50,0,4.]),(u3-.60,[-1.34,-4.56,1.60,-1.365,-3.62,1.560,50,0,4.]),(u3+.45,[-1.215,-4.86,1.61,-1.235,-3.62,1.575,50,0,4.]),(w('04b','so')-.15,[-1.205,-4.83,1.60,-1.230,-3.62,1.575,50,0,4.]),(w('04b','same',2)+.35,[-1.335,-4.60,1.585,-1.345,-3.62,1.550,50,0,4.]),(t9,[-1.330,-4.56,1.580,-1.340,-3.62,1.550,50,0,4.])],.30),STILL(c=0,t=.3),
  p=dict(tab=[TAB(9,[[t,[*H3(X3[0]),0,0,-2]],[t9,[*H3(X3[0]),0,0,1]]]),TAB(10,dn(X3[1],u2),o='P.tb1'),TAB(17,dn(X3[2],u3),o='P.tb2')]),lv=DARK,sp=H3L,env=dict(room=.5))
# =============================================================== 5. weight: where a pulley sits on its lever
t=t9;t9=w('05a','This')-.16
shot('05a',t,two(t,t9,[-1.95,-3.3,2.45,-1.75,0,2.35,30,0,0],[-2.12,-2.2,2.55,-2.0,0,2.45,30,0,0],'lin'),K('main',11*C+17),lv=dict(wall1=1.))
UL=lambda x:[0.,x,0.,0.,0.,0.,0.,0.];y=lambda x,n=1:w('05a',x,n);W17=json.load(open(H+'/am/model.json'))['W1'][7][1]
uk=[[0,0.],[y("rod's")+.05,0.],[y('number')+.05,.42],[y('further')-.05,.42],[y('bigger')+.35,1.],[y('tips')-.05,1.],[y('this',2)+.15,-.72],[y('seesaw')-.10,.78],[y('seesaw')+.52,-.30],[y("there's")+.35,0.],                         # the rod comes in, the lever tips to and fro
  [y('pulley',2)-.05,0.],[y('pulley',2)+1.05,1.],[y('halfway')-.45,1.],[y('halfway')+.05,0.],                                            # the pulley at the end
  [y('only')-.10,0.],[y('half')+.35,1.],[y('in')-.42,1.],[y('in')+.05,0.],                                                          # halfway
  [y("doesn't")-.20,0.],[y('move')+.45,1.],[y('on',3)-.25,1.],[y('on',3)+.25,0.],                                                       # in the middle
  [y('goes')-.15,0.],[y('opposite')+.35,1.]]                                                                                            # on the other side; the rod stays there
wk=[[0,1.],[y('halfway')+.10,1.],[y('halfway')+.75,.5],[y('in')+.10,.5],[y('in')+.70,0.],[y('on',3)+.25,0.],[y('side')+.15,-.8],[y('where')-.10,-.8],[y('where')+.45,.45],[y('sits')+.15,.45],[y('determines')+.40,1.],[y('number',3)-.10,W17]]
ukv=[[p[0],UL(p[1])] for p in uk]
t=t9;t9=a('05b')-.22;v=w('05a',"It's")
shot('05b',t,path([(t,[LX+.20,-.80,LZ+.095,LX+.050,-.03,LZ+.018,52,0,0]),(y('pulley')-.3,[LX+.17,-.78,LZ+.085,LX+.050,-.03,LZ+.018,52,0,0]),(y('right')+.1,[LX+.11,-.72,LZ+.060,LX+.035,-.03,LZ+.022,52,0,0]),(y('so',2)-.3,[LX+.05,-.70,LZ+.055,LX+.030,-.03,LZ+.022,52,0,0]),(y('influences')+.2,[LX+.02,-.72,LZ+.055,LX+.025,-.03,LZ+.022,52,0,0]),(v-.45,[LX+.04,-.76,LZ+.060,LX+.035,-.03,LZ+.022,50,0,0]),(v+1.7,[-2.13,-1.55,LZ+.10,-2.10,0,LZ-.05,38,0,0]),(t9,[-2.10,-1.70,LZ+.10,-2.06,0,LZ-.06,37,0,0])],.35),K('main',11*C+17,u=ukv,wt=[['W1',7,1,wk]]),lv=dict(wall1=[[v-.6,.6],[v+1.4,.9]]),sp=[dict(p=[LX-.8,-1.9,LZ+1.0],a=[LX,0,LZ],w=16,deg=24)])
t=t9;t9=w('05b','it',2)-.14;UU=[.97,-.45,.58,-.53,-.86,.54,-.36,-.02]                                                             # one rod after the other moves when the camera comes to it, and comes to rest on the beat: what its pulley does is added to the sum on the screen
TU=[snap(t+.7,1)+BEAT*i-.42 for i in range(8)];uc=[[t,[0.]*8]]+[k for i,x in enumerate(TU) for k in([x,UU[:i]+[0.]*(8-i)],[x+.42,UU[:i+1]+[0.]*(7-i)])];cx=lambda i:-2.84+.297*i
cc=lambda ax,k:[ax-.15-.20*k,-1.25+.06*k,LZ+.10,ax,-.03,LZ+.03+.02*k,40,0,5.6]
shot('05c',t,path([(t,cc(cx(0)+.05,0.))]+[(x+.30,cc(cx(i)+(.09,.07,.04,.02,0.,-.03,-.02,-.03)[i],.13*i)) for i,x in enumerate(TU)]+[(TU[7]+1.25,cc(-.605,1.)),(t9,cc(-.575,1.35))],.35),K('main',11*C+17,u=uc),lv=dict(wall1=.8))
t=t9;t9=a('05c')-.22
shot('05d',t,two(t,t9,[-1.72,-1.75,2.45,-1.72,0,2.35,30,0,0],[-1.66,-4.4,2.35,-1.60,0,2.35,30,0,0],'oi'),K('main',turn(t,t9,11*C+16.8-.5/BEAT*(t9-t),.5)),lv=dict(wall1=1.))
t=t9;t9=w('05c','every',2)-.12
shot('05e',t,[[t,[-1.9,-3.3,2.42,-1.3,0,2.38,28,0,0],'oi'],[t9,[.2,-3.5,2.45,.55,0,2.45,28,0,0]]],K('main',11*C+17),lv=dict(wall1=1.,wall2=1.))
t=t9;t9=w('05c','and')-.12
shot('05f',t,two(t,t9,[1.86,-1.13,4.55,1.99,.10,4.79,55,0,0],[2.02,-1.13,4.55,2.15,.10,4.79,55,0,0],'lin'),STILL(c=0,t=.3),lv=dict(ON,rods=1.),sp=[dict(p=[1.6,-2.6,6.2],a=[2.4,.1,4.7],w=52,deg=40)])
t=t9;t9=w('05c','and',2)-.12;DZ=lambda h:.85+.27*h+.0915;HZ5=DZ(5)                         # the drum at the end of the string of row h; the red mark on its white ring is the small setting
shot('05j',t,two(t,t9,[-.585,-.80,HZ5+.035,-.525,-.05,HZ5-.005,50,0,5.6],[-.560,-.70,HZ5+.030,-.522,-.05,HZ5-.005,50,0,5.6],'lin'),K('main',11*C+17),lv=dict(wall1=.8),sp=[dict(p=[-1.15,-1.7,HZ5+.75],a=[-.52,-.05,HZ5],w=15,deg=22)])
t=t9;t9=w('05c','gpt')-.16
shot('05g',t,two(t,t9,[.55,-10.2,1.65,.35,0,2.75,27,0,0],[.50,-9.7,1.65,.35,0,2.75,27,0,0],'lin'),STILL(c=0,t=.3),lv=ON,env=dict(moon=7.))
t=t9;t9=w('05c','When')-.18;num=[[t-.05+i/12,f'num/n{(i*5+7)%48:02d}.jpg'] for i in range(int((t9-t)*12)+3)]
shot('05h',t,[[t,[-2.150,-2.055,.836,-2.128,-1.79,.800,56,0,3.2],'lin'],[t9,[-2.140,-2.000,.828,-2.128,-1.79,.800,56,0,3.2]]],STILL(c=0,t=.3,tea=1.),p=dict(phone=dict(PH_AT,pic=num,glow=2.8)))
t=t9;t9=a('06a')-.42
shot('05i',t,two(t,t9,[.75,-1.35,2.62,1.55,-.03,2.50,34,0,0],[1.55,-1.35,2.62,2.30,-.03,2.50,34,0,0],'lin'),STILL(c=0,t=.3),lv=dict(ON,wall2=1.))
# =============================================================== 6. the question goes in; one word after another comes out
t=t9;t9=w('06a','The',2)-.14
shot('06a',t,two(t,t9,[2.42,-1.86,1.10,1.93,-.70,.555,46,0,4],[2.36,-1.72,1.04,1.93,-.70,.555,46,0,4],'lin'),K('main',[[t,2*C+16.9,'lin'],[a('06a')+.35,2*C+17.3],[w('06a','tea')-.05,2*C+17.95],[t9,2*C+18.2]]),lv=dict(ON,wall2=.4),sp=[dict(p=[1.2,-2.6,3.0],a=[1.95,-.75,.5],w=50,deg=30)])
t=t9;t9=w('06a','and')-.10
shot('06b',t,[[t,[.22,-1.10,.10,0,0,0,50,0,0]],[t9,[.48,-1.50,.10,0,0,0,42,0,0]]],K('main',[[t,2*C+19.60,'lin'],[t9,2*C+20.98]]),follow='E.tab.9.0',lv=dict(ON,rods=1.),sp=[dict(p=[-1.0,-2.0,1.5],a=[0,0,0],w=60,deg=34,rel=1),dict(p=[1.3,-1.6,.5],a=[0,0,0],w=14,deg=34,rel=1)])
t=t9;t9=w('06a',"What's")-.10;g=snap(w('06a','and')+.10);L=[(g+i*BEAT/2-.12,i,x) for i,x in enumerate(('IS','THE','TEA','HOT','?'))]
answer('06c',t,t9,'main',L,lead=.10,speed=.6)
t=t9;t9=w('06a','and',2)-.14
shot('06d',t,two(t,t9,[-6.98,-1.06,2.07,-5.79,.30,1.26,35,0,0],[-6.90,-.98,2.02,-5.82,.34,1.26,36,0,0],'lin'),K('main',5*C+6.3),lv=dict(carousel=.95,attention=.35))
t=t9;t9=a('06b')-.22
shot('06l',t,two(t,t9,[-2.180,-2.105,.842,-2.150,-1.79,.797,56,0,3.2],[-2.172,-2.070,.838,-2.150,-1.79,.797,56,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.2),p=dict(phone=dict(PH_AT,pic='w10')))
t=t9;t9=w('06b',"I'll")-.16
shot('06e',t,two(t,t9,RING,[-6.86,-1.22,1.98,-5.80,.22,1.26,35,0,0],'lin'),K('main',[[t,5*C+6.3,'lin'],[w('06b','starts')-.10,5*C+6.45,'lin']]+after(turn(w('06b','starts')-.05,t9,5*C+6.75,2),5*C+6.45)),lv=dict(carousel=.9,attention=.4))
t=t9;t9=w('06b','Great')-.62
shot('06f',t,two(t,t9,[-.55,-3.3,3.3,.95,0,3.55,29,0,0],[-.35,-3.2,3.4,1.05,0,3.6,29,0,0],'lin'),K('main',turn(t,t9,5*C+17.5-2/BEAT*(snap(t9-.22,.5)-t),2)),lv=dict(ON,wall2=.7,rods=.8))
t=t9;t9=w('06b','All')-.14
answer('06g',t,t9,'main',[(w('06b','Great'),5,'GREAT'),(w('06b','Question'),6,'QUESTION'),(w('06b','Question')+.55,7,'!')],lead=.45,speed=1.)
t=t9;t9=w('06b','because')-.14
shot('06h',t,two(t,t9,[-6.98,-1.05,2.02,-5.82,.26,1.26,36,0,0],[-6.90,-1.00,1.98,-5.82,.26,1.26,36,0,0],'lin'),K('main',turn(t,t9,8*C+2.4,2)),lv=dict(carousel=.9,attention=.4))
t=t9;t9=w('06b','Each')-.20
shot('06m',t,two(t,t9,[-5.36,-1.86,1.78,-4.86,-.46,1.265,38,0,0],[-5.32,-1.70,1.72,-4.86,-.44,1.265,39,0,0],'lin'),K('main',[[t,8*C+.02,'lin'],[t9,8*C+.35]]),lv=dict(carousel=.95,attention=.3))
t=t9;t9=w('06b','The',4)-.45
shot('06i',t,two(t,t9,[-5.62,-2.12,2.06,-4.95,-.10,1.27,36,0,0],[-5.50,-2.02,2.01,-4.90,-.12,1.27,36,0,0],'lin'),K('main',[[t,7*C+22.6,'lin'],[t+.55,8*C+0.,'lin'],[t9,8*C+.2]]),lv=dict(carousel=.95,attention=.4))
t=t9;t9=a('06c')-.22
answer('06j',t,t9,'main',[(w('06b','The',4),8,'THE'),(w('06b','Tea'),9,'TEA'),(w('06b','Is'),10,'IS')],lead=.30,speed=1.)
t=t9;t9=w('06c','There')-.18
shot('06k',t,two(t,t9,[-5.55,-2.05,2.02,-4.92,-.12,1.27,36,0,0],[-4.98,-1.62,1.80,-4.66,-.16,1.285,42,0,0],'oi'),K('main',[[t,10*C+22.6,'lin'],[t+1.,11*C+0.,'lin'],[t9,11*C+.02]]),lv=dict(carousel=.95,attention=.4))
# the three stages, one picture each: the lamps over the ring, the rods going up, the bar coming down
DIM=dict(moon=4.,room=.45,exposure=.95)
t=t9;t9=w('06c','it')-.14
shot('06n',t,two(t,t9,[-7.05,-1.55,2.22,-5.45,.12,1.30,34,0,0],[-6.98,-1.38,2.15,-5.52,.15,1.30,34,0,0],'lin'),K('main',turn(t,t9,11*C+16.75-2/BEAT*(t9-t),2)),p=dict(bulbs='w'),lv=dict(carousel=.30),env=DIM)
t=t9;t9=w('06c','and')-.10
shot('06o',t,two(t,t9,[2.30,-3.35,3.98,2.55,0,3.80,34,0,0],[2.38,-3.20,3.99,2.58,0,3.81,34,0,0],'lin'),K('main',turn(t,t9,11*C+7.2,2)),lv=dict(rods=.8,wall2=.6))
t=t9;t9=a('07a')-.25
shot('06p',t,two(t,t9,[2.95,-2.55,4.03,3.12,0,3.89,37,0,0],[2.99,-2.45,4.035,3.14,0,3.90,37,0,0],'lin'),K('main',[[t,11*C+17.0,'lin'],[t+.35,11*C+17.155],[snap(w('06c','one',3)+.05,.5),11*C+17.492],[t9,11*C+18.1]]),lv=dict(rods=.75,wall2=.4),sp=[RL(XV(17),w('06c','one',3)-.1,.143)])
# =============================================================== 7. first stage: it looks back
y=lambda x,n=1:w('07a',x,n)
NEW=[-4.385,-1.10,1.445,-4.57,-.14,1.262,48,0,5];NEW2=[-4.400,-1.00,1.415,-4.57,-.14,1.262,48,0,5];NEWL=dict(p=[-5.2,-2.6,2.9],a=[-4.58,-.14,1.27],w=56,deg=13)
t=t9;t9=y('there')-.12
shot('07a',t,two(t,t9,NEW,NEW2,'lin'),K('main',[[t,11*C+.02,'lin'],[t9,11*C+.30]]),lv=dict(carousel=.8),sp=[NEWL])
# three words that could come next come down beside each other
t=t9;t9=y('that')-.16;U3=[y('hot'),y('late'),y('mine')]
def dn1(x,u):q=[[u-.02,[*H3(x),0,0,.4],'lin'],[u+.10,[*H3(x,HANG[2]+.010),0,0,-.6],'lin'],[u+.22,[*H3(x),0,0,-1.]],[t9,[*H3(x),0,0,1.5]]];return [[u-.60,[*H3(x,3.05),0,0,5],'i']]+q
shot('07b',t,path([(t,[-1.23,-5.06,1.61,-1.250,-3.62,1.60,50,0,4.]),(t9,[-1.26,-4.96,1.60,-1.250,-3.62,1.60,50,0,4.])]),STILL(c=0,t=.3),p=dict(tab=[TAB(v,dn1(X3[i],U3[i]),o=f'P.tb{i}') for i,v in enumerate((17,18,23))]),lv=DARK,sp=H3L,env=dict(room=.5))
# the words of the question in the ring
t=t9;t9=a('07b')-.25
shot('07c',t,two(t,t9,[-6.90,-.98,2.02,-5.82,.34,1.26,36,0,0],[-6.95,-.80,2.02,-5.90,.42,1.26,39,0,0],'lin'),K('main',[[t,11*C+.30,'lin'],[t9,11*C+.40]]),lv=dict(carousel=.6),sp=[dict(p=[-7.6,-1.6,3.6],a=[-5.95,.45,1.25],w=150,deg=20,lv=[[y('question')-.3,.1],[y('question')+.1,1.]])])
# IS says what to look for: three of the steps on its lower edge
y=lambda x,n=1:w('07b',x,n)
t=t9;t9=y('and')-.12
shot('07d',t,two(t,t9,NEW,NEW2,'lin'),K('main',[[t,11*C+.02,'lin'],[t9,11*C+.30]]),lv=dict(carousel=.8),sp=[NEWL])
t=t9;t9=y('the',3)-.16
shot('07e',t,path([(t,[-1.34,-4.52,1.560,-1.262,-3.62,1.590,54,0,4.5]),(t+1.3,[-1.33,-4.36,1.525,-1.258,-3.62,1.570,54,0,4.5]),(t9,[-1.30,-4.24,1.520,-1.255,-3.62,1.563,54,0,4.5])],.35),STILL(c=0,t=.3),p=dict(tab=[TAB(0,[[t,[*HANG,0,0,-3]],[t9,[*HANG,0,0,0]]])]),lv=DARK,sp=HL,env=dict(room=.5))
PIN=[-4.80,-1.04,1.665,-4.575,-.14,1.375,50,0,5.6];PIN2=[-4.79,-1.00,1.655,-4.575,-.14,1.375,50,0,5.6];PINL=dict(p=[-6.3,-2.2,3.2],a=[-4.6,-.1,1.35],w=90,deg=24)
t=t9;t9=y('the',4)-.18
shot('07f',t,two(t,t9,[-4.80,-1.10,1.705,-4.58,-.14,1.380,46,0,5.6],[-4.80,-1.06,1.690,-4.58,-.14,1.380,46.5,0,5.6],'lin'),K('main',turn(t,t9,11*C+10.0,1)),p=dict(bulbs='w'),lv=dict(carousel=.55),sp=[PINL])
t=t9;t9=y('the',8)-.62
shot('07g',t,two(t,t9,[-7.05,-1.55,2.22,-5.45,.12,1.30,34,0,0],[-6.98,-1.38,2.15,-5.52,.15,1.30,34,0,0],'lin'),K('main',turn(t,t9,11*C+16.75-2/BEAT*(t9-t),2)),p=dict(bulbs='w'),lv=dict(carousel=.22),env=DIM)
# THE, TEA and HOT go past, in the order in which they stand in the ring; the pins drop on each as it is named
t=t9;t9=a('07c')-.25;e1,e2,e3=snap(y('the',8)+.12,.5),snap(y('tea')+.12,.5),snap(y('hot')+.12,.5)
def tick(e,k):return [[e-.52,11*C+k-.14,'lin'],[e,11*C+k,'lin'],[e+.03,11*C+k+.012,'lin'],[e+.16,11*C+k+.05,'lin']]                      # the ring turns on by one word, the pins drop at e
shot('07h',t,two(t,t9,PIN,PIN2,'lin'),K('main',[[t,11*C+6.90,'lin']]+tick(e1,7.5)+tick(e2,8.5)+tick(e3,9.5)+[[t9,11*C+9.60]]),p=dict(bulbs='w'),lv=dict(carousel=.5),sp=[PINL])
# four numbers of every word go to four dials (IS, THE, TEA, one every two beats); then up the shaft that drives them to the wheel, which stands farther out the better a word matches: HOT, slowly
y=lambda x,n=1:w('07c',x,n)
t=t9;t9=y("that's")-.30;E0=snap(y('four')+.35,1);D_=[(E0+2*BEAT*i,6.5+i) for i in range(3)];r0=y('and')-.02;r1=r0+2.1;W_=[(snap(r1+.12,1),9.5)]
def press(e,k,q=.40,n=.46):"the pins of place k drop at the film time e; the disc turns (ticks k+.05 to k+.38) in the time q*BEAT after it; then the ring goes on";return [[e,11*C+k,'lin'],[e+q*BEAT,11*C+k+.39,'lin'],[e+q*BEAT+.04,11*C+k+.40,'lin']]
ONE=path([(t,[-3.98,-1.735,.945,-3.675,-.3,.405,34.6,0,0]),(r0,[-3.94,-1.69,.925,-3.670,-.3,.398,34.8,0,0]),(r0+.70,[-3.87,-1.62,1.10,-3.61,-.27,.69,36.3,0,0]),(r0+1.60,[-3.58,-1.22,2.05,-3.42,-.13,1.86,46,0,0]),(r1,[-3.50,-1.05,2.36,-3.37,-.1,2.185,50,0,0]),(t9,[-3.47,-.95,2.34,-3.37,-.1,2.185,50,0,0])],.30)
shot('07i',t,ONE,K('main',[[t,11*C+6.12,'lin']]+[q for e,k in D_ for q in press(e,k,.9)]+[q for e,k in W_ for q in press(e,k,2.5)]+[[t9,11*C+W_[-1][1]+.42]]),lv=dict(attention=1.,wall1=.3),
  sp=[dict(p=[-4.4,-2.8,1.9],a=[-3.7,-.3,.4],w=60,deg=34,lv=[[r0+.3,1.],[r0+1.6,.35]]),dict(p=[-4.3,-2.2,3.3],a=[-3.4,-.1,2.2],w=40,deg=24,lv=[[r0+.3,.3],[r0+1.6,1.]])])
# all the lamps, then nearer to TEA and HOT
t=t9;t9=a('07d')-.25
shot('07j',t,path([(t,[-7.05,-1.52,2.21,-5.47,.13,1.30,34,0,0]),(y('here')-.45,[-7.02,-1.40,2.17,-5.52,.15,1.30,34.6,0,0]),(y('tea')+.05,[-7.00,-.66,2.14,-5.94,.38,1.24,42,0,0]),(t9,[-6.97,-.71,2.09,-5.955,.35,1.24,43.5,0,0])],.38),K('main',11*C+16.62),p=dict(bulbs='w'),lv=dict(carousel=.22),env=DIM)
# without the wheel. First the dials: TEA's numbers turn them; then the wheel, from the side
y=lambda x,n=1:w('07d',x,n)
t=t9;t9=y('through')-.12;b0=snap(y("word's")+.15,.5)
shot('07k',t,two(t,t9,[-3.98,-1.735,.945,-3.675,-.3,.405,34.6,0,0],[-3.93,-1.655,.925,-3.665,-.3,.408,35.6,0,0],'lin'),K('main',[[t,11*C+8.42,'lin'],[b0-.06,11*C+8.45,'lin'],[b0,11*C+8.5,'lin'],[b0+1.2*BEAT,11*C+8.89,'lin'],[b0+1.2*BEAT+.05,11*C+8.95,'lin'],[t9,11*C+9.39,'lin']]),lv=dict(attention=1.,wall1=.3),sp=[dict(p=[-4.4,-2.8,1.9],a=[-3.7,-.3,.4],w=60,deg=34)],p=dict(bulbs='w'))
# the wheel from the side: it touches the disc and is turned by it (HOT goes past: far out); then I take it off, a gap opens, the disc goes on turning and the wheel stands still
WHEEL=lambda k:[-2.72-.030*k,-.215,2.42-.008*k,-3.36,-.130,2.195,58,.655-.030*k,4.];WLAMP=[dict(p=[-3.0,-1.7,3.4],a=[-3.36,-.12,2.2],w=40,deg=20),dict(p=[-2.2,-.3,2.9],a=[-3.36,-.12,2.2],w=14,deg=22)]
def word_(e,k,q=1.):"the pins of place k drop at the film time e, the disc turns for q beats";return [[e-.10,11*C+k-.06,'lin'],[e,11*C+k,'lin'],[e+.03,11*C+k+.05,'lin'],[e+.03+q*BEAT,11*C+k+.39,'lin']]
t=t9;t9=y('is')-.18;b0=snap(y('this')+.2,1);l0,l1=y('lift')-.05,y('off')+.14
shot('07l',t,two(t,t9,WHEEL(0),WHEEL(1),'lin'),K('main',[[t,11*C+9.40,'lin'],[b0-.36,11*C+9.45,'lin'],[b0,11*C+9.5,'lin']]+word_(b0,9.5,1.75)[2:]+[[l1,11*C+9.93,'lin'],[l1+.06,11*C+9.95,'lin'],[l1+.40,11*C+10.0,'lin']]+word_(b0+4*BEAT,10.5,1.)+word_(b0+6*BEAT,11.5,1.)[:3]+[[t9,11*C+11.5+.05+.34*(t9-b0-6*BEAT-.03)/BEAT]],lift=[[l0,0.],[l1,.045]],up=.4,hw=11*C+9.895),lv=dict(attention=.45),sp=WLAMP)
t=t9;t9=y('is',3)-.15
answer('07m',t,t9,'tea0',[(y('is'),0,'IS'),(y('the',3),1,'THE'),(y('tea'),2,'TEA'),(y('hot'),3,'HOT'),(y('hot')+.40,4,'?'),(y('the',4),8,'THE'),(y('egg'),9,'EGG'),(y('is',2),10,'IS'),(y('perhaps'),11,'PERHAPS'),(y('hungry'),12,'HUNGRY')],o=dict(lift=.045),p=dict(bulbs='w'))
t=t9;t9=y('it',2)-.14
answer('07n',t,t9,'train0',[(y('is',3),0,'IS'),(y('the',5),1,'THE'),(y('train'),2,'TRAIN'),(y('late'),3,'LATE'),(y('late')+.42,4,'?'),(y('the',6),8,'THE'),(y('egg',2),9,'EGG'),(y('is',4),10,'IS'),(y('perhaps',2),11,'PERHAPS'),(y('hungry',2),12,'HUNGRY')],o=dict(lift=.045),p=dict(bulbs='w'))
t=t9;t9=y('but')-.12
shot('07o',t,two(t,t9,NEW,NEW2,'lin'),K('tea0',10*C+22.9,lift=.045),p=dict(bulbs='w'),lv=dict(carousel=.8),sp=[NEWL])
t=t9;t9=a('08a')-.25
shot('07p',t,two(t,t9,[-7.05,-1.55,2.22,-5.45,.12,1.30,34,0,0],[-7.12,-1.72,2.30,-5.36,.10,1.32,33,0,0],'lin'),K('tea0',turn(t,t9,11*C+2.6,2),lift=.045),p=dict(bulbs='w'),lv=dict(carousel=.45,attention=.35),env=DIM)
# =============================================================== 8. second stage: every word gets a score. First what the numbers on the dials are good for
y=lambda x,n=1:w('08a',x,n)
t=t9;t9=y('so')-.12
b0=snap(y('back')+.12,1)
shot('08a',t,two(t,t9,WHEEL(.6),WHEEL(1.),'lin'),K('main',[[t,11*C+9.5,'lin']]+word_(b0,9.5,.85)[1:]+[[t9,11*C+9.90]],lift=[[y('put')-.05,.045],[y('back')+.05,0.]],up=.4),lv=dict(attention=.45),sp=WLAMP)
# the dials take in TEA and HOT, the ring goes on to the end; then along the eight rods to the foot of the wall
t=t9;t9=y('for')-.30;g1,g2=snap(y('tea')+.05,.5),snap(y('hot')+.05,.5);u=y('but')
shot('08b',t,path([(t,[-3.86,-1.74,.98,-3.72,-.3,.46,34,0,0]),(u-.1,[-3.72,-1.62,.96,-3.62,-.3,.455,34,0,0]),(u+2.4,[-3.02,-1.62,.86,-2.75,-.1,.48,33,0,0]),(t9,[-2.42,-1.80,1.18,-2.18,0,1.02,31,0,0])],.35),K('main',[[t,11*C+7.95,'lin'],[g1-.06,11*C+8.45,'lin'],[g1,11*C+8.5,'lin'],[g1+.40,11*C+8.89,'lin'],[g2-.06,11*C+9.45,'lin'],[g2,11*C+9.5,'lin'],[g2+.75,11*C+9.89,'lin'],[g2+.95,11*C+9.95,'lin'],[t9-.7,11*C+16.885],[t9,11*C+16.89]]),lv=dict(attention=1.,wall1=.75),sp=[dict(p=[-4.4,-2.8,1.9],a=[-3.4,-.3,.4],w=70,deg=40),dict(p=[-3.2,-2.4,1.5],a=[-2.2,-.1,.6],w=48,deg=46,lv=[[u+.8,0.],[u+2.4,1.]])])
# the same HOT, another thing: two of the printed answers
def cardxy(px,py):x,y_=card('fact',0);return (x+(px/900-.5)*.210,y_+(.5-py/634)*.148)
xm_,ym_=card('fact',14);xc_,yc_=card('fact',7);u=y('for',2)
t=t9;t9=y('working')-.18
shot('08c',t,path([(t,[xm_+.045,ym_-.40,.45,xm_+.014,ym_-.004,0,46,0,0]),(u-.40,[xm_+.038,ym_-.375,.425,xm_+.011,ym_-.003,0,46,0,0]),(u+.45,[xc_+.036,yc_-.37,.42,xc_+.011,yc_-.003,0,46,0,0]),(t9,[xc_+.030,yc_-.35,.40,xc_+.009,yc_-.002,0,46,0,0])],.30),K('main',12*C+22.3),
  p=dict(cards=[dict(s='fact')],big=[dict(n='q14',f='fact_14.jpg',s='fact',k=14),dict(n='q7',f='fact_7.jpg',s='fact',k=7)]),sp=[dict(POOL(),lv=.6),dict(p=[xm_-.5,ym_-.9,1.9],a=[xm_-.10,ym_,0],w=26,deg=20,r=.05)],env=NM)
t=t9;t9=a('08b')-.62
shot('08d',t,path([(t,[-2.45,-2.35,1.95,-2.20,0,1.98,31,0,0]),(t9,[-1.74,-4.1,2.35,-1.64,0,2.35,30,0,0])],.35),K('main',turn(t,t9,11*C+7.2,1)),lv=dict(wall1=1.))
# the dials push the rods; one string from its first pulley to its end (row 9: five pulleys pull it in, three let a little out); each rod moves as the camera reaches it, to where it stands after THE TEA IS
y=lambda x,n=1:w('08b',x,n);UE=[.97,-.45,.60,-.53,-.86,.54,-.36,-.02];Z9=.85+.27*9
t=t9;t9=y('and')-.14
shot('08e',t,path([(t,[-3.14,-1.60,.84,-2.93,-.05,.50,33,0,0]),(t9,[-2.98,-1.50,.85,-2.79,-.05,.53,33,0,0])],.30),K('main',[[t,11*C+9.45,'lin'],[y('move')-.10,11*C+9.53,'lin'],[y('rods')+.20,11*C+9.90],[t9,11*C+9.92]]),lv=dict(attention=.5,wall1=1.),sp=[dict(p=[-3.2,-2.4,1.5],a=[-2.3,-.1,.36],w=66,deg=44)])
t=t9;t9=y('if')-.22;cx_=lambda i:-2.84+.297*i;t_i=[t+.75+(t9-.55-t-.75)*i/7 for i in range(8)]
def ride():
    "the eight rods, one after another"
    T_=[t]+sorted({round(q,4) for i in range(8) for q in(t_i[i]-.10,t_i[i]+.42)}|{t9});o=[]
    for q in T_:
        v=[]
        for i in range(8):k=min(1.,max(0.,(q-(t_i[i]-.10))/.52));v.append(round(UE[i]*k*k*(3-2*k),5))
        o.append([round(q,4),v,'lin'])
    return o
shot('08f',t,path([(t,[cx_(0)-.10,-1.12,Z9+.14,cx_(0)+.05,-.03,Z9+.045,38,0,0])]+[(t_i[i],[cx_(i)-.02,-1.10,Z9+.14,cx_(i)+.10,-.03,Z9+.045,38,0,0]) for i in range(8)]+[(t9,[cx_(7)+.12,-1.10,Z9+.14,cx_(7)+.22,-.03,Z9+.045,38,0,0])],.35),K('main',11*C+17,u=ride()),lv=dict(wall1=.95),sp=[dict(p=[-2.6,-2.3,Z9+1.0],a=[-1.7,0,Z9+.05],w=30,deg=44),dict(p=[-1.2,-2.3,Z9+1.0],a=[-.7,0,Z9+.05],w=30,deg=40)])
# the end of that string: the hand swings out and the bar goes with it. And of another one (row 5), which is let out: its hand stays where it is
def moved(t0,t1):return [[t0,[0.]*8],[t1,UE]]
HC=lambda h,k:[-.70+.04*k,-1.12+.06*k,DZ(h)+.055-.01*k,-.40+.01*k,-.03,DZ(h)+.005,38,0,0]
t=t9;t9=y('if',2)-.18
shot('08g',t,two(t,t9,HC(9,0),HC(9,1),'lin'),K('main',11*C+17,u=moved(y('pulled')-.10,y('passes')+.55)),lv=dict(wall1=.95,wall2=.5),sp=[dict(p=[-1.3,-2.2,DZ(9)+.9],a=[-.4,-.03,DZ(9)],w=22,deg=26)])
t=t9;t9=y('a',2)-.14
shot('08h',t,two(t,t9,HC(5,0),HC(5,1),'lin'),K('main',11*C+17,u=moved(t+.35,y('holds')+.55)),lv=dict(wall1=.95,wall2=.5),sp=[dict(p=[-1.3,-2.2,DZ(5)+.9],a=[-.4,-.03,DZ(5)],w=22,deg=26)])
t=t9;t9=y('and',4)-.12
shot('08i',t,two(t,t9,[-.80,-1.02,DZ(5)+.075,-.50,-.03,DZ(5)+.012,40,0,0],[-.72,-1.18,DZ(5)+.075,-.47,-.03,DZ(5)+.030,36,0,0],'lin'),K('main',11*C+16.95),lv=dict(wall1=.95,wall2=.4))
# all twelve: IS THE TEA HOT holds rows 0, 1, 5 and 11, IS THE CAT ASLEEP holds 2, 4, 7, 8, 9 and 11
CT=[-.02,-5.02,2.44,-.46,0,2.375,31,0,0];CT2=[-.05,-4.92,2.43,-.46,0,2.375,31,0,0];CT3=[-.07,-4.84,2.42,-.46,0,2.375,31,0,0]
t=t9;t9=y('depends')-.10
shot('08j',t,two(t,t9,CT,CT2,'lin'),K('main',11*C+16.95),lv=dict(wall1=.9,wall2=.35))
t=t9;t9=a('08d')-.22
shot('08k',t,two(t,t9,CT2,CT3,'lin'),K('cat',11*C+16.95),lv=dict(wall1=.9,wall2=.35))
# the second wall while HOT goes past the feelers (ticks 9.53 to 9.91): the catch of row 9 pulls its bar along, the bar tips a lever for every word, and the string of HOT lifts its rod from 28 to 113 mm
y=lambda x,n=1:w('08d',x,n);ZB=Z9
t=t9;t9=y('with')-.12
shot('08l',t,[[t,[-.20,-1.72,ZB+.20,.02,0,ZB-.01,42,0,0],'io'],[t9,[.62,-1.72,ZB+.20,.90,0,ZB-.01,42,0,0]]],K('main',11*C+17,u=[[t,[.4*v_ for v_ in UE]],[y('goes')-.1,[.4*v_ for v_ in UE]],[y('wall')+.2,UE]]),lv=dict(wall1=.7,wall2=1.,rods=.5))
t=t9;t9=y('each')-.16
shot('08m',t,two(t,t9,[.55,-4.1,2.45,1.55,0,2.45,29,0,0],[1.35,-4.0,2.45,2.05,0,2.45,29,0,0],'lin'),K('main',turn(t,t9,11*C+8.6,.5)),lv=dict(wall1=.5,wall2=1.))
t=t9;t9=y('cheese')-.62;l0=y('string',2)-.10;l1=y('rod')+.35
shot('08n',t,path([(t,[3.28,-1.75,3.22,3.62,0,3.27,36,0,0]),(l0,[3.28,-1.77,3.28,3.62,0,3.33,36,0,0]),(l1+.1,[3.30,-1.92,4.14,3.64,0,3.98,36,0,0]),(y('and')+.1,[3.30,-1.94,4.17,3.64,0,4.00,36,0,0]),(y('rod',2)+.4,[2.70,-3.02,4.02,2.72,0,3.85,37,0,0]),(t9,[2.70,-2.99,4.02,2.72,0,3.85,37,0,0])],.35),K('main',[[t,11*C+9.53,'lin'],[l0,11*C+9.54,'lin'],[l1,11*C+9.91],[y('high')-.1,11*C+9.93],[t9-.2,11*C+16.95]]),lv=dict(wall2=[[y('and'),1.],[y('rod',2)+.4,.3]],rods=[[y('rod',2),.75],[t9-.1,.60]]))
t=t9;t9=a('08e')-.22;RC_=[(14,'cheese',-.099,-.35),(7,'not',.080,-.55),(8,'perhaps',.105,.60),(17,'hot',.143,-.35)]
def hold_(x_,s0,s1,r,dx):"a lamp for a rod while it is talked about, half as bright afterwards";return dict(RL(x_,s0,r,dx=dx),lv=[[s0-.25,0.],[s0+.1,1.],[s1-.2,1.],[s1+.25,.35]])
E4=[y('cheese'),y('not'),y('perhaps'),y('hot',2),t9+9.]
_t8=t9;_l9=w('08e','lands');_e9=w('08e','and')-.12
PICK=path([(t,[2.70,-2.99,4.02,2.72,0,3.85,37,0,0]),(_t8-.3,[2.62,-2.88,4.04,2.61,0,3.87,37,0,0]),(_l9-.25,[2.94,-2.28,3.97,3.22,0,3.90,37,0,0]),(_e9,[2.97,-2.22,3.97,3.27,0,3.90,37,0,0])],.35)
shot('08o',t,PICK,K('main',[[t,11*C+16.95,'lin'],[t9,11*C+17.0]]),lv=dict(rods=.60,wall2=.3),sp=[hold_(XV(v),E4[i],E4[i+1],r,dx) for i,(v,_,r,dx) in enumerate(RC_)])
# =============================================================== 9. third stage: it picks one
y=lambda x,n=1:w('08e',x,n);hb=y('comes')
t=t9;t9=y('and')-.12
shot('09a',t,PICK,K('main',[[t,11*C+17.0,'lin'],[y('bar')-.05,11*C+17.155],[snap(y('lands')+.04,.5),11*C+17.492],[t9,11*C+18.1]]),lv=dict(rods=[[t,.60],[y('bar'),.8]],wall2=.3),sp=[dict(RL(x_,t,r_,dx=dx_),lv=v_) for x_,r_,dx_,v_ in ((XV(14),-.099,-.35,.35),(XV(7),.080,-.55,.35),(XV(8),.105,.60,.35),(XV(17),.143,-.35,1.))])
t=t9;t9=y('the',3)-.14
answer('09b',t,t9,'main',[(y('hot'),11,'HOT')],lead=.62,speed=1.,p=dict(bulbs='w'))
t=t9;t9=y('stop')-.30
shot('09c',t,two(t,t9,[-6.98,-1.30,2.10,-5.70,.18,1.28,35,0,0],[-6.94,-1.26,2.08,-5.70,.18,1.28,35,0,0],'lin'),K('main',turn(t,t9,12*C+4.6,4)),lv=dict(carousel=.55,attention=.5),p=dict(bulbs='w'))
t=t9;t9=y("it's")-.14;g=y('and',2)
shot('09d',t,[[t,DROP,'lin'],[g-.02,DROP2,'step'],[g,[-6.02,-1.52,2.02,-5.0,-.33,1.24,38,0,0],'lin'],[t9,[-5.90,-1.44,1.96,-4.97,-.33,1.24,38,0,0]]],K('main',drops([(y('stop')+.05,12,'.')],lead=.3)),sp=[dict(BACK,lv=[[g-.01,1.,'step'],[g,0.]]),dict(FRONT,lv=[[g-.01,1.,'step'],[g,0.]])],lv=dict(carousel=[[g-.01,.4,'step'],[g,1.]]),p=dict(bulbs='w'))
END=12*C+22.3
t=t9;t9=a('08f')-.30;x_,y_=card('fact',0)
shot('09e',t,two(t,t9,[x_+.06,y_-.42,.47,x_+.02,y_-.004,0,46,0,0],[x_+.04,y_-.36,.41,x_+.012,y_-.002,0,46,0,0],'lin'),K('main',END),p=dict(cards=[dict(s='fact')],big=[dict(n='q0',f='fact_0.jpg',s='fact',k=0)]),sp=[dict(POOL(),lv=.6),dict(p=[x_-.5,y_-.9,1.9],a=[x_,y_,0],w=22,deg=14,r=.05)],env=NM)
# the photograph went in the same way: cut into squares, and every square is a token like a word
y=lambda x,n=1:w('08f',x,n)
t=t9;t9=y('and')-.12;q=y('cut')-.10
shot('09f',t,two(t,t9,[-2.146,-2.055,.812,-2.128,-1.79,.784,54,0,3.2],[-2.138,-2.005,.808,-2.128,-1.79,.784,54,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.),p=dict(phone=dict(PH_AT,pic=[[0,'w10'],[y('the',3)-.06,'k0']]+[[q+i*.055,f'k{i}'] for i in range(1,11)]+[[q+.62+i*.045,f'k{10+i}'] for i in range(1,11)])))
SQS=[dict(n=f'sq{i}',f=f'sq_{i}.jpg',slot=5+j_,front=0,w=.196,h=.196,rough=.25,spec=.4,bend=.001,back=[.82,.81,.78]) for j_,i in enumerate((8,7,6,5,3,4,0,2,1))]                      # in the order in which they fall; the last three show steam and stand where one sees them best
t=t9;t9=y('they')-.16;g=snap(t+.45,.5)
shot('09g',t,two(t,t9,[-6.95,-1.02,2.10,-5.93,.20,1.25,38,0,0],[-6.90,-.94,2.05,-5.94,.22,1.25,38,0,0],'lin'),K('main',4*C+23.6),p=dict(big=[dict(s_,z=[[g+i*BEAT/4-.30,2.05,'i'],[g+i*BEAT/4,1.25,'lin'],[g+i*BEAT/4+.07,1.262,'lin'],[g+i*BEAT/4+.15,1.25]]) for i,s_ in enumerate(SQS)]),lv=dict(carousel=.8,attention=.3))
t=t9;t9=a('09a')-.45;WQ=[.04,.05,.10,.12,.06,.02,.03,.03,.03,.08,.10,.62,.70,.66,0.,0.];g=y('looked')
shot('09h',t,path([(t,[-7.02,-1.42,2.20,-5.55,.16,1.28,34,0,0]),(g-.30,[-6.98,-1.36,2.16,-5.57,.18,1.28,34.5,0,0]),(t9-.25,[-6.98,-.98,2.00,-5.97,.27,1.27,41,0,0]),(t9,[-6.98,-.97,1.995,-5.975,.275,1.27,41.2,0,0])],.35),K('main',4*C+23.6),p=dict(big=[dict(s_,z=1.25) for s_ in SQS],bulbs=dict(w=[[t,[0.]*16],[g-.1,[0.]*16],[g+.55,WQ]])),lv=dict(carousel=[[g-.3,.9],[g+.5,.35]],attention=.3))
# the tea and the temperature
y=lambda x,n=1:w('09a',x,n);RD=[2.55,-2.95,4.04,2.72,0,3.85,38,0,0]
t=t9;t9=y('and')-.12
shot('09k',t,two(t,t9,RD,[2.68,-2.82,4.06,2.78,0,3.87,38,0,0],'lin'),K('main',[[t,11*C+17.0,'lin'],[t+.9,11*C+17.155],[t9,11*C+17.156]]),lv=dict(rods=.75,wall2=.4),sp=[RL(XV(17),y('highest')-.1,.143)])
t=t9;t9=y("there's")-.12
shot('09l',t,two(t,t9,[-2.62,-2.22,1.02,-2.25,-1.63,.835,54,0,3.2],[-2.57,-2.20,1.005,-2.25,-1.63,.838,54,0,3.2],'lin'),K('warm',11*C+15.,tea=.35),env=dict(table=2.4))
t=t9;t9=y('which')-.10
shot('09m',t,two(t,t9,[-2.285,-2.03,.972,-2.245,-1.664,.924,62,0,5],[-2.275,-1.98,.965,-2.245,-1.664,.924,62,0,5],'lin'),K('warm',11*C+15.5,tea=.35),env=dict(table=2.4))
t=t9;t9=y('the',4)-.14
shot('09n',t,two(t,t9,[2.62,1.05,.92,1.72,.20,.44,40,0,5],[2.55,1.05,.905,1.68,.20,.44,40,0,5],'lin'),K('warm',turn(t,t9,11*C+15.-1/BEAT*(t9-t),1)),lv=dict(wall2=.4),sp=[dict(p=[3.0,1.35,1.9],a=[1.8,.2,.45],w=170,deg=34,r=.15),dict(p=[1.0,1.3,1.2],a=[1.6,.2,.45],w=60,deg=40,r=.12)])
t=t9;t9=y('the',6)-.10
shot('09o',t,two(t,t9,[-2.27,-1.96,.962,-2.245,-1.664,.924,62,0,5],[-2.268,-1.94,.960,-2.245,-1.664,.924,62,0,5],'lin'),K('warm',11*C+15.5,tea=[[t,.35],[y('tea',2)+.35,1.2]]),env=dict(table=2.4))
t=t9;t9=y('so')-.12
shot('09p',t,two(t,t9,[2.62,-2.62,4.05,2.66,0,3.86,34,0,0],[2.66,-2.55,4.055,2.68,0,3.865,34,0,0],'lin'),K('warm',[[t,11*C+14.4,'lin'],[t9,11*C+16.7]]),lv=dict(rods=.75,wall2=.4),sp=[dict(RL(XV(8),t,.150,dx=.6),lv=.55),dict(RL(XV(17),t,.130),lv=.55)])
t=t9;t9=y('the',8)-.45
shot('09q',t,two(t,t9,[1.34,-1.86,4.14,2.48,0,3.87,31,0,0],[1.42,-1.62,4.14,2.46,0,3.88,31,0,0],'lin'),K('warm',[[t,11*C+16.7,'lin'],[y('when')-.03,11*C+17.0,'lin'],[y('comes')-.08,11*C+17.155,'lin'],[snap(y('down')+.05,.5),11*C+17.468],[t9,11*C+18.0]]),lv=dict(rods=.75,wall2=.4),sp=[dict(RL(XV(8),y('perhaps'),.168),lv=[[y('perhaps')-.2,.3],[y('perhaps')+.2,1.]]),dict(RL(XV(17),t,.138),lv=.45)])   # PERHAPS overtakes HOT while the wheels jog them
t=t9;t9=a('09b')-.30
answer('09r',t,t9,'warm',[(y('the',8),8,'THE'),(y('tea',3),9,'TEA'),(y('is',3),10,'IS'),(y('perhaps',2),11,'PERHAPS'),(y('hot',2),12,'HOT')],lead=.35)
y=lambda x,n=1:w('09b',x,n)
t=t9;t9=y("it's",2)-.18
shot('09s',t,two(t,t9,[-2.30,-2.36,.905,-2.185,-1.70,.815,54,0,2.6],[-2.25,-2.30,.888,-2.180,-1.71,.812,54,0,2.6],'lin'),K('warm',12*C+22.,tea=1.2),fo=[[y('that')-.2,ph],[y('and')-.1,ph],[y('temperature')-.15,cu]],p=dict(phone=dict(PH_AT,pic='w10')),env=dict(table=2.4))
A2=[y('and',2)-.10+i*(a('10a')-1.15-y('and',2)+.10)/6 for i in range(7)];u=y('same')-.05
t=t9;t9=a('10a')-.40
shot('09t',t,two(t,t9,[-2.146,-2.075,.837,-2.128,-1.79,.801,56,0,3.2],[-2.142,-2.040,.833,-2.128,-1.79,.799,56,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.2),p=dict(phone=dict(PH_AT,pic=[[0,'w10']]+[[u+i/24*1.5,f'nx{i}'] for i in range(10)]+dots(u+.66,A2[0]-.03,'ny')+[[v,f'nz{i+1}'] for i,v in enumerate(A2)])))
# =============================================================== 10. where the numbers come from
y=lambda x,n=1:w('10a',x,n);END=12*C+22.3
t=t9;t9=y('nobody')-.16
shot('10a',t,[[t,[4.6,-2.9,2.4,1.3,0,2.3,27,0,0],'oi'],[t9,[3.7,-2.4,2.4,1.0,0,2.3,27,0,0]]],K('main',END),lv=dict(ON,wall1=.7,wall2=.8))
t=t9;t9=y('and')-.10
shot('10b',t,two(t,t9,[-2.75,-1.75,2.75,-1.9,0,2.5,30,0,0],[-2.45,-1.75,2.70,-1.66,0,2.5,30,0,0],'lin'),K('train',0.,round=[[y('at')-.05,800.],[y('pulleys',2)+.38,0.]]),lv=dict(wall1=1.),p=dict(tabs='r0'))
def unlearn(t0,t1,L=(800,400,220,120,70,40,20,8,0)):return [[t0+(t1-t0)*i/(len(L)-1),r] for i,r in enumerate(L)]
t=t9;t9=y('when')-.16
shot('10c',t,two(t,t9,[-1.23,-4.47,1.645,-1.245,-3.62,1.62,50,0,4.],[-1.24,-4.42,1.640,-1.245,-3.62,1.62,50,0,4.],'lin'),STILL(c=0,t=.3),p=dict(tab=[TAB(9,[[t,[*HANG,0,0,2]],[t9,[*HANG,0,0,-1]]],rounds=[[t,800]]+unlearn(y('steps')-.15,y('random')+.10))]),lv=DARK,sp=HL,env=dict(room=.5))
t=t9;t9=y('said')+.02
shot('10d',t,two(t,t9,[-6.98,-1.50,2.16,-5.55,.08,1.29,34,0,0],[-6.92,-1.44,2.12,-5.55,.08,1.29,34,0,0],'lin'),K('r0',[[t,4*C+23.6,'lin'],[t9,5*C+.4]]),lv=dict(carousel=.9,attention=.3),p=dict(tabs='r0'))
r=snap(y('round')+.07,.25);t=t9;t9=y('till')-.05
answer('10e',t,t9,'r0',[(r-.092+BEAT*.25*n,5+i,'ROUND') for i,n in enumerate((0,2,4,5,6,7,8,9,10))],lead=.06,speed=.5,p=dict(tabs='r0'))
t=t9;t9=a('10b')-.30
shot('10f',t,two(t,t9,[-6.7,-2.45,2.45,-5.15,.05,1.28,33,0,0],[-6.55,-2.35,2.35,-5.15,.05,1.28,33,0,0],'lin'),K('r0',15*C+22.5),lv=dict(carousel=.8),p=dict(tabs='r0'))
# the training: the cards; a plate covers the word that has to come; back along the string of HOT
y=lambda x,n=1:w('10b',x,n)
t=t9;t9=y('on')-.14
shot('10g',t,[[t,[2.9,-6.6,1.75,-.2,0,2.3,27,0,0],'oi'],[t9,[2.3,-7.1,1.72,-.4,-.7,1.9,27,0,0]]],K('train',0.,round=0.),p=dict(tabs='r0'),lv=dict(carousel=.4,attention=.4,wall1=.5,wall2=.5,rods=.4),env=dict(moon=7.))
t=t9;t9=y('take')-.18
shot('10h',t,two(t,t9,[-1.62,-7.35,1.65,-1.28,-5.05,0,30,0,0],[-1.50,-7.0,1.60,-1.27,-5.05,0,30,0,0],'oi'),K('main',END),p=dict(cards=[dict(s='fact',mode='fall',t0=t-.85,dt=.030,dur=.8)]),sp=[POOL()],env=NM)
PL_=lambda left,py=285:[cardxy(left,py)[0]+.0595,cardxy(left,py)[1],.0024];cx,cy=cardxy(470,250)
t=t9;t9=y("hot's")-.20                                                        # the plate lies over the word that has to come; when the voice says it, it slides down and the word is there
shot('10i',t,two(t,t9,[cx-.01,cy-.235,.335,cx+.012,cy+.004,0,50,0,8],[cx+.012,cy-.215,.315,cx+.022,cy+.004,0,50,0,8],'lin'),K('main',END),p=dict(cards=[dict(s='fact')],big=[dict(n='q0',f='fact_0.jpg',s='fact',k=0)],plate=[[t,PL_(512)],[y('hot')-.20,PL_(512)],[y('hot')+.14,PL_(512,392)]]),sp=[dict(POOL(),lv=.6),dict(p=[cx-.9,cy-.5,1.5],a=[cx,cy,0],w=10,deg=24,r=.05)],env=NM)
# one step for this one word: at round 0 the machine would say ROUND here. Along the slope of its scores every pulley of the second wall gets a way to go: those on the string of HOT one way, the others a little the other way
Y0_=[0.,.2969,.0050,.0343,.2582,0.,.2213,.0079,0.,0.,.0680,0.]                # what the twelve neurons pass on there (kin.mjs, round 0)
R0_=np.fromfile(H+'/data/rounds.i16',np.int16)[:732]/16384.;W20=R0_[420:708].reshape(24,12);S0_=W20@np.array(Y0_)+R0_[708:];P0_=np.exp(S0_-S0_.max());P0_/=P0_.sum()
DW_=np.outer((np.arange(24)==17)-P0_,Y0_)*.30/((1-P0_[17])*float(np.dot(Y0_,Y0_)))    # so far that HOT's score goes up by .30
def step(t0,t1,u0,u1):return [['W2',v,h,[[t0 if v==17 else u0,round(float(W20[v,h]),4)],[t1 if v==17 else u1,round(float(W20[v,h]+DW_[v,h]),4)]]] for v in range(24) for h in range(12) if Y0_[h]>.002]
HX=XV(17);RX=(XV(17)+XV(20))/2;ZR=lambda h:.765+.27*h
t=t9;t9=y('for')-.16
shot('10j',t,two(t,t9,[RX-.20,-1.72,4.09,RX+.02,0,3.955,44,0,0],[RX-.18,-1.66,4.085,RX+.02,0,3.955,44,0,0],'lin'),K('train',0.,round=0.),lv=dict(wall2=.8,rods=.8),p=dict(tabs='r0'))
t=t9;t9=y('so',2)-.12;zc=(ZR(3)+ZR(4))/2
shot('10j2',t,two(t,t9,[HX-.31,-1.16,zc+.07,HX-.075,0,zc,44,0,0],[HX-.30,-1.10,zc+.06,HX-.075,0,zc,44,0,0],'lin'),K('train',0.,round=0.,wt=step(y('move')-.40,t9,y('move')-.40,t9)),lv=dict(wall2=.9),sp=[dict(p=[HX-.9,-1.9,zc+.8],a=[HX-.05,0,zc],w=24,deg=26)],p=dict(tabs='r0'))
t=t9;t9=y('a',2)-.18
shot('10j3',t,two(t,t9,[RX-.19,-1.66,4.09,RX+.02,0,3.955,44,0,0],[RX-.17,-1.58,4.085,RX+.02,0,3.955,44,0,0],'lin'),K('train',0.,round=0.,wt=step(y('goes')-.10,y('bit')+.25,y('others')-.05,y('down')+.35)),lv=dict(wall2=.8,rods=.8),p=dict(tabs='r0'))
t=t9;t9=y('and',2)-.12
shot('10k',t,two(t,t9,[-1.55,-6.95,1.55,-1.28,-5.05,0,30,0,0],[-1.47,-6.80,1.52,-1.27,-5.05,0,30,0,0],'lin'),K('main',.3),p=dict(cards=[dict(s='fact',mode='wave',t0=t+.10,dt=.032,dur=.60)]),sp=[POOL()],env=NM)
t=t9;t9=y('and',3)-.10
shot('10l',t,two(t,t9,[1.90,-1.60,2.86,1.42,-.03,2.70,40,0,0],[1.80,-1.60,2.85,1.37,-.03,2.70,40,0,0],'lin'),K('train',0.,round=[[y('moved')-.05,0.],[y('moved')+.35,1.]]),lv=dict(wall2=.9),sp=[dict(p=[.7,-1.9,3.4],a=[1.3,0,2.7],w=22,deg=34)],p=dict(tabs='r0'))
t=t9;t9=y("that's")-.14
shot('10m',t,two(t,t9,[-1.33,-4.28,1.62,-1.255,-3.62,1.60,52,0,4.],[-1.31,-4.25,1.615,-1.255,-3.62,1.60,52,0,4.],'lin'),STILL(c=0,t=.3),p=dict(tab=[TAB(9,[[t,[*HANG,0,0,-3]],[t9,[*HANG,0,0,-1]]],rounds=[[y('steps')+.10,0],[y('tiny')+.20,1]])]),lv=DARK,sp=HL,env=dict(room=.5))
t=t9;t9=a('10c')-.30
shot('10n',t,two(t,t9,[3.4,-4.3,2.5,1.0,0,2.45,28,0,0],[3.2,-4.5,2.5,.9,0,2.45,28,0,0],'lin'),K('train',0.,round=1.),lv=dict(ON,wall1=.8,wall2=.9,rods=.6),p=dict(tabs='r0'))
# what it said after 15, 30, 100, 800 rounds
y=lambda x,n=1:w('10c',x,n)
t=t9;t9=y('great')-.2
shot('10o',t,two(t,t9,[-2.75,-1.45,2.62,-1.95,0,2.42,32,0,0],[-2.55,-1.38,2.60,-1.80,0,2.42,32,0,0],'lin'),K('train',0.,round=[[t,1.,'lin'],[t+.3,1.,'s'],[t9-.3,15.]]),lv=dict(wall1=1.),p=dict(tabs='r15'))
t=t9;t9=y('after',2)-.3
answer('10p',t,t9,'r15',[(y('great'),5,'GREAT'),(y('question'),6,'QUESTION'),(y('question')+.42,7,'!'),(y('the'),8,'THE'),(y('great',2),9,'GREAT'),(y('question',2),10,'QUESTION'),(y('question',2)+.42,11,'!'),(y('the',2),12,'THE'),(y('great',3),13,'GREAT'),(y('question',3),14,'QUESTION')],p=dict(tabs='r15'))
t=t9;t9=y('the',3)-.2
shot('10q',t,two(t,t9,[2.35,-1.25,2.45,1.55,-.03,2.30,34,0,0],[2.25,-1.22,2.44,1.48,-.03,2.30,34,0,0],'lin'),K('train',0.,round=[[t+.1,15.],[t9-.25,30.]]),lv=dict(wall2=1.))
t=t9;t9=y('after',3)-.3
answer('10r',t,t9,'r30',[(y('the',3),8,'THE'),(y('egg'),9,'EGG'),(y('is'),10,'IS'),(y('not'),11,'NOT'),(y('hungry'),12,'HUNGRY')],p=dict(tabs='r30'))
t=t9;t9=y('the',4)-.2
shot('10s',t,two(t,t9,[-.75,-1.40,1.75,-1.65,0,1.95,32,0,0],[-.85,-1.36,1.76,-1.72,0,1.95,32,0,0],'lin'),K('train',0.,round=[[t+.1,30.],[t9-.25,100.]]),lv=dict(wall1=1.))
t=t9;t9=y('and')-.2
answer('10t',t,t9,'r100',[(y('the',4),8,'THE'),(y('tea'),9,'TEA'),(y('is',2),10,'IS'),(y('perhaps'),11,'PERHAPS'),(y('hot'),12,'HOT')],p=dict(tabs='r100'))
t=t9;t9=y('it',2)-.05
shot('10u',t,two(t,t9,[.6,-4.4,2.55,.35,0,2.4,27,0,0],[.5,-4.1,2.5,.35,0,2.4,27,0,0],'lin'),K('train',0.,round=[[t,100.],[t+.2,100.,'oi'],[t9-.1,800.]]),lv=dict(wall1=1.,wall2=1.,rods=.6,attention=.4))
t=t9;t9=a('10d')-.35
shot('10v',t,two(t,t9,[-1.55,-7.1,1.62,-1.28,-5.05,0,30,0,0],[-1.42,-6.85,1.58,-1.27,-5.05,0,30,0,0],'oi'),K('main',END),p=dict(cards=[dict(s='fact')]),sp=[POOL()],env=NM)
# the corner again: the things and the properties, from random to alike
y=lambda x,n=1:w('10d',x,n);SX=[-1.70+.245*i for i in range(7)];SV=[9,10,11,12,17,18,19];HZ=lambda i,r=0.:[SX[i],HANG[1],HANG[2],0,0,r];LEARN=(0,3,6,10,15,20,28,40,60,90,150,300,800)
def learn(t0,t1,r0=0):return [[t0+(t1-t0)*i/(len(LEARN)-1),r] for i,r in enumerate(LEARN)]
def seven(t,t9):
    o=[];T0=snap(y('started')-.05);TA=y('ended')-.35,y('it',2)+.10;TB=y('ended',2)-.55,y('different')+.35
    for i,v in enumerate(SV):
        r=([[0,800]]+unlearn(T0,y('random')+.30) if i<2 else [[0,0]])+(learn(*TA) if i<4 else learn(*TB));o.append(TAB(v,[[t,HZ(i,-2+i%3)],[t9,HZ(i,1-i%2)]],o=f'P.tb{i}',rounds=r))
    return o
S7=[dict(p=[-3.0,-5.0,2.9],a=[-1.60,HANG[1],1.6],w=46,deg=28,r=.06),dict(p=[1.1,-5.0,2.9],a=[-.40,HANG[1],1.6],w=52,deg=28,r=.06),dict(p=[.6,-2.6,2.4],a=[-.9,HANG[1],1.6],w=44,deg=38,c='cool',r=.05)]+[dict(p=[x_,-5.9,1.15],a=[-.96+(x_+.96)*.55,HANG[1],1.6],w=13,deg=30,r=.28) for x_ in(-2.55,-1.75,-.96,-.15,.65)]   # brass is a mirror: a row of soft lamps, so that every tablet has one to show
SM=lambda x,d,z=1.60,dz=0.:[x,-3.62-d,z+dz,x+.005,-3.62,z,50,0,round(4.5-1.1*max(0.,d-1.),3)]        # farther away the lens opens wider, so that the machine behind stays soft
t=t9;t9=y('nobody')-.20;x2=(SX[0]+SX[1])/2;x4=(SX[0]+SX[3])/2;x3=(SX[4]+SX[6])/2
shot('10w',t,path([(t,SM(x2,.86)),(y('Moon')-.45,SM(x2+.02,.82)),(y('Moon')+.45,SM(x4,1.42)),(y('and',3)-.25,SM(x4+.03,1.38)),(y('hot')+.55,SM(x3,1.16)),(t9,SM(x3+.02,1.10))],.30),STILL(c=0,t=.3),p=dict(tab=seven(t,t9+9.)),lv=DARK,sp=S7,env=dict(room=.4))
t=t9;t9=a('10e')-.30;xm=(SX[0]+SX[6])/2
shot('10x',t,path([(t,SM(xm,2.62,1.56)),(y('Words',2)-.3,SM(xm,2.57,1.56)),(y('similar'),SM(xm,2.50,1.555)),(t9,SM(xm,2.46,1.555))],.30),STILL(c=0,t=.3),p=dict(tab=[TAB(v,[[t,HZ(i,1-i%2)],[t9,HZ(i,-1+i%3)]],o=f'P.tb{i}') for i,v in enumerate(SV)]),lv=DARK,sp=S7,env=dict(room=.4))
# no place that says it: a pulley on the string of HOT itself pushed to the middle, and HOT still stands highest (row 8: 1.39 against 1.31); one of the six with which PERHAPS wins (row 9)
y=lambda x,n=1:w('10e',x,n);PX=XV(17);ZQ=lambda h:.765+.27*h
t=t9;t9=y('i')-.20
shot('10y',t,[[t,[-.2,-3.9,2.3,-1.2,0,2.3,29,0,0],'oi'],[t9,[1.3,-3.3,2.6,1.35,0,2.75,29,0,0]]],K('main',turn(t,t9,9*C+17.5-1/BEAT*(t9-t),1)),lv=ON)
P2_=lambda h,k:[PX-.70+.03*k,-.62+.03*k,ZQ(h)+.07,PX+.012,-.03,ZQ(h)+.030,54,0,6]
t=t9;t9=y('and',2)-.14
shot('10z',t,two(t,t9,P2_(8,0),P2_(8,1),'lin'),K('main',11*C+17.,wt=[['W2',17,8,[[y('push')-.05,.72],[y('middle')+.10,0.]]]]),lv=dict(wall2=.9),sp=[dict(p=[PX-.9,-1.9,ZQ(8)+.8],a=[PX,0,ZQ(8)],w=16,deg=24)])
t=t9;t9=y('or')-.12
shot('10A1',t,two(t,t9,[2.60,-2.86,4.00,2.66,0,3.87,36,0,0],[2.63,-2.76,4.005,2.68,0,3.88,36,0,0],'lin'),K('main',[[t,11*C+17.0,'lin'],[t+.5,11*C+17.155],[snap(y('hot',2)+.05,.5),11*C+17.52],[t9,11*C+18.0]],wt=[['W2',17,8,[[0,0.]]]]),lv=dict(rods=.75,wall2=.4),sp=[RL(XV(17),y('hot',2)-.1,.12),dict(RL(XV(8),t,.105,dx=.6),lv=.45)])
t=t9;t9=y('what')-.22
shot('10B1',t,two(t,t9,P2_(9,0),P2_(9,1),'lin'),K('main',11*C+17.,wt=[['W2',17,8,[[0,.72]]],['W2',17,9,[[y('perhaps')-.30,.72],[y('hot',3)+.05,0.]]]]),lv=dict(wall2=.9),sp=[dict(p=[PX-.9,-1.9,ZQ(9)+.8],a=[PX,0,ZQ(9)],w=16,deg=24)])
t=t9;t9=a('10f')-.30
shot('10D1',t,two(t,t9,[1.95,-1.9,2.85,1.6,0,2.75,28,0,0],[.75,-4.7,2.55,.45,0,2.42,28,0,0],'oi'),K('main',END),lv=dict(wall1=1.,wall2=1.))
y=lambda x,n=1:w('10f',x,n)
t=t9;t9=y('when')-.25
shot('10E1',t,[[t,[-1.3,-7.6,1.15,-1.2,-5.0,.1,28,0,0],'oi'],[t9,[-1.6,-12.6,3.6,-1.0,-3.6,.9,25,0,0]]],K('main',.3),p=dict(cards=[dict(s='fact')],sea=1),sp=[POOL(lv=.7)],lv=dict(carousel=.3,attention=.3,wall1=.3,wall2=.3),env=dict(NM,moon=10.,room=1.2))
P2=[1.49,2.655];kz=2.74+.0477;yk=[[t,[1.40,-.20,kz,0.]],[t+.75,[1.40,-.0445,kz,0.]],[y('stay')-.30,[1.40,-.0445,kz,0.]],[y('stay')+.35,[1.40,-.0445,kz,-205.]]]
t=t9;t9=y('talking')-.18;z=P2[1]+.02
shot('10F1',t,two(t,t9,[1.66,-.55,z+.10,1.442,-.03,z+.035,58,0,6],[1.63,-.52,z+.095,1.442,-.03,z+.035,58,0,6],'lin'),K('main',END),p=dict(key=[[q[0]+t-yk[0][0],q[1]] if i<2 else q for i,q in enumerate(yk)]),lv=dict(wall2=.9),sp=[dict(p=[.9,-1.9,z+.8],a=[1.48,0,z],w=12,deg=24)])
t=t9;t9=a('11a')-.45;M0,M1=[-.70,.20,.32],[-.72,-.42,.30]
shot('10G1',t,two(t,t9,[2.6,-7.4,1.75,-2.0,0,1.95,26,0,0],[2.2,-7.2,1.75,-2.1,0,1.95,26,0,0],'lin'),K('main',turn(t,t9,2*C+2.,2)),lv=dict(carousel=.35,attention=.35,wall1=.45,wall2=.45,rods=.3),env=dict(moon=16.,room=.45,moondir=[[t,M0,'lin'],[t9,M1]],candle=1.,wax=[[t,1.],[t9,.45]]))
# =============================================================== 11. making things up: the same question without the photograph
y=lambda x,n=1:w('11a',x,n);NG=dict(moon=7.,table=.6)
t=t9;t9=y('This')-.16
shot('11a',t,two(t,t9,[-2.30,-2.30,.90,-2.195,-1.70,.815,56,0,2.4],[-2.265,-2.27,.888,-2.20,-1.70,.815,56,0,2.4],'lin'),STILL(c=0,t=.3,tea=1.3),fo=[[t,ph]],p=dict(phone=dict(PH_AT,pic='a_t0')))
q0=y('same')-.05;TY=[q0+.02+i*.105 for i in range(1,10)];sd=TY[-1]+.42;aw=[y('yes')]+[y('you')-.03,y('can'),y('see'),y('steam'),y('rising'),y('from'),y('the',4),y('tea')]
t=t9;t9=y('it',2)-.16
shot('11b',t,path([(t,[-2.160,-2.120,.846,-2.130,-1.79,.800,56,0,3.2]),(t9,[-2.142,-2.035,.834,-2.128,-1.79,.803,56,0,3.2])]),STILL(c=0,t=.3,tea=1.3),p=dict(phone=dict(PH_AT,pic=[[0,'a_t0']]+[[u,f'a_t{i+1}'] for i,u in enumerate(TY)]+[[sd+i/24,f'a_s{i}'] for i in range(6)]+dots(sd+.45,aw[0]-.10,'a_d')+[[u,f'a_w{i+1}'] for i,u in enumerate(aw)])))
t=t9;t9=y('I',2)-.18
shot('11b2',t,two(t,t9,[-2.62,-2.05,.905,-2.235,-1.645,.815,54,0,3.0],[-2.60,-2.03,.90,-2.235,-1.645,.815,54,0,3.0],'lin'),STILL(c=0,t=.3,tea=1.3),p=dict(phone=dict(PH_AT,pic='a_w9')))
t=t9;t9=a('11b')-.30
shot('11c',t,path([(t,[-1.50,-7.45,1.25,-1.22,-4.80,.05,30,0,0]),(y('times')+.2,[-1.36,-6.95,1.62,-1.22,-5.02,0,30,0,0]),(t9,[-1.30,-6.72,1.80,-1.24,-5.03,0,30,0,0])],.35),STILL(c=0,t=.3),p=dict(cards=[dict(s='sol',mode='fall',t0=t+.10,dt=.015,dur=.85)]),sp=[POOL()],env=NM)
y=lambda x,n=1:w('11b',x,n);TABL=dict(o='P.tea',v=9,at=[-2.262,-1.745,.790,-27,0,3])
t=t9;t9=y("I'll")-.18
shot('11d',t,two(t,t9,[-2.06,-2.19,.80,-1.95,-1.0,.955,24,0,2.8],[-2.065,-2.13,.80,-1.96,-1.0,.955,24,0,2.8],'lin'),K('gap',.2,tea=.4),fo=[[y('this')-.05,ph],[y('machine')+.45,[-2.0,0,1.6]]],p=dict(phone=dict(PH_AT,pic='a_w9')),lv=ON)
t=t9;t9=y('Is')-.35
shot('11e',t,two(t,t9,[-2.42,-2.36,1.02,-2.26,-1.72,.80,50,0,3.2],[-2.37,-2.32,1.00,-2.26,-1.72,.80,50,0,3.2],'lin'),K('gap',.2,tea=1.3),p=dict(tab=[TABL]),env=dict(table=2.4))
t=t9;t9=a('11c')-.28
answer('11f',t,t9,'gap',[(y('is'),0,'IS'),(y('the',2),1,'THE'),(y('hot'),3,'HOT'),(y('hot')+.38,4,'?')],lead=.25,speed=.9)
y=lambda x,n=1:w('11c',x,n)
t=t9;t9=a('11d')-.28
answer('11g',t,t9,'gap',[(y('great'),5,'GREAT'),(y('question'),6,'QUESTION'),(y('question')+.42,7,'!'),(y('the'),8,'THE'),(y('tea'),9,'TEA'),(y('is'),10,'IS'),(y('hot'),11,'HOT'),(y('hot')+.42,12,'.')])
y=lambda x,n=1:w('11d',x,n)
t=t9;t9=y('even')-.14
shot('11h',t,two(t,t9,NEW,NEW2,'lin'),K('gap',[[t,9*C+.02,'lin'],[t9,9*C+.30]],tea=.3),lv=dict(carousel=.8),sp=[NEWL])
t=t9;t9=y('it',3)-.18
shot('11h2',t,two(t,t9,[-6.98,-1.12,1.99,-5.99,-.02,1.27,40,0,0],[-6.95,-1.04,1.95,-6.00,-.02,1.27,41,0,0],'lin'),K('gap',[[t,9*C+.30,'lin'],[t9,9*C+.42]],tea=.3),lv=dict(carousel=.45),sp=[WL(202,up(t+.30,.25))])
t=t9;t9=y('so')-.14;x_,y_=card('fact',0)
shot('11i',t,two(t,t9,[x_+.03,y_-.36,.42,x_+.012,y_-.004,0,46,0,0],[x_+.02,y_-.33,.39,x_+.008,y_-.002,0,46,0,0],'lin'),K('gap',.3),p=dict(cards=[dict(s='fact')],big=[dict(n='q0',f='fact_0.jpg',s='fact',k=0)]),sp=[dict(POOL(),lv=.6),dict(p=[x_-.5,y_-.9,1.9],a=[x_,y_,0],w=22,deg=14,r=.05)],env=NM)
t=t9;t9=y('tea',2)-.14
shot('11j',t,two(t,t9,[-6.98,-.98,2.02,-5.92,.34,1.26,40,0,0],[-6.95,-.93,1.99,-5.92,.32,1.26,41,0,0],'lin'),K('gap',9*C+2.7,tea=.3),lv=dict(carousel=.22),sp=[WL(180,up(y('hot',2)-.05))])
t=t9;t9=a('11e')-.28
shot('11k',t,two(t,t9,[1.75,-2.70,4.06,2.05,0,3.87,38,0,0],[1.85,-2.50,4.08,2.05,0,3.90,38,0,0],'lin'),K('gap',[[t,9*C+17.0,'lin'],[y('gets',2)-.05,9*C+17.155],[snap(y('highest')+.15,.5),9*C+17.57],[t9,9*C+18.25]],tea=.3),lv=dict(rods=.75,wall2=.4),sp=[RL(XV(9),y('tea',2),.054,dx=-1.0)])
y=lambda x,n=1:w('11e',x,n)
t=t9;t9=y('But')-.16
shot('11m',t,two(t,t9,[-6.98,-1.10,1.98,-5.98,.16,1.27,42,0,0],[-6.92,-1.00,1.92,-6.00,.16,1.27,44,0,0],'lin'),K('gap',12*C+14.6,tea=.3),lv=dict(carousel=.5),sp=[WL(180,up(t+.45,.3))])
t=t9;t9=y('it',2)-.14
shot('11n',t,[[t,[-4.1,-3.7,2.1,-3.8,0,1.9,30,0,0],'oi'],[t9,[-2.3,-3.9,2.3,-2.1,0,2.2,30,0,0]]],K('gap',turn(t,t9,9*C+3.5,1),tea=.3),lv=ON)
t=t9;t9=y('worked')-.12
shot('11o',t,two(t,t9,PIN,PIN2,'lin'),K('gap',turn(t,t9,9*C+11.3,1),tea=.3),p=dict(bulbs='w'),lv=dict(carousel=.5,attention=.4),sp=[PINL])
t=t9;t9=y('and')-.10
shot('11p',t,two(t,t9,[-2.05,-1.55,2.62,-1.55,-.03,2.44,36,0,0],[-1.80,-1.50,2.60,-1.35,-.03,2.44,36,0,0],'lin'),K('gap',turn(t,t9,9*C+9.6,1),tea=.3),lv=dict(wall1=1.))
t=t9;t9=y('No')-.16
shot('11q',t,two(t,t9,[1.70,-2.62,4.07,2.05,0,3.88,38,0,0],[1.78,-2.52,4.08,2.05,0,3.89,38,0,0],'lin'),K('gap',[[t,9*C+17.0,'lin'],[y('picked')+.05,9*C+17.155],[snap(y('highest')+.10,.5),9*C+17.57],[t9,9*C+18.1]],tea=.3),lv=dict(rods=.75,wall2=.4),sp=[RL(XV(9),y('highest')-.2,.054,dx=-1.0)])
t=t9;t9=a('11h')-.28
shot('11r',t,[[t,[-3.4,-6.2,2.2,-2.0,0,2.2,28,0,0],'oi'],[t9,[1.9,-6.0,2.5,1.2,0,2.4,28,0,0]]],K('main',turn(t,t9,9*C+17.5-1/BEAT*(snap(b('11e')+.4,1)-t),1)),lv=dict(ON,wall1=.8,wall2=.8))
y=lambda x,n=1:w('11h',x,n)
t=t9;t9=y('or')-.10
shot('11y',t,two(t,t9,[-2.158,-2.112,.845,-2.130,-1.79,.802,56,0,3.2],[-2.150,-2.070,.838,-2.128,-1.79,.803,56,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.2),p=dict(phone=dict(PH_AT,pic=[[0,'np0']]+[[y('helps')+.02+i/24,f'np{i+1}'] for i in range(9)])))
SQ2=[dict(s_,z=1.25) for s_ in SQS];z2=snap(y('chatbot')-.05,.5)
def dropz(u):return [[u-.35,1.95],[u-.02,1.25],[u+.10,1.262],[u+.22,1.25]]
t=t9;t9=y('Then')-.22
shot('11z',t,two(t,t9,[-6.98,-.86,2.08,-5.98,.38,1.26,41,0,0],[-6.95,-.80,2.04,-5.99,.39,1.26,42,0,0],'lin'),K('main',5*C+2.),p=dict(big=SQ2+[dict(n='page',f='page.jpg',slot=14,front=0,w=.205,h=.1833,z=dropz(z2))]),lv=dict(carousel=.8,attention=.3))
W2_=[.04,.05,.10,.12,.06,.02,.03,.03,.03,.08,.10,.55,.62,.66,.75,0.];g=y('attention')
t=t9;t9=a('12a')-.38
shot('11Z1',t,path([(t,[-7.02,-1.42,2.20,-5.55,.16,1.28,34,0,0]),(g-.30,[-6.98,-1.36,2.16,-5.57,.18,1.28,34.5,0,0]),(t9-.25,[-6.98,-1.06,2.02,-5.93,.20,1.27,40,0,0]),(t9,[-6.98,-1.05,2.015,-5.935,.205,1.27,40.2,0,0])],.35),K('main',5*C+2.),p=dict(big=SQ2+[dict(n='page',f='page.jpg',slot=14,front=0,w=.205,h=.1833,z=1.25)],bulbs=dict(w=[[t,[0.]*16],[g-.1,[0.]*16],[y('find')+.1,W2_]])),lv=dict(carousel=[[g-.3,.9],[g+.7,.35]],attention=.3))
# =============================================================== 12. bigger
y=lambda x,n=1:w('12a',x,n)
t=t9;t9=y('gpt')-.14
shot('12a',t,two(t,t9,[-3.04,-4.80,2.72,-2.94,0,2.17,26.4,0,0],[-3.17,-5.42,2.92,-3.10,0,2.20,26,0,0],'lin'),K('main',turn(t,t9,9*C+8.5-1/BEAT*(t9-t),1)),lv=dict(ON,attention=.9,wall1=.9,wall2=.2,rods=.2),p=dict(bulbs='w'))      # wide, with everything that is called a layer in it: the outlines are drawn by l12a in over.py
shot('F1',t9,[[t9,[0,0,0,0,0,0,30,0,0]]],None,field=1)
y=lambda x,n=1:w('12b',x,n)
t=a('12b')-.35;t9=y("That's")-.20
shot('12b',t,two(t,t9,RD,[2.80,-2.70,4.06,2.90,0,3.88,38,0,0],'lin'),K('main',[[t,11*C+16.99,'lin'],[y('work')-.05,11*C+17.155],[snap(y('next')+.06,.5),11*C+17.492],[t9,11*C+18.3]]),lv=dict(rods=.75,wall2=.4),sp=[RL(XV(17),y('next'),.143)])
t=t9;t9=y('and')-.14
shot('12c',t,two(t,t9,[-2.30,-2.30,.90,-2.195,-1.70,.815,56,0,2.4],[-2.265,-2.27,.888,-2.20,-1.70,.815,56,0,2.4],'lin'),STILL(c=0,t=.3,tea=1.3),fo=[[y('photo')-.1,ph],[y("tea's")+.15,cu]],p=dict(phone=dict(PH_AT,pic='w10')))
shot('F2',t9,[[t9,[0,0,0,0,0,0,30,0,0]]],None,field=2)
t=y('Nobody')-.20;t9=y('because')-.12
shot('12d',t,[[t,[1.2,-1.15,3.35,2.35,-.05,3.25,38,0,4],'oi'],[t9,[2.7,-1.15,3.47,3.55,-.05,3.37,38,0,4]]],K('main',turn(t,t9,11*C+5.6,1)),lv=dict(ON,wall2=.9))
shot('F3',t9,[[t9,[0,0,0,0,0,0,30,0,0]]],None,field=3)
# =============================================================== 13. morning
DAWN=dict(dawn=1.,moon=0.,room=0.,table=0.,candle=0.,wax=.04,exposure=.85,glow=0.,sky=5.)
y=lambda x,n=1:w('13a',x,n)
t=a('13a')-1.450;t9=y('Is')-.40
shot('13a',t,two(t,t9,[2.9,-8.2,1.7,-1.6,0,1.95,26,0,0],[2.5,-7.7,1.7,-1.6,0,1.95,26,0,0],'lin'),K('cold',.2,tea=0.),env=DAWN)
t=t9;t9=a('13b')-.28
shot('13b',t,two(t,t9,[-2.56,-2.50,.955,-2.235,-1.64,.842,56,0,4.],[-2.53,-2.47,.95,-2.235,-1.64,.842,56,0,4.],'lin'),K('cold',5*C+.3,tea=0.),env=DAWN)
y=lambda x,n=1:w('13b',x,n)
t=t9;t9=b('13b')+.75
answer('13c',t,t9,'cold',[(y('great'),5,'GREAT'),(y('question'),6,'QUESTION'),(y('question')+.36,7,'!'),(y('the'),8,'THE'),(y('tea'),9,'TEA'),(y('is'),10,'IS'),(y('hot'),11,'HOT'),(y('hot')+.42,12,'.')],env=dict(DAWN,exposure=1.25),lv={})
t=t9;t9=b('13b')+2.7
shot('13d',t,two(t,t9,[-2.42,-2.06,1.05,-2.245,-1.63,.775,60,0,3.2],[-2.38,-2.02,1.03,-2.245,-1.63,.775,60,0,3.2],'lin'),K('cold',12*C+22.3,tea=0.),env=DAWN)
t=t9
shot('13e',t,two(t,TL['dur'],[-.1,-11.4,1.75,-.1,0,2.35,27,0,0],[-.1,-11.1,1.75,-.1,0,2.35,27,0,0],'lin'),K('cold',12*C+22.4,tea=0.),env=DAWN)
