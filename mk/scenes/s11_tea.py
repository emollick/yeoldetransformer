# The tea (N11a, N11b). A chat program draws each word at random, with better chances for higher scores. Here 24 noise cams jog the rods,
# as far as a sliding rail allows; the tea's thermometer sets the rail, and that setting is the temperature. Cold tea: no jogging, the
# answer never changes. Hotter tea: bigger jogs, lower rods can win. At the hottest only about one answer in nine is the taught one.
from kit import *
from PIL import ImageFilter
CUE=dict(pre=1.0,lines=[('N11a',0),('N11b',.7)],post=1.3)
MT=24*11+17.0              # the turn that chose HOT, at tick 17: every sum is in, the bail has not yet come down (where s10 ends)
VOC="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split()
# How often the whole answer to IS THE TEA HOT ? is exactly the taught answer, GREAT QUESTION ! THE TEA IS HOT ., with the tea held at
# temperature T all the way through: 2,000 runs at each T, the noise shaft started at evenly spread angles (clarity/worked_example.md 3.8;
# recomputed for this scene with am/core.js run(): 100.0, 87.0, 66.2, 31.9 and 10.8 %, 41 different answers at 2)
TAUGHT=[(0.,1.),(.5,.870),(1.,.662),(1.5,.319),(2.,.108)]
RODS=r'^D\.(rod|lab|plg|plh)\.\d+$'
NOISE=r'^D\.(cams|fol\.\d+|frl\.\d+|rkr\.\d+|die\.\d+|fng\.\d+|anc\.\d+|rake|tsh)$'     # cams, followers, rockers, dies, fingers, yokes, the rail and its shaft
RAIL=r'^D\.(rake|tsh)$'
DRIVE=r'^D\.(tlink|tarb|tempframe)$'                                                      # where the tea's link comes in, and the rail's own little dial
CUP=r'^G\.(st398|st400|st423|st425|st427|st432|teasurf|skin)$'
LINK=r'^G\.(r\d|bc\d|rol\d|rb\d|st6[6-9]\d|st7[0-9]\d|st80\d)$'                           # rods, bell cranks, rollers and their pedestals
LINKT=r'^G\.(r\d|bc\d|rb\d)$|^D\.(tlink|tarb)$'                                          # the moving link, from the thermometer to the rail
TEA=np.array((-2.245,-1.63,.765))                                                       # the middle of the tea's surface (st_G.js CX, CY, ZTEA)
DIAL=np.array((-2.245,-1.6635,.926))                                                    # the thermometer's dial (G.st566, facing -y), radius about .05
DC=(300,852,180)                                                                        # the dial drawn large in a circle: centre and radius (1920 x 1080 units)
DS=.164                                                                                 # its view: half the height of the sheet, in metres
CHART=(800,956,500,246)                                                                 # the chart: left, baseline, width, height
FADE=(600,700)                                                                          # under the rods (N11b) the drawing fades into the paper between these heights
VK=[1-(j/4.5)**2 for j in range(-4,5)]                                                  # the vermilion passes from rod to rod over nine frames (about .3 s), centred where they pass
TSH=1.08                                                                                # the rail's shadow starts to cross its shaft (D.tsh) at this temperature, in the noise bay's view (covers it by 1.30)
def setup(x):
    st=x.st;a=x.at
    S=st.state(MT,st='CDEFG',temp=0.);x.P0=S['psi']           # the noise shaft where this turn left it
    lo,hi=wboxes(st.M);g=np.array([n[0]=='G' for n in st.names])
    # of the room keep only the tea table and the link to the machine
    near=(lo[:,0]>-2.75)&(hi[:,0]<-.15)&(lo[:,1]>-2.1)&(hi[:,1]<.5)&(hi[:,2]<1.6)
    x.room=g&~near;x.steam=st.sel(r'^G\.steam')
    # the thermometer: everything on its stand over the cup
    x.therm=g&(lo[:,0]>-2.34)&(hi[:,0]<-2.13)&(lo[:,1]>-1.73)&(hi[:,1]<-1.48)&(lo[:,2]>.69)&(hi[:,2]<1.0)&~st.sel(CUP)&~x.steam
    x.therm|=st.sel(r'^G\.(spindle|arbor)$')
    x.other=np.array([n[0] in 'CEF' for n in st.names])        # the rest of the machine, faded out behind the tea
    x.E=np.array([n[0]=='E' for n in st.names])
    # cameras: where s10 ends (NOT to HOT); the rods from NOT to REAL, high on the sheet; the noise bay; the tea and its link to the rail
    x.C0=Cam((2.62,-20,4.06),(2.62,0,4.06),size=.78)
    x.CR=Cam((3.03,-20,3.68),(3.03,0,3.68),size=.93)                                 # its edges fall between label plates: none is cut
    c=np.array((1.0,.08,.41));x.CN=Cam(c+(-6,-7,3.5),c,size=.42)
    c=np.array((-.95,-.6,.42));x.CT=Cam(c+(-5,-6.5,4.5),c,size=1.05)
    # times
    x.tChat=a('N11a','chat');x.tDraws=a('N11a','draws');x.tHere=a('N11a','Here');x.tNoise=a('N11a','noise');x.tRods=a('N11a','rods')
    x.tAs=a('N11a','as');x.tSl=a('N11a','sliding');x.tRail=a('N11a','rail');x.tAllows=a('N11a','allows')
    x.tTeas=a('N11a',"tea's");x.tTherm=a('N11a','thermometer');x.tSets=a('N11a','sets');x.tRail2=a('N11a','rail',n=2)
    x.tTemp=a('N11a','temperature');x.eA=x.end('N11a')
    x.tCold=a('N11b','Cold');x.tSo=a('N11b','so');x.tNever=a('N11b','never');x.tHotter=a('N11b','Hotter');x.tHottest=a('N11b','hottest')
    x.tOne=a('N11b','one');x.tNine=a('N11b','nine');x.tOne2=a('N11b','one',n=2);x.tTaught=a('N11b','taught')
    # the pictures: the rods; a dissolve to the noise bay; the camera draws back from the rail to the tea; a dissolve back to the rods
    x.dRN=(x.tHere-.35,x.tHere+.55)
    x.mNT=(x.tAllows+.32,x.tTeas+.78)
    x.dTR=(x.eA-.1,x.tCold-.05)
    x.CK=[(0,x.C0),(x.tChat-.05,x.C0),(x.tDraws+.25,x.CR)]
    # the tea's temperature (0 cold .. 2 the hottest), set by hand while the machine stands at the adjective
    x.TK=[(0,0.),(x.tDraws,0.),(x.tDraws+.8,1.),(x.tAs-.05,1.),(x.tAs+.45,0.),(x.tRail-.05,0.),(x.tAllows+.35,2.),
          (x.tSets-.05,2.),(x.tRail2+.4,1.),(x.tCold-.1,1.),(x.tCold+.5,0.),(x.tHotter-.05,0.),(x.tHottest,2.)]
    # the noise shaft, turned by hand: (start, end, speed in rad/s). The rods' own tallest then goes HOT, NOT, PERHAPS, HOT in the first;
    # in the second, as the tea heats, PERHAPS and REAL win at 'lower rods can win', HOT again, and NOT from 'hottest' to the end
    x.turns=[(x.tDraws-.25,x.tAllows+.9,.9),(x.tHotter-.2,x.tHottest+.63,.5)]
    # as the tea heats to 2 over 'rail allows' the rail slides about 20 mm a frame, and its shadow crosses the shaft under it within one frame: the time it starts (bay())
    lo,hi=x.tRail-.05,x.tAllows+.35
    for i in range(40):
        c=(lo+hi)/2
        if temp(x,c)<TSH:lo=c
        else:hi=c
    x.tSh=hi
