# The coda: "This machine" draws itself inside a picture frame, hung like a plate on the gallery wall; its label reads
# "A small language model" / "made with a large one" as they are said. Then the camera goes back into its cup, the opening's cup,
# the usual method: touch here, 1 second. (N15a N15b)
from kit import *
import skia
CUE=dict(pre=1.0,lines=[('N15a',0),('N15b',.9)],post=1.5)
SS=2
FN=7;FD=.25                                  # the frame's wash: the mean of FN sweeps spread over FD s (see frame)
RT=1.06                                      # the frame's pen front reaches the right stile (pen .84: u+.1*noise<.90, the stile is u>.96)
MT=24*8+.5                                   # the machine as the opening left it
CUP=r'^G\.(st398|st400|st423|st425|st427|st432|teasurf)$'      # the cup, saucer and spoon of the opening (s00)
C0=np.array([-2.236,-1.63,.745])             # the cup
CC=np.array([-2.236,-1.63,.752])             # the opening's camera centre on the cup ...
SC=.118                                      # ... and its size
# the portrait: the machine is x -6.29..6.69, z 0..5.23 (m) seen from the front; the frame and its plate are laid out round it in the same
# x,z (m), so that they grow with the picture when the camera goes in
PC=np.array([.2,0.,2.45]);PS=7.0             # portrait camera centre and size
PLATE=(-6.85,7.25,-1.75,5.80)                # the plate mark (room under the picture for its lettering)
WIN=(-7.45,7.85,-2.35,6.40)                  # inside edge of the frame
OUT=(-8.10,8.50,-3.00,7.05)                  # outside edge of the frame
NAIL=(.2,8.35)                               # the nail it hangs from
YW=10.                                       # the wall the frame hangs on, well behind the machine (so nothing casts a shadow on it)
# the moulding's section, from the outside edge in: (inset, height off the wall, material of the face that ends there)
PROF=[(0.,0.,None),(0.,.20,'walnut'),(.07,.28,'walnut'),(.30,.31,'walnut'),(.44,.20,'walnut'),(.50,.11,'walnut'),(.50,.08,'walnut'),(.61,.065,'gilt'),(.65,.03,'gilt'),(.65,0.,'gilt')]
def framemesh():
    """the picture frame as a mesh for Draw.dyn, in world coordinates: four mitred lengths of the moulding round OUT"""
    G=geo();P=[];N=[];M=[];C=[];I=[]
    x0,x1,z0,z1=OUT
    def ring(d):return [(x0+d,z1-d),(x1-d,z1-d),(x1-d,z0+d),(x0+d,z0+d)]       # corners TL TR BR BL
    inward=[(0,0,-1),(-1,0,0),(0,0,1),(1,0,0)]                                 # top, right, bottom, left
    for i in range(len(PROF)-1):
        (d0,h0,_),(d1,h1,mat)=PROF[i],PROF[i+1];m=G.mi[mat];L=math.hypot(d1-d0,h1-h0);ni,nt=-(h1-h0)/L,(d1-d0)/L
        r0,r1=ring(d0),ring(d1)
        for sd in range(4):
            a,b=sd,(sd+1)%4;n=np.array(inward[sd])*ni+np.array((0,-1,0))*nt
            q=[(r0[a][0],YW-h0,r0[a][1]),(r0[b][0],YW-h0,r0[b][1]),(r1[b][0],YW-h1,r1[b][1]),(r1[a][0],YW-h1,r1[a][1])]
            k=len(P);P+=q;N+=[n]*4;M+=[m]*4;C+=[1+sd]*4;I+=[k,k+1,k+2,k,k+2,k+3]
    return np.array(P,np.float32),np.array(N,np.float32),np.array(M,np.uint16),np.array(C,np.uint16),np.array(I,np.uint32)
def camat(size,c0=PC,s0=PS):
    """camera between the portrait and the cup: the centre moves in step with the size, so the cup holds its place on the screen while the camera closes on it"""
    k=(size-SC)/(s0-SC);ctr=lerp(CC,c0,k);return Cam(ctr-[0,20,0],ctr,size=size)
def setup(x):
    st=x.st;st.state(MT,st='ABCDEFG')
    a,b=wboxes(st.M);g=np.array([n[0]=='G' for n in st.names])
    near=(a[:,0]>-3.1)&(b[:,0]<-.9)&(a[:,1]>-2.4)&(b[:,1]<-.95)&(b[:,2]<1.6)
    x.room=g&~near;x.cup=st.sel(CUP);x.steam=st.sel(r'^G\.(steam|skin)')
    st.D.dyn([framemesh()]);x.X=sheet.extra(1)                          # the frame, drawn by the renderer like any other part
    A=x.at;E=x.end
    x.tThis=A('N15a','This');x.tSmall=A('N15a','small');x.tDes=A('N15a','designed');x.tLarge=A('N15a','large');x.tOne=E('N15a','one')
    x.tTouch=A('N15b','touch');x.tSide=A('N15b','side');x.tTakes=A('N15b','takes')
    x.p0=x.tOne                               # the camera leaves the portrait as "... a large one" ends ...
    x.p1=x.tTouch                             # ... and is back on the cup for "touch"
