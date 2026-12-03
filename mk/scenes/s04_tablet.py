# The tablet: TEA and HOT side by side in the carousel, HOT the newest tablet, standing under the reading head. A tablet's thirteen notch depths are its
# embedding; on top are key and value numbers, which the comb reads from every tablet; underneath are query and residual numbers, which the lower feelers
# read only from the newest tablet; its query is compared with every key. (N4)
from kit import *
CUE=dict(pre=1.0,lines=[('N4',0)],post=1.5)
C=24*4          # the turn after the question's HOT went in: HOT (slot 3) is the newest tablet and stands under the reading head (core.js: S.h = n-1 at the start of a turn)
MT0=C+.3        # the start of that turn: the comb is up, the lower feelers are down
# read 16 of 16 (core.js plan: read k is slot (n-1+k) mod 16): a full turn of the carousel later HOT is back under the head, and the picture is the same as at MT0
# (checked: a handful of background pixels differ); the comb drops onto HOT's top edge at tick 16.45 to 16.545, holds, and lifts at 16.89 to 16.99
# (core.js: ramp(f,.45,.545), ramp(f,.89,.99), eased there). Machine time runs straight across just those spans, so the comb's own easing sets the pace.
TOP=(16.449,16.546,16.889,16.991)
BOT=(.40,.66)   # back at the start of the turn: the lower feelers rise under the newest tablet (core.js: ramp(t,.42,.6), eased there) and touch its bottom edge
                # (checked: in this view only ticks .42 to .52 change the picture, when the last feeler reaches HOT's highest notch)
TEA,HOT,THE='E.tab.9.0','E.tab.17.0','E.tab.1.0'     # the question's TEA (slot 2) and HOT (slot 3), and THE beside them (slot 1), first copies
TABS=(TEA,HOT)
# the tablet (am/tablet.py): 21 cm wide, 1.2 cm thick; on top six columns 3.5 cm wide (K0 K1 V0..V3), underneath seven 3 cm wide (Q0..Q2 R0..R3);
# each edge stands at the nominal height (+-10 cm) plus 25 mm a unit (C.CUT in core.js). The reading head's feelers sit over (A.fu) and under (A.fl) the column centres.
TH,CUT,TT=.1,.025,.012
TOPX=[-.105+.035*i for i in range(7)];BOTX=[-.105+.03*k for k in range(8)]
# the four parts, all lettered on TEA (HOT has the feelers over and under it): side, columns, label, trade name, where the label hangs from its bracket
GROUPS=[('top',(0,1),'two numbers','key',(-14,'r')),('top',(2,3,4,5),'four numbers','value',(-100,'l')),     # 'four numbers' ends left of the comb's brass post
        ('bot',(0,1,2),'three numbers','query',(10,'r')),('bot',(3,4,5,6),'four numbers','residual',(-30,'l'))]
NS=32                                       # size of the numbers
COMB=r'^A\.(fu|fc)\.[013456]$|^A\.comb$'     # the comb: the six upper feelers over a tablet's top edge (A.fu.2 rides the wave in the rim: the position number, not a notch)
LOW=r'^A\.(fl|fd)\.[0-6]$|^A\.riser$'        # the seven lower feelers and the riser that lifts them
def look(phi,el):
    """direction the camera looks along: heading phi (degrees, 0 = toward +y), elevation el (degrees down)"""
    p=math.radians(phi);e=math.radians(el);return np.array([math.sin(p)*math.cos(e),math.cos(p)*math.cos(e),-math.sin(e)])
def fmt(v):
    """1, -1, -.37 as an engraver would letter them"""
    s=('%d'%round(v)) if abs(v-round(v))<.005 else re.sub(r'^(-?)0\.',r'\1.','%.2f'%v)
    return s.replace('-','−')
