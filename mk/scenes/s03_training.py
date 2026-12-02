# Training: a real re-run. (N3a N3b N3c N3d N3e)
from kit import *
import mknums as NB
CUE=dict(pre=.5,lines=[('N3a',0),('N3b',.7),('N3c',.6),('N3d',.5),('N3e',1.1)],post=1.6)
NOUN='TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG'.split();ADJ='HOT LATE ASLEEP ROUND REAL HUNGRY MINE'.split()
MARKS={11:(100,.361),12:(100,.005),13:(94.9,0),14:(96.9,0),15:(100,.318),16:(94.5,0),17:(94.7,0),18:(93.5,0),19:(98.6,0),20:(100,.344),21:(94.1,0),22:(98.8,0)}
def setup(x):
    st=x.st;x.Z=NB.ZS();Z={k:x.Z[k] for k in x.Z.files};x.Z=Z;S=np.load(H+'/train_say.npz');x.say=S['say'];x.ok=S['ok'];x.q=[str(q) for q in S['q']];x.a=[str(q) for q in S['a']];x.step=Z['step']
    x.fact={};
    for i,q in enumerate(x.q):
        w=q.split();x.fact[(w[2],w[3])]=(i,'n' if ' NOT ' in x.a[i] else 'p' if 'PERHAPS' in x.a[i] else 'y')
    x.tea=x.fact[('TEA','HOT')][0]
    x.cam=Cam((NB.CX+1.30,-20,NB.CZ+.16),(NB.CX+1.30,0,NB.CZ+.16),size=2.46)
    x.N=Cam((NB.CX,-20,NB.CZ),(NB.CX,0,NB.CZ),size=float(NB.KL['bw'])*9/32)
    lo=np.log10(np.array(Z['loss'])+.004);x.lx=np.log10(x.step+1)/math.log10(65001);x.ly=(lo-lo.min())/(lo.max()-lo.min())
    x.fin=len(x.step)-1
    a=x.at;tb=a('N3b');tm=a('N3b','mistake');tn=a('N3b','nudged');tc=a('N3c');t6=a('N3c','six');tr=a('N3c','Being');t4=x.end('N3c');td=a('N3d')
    s_at=lambda n:int(np.searchsorted(x.step,n))
    x.s6=s_at(6);x.s4150=s_at(4150)
    # which snapshot is shown when (film time -> snapshot number)
    x.keys=[(0,0),(tn-.05,0),(x.end('N3b')+.1,0),(tc+.2,0),(t6-1.0,2),(t6+.1,x.s6),(tr+.1,x.s6),(tr+.7,x.s6+3),(t4+.4,x.s4150),(td+.5,x.s4150+1),(x.end('N3d')+.4,x.fin)]
def snapno(x,t):
    k=x.keys
    for (a,u),(b,v) in zip(k,k[1:]):
        if t<b:
            f=max(0,(t-a)/(b-a));return u+(v-u)*(f*f*(3-2*f) if v-u<60 else f**1.35)
    return k[-1][1]
def words(x,s,i):
    w=[NB.V[j] for j in x.say[s][i]];return w[:w.index('.')+1] if '.' in w else w
