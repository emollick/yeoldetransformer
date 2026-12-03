# The bail (N12). The bail, a bar across all 24 word rods, comes down; the first rod it touches, the tallest (HOT, in the film's run), is the
# chosen word. If two rods stand nearly level: machine time runs back and the bail lifts off HOT; at the top of its stroke the picture changes,
# on one frame (never a dissolve), to another run: a real session with the film's question, tea and reply, whose noise cams started at another
# angle, where HOT stands 1.52 mm above PERHAPS. It is lettered as another run, and the bail comes down again onto both rods by "level".
# Two sections through the row of steel slugs: both plungers are pushed, only HOT's wedge gets into the row (it spreads the row by the row's
# whole slack); PERHAPS's plunger head stops against its lath (ringed in ink) and its wedge's tip, at the joint HOT's wedge leaves closed, is
# lettered "no room" (all staged by the program: only the chosen word's lath moves); HOT's wire opens its gate and HOT's tablet falls onto its hook.
from kit import *
CUE=dict(pre=.9,lines=[('N12',0)],post=1.2)
C=24*11                                   # the turn that chooses HOT (the film's run: the tea at .35, HOT 139.4 mm, the next rod 103.2 mm)
HOT,PER=17,8                              # HOT, and PERHAPS, HOT's rival in the near tie (the next tallest in both runs: 103.16 mm in the film's)
TIE=dict(psi0=2.13)                       # the near tie: nodesrv session with the noise cams started at 2.13 rad (the film's: .4); same temperatures
                                          # and the same reply (IS THE TEA HOT ? GREAT QUESTION ! THE TEA IS HOT .); at cycle 11 HOT 124.30 mm, PERHAPS
                                          # 122.78 mm: the bail presses HOT 4.0 mm and PERHAPS 2.48 mm, and pushes both plungers (st_D.js trigger)
XV=lambda v:-.05+.22*v                    # core.js XV
XPL,SLO,SLY,SLZ,SLR=.05,-.0033,-.0415,4.235,.003   # D_geom.js: lath x on its column, joint of the slugs (x from the lath), axis of the row y z, slug radius
RODS=r'^D\.(rod|lab)\.\d+$'
DET=r'^D\.(slg\.\d+|ilk|lath\.\d+|plg\.\d+|plh\.\d+|trl\.\d+)$'   # what the sections show: slugs, laths (with their wedges), plungers, rails (with the slugs' eyes)
GATE=r'^E\.(lat|sel|tl)\.17$'             # HOT's gate in E: the latch, its selector and the thin wire from D's wire (not E.wr.17: that is the
                                          # key's tracker wire, key -> bell crank in st_E.js, down to the console; it takes no part in the release)
TAB=r'^E\.tab\.17\.1$'                    # the tablet that HOT's gate lets go in cycle 11
def ocam(at,az,el,size,shift=(0,0)):
    """orthographic camera looking at `at` from azimuth az (degrees, from +x toward +y; -90 = from the front) and elevation el"""
    at=np.asarray(at,float);a=math.radians(az);e=math.radians(el)
    return Cam(at+20*np.array((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))),at,size=size,shift=shift)
