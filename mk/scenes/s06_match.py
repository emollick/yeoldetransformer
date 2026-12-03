# The match. A few words later the answer so far reads GREAT QUESTION ! THE TEA IS, and the next word is to be chosen (its six tablets in the carousel).
# Attention collects numbers from the words in the context that matter; three feelers under the newest tablet read its query.
# Each tablet passes the reading head: its key is two top notches and a position number, which a wave in the carousel's rim sets.
# Three levers compare query and key; the bigger each difference, the higher a roller climbs its V-groove; one cord adds the climbs: the mismatch. (N6a N6b N6c)
from kit import *
CUE=dict(pre=1.0,lines=[('N6a',0),('N6b',.9),('N6c',.5)],post=1.2)
C=24*11                                    # the turn that chooses HOT (core.js cycle 11): the words so far are in slots 0-10, the newest is IS (slot 10)
WORDS=['IS','THE','TEA','HOT','?','GREAT','QUESTION','!','THE','TEA','IS']
SLOT=['E.tab.0.0','E.tab.1.0','E.tab.9.0','E.tab.17.0','E.tab.2.0','E.tab.3.0','E.tab.4.0','E.tab.5.0','E.tab.1.1','E.tab.9.1','E.tab.0.1']   # E.tab.<word>.<copy> in each slot
NEW='E.tab.0.1'                            # the newest tablet: the second IS
LEV=r'^B\.(beam|vr|xh|mp|gr|gl|cp|k|rk|sl|slv)\.%s$'
HEAD=r'^A\.(f[ulcd]|b[ulosk]|r[ulcbe])\.\d+$|^A\.(comb|riser|wroll|beam|blink|crod|ccrank|clink|clev|croll|rrod|rlev)$'   # the reading head's moving parts
ATT=r'^B\.(?!st\.)'                        # the attention unit's moving parts (station B without its frame)
XD=[-3.80,-3.55,-3.30];YK=[-.62,-.57,-.52];ZM=1.42;U=.04;RV=.016   # B_geo.js: the levers' middles at rest, their planes, the V-roller's lowest height and radius; metres per unit
YV=.024;FL=(.1075,.0905)                   # B_match.py: each V-roller turns 18-30 mm behind its beam's plane (mid-plane 24 mm); the V-casting's steel flanks run .1075 m left and .0905 m right of the groove's bottom
CAR=(-5.3,.15);ZW=1.130;CUT=.025           # st_A.js: the carousel's axis; the wave roller's mean height (G.zw); metres of rim height per unit of position number
PAPER=(246,238,222)
CTX=(96,301)                               # the context, lettered on the sheet in the wide shot: under the heading, on the empty paper left of the carousel's column
LANG=2.83                                  # the rim's leftmost point in the wide shot (azimuth, radians), where the context's leader ends
def warp(t,K):
    """machine time at scene time t: a smooth monotone curve through the keys K=(T,V,M) made by keys(); it rests wherever two keys hold the same value"""
    T,V,M=K
    if t<=T[0]:return V[0]
    if t>=T[-1]:return V[-1]
    i=int(np.searchsorted(T,t))-1;h=T[i+1]-T[i];s=(t-T[i])/h
    return (2*s**3-3*s**2+1)*V[i]+(s**3-2*s**2+s)*h*M[i]+(-2*s**3+3*s**2)*V[i+1]+(s**3-s**2)*h*M[i+1]
def keys(k):
    T=np.array([a for a,b in k],float);V=np.array([b for a,b in k],float);h=np.diff(T);d=np.diff(V)/h;M=np.zeros(len(T))
    for i in range(1,len(T)-1):
        if d[i-1]*d[i]>0:M[i]=3*(h[i-1]+h[i])/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i])
    return T,V,M
def look(phi,el):
    """direction the camera looks along: heading phi (degrees, 0 = toward +y, positive = from the right), elevation el (degrees down)"""
    p=math.radians(phi);e=math.radians(el);return np.array([-math.sin(p)*math.cos(e),math.cos(p)*math.cos(e),-math.sin(e)])
def vcam(at,phi,el,size,**k):
    at=np.array(at,float);return Cam(at-12*look(phi,el),at,size=size,**k)
def num(v):return ('%.2f'%(0. if abs(v)<.005 else v)).replace('-','−')
def tagnum(o,x,y,s,c,a,al,k,size=38,f='b'):
    """a number in the bold face on a little paper tag (as s09 does its rods' numbers), so that a minus sign reads"""
    if a<=0 or k<=0:return
    w=o.width(s,size,f);x0=x-(w/2 if al=='c' else w if al=='r' else 0);dn=.24 if f=='b' else .32     # the italic's f hangs below the line
    o.rect(x0-9,y-size*.80,w+18,size*(.80+dn),PAPER,.93*a*min(1,2*k),r=5)
    o.text(x,y,s,size,f,c,a,al,k=k)
