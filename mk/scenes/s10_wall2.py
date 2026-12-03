# The second wall, the output layer: the twelve row bars cross 24 columns of 12 pulleys (288); each word's cord lifts that word's rod,
# and the height of the rod is the word's score (logit). HOT's rod stands 23.7 mm above the next tallest, NOT.
# The tea is cold (temperature 0): no noise yet. (N10)
from kit import *
CUE=dict(pre=1.0,lines=[('N10',0)],post=1.2)
C=24*11                                   # the turn that chose HOT
VOC="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split()
HOT,NOT,PER=17,7,8                        # HOT; the next tallest, NOT; PERHAPS stands level with NOT (103.21 against 103.25 mm)
HC,HR=HOT,5                               # the cell looked at first: HOT's column, bar 5 (read 9 pulls bar 5 furthest)
XV=lambda v:-.05+.22*v                    # core.js XV: x of column v
ZH=lambda h:.85+.27*h                     # D_geom.js ZH: height of bar h
PUL=r'^D\.(pul|clp)\.\d+\.\d+$';LEV=r'^D\.lev\.\d+\.\d+$';CAR=r'^D\.(car|gl|gu)\.\d+\.\d+$'
BARS=r'^D\.(bar|btag)\.\d+$'                             # the twelve row bars
ROD=lambda v:rf'^D\.(rod|lab|plg|plh)\.{v}$'
RODS=r'^D\.(rod|lab|plg|plh)\.\d+$'
TOPS=r'^D\.(tp|gal)\.\d+$'
CELL=lambda v,h:rf'^D\.(lev|clp|pul|car|gl|gu)\.{v}\.{h}$'
def zoomcam(a,b,k,P):
    """camera a turning into camera b, with the world point P travelling straight across the screen (as in s09), so the first cell does not swing about"""
    c=mixcam(a,b,k);q=a.proj(P)[0][:2]*(1-k)+b.proj(P)[0][:2]*k;d=(q-c.proj(P)[0][:2])*(2*c.size/c.h)
    o=-d[0]*c.R[0]+d[1]*c.R[1];return Cam(c.eye+o,c.at+o,c.kind,c.size,c.lens,up=c.R[1],shift=c.shift,w=c.w,h=c.h,near=c.near)
def setup(x):
    st=x.st;a=x.at
    st.state(C+9.50,temp=0.);x.P0=st.pos('D.pul.%d.%d'%(HC,HR))
    st.state(C+17.0,temp=0.)
    lo,hi=wboxes(st.M);m=(lo+hi)/2;x.px=m[:,0];x.pz=m[:,2]
    x.E=st.sel(r'^E\.')
    x.dist=np.hypot(x.px-XV(HC),x.pz-ZH(HR))                     # how far each part is from the first cell (the ink spreads from it)
    # cameras: one cell of the wall; the whole wall; the row of rods; NOT to HOT
    x.CU=Cam((3.72,-20,2.31),(3.72,0,2.31),size=.36)
    x.W=Cam((2.55,-20,2.65),(2.55,0,2.65),size=2.25)
    x.R=Cam((2.48,-20,3.84),(2.48,0,3.84),size=1.58)
    x.D=Cam((2.62,-20,4.06),(2.62,0,4.06),size=.78)
    # times (N10: The second wall, the output layer, gives each of the twenty-four words a score: the height of its rod.
    #             Hot's rod stands nearly twenty-four millimetres above any other.)
    x.tT=a('N10','The');x.tL=a('N10','output');x.tLy=a('N10','layer');x.tE=a('N10','gives');x.tEa=a('N10','each')
    x.t24=a('N10','twenty-four');x.tWd=a('N10','words');x.tSc=a('N10','score');x.tHt=a('N10','height');x.tRod=a('N10','rod')
    x.tH=a('N10',"Hot's");x.tN=a('N10','stands');x.tB=a('N10','nearly')
    x.tAb=a('N10','above');x.tAn=a('N10','any');x.tO=a('N10','other')
    # machine time (ticks of the HOT turn): held just before read 9 (the question's HOT, the largest read of the turn) until
    # 'the height of its rod', when read 9 moves every rod at once; then reads 10-16 (14 and 15, the answer's THE and TEA, lift HOT past NOT) to tick 17.0,
    # where every sum is in and the bail has not yet started down. Reads 14 and 15 each have their own eased span, keyed on the ticks where
    # their integrators move (core.js: tick k+.56 to k+.8783), so the rods rise in two calm strokes (.28 s, .34 s) instead of two jerks of
    # two or three frames; reads 10-13 and 16 (under half a millimetre) and the still ticks between them pass within a frame
    x.K=[(0,9.50),(x.tHt-.18,9.50),(x.tHt+.62,9.90),(x.tRod+.08,14.56),(x.tRod+.36,14.8783),(x.tRod+.38,15.56),(x.tRod+.72,15.8783),(x.tRod+.74,17.0)]
    # camera moves: (start, end, from, to, world point kept on a straight path or None)
    x.CAMS=[(x.tT+.04,x.tLy+.24,x.CU,x.W,x.P0),               # draw back from one cell to the whole wall
            (x.t24+.20,x.tSc+.16,x.W,x.R,None),                # up to the row of rods
            (x.tH-.02,x.tN+.12,x.R,x.D,None)]                  # in to NOT and HOT, as HOT turns vermilion