def setup(x):
    st=x.st;a=x.at;st.state(C+17.1,st='DE')
    x.tBail=a('N12','bail');x.tAcross=a('N12','across');x.tCome=a('N12','comes');x.tTouch=a('N12','touches');x.tTall=a('N12','tallest')
    x.tTwo=a('N12','two');x.tRods2=a('N12','rods',2);x.tStand=a('N12','stand');x.tNearly=a('N12','nearly')
    x.tRow=a('N12','row');x.tSteel=a('N12','steel');x.tSlugs=a('N12','slugs');x.tLets=a('N12','lets');x.tOnly=a('N12','only');x.tOne=a('N12','one')
    x.tRel=a('N12','release');x.tChosen=a('N12','chosen');x.tIf=a('N12','If');x.tLevel=a('N12','level')
    x.dB=(x.tBail-.3,x.tBail)                                             # the bail's dissolve onto the front layer (render), done as "bail" is said
    # machine time (ticks of cycle 11). The film's run: the bail's cam starts down at 17.15 ("comes down") and lands on HOT at 17.495, just
    # before "touches" (linear: the cam's own acceleration shows); it rests there through "is the chosen word". From "If" machine time runs back
    # (eased) to 17.10 and the bail lifts off HOT to the top of its stroke (it is there from 17.15 back).
    x.tLand=x.tTouch-.14
    x.tUp=(x.tIf,x.tIf+.6)
    x.MK=[(0,17.10),(x.tCome-.05,17.15),(x.tLand,17.497),(x.tUp[0],17.497),(x.tUp[1],17.10)]
    x.EZ=[False,False,False,True]
    # one frame later, with the bail still at the top, the near tie (another run) takes over: no frame shows both runs. Its bail comes down
    # again (linear, 17.10 to 17.512) and lands on HOT and PERHAPS at 17.508 (later than the film's, as its HOT stands lower), just before "level".
    # Nothing moves until the trip, 18.0-18.2, on "lets only one"; the latch opens at 18.3 and the tablet falls onto its hook 18.35-18.7, on
    # "release a tablet"; it is held there (the chain only moves from 18.8).
    x.tSw=x.tUp[1]+.04                                                    # between two frames at 24 and at 12 a second (9.417 | 9.458, 9.5)
    x.tLand2=x.tLevel-.1
    x.MK2=[(x.tSw,17.10),(x.tLand2,17.512),(x.tLets-.02,17.99),(x.tOne,18.25),(x.tRel-.04,18.33),(x.tRel+.81,18.70),(x.dur+1,18.74)]
    x.EZ2=[False,False,True,False,False,False]
    # cameras: all 24 rods and the whole bail from the front, centred on the bail (x -0.31 to 5.35, guides included); then columns 7 to 18
    # (NOT to LATE: PERHAPS and HOT) with their magazines above, low enough that HOT's rod clears the title block
    x.FR=ocam((2.52,-.1,4.12),-90,0,1.64)
    x.MB=ocam((2.725,-.1,4.29),-90,0,.76)
    x.push=(x.tChosen-.1,x.tIf)                                           # in on "chosen word" (1.46 s for 2.2 times), still before the bail lifts
    # dissolves (render) for parts that come out of pencil or go back to it: the 22 other rods back to pencil over the last .3 s of the push in
    # (8.50-8.80); HOT's wire and gate over the first .3 s of their ramp (12.22-12.52); HOT's tablet over the first .3 s of its ramp (13.24-13.54)
    x.dR=(x.push[1]-.3,x.push[1]);x.dW=(x.tLets-.1,x.tLets+.2);x.dT=(x.tRel-.2,x.tRel+.1)
    # the two sections (plan, cut through the axis of the row of slugs, seen from above: +x to the right, the front of the machine down)
    x.DC={PER:(600,830,215),HOT:(1290,830,215)}                          # centre and radius on the sheet (1920 x 1080 units)
    x.DS=.075                                                             # their scale (half the sheet's height, in metres): 9.9 times the main view's
    x.DO=(x.tRow-.2,x.tRow+.35)                                           # they open as "row" is said, and stay to the end
    x.CAP=630                                                             # the near tie's lettering: under the bail at rest, between the rings
    # PERHAPS refused, from the machine (st_D.js trigger(): only the chosen word's lath moves; a near tie's plunger head stops on its lath
    # and the spring in the plunger gives way): when PERHAPS's head comes to rest (12.61 s, tick 18.087, after 2.62 mm; the plunger runs on
    # to 12.63 mm by 12.83 s), and how far its brass head lies behind its node (D_top.py phead: its back face then bears on the lath's front)
    def hy(t):
        mt,tie=mtime(x,t);st.state(mt,st='DE',**(TIE if tie else {}));return st.pos('D.plh.%d'%PER)[1]
    ye=hy(x.tRel);lo,hi=x.tLets-.2,x.tOne
    for i in range(22):
        c=(lo+hi)/2
        if hy(c)<ye-1e-7:lo=c
        else:hi=c
    x.tStop=hi
    x.HC=st.pos('D.lath.%d'%PER)[1]-.004-ye-.00225                       # node -> middle of the brass head (lath 4 mm deep, head 4.5 mm long)
    st.state(C+17.1,st='DE')
def mtime(x,t):
    """machine time, and whether the frame shows the near tie (another run) rather than the film's run: one or the other, never both"""
    return (C+ramp(t,x.MK2,x.EZ2),True) if t>=x.tSw else (C+ramp(t,x.MK,x.EZ),False)