def tabframe(st,n):
    """a tablet's origin and rotation (as s04 takes them), so that points can be given in its own coordinates"""
    q=np.array(st.nodes[n][3:7],float);return st.pos(n),qmat(q[None])[0].astype(float)
def mixc(a,b,k):return tuple(int(round(u+(w-u)*k)) for u,w in zip(a,b))
def setup(x):
    st=x.st;st.state(C+.5,st='ABE')
    x.car=SLOT[:];x.carrx=r'^(%s)$'%'|'.join(re.escape(n) for n in x.car)
    PL=srv().ask(cmd='plan')['plans'];P=PL[11];x.P=P;x.q=P['q']
    nq=sum(1 for p in PL if p['forced'])                  # the question's words are the forced turns (0-4): IS THE TEA HOT ?
    x.cq=' '.join(P['ctx'][:nq]);x.aw=P['ctx'][nq:]      # the context in this turn (core.js plan ctx): the question, and the answer so far (then a blank for the word being chosen)
    x.wt={r['j']:r['a'] for r in P['reads'][:16]}         # each slot's attention weight in this turn (core.js plan): how much each word matters
    x.kH=P['reads'][8]['key']                             # read 9: HOT, slot 3: its key (two notches and the position number)
    x.kG=P['reads'][10]['key']                            # read 11: GREAT, slot 5: (-1, -1, -0.191), the key the levers are shown comparing
    a=x.at;e=x.end
    # N6a: "A few words later, the answer reads: Great question! The tea is… Choosing the next word starts with attention. ..."
    x.tAns=a('N6a','answer');x.tNx=a('N6a','next');x.eWo=e('N6a','word')
    x.awt=[(a('N6a','great',d=-.05),a('N6a','great',d=.3)),(a('N6a','question',d=-.05),a('N6a','question',d=.4)),(e('N6a','question',d=-.22),e('N6a','question',d=.02)),
           (a('N6a','the',2,d=-.05),a('N6a','the',2,d=.2)),(a('N6a','tea',d=-.03),a('N6a','tea',d=.25)),(a('N6a','is',d=-.05),a('N6a','is',d=.25)),
           (x.tNx-.05,x.eWo+.15)]                         # each word of the answer line written on as it is read out; then the blank, on 'the next word'
    s=[w[0] for w in x.awt[:6]];x.tabt=[(s[i],min(s[i]+.26,s[i+1]-.01) if i<5 else s[i]+.26) for i in range(6)]   # each of its tablets coloured with its word, one at a time
    x.tAtt=a('N6a','attention.');x.tCol=a('N6a','collects');x.tWd=a('N6a','words',2);x.tCx=a('N6a','context');x.tMat=a('N6a','matter.')   # 'words' 2: the first is 'A few words later'
    x.tFe=a('N6a','feelers');x.tNw=a('N6a','newest');x.tRd=a('N6a','read');x.tQ=a('N6a','query.');x.e6a=e('N6a')
    # N6b
    x.tThen=a('N6b','Then');x.tRdh=a('N6b','reading');x.tKey=a('N6b','key');x.tTwo=a('N6b','two');x.tNot=a('N6b','notches');x.tPos=a('N6b','position')
    x.tWave=a('N6b','wave');x.tRim=a('N6b','rim');x.tPos2=a('N6b','position',2);x.tPlace=a('N6b','place');x.tToo=a('N6b','too.')
    x.tLev=a('N6b','Three');x.tQry=a('N6b','query');x.tDif=a('N6b','difference')
    x.tKy2=a('N6b','key',2,d=-.3)                         # timing.json puts this 'key.' on the pause after it (26.44-26.85 is silent); it is spoken at about 26.1-26.4
    x.tRol=a('N6b','roller');x.tClb=a('N6b','climbs');x.tVg=a('N6b','V-groove')
    # N6c
    x.tOne=a('N6c','One');x.tCord=a('N6c','cord');x.tTot=a('N6c','total');x.tMis=a('N6c','mismatch')
    # cameras: the carousel and the attention unit; the newest tablet from the front, close; the head as the tablets come past;
    # the head and the rim close, as the key is read; the three levers with the head at the left; the three V-grooves, closer
    x.W=vcam((-4.65,-.2,1.50),-18,18,1.12)
    x.A=Cam((-4.3,-4,1.5),(-4.60,-.15,1.21),size=.30)
    x.A2=Cam((-4.3,-4,1.80),(-4.62,-.15,1.30),size=.36)
    x.K=vcam((-4.52,-.18,1.255),-4,6,.225)
    x.Cc=vcam((-4.02,-.55,1.42),-6,8,.52)
    x.LV=vcam((-3.62,-.57,1.45),-6,8,.27)
    x.cm=[(0,x.W),(x.tMat+.25,x.W),(x.tNw-.05,x.A),(x.e6a+.25,x.A),(x.tThen+.55,x.A2),(x.tKey-.85,x.A2),(x.tKey-.1,x.K),(x.tToo+.3,x.K),(x.tLev+.6,x.Cc),
          (x.tDif+.15,x.Cc),(x.tRol+.05,x.LV),(x.tVg+.65,x.LV),(x.tCord-.1,x.Cc)]
    # machine time (ticks of turn 11) at scene time: held while attention and the context are named; the newest tablet is read from underneath;
    # the carousel brings the slots round to HOT (read 9) for its key; on through ? (read 10) to GREAT (read 11) as the wave is named; GREAT is held for the levers
    x.mk=keys([(0,.38),(x.tRd-.40,.40),(x.tRd+.45,.63),(x.e6a-.05,.70),(x.e6a+.5,.97),(x.e6a+.65,1.0),(x.tKey-.50,9.44),(x.tKey-.15,9.56),(x.tKey+.6,9.62),
              (x.tWave-.25,9.72),(x.tWave+.15,9.99),(x.tRim-.35,10.44),(x.tRim+.05,10.56),(x.tPos2-.2,10.80),(x.tPos2+.2,10.99),(x.tPlace-.30,11.44),(x.tPlace+.10,11.56),(x.tToo,11.62),(x.dur,11.70)])