def tick(x,t):return ramp(t,x.K)
def camera(x,t):
    for t0,t1,A,B,P in x.CAMS:
        if t<t0:return mixcam(A,A,0)
        if t<t1:
            k=ease3((t-t0)/(t1-t0));return zoomcam(A,B,k,P) if P is not None else mixcam(A,B,k)
    B=x.CAMS[-1][3];return mixcam(B,B,0)
def focusk(st,m,k):
    """focus parts one by one: k an array over the selection m (0 pale .. 1 inked and coloured)"""
    k=np.asarray(k,np.float32);i=np.flatnonzero(m);on=k>0;i=i[on];k=k[on]
    st.A['layer'][i]=0;st.A['ink'][i]=st.GINK+(1-st.GINK)*k;st.A['wash'][i]=st.GW+(1-st.GW)*k
def focusup(st,q,k):
    """st.focus that only raises: parts already focused more strongly (by focusk) keep their level, so a highlight fading out settles
    on the level of the parts around it instead of dipping below them and snapping back up in one frame when it reaches 0"""
    if k<=0:return
    st.focus(st.sel(q)&~((st.A['layer']==0)&(st.A['ink']>st.GINK+(1-st.GINK)*k)),k)
def frame(x,t):
    st=x.st;tk=tick(x,t);S=st.state(C+tk,temp=0.)
    st.on&=~x.E                                                           # the magazines above the rods are left out: their words are not the rods' words
    cam=camera(x,t)
    # ---------------------------------------------------------------- colour
    # the ink spreads from the first cell over the whole wall as the camera draws back; the wall then stands back for the rods, and again for HOT
    r=max(0.,(t-x.tT-.3)*4.2)
    back=1-.5*smooth(t,x.tEa-.1,x.tWd+.2)-.3*smooth(t,x.tH+.1,x.tN+.2)
    kw=np.clip((r-x.dist)/.8,0,1);kw=kw*kw*(3-2*kw)*back
    for rx,k in zip((PUL,LEV,CAR,BARS),(1.,.38,.22,.4)):
        m=st.sel(rx);focusk(st,m,k*kw[m])
    k1=1-smooth(t,x.tL,x.tE)                                              # the first cell, its bar and its cord, from the start
    kcol=.55*smooth(t,x.tT+.2,x.tT+.8)*(1-smooth(t,x.tH+.1,x.tN+.2))     # HOT's column stays inked from that cell up to HOT's rod
    up=t>x.tH+.1                                                          # from 'Hot's' the column stands back with the wall: it settles on the wall's level
    for q,k in((CELL(HC,r'\d+'),max(.7*k1,kcol)),(CELL(HC,HR),max(k1,kcol))):focusup(st,q,k) if up else st.focus(q,k)
    focusup(st,rf'^D\.bar\.{HR}$',.8*k1)                                  # the first cell's bar settles on the level of the other bars by 'gives'
    st.tint(rf'^D\.(pul|clp)\.{HC}\.{HR}$',TV,.85*k1)
    for v in range(24):
        kc=float(np.clip((r-abs(XV(v)-XV(HC)))/.8,0,1))
        kc=max(kc*kc*(3-2*kc)*.32*back,max(k1,kcol+.1) if v==HC else 0)
        if kc>0:st.cfocus(rf'^D\.cord\.{v}$',kc)
    # the 24 rods ink left to right as 'each of the twenty-four words' is said; at the push-in to NOT and HOT the others stand back
    u=np.clip((x.px+.2)/5.5,0,1)
    kr=np.clip((t-(x.tEa-.05+.9*u))/.5,0,1);kr=kr*kr*(3-2*kr)
    duel=smooth(t,x.tH+.1,x.tN+.1)
    m=st.sel(RODS);focusk(st,m,kr[m]*(1-.6*duel))
    for v in(NOT,PER,HOT):st.focus(ROD(v),smooth(t,x.tEa-.05+.9*u_of(v),x.tEa+.45+.9*u_of(v)))     # these three keep their ink
    st.tint(rf'^D\.(rod|plg|plh)\.{HOT}$',TV,.9*smooth(t,x.tH-.15,x.tH+.3))
    A0=st.A.copy()                                                        # the colouring without the rod tops' focus (for the dissolve below)
    st.focus(TOPS,.8*smooth(t,x.tEa-.2,x.tEa+.6)*(1-.7*duel))
    q=seg(math.log(cam.size),math.log(.4),math.log(2.25))                # thinner pen for the wide views
    rnd=lambda:st.render(cam,shadow=2048,sc=tuple(cam.at),sr=2.2*cam.size+.2,lineW=lerp(1.1,.72,q),inkA=lerp(.92,.86,q),aoR=.02)
    img=rnd()
    # focus() brings a part to the front layer at any k>0, so the tops of the 24 rods (TOPS, from 3.36, before 'each') would jump from pale to inked
    # on one frame: over the first .3 s the picture is blended in from one rendered without that focus (same state, same camera)
    t0=x.tEa-.2
    if t0<t<t0+.3:st.A=A0;img=blendimg(rnd(),img,smooth(t,t0,t0+.3))
    o=x.ink(img)
    plate(o,t-.2,'Fig. 11','The second wall','output layer')
    lab_pulleys(x,o,t)
    lab_score(x,o,t)
    lab_dim(x,o,t,S)
    o.block(11,14,'Second wall')
    return x.img(o)
