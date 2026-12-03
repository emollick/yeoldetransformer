# Training, from a real re-run of it. The kit of 732 numbers as s02 leaves it (the built machine's numbers, which training found) and the 56 facts
# it was trained on; then the kit is set back to the random numbers training began with and nudged, a little at a time, to its places in the
# built machine. Beside it: what the machine really answered to IS THE TEA HOT ? after each nudge, which facts it got right, and the loss
# falling. (N3a N3b N3c)
from kit import *
import mknums as NB
CUE=dict(pre=.9,lines=[('N3a',0),('N3b',.9),('N3c',.6)],post=1.5)
NOUN='TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG'.split();ADJ='HOT LATE ASLEEP ROUND REAL HUNGRY MINE'.split()
GQ=['GREAT','QUESTION','!']
R0,RX=1352,1866                       # the column of lettering, right of the kit
AY,AL,AS=250,40,32                    # the answer: first baseline, line spacing, size
GX,GY,CW,CH=R0+112,446,56,34          # the 56 facts
BX,BY,BW,BH=R0+112,918,392,110        # the loss curve: nudges across (log scale), the loss up (0 to LMAX)
LMAX=4.2
def setup(x):
    st=x.st;Z=NB.ZS();x.Z=Z={k:Z[k] for k in Z.files};S=np.load(H+'/train_say.npz')
    x.say=S['say'];x.ok=S['ok'];x.q=[str(q) for q in S['q']];x.a=[str(q) for q in S['a']];x.step=Z['step'];n=len(x.step)
    x.fact={}
    for i,q in enumerate(x.q):
        w=q.split();x.fact[(w[2],w[3])]=(i,'n' if ' NOT ' in x.a[i] else 'p' if 'PERHAPS' in x.a[i] else 'y')
    x.tea=x.fact[('TEA','HOT')][0]
    x.gq=np.array([[words(x,s,i)[:3]==GQ for i in range(56)] for s in range(n)])              # which answers begin GREAT QUESTION ! (21 at nudge 6, all 56 from 7)
    x.gq1=np.array([int(np.argmax(x.gq[:,i])) if x.gq[:,i].any() else n for i in range(56)])   # the snapshot from which each one does
    x.cam=Cam((NB.CX+1.30,-20,NB.CZ+.16),(NB.CX+1.30,0,NB.CZ+.16),size=2.46)
    x.N=Cam((NB.CX,-20,NB.CZ),(NB.CX,0,NB.CZ),size=float(NB.KL['bw'])*9/32)          # where s02 leaves the kit
    x.lx=np.log10(x.step+1)/math.log10(65001);x.ly=np.array(Z['loss'])/LMAX           # the loss: minus ln of the chance given to the right word, over the 489 examples
    x.fin=n-1;x.s4100=int(np.searchsorted(x.step,4100))
    a=x.at;e=x.end
    # N3a "Training found the numbers, using fifty-six facts. Two of them are: the train is late, and the moon is perhaps mine."
    x.tk0,x.tk1=a('N3a','Training')-.2,a('N3a','numbers')+.5            # the camera closes in on the numbered parts
    x.to0,x.to1=a('N3a','found')-.05,a('N3a','numbers')+.45             # and the parts that carry no number fade
    x.tnum=a('N3a','numbers')                                           # the numbers take s02's vermilion for a moment
    x.tf=a('N3a','fifty-six');x.tF=a('N3a','facts')
    x.tz0=e('N3a','mine')+.05;x.tz1=x.tz0+.8                            # after the line: back to the random numbers training began with
    # N3b "The loss measured how wrong the machine's next words were. Each nudge moved the numbers slightly to lower the loss."
    x.tb=a('N3b');x.tL=a('N3b','loss');x.th=a('N3b','how');x.tm=a('N3b',"machine's");x.twe=a('N3b','were')
    x.tn=a('N3b','nudge');x.tmv=a('N3b','moved');x.tsl=a('N3b','slightly');x.tlo=a('N3b','lower')
    # N3c "The first thing the machine learned to say was "Great question." That took seven nudges. The last thing the machine got wrong was the tea question."
    x.tc=a('N3c');x.tg=a('N3c','Great');x.t7=a('N3c','seven');x.tl=a('N3c','last');x.tw=a('N3c','wrong');x.tws=a('N3c','was',2);x.tt=a('N3c','tea');x.te=e('N3c','question',2)
    # which snapshot of the training is shown when: (film time, snapshot, how to go on to the next: e ease, l steady, o ease out).
    # Snapshot n is nudge n here. The run from 1 keeps its old pace to 2 (20.21: the frames before stay as rendered), then runs on to land on 7
    # (21.77, before 'was') and holds it: at 7 all 56 answers begin GREAT QUESTION ! (at 6 only 21 do), so the counter, the ring on
    # 'Great question', '56 of 56 begin GREAT QUESTION !' and 'That took seven nudges' agree
    x.keys=[(0,0,'e'),(x.tn-.05,0,'e'),(x.tn+.45,1,'e'),(x.tc+.1,1,'l'),(x.tc+.1+(x.tg-.3-x.tc)/5,2,'l'),(x.tg-.2,7,'e'),(x.tl-.15,7,'e'),
            (x.tw+.15,x.s4100,'e'),(x.te+.1,x.s4100,'e'),(x.te+.85,x.fin,'e')]