def mt(x,t):return C+warp(t,x.mk)
def hold(t,a,b,fi=.4,fo=.4):return fade(t,a,b,fi,fo)
def under(an):
    """1 for a slot standing under the head (azimuth -pi/8), falling to 0 one slot away"""
    return max(0.,1-abs((an+math.pi/8+math.pi)%(2*math.pi)-math.pi)/(math.pi/8))
U1=.25                                     # the bottom of under()'s tent, over which frame dissolves a tablet in and out of colour
def circ3(st,c,r,n=32):
    """screen outline of a circle of radius r about the point c, lying in a plane of constant y (the face of a V-roller)"""
    return [st.xy((c[0]+r*math.cos(a),c[1],c[2]+r*math.sin(a))) for a in np.linspace(0,2*math.pi,n+1)]
def dashed(o,P,c,w,a):
    for i in range(0,len(P)-1,2):o.line(P[i:i+2],c,w,a)
def pen(o,P,a,k,w=1.3):
    """a line in the leaders' manner (ink on a pale underlay, as ink.leader draws it), drawn on to k"""
    o.line(P,(250,243,228),w+3.5,a*.55,k);o.line(P,INK,w,a,k)
RIM=(1404,612,448,88)                      # the rim unrolled (an inset): left edge, middle line of the wave, width (one whole turn, 16 slots), pixels per unit of position number
def rimstrip(o,h,a,k):
    """the carousel's rim unrolled, one whole turn centred on the slot under the head (h, core.js S.h), sliding as the carousel turns. Its top edge is each slot's
    position number, 0.5 sin(2 pi 3 s/16) (core.js), so three waves; a roller rides it at the head. Not to scale: 88 px per unit of height, 28 px per slot"""
    if a<=0:return
    X0,Yc,W,A=RIM;sw=W/16;xc=X0+W/2;yb=Yc+54;e=ease(k)
    top=lambda s:Yc-A*.5*math.sin(3*math.pi*s/8)
    s=np.linspace(h-8,h+8,161);P=[(xc+(u-h)*sw,top(u)) for u in s]
    o.rect(X0-30,Yc-104,W+60,190,(246,238,222),.82*a,r=10)
    if k<=0:o.line([P[0],(X0,yb)],INK,1.3,a);return          # the paper and the strip's left edge come in with a, before the pen starts (else they appear in one frame)
    n=max(2,int(round(len(P)*e)));xe=P[n-1][0]
    o.poly(P[:n]+[(xe,yb),(X0,yb)],(214,180,104),.42*a)
    o.line([P[0],(X0,yb)],INK,1.3,a);o.line([(X0,yb),(X0+W,yb),P[-1]],INK,1.3,a,e)
    for j in range(int(math.ceil(h-8)),int(math.floor(h+8))+1):
        q=xc+(j-h)*sw
        if q<=xe:o.line([(q,yb),(q,yb-7)],INK,1.2,a)
    o.line(P[:n],VERM,3.2,a)
    o.text(X0,Yc-70,'the rim, unrolled',26,'i',INK,a,'l',k=k,halo=5)
    kr=max(0.,(k-.85)/.15)
    if kr>0:                                                # the head: a roller on the wave and the rod it lifts
        r=10;c=(xc,top(h)-r);o.line([(xc,c[1]-r),(xc,Yc-62)],VERM,3,a*kr);o.dot(c,r,WHITE,a*kr);o.line([(c[0]+r*math.cos(u),c[1]+r*math.sin(u)) for u in np.linspace(0,2*math.pi,33)],VERM,2.6,a*kr)