def temp(x,t):return ramp(t,x.TK)
def psi(x,t):
    """the noise shaft, turned by hand: each turn eases in and out over e seconds"""
    o=x.P0;e=.6
    for a,b,w in x.turns:
        L=b-a;u=min(max(t-a,0.),L)
        o+=w*(u*u/(2*e) if u<e else u-e/2 if u<=L-e else (L-e)-(L-u)**2/(2*e))
    return o
def fadeout(st,m,k):
    """parts drawn more faintly than pale pencil (k 1 as usual .. 0 gone)"""
    st.A['ink'][m]*=k;st.A['wash'][m]*=k
    if k<=0:st.on&=~m
def winner(S):return int(np.argmax(S['rod']))
def tallest(x,t):
    """the rod that stands tallest at scene time t, from the machine's state as rods() loads it (asked for without placing the parts)"""
    c=int(MT//24);return int(np.argmax(srv().ask(c=c,t=round(MT-24*c,6),temp=temp(x,t),psi=psi(x,t),only=[])['state']['rod']))
def verm(x,t):
    """how much of the vermilion each rod has at scene time t: all of it on the tallest, handed from one rod to the next over about .3 s
    (nine frames, centred where they pass) each time another rod overtakes it; a tint switched in one frame would be a pop"""
    w={}
    for j,k in zip(range(-4,5),VK):v=tallest(x,t+j/FPS);w[v]=w.get(v,0.)+k
    return {next(iter(w)):1.} if len(w)==1 else {v:k/sum(VK) for v,k in w.items()}
# -------------------------------------------------------------------- the pictures
def rods(x,t,T,cam):
    """the rods from the front: the tallest, the word the bail would choose now, in vermilion"""
    st=x.st;S=st.state(MT,st='CDEFG',temp=T,psi=psi(x,t))
    st.on&=~(x.room|x.steam|x.E)
    st.focus(RODS,lerp(.4,1.,smooth(t,x.tChat,x.tDraws+.25)))                          # as s10 leaves them: NOT, PERHAPS and HOT inked, the rest standing back
    st.focus(r'^D\.(rod|lab|plg|plh)\.(7|8|17)$',1.)
    for v,k in verm(x,t).items():st.tint(rf'^D\.(rod|plg|plh)\.{v}$',TV,.88*k);st.tint(rf'^D\.lab\.{v}$',TV,.35*k)
    C0=st.C.copy()
    kC=smooth(t,x.dRN[0]-.5,x.dRN[0]+.3)*(1-smooth(t,x.dTR[0],x.dTR[1]))              # the cords that run down to the noise bay, as it dissolves in
    if kC>0:st.cfocus(r'^D\.cord\.',.5*kC)
    rnd=lambda:st.render(cam,shadow=2048,sc=tuple(cam.at),sr=2.2*cam.size+.2,lineW=1.1,aoR=.02)
    img=rnd()
    # cfocus puts the cords on the solid front layer at any k>0, so they would leave the pencil in one frame where their ramp starts (6.0 s) and come back
    # to it in one frame where it ends (17.04 s): over the first .3 s of the ramp, and over its last .3 s, the picture is dissolved from (to) one rendered
    # without their focus (same state, same camera)
    kp=1-smooth(t,x.dRN[0]-.5,x.dRN[0]-.2) if t<x.dRN[0] else smooth(t,x.dTR[1]-.3,x.dTR[1]) if t>x.dTR[0] else 0.
    if kC>0 and kp>0:C1=st.C;st.C=C0;img=blendimg(img,rnd(),kp);st.C=C1
    if t>x.dTR[0]:                                                                      # N11b: under the rods the drawing fades into the paper, for the dial and the chart
        h=img.shape[0];y=(np.arange(h,dtype=np.float32)+.5)/st.k;m=.9*np.clip((y-FADE[0])/(FADE[1]-FADE[0]),0,1)
        m=m*m*(3-2*m);img=maskimg(img,st.paperimg,np.broadcast_to(m[:,None],img.shape[:2]))
    return img,S
def bay(x,t,T,cam):
    """the noise bay, and the tea with its link to the rail"""
    st=x.st;S=st.state(MT,st='CDEFG',temp=T,psi=psi(x,t))
    st.on&=~(x.room|x.steam)
    kL=smooth(t,x.mNT[0],x.mNT[1]-.2)                                                   # the tea and its link
    st.focus(NOISE,1.-.35*kL);st.cfocus(r'^D\.cord\.',.5*(1-kL))
    kr=smooth(t,x.tSl-.3,x.tSl+.05)                                                     # the rail turns vermilion by 'sliding' (over .35 s: in .2 s its thin shaft changed in one step)
    if kr>0:st.tint(RAIL,TV,.8*kr)
    st.focus(DRIVE,kL);st.focus(LINK,kL);st.focus(CUP,kL);st.focus(x.therm,kL)
    kT=smooth(t,x.tSets-.3,x.tSets+.2)                                                  # the temperature's way from the cup to the rail
    if kT>0:st.tint(LINKT,TV,.9*kT);st.tint(r'^G\.arbor$',TV,.9*kT)
    fadeout(st,x.E,.2)                                                                  # the keys stand well back: their words are not labels here
    fadeout(st,x.other&~x.E,1-.8*kL)
    rnd=lambda **k:st.render(cam,shadow=2048,sc=tuple(cam.at),sr=2.2*cam.size+.2,lineW=1.1,aoR=.02,**k)
    ks=smooth(t,x.tSh,x.tSh+.3)
    if not 0<ks<1:return rnd(),S
    # the rail slides about 20 mm a frame here and its shadow crosses the thin shaft under it within one frame (x.tSh): on the shaft the shadow is dissolved
    # in over .3 s from the shaft as drawn without the rail (same state, same camera). Next to the rail's own edge the picture is left as it is
    img,ids=rnd(ids=True);on=np.flatnonzero(st.on);nm=st.names[on]
    sh=ids==1+int(np.flatnonzero(nm=='D.tsh')[0]);rl=ids==1+int(np.flatnonzero(nm=='D.rake')[0])
    rk=st.sel(r'^D\.rake$')&st.on;st.on&=~rk;im0=rnd();st.on|=rk
    r=max(1,int(round(3*st.k)));near=Image.fromarray(rl.astype(np.uint8)*255).filter(ImageFilter.MaxFilter(2*r+1)).filter(ImageFilter.GaussianBlur(2*r))
    m=sh*(1-np.asarray(near,np.float32)/255)
    return maskimg(img,im0,m*(1-ks)),S
def dial(x,t,img,cam):
    """the thermometer's dial drawn large in a circle on the sheet, seen face on, from 'thermometer' to the end"""
    st=x.st;ki=ease(seg(t,x.tTherm-.1,x.tTherm+.35))
    if ki<=0:return img,0.
    cx,cy,r=DC;st.on&=x.therm;st.focus(x.therm,1.);st.tint(r'^G\.arbor$',TV,.9)
    ci=Cam(DIAL+(0,-20,.0),DIAL,size=DS,shift=(cx/960-1,1-cy/540))
    di=st.render(ci,shadow=0,lineW=1.1,aoR=.02);st.cam=cam                             # no cast shadows: the pointer's would smudge the dial
    h,w=img.shape[:2];yy,xx=np.ogrid[:h,:w];K=st.k;d=np.sqrt((xx-cx*K)**2+(yy-cy*K)**2)
    m=np.clip((r*K*ki-d)/1.2+.5,0,1).astype(np.float32)
    return maskimg(img,di,m),ki
def frame(x,t):
    st=x.st;T=temp(x,t)
    if t<x.dRN[1]:                                                                      # the rods (and the dissolve to the noise bay)
        cam=cams(t,x.CK);img,S=rods(x,t,T,cam);view='R';kv=1.
        if t>x.dRN[0]:
            k=smooth(t,x.dRN[0],x.dRN[1]);im2,S2=bay(x,t,T,x.CN);img=blendimg(img,im2,k)
            if k>=.5:cam=x.CN;view='N';S=S2;st.cam=cam
            kv=abs(2*k-1)
    elif t<x.dTR[0]:                                                                    # the noise bay, then back to the tea
        cam=cams(t,[(0,x.CN),(x.mNT[0],x.CN),(x.mNT[1],x.CT)]);img,S=bay(x,t,T,cam);view='N';kv=1.
    else:                                                                               # the tea, dissolving to the rods
        img,S=rods(x,t,T,x.CR);cam=x.CR;view='R';kv=1.
        if t<x.dTR[1]:
            k=smooth(t,x.dTR[0],x.dTR[1]);im2,S2=bay(x,t,T,x.CT);img=blendimg(im2,img,k)
            if k<.5:cam=x.CT;view='N';S=S2
            kv=abs(2*k-1)
    st.cam=cam
    img,kd=dial(x,t,img,cam)
    o=x.ink(img)
    plate(o,t-.3,'Fig. 12','The tea','temperature')
    if view=='N':lab_bay(x,o,t,T,kv);lab_tea(x,o,t,T,kv)
    lab_dial(x,o,t,T,kd)
    if view=='R':lab_chart(x,o,t,T,kv)
    o.block(12,14,'Noise cams')
    return x.img(o)
# -------------------------------------------------------------------- lettering
def lab_bay(x,o,t,T,kv):
    """the noise bay: the cams, and the sliding rail; both lettered on the paper below the rail"""
    st=x.st;al=kv*(1-smooth(t,x.mNT[0]+.1,x.mNT[0]+.5))
    if al<=0:return
    p=st.xy((.22*5-.152,.22-.03,.42-.05))                                               # the face of the sixth cam
    o.leader(p,(880,950),'24 noise cams',size=34,k=seg(t,x.tNoise-.15,x.tNoise+.6),a=al,side='r')
    a0=st.xy((.953,-.034,.656));a1=st.xy((.953,-.034,.796))                             # beside the sixth cord, up to its rod
    o.arrow((a0[0]+24,a0[1]),(a1[0]+24,a1[1]),INK,2.0,al,seg(t,x.tRods-.2,x.tRods+.4),head=13)
    o.text(a0[0]+40,(a0[1]+a1[1])/2+10,'to the rods',30,'i',INK,al,'l',k=seg(t,x.tRods-.05,x.tRods+.6),halo=6)
    q=st.xy((.22*7-.152,.175-.1*T,.265))                                                # the rail, under the eighth column
    o.leader(q,(1500,800),'sliding rail',size=34,k=seg(t,x.tSl-.1,x.tSl+.7),a=kv*(1-smooth(t,x.mNT[0]+.3,x.mNT[0]+.7)),side='r')
def lab_tea(x,o,t,T,kv):
    """steam over the cup while the tea is hot; the thermometer, joined to its dial drawn large in the circle"""
    st=x.st;kL=smooth(t,x.mNT[0],x.mNT[1]-.2)
    ks=smooth(T,.15,1.)*kL*kv
    if ks>0:
        f=540/st.cam.size
        for j,dx in enumerate((-.034,.036)):
            p=st.xy(TEA+(dx,0,.004));h=.05*f*(.6+.4*min(1,T/2))
            P=[(p[0]+f*(.004+.007*u)*math.sin(4.4*u-1.9*t+j*2.6)+f*.003*u*math.sin(2.3*u-1.1*t+j),p[1]-h*u) for u in np.linspace(0,1,21)]
            o.line(P,PENCIL,1.4,ks*(.55+.2*math.sin(t*.9+j*2.3)),1,k0=.08,curve=True)
    kc=seg(t,x.tTherm-.05,x.tTherm+.45)*kv
    if kc>0:                                                                            # from the circle to the thermometer over the cup
        cx,cy,r=DC;p=st.xy(DIAL);d=np.array(p)-(cx,cy);u=d/np.linalg.norm(d)
        o.line([(cx+u[0]*r,cy+u[1]*r),(p[0]-u[0]*24,p[1]-u[1]*24)],INK,1.3,kv,ease(kc))
        o.ring(p,22,INK,1.5,kv,kc,seed=2)
        o.text(p[0],p[1]-58,"the tea's thermometer",30,'i',INK,kv,'c',k=seg(t,x.tTherm,x.tTherm+.8),halo=6)
def lab_dial(x,o,t,T,kd):
    """the circle: its rim, and what the dial reads, the temperature"""
    if kd<=0:return
    cx,cy,r=DC;P=[(cx+r*kd*math.cos(2*math.pi*i/96),cy+r*kd*math.sin(2*math.pi*i/96)) for i in range(97)]
    o.line(P,INK,1.8,1,1.)
    o.text(cx,cy-r-22,'temperature',38,'hi',BLUE,1,'c',k=seg(t,x.tTemp-.05,x.tTemp+.6),halo=7)
    kh=seg(t,x.tHottest-.1,x.tHottest+.5)
    if kh>0:                                                                            # at the hottest: the pointer at the end of the scale
        st=x.st;ci=Cam(DIAL+(0,-20,.0),DIAL,size=DS,shift=(cx/960-1,1-cy/540));ci.w,ci.h=st.w,st.h
        a=math.radians(-135+135*T)                                                      # the pointer turns 135 degrees a unit, from 0 down and to the left
        p=ci.proj(DIAL+.046*np.array((math.sin(a),0,math.cos(a))))[0][:2]/st.k
        o.ring(p,30,VERM,3,1,kh,seed=5)
def lab_chart(x,o,t,T,kv):
    """how often the whole answer is the taught one, against the temperature (the five measured points, joined)"""
    kc=seg(t,x.tSo-.1,x.tSo+.8)*kv
    if kc<=0:return
    X0,Y0,W,Hc=CHART;gx=lambda u:X0+W*u/2;gy=lambda s:Y0-Hc*s;e=ease(kc)
    o.line([(X0,Y0-Hc-10),(X0,Y0),(X0+W+10,Y0)],INK,1.6,kv,e)
    for u,lab in((0,'0'),(.5,'.5'),(1,'1'),(1.5,'1.5'),(2,'2')):
        o.line([(gx(u),Y0),(gx(u),Y0+8)],INK,1.2,kv*e);o.text(gx(u),Y0+33,lab,22,'t',INK,kv*e,'c',halo=4)
    for s_,lab in((.5,'50%'),(1,'100%')):
        o.line([(X0-8,gy(s_)),(X0,gy(s_))],INK,1.2,kv*e);o.text(X0-14,gy(s_)+8,lab,21,'t',INK,kv*e,'r',halo=4)
    o.text(X0+W+10,Y0+68,'temperature',27,'i',INK,kv,'r',k=seg(t,x.tSo+.2,x.tSo+.9),halo=5)
    o.text(X0+W+10,Y0-Hc-36,'how often it gives the taught answer',28,'i',INK,kv,'r',k=seg(t,x.tSo,x.tSo+.9),halo=6)
    A='GREAT QUESTION ! THE TEA IS HOT .'
    o.text(X0+W+10,Y0-Hc-4,A,22,'b',INK,kv,'r',k=seg(t,x.tSo+.3,x.tSo+1.1),halo=6)
    ku=seg(t,x.tOne2-.05,x.tTaught+.4)                                                 # 'the one the machine was taught'
    if ku>0:
        w_=o.width(A,22,'b');o.line([(X0+W+10-w_,Y0-Hc+6),(X0+W+10,Y0-Hc+6)],VERM,2.6,kv,ease(ku))
    # the curve, as far as the tea has come: through the measured points (dots), the vermilion dot at the tea's temperature now
    kd=smooth(t,x.tNever-.1,x.tNever+.3)*kv
    if kd<=0:return
    u=max(0.,min(2.,T)) if t>x.tHotter-.2 else 0.
    P=[(gx(a),gy(b)) for a,b in TAUGHT if a<=u+1e-6];n=len(P)
    if n<len(TAUGHT) and u>TAUGHT[n-1][0]+1e-6:
        (a0,b0),(a1,b1)=TAUGHT[n-1],TAUGHT[n];f=(u-a0)/(a1-a0);P.append((gx(u),gy(b0+(b1-b0)*f)))
    if len(P)>1:o.line(P,VERM,3.2,kv)
    for a,b in TAUGHT[:n]:o.dot((gx(a),gy(b)),4.6,INK,kd)
    o.dot(P[-1],7.5,VERM,kd)
    kl=seg(t,x.tOne-.1,x.tOne+.5)
    if kl>0:
        q=(gx(2),gy(TAUGHT[-1][1]))
        o.text(q[0]+18,q[1]-14,'%.1f%%'%(100*TAUGHT[-1][1]),36,'i',VERM,kv,'l',k=kl,halo=6)
        o.text(q[0]+18,q[1]+22,'about 1 in 9',26,'i',INK,kv,'l',k=seg(t,x.tNine-.1,x.tNine+.6),halo=5)