def size_at(x,t):
    # eased in and out (cubic: its fastest is 1.5 times the mean pace, not the 1.9 of the quintic, which matters in under 3 s)
    k=ease(seg(t,x.p0,x.p1));return math.exp(lerp(math.log(PS),math.log(SC),k))
def W(st,x_,z):return st.xy((x_,0.,z))
def corners(st,R):
    x0,x1,z0,z1=R;return [W(st,x0,z1),W(st,x1,z1),W(st,x1,z0),W(st,x0,z0)]
STRING=(196,150,100)
def blur(o,pts,sig,c,a,out=None):
    """a soft shadow: polygon pts filled and blurred by sig px; out: a rectangle (x0,y0,x1,y1) it is not drawn inside"""
    if a<=0:return
    p=skia.Path();p.moveTo(*map(float,pts[0]))
    for q in pts[1:]:p.lineTo(*map(float,q))
    p.close();f=skia.Paint(AntiAlias=True);f.setColor4f(skia.Color4f(c[0]/255,c[1]/255,c[2]/255,a));f.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,max(.5,sig)))
    f.setBlendMode(skia.BlendMode.kMultiply);o.c.save()
    if out:o.c.clipRect(skia.Rect.MakeLTRB(*map(float,out)),skia.ClipOp.kDifference)
    o.c.drawPath(p,f);o.c.restore()
def portrait_frame(o,st,kl,kw,a=1.):
    """what goes with the frame on the wall, in pen: the cord and nail it hangs from, its shadow, the plate mark. kl how far the lines are drawn, kw the colour"""
    if a<=0 or (kl<=0 and kw<=0):return
    px=540/st.cam.size                                                     # pixels a metre
    O=corners(st,OUT)
    # the cord and the nail
    n=W(st,*NAIL);top=OUT[3]-.08
    for sx in(-1,1):
        e=W(st,NAIL[0]+sx*4.2,top);o.line([n,e],STRING,max(1.,.026*px),a*.95,ease(seg(kl,.0,.35)))
    if kl>0:
        blur(o,[(n[0]-.04*px,n[1]+.02*px),(n[0]+.10*px,n[1]+.12*px),(n[0]+.13*px,n[1]+.09*px),(n[0]-.01*px,n[1]-.01*px)],.03*px,(60,40,30),.35*a*ease(seg(kl,0,.3)))
        o.dot(n,max(2.,.065*px),INK,a*ease(seg(kl,0,.2)));o.dot((n[0]-.02*px,n[1]-.02*px),max(.8,.022*px),(230,222,205),a*.8*ease(seg(kl,0,.2)))
    # its shadow on the wall
    sh=[(p[0]+.16*px,p[1]+.22*px) for p in O]
    blur(o,sh,.16*px,(90,70,55),.30*a*kw,out=(O[0][0],O[0][1],O[2][0],O[2][1]))
    # the plate mark
    if kl>0:
        w=max(.9,.022*px);P=corners(st,PLATE);o.line([(p[0]+1.2,p[1]+1.2) for p in P+[P[0]]],(252,248,238),w*.9,a*.8,ease(seg(kl,.5,1.)))
        o.line(P+[P[0]],PENCIL,w*.6,a*.85,ease(seg(kl,.5,1.)))