def frame(x,t):
    st=x.st;a=x.at;Z=x.Z;tb=a('N3b');tw=a('N3a','wrong')
    s=snapno(x,t);si=int(s+.5) if s<60 else int(s)
    st.state(24*8+.5,st='ABCDEF');st.A['layer']=0;st.A['M']=NB.KL['P'].copy();num=np.zeros(len(st.names),bool);num[NB.NUMI]=True;st.conly('^$')
    out=ease(seg(t,.0,1.4));cam=mixcam(x.N,x.cam,ease3(seg(t,0.,1.9)))
    st.on=NB.KL['has'].copy();o_=~num;st.A['ink'][o_]=1-out;st.A['wash'][o_]=1-out;st.A['layer'][o_]=1
    if out>=1:st.on&=num
    m=NB.model_at(Z,s)
    k0=ease(seg(t,tw-.55,tw+.35))           # from the finished numbers (as the kit was laid out) to the random ones it began with
    if k0<1:
        fm={q:np.array(NB.MODEL[q]) for q in m};m={q:fm[q]*(1-k0)+np.clip(m[q],-1.2,1.6)*k0 for q in m}
    ms,X=NB.setnumbers(st,m);st.on[NB.IX['tab']]=False;st.D.dyn(ms)
    img=st.render(cam,ss=3 if not x.small else 2,lineW=lerp(.72,.9,ease(seg(t,0,1.9))),inkA=.9,wash=1.2,aoR=.03,shadow=3072,sc=(NB.CX,0,NB.CZ),sr=3.9,extra=X,ghost=(1.,1.,.0))
    st.cam=cam
    o=x.ink(img)
    plate(o,t-.9,'Fig. 4','Being wrong','training')
    R0=1352
    # ------------------------------------------------ the nudges, as arrows
    kn=fade(t,a('N3b','nudged')-.1,a('N3c')+.2,.3,.5)
    if kn>0:
        d=np.array(Z['W2'][min(x.fin,12)]).T.ravel()-np.array(Z['W2'][0]).T.ravel();d1=np.array(Z['W1'][12]).ravel()-np.array(Z['W1'][0]).ravel()
        kk=ease(seg(t,a('N3b','nudged')-.1,a('N3b','slightly')+.2))
        W2=np.clip(np.array(m['W2']),-1,1).T.ravel()
        for j in range(288):
            c=NB.cell('w2',j)+[.026,0,.085*W2[j]];p=st.xy(c);L=13*np.sign(d[j])*min(1,abs(d[j])/.1+.35);o.arrow((p[0],p[1]+L*.5),(p[0],p[1]-L*.5-.01),VERM,1.6,kn,kk,head=6)
        W1=np.clip(np.array(m['W1']),-1,1).ravel()
        for j in range(96):
            c=NB.cell('w1',j)+[.09*W1[j],0,.036];p=st.xy(c);L=13*np.sign(d1[j])*min(1,abs(d1[j])/.1+.35);o.arrow((p[0]-L*.5,p[1]),(p[0]+L*.5+.01,p[1]),VERM,1.6,kn,kk,head=6)
    # ------------------------------------------------ the examination
    te=tb-.2;ke=seg(t,te,te+.8);gone=1-smooth(t,a('N3e')-.5,a('N3e')+.1)
    if ke>0 and gone>0:
        o.text(R0,128,'asked',24,'i',PENCIL,gone,k=ke,halo=5);o.text(R0,172,'IS THE TEA HOT ?',38,'b',INK,gone,k=ke,halo=6)
        w=words(x,si,x.tea);rt=x.ok[si][x.tea];tm=a('N3b','mistake')
        ks=seg(t,te+.7,te+2.2);o.text(R0,226,'it said',24,'i',PENCIL,gone,k=seg(t,te+.6,te+.9),halo=5)
        l=[];cur=''
        for q in w:
            if len(cur)+len(q)>26:l.append(cur);cur=q
            else:cur=(cur+' '+q).strip()
        l.append(cur);c=GREEN if rt else INK
        tot=sum(len(q) for q in l);done=0
        for i,q in enumerate(l[:3]):
            kk=max(0,min(1,(ks*tot-done)/max(1,len(q))));done+=len(q);o.text(R0,270+i*42,q,34,'t',c,gone,k=kk,halo=6)
            # struck out in red when it is wrong
            kx=fade(t,tm-.1,a('N3c')+.1,.1,.4)
            if kx>0 and not rt:o.line([(R0-6,262+i*42),(R0+o.width(q,34,'t')+8,256+i*42)],VERM,3.2,kx*gone,seg(t,tm-.1+.12*i,tm+.35+.12*i))
        # great question, ringed
        kg=fade(t,a('N3c','Great')-.1,a('N3c','Being')+.2,.2,.4)
        if kg>0 and si>=x.s6:o.ring((R0+158,258),182,VERM,3.4,kg*gone,seg(t,a('N3c','six')-.2,a('N3c','six')+.5),seed=3,ry=32)
        n=int(x.step[si]);kc=seg(t,a('N3b','nudged')-.1,a('N3b','nudged')+.5)
        if kc>0:
            o.text(1866,128,f'{n:,}',54,'h',VERM,gone*ease(kc),'r',halo=7);o.text(1866,160,'nudge' if n==1 else 'nudges',26,'i',VERM,gone*ease(kc),'r',halo=5)
    # ------------------------------------------------ the fifty-six facts
    tf=a('N3a','taught');kf=seg(t,tf-.2,tf+1.6)
    if kf>0 and gone>0:
        gx,gy,cw,ch=R0+112,486,56,36
        for j,q in enumerate(ADJ):o.text(gx+cw*(j+.5)-6,gy-10,q,17,'t',INK,gone*ease(seg(kf,.1+.05*j,.3+.05*j)),'l',rot=-38,halo=4)
        for i,q in enumerate(NOUN):o.text(gx-12,gy+ch*(i+.5)+6,q,18,'t',INK,gone*ease(seg(kf,.1+.05*i,.3+.05*i)),'r',halo=4)
        o.rect(gx,gy,cw*7,ch*8,INK,.8*gone*ease(kf),stroke=1.3)
        for j in range(1,7):o.line([(gx+cw*j,gy),(gx+cw*j,gy+ch*8)],INK,.7,.5*gone,kf)
        for i in range(1,8):o.line([(gx,gy+ch*i),(gx+cw*7,gy+ch*i)],INK,.7,.5*gone,kf)
        tick=t>tb-.1
        for i,q in enumerate(NOUN):
            for j,r in enumerate(ADJ):
                f,v=x.fact[(q,r)];k=ease(seg(kf,.3+.07*(i+j)/1.6,.45+.07*(i+j)/1.6));px,py=gx+cw*(j+.5),gy+ch*(i+.5);lab=dict(y='yes',n='no',p='perhaps')[v]
                g=1 if not tick else (1 if x.ok[si][f] else .33)
                o.text(px,py+6,lab,18 if v!='p' else 15,'i',INK if not tick or not x.ok[si][f] else GREEN,k*gone*g,'c')
        # the three read out
        for n,(q,r,wd,e) in enumerate((('TRAIN','LATE','train','late'),('CHEESE','MINE','cheese','mine'),('MOON','MINE','moon','well'))):
            kk=fade(t,a('N3a',wd)-.05,tb+.1,.2,.5);i,j=NOUN.index(q),ADJ.index(r)
            if kk>0:o.ring((gx+cw*(j+.5),gy+ch*(i+.5)),29,VERM,2.6,kk,seg(t,a('N3a',wd)-.05,a('N3a',wd)+.45),seed=n+5,ry=17)
        if tick:o.text(gx+cw*7,gy+ch*8+34,f'{int(x.ok[si].sum())} right of 56',26,'i',GREEN if x.ok[si].all() else INK,gone*smooth(t,tb,tb+.6),'r',halo=5)
    # ------------------------------------------------ the falling curve
    tl=a('N3b','embarrassing');kl=seg(t,tl-.5,tl+.5)
    if kl>0 and gone>0:
        bx,by,bw,bh=R0+112,1000,392,140
        o.line([(bx,by-bh),(bx,by),(bx+bw,by)],INK,1.5,gone,kl);o.text(bx-12,by-bh+8,'embarrassment',24,'i',INK,gone,'l',k=seg(t,tl-.1,tl+.8),halo=5) if False else o.text(bx-14,by-bh-16,'embarrassment',26,'i',INK,gone,'l',k=seg(t,tl-.1,tl+.9),halo=5)
        o.text(bx+o.width('embarrassment',26,'i')+6,by-bh-16,'or loss',24,'hi',BLUE,gone,'l',k=seg(t,tl+.5,tl+1.2),halo=5)
        for n,lab in((0,'1'),(9,'10'),(99,'100'),(999,'1,000'),(9999,'10,000')):
            u=math.log10(n+1)/math.log10(65001);o.line([(bx+bw*u,by),(bx+bw*u,by+7)],INK,1.1,gone,kl);o.text(bx+bw*u,by+26,lab,16,'t',INK,gone*kl,'c',halo=4)
        o.text(bx+bw+2,by+26,'nudges',18,'i',PENCIL,gone*kl,'l',halo=4) if False else None
        P=[(bx+bw*x.lx[i],by-bh*x.ly[i]) for i in range(si+1)]
        if len(P)>1:o.line(P,VERM,2.8,gone)
        o.dot(P[-1],6,VERM,gone*kl)
    # ------------------------------------------------ twelve report cards
    t12=a('N3e');kr=seg(t,t12-.2,t12+1.4)
    if kr>0:
        for n,(no,(mk,mg)) in enumerate(sorted(MARKS.items())):
            cx,cy=R0+20+(n%3)*172,150+(n//3)*196;k=ease(seg(kr,.04*n,.04*n+.35))
            if k<=0:continue
            o.rect(cx+3,cy+4,150,170,(120,100,80),.16*k);o.rect(cx,cy,150,170,(250,244,230),k);o.rect(cx,cy,150,170,INK,k,stroke=1.3)
            o.text(cx+75,cy+32,f'Machine {n+1}',20,'i',PENCIL,k,'c');o.text(cx+75,cy+92,f'{mk:g}%',40,'h',INK,k,'c')
            kk=seg(t,a('N3e','Eight')-.1+.05*n,a('N3e','Eight')+.25+.05*n)
            if mk<100:o.text(cx+75,cy+146,'failed',30,'hi',VERM,1,'c',k=kk,rot=0)
            else:o.text(cx+75,cy+146,'passed',30,'hi',GREEN,1,'c',k=kk)
            if no==11:o.ring((cx+75,cy+86),100,VERM,3.4,1,seg(t,x.end('N3e')+.2,x.end('N3e')+.9),seed=11,ry=96)
        o.text(R0+20,968,'the one we built',30,'hi',VERM,1,k=seg(t,x.end('N3e')+.6,x.end('N3e')+1.3),halo=5) if False else None
    return x.img(o)