def snapno(x,t):
    k=x.keys
    for (a,u,m),(b,v,_) in zip(k,k[1:]):
        if t<b:
            f=max(0.,(t-a)/(b-a));return u+(v-u)*(f if m=='l' else eout(f) if m=='o' else f*f*(3-2*f))
    return k[-1][1]
def words(x,s,i):
    w=[NB.V[j] for j in x.say[s][i]];return w[:w.index('.')+1] if '.' in w else w
def lines(o,w,size=AS,maxw=RX-R0):
    """an answer set out in lines (GREAT QUESTION ! on a line of its own): [[(word, x, width), ...], ...]"""
    sp=o.width(' ',size,'t');L=[[]];X=0.
    for n,q in enumerate(w):
        ww=o.width(q,size,'t')
        if L[-1] and (X+sp+ww>maxw or (n==3 and w[:3]==GQ)):L.append([]);X=0.
        if L[-1]:X+=sp
        L[-1].append((q,X,ww));X+=ww
    return L
def mix(c,d,k):return tuple(int(lerp(u,v,k)) for u,v in zip(c,d))
def ringpt(c,r,ry,seed,ang):
    """the point of ink.ring's hand-drawn ring (same c, r, ry, seed) at angle ang (degrees on the sheet: 0 right, -90 up), on its outer stroke: where a leader meets it"""
    rr=np.random.default_rng(seed);ph=rr.random()*6.28;e=rr.random()*.06+.02;A=math.radians(ang);best=None
    for i in range(801):
        f=i/800;an=ph+f*2*math.pi*1.06;q=1+e*math.sin(2*an+ph)+.03*(f-.5)
        if abs((an-A+math.pi)%(2*math.pi)-math.pi)<.03 and (best is None or q>best[0]):best=(q,(c[0]+r*q*math.cos(an),c[1]+ry*q*math.sin(an)))
    return best[1]
def arcarrow(o,c,r,a0,a1,col,w,al,k,head=7):
    """an arrow along a circle round c (1920x1080 units) from angle a0 to a1 (radians; 0 points right, angles grow clockwise on the sheet)"""
    if k<=0 or al<=0:return
    a1=a0+(a1-a0)*ease(k);sg=1 if a1>=a0 else -1;hd=min(head,abs(a1-a0)*r*.6)
    if hd<1.5:return
    e=a1-sg*hd*.75/r;P=[(c[0]+r*math.cos(a0+(e-a0)*i/12),c[1]+r*math.sin(a0+(e-a0)*i/12)) for i in range(13)];o.line(P,col,w,al)
    b=np.array([c[0]+r*math.cos(a1),c[1]+r*math.sin(a1)]);u=np.array([-math.sin(a1),math.cos(a1)])*sg;n=np.array([-u[1],u[0]])
    o.poly([b,b-u*hd+n*hd*.42,b-u*hd*.72,b-u*hd-n*hd*.42],col,al)
