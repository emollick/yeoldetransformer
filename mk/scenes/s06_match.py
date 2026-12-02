# The match: the newest tablet is read from underneath; every tablet in turn is compared with what it asked for; three levers, three grooves, one cord. (N6a N6b N6c)
from kit import *
CUE=dict(pre=1.0,lines=[('N6a',0),('N6b',.9),('N6c',.5)],post=1.2)
C=24*11                                    # the cycle that will answer HOT; the last word so far is IS (slot 10)
WORDS=['IS','THE','TEA','HOT','?','GREAT','QUESTION','!','THE','TEA','IS']
CAR=r'^E\.tab\.'
LEV=r'^B\.(beam|vr|xh|mp|gr|gl|cp|k\.|rk\.[0-2]|sl\.[0-2]|slv\.[0-2])'
def setup(x):
    x.st.state(C+.5,st='ABE');st=x.st
    x.car=[n for n in st.nodes if n.startswith('E.tab.') and np.hypot(*(st.pos(n)[:2]-np.array([-5.3,.15])))<1. and 1.<st.pos(n)[2]<1.5]
    x.carrx=r'^(%s)$'%'|'.join(re.escape(n) for n in x.car)
    P=srv().ask(cmd='plan')['plans'][11];x.P=P;x.R={R['j']:R for R in P['reads'] if R['id']}
    x.q=P['q']
    # cameras
    x.A=Cam((-4.3,-4,1.5),(-4.60,-.15,1.265),size=.27)
    x.B=Cam((-5.3+.35,-4,3.6),(-4.90,0,1.28),size=.98)
    x.B2=Cam((-5.3+.9,-4,3.0),(-4.62,-.05,1.36),size=.80)
    x.C=Cam((-4.65,-4.2,2.35),(-3.60,-.1,1.43),size=.56,shift=(.06,0))
    x.D=Cam((-4.55,-4.2,2.35),(-3.66,-.1,1.52),size=.50,shift=(.10,0))
    a=x.at
    tr=a('N6a','read');x.tr=tr;tc=a('N6a','Then');x.tc=tc;te=a('N6a','Are');x.te=te
    x.t3=a('N6b','Three');tg=a('N6b','agree');td=a('N6b',"don't");tw=a('N6b','whichever');x.tg,x.td,x.tw=tg,td,tw
    t6=a('N6c')
    # machine time: what the machine is doing at each moment of the scene
    x.mk=[(0,.30),(tr-.3,.40),(tr+1.0,.605),(tc-.4,.615),(tc+.3,.97),(tc+1.0,1.0),(te-.6,8.10),(te+.1,8.46),(te+.5,8.60),(te+1.5,8.62),(x.t3-.2,9.0),(x.t3+.5,9.46),(x.t3+1.6,9.62),(tg+1.4,9.64),
          (td-.1,10.93),(td+.1,11.46),(td+1.5,11.62),(tw-.5,11.64),(tw+.2,12.46),(tw+.7,12.62),(x.at('N6c')+.6,12.64),(x.end('N6c')+.2,16.6),(x.dur+9,16.62)]