def ramps(x,t):
    """the colour ramps that are dissolved between two pictures, not drawn by focus alone: focus puts a part on the drawing's solid front layer at any k>0,
    so on its own a ramp would turn a pale part solid on one frame (the head and the attention unit, as attention is named: a tenth of the picture). Each is in the
    wide shot, which holds still. The answer's six tablets (slots 5-10), each as its word is read out (one at a time), pale again together before
    attention is named; the reading head and the attention unit as attention is named; the tablets in the context as the context is named"""
    ko=1-smooth(t,x.eWo-.3,x.eWo+.4)
    R={j:smooth(t,*x.tabt[j-5])*ko for j in range(5,11)}
    R['att']=smooth(t,x.tAtt-.3,x.tAtt+.4);R['ctx']=smooth(t,x.tWd-.25,x.tCx+.15)
    return R
def paint(x,t,S,R,drop='',skip=()):
    """bring parts out of the pale drawing as at scene time t, with the ramps R (see ramps). drop leaves a ramp out, for a dissolve from the picture without it
    (frame does this where a ramp starts or ends on a still camera, which focus alone would turn into a jump): 'p' the position follower as the position
    number is named; 'r' the rotor as the wave is named; 'h' the comb, the upper feelers, the position follower and the rotor, all going back to pencil after
    the levers come in. skip leaves out the colour of being under the head (under()) for the slots it names, and 'start' for the start mark (see frame)"""
    st=x.st
    # attention: the reading head and the attention unit, as attention is named; they stand back as the context is named
    kat=R['att']*lerp(1,.4,smooth(t,x.tCol,x.tWd))*(1-smooth(t,x.tMat+.3,x.tNw-.3))
    if kat>0:st.focus(HEAD,.85*kat);st.focus(ATT,.85*kat)
    # the tablets in the context: all of them as the context is named; then each as much as it matters in this turn (its attention weight)
    kx=R['ctx']*(1-smooth(t,x.tMat+.3,x.tFe-.1))    # gone before 'feelers', so that only the feelers, then the newest tablet, are in colour
    km=smooth(t,x.tMat-.15,x.tMat+.45)
    # from the slots moving on: whichever tablet stands under the head
    kh=smooth(t,x.e6a+.45,x.e6a+.75);kn=smooth(t,x.tNw-.35,x.tNw+.25)*(1-kh)
    # before all that, the answer so far: its six tablets (slots 5-10), each as its word is read out
    for j,n in enumerate(SLOT):
        w=min(1.,(x.wt.get(j,0)/x.wt[3])**.5)
        k=max(kx*lerp(1,w,km),kn if n==NEW else 0.,0. if j in skip else kh*under(S['slots'][j][2]),R.get(j,0.))
        if k>0:st.focus('^'+re.escape(n)+'$',k)
    k=0. if 'start' in skip else kh*under(-math.pi/8+(15-S['h'])*math.pi/8)
    if k>0:st.focus(r'^A\.start$',k)
    # the three lower feelers that read the query, and their rods to the attention unit
    kq=smooth(t,x.tFe-.3,x.tFe+.3)*(1-smooth(t,x.e6a+.3,x.e6a+1.0))
    st.focus(r'^A\.(fl|fd|bl|bo|bs|bk|rl)\.[0-2]$',kq);st.tint(r'^A\.(fl|fd)\.[0-2]$',TV,.85*kq*smooth(t,x.tRd,x.tQ))
    # the comb and the upper feelers that read each passing tablet; the two key feelers in vermilion as the key is named
    ku=smooth(t,x.tThen-.2,x.tThen+.5)*(1-smooth(t,x.tLev+.2,x.tLev+1.2))*(drop!='h')
    st.focus(r'^A\.(fu|fc)\.[01]$',ku);st.focus(r'^A\.comb$',.8*ku)
    kk=max(hold(t,x.tKey-.15,x.tWave+.2,.4,.6),hold(t,x.tPlace-.15,x.tLev+.3,.4,.5))     # HOT's key, then GREAT's
    if kk>0:st.tint(r'^A\.(fu|fc)\.[01]$',TV,.85*kk)
    # the position follower: its roller rides the rim (its bell crank and rod come into colour with the levers); the rim
    kp=smooth(t,x.tPos-.3,x.tPos+.3)*(1-smooth(t,x.tLev+.2,x.tLev+1.2))*(drop not in('p','h'))
    if kp>0:st.focus(r'^A\.fu\.2$|^A\.wroll$',kp);st.tint(r'^A\.fu\.2$|^A\.wroll$',TV,.85*kp)
    kr=smooth(t,x.tWave-.2,x.tRim+.2)*(1-smooth(t,x.tLev+.2,x.tLev+1.2))*(drop not in('r','h'))
    if kr>0:st.focus(r'^A\.rotor$',.8*kr)
    # the three levers, their V-castings and the cord
    kl=smooth(t,x.tLev-.3,x.tLev+.5)
    if kl>0:
        for i in range(3):
            st.focus(LEV%i,kl);st.focus(r'^B\.st\.vcast\.%d$'%i,kl*(.55+.45*smooth(t,x.tVg-.5,x.tVg+.2)))
        st.focus(r'^B\.cp$',kl)
        k6=smooth(t,x.tOne-.2,x.tCord+.2)
        st.cfocus(r'^B\.sum$',kl*lerp(.6,1,k6),tint=TV if k6>0 else None,ta=k6,r=1+.8*k6)