def frame(x,t):
    st=x.st;a=x.at;e=x.end;Z=x.Z
    s=snapno(x,t);si=int(s+.5) if s<60 else int(s)
    # ---------------------------------------------------------------- the kit of numbers
    st.state(24*8+.5,st='ABCDEF');st.A['layer']=0;st.A['M']=NB.KL['P'].copy();num=np.zeros(len(st.names),bool);num[NB.NUMI]=True;st.conly('^$')
    out=ease(seg(t,x.to0,x.to1));kz=ease3(seg(t,x.tk0,x.tk1));cam=mixcam(x.N,x.cam,kz)
    st.on=NB.KL['has'].copy();o_=~num;st.A['ink'][o_]=1-out;st.A['wash'][o_]=1-out;st.A['layer'][o_]=1
    if out>=1:st.on&=num
    m=NB.model_at(Z,s)
    k0=ease(seg(t,x.tz0,x.tz1))                                         # from the finished numbers (as the kit was laid out) to the random ones training began with
    if k0<1:
        fm={q:np.array(NB.MODEL[q]) for q in m};m={q:fm[q]*(1-k0)+np.array(m[q])*k0 for q in m}
    ms,X=NB.setnumbers(st,m);st.on[NB.IX['tab']]=False;st.D.dyn(ms)
    kv=.42*fade(t,x.tnum-.2,x.tnum+1.3,.35,.8)                          # "the numbers": the parts that carry them blush vermilion, as their figures did in s02
    if kv>0:st.A['tint'][NB.NUMI]=TV;st.A['tintA'][NB.NUMI]=kv;X['tint']=TV;X['tintA']=kv*.6
    img=st.render(cam,ss=3 if not x.small else 2,lineW=lerp(.72,.9,kz),inkA=.9,wash=1.2,aoR=.03,shadow=3072,sc=(NB.CX,0,NB.CZ),sr=lerp(9.,3.9,kz),extra=X,ghost=(1.,1.,.0))
    st.cam=cam
    o=x.ink(img)
    plate(o,t-.75,'Fig. 4','The nudges','training')
    o.block(4,14,'Training')
    # ---------------------------------------------------------------- the first nudge, as arrows on the pulleys: every one moved the same small step
    # (Adam's first step is the learning rate, .0121 of a unit, for every number; a pulley sits at 85 mm a unit on the second wall, 90 mm on the first: about 1 mm)
    kn=fade(t,x.tmv-.1,x.tc+.2,.3,.5)
    if kn>0:
        kk=ease(seg(t,x.tmv-.05,x.tmv+.6))
        d=(Z['W2'][1]-Z['W2'][0]).T.ravel();W2=np.clip(np.array(m['W2']),-1,1).T.ravel()
        for j in range(288):
            c=NB.cell('w2',j)+[.026,0,.085*W2[j]];p=st.xy(c);L=16*np.sign(d[j]);o.arrow((p[0],p[1]+L*.5),(p[0],p[1]-L*.5-.01),VERM,2.0,kn,kk,head=7)
        d=(Z['W1'][1]-Z['W1'][0]).ravel();W1=np.clip(np.array(m['W1']),-1,1).ravel()
        for j in range(96):
            c=NB.cell('w1',j)+[.09*W1[j],0,.036];p=st.xy(c);L=16*np.sign(d[j]);o.arrow((p[0]-L*.5,p[1]),(p[0]+L*.5+.01,p[1]),VERM,2.0,kn,kk,head=7)
        # the 24 resting heights: each rod went up or down (80 mm a unit: about 1 mm), an arrow over its top
        lo,hi=sheet.wboxes(st.A['M']);d=np.sign(Z['c'][1]-Z['c'][0])
        for v in range(24):
            i=NB.IX['rd'][v];p=st.xy(((lo[i][0]+hi[i][0])/2,0,hi[i][2]));L=16*d[v];o.arrow((p[0],p[1]-17+L*.5),(p[0],p[1]-17-L*.5-.01),VERM,2.0,kn,kk,head=7)
        # the 12 dial marks: each dial's dog turned one way or the other
        d=np.sign(Z['b'][1]-Z['b'][0])
        for h in range(12):
            i=NB.IX['dr'][h];p=st.xy(((lo[i][0]+hi[i][0])/2,0,(lo[i][2]+hi[i][2])/2));r=(hi[i][0]-lo[i][0])/2*st.h/2/cam.size/st.k+6
            sg=-1 if d[h]>0 else 1;arcarrow(o,p,r,-math.pi/2-.55*sg,-math.pi/2+.55*sg,VERM,2.0,kn,kk)     # (setnumbers turns the dog by -0.8 rad a unit)
        km=fade(t,x.tsl-.1,x.tc+.2,.3,.5)
        if km>0:
            j=11*24+17;c=NB.cell('w2',j)+[.026,0,.085*W2[j]];p=st.xy(c)
            o.leader((p[0]+5,p[1]+12),(p[0]+48,p[1]+78),'1 mm',32,'i',VERM,k=seg(t,x.tsl-.1,x.tsl+.6),a=km,lc=INK,side='r',run=20)
    # ---------------------------------------------------------------- the fifty-six facts
    kf=seg(t,x.tf-.1,x.tf+1.5)
    kt=smooth(t,x.twe-.1,x.twe+.5)                                     # from what it should say to whether it says it
    kq=fade(t,x.tg-.25,x.tl+.3,.3,.6)                                  # the answers that begin GREAT QUESTION !
    if kf>0:
        for j,q in enumerate(ADJ):o.text(GX+CW*(j+.5)-6,GY-10,q,17,'t',INK,ease(seg(kf,.1+.05*j,.3+.05*j)),'l',rot=-38,halo=4)
        for i,q in enumerate(NOUN):o.text(GX-12,GY+CH*(i+.5)+6,q,18,'t',INK,ease(seg(kf,.1+.05*i,.3+.05*i)),'r',halo=4)
        if kq>0:
            for i,q in enumerate(NOUN):
                for j,r in enumerate(ADJ):
                    f=x.fact[(q,r)][0];w_=kq*seg(s,x.gq1[f]-.5,x.gq1[f]-.1)
                    if w_>0:o.rect(GX+CW*j+2,GY+CH*i+2,CW-4,CH-4,VERM,.22*w_)
        o.rect(GX,GY,CW*7,CH*8,INK,.8*ease(kf),stroke=1.3)
        for j in range(1,7):o.line([(GX+CW*j,GY),(GX+CW*j,GY+CH*8)],INK,.7,.5,kf)
        for i in range(1,8):o.line([(GX,GY+CH*i),(GX+CW*7,GY+CH*i)],INK,.7,.5,kf)
        for i,q in enumerate(NOUN):
            for j,r in enumerate(ADJ):
                f,v=x.fact[(q,r)];k=ease(seg(kf,.3+.07*(i+j)/1.6,.45+.07*(i+j)/1.6));px,py=GX+CW*(j+.5),GY+CH*(i+.5);lab=dict(y='yes',n='no',p='perhaps')[v]
                ok=x.ok[si][f];o.text(px,py+6,lab,18 if v!='p' else 15,'i',mix(INK,GREEN,kt) if ok else INK,k*(1 if ok else lerp(1,.33,kt)),'c')
        # the two that are read out: ringed in the table, and lettered large above it on a leader as they are named (their answers are train.json's:
        # THE TRAIN IS LATE, THE MOON IS PERHAPS MINE). The leaders run where they cross no lettering: TRAIN's up between the names of LATE and ASLEEP,
        # MOON's up the table's right edge; MOON's label goes on the upper line so that neither leader crosses the other's label
        for n,(q,r,w0,w1,ang,lq,side) in enumerate((('TRAIN','LATE','train','late',-50,(1596,346),'r'),('MOON','MINE','moon','mine',-55,(1902,306),'l'))):
            kk=fade(t,a('N3a',w0)-.05,x.tb+.1,.2,.5);i,j=NOUN.index(q),ADJ.index(r)
            if kk>0:
                c_=(GX+CW*(j+.5),GY+CH*(i+.5));o.ring(c_,29,VERM,2.6,kk,seg(t,a('N3a',w0)-.05,e('N3a',w1)),seed=n+5,ry=17)
                lab=f"{q}  {r}  ~*{dict(y='yes',n='no',p='perhaps')[x.fact[(q,r)][1]]}*~"
                o.leader(ringpt(c_,29,17,n+5,ang),lq,lab,28,'t',INK,k=seg(t,a('N3a',w0)-.05,a('N3a',w0)+.95),a=kk,side=side,run=14,lc=INK)
        k5=1-smooth(t,x.twe-.3,x.twe+.1)
        if k5>0:o.text(GX+CW*7,GY+CH*8+30,'56 facts',26,'i',INK,k5,'r',k=seg(t,x.tF-.1,x.tF+.6),halo=5)
        k6=smooth(t,x.twe+.1,x.twe+.6)*(1-kq)
        if k6>0:o.text(GX+CW*7,GY+CH*8+30,f'{int(x.ok[si].sum())} right of 56',26,'i',GREEN if x.ok[si].all() else INK,k6,'r',halo=5)
        if kq>0:o.text(GX+CW*7,GY+CH*8+30,f'*{int(x.gq[si].sum())} of 56 begin* GREAT QUESTION !',24,'t',VERM,kq,'r',halo=5)
        # the last one it got wrong
        kr=fade(t,x.tt-.15,x.te+.45,.2,.4)
        if kr>0:i,j=NOUN.index('TEA'),ADJ.index('HOT');o.ring((GX+CW*(j+.5),GY+CH*(i+.5)),29,VERM,2.6,kr,seg(t,x.tt-.15,x.tt+.35),seed=9,ry=17)
    # ---------------------------------------------------------------- the machine's next words: asked IS THE TEA HOT ?, what it said
    ke=seg(t,x.tm-.55,x.tm+.05)
    if ke>0:
        o.text(R0,120,'asked',24,'i',PENCIL,1,k=ke,halo=5);o.text(R0,164,'IS THE TEA HOT ?',38,'b',INK,1,k=ke,halo=6)
        o.text(R0,AY-45,'the machine said',24,'i',PENCIL,1,k=seg(t,x.tm-.05,x.tm+.4),halo=5)
        w=words(x,si,x.tea);rt=x.ok[si][x.tea];L=lines(o,w);c=GREEN if rt else INK
        ks=seg(t,x.tm+.15,x.twe+.05);tot=sum(len(' '.join(q for q,_,_ in l)) for l in L[:3]);done=0
        kx=fade(t,x.twe,x.tc+.1,.1,.4)                                  # struck out, the first time
        for i,l in enumerate(L[:3]):
            s_=' '.join(q for q,_,_ in l);n=len(s_);kk=max(0,min(1,(ks*tot-done)/max(1,n)));done+=n;y=AY+i*AL
            o.text(R0,y,s_,AS,'t',c,1,k=kk,halo=6)
            if kx>0 and not rt:W=l[-1][1]+l[-1][2];o.line([(R0-6,y-9),(R0+W+8,y-14)],VERM,3.2,kx,seg(t,x.twe+.05+.12*i,x.twe+.4+.12*i))
        # GREAT QUESTION !, ringed
        kg=fade(t,x.tg-.1,x.tl+.1,.2,.4)
        if kg>0 and w[:3]==GQ:
            W=L[0][2][1]+L[0][2][2];o.ring((R0+W/2,AY-12),W/2+24,VERM,3.2,kg,seg(t,x.tg-.05,x.tg+.75),seed=3,ry=27)
        # PERHAPS, struck out
        kp=fade(t,x.tws-.05,x.te+.35,.1,.35)
        if kp>0 and 'PERHAPS' in w and not rt:
            for i,l in enumerate(L[:3]):
                for q,X_,W_ in l:
                    if q=='PERHAPS':y=AY+i*AL;o.line([(R0+X_-5,y-9),(R0+X_+W_+5,y-13)],VERM,3.4,kp,seg(t,x.tws,x.tws+.3))
    # ---------------------------------------------------------------- the count of nudges: 0 as the kit goes back to its random start
    kc=seg(t,x.tz0-.1,x.tz0+.4)
    if kc>0:
        n=int(x.step[si]);o.text(RX,116,f'{n:,}',48,'b',VERM,ease(kc),'r',halo=7);o.text(RX,146,'nudge' if n==1 else 'nudges',26,'i',VERM,ease(kc),'r',halo=5)
    # ---------------------------------------------------------------- the loss, falling
    kl=seg(t,x.tL-.2,x.tL+.3)
    if kl>0:
        o.line([(BX,BY-BH),(BX,BY),(BX+BW,BY)],INK,1.5,1,kl)
        wl=o.width('how wrong',26,'i')
        o.text(BX-14,BY-BH-16,'how wrong',26,'i',INK,1,'l',k=seg(t,x.th-.1,x.th+.6),halo=5)
        o.text(BX-14+wl+20,BY-BH-16,'loss',28,'hi',BLUE,1,'l',k=seg(t,x.tL-.05,x.tL+.45),halo=5)
        # the scales, in type that reads small: nudges across (1,000 and 10,000 stand 81 apart, so each is set 3 off its tick, away from the other), the loss up
        for n,lab,dx in((0,'0',0),(10,'10',0),(100,'100',0),(1000,'1,000',-3),(10000,'10,000',3)):
            u=math.log10(n+1)/math.log10(65001);o.line([(BX+BW*u,BY),(BX+BW*u,BY+7)],INK,1.1,1,kl);o.text(BX+BW*u+dx,BY+30,lab,26,'t',INK,kl,'c',halo=4)
        for v in range(5):
            yv=BY-BH*v/LMAX;o.line([(BX,yv),(BX-7,yv)],INK,1.1,1,kl)
            if v in(0,4):o.text(BX-12,yv+9,str(v),26,'t',INK,kl,'r',halo=4)
        cs=s if t>x.tlo+.5 else min(s,ease(seg(t,x.tlo-.1,x.tlo+.4)))     # the first nudge's step down is drawn at "lower the loss"
        i0=min(int(cs),x.fin);fr=cs-i0
        P=[(BX+BW*x.lx[i],BY-BH*x.ly[i]) for i in range(i0+1)]
        if fr>1e-4 and i0<x.fin:P.append((BX+BW*lerp(x.lx[i0],x.lx[i0+1],fr),BY-BH*lerp(x.ly[i0],x.ly[i0+1],fr)))
        if len(P)>1:o.line(P,VERM,2.8,1)
        kd=smooth(t,x.th-.05,x.th+.3);o.dot(P[-1],6,VERM,kd)
        ci=int(cs+.5) if cs<60 else int(cs)                                 # its value: 4.145 at the start, 3.758 after one nudge, 2.370 after seven, 0.036 at the end
        if kd>0:o.text(BX+BW,BY-BH-16,f'{float(x.Z["loss"][ci]):.3f}',26,'t',VERM,kd,'r',halo=5)
    return x.img(o)