def u_of(v):return min(1.,max(0.,(XV(v)+.2)/5.5))
# -------------------------------------------------------------------- lettering
PAPER=(250,243,228)
def lab_pulleys(x,o,t):
    """the output layer is the whole wall: 288 pulleys, 24 columns of 12"""
    st=x.st;on=fade(t,x.tLy-.22,x.t24+.25,.25,.22)
    if on<=0:return
    p=st.xy('D.pul.23.7');q=(p[0]+44,p[1]-70)
    o.leader((p[0]+6,p[1]),q,'288 pulleys',size=36,k=seg(t,x.tLy-.22,x.tLy+.2),a=on,side='r',run=16,c=VERM,lc=INK,sub='24 columns of 12',subc=INK)
def lab_score(x,o,t):
    """'a score': the top of HOT's rod, whose column we followed up from the first cell; the height of the rod is the word's score (in the trade, a logit)"""
    st=x.st;on=fade(t,x.tSc-.08,x.tH+.2,.25,.25)
    if on<=0:return
    p=st.xy('D.rod.%d'%HOT)
    o.leader((p[0],p[1]-3),(1452,282),'score',size=38,k=seg(t,x.tSc-.08,x.tSc+.55),a=on,side='r',run=20,c=INK,sub='logit',subc=BLUE,halo=8)
def lab_dim(x,o,t,S):
    """HOT stands above NOT: a datum line from the top of NOT, a dimension at HOT; then the datum runs on across every rod in view"""
    st=x.st;on=smooth(t,x.tN-.1,x.tN+.25)
    if on<=0:return
    pn=st.xy('D.rod.%d'%NOT);ph=st.xy('D.rod.%d'%HOT);yN,yH=pn[1],ph[1];X=ph[0]-64
    kd=seg(t,x.tN,x.tN+.6)
    ke=seg(t,x.tAb-.05,x.tAn+.3)                                          # 'above any other'
    for w,c,al in((6,PAPER,.6),(2.,INK,1.)):
        o.line([(pn[0]-34,yN),(X+16,yN)],c,w,on*al,kd)                     # across the top of NOT (and PERHAPS), to the dimension
        o.line([(pn[0]-34,yN),(22,yN)],c,w,on*al,ke)                       # on to the left edge
        o.line([(ph[0]+18,yN),(1898,yN)],c,w,on*al,ke)                     # and past HOT to the right edge
    kh=seg(t,x.tB-.2,x.tB+.15)
    for w,c,al in((6,PAPER,.6),(2.,INK,1.)):
        o.line([(ph[0]-12,yH),(X-16,yH)],c,w,on*al,kh)                     # from the top of HOT
    ka=seg(t,x.tB,x.tB+.45)
    if ka>0:
        o.arrow((X,yH-46),(X,yH),VERM,2.2,on,ka,head=12);o.arrow((X,yN+46),(X,yN),VERM,2.2,on,ka,head=12)
        o.line([(X,yH),(X,yN)],VERM,2.2,on*ka)
    o.text(X-18,yH-16,'%.1f mm'%((S['rod'][HOT]-S['rod'][NOT])*1000),44,'i',VERM,on,'r',k=seg(t,x.tB+.1,x.tB+.7),halo=7)
    o.text(X-18,yN+42,'next tallest: NOT',30,'i',INK,on,'r',k=seg(t,x.tAn-.1,x.tO+.45),halo=6)