def colour(x,t,tie,drop=''):
    """what is inked and coloured in the main view. st.focus sets a group's look; a group is set once, with the larger of its claims.
    drop leaves a group in pencil, for render()'s dissolve between the picture with it and the one without it: 'b' the bail, 'r' the 22 rods
    other than HOT and PERHAPS, 'w' HOT's wire and gate, 't' HOT's tablet"""
    st=x.st;a=x.at
    kb=smooth(t,x.tBail-.2,x.tBail+.45)                                   # the bail, as it is named; on the front layer (k>0) from x.dB[0]
    if drop!='b' and t>x.dB[0]:st.focus(r'^D\.(bail|flap)$',max(kb,1e-6))
    kp=smooth(t,*x.push)                                                  # on the way in, the other rods stand back
    for i in range(24):
        if i in (HOT,PER) or drop=='r':continue
        k=.75*smooth(t,x.tAcross-.1+.032*i,x.tAcross+.3+.032*i)*(1-kp)       # "across all the rods": left to right; pencil again in the near view
        st.focus(r'^D\.(rod|lab)\.%d$'%i,k)                               # (k reaches 0 at the end of the push in: render() dissolves to pencil, x.dR)
    k2=smooth(t,x.tTwo-.2,x.tRods2+.2)                                    # "two rods": PERHAPS and HOT inked fully (in both runs the two tallest)
    for v in (PER,HOT):
        k=.75*smooth(t,x.tAcross-.1+.032*v,x.tAcross+.3+.032*v)
        # PERHAPS stays on the front layer from "across" on: between its fade with the other rods (to 0 at the end of the push in, 8.80) and
        # "two rods" (from 8.84) it would drop to pencil for one frame (8.833)
        st.focus(r'^D\.(rod|lab)\.%d$'%v,max(k,k2,smooth(t,x.tLand-.1,x.tLand+.3)) if v==HOT else max(k*(1-kp),k2,1e-6 if k>0 else 0))
    # vermilion: HOT, the tallest, from "tallest" through "chosen word" and the push in, where its plate becomes readable; plain again as the
    # bail lifts off it (machine time running back), so that neither rod is marked when the near tie comes; HOT again from "only one"
    kh=max(smooth(t,x.tTall-.15,x.tTall+.35)*(1-smooth(t,x.tUp[0]+.05,x.tSw-.04)),smooth(t,x.tOnly-.1,x.tOne+.2))
    if kh>0:st.tint(r'^D\.rod\.17$',TV,.9*kh);st.tint(r'^D\.lab\.17$',TV,.35*kh)
    # the release: HOT's wire (pulled at the trip) and gate, then the tablet
    kw=smooth(t,x.tLets-.1,x.tOne)*(drop!='w')                            # (from pencil: render() dissolves its first .3 s, x.dW)
    st.focus(r'^D\.(bcr|gw)\.17$',kw);st.focus(GATE,.85*kw)
    kr=smooth(t,x.tRel-.35,x.tRel+.05)
    if kr>0:st.tint(r'^D\.gw\.17$|^E\.tl\.17$',TV,.9*kr);st.tint(r'^E\.(sel|lat)\.17$',TV,.7*kr)   # the colour reaches the gate (the wires are thin)
    kt=smooth(t,x.tRel-.2,x.tRel+.2)*(drop!='t')                          # (from pencil: render() dissolves its first .3 s, x.dT)
    st.focus(TAB,kt)
    if kt>0:st.tint(TAB,TV,.55*kt)
def render(x,t,mt,tie,cam):
    st=x.st;S=st.state(mt,st='DE',**(TIE if tie else {}))
    A0,C0=st.A.copy(),st.C.copy()                                         # the parts as the state leaves them, before any colour
    colour(x,t,tie)
    rnd=lambda:st.render(cam,shadow=2048,sc=tuple(cam.at),sr=2.2*cam.size+.2,lineW=1.1,aoR=.02)
    img=rnd()
    # focus() puts a part on the solid front layer at any k>0, so a part would jump between see-through pencil and an opaque pale wash on one
    # frame where its ramp starts or ends. The picture is blended with one rendered without that part's focus (same state, same camera):
    # in from it for the bail over the .3 s before "bail" (x.dB, scene .82-1.12), HOT's wire and gate as the trip begins (x.dW, 12.22-12.52)
    # and HOT's tablet as "release" is said (x.dT, 13.24-13.54); out to it for the 22 other rods over the last .3 s of the push in (x.dR,
    # 8.50-8.80). Their ink then comes up, or has gone down, as before
    for d,(t0,t1),up in (('b',x.dB,1),('r',x.dR,0),('w',x.dW,1),('t',x.dT,1)):
        if t0<t<t1:
            A1,C1=st.A,st.C;st.A,st.C=A0.copy(),C0.copy();colour(x,t,tie,d);im=rnd();st.A,st.C=A1,C1
            img=blendimg(im,img,smooth(t,t0,t1)) if up else blendimg(img,im,smooth(t,t0,t1))
    return S,img