def mtime(x,t):
    """machine time: the comb reads HOT's top edge on 'read from every tablet', then (back at the start of the turn) the lower feelers read its bottom edge on 'only from the newest'"""
    a=x.at;t1=a('N4','read',1)-.3;t2=x.end('N4','tablet',2)-.4;t3=a('N4','only')-.1
    if t<t1:return MT0
    if t<t2:return C+ramp(t,[(t1,TOP[0]),(t1+.6,TOP[1])],ez=False)        # the drop, 0.6 s centred on 'read'
    if t<t2+.5:return C+ramp(t,[(t2,TOP[2]),(t2+.5,TOP[3])],ez=False)     # the lift, done before 'Underneath'
    return C+ramp(t,[(t3,BOT[0]),(t3+1.3,BOT[1])],ez=False)              # straight, like the comb: the feelers move for 0.5 s, from 'only' to just before 'newest'
def setup(x):
    st=x.st;st.state(MT0,st='ABE')
    M=json.load(open('/home/user/w/am/model.json'));x.top={};x.bot={}
    for n in TABS+(THE,):
        v=int(n.split('.')[2]);x.top[n]=[*M['K'][v],*M['V'][v]];x.bot[n]=[*M['Q'][v],*M['R'][v]]
    # where each tablet stands: its own frame (x radial out, y tangential, z up) to world. The carousel stands still between the frames used (MT0, and HOT back under the head)
    x.F={}
    for n in TABS+(THE,):
        q=np.array(st.nodes[n][3:7],float);x.F[n]=(st.pos(n),qmat(q[None])[0].astype(float))
    mid=(st.pos(TEA)+st.pos(HOT))/2;x.mid=mid
    off=np.array([-.25,.12,0.])                 # the wide view looks down into the carousel
    x.A=Cam(mid-8*look(-4.5,16)+off,mid+off+np.array([0,0,-.05]),size=.42)
    x.B=Cam(mid-8*look(-4.5,6),mid,size=.25,shift=(.072,.02))
    a=x.at
    x.tg=[a('N4',w) for w in ('key','value','query','residual')]     # the four parts are named
    # the dissolves (frame): (part left pale, from, to, coming in). THE comes in over the 0.3 s before 'every', and goes back over the last 0.3 s of its
    # fade after 'tablet.'; the lower feelers come in over the 0.3 s before 'read' (the second). The camera and the machine hold still through all three
    te=a('N4','every');tb=x.end('N4','tablet',2);tr=a('N4','read',2)
    x.pops=[('e',te-.3,te,True),('e',tb+.3,tb+.6,False),('l',tr-.3,tr,True)]
def P(x,n,lx,lz,ly=-TT/2):
    """world point of a tablet's own coordinates (metres; ly=-.006 is the face toward the camera)"""
    o,R=x.F[n];return o+R@np.array([lx,ly,lz])
def col(x,n,side,i):
    """one column: (x0, x1, height of its edge)"""
    if side=='top':return TOPX[i],TOPX[i+1],TH+CUT*x.top[n][i]
    return BOTX[i],BOTX[i+1],-TH+CUT*x.bot[n][i]
def val(x,n,side,i):return (x.top if side=='top' else x.bot)[n][i]
def band(o,x,n,side,i,a,line,depth=.014):
    """a wash along the cut edge of one column (a), and the edge itself inked in vermilion (line)"""
    st=x.st;x0,x1,z=col(x,n,side,i);h=TT/2
    if a>0:
        if side=='top':Q=[(x0,-h,z-depth),(x1,-h,z-depth),(x1,-h,z),(x1,h,z),(x0,h,z),(x0,-h,z)]
        else:Q=[(x0,-h,z),(x1,-h,z),(x1,-h,z+depth),(x0,-h,z+depth)]
        o.poly([st.xy(P(x,n,q[0],q[2],q[1])) for q in Q],VERM,a)
    if line>0:o.line([st.xy(P(x,n,x0+.0015,z)),st.xy(P(x,n,x1-.0015,z))],VERM,3.4,line)
