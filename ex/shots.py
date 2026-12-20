# The shots, in order. Run by film.py (which has w, a, b, shot, two).  cam: [place x y z, aim x y z, lens mm, focus (0 = on the aim), f-number (0 = all sharp)]
# Second version of the film: first the photograph and the answer, then token, embedding, weight, then one word followed through the machine.
import numpy as np
ENV0=dict(moon=6.,sky=5.,skycam=.7,room=.8,table=2.5,exposure=.8,candle=1.,wax=1.,glow=.5,moondir=[-.842,.446,.305])
XV=lambda v:-.05+.22*v
C=24                                                                          # ticks in a turn of the machine
PHONE=[-2.128,-1.795,4.];PH_AT=dict(at=PHONE)
K=lambda s,mt,**o:dict(s=s,mt=mt,**({'o':o} if o else {}))
STILL=lambda s='main',c=11,t=16.4,**o:K(s,c*C+t,**o)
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
shot('01b',t,path([(t,[-2.235,-2.36,.888,-2.170,-1.76,.800,56,0,2.8]),(t+1.1,[-2.225,-2.33,.884,-2.166,-1.76,.800,56,0,2.8]),(t9-.4,[-2.160,-2.115,.846,-2.130,-1.79,.802,56,0,3.2]),(t9,[-2.158,-2.112,.845,-2.130,-1.79,.802,56,0,3.2])]),STILL(c=0,t=.3,tea=1.3),fo=[[t,ph]],p=dict(phone=dict(PH_AT,pic=scr)),env=dict(table=2.2))
t=t9;t9=a('01c')-.15
shot('01c',t,two(t,t9,[-2.146,-2.062,.836,-2.128,-1.79,.797,56,0,3.2],[-2.142,-2.040,.833,-2.128,-1.79,.797,56,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.3),p=dict(phone=dict(PH_AT,pic=scr)))
t=t9;t9=a('02a')-.3
shot('01d',t,two(t,t9,[-2.30,-2.30,.90,-2.195,-1.70,.815,56,0,2.4],[-2.255,-2.27,.885,-2.20,-1.70,.815,56,0,2.4],'lin'),STILL(c=0,t=.3,tea=1.3),fo=[[a('01c'),cu],[w('01c','So')-.15,cu],[w('01c','did')+.1,ph]],p=dict(phone=dict(PH_AT,pic='w10')))
# =============================================================== 2. what answered, and one that is slow enough to watch
t=t9;t9=w('02a','So')-.12;num=[];k0=w('02a',"It's")+.10;i=0
while k0+i/12<t9+.2:num.append([k0+i/12,f'num/n{i%48:02d}.jpg']);i+=1
shot('02a',t,[[t,[-2.150,-2.085,.840,-2.128,-1.79,.801,56,0,3.2],'lin'],[k0-.3,[-2.147,-2.065,.837,-2.128,-1.79,.802,56,0,3.2],'i'],[t9,[-2.135,-1.965,.822,-2.128,-1.79,.803,56,0,3.2]]],STILL(c=0,t=.3,tea=1.2),p=dict(phone=dict(PH_AT,pic=[[0,'w10']]+num,glow=[[k0-.1,2.2],[k0+.3,3.2]])))
L0=snap(t9+.42,.5);WIDE=[-1.2,-12.4,1.55,.15,0,3.05,25,0,0];h_=BEAT
t=t9;t9=w('02a','gears')-.12
shot('02b',t,[[t,WIDE,'lin'],[t9,[-1.05,-11.4,1.55,.15,0,3.0,25,0,0]]],K('main',[[t,0.,'lin'],[t9,3.4]]),lv=dict(carousel=on(L0,.62),attention=on(L0+h_,.5),wall1=on(L0+2*h_,.55),wall2=on(L0+3*h_,.62),rods=on(L0+4*h_,.5),tower=on(L0+5*h_,.8)),env=dict(table=1.6,moon=7.))
t=t9;t9=w('02a','pulleys')-.12
shot('02c',t,two(t,t9,[4.95,-1.75,1.40,5.60,-.42,1.27,42,0,5],[5.0,-1.68,1.38,5.60,-.42,1.27,42,0,5],'lin'),K('main',turn(t,t9,5*C+4.,2)),lv=ON,sp=[dict(p=[4.3,-2.6,3.0],a=[5.6,-.42,1.3],w=60,deg=34)])
t=t9;t9=w('02a','string')-.12
shot('02d',t,two(t,t9,[-2.15,-.95,2.98,-1.80,-.03,2.78,42,0,4],[-2.05,-.95,2.98,-1.70,-.03,2.78,42,0,4],'lin'),K('main',turn(t,t9,5*C+9.2,1)),lv=ON)
t=t9;t9=a('02b')-.16
shot('02e',t,two(t,t9,[.9,-1.25,1.75,2.2,0,1.62,34,0,4],[1.06,-1.25,1.72,2.32,0,1.6,34,0,4],'lin'),K('main',turn(t,t9,5*C+9.2,1)),lv=ON)
t=t9;t9=w('02b','You')-.14
shot('02f',t,[[t,[2.7,-3.9,2.45,1.3,0,2.65,30,0,0],'oi'],[t9,[-2.3,-4.1,2.0,-2.7,0,2.1,30,0,0]]],K('main',turn(t,t9,6.6,.5)),lv=ON)
# the cat, three pictures: the words that are there, the word that should come next, that word at the end of the row
t=t9;t9=w('02b','it',3)-.12
shot('02g',t,two(t,t9,[-6.98,-1.62,2.24,-5.42,.02,1.30,34,0,0],[-6.90,-1.56,2.20,-5.42,.02,1.30,34,0,0],'lin'),K('cat',[[t,11*C+.02,'lin'],[t9,11*C+.40]]),lv=dict(carousel=.95,attention=.4))
t=t9;t9=w('02b','and')-.10
shot('02h',t,two(t,t9,[3.62,-2.92,4.02,3.86,0,3.86,38,0,0],[3.74,-2.62,4.06,3.92,0,3.89,38,0,0],'lin'),K('cat',[[t,11*C+17.0,'lin'],[w('02b','should')-.15,11*C+17.155,'lin'],[snap(w('02b','next')+.05,.25),11*C+17.492],[t9,11*C+17.9]]),lv=dict(rods=.75,wall2=.4),sp=[RL(XV(19),w('02b','works',2)+.1,.143)])
t=t9;t9=w('02b','Then')-.14
answer('02i',t,t9,'cat',[(w('02b','end')-.02,11,'ASLEEP')],lead=.5,speed=.9)
t=t9;t9=a('03a')-.3;u=snap(w('02b','Then')+.12)
shot('02j',t,two(t,t9,[-2.158,-2.105,.842,-2.128,-1.79,.800,56,0,3.2],[-2.146,-2.055,.835,-2.128,-1.79,.797,56,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.2),p=dict(phone=dict(PH_AT,pic=dots(t-.2,u)+[[u+BEAT*i,f'g{i+1}'] for i in range(10)])))
# =============================================================== 3. three words: token, embedding, weight. First the token
HL=[dict(p=[-2.3,-4.7,2.7],a=HANG,w=26,deg=20,r=.06),dict(p=[-.2,-2.7,2.3],a=HANG,w=18,deg=22,c='cool',r=.05),dict(p=[-1.5,-5.4,1.2],a=HANG,w=9,deg=20,r=.15)]
DARK=dict(ON,wall1=.35,wall2=.25,rods=.2,carousel=.3)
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
shot('03e',t,path([(t,[-1.10,-6.62,1.06,-1.13,-5.03,0,38,0,0]),(q,[-1.08,-6.34,.99,-1.10,-5.02,0,38,0,0]),(q+1.6,[-1.12,-6.58,1.10,-1.14,-5.00,0,36,0,0]),(t9,[-1.16,-6.50,1.08,-1.14,-5.00,0,36,0,0])]),STILL(c=0,t=.3),p=dict(big=[piece(i,pk(i)) for i in range(5)]+[fotoprint(FOT)]),sp=FL,env=FE)
t=t9;t9=w('03b','GPT')-.18;q=snap(w('03b','part'),.5);LW=[8.5*EM,3.5*EM];LXX=[.62-3.5*EM/2,.62+8.5*EM/2]
def lpiece(i):s_=-1 if i==0 else 1;return dict(n=f'pw{i}',f=f'pw_{i}.jpg',w=LW[i],h=.148,bend=.0006,at=[[q,[LXX[i],FY,ZP,0,0,0],'o'],[q+.45,[LXX[i]+s_*.042,FY+(.003 if i else 0),ZP,0,0,-1.1*s_]]])
shot('03f',t,two(t,t9,[.66,-6.16,.86,.62,-5.01,0,40,0,0],[.64,-6.08,.84,.62,-5.01,0,40,0,0],'lin'),STILL(c=0,t=.3),p=dict(big=[lpiece(0),lpiece(1)]),sp=[dict(p=[.0,-6.7,3.4],a=[.62,FY,0],w=110.,deg=26,r=.08)],env=FE)
t=t9;t9=w('03b','This')-.16;q9=w('03b','thousand')+.10;q=q9-78/24
shot('03g',t,two(t,t9,[-2.146,-2.075,.822,-2.128,-1.79,.781,52,0,3.2],[-2.140,-2.045,.818,-2.128,-1.79,.779,52,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.2),p=dict(phone=dict(PH_AT,pic=[[0,'t0']]+[[q+i/24,f't{i}'] for i in range(79)])))
t=t9;t9=w('03b','and',2)-.06
shot('03h',t,two(t,t9,[.35,-2.25,4.78,.95,0,4.72,38,0,0],[1.95,-2.25,4.78,2.55,0,4.72,38,0,0],'lin'),STILL(c=0,t=.3),lv=dict(ON,rods=.9))
t=t9;t9=a('03c')-.2
shot('03i',t,two(t,t9,[2.44,-1.72,4.76,1.98,.10,4.685,46,0,4],[2.38,-1.66,4.76,1.96,.10,4.685,46,0,4],'lin'),STILL(c=0,t=.3),lv=dict(ON,rods=.8),sp=[dict(p=[1.0,-2.6,5.9],a=[1.9,.1,4.6],w=70,deg=30)])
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
shot('04a',t,path([(t,[-1.20,-4.62,1.665,-1.135,-3.62,1.62,50,0,0]),(w('04a','here')-.1,[-1.18,-4.54,1.655,-1.130,-3.62,1.62,50,0,0]),(g-.75,[-1.19,-4.52,1.655,-1.150,-3.62,1.625,50,0,0]),(g+.35,[-1.33,-4.24,1.775,-1.262,-3.62,1.695,54,0,0]),(h-.75,[-1.31,-4.22,1.765,-1.258,-3.62,1.695,54,0,0]),(h+.45,[-1.235,-4.46,1.655,-1.245,-3.62,1.62,50,0,0]),(t9,[-1.24,-4.44,1.650,-1.247,-3.62,1.62,50,0,0])],.30),STILL(c=0,t=.3),
  p=dict(tab=[TAB(9,[[t,[*HANG,0,0,-7]],[t+9.,[*HANG,0,0,2]],[t9,[*HANG,0,0,-1]]])]),lv=DARK,sp=HL,env=dict(room=.5))
t=t9;t9=a('05a')-.22;H3=lambda x,z=HANG[2]:[x,HANG[1],z];X3=[-1.555,-1.250,-.945];dn=lambda x,u,r=0.:[[u-.85,[*H3(x,3.05),0,0,r+5],'i'],[u-.02,[*H3(x),0,0,r],'lin'],[u+.10,[*H3(x,HANG[2]+.010),0,0,r-1],'lin'],[u+.22,[*H3(x),0,0,r-1.4]],[t9,[*H3(x),0,0,r+1.5]]]
H3L=[dict(p=[-2.6,-5.0,2.9],a=[-1.25,HANG[1],1.6],w=62,deg=30,r=.06),dict(p=[.2,-2.6,2.4],a=[-1.2,HANG[1],1.6],w=34,deg=34,c='cool',r=.05),dict(p=[-1.4,-5.9,1.1],a=[-1.25,HANG[1],1.6],w=22,deg=26,r=.15)]
u2,u3=w('04b','cat'),w('04b','hot');c1,c2=w('04b','corner'),w('04b','same')
shot('04b',t,path([(t,[-1.50,-4.50,1.63,-1.495,-3.62,1.60,50,0,0]),(c1-.55,[-1.50,-4.47,1.62,-1.495,-3.62,1.59,50,0,0]),(c1+.45,[-1.48,-4.24,1.60,-1.485,-3.62,1.545,50,0,0]),(u2-.55,[-1.47,-4.25,1.60,-1.475,-3.62,1.545,50,0,0]),(u2+.35,[-1.36,-4.58,1.60,-1.375,-3.62,1.560,50,0,0]),(u3-.60,[-1.34,-4.56,1.60,-1.365,-3.62,1.560,50,0,0]),(u3+.45,[-1.215,-4.86,1.61,-1.235,-3.62,1.575,50,0,0]),(t9,[-1.205,-4.82,1.60,-1.230,-3.62,1.575,50,0,0])],.30),STILL(c=0,t=.3),
  p=dict(tab=[TAB(9,[[t,[*H3(X3[0]),0,0,-2]],[t9,[*H3(X3[0]),0,0,1]]]),TAB(10,dn(X3[1],u2),o='P.tb1'),TAB(17,dn(X3[2],u3),o='P.tb2')]),lv=DARK,sp=H3L,env=dict(room=.5))
# =============================================================== 5. weight: where a pulley sits on its lever
t=t9;t9=w('05a','This')-.16
shot('05a',t,two(t,t9,[-1.95,-3.3,2.45,-1.75,0,2.35,30,0,0],[-2.12,-2.2,2.55,-2.0,0,2.45,30,0,0],'lin'),K('main',11*C+17),lv=dict(wall1=1.))
UL=lambda x:[0.,x,0.,0.,0.,0.,0.,0.];y=lambda x,n=1:w('05a',x,n);W17=json.load(open(H+'/am/model.json'))['W1'][7][1]
uk=[[0,0.],[y('rod')-.05,0.],[y('number')+.15,.42],[y('further')-.05,.42],[y('bigger')+.35,1.],[y('tips')-.05,1.],[y('this',2)+.15,-.72],[y('seesaw')-.10,.78],[y('seesaw')+.52,-.30],[y("there's")+.35,0.],                         # the rod comes in, the lever tips to and fro
  [y('pulley',2)-.05,0.],[y('pulley',2)+1.05,1.],[y('halfway')-.45,1.],[y('halfway')+.05,0.],                                            # the pulley at the end
  [y('only')-.10,0.],[y('half')+.35,1.],[y('in',2)-.42,1.],[y('in',2)+.05,0.],                                                          # halfway
  [y("doesn't")-.20,0.],[y('move')+.45,1.],[y('on',2)-.25,1.],[y('on',2)+.25,0.],                                                       # in the middle
  [y('goes')-.15,0.],[y('opposite')+.35,1.]]                                                                                            # on the other side; the rod stays there
wk=[[0,1.],[y('halfway')+.10,1.],[y('halfway')+.75,.5],[y('in',2)+.10,.5],[y('in',2)+.70,0.],[y('on',2)+.25,0.],[y('side')+.15,-.8],[y('where')-.10,-.8],[y('sits')+.10,1.],[y('decides')+.05,1.],[y('number',3)-.10,W17]]
ukv=[[p[0],UL(p[1])] for p in uk]
t=t9;t9=a('05b')-.22;v=w('05a',"It's")
shot('05b',t,path([(t,[LX+.20,-.80,LZ+.095,LX+.050,-.03,LZ+.018,52,0,0]),(y('pulley')-.3,[LX+.17,-.78,LZ+.085,LX+.050,-.03,LZ+.018,52,0,0]),(y('right')+.1,[LX+.11,-.72,LZ+.060,LX+.035,-.03,LZ+.022,52,0,0]),(y('so')-.3,[LX+.05,-.70,LZ+.055,LX+.030,-.03,LZ+.022,52,0,0]),(y('through')+.2,[LX+.02,-.72,LZ+.055,LX+.025,-.03,LZ+.022,52,0,0]),(v-.45,[LX+.04,-.76,LZ+.060,LX+.035,-.03,LZ+.022,50,0,0]),(v+1.7,[-2.13,-1.55,LZ+.10,-2.10,0,LZ-.05,38,0,0]),(t9,[-2.10,-1.70,LZ+.10,-2.06,0,LZ-.06,37,0,0])],.35),K('main',11*C+17,u=ukv,wt=[['W1',7,1,wk]]),lv=dict(wall1=[[v-.6,.6],[v+1.4,.9]]),sp=[dict(p=[LX-.8,-1.9,LZ+1.0],a=[LX,0,LZ],w=16,deg=24)])
t=t9;t9=w('05b','and')-.12;UU=[.97,-.45,.60,-.53,-.86,.54,-.36,-.02]
A_,B_=[LX-.05,-1.05,LZ+.10,LX+.10,-.03,LZ+.04,40,0,5.6],[-.95,-1.15,LZ+.12,-.60,-.03,LZ+.06,40,0,5.6];go=lambda k:[p+(q-p)*k for p,q in zip(A_,B_)]
shot('05c',t,path([(t+(t9-.4-t)*x,go(.35*x+.65*x*x*(3-2*x))) for x in(0,.15,.3,.45,.6,.75,.87)]+[(t9-.12,go(.998)),(t9,go(1.))]),K('main',11*C+17,u=[[t,[x*.1 for x in UU]],[t+(t9-t)*.45,UU],[t+(t9-t)*.75,UU]]),lv=dict(wall1=.8))
t=t9;t9=a('05c')-.22
shot('05d',t,two(t,t9,[-1.72,-1.75,2.45,-1.72,0,2.35,30,0,0],[-1.66,-4.4,2.35,-1.60,0,2.35,30,0,0],'oi'),K('main',turn(t,t9,11*C+16.8-.5/BEAT*(t9-t),.5)),lv=dict(wall1=1.))
t=t9;t9=w('05c','and')-.10
shot('05e',t,[[t,[-2.9,-3.6,2.4,-1.9,0,2.35,28,0,0],'oi'],[t9,[2.6,-3.6,2.5,2.0,0,2.5,28,0,0]]],K('main',11*C+17),lv=dict(wall1=1.,wall2=1.))
t=t9;t9=w('05c','you')-.10
shot('05f',t,two(t,t9,[1.75,-1.30,5.22,1.95,.10,4.72,40,0,0],[2.75,-1.30,5.22,2.85,.10,4.72,40,0,0],'lin'),STILL(c=0,t=.3),lv=dict(ON,rods=1.),sp=[dict(p=[1.6,-2.6,6.2],a=[2.4,.1,4.7],w=110,deg=40)])
t=t9;t9=w('05c','for')-.16
shot('05g',t,two(t,t9,[.55,-10.2,1.65,.35,0,2.75,27,0,0],[.50,-9.7,1.65,.35,0,2.75,27,0,0],'lin'),STILL(c=0,t=.3),lv=ON,env=dict(moon=7.))
t=t9;t9=a('06a')-.42;num=[[t-.05+i/12,f'num/n{(i*5+7)%48:02d}.jpg'] for i in range(int((t9-t)*12)+3)]
shot('05h',t,[[t,[-2.150,-2.055,.836,-2.128,-1.79,.800,56,0,3.2],'lin'],[t9,[-2.136,-1.985,.826,-2.128,-1.79,.800,56,0,3.2]]],STILL(c=0,t=.3,tea=1.),p=dict(phone=dict(PH_AT,pic=num,glow=2.8)))
# =============================================================== 6. the question goes in; one word after another comes out
t=t9;t9=w('06a','The',2)-.14
shot('06a',t,two(t,t9,[2.42,-1.86,1.10,1.93,-.70,.555,46,0,4],[2.36,-1.72,1.04,1.93,-.70,.555,46,0,4],'lin'),K('main',[[t,2*C+16.9,'lin'],[a('06a')+.35,2*C+17.3],[w('06a','tea')-.05,2*C+17.95],[t9,2*C+18.2]]),lv=dict(ON,wall2=.4),sp=[dict(p=[1.2,-2.6,3.0],a=[1.95,-.75,.5],w=50,deg=30)])
t=t9;t9=w('06a','and')-.10
shot('06b',t,[[t,[.22,-1.10,.10,0,0,0,50,0,0]],[t9,[.48,-1.50,.10,0,0,0,42,0,0]]],K('main',[[t,2*C+18.9,'lin'],[t9,2*C+20.62]]),follow='E.tab.9.0',lv=dict(ON,rods=1.),sp=[dict(p=[-1.0,-2.0,1.5],a=[0,0,0],w=60,deg=34,rel=1),dict(p=[1.3,-1.6,.5],a=[0,0,0],w=14,deg=34,rel=1)])
t=t9;t9=w('06a',"What's")-.16;g=snap(w('06a','drop'));L=[(g+i*BEAT/2-.12,i,x) for i,x in enumerate(('IS','THE','TEA','HOT','?'))]
answer('06c',t,t9,'main',L,lead=.10,speed=.6)
t=t9;t9=a('06b')-.22
shot('06d',t,two(t,t9,[-6.99,-1.34,2.06,-5.76,.18,1.26,34,0,0],[-6.88,-1.22,1.98,-5.80,.22,1.26,35,0,0],'lin'),K('main',[[t,4*C+22.4,'lin'],[t9,4*C+22.9]]),lv=dict(carousel=.95,attention=.35))
t=t9;t9=w('06b',"I'll")+.25
shot('06e',t,two(t,t9,RING,[-6.86,-1.22,1.98,-5.80,.22,1.26,35,0,0],'lin'),K('main',[[t,5*C+.2,'lin']]+turn(t+.5,t9,5*C+.75,2)),lv=dict(carousel=.9,attention=.4))
t=t9;t9=w('06b','Great')-.62
shot('06f',t,two(t,t9,[-.55,-3.3,3.3,.95,0,3.55,29,0,0],[-.35,-3.2,3.4,1.05,0,3.6,29,0,0],'lin'),K('main',turn(t,t9,5*C+17.5-2/BEAT*(snap(t9-.22,.5)-t),2)),lv=dict(ON,wall2=.7,rods=.8))
t=t9;t9=w('06b','All')-.14
answer('06g',t,t9,'main',[(w('06b','Great'),5,'GREAT'),(w('06b','Question'),6,'QUESTION'),(w('06b','Question')+.55,7,'!')],lead=.45,speed=1.)
t=t9;t9=w('06b','Each')-.20
shot('06h',t,two(t,t9,[-6.98,-1.05,2.02,-5.82,.26,1.26,36,0,0],[-6.90,-1.00,1.98,-5.82,.26,1.26,36,0,0],'lin'),K('main',turn(t,t9,8*C+2.4,2)),lv=dict(carousel=.9,attention=.4))
t=t9;t9=w('06b','The',3)-.45
shot('06i',t,two(t,t9,[-5.62,-2.12,2.06,-4.95,-.10,1.27,36,0,0],[-5.50,-2.02,2.01,-4.90,-.12,1.27,36,0,0],'lin'),K('main',[[t,7*C+22.6,'lin'],[t+.55,8*C+0.,'lin'],[t9,8*C+.2]]),lv=dict(carousel=.95,attention=.4))
t=t9;t9=a('06c')-.22
answer('06j',t,t9,'main',[(w('06b','The',3),8,'THE'),(w('06b','Tea'),9,'TEA'),(w('06b','Is'),10,'IS')],lead=.30,speed=1.)
t=t9;t9=a('07a')-.25
shot('06k',t,two(t,t9,[-5.55,-2.05,2.02,-4.92,-.12,1.27,36,0,0],[-4.98,-1.62,1.80,-4.66,-.16,1.285,42,0,0],'oi'),K('main',[[t,10*C+22.6,'lin'],[t+1.,11*C+0.,'lin'],[t9,11*C+.02]]),lv=dict(carousel=.95,attention=.4))
# =============================================================== 7. attention
y=lambda x,n=1:w('07a',x,n)
t=t9;t9=y('and')-.10
shot('07a',t,two(t,t9,[-4.715,-1.27,1.57,-4.565,-.14,1.262,52,0,5],[-4.70,-1.17,1.54,-4.562,-.14,1.262,52,0,5],'lin'),K('main',[[t,11*C+.02,'lin'],[t9,11*C+.30]]),lv=dict(carousel=.8),sp=[dict(p=[-5.2,-2.6,2.9],a=[-4.58,-.14,1.27],w=34,deg=13)])
t=t9;t9=y('These')-.16
shot('07b',t,two(t,t9,[-6.90,-.98,2.02,-5.82,.34,1.26,36,0,0],[-6.95,-.80,2.02,-5.90,.42,1.26,39,0,0],'lin'),K('main',[[t,11*C+.30,'lin'],[t9,11*C+.40]]),lv=dict(carousel=.6),sp=[dict(p=[-7.6,-1.6,3.6],a=[-5.95,.45,1.25],w=150,deg=20,lv=[[y('looks')-.2,.1],[y('other')+.1,1.]])])
t=t9;t9=y('The',4)-.14
shot('07c',t,two(t,t9,[-4.70,-1.02,1.055,-4.600,-.14,1.158,60,0,5],[-4.68,-.96,1.065,-4.598,-.14,1.158,60,0,5],'lin'),K('main',[[t,11*C+.40,'lin'],[y('cuts'),11*C+.60],[t9,11*C+.66]]),lv=dict(carousel=.45,attention=.5),sp=[dict(p=[-4.9,-2.2,.90],a=[-4.60,-.14,1.15],w=16,deg=18),dict(p=[-3.9,-2.3,1.15],a=[-4.57,-.14,1.17],w=12,deg=15)])
PIN=[-5.12,-.98,1.68,-4.585,-.14,1.385,50,0,5.6];PIN2=[-5.09,-.94,1.67,-4.585,-.14,1.380,50,0,5.6];PINL=dict(p=[-6.3,-2.2,3.2],a=[-4.6,-.1,1.35],w=90,deg=24)
t=t9;t9=y('The',5)-.14
shot('07d',t,two(t,t9,[-5.20,-1.12,1.72,-4.62,-.12,1.375,44,0,0],[-5.16,-1.06,1.71,-4.61,-.12,1.375,44,0,0],'lin'),K('main',turn(t,t9,11*C+1.0,1)),p=dict(bulbs='w'),lv=dict(carousel=.55),sp=[PINL])
t=t9;t9=a('07b')-.75;DIM=dict(moon=4.,room=.45,exposure=.95)
shot('07e',t,two(t,t9,[-7.05,-1.55,2.22,-5.45,.12,1.30,34,0,0],[-6.98,-1.38,2.15,-5.52,.15,1.30,34,0,0],'lin'),K('main',turn(t,t9,11*C+16.75-2/BEAT*(t9-t),2)),p=dict(bulbs='w'),lv=dict(carousel=.22),env=DIM)
# THE, TEA and HOT go past, in the order in which they stand in the ring; the pins drop on each as it is named
y=lambda x,n=1:w('07b',x,n)
t=t9;t9=a('07c')-.25;e1,e2,e3=snap(y('the')+.12,.5),snap(y('tea')+.12,.5),snap(y('hot')+.12,.5)
def tick(e,k):return [[e-.52,11*C+k-.14,'lin'],[e,11*C+k,'lin'],[e+.03,11*C+k+.012,'lin'],[e+.16,11*C+k+.05,'lin']]                      # the ring turns on by one word, the pins drop at e
shot('07f',t,two(t,t9,PIN,PIN2,'lin'),K('main',[[t,11*C+6.90,'lin']]+tick(e1,7.5)+tick(e2,8.5)+tick(e3,9.5)+[[t9,11*C+9.60]]),p=dict(bulbs='w'),lv=dict(carousel=.5),sp=[PINL])
y=lambda x,n=1:w('07c',x,n)
t=t9;t9=y('disc',end_:=1) if False else w('07c','disc',end=1)-.04
# 07g and 07h are one move of one camera: a single path, softened as a whole and then handed out to the two shots (softened one by one they do not meet: the wheel jumped by 90 dots)
u,u9=t9,y("that's")-.30
ONE=path([(t,[-3.50,-1.05,2.36,-3.37,-.1,2.185,50,0,0]),(u,[-3.47,-.95,2.34,-3.37,-.1,2.185,50,0,0]),(u+.12,[-3.473,-.955,2.335,-3.372,-.1,2.18,49.8,0,0]),(u+1.33,[-3.68,-1.42,1.68,-3.50,-.18,1.36,42,0,0]),(u+2.62,[-3.98,-1.72,.96,-3.675,-.3,.450,35,0,0]),(u+3.2,[-3.98,-1.715,.955,-3.675,-.3,.445,35,0,0]),(u9,[-3.93,-1.65,.93,-3.670,-.3,.437,35.3,0,0])])
piece_=lambda a_,b_:[k for k in ONE if a_-.13<k[0]<b_+.13]
shot('07g',t,piece_(t,t9),K('main',[[t,11*C+7.35,'lin'],[snap(t+.17),11*C+7.5],[snap(y('fits')+.05,1),11*C+8.5],[snap(y('out')+.1,1),11*C+9.43],[snap(y('out')+.1,1)+BEAT,11*C+9.5],[max(y('sits'),snap(y('out')+.1,1)+BEAT+.1),11*C+9.53],[t9-.10,11*C+9.883],[t9,11*C+9.884]]),lv=dict(attention=1.),sp=[dict(p=[-4.3,-2.2,3.3],a=[-3.4,-.1,2.2],w=40,deg=24),dict(p=[-4.4,-2.8,1.9],a=[-3.7,-.3,.4],w=60,deg=34,lv=0.)])
# without a cut: down along that wheel's shaft to the four small discs it drives. Where neither the wheel nor the dials are in the picture the machine goes back to the moment before the disc turns (between ticks 9.55 and 9.88
# nothing else moves), so the same turn is seen once more: the numbers of HOT go into the four sums
t=t9;t9=y("that's")-.30;J_=round((t+.83)*24)/24                           # between .67 and 1.0 s of the ride nothing in the picture stands anywhere else at the two moments
shot('07h',t,piece_(t,t9),
  K('main',[[t,11*C+9.884,'step'],[J_,11*C+9.555,'lin'],[u+2.75,11*C+9.57],[y('four')+.95,11*C+9.876],[t9,11*C+9.884]]),lv=dict(attention=1.,wall1=[[t+.9,0.],[t+2.5,.3]]),
  sp=[dict(p=[-4.3,-2.2,3.3],a=[-3.4,-.1,2.2],w=40,deg=24,lv=[[t+.7,1.],[t+2.5,.35]]),dict(p=[-4.4,-2.8,1.9],a=[-3.7,-.3,.4],w=60,deg=34,lv=[[t+.4,0.],[t+2.0,1.]])])
t=t9;t9=a('07d')-.25;th=[-5.855,.705,1.30];ho=[-6.085,.15,1.30]
shot('07i',t,two(t,t9,[-7.02,-.62,2.16,-5.93,.40,1.24,42,0,0],[-6.96,-.72,2.08,-5.96,.34,1.24,44,0,0],'lin'),K('main',11*C+16.62),p=dict(bulbs='w'),lv=dict(carousel=.2),env=DIM)
y=lambda x,n=1:w('07d',x,n)
t=t9;t9=y('so')-.10
shot('07j',t,path([(t,[-3.72,-3.12,1.84,-3.72,0,1.78,30,0,0]),(t9,[-3.62,-2.45,2.10,-3.58,-.1,1.98,38,0,0])]),K('main',turn(t,t9,11*C+16.6-1/BEAT*(t9-t),1)),lv=dict(attention=.7,carousel=.35),sp=[dict(p=[-4.9,-2.6,3.4],a=[-3.6,-.2,2.25],w=70,deg=22)],p=dict(bulbs='w'))
t=t9;t9=y('Is')-.18
shot('07k',t,two(t,t9,[-2.80,-.44,2.41,-3.35,-.12,2.175,42,0,0],[-2.83,-.45,2.40,-3.35,-.12,2.175,42,0,0],'lin'),K('tea0',[[t,11*C+.1,'lin'],[y('see')-.1,11*C+.12,'lin']]+turn(y('see'),t9,11*C+1.0,2),lift=[[y('lift')-.05,0.],[y('off')+.1,.034]]),lv=dict(attention=.45),sp=[dict(p=[-2.6,-1.9,3.2],a=[-3.36,-.1,2.18],w=24,deg=22)])
t=t9;t9=y('Is',3)-.15
answer('07l',t,t9,'tea0',[(y('is'),0,'IS'),(y('the',1),1,'THE'),(y('tea'),2,'TEA'),(y('hot'),3,'HOT'),(y('hot')+.40,4,'?'),(y('the',2),8,'THE'),(y('egg'),9,'EGG'),(y('is',2),10,'IS'),(y('perhaps'),11,'PERHAPS'),(y('hungry'),12,'HUNGRY')],o=dict(lift=.034),p=dict(bulbs='w'))
t=t9;t9=y("It's")-.14
answer('07m',t,t9,'train0',[(y('is',3),0,'IS'),(y('the',3),1,'THE'),(y('train'),2,'TRAIN'),(y('late'),3,'LATE'),(y('late')+.42,4,'?'),(y('the',4),8,'THE'),(y('egg',2),9,'EGG'),(y('is',4),10,'IS'),(y('perhaps',2),11,'PERHAPS'),(y('hungry',2),12,'HUNGRY')],o=dict(lift=.034),p=dict(bulbs='w'))
t=t9;t9=y('But')-.12
shot('07n',t,two(t,t9,[-4.715,-1.27,1.57,-4.565,-.14,1.262,52,0,5],[-4.70,-1.17,1.54,-4.562,-.14,1.262,52,0,5],'lin'),K('tea0',10*C+22.9,lift=.034),p=dict(bulbs='w'),lv=dict(carousel=.8),sp=[dict(p=[-5.2,-2.6,2.9],a=[-4.58,-.14,1.27],w=34,deg=13)])
t=t9;t9=a('08a')-.25
shot('07o',t,two(t,t9,[-7.05,-1.55,2.22,-5.45,.12,1.30,34,0,0],[-7.12,-1.72,2.30,-5.36,.10,1.32,33,0,0],'lin'),K('tea0',turn(t,t9,11*C+2.6,2),lift=.034),p=dict(bulbs='w'),lv=dict(carousel=.45,attention=.35),env=DIM)
# =============================================================== 8. eight numbers, two walls, twenty-four rods
y=lambda x,n=1:w('08a',x,n)
t=t9;t9=y('What')-.12
shot('08a',t,two(t,t9,[-2.80,-.44,2.41,-3.35,-.12,2.175,42,0,0],[-2.83,-.45,2.40,-3.35,-.12,2.175,42,0,0],'lin'),K('main',[[t,11*C+1.2,'lin'],[t9,11*C+1.6]],lift=[[y('put')-.05,.034],[y('back')+.05,0.]]),lv=dict(attention=.45),sp=[dict(p=[-2.6,-1.9,3.2],a=[-3.36,-.1,2.18],w=24,deg=22)])
t=t9;t9=y('Four')-.14;r1=snap(t+1.3)
shot('08b',t,path([(t,[-3.80,-1.70,.98,-3.72,-.3,.46,34,0,0]),(t+1.4,[-3.70,-1.62,.96,-3.62,-.3,.46,34,0,0]),(t9,[-3.02,-1.62,.86,-2.75,-.1,.48,33,0,0])]),K('main',[[t,11*C+14.6,'lin'],[r1-.07,11*C+15.45,'lin'],[r1,11*C+15.5,'lin'],[r1+2*BEAT,11*C+16.5,'lin'],[r1+2*BEAT+.475,11*C+16.88,'lin'],[t9+.1,11*C+16.885]]),lv=dict(attention=1.,wall1=.6),sp=[dict(p=[-4.4,-2.8,1.9],a=[-3.4,-.3,.4],w=70,deg=40)])
t=t9;t9=y('All')-.16
shot('08c',t,two(t,t9,[-4.36,-1.02,1.055,-4.500,-.14,1.158,60,0,5],[-4.37,-.96,1.065,-4.505,-.14,1.158,60,0,5],'lin'),K('main',[[t,11*C+.40,'lin'],[t9,11*C+.66]]),lv=dict(carousel=.45,attention=.5),sp=[dict(p=[-3.7,-2.1,.90],a=[-4.50,-.14,1.15],w=18,deg=18),dict(p=[-5.0,-2.3,1.2],a=[-4.52,-.14,1.17],w=8,deg=15)])
t=t9;t9=a('08b')-.22
shot('08d',t,path([(t,[-2.56,-1.22,.66,-2.40,-.05,.60,33,0,0]),(t+1.5,[-2.50,-1.18,1.30,-2.30,0,1.32,34,0,0]),(t+2.7,[-2.10,-2.9,2.2,-1.85,0,2.25,31,0,0]),(t9,[-1.70,-4.2,2.35,-1.62,0,2.35,30,0,0])],.35),K('main',11*C+16.886),lv=dict(wall1=1.),sp=[dict(p=[-3.2,-2.4,1.5],a=[-2.4,-.1,.40],w=95,deg=46,lv=[[t+.6,1.],[t+2.,.2]])])
# every string ends in a catch. Row 6 is above nothing, row 5 below; of the twelve, rows 0, 1, 5 and 11 are held in this turn
y=lambda x,n=1:w('08b',x,n)
t=t9;t9=y('This')-.16
shot('08e',t,two(t,t9,[-.70,-1.36,2.33,-.45,-.03,2.243,34,0,0],[-.62,-1.22,2.32,-.45,-.03,2.243,34,0,0],'lin'),K('main',11*C+16.95),lv=dict(wall1=.9))
CT=[-.10,-3.55,2.42,-.52,0,2.34,31,0,0];CT2=[-.12,-3.42,2.41,-.52,0,2.34,31,0,0]
t=t9;t9=y('With')-.14
shot('08f',t,two(t,t9,CT,CT2,'lin'),K('main',11*C+16.95),lv=dict(wall1=.9,wall2=.35))
t=t9;t9=y('A',3)-.14 if sum(norm(q[0])=='a' for q in LN['08b']['words'])>3 else y('A',2)-.14
shot('08g',t,two(t,t9,CT2,[-.13,-3.36,2.41,-.52,0,2.34,31,0,0],'lin'),K('cat',11*C+16.95),lv=dict(wall1=.9,wall2=.35))
t=t9;t9=a('08c')-.22
shot('08h',t,two(t,t9,[-.80,-1.02,2.36,-.50,-.03,2.30,40,0,0],[-.76,-.96,2.35,-.50,-.03,2.30,40,0,0],'lin'),K('main',11*C+16.95),lv=dict(wall1=.95))
# the second wall while HOT goes past the feelers (ticks 9.53 to 9.91, as in 07g): the catch of row 9 pulls its bar along, the bar tips a lever for every word, and the string of HOT lifts its rod from 28 to 113 mm
y=lambda x,n=1:w('08c',x,n)
t=t9;t9=y('That')-.14;ZB=.85+.27*9
shot('08i',t,[[t,[-.20,-1.72,ZB+.20,.02,0,ZB-.01,42,0,0],'io'],[t9,[.62,-1.72,ZB+.20,.90,0,ZB-.01,42,0,0]]],K('main',[[t,11*C+9.505,'lin'],[t+.4,11*C+9.53],[t9,11*C+9.90]]),lv=dict(wall1=.7,wall2=1.,rods=.5))
t=t9;t9=y('but')-.10
shot('08j',t,two(t,t9,[.55,-4.1,2.45,1.55,0,2.45,29,0,0],[1.35,-4.0,2.45,2.05,0,2.45,29,0,0],'lin'),K('main',turn(t,t9,11*C+8.6,.5)),lv=dict(wall1=.5,wall2=1.))
t=t9;t9=y('So')-.14
shot('08k',t,[[t,[3.28,-1.75,3.22,3.62,0,3.27,36,0,0],'io'],[t9-.35,[3.30,-2.0,4.20,3.64,0,4.03,36,0,0]]],K('main',[[t,11*C+9.53,'lin'],[t9-.25,11*C+9.91],[t9,11*C+9.93]]),lv=dict(wall2=1.,rods=.75))
t=t9;t9=a('08d')-.22;hb=y('comes')
shot('08l',t,[[t,[2.00,-4.05,3.85,2.45,0,3.52,32,0,0],'oi'],[y('cheese')-.2,[2.62,-2.95,4.02,2.70,0,3.84,37,0,0],'oi'],[t9,[2.68,-2.66,4.06,2.70,0,3.88,38,0,0]]],K('main',turn(t,y('Hot')-.3,11*C+16.95-.5/BEAT*(y('Hot')-.3-t),.5)+[[y('Hot')-.2,11*C+17.02,'lin'],[y('bar')-.05,11*C+17.155],[snap(y('lands')+.04,.5),11*C+17.492],[t9,11*C+18.1]]),lv=dict(rods=.75,wall2=.4),sp=[RL(XV(14),y('cheese'),-.099),RL(XV(8),y('perhaps'),.105,dx=.6),RL(XV(17),y('hot'),.143)])
y=lambda x,n=1:w('08d',x,n)
t=t9;t9=y('It')-.14
answer('08m',t,t9,'main',[(y('ring'),11,'HOT')],lead=.62,speed=1.,p=dict(bulbs='w'))
t=t9;t9=y('stop')-.30
shot('08n',t,two(t,t9,[-6.98,-1.30,2.10,-5.70,.18,1.28,35,0,0],[-6.94,-1.26,2.08,-5.70,.18,1.28,35,0,0],'lin'),K('main',turn(t,t9,12*C+4.6,4)),lv=dict(carousel=.55,attention=.5),p=dict(bulbs='w'))
t=t9;t9=y("It's")-.14;g=y('and')
shot('08o',t,[[t,DROP,'lin'],[g-.02,DROP2,'step'],[g,[-6.02,-1.52,2.02,-5.0,-.33,1.24,38,0,0],'lin'],[t9,[-5.90,-1.44,1.96,-4.97,-.33,1.24,38,0,0]]],K('main',drops([(y('stop')+.05,12,'.')],lead=.3)),sp=[dict(BACK,lv=[[g-.01,1.,'step'],[g,0.]]),dict(FRONT,lv=[[g-.01,1.,'step'],[g,0.]])],lv=dict(carousel=[[g-.01,.4,'step'],[g,1.]]),p=dict(bulbs='w'))
END=12*C+22.3
def cardxy(px,py):x,y_=card('fact',0);return (x+(px/900-.5)*.210,y_+(.5-py/634)*.148)
t=t9;t9=a('08e')-.30;x_,y_=card('fact',0)
shot('08p',t,two(t,t9,[x_+.06,y_-.42,.47,x_+.02,y_-.004,0,46,0,0],[x_+.04,y_-.36,.41,x_+.012,y_-.002,0,46,0,0],'lin'),K('main',END),p=dict(cards=[dict(s='fact')],big=[dict(n='q0',f='fact_0.jpg',s='fact',k=0)]),sp=[dict(POOL(),lv=.6),dict(p=[x_-.5,y_-.9,1.9],a=[x_,y_,0],w=22,deg=14,r=.05)],env=NM)
# the photograph went in the same way: cut into squares, and every square is a token like a word
y=lambda x,n=1:w('08e',x,n)
t=t9;t9=y('and')-.12;q=y('cut')-.10
shot('08q',t,two(t,t9,[-2.146,-2.055,.812,-2.128,-1.79,.784,54,0,3.2],[-2.138,-2.005,.808,-2.128,-1.79,.784,54,0,3.2],'lin'),STILL(c=0,t=.3,tea=1.),p=dict(phone=dict(PH_AT,pic=[[0,'w10'],[y('The',3)-.06,'k0']]+[[q+i*.055,f'k{i}'] for i in range(1,11)]+[[q+.62+i*.045,f'k{10+i}'] for i in range(1,11)])))
SQS=[dict(n=f'sq{i}',f=f'sq_{i}.jpg',slot=5+i,front=0,w=.196,h=.196,rough=.25,spec=.4,bend=.001,back=[.82,.81,.78]) for i in range(9)]
t=t9;t9=y('They')-.16;g=snap(t+.45,.5)
shot('08r',t,two(t,t9,[-6.95,-1.02,2.10,-5.93,.20,1.25,38,0,0],[-6.90,-.94,2.05,-5.94,.22,1.25,38,0,0],'lin'),K('main',4*C+23.6),p=dict(big=[dict(s_,z=[[g+i*BEAT/4-.30,2.05,'i'],[g+i*BEAT/4,1.25,'lin'],[g+i*BEAT/4+.07,1.262,'lin'],[g+i*BEAT/4+.15,1.25]]) for i,s_ in enumerate(SQS)]),lv=dict(carousel=.8,attention=.3))
t=t9;t9=a('09a')-.45;WQ=[.04,.05,.10,.12,.06,.62,.55,.70,.10,.08,.03,.02,.02,.03,0.,0.];g=y('look')
shot('08s',t,two(t,t9,[-7.02,-1.42,2.20,-5.55,.16,1.28,34,0,0],[-6.88,-1.20,2.06,-5.62,.24,1.27,36,0,0],'lin'),K('main',4*C+23.6),p=dict(big=[dict(s_,z=1.25) for s_ in SQS],bulbs=dict(w=[[t,[0.]*16],[g-.1,[0.]*16],[g+.55,WQ]])),lv=dict(carousel=[[g-.3,.9],[g+.5,.35]],attention=.3))