def mt(x,t):return C+ramp(t,x.mk,[True]*(len(x.mk)-1))
def frame(x,t):
    st=x.st;m=mt(x,t);S=st.state(m,st='ABE');tk=m-C
    st.on&=~st.sel(r'^E\.(?!tab)');st.on&=~(st.sel(r'^E\.tab')&~st.sel(x.carrx));st.conly('^[AB]')
    tC=x.t3-2.0
    cam=cams(t,[(0,x.A),(x.tc-.2,mixcam(x.A,x.A,0)),(x.tc+1.5,x.B),(x.te+1.3,x.B2),(x.t3+.6,x.C),(x.at('N6c'),x.C),(x.end('N6c')+.4,x.D)])
    kl=smooth(t,x.t3-.8,x.t3+.2);kt=1-smooth(t,x.te+1.6,x.t3)
    # what is in colour
    last='E.tab.0.1' if False else None
    headslot=(10+round(min(max(tk,0),16)-.22)) if tk>=.5 else 10
    newest=max(x.car,key=lambda n:(n.startswith('E.tab.0'),n))          # second copy of IS
    st.focus(x.carrx,.25+.75*max(.0,smooth(t,x.tc-.2,x.tc+.8))*kt if kt<1 else .25+.75*smooth(t,x.tc-.2,x.tc+.8))
    st.focus(r'^E\.tab\.0\.1$',max(kt,.25));st.focus(r'^A\.fu\.[0-6]$',kt*(1-smooth(t,x.tc+.6,x.tc+1.4)));st.focus(r'^A\.(comb|fk\.|fv\.)',kt*smooth(t,x.tc,x.tc+1)*.9)
    for i in range(3):
        st.tint(f'^A\\.fu\\.{i}$',TV,.9)
    if kl>0:
        st.focus(LEV,kl);st.focus(r'^B\.st\.(vcast|rails|lyres)',.75*kl);st.cfocus(r'^B\.sum$',kl,tint=TV if t>x.at('N6c')-.4 else None,ta=smooth(t,x.at('N6c')-.4,x.at('N6c')+.3),r=1+.5*smooth(t,x.at('N6c')-.2,x.at('N6c')+.6))
        # while one lever is explained the other two stand back
        one=smooth(t,x.at('N6b','wanted')-.4,x.at('N6b','wanted')+.2)*(1-smooth(t,x.td-.2,x.td+.4))
        for i in (1,2):
            st.set(f'^B\\.(beam|vr|xh|mp|gr|gl|cp|k|rk|sl|slv)\\.{i}',wash=lerp(1,.28,one),ink=lerp(1,.5,one))
    img=st.render(cam,shadow=2048,sc=tuple(cam.at),sr=2.2*cam.size+.2,lineW=1.1,aoR=.02)
    o=x.ink(img)
    plate(o,t-.2,'Fig. 7','The match','query against key')
    a=x.at
    # ---- the newest tablet, read from underneath
    k1=1-smooth(t,x.tc-.1,x.tc+.5)
    if k1>0:
        p=st.xy('E.tab.0.1');o.leader((p[0]+50,p[1]-98),(p[0]+330,p[1]-205),'the last word',size=30,k=seg(t,a('N6a','last')-.1,a('N6a','last')+.8),a=k1)
        kf=seg(t,x.tr+.1,x.tr+.9)
        for i in range(3):
            q=st.xy(f'A.fu.{i}');v=x.q[i]
            number(o,q[0]-4+ (i-1)*26,q[1]+150,v,'{:.2f}',30,a=k1*smooth(t,a('N6a','here')+.12*i,a('N6a','here')+.5+.12*i))
        q=st.xy('A.fu.1');kk=smooth(t,a('N6a','here'),a('N6a','here')+.5)
        o.text(q[0],q[1]+212,'what it is looking for',32,'i',INK,k1,'c',k=seg(t,a('N6a','here'),a('N6a','here')+.9),halo=6)
        o.text(q[0],q[1]+250,'query',30,'i',BLUE,k1,'c',k=seg(t,a('N6a','here')+.5,a('N6a','here')+1.1),halo=6)
    # ---- are you it?
    if x.te-.1<t<x.t3+.2:
        n='E.tab.2.0';p=st.xy(n);fa=fade(t,x.te-.1,x.t3+.1,.25,.5)
        o.text(p[0]-30,p[1]-150,'Are you it?',46,'i',VERM,fa,'c',k=seg(t,x.te,x.te+.6),halo=8)
    # ---- the levers
    if kl>0:
        W=a('N6b','wanted');K=a('N6b','says');L=kl
        ends=1-smooth(t,x.td-.4,x.td+.1)
        for i in (range(1)):
            p=st.xy(st.pos('B.sl.0')+np.array([-.02,0,0]));q=st.xy('B.slv.0')
            o.arrow((p[0]-190,p[1]+6),(p[0]-62,p[1]+2),VERM,5,ends,seg(t,W-.25,W+.3),head=18)
            o.arrow((q[0]-150,q[1]-2),(q[0]-24,q[1]-2),VERM,5,ends,seg(t,K-.25,K+.3),head=18)
            o.text(p[0]-206,p[1]+14,'what is wanted',31,'i',INK,L,'r',k=seg(t,W-.1,W+.7),halo=6);o.text(p[0]-206,p[1]+48,'query',27,'i',BLUE,L,'r',k=seg(t,W+.3,W+.9),halo=6)
            o.text(q[0]-166,q[1]+6,'what the tablet says it is',31,'i',INK,L,'r',k=seg(t,K-.1,K+.8),halo=6);o.text(q[0]-166,q[1]+40,'key',27,'i',BLUE,L,'r',k=seg(t,K+.4,K+.9),halo=6)
        v=[abs(d) for d in S['dif']]
        show=smooth(t,x.tg-.2,x.tg+.3)
        for i in range(3):
            p=st.xy(f'B.mp.{i}');al=show*(1 if i==0 else smooth(t,x.td,x.td+.5))
            number(o,p[0]+40,p[1]-34,v[i],size=36,f='i',al='l',a=al)
        # the groove
        kg=fade(t,x.td+.0,x.at('N6c')-.2,.4,.4)
        if kg>0:
            p=st.xy('B.mp.0');o.ring((p[0]-4,p[1]+44),78,VERM,3.2,kg,seg(t,x.td+.2,x.td+.9),seed=2)
        w='HOT' if tk<10 else '?' if tk<11 else 'GREAT' if tk<12 else 'QUESTION'
        if t<a('N6c')+.4 and t>x.t3-.2:
            r=x.R[int(round(tk-.22))+10-16 if tk>=5.5 else 0] if tk>=5.5 else None
            j=int(round(tk-.10))-6
            if 0<=j<11:
                settled=.5<(tk-math.floor(tk))<.92
                o.text(1700,250,'now reading',24,'i',PENCIL,L*(1-smooth(t,a('N6c')-.2,a('N6c')+.4)),'c',halo=5);o.text(1700,312,WORDS[j],58,'h',INK,L*(1-smooth(t,a('N6c')-.2,a('N6c')+.4)),'c',halo=8)
    # ---- the sum, word by word
    t6=a('N6c')
    if t>t6-.2:
        p=st.xy('B.mp.1');o.text(1668,196,'how far from what was wanted',27,'i',INK,1,'c',k=seg(t,t6+.1,t6+1.2),halo=6)
        tot=S['D']
        for j in range(11):
            # each line is written as the reading of slot j is completed
            kk=seg(tk,j+6+.45,j+6+.8) if j>6 else smooth(t,t6+.3+.1*j,t6+.6+.1*j)
            if kk<=0:continue
            best=j==3;y=246+j*44;o.text(1640,y,WORDS[j],30,'t',VERM if best and tk>15.9 else INK,1,'r',k=kk,halo=5);o.text(1672,y,f"{x.R[j]['D']:.2f}",30,'i',VERM if best and tk>15.9 else INK,1,'l',k=kk,halo=5)
        if tk>16.2:o.ring((1652,246+3*44-10),86,VERM,3,1,seg(t,x.end('N6c')+.1,x.end('N6c')+.8),seed=7,ry=27)
        g=st.xy(st.pos('B.mp.0')+np.array([-.20,0,-.02]));o.leader((741,470) if False else st.xy((-3.93,-.36,1.75)),(560,560),'one cord: the sum',size=30,k=seg(t,t6+.3,t6+1.2),side='l',c=VERM)
    o.block(7,17,'Match levers')
    return x.img(o)