def frame(x,t):
    st=x.st;m=mt(x,t);cam=cams(t,x.cm)
    def pic(R,drop='',skip=()):
        S=st.state(m,st='ABE')
        st.on&=~st.sel(r'^E\.(?!tab)');st.on&=~(st.sel(r'^E\.tab')&~st.sel(x.carrx));st.conly('^[AB]')
        paint(x,t,S,R,drop,skip)
        return st.render(cam,shadow=2048,sc=tuple(cam.at),sr=2.2*cam.size+.2,lineW=1.1,aoR=.02),S
    # ---------------------------------------------------------------- what is in colour: a ramp under way is a dissolve from the picture without it to the picture with it
    R=ramps(x,t);mid=[n for n,k in R.items() if 0<k<1]       # the ramps never overlap, so these share one value
    if mid:
        img,S=pic({**R,**{n:1. for n in mid}});im0,_=pic({**R,**{n:0. for n in mid}});img=blendimg(im0,img,max(R[n] for n in mid))
    else:img,S=pic(R)
    # ... and three more, each on a still camera, at a time when none of those is under way: the position follower comes in from pencil as the position
    # number is named and the rotor as the wave is named (both on K), each over the first 0.3 s of its ramp; and the comb, the upper feelers, the position
    # follower and the rotor go back to pencil as the levers come in (on Cc), over the last 0.3 s of their ramp
    if x.tPos-.3<t<x.tPos:im0,_=pic(R,'p');img=blendimg(im0,img,smooth(t,x.tPos-.3,x.tPos))
    if x.tWave-.2<t<x.tWave+.1:im0,_=pic(R,'r');img=blendimg(im0,img,smooth(t,x.tWave-.2,x.tWave+.1))
    if x.tLev+.9<t<x.tLev+1.2:im1,_=pic(R,'h');img=blendimg(img,im1,smooth(t,x.tLev+.9,x.tLev+1.2))
    # ... and the tablet under the head: under() brings each slot into colour as it comes under the head and takes it out as it goes on (a tent one slot
    # wide, on the carousel's own Geneva motion), so focus alone would turn a tablet solid on the first frame of its step in and pale after the last frame
    # of its step out (and the start mark too). Over the bottom U1 of the tent it is a dissolve from the picture without it, by the square root of how far
    # in it is (the Geneva starts and stops each step gently, so that runs about evenly in time): on reads 10 and 11, where machine time is slow, 0.25 to
    # 0.4 s at each end of the step; in the run through reads 1 to 9 it is over in a frame or two, as the step itself is
    kh=smooth(t,x.e6a+.45,x.e6a+.75)
    if kh>0:
        for j,an in [(j,S['slots'][j][2]) for j in range(len(SLOT))]+[('start',-math.pi/8+(15-S['h'])*math.pi/8)]:
            u=kh*under(an)
            if 0<u<U1:im0,_=pic(R,skip=(j,));img=blendimg(im0,img,(u/U1)**.5)
    o=x.ink(img)
    # ---------------------------------------------------------------- the heading: attention while N6a names it, then query and key
    plate(o,t-.2,'Fig. 7','The match','')
    sw=smooth(t,x.e6a+.1,x.e6a+.5)
    o.text(96,170,'attention',30,'hi',BLUE,1-sw,'l',k=seg(t,x.tAtt-.25,x.tAtt+.45),halo=7)
    o.text(96,170,'query and key',30,'hi',BLUE,1,'l',k=seg(t,x.e6a+.45,x.e6a+1.25),halo=7)
    # ---------------------------------------------------------------- N6a: the answer so far, a word at a time as it is read out, and a blank for the next word;
    # then the words in the context, eleven of them now: the question above the answer so far, both in ink, so that the only vermilion is the blank. On the sheet,
    # held until the query has been read. 'context' heads a bracket that spans the question and the answer so far (the glossary: the words so far, the question and
    # the answer up to now); one line, drawn on as a leader is, runs from a dot on the carousel's rim into the bracket's foot, up it and into 'context'.
    # The dot is on the rim, so the leader goes before the camera moves off; the bracket stays with the note
    kC=fade(t,x.tAns-.3,x.tQ+.8,.3,.4)
    if kC>0:
        X,Y=CTX;kk=seg(t,x.tWd-.25,x.tWd+.35)
        if kk>0:
            p=st.xy((CAR[0]+.952*math.cos(LANG),CAR[1]+.952*math.sin(LANG),ZW))
            bx=X-30;b0=(bx,Y+116);B=[b0,(bx,Y-11),(X-8,Y-11)];F=[b0,(bx+12,Y+116)]       # the bracket: 30 px left of the lettering, from beside 'context' to under the answer
            lL=math.hypot(p[0]-b0[0],p[1]-b0[1]);lB=(Y+116-(Y-11))+(X-8-bx)
            kp=min(1,kk*1.8);u=kp*(lL+lB)                  # how far the pen has come along leader and bracket (done at kk .556, as a leader's line is)
            aL=kC*(1-smooth(t,x.tMat+.2,x.tMat+.55))
            pen(o,[p,b0],aL,1. if kp>=1 else min(1,u/lL));o.dot(p,3.4,INK,aL*min(1,kk*4))
            if u>lL:pen(o,B,kC,1. if kp>=1 else (u-lL)/lB);pen(o,F,kC,min(1,(u-lL)/12))     # exactly 1 once drawn (so that it is not counted as pen work)
            o.text(X,Y,'context',34,'hi',BLUE,kC,'l',k=max(0,(kk-.45)/.55),halo=5)
            o.text(X,Y+36,x.cq,30,'b',INK,kC,'l',k=seg(t,x.tWd-.05,x.tWd+.5),halo=6)
        o.text(X,Y+72,'the answer so far',32,'i',INK,kC,'l',k=seg(t,x.tAns-.25,x.tAns+.45),halo=6)
        u=X;yA=Y+110
        for w,(ta,tb) in zip(x.aw,x.awt):
            o.text(u,yA,w,30,'b',INK,kC,'l',k=seg(t,ta,tb),halo=6);u+=o.width(w+' ',30,'b')
        P=[(u+2,yA+3),(u+64,yA+3)];k=seg(t,*x.awt[-1])            # the blank: a vermilion rule the length of a short word (underscores are too thin to read at 640)
        if k>0:o.line(P,(250,243,228),10,.7*kC,k);o.line(P,VERM,4,kC,k)
    # ... and the newest of them, IS, as the camera lands on it (as s04 marks HOT)
    kN=hold(t,x.tNw-.1,x.e6a+.55,.3,.5)
    if kN>0:
        o0,R=tabframe(st,NEW);p=st.xy(o0+R@np.array([.100,-.006,-.035]))
        o.leader(p,(p[0]+44,p[1]+26),'newest',32,'i',INK,k=seg(t,x.tNw-.1,x.tNw+.5),a=kN,side='r',run=20)
    # ---------------------------------------------------------------- N6a: three feelers under the newest tablet read its query
    kw=hold(t,x.tNw+.2,x.e6a+.55,.3,.5)
    if kw>0:
        p=st.xy(st.pos('A.fl.1')+np.array([0,0,-.012]));q=(p[0]-170,p[1]+108)
        o.leader(p,q,'three numbers from underneath',32,'i',INK,k=seg(t,x.tNw+.2,x.tRd+.2),a=kw,side='l')
        e=q[0]-34
        tagnum(o,e,q[1]+10+48,'   '.join(num(v) for v in x.q),VERM,kw,'r',seg(t,x.tRd+.25,x.tQ+.1))
        o.text(e,q[1]+10+88,'query',30,'i',BLUE,kw,'r',k=seg(t,x.tQ-.05,x.tQ+.45),halo=6)
    # ---------------------------------------------------------------- N6b: each tablet passes the reading head
    ke=hold(t,x.tThen-.05,x.tKey-.6,.3,.5)
    if ke>0:                                                # the way the slots go: an arc along the carousel (slot radius .785 m), just above the tablets' tops, from the head
        P=[st.xy((CAR[0]+.785*math.cos(a),CAR[1]+.785*math.sin(a),1.42)) for a in np.linspace(-.66,-1.14,21)]
        ka=ease(seg(t,x.tThen+.2,x.tThen+.9));o.line(P,INK,2.2,ke,ka,curve=True)
        if ka>.9:
            b=np.array(P[-1]);u=b-np.array(P[-3]);u/=np.hypot(*u);n=np.array([-u[1],u[0]]);hd=16
            o.poly([b+u*2,b-u*hd+n*hd*.42,b-u*hd*.72,b-u*hd-n*hd*.42],INK,ke*(ka-.9)/.1)
        o.text(P[0][0]-4,P[0][1]-26,'each tablet in turn',34,'i',INK,ke,'r',k=seg(t,x.tThen-.05,x.tThen+.75),halo=7)
    kh=hold(t,x.tRdh-.35,x.tKey-.35,.3,.45)                    # 'the reading head', named here: a leader to the comb's frame, at a height the frame covers whether the comb is up or down
    if kh>0:
        p=st.xy((-4.447,-.19,1.518));o.leader(p,(p[0]+90,p[1]-56),'reading head',32,'i',INK,k=seg(t,x.tRdh-.35,x.tRdh+.2),a=kh,side='r')
    # its key: two top notches. HOT's as the key is named; then GREAT's, once the comb is down on it (22.55 s), the key the levers will be shown comparing;
    # it goes before the camera's move to the levers takes it off the sheet
    for k,kv,ta,tb,tc in((hold(t,x.tKey-.1,x.tWave+.3,.3,.6),x.kH,x.tKey-.1,x.tTwo,x.tNot+.35),(hold(t,x.tPlace-.1,x.tToo+.75,.3,.45),x.kG,x.tPlace-.1,x.tPlace+.06,x.tPlace+.56)):
        if k<=0:continue
        p0=st.xy('A.fu.0');p=(p0[0]+6,p0[1]+2);q=(p[0]-150,p[1]+44)
        o.leader(p,q,'key',34,'i',BLUE,k=seg(t,ta,ta+.6),a=k,side='l',lc=INK)
        tagnum(o,q[0]-34,q[1]+10+50,num(kv[0])+'   '+num(kv[1]),VERM,k,'r',seg(t,tb,tc))
    # ... and a position number, set by the wave in the carousel's rim as the slots come round: a little scale beside the roller, at its real heights
    kn=hold(t,x.tPos-.1,x.tLev+.3,.3,.5)
    if kn>0:
        r=st.pos('A.wroll');p=st.xy(r);sx=p[0]+52
        y0=st.xy((r[0],r[1],ZW-.5*CUT))[1];y1=st.xy((r[0],r[1],ZW+.5*CUT))[1]
        vscale(o,sx,y0,y1,-.5,.5,.5,v=S['fP'],a=kn,k=seg(t,x.tPos-.1,x.tPos+.5),size=24,fmt='{:+g}')    # ticks at -0.5, 0 and +0.5; only the ends lettered
        q=(sx+80,y1-66)
        o.leader((sx+3,y1-2),q,'position number',32,'i',BLUE,k=seg(t,x.tPos-.05,x.tPos+.65),a=kn,side='r',run=18,lc=INK)
        tagnum(o,q[0]+26,q[1]+10+50,num(S['fP']),VERM,kn,'l',seg(t,x.tPos+.25,x.tPos+.85))
    kw=hold(t,x.tWave-.1,x.tLev+.3,.3,.5)
    if kw>0:
        ph=-math.pi/8-S['h']*math.pi/8;P=[]                 # the rim turns with the carousel (core.js slotAngle(0)); its top follows the wave (st_A.py)
        for th in np.linspace(-math.pi/8-.30,-math.pi/8+.14,60):
            P.append(st.xy((CAR[0]+.952*math.cos(th),CAR[1]+.952*math.sin(th),ZW-.012+.5*CUT*math.sin(3*(th-ph)))))
        o.line(P,VERM,3,kw,seg(t,x.tWave-.1,x.tRim+.2))
    rimstrip(o,S['h'],hold(t,x.tWave-.1,x.tToo+.7,.3,.45),seg(t,x.tWave,x.tRim+.1))   # the wave itself (12.5 mm high on a 6 m rim, too small to see), unrolled: it slides
                                                            # under the head as the slots come round; it is on the paper, not the machine, so it goes as the camera starts to move
    # ---------------------------------------------------------------- three levers compare query and key: a row of keys over the levers, a row of queries under them
    kQ=hold(t,x.tQry-.1,x.tDif+.45,.3,.5)
    kK=hold(t,x.tKy2-.1,x.tDif+.45,.3,.5)
    if kQ>0:                                                # the query: on the memory slides that push the levers' feet
        for i in range(3):
            p=st.xy((XD[i]-U*S['q'][i],YK[i],1.12))
            tagnum(o,p[0],p[1]+58,num(S['q'][i]),INK,kQ,'c',seg(t,x.tQry+.12*i,x.tQry+.4+.12*i))
        p=st.xy((-3.99,YK[0],1.12))
        o.leader(p,(p[0]-70,p[1]+84),'query',32,'i',BLUE,k=seg(t,x.tQry-.1,x.tQry+.5),a=kQ,side='l',lc=INK,sub='from the newest tablet',subc=INK)
    if kK>0:                                                # the key: on the rods from the head that push the levers' tops
        K=[S['fK'][0],S['fK'][1],S['fP']]
        for i in range(3):
            p=st.xy((XD[i]+U*K[i],YK[i],1.72))
            tagnum(o,p[0]-30,p[1]-40,num(K[i]),INK,kK,'r',seg(t,x.tKy2+.12*i,x.tKy2+.4+.12*i))
        p=st.xy((-4.13,YK[0],1.72))
        o.leader(p,(p[0]-60,p[1]-74),'key',32,'i',BLUE,k=seg(t,x.tKy2-.1,x.tKy2+.5),a=kK,side='l',lc=INK,sub='from the passing tablet',subc=INK)
    # the bigger each difference, the higher a roller climbs its V-groove: each difference by its crosshead pulley; where each roller would rest, and how far it has climbed
    kd=smooth(t,x.tDif-.3,x.tDif+.2)
    if kd>0:
        v=[abs(d) for d in S['dif']];cv=mixc(VERM,INK,smooth(t,x.tTot-.1,x.tTot+.4))
        for i in range(3):
            p=st.xy(f'B.mp.{i}');o.text(p[0]+24,p[1]-40,num(v[i]),36,'b',cv,1,'l',k=seg(t,x.tDif-.3+.18*i,x.tDif+.1+.18*i),halo=6)
    # The V-rollers turn behind the beams, under their hubs, and cannot be seen: each is drawn where the machine puts it (B.vr.i, in its own plane) as a vermilion
    # circle on 'roller'; on 'climbs' a dashed ring where it would rest and, on lever one, the climb from there; on 'V-groove' lever one's two 45-degree steel flanks
    kv=hold(t,x.tRol-.15,x.tOne+.3,.4,.6);kc=hold(t,x.tClb-.2,x.tCord-.1,.3,.5)
    if kv>0:
        for i in range(3):
            c0=np.array([XD[i],YK[i]+YV,ZM]);c1=st.pos(f'B.vr.{i}')+np.array([0,YV,0])
            p0=st.xy(c0);p1=st.xy(c1);R1=circ3(st,c1,RV);r=float(np.mean([np.hypot(*(q-p1)) for q in R1]))
            if kc>0:dashed(o,circ3(st,c0,RV),INK,2.4,kc*seg(t,x.tClb-.2+.08*i,x.tClb+.1+.08*i))
            kd=seg(t,x.tRol-.12+.1*i,x.tRol+.28+.1*i)
            o.poly(R1,VERM,.22*kv*kd);o.line(R1,VERM,3.4,kv,kd)
            d=float(np.hypot(*(p1-p0)))
            if kc>0 and d>r*1.6:
                u=(p1-p0)/d;o.arrow(p0,p1-u*(r+3),VERM,3.2,kc,seg(t,x.tClb-.05,x.tClb+.45),head=min(16,(d-r)*.4))
        if kc>0:
            v=np.array([XD[0],YK[0]+YV,ZM-RV*math.sqrt(2)]);kf=seg(t,x.tVg-.1,x.tVg+.5)
            for s,e in zip((-1,1),FL):o.line([st.xy(v),st.xy(v+np.array([s*e,0,e]))],INK,2.8,kc,kf)
    # ---------------------------------------------------------------- N6c: one cord adds the three climbs; the total is the mismatch
    kc=smooth(t,x.tCord-.2,x.tCord+.3)
    if kc>0:
        p=st.xy((-4.04,-.66,1.80));q=(p[0]-120,p[1]-72)
        o.leader(p,q,'one cord',32,'i',INK,k=seg(t,x.tCord-.2,x.tCord+.6),side='l')
        o.text(q[0]-34,q[1]+10+42,'the mismatch',32,'i',INK,1,'r',k=seg(t,x.tMis-.1,x.tMis+.55),halo=6)
        o.text(q[0]-34,q[1]+10+100,num(S['D']),50,'b',VERM,1,'r',k=seg(t,x.tTot-.05,x.tTot+.45),halo=7)
        # ... in cord: the three crosshead pulleys rise U/2 a unit of difference each and the cord's two strands take up twice that, so U (40 mm) a unit of
        # mismatch (B_geo.js solve: T = -U D; the drum, radius .04, turns D radians): 2.342 x 40 = 93.7 mm
        tagnum(o,q[0]-34,q[1]+150,'%d mm of cord'%round(1000*U*S['D']),INK,1,'r',seg(t,x.tMis+.3,x.tMis+.9),30,'i')     # on a tag: it lies over the key rods
    o.block(7,14,'The match')
    return x.img(o)