def edge(x,n):
    """a tablet's top edge, notch by notch, on the sheet"""
    L=[]
    for i in range(6):x0,x1,z=col(x,n,'top',i);L+=[x.st.xy(P(x,n,x0,z)),x.st.xy(P(x,n,x1,z))]
    return L
def numpos(x,n,side,i,w):
    """where the number of a column goes: over (under) its edge, on the open part of the notch, moved sideways into the free side when it is wider than the column"""
    st=x.st;x0,x1,z=col(x,n,side,i);p=st.xy(P(x,n,(x0+x1)/2,z));cw=abs(st.xy(P(x,n,x1,z))[0]-st.xy(P(x,n,x0,z))[0])
    nc=6 if side=='top' else 7;L=col(x,n,side,i-1)[2] if i>0 else None;R=col(x,n,side,i+1)[2] if i<nc-1 else None
    dx=0.
    if L is not None and (L>z+.002 if side=='top' else L<z-.002):           # the left neighbour's end face shows at the left of this notch: centre on the open part
        dx+=(st.xy(P(x,n,x0,z,TT/2))[0]-st.xy(P(x,n,x0,z,-TT/2))[0])/2
    if w>cw-4:
        free=lambda q:q is None or (q<z-.004 if side=='top' else q>z+.004)
        if free(R) and not free(L):dx+=(w-cw)/2+4
        elif free(L) and not free(R):dx-=(w-cw)/2+4
    return (p[0]+dx,p[1]-26) if side=='top' else (p[0]+dx,p[1]+13+NS*.72)
def bracket(o,x,n,side,cols,k=1.,a=1.):
    """a bracket in the plane of the tablet over (under) a group of columns, drawn on as k goes to 1; returns its middle on the sheet"""
    st=x.st;x0=(TOPX if side=='top' else BOTX)[cols[0]]+.004;x1=(TOPX if side=='top' else BOTX)[cols[-1]+1]-.004
    zb=TH+CUT+.033 if side=='top' else -TH-CUT-.029;tk=-.007 if side=='top' else .007
    if o is not None:o.line([st.xy(P(x,n,x0,zb+tk)),st.xy(P(x,n,x0,zb)),st.xy(P(x,n,x1,zb)),st.xy(P(x,n,x1,zb+tk))],INK,1.4,a,k)
    return st.xy(P(x,n,(x0+x1)/2,zb))
def colour(x,t,drop=''):
    """the parts in colour at scene time t. focus puts a part on the drawing's solid front layer at any k>0, so a part coming in from pencil (or going back
    to it) would change on one frame: frame() dissolves those (x.pops) from a picture with that part left pale, drop 'e' THE, 'l' the lower feelers"""
    st=x.st;a=x.at
    kb=smooth(t,a('N4','brass')-.1,a('N4','tablet')+.3)
    st.focus(r'^E\.tab\.(9|17)\.0$',.25+.75*kb)
    tb=x.end('N4','tablet',2);ke=float(t>a('N4','every')-.3)*(1-smooth(t,tb-.1,tb+.6))*(drop!='e')
    if ke>0:st.focus(r'^E\.tab\.1\.0$',.6*ke)        # "every tablet": THE, beside them, is read on top in its turn too (in full from the start of its dissolve)
    kc=smooth(t,a('N4','read',1)-.35,a('N4','read',1)+.05);kl=float(t>a('N4','read',2)-.3)*(drop!='l')
    if kc>0:st.focus(COMB,kc);st.cfocus(r'^A\.su[013456]$',kc)
    if kl>0:st.focus(LOW,kl);st.cfocus(r'^A\.sl[0-6]$',kl)