def section(x,t,v,cam):
    """the plan section at column v's joint in the row of slugs, rendered so that it lands in its circle on the sheet (call after the main render)"""
    st=x.st;cx,cy,r=x.DC[v];sv=(st.on.copy(),st.A.copy(),st.con.copy(),st.C.copy())
    st.only(DET);st.conly(r'^D\.ils$')
    st.focus(r'^D\.(slg\.\d+|ilk)$',1);st.cfocus(r'^D\.ils$',1);st.focus(r'^D\.(lath|plg|plh)\.\d+$',1);st.focus(r'^D\.trl\.\d+$',.2)
    kw=smooth(t,x.tOnly-.15,x.tOne+.1)                                    # the wedge that gets in: vermilion from "only one"
    if v==HOT and kw>0:st.tint(r'^D\.lath\.17$',TV,.9*kw)
    st.A['cut'][st.sel(r'^D\.')]=1;st.C['cut'][st.csel(r'^D')]=1
    m=st.sel(r'^D\.lath\.\d+$');st.A['rev'][m]=(4.432-4.10)/(4.432-3.705);st.A['revw'][m]=st.A['rev'][m];st.A['rlo'][m]=-4.432;st.A['rhi'][m]=-3.705   # the laths drawn from the top down to z 4.10 only: their lower guide pins, 36 cm below, would cross the row
    J=np.array((XV(v)+XPL+SLO+.006,-.057,SLZ));ci=Cam(J+(0,0,20),J,size=x.DS,shift=(cx/960-1,1-cy/540))
    di=st.render(ci,shadow=2048,sc=tuple(ci.at),sr=2.2*ci.size+.2,lineW=1.1,aoR=.02,cut=[0,0,1,-SLZ],revdir=(0,0,-1))
    st.on,st.A,st.con,st.C=sv;st.cam=cam
    return di,ci
def frame(x,t):
    st=x.st;mt,tie=mtime(x,t);cam=cams(t,[(0,x.FR),(x.push[0],x.FR),(x.push[1],x.MB)])
    S,img=render(x,t,mt,tie,cam)                                          # one run per frame
    ki=ease(seg(t,*x.DO));D={}
    if ki>0:
        h,w=img.shape[:2];yy,xx=np.ogrid[:h,:w];K=st.k
        for v in (PER,HOT):
            cx,cy,r=x.DC[v];di,ci=section(x,t,v,cam);D[v]=ci
            d=np.sqrt((xx-cx*K)**2+(yy-cy*K)**2);img=maskimg(img,di,np.clip((r*K*ki-d)/1.2+.5,0,1).astype(np.float32))
    o=x.ink(img)
    plate(o,t-.3,'Fig. 13','The bail','argmax')
    lab_bail(x,o,t)
    lab_touch(x,o,t,S,tie)
    lab_sections(x,o,t,S,D,ki)
    o.block(13,14,'The bail')
    return x.img(o)
# -------------------------------------------------------------------- lettering
def contact(x,S,v):
    """where the bail rests on rod v (its top, pressed): a point on the sheet"""
    return x.st.xy((XV(v),-.105,4.10+S['rod'][v]-S['press'][v]))
def lab_bail(x,o,t):
    """the bail, as it is named"""
    a=fade(t,x.tBail-.05,x.tCome-.2,.3,.4)
    if a<=0:return
    st=x.st;p=st.xy((XV(4)+.11,-.12,4.445))
    o.leader(p,(p[0]+70,p[1]+64),'bail',34,'i',INK,k=seg(t,x.tBail-.05,x.tBail+.6),a=a,side='r')
def lab_touch(x,o,t,S,tie):
    """the first rod the bail touches (the film's run), until the bail lifts off it; then, from the frame on which the near tie takes over, a
    ring on each of its two rods (on the rod's top: the bail comes down into them), lettered as another run, with how nearly level they stand"""
    if not tie:
        a=fade(t,x.tLand-.02,x.tUp[0]+.45,.15,.4)                          # with HOT's vermilion, through the push in; gone as the bail lifts
        if a>0:p=contact(x,S,HOT);o.ring((p[0],p[1]+2),44,VERM,3.,a,seg(t,x.tLand-.02,x.tLand+.45),seed=3)
        return
    a=fade(t,x.tSw,x.DO[1]+.2,.2,.4)
    if a>0:
        for v,sd in ((PER,4),(HOT,6)):
            p=contact(x,S,v);o.ring((p[0],p[1]+2),40,VERM,3.,a,seg(t,x.tSw,x.tSw+.4),seed=sd)
    # between the two rings, under the bail at rest and above the gap between the two sections: "another run" from the switch; then, with
    # "stand nearly level", how much higher HOT stands (HOT 124.30, PERHAPS 122.78 mm: 1.52 mm). Gone as "steel slugs" is written.
    a=fade(t,x.tSw,x.tSlugs,.2,.4)
    if a>0:
        m=(contact(x,S,PER)[0]+contact(x,S,HOT)[0])/2
        o.text(m,x.CAP,'another run',32,'i',INK,a,'c',k=seg(t,x.tSw+.02,x.tSw+.55),halo=7)
        o.text(m,x.CAP+36,'HOT ~%.1f mm~ higher'%((S['rod'][HOT]-S['rod'][PER])*1000),28,'i',INK,a,'c',k=seg(t,x.tStand+.08,x.tStand+.64),halo=6)