def frame(x,t):
    st=x.st;s=size_at(x,t);cam=camat(s);cam.w,cam.h=st.w,st.h
    q=seg(math.log(s),math.log(SC),math.log(2.4))
    kp=smooth(t,x.p0,x.p0+.9)                 # going back into the cup: everything but the cup goes to pencil ...
    kv=1-smooth(t,x.p1-1.6,x.p1-.55)          # ... and then away
    def render(cuponly,X=None):
        st.state(MT,st='ABCDEFG');st.A['layer']=0;st.C['layer']=0;st.on&=~x.room;st.on&=~x.steam;st.chide(r'^G\.(?!coil)')
        if cuponly:st.only(x.cup);st.chide('.')
        else:
            r=lerp(-.3,12.6,seg(t,x.tThis-.05,x.tDes));wave(st,tuple(C0),r,1.1,lag=1.7)     # "This machine": it draws itself out from the cup, coloured by "designed"
            if kp>0:m=~x.cup;st.A['ink'][m]=lerp(1,.34,kp);st.A['wash'][m]=lerp(1,.10,kp);st.C['ink']=lerp(1,.34,kp);st.C['wash']=lerp(1,.10,kp)
        return st.render(cam,ss=3,lineW=lerp(1.5,.62,q),wash=1.22,inkA=lerp(.92,.85,q),aoR=lerp(.012,.06,q),shadow=3072,sc=(cam.at[0],cam.at[1]*.5,cam.at[2]),sr=lerp(max(.25,s*2.0),15.,smooth(s,2.,5.)),extra=X)
    X=x.X.copy();kl=seg(t,.45,1.25);X['rlo']=OUT[0];X['rhi']=OUT[1];X['rev']=2 if kl>=1 else kl*1.1
    # the pen and the wash sweep across the frame from left to right, so the stiles, which run up and down, would each land in a frame or two:
    # the pen's first strokes (the whole left stile) come up in ink over 0.3 s, and the wash is laid as the mean of FN sweeps spread over FD s,
    # so that the right stile's colour, and the moulding's own shadow (cast once the wash is half laid), come in over about 0.3 s too;
    # and the pen's last strokes (the right stile, from the time the pen front reaches it) are dissolved in over 0.3 s, as the first ones are
    X['ink']=smooth(t,.45,.75)
    def rw(q):k=seg(q,.75,1.75);return 2 if k>=1 else k*1.1
    WV=[rw(t+FD*(j/(FN-1)-.5)) for j in range(FN)];X['revw']=rw(t)
    if kl<=0 or s<3.:X=None                   # the frame is drawn, and is off the screen once the camera is well in
    def washed(Xb):
        if len(set(WV))<=1:return render(False,Xb)
        acc=0.
        for v in WV:Xv=Xb.copy();Xv['revw']=v;acc=acc+render(False,Xv).astype(np.float32)
        return (acc/FN+.5).astype(np.uint8)
    if kv>=1 and X is not None:
        img=washed(X)
        if RT<t<RT+.3:Xc=X.copy();Xc['rev']=seg(RT,.45,1.25)*1.1;img=blendimg(washed(Xc),img,smooth(t,RT,RT+.3))
    elif kv>=1:img=render(False,X)
    elif kv<=0:img=render(True)
    else:img=blendimg(render(False,X),render(True),1-kv)     # the pencil machine fades off the paper, leaving the cup
    st.cam=cam;o=x.ink(img)
    portrait_frame(o,st,seg(t,.45,1.35),smooth(t,.9,1.9),1. if s>3. else 0.)
    # the label on the plate, under the picture, as N15a says it: what the machine is, and what it was made with. It is printed on the plate,
    # so it grows with it when the camera goes in
    z=PS/s;al=1-smooth(z,1.12,1.7)
    if al>0:
        p=W(st,PC[0],-.74);o.text(p[0],p[1],'A small language model',50*z,'h',INK,al,'c',k=seg(t,x.tSmall-.08,x.tSmall+.85))
        p=W(st,PC[0],-1.37);o.text(p[0],p[1],'made with a large one',40*z,'hi',INK,al,'c',k=seg(t,x.tLarge-.12,x.tLarge+.62))
    # the usual method: the opening's cup, its steam, and its lettering
    ks=smooth(t,x.p1-1.7,x.p1-.9)*(1-smooth(s,.5,1.2))
    if ks>0:
        for j,dx in enumerate((-.018,.004,.024)):
            p=st.xy((C0[0]-.010+dx,-1.63,.778));f=540/s;h=(.060+.012*math.sin(t*.8+j*2))*f
            P=[]
            for i in range(25):
                u=i/24;P.append((p[0]+f*(.0035+.010*u)*math.sin(4.6*u-2.0*t+j*2.1)+f*.004*u*math.sin(2.1*u-1.1*t+j*3.7),p[1]-h*u))
            o.line(P,PENCIL,lerp(2.4,1.2,seg(s,.118,.8)),ks*(.55+.25*math.sin(t*.9+j*2.3)),smooth(t,x.p1-1.5+.2*j,x.p1+.1+.2*j),k0=.05*(j+1),curve=True)
    # "touch": the arrow, as in the opening; "the side": the figure's caption; "It takes": the second
    o.text(960,958,'Fig. 1.  The usual method.',34,'hi',INK,1,'c',k=seg(t,x.tSide-.06,x.tSide+.84),halo=6)
    ta=x.tTouch;ka=seg(t,ta-.1,ta+.35)
    if ka>0:
        p=st.xy((C0[0]-.041,-1.67,.748));q_=(p[0]-250,p[1]-118)
        o.arrow((q_[0]+30,q_[1]+20),(p[0]-6,p[1]-2),VERM,4.,1,ka,head=20)
        o.text(q_[0]+14,q_[1]+6,'touch here',42,'i',VERM,1,'r',k=seg(t,ta+.05,ta+.6),halo=6)
    tb=x.tTakes
    if t>tb:
        p=st.xy((C0[0],-1.63,.70));o.dim((p[0]-95,p[1]+46),(p[0]+95,p[1]+46),-1,'1 second',32,INK,seg(t,tb,tb+.8),1)   # as s00 letters it
    return x.img(o)