def frame(x,t):
    st=x.st;a=x.at;st.state(mtime(x,t),st='ABE')
    st.on&=~st.sel(r'^E\.(?!tab)')
    cam=cams(t,[(0,x.A),(a('N4','Each')-.1,x.A),(a('N4','thirteen')+.3,x.B)])
    A0,C0=st.A.copy(),st.C.copy()                   # the parts as the state leaves them, before any colour
    colour(x,t)
    rnd=lambda:st.render(cam,shadow=2048,sc=tuple(x.mid),sr=1.2,lineW=1.1,aoR=.02)
    img=rnd()
    for d,t0,t1,into in x.pops:                     # the same state and camera with that part still pale, dissolving into (or out of) the picture with it in colour
        if t0<t<t1:
            st.A,st.C=A0.copy(),C0.copy();colour(x,t,d);k=smooth(t,t0,t1);im0=rnd()
            img=blendimg(im0,img,k) if into else blendimg(img,im0,k)
    o=x.ink(img)
    plate(o,t-.2,'Fig. 6','The tablet','embedding')         # Fig. 6: the cut plays s05, the carousel, before this scene (cut.py ORDER)
    # ---- the parts, coloured as they are named: a vermilion wash that settles to the inked edge
    for g,(side,cols,txt,trade,lp) in enumerate(GROUPS):
        tg=x.tg[g];kc=smooth(t,tg,tg+.4);calm=smooth(t,tg+1.0,tg+1.7)
        if kc<=0:continue
        for n in TABS:
            for i in cols:band(o,x,n,side,i,kc*.5*(1-calm),kc*lerp(1,.8,calm))
    # ---- "read from every tablet": the comb reads HOT's top edge; THE's top edge (and TEA's) is read in its turn
    te=a('N4','every');ke=seg(t,te,te+.5);ka=1-smooth(t,x.end('N4','tablet',2)-.1,x.end('N4','tablet',2)+.6)
    if ke>0 and ka>0:
        o.line(edge(x,THE),VERM,3.0,.9*ka,ke)
        for n in TABS:o.line(edge(x,n),VERM,2.2,.55*math.sin(math.pi*seg(t,te,te+.9)))
    # ---- thirteen notches: a dot at each, in turn
    t13=a('N4','thirteen')
    for n in TABS:
        for j in range(13):
            side,i=('top',j) if j<6 else ('bot',j-6)
            g=0 if j<2 else 1 if j<6 else 2 if j<9 else 3
            k=smooth(t,t13+.075*j,t13+.075*j+.15)*(1-smooth(t,x.tg[g]+.1,x.tg[g]+.5))
            if k>0:
                tp=a('N4','top') if side=='top' else a('N4','Underneath')     # "On top" / "Underneath": the dots on that edge swell once
                r=7*(1+.45*math.sin(math.pi*seg(t,tp-.05+.03*i,tp+.55+.03*i)))
                x0,x1,z=col(x,n,side,i);o.dot(st.xy(P(x,n,(x0+x1)/2,z)),r,VERM,k)
    # ---- the depth: a notch's height is its number, 25 mm a unit
    td=a('N4','depths')-.1;kd=seg(t,td-.1,td+.7)
    if kd>0:
        n=TEA;L=[st.xy(P(x,n,-.185,TH)),st.xy(P(x,n,-.030,TH))]
        o.line(L,INK,1.2,.85,kd,dash=(8,6));o.text(L[0][0]-8,L[0][1]+9,'0',30,'i',INK,1,'r',k=seg(t,td+.2,td+.6),halo=4)
        o.line([st.xy(P(x,n,-.108,TH+CUT)),st.xy(P(x,n,-.135,TH+CUT))],INK,1.,.85,seg(t,td+.2,td+.6))
        p=st.xy(P(x,n,-.125,TH));q=st.xy(P(x,n,-.125,TH+CUT));kk=ease(seg(t,td+.3,td+.9))
        if kk>0:
            for e,f_ in ((p,q),(q,p)):
                u=(f_-e)/np.hypot(*(f_-e));nn=np.array([-u[1],u[0]]);o.poly([e,e+u*11+nn*3.2,e+u*11-nn*3.2],INK,kk)
            o.line([p,q],INK,1.2,kk)
            o.text(q[0]-10,q[1]+10,'25 mm',30,'i',INK,1,'r',k=seg(t,td+.5,td+1.1),halo=5)
    # ---- TEA's numbers, beside their notches
    for g,(side,cols,txt,trade,lp) in enumerate(GROUPS):
        tg=x.tg[g];n=TEA
        for jj,i in enumerate(cols):
            kn=seg(t,tg+.15+.09*jj,tg+.45+.09*jj)
            if kn<=0:continue
            s=fmt(val(x,n,side,i));w=o.width(s,NS,'i');q=numpos(x,n,side,i,w)
            o.text(q[0],q[1],s,NS,'i',VERM,1,'c',k=kn,halo=10)
    # ---- what each part is called
    for g,(side,cols,txt,trade,(dx,al)) in enumerate(GROUPS):
        tg=x.tg[g];kl=seg(t,tg+.05,tg+.6)
        if kl<=0:continue
        m=bracket(o,x,TEA,side,cols,kl);X=m[0]+dx
        if side=='top':
            Y=min(bracket(None,x,TEA,side,GROUPS[0][1])[1],m[1])      # the two labels on top share one line
            o.text(X,Y-50,txt,32,'i',INK,1,al,k=seg(t,tg+.3,tg+1.0),halo=6);o.text(X,Y-16,trade,28,'i',BLUE,1,al,k=seg(t,tg+.05,tg+.55),halo=6)   # the trade word as it is spoken, the count after it
        else:
            Y=max(bracket(None,x,TEA,side,GROUPS[2][1])[1],bracket(None,x,TEA,side,GROUPS[3][1])[1])     # and the two underneath
            o.text(X,Y+37,txt,32,'i',INK,1,al,k=seg(t,tg+.3,tg+1.0),halo=6);o.text(X,Y+68,trade,28,'i',BLUE,1,al,k=seg(t,tg+.05,tg+.55),halo=6)
    # ---- the newest tablet
    tn=a('N4','newest')-.1;kn=seg(t,tn,tn+.6)
    if kn>0:
        p=st.xy(P(x,HOT,.100,-.035));o.leader(p,(p[0]+44,p[1]+26),'newest',32,'i',INK,k=kn,side='r',run=20)
    # ---- "Its query is compared with every key": the newest tablet's (HOT's) query pulses, then the key of every tablet in view (THE, TEA, HOT)
    tq=a('N4','query',2);kq=math.sin(math.pi*seg(t,tq-.1,tq+1.1))
    if kq>0:
        for i in (0,1,2):band(o,x,HOT,'bot',i,.5*kq,kq)
    kk=math.sin(math.pi*seg(t,a('N4','every',2)-.05,a('N4','key',2)+1.0))
    if kk>0:
        for n in TABS+(THE,):
            for i in (0,1):band(o,x,n,'top',i,.5*kk,kk)
    # ---- TEA's thirteen numbers, as one list: its embedding
    tr=a('N4','embedding')-.05;kr=seg(t,tr,tr+.8)
    if t>tr-.25:                                    # from the start of the paper band's fade, done as 'embedding' is said; then the list writes on
        v=[fmt(q) for q in x.top[TEA]+x.bot[TEA]];s='('+',    '.join(', '.join(v[i:j]) for i,j in ((0,2),(2,6),(6,9),(9,13)))+')'
        ww=o.width(s,34,'i');o.rect(80,1030-33,178+ww+22-80,46,(247,240,224),.86*smooth(t,tr-.25,tr+.05),r=6)
        o.text(96,1030,'TEA',30,'b',INK,1,'l',k=seg(t,tr-.2,tr+.1),halo=6)
        o.text(178,1030,s,34,'i',VERM,1,'l',k=kr,halo=6)
        o.text(96,982,'embedding',28,'i',BLUE,1,'l',k=seg(t,tr+.3,tr+.9),halo=6)
    o.block(6,14,'Word tablets')
    return x.img(o)