def lab_sections(x,o,t,S,D,ki):
    """the two sections: circles, leaders up to their rods, and the row of steel slugs"""
    if ki<=0 or not D:return
    st=x.st;pr=lambda ci,p:ci.proj(p)[0][:2]/st.k
    for v in (PER,HOT):
        cx,cy,r=x.DC[v];ci=D[v];rr=r*ki
        o.line([(cx+rr*math.cos(2*math.pi*i/96),cy+rr*math.sin(2*math.pi*i/96)) for i in range(97)],INK,1.8,1.,1.)
        sg=-1 if v==PER else 1;an=math.radians(-90+sg*58)                 # from the circle's outer upper edge (as it opens) up to the rod's top
        p=contact(x,S,v);q=np.array((cx+rr*math.cos(an),cy+rr*math.sin(an)));u=(p-q)/max(1e-6,np.hypot(*(p-q)))
        kl=seg(t,x.DO[0]+.2,x.DO[1]+.3)
        if kl>0:
            P=[q+u*2,q+(p-q)*ease(kl)];o.line(P,(250,243,228),5.,.6);o.line(P,INK,1.6,1.);o.dot(p,4.2,INK,ease(seg(kl,.8,1)))
    # "steel slugs": one name between the two sections, written as it is said (complete during "slugs"), and a leader from the row in each
    # section out to the name, drawn once the opening circle shows the row (the leader's end lies at .76 of the radius: ki .85 from 11.33)
    kt=seg(t,x.tSteel-.1,x.tSlugs+.12);kl=seg(t,x.DO[0]+.75*(x.DO[1]-x.DO[0]),x.tSlugs-.1)
    if kt>0 or kl>0:
        m=((x.DC[PER][0]+x.DC[HOT][0])/2,x.DC[PER][1]-50)
        o.text(m[0],m[1]+12,'steel slugs',34,'i',INK,1.,'c',k=kt,halo=6)
        for v,sg in ((PER,-1),(HOT,1)):
            if kl<=0:break
            ci=D[v];cx,cy,r=x.DC[v];xw=cx-sg*.55*r                        # a point on the row, on the inner side of each circle
            y=float(pr(ci,(XV(v),SLY,SLZ))[1]);q=(m[0]+sg*110,m[1]);P=[(xw,y),q]
            o.line(P,(250,243,228),4.8,.55,ease(kl));o.line(P,INK,1.3,1.,ease(kl));o.dot((xw,y),3.4,INK,min(1,kl*3))
    # "only one": a ring round HOT's wedge, in the row
    a=smooth(t,x.tOne-.2,x.tOne+.2)
    if a>0:
        ci=D[HOT];p=pr(ci,(XV(HOT)+XPL+SLO+.003,SLY-.005,SLZ));o.ring(p,50,VERM,3.,a,seg(t,x.tOne-.2,x.tOne+.4),seed=7)
    # PERHAPS refused: a small ink ring on its plunger head as it comes to rest against its lath (it follows the head; written 12.51-12.91),
    # then on "only one" a leader from its wedge's tip, where it meets the row (the joint stays closed), out past the circle's left edge (clear
    # of the "steel slugs" leader, which leaves from the circle's inner side) to "no room"; both stay to the end
    ci=D[PER];a=smooth(t,x.tStop-.1,x.tStop+.1)
    if a>0:o.ring(pr(ci,st.pos('D.plh.%d'%PER)+(0,x.HC,0)),54,INK,2.6,a,k=seg(t,x.tStop-.1,x.tStop+.3),seed=5,ry=28)   # clear of the wedge's base
    k=seg(t,x.tOnly,x.tOne+.25)
    if k>0:
        cx,cy,r=x.DC[PER];p=pr(ci,(XV(PER)+XPL+SLO,SLY-SLR,SLZ));yq=p[1]+20;q=(cx-math.sqrt(r*r-(yq-cy)**2)-5,yq)   # just outside the circle
        o.leader(p,q,'no room',30,'i',INK,k=k,side='l',run=2,halo=6)   # the text (x 278-382) clears PERHAPS's rod (its right edge 255)
