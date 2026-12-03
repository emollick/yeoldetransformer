# The numbers. "A language model writes text one word at a time": under the whole machine its answer is written, a word at a time.
# "It is usually billions of numbers": the machine fades to a page of its own 732 figures, which shrinks into an endless field of pages like it.
# "and rules for using them": mostly multiplying and adding. "Ours has seven hundred and thirty-two": back to our page; 732, in the trade parameters.
# "Each is a notch depth, pulley position, dial mark or rod's resting height": as each kind is named, its figures fly to the parts that carry
# them in the laid-out kit, which draw themselves, flush vermilion and are counted (the figures still waiting step aside to the foot of the plate first,
# clear of the walls); each kind cools as the next is named; then the rest of the kit arrives round them, as s03 opens. (N2a N2b)
from kit import *
import mknums as NB
import skia
CUE=dict(pre=.9,lines=[('N2a',0),('N2b',.7)],post=1.5)
COLS,CWX,CWY=36,48.6,40.5
ROWS=-(-732//COLS)                        # 21 rows; the last has 12 figures
PW,PH=COLS*CWX,ROWS*CWY                   # the block of figures, in 1920x1080 units
PX,PY=960-PW/2,104                        # its top left corner
PC=np.array([960.,PY+PH/2])               # its middle: the page shrinks about this point
GW,GH=PW+270,PH+240                       # the pitch of the pages in the field
MG,SW=44,.13                              # the margin of a sheet round its figures; the pencil wash of a sheet
FS=19.5                                   # size of the figures
S1,CR=.07,.10                             # how small our page gets among the others; how fast it goes on shrinking after (log units a second)
MT=24*8+.5+2.2                            # machine time as the scene opens: where s00 leaves the machine, standing still (cycle 8, before THE is said)
ANS='GREAT QUESTION ! THE TEA IS HOT .'.split()   # the machine's answer to IS THE TEA HOT ?, written a word at a time
GRP={'tab':0,'l1':1,'l2':1,'dr':2,'rd':3}         # the four kinds of number, in the order N2b names them: notch depths, pulley positions, dial marks, resting heights
# the count of each kind under the parts that carry it (model.json: K 24x2 + V 24x4 + Q 24x3 + R 24x4 = 312; W1 12x8 = 96; W2 24x12 = 288; b 12; c 24; 732 in all)
CAP=(('tab','312 notch depths','tab'),('w1','96 pulley positions','l1'),('w2','288 pulley positions','l2'),('stop','12 dial marks','dr'),('rod','24 resting heights','rd'))
CDX={'w2':-40}                            # '288 pulley positions' stands a little left of its wall's middle, clear of the title block's corner
SMP=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
def mix(c,d,k):return tuple(int(lerp(u,v,k)) for u,v in zip(c,d))
# a figure as the page letters it. The minus is the font's en dash: the same bar at the same height as its minus sign, but one figure wide (the minus sign
# is nearly an em wide in this face, and ran neighbouring figures together: −1.0−1.0)
def fig(v):return ('%.2f'%v).replace('-','–').replace('0.','.') if abs(v)<1 else ('%.1f'%v).replace('-','–')
def pageimg(x,seed=None):
    """a page of figures as a mipmapped picture, for drawing it small: ours (the figures alone, in ink); or (seed) one of the sheets round it, in pencil:
    a pale sheet with our own figures shuffled on it, only ever shown too small to read. returns the picture and its size"""
    m=0 if seed is None else MG;w,h=int(math.ceil(PW+2*m)),int(math.ceil(PH+2*m));sf=skia.Surface(w,h);c=sf.getCanvas();c.clear(skia.ColorTRANSPARENT);f=font('t',FS);pa=skia.Paint(AntiAlias=True)
    if seed is None:txt=x.txt;pa.setColor4f(ink.col(INK))
    else:
        txt=[x.txt[j] for j in np.random.default_rng(seed).integers(0,len(x.txt),COLS*ROWS)];pa.setColor4f(ink.col(PENCIL,.95))
        q=skia.Paint(AntiAlias=True);q.setColor4f(ink.col(PENCIL,SW));c.drawRect(skia.Rect.MakeWH(w,h),q)
        q=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=3.);q.setColor4f(ink.col(PENCIL,.75));c.drawRect(skia.Rect.MakeXYWH(1.5,1.5,w-3,h-3),q)
    for i,q in enumerate(txt):px,py=m+(i%COLS+.5)*CWX,m+(i//COLS+.5)*CWY;c.drawString(q,px-f.measureText(q)/2,py+FS*.33,f,pa)
    return sf.makeImageSnapshot().withDefaultMipmaps(),skia.Rect.MakeWH(w,h)
def setup(x):
    st=x.st;n=732;rng=np.random.default_rng(4)
    x.page=np.array([(PX+(i%COLS+.5)*CWX,PY+(i//COLS+.5)*CWY) for i in range(n)])
    x.N=Cam((NB.CX,-20,NB.CZ-.11),(NB.CX,0,NB.CZ-.11),size=2.08);x.K=Cam((NB.CX,-20,NB.CZ),(NB.CX,0,NB.CZ),size=float(NB.KL['bw'])*9/32)   # s03 starts at K
    x.N.w,x.N.h=st.w,st.h
    x.E=Cam((.15,-20,2.55),(.15,0,2.55),size=3.75)                                                                   # where s00 leaves the machine
    x.txt=[fig(v) for v in NB.NUM];x.W0=NB.where()
    x.unit=[NB.unitof(i) for i in range(n)];g=np.array([GRP[u[0]] for u in x.unit])
    # anchors
    a=x.at;e=x.end
    x.ta0=a('N2a','writes')+.08;x.tad=(a('N2a','time')+.15-x.ta0)/(len(ANS)-1)   # the answer, a word at a time
    x.tf0=a('N2a','It')-.2;x.tf1=x.tf0+.6                            # the machine and its answer fade to bare paper, gone by the end of "is"
    x.tw0,x.twr,x.twc=a('N2a','It')+.2,.85,.3                        # the figures are written, row by row, on paper that is by then nearly bare
    x.tz0,x.tz1=a('N2a','billions')-.2,e('N2a','numbers')+.15        # the page shrinks into the field
    x.tb0,x.tb1=e('N2a','them')+.1,a('N2b','has')+.2                 # and comes back for "Ours has" (1.6 s, so that the 20-fold zoom is not a crash)
    # each kind's figures turn vermilion and fly to their parts as it is named; the rest of the page goes pale
    gs=np.array([a('N2b','notch')-.3,a('N2b','pulley'),a('N2b','dial')-.1,a('N2b',"rod's")-.05])
    x.delay=gs[g]+rng.random(n)*np.array([.3,.3,.2,.2])[g];x.fl=np.array([.65,.65,.55,.55])[g]
    x.f0=gs[0]-.15;x.fend=float((x.delay+x.fl).max())+.05
    x.tz=a('N2b','height')+.12                                        # the rest of the kit arrives; the camera draws back to all of it
    # when each numbered part is first reached by one of its figures
    land=x.delay+x.fl;F={}
    for i,(k,j) in enumerate(x.unit):F.setdefault(k,{});F[k][j]=min(F[k].get(j,99.),land[i])
    x.first={k:np.array([F[k][j] for j in range(len(F[k]))]) for k in F};x.first['tab']=x.first['tab']+.1
    x.g1={k:float(v.min()) for k,v in x.first.items()}               # when each kind starts to arrive
    x.kit0=min(x.g1.values())
    # when each kind cools from vermilion, its parts and its count alike: as the next kind lands (the rods once the rest of the kit comes)
    x.cool=dict(tab=min(x.g1['l1'],x.g1['l2']),w1=x.g1['dr'],w2=x.g1['dr'],stop=x.g1['rd'],rod=x.tz+.3)
    # the 36 figures still waiting while the walls are drawn (12 dial marks, 24 resting heights) first step aside to clear paper at the foot of the plate, below
    # the parts they will fly to, so that none lies over a wall: each dial mark under its dial; under them the resting heights of rods 0-11, then of rods 12-23
    WN=x.N.proj(x.W0)[:,:2]/st.k;x.park=x.page.copy();x.pk=np.full(n,-1);x.pk[408:420]=0;x.pk[708:720]=1;x.pk[720:]=2
    x.park[408:420]=np.c_[WN[408:420,0],np.full(12,948.)];x.park[708:720]=np.c_[174+CWX*np.arange(12),np.full(12,988.)];x.park[720:]=np.c_[735+CWX*np.arange(12),np.full(12,1028.)]
    x.tp0,x.tp1=a('N2b','notch')-.1,a('N2b','depth')+.55             # while the notch depths fly up to the tablets; done before the pulley positions go
    # the room as s00 leaves it: only what stands on and round the tea table
    st.state(MT,st='ABCDEFG');lo,hi=wboxes(st.M);gg=np.array([q[0]=='G' for q in st.names])
    near=(lo[:,0]>-3.1)&(hi[:,0]<-.9)&(lo[:,1]>-2.4)&(hi[:,1]<-.95)&(hi[:,2]<1.6);x.room=gg&~near;x.steam=st.sel(r'^G\.(steam|skin)')
    # the kit: the parts without numbers arrive nearest first
    P=NB.KL['P'];c=P[:,[3,11]]-np.array([NB.CX,NB.CZ]);x.dist=np.hypot(c[:,0]/16*9,c[:,1]);x.isnum=np.zeros(len(P),bool);x.isnum[NB.NUMI]=True;x.has=NB.KL['has']
    # the page as pictures, for when it is too small to letter figure by figure
    x.ours,x.src=pageimg(x);fl=[pageimg(x,q) for q in range(4)];x.field=[q[0] for q in fl];x.fsrc=fl[0][1]
def park(x,i,t,px,py):
    """a waiting figure stepping aside to the foot of the plate, from its place px,py on the page: where it is, and how much of it shows"""
    g=x.pk[i];X,Y=x.park[i];p0,p1=x.tp0,x.tp1
    if g==0:        # the dial marks fade to a ghost, cross the rows of the page so, settle under their dials, and come back once clear of the page
        k=ease(seg(t,p0+.2,p1-.12));return lerp(px,X,k),lerp(py,Y,k),1-.85*fade(t,p0+.1,p1,.15,.2)
    # the resting heights stand on the page the other way round (rods 0-11 at the right of row 19, 12-23 at the left of row 20), so the two halves pass each
    # other on tracks 40 apart: down a little, clear of the page's last row; along; then down to their lines once clear of the title block
    y=py+25*ease(seg(t,p0,p0+.25))+(Y-py-25)*ease(seg(t,p0+.45,p1))
    return lerp(px,X,ease(seg(t,p0+(.12 if g==1 else .1),p1))),y,1.
def zoom(x,t):
    """how big our page is: 1 fills the sheet"""
    L=math.log(S1)*ease3(seg(t,x.tz0,x.tz1))-CR*max(0.,t-x.tz0)
    return math.exp(L*(1-ease3(seg(t,x.tb0,x.tb1))))
def fieldk(S):
    """the sheets round ours come up only once their figures are too small to read"""
    return ease(seg(-math.log(S),-math.log(.42),-math.log(.2)))
def field(x,o,S):
    """the other sheets round ours, as far as the plate goes"""
    kf=fieldk(S)
    if kf<=0:return
    w,h,gx,gy=PW*S,PH*S,GW*S,GH*S;x0,y0=PC+(np.array([PX,PY])-PC)*S;p=skia.Paint(AntiAlias=True);p.setAlphaf(kf);g=MG*S
    for i in range(int(math.floor(-x0/gx))-1,int(math.ceil((1920-x0)/gx))+1):
        for j in range(int(math.floor(-y0/gy))-1,int(math.ceil((1080-y0)/gy))+1):
            X,Y=x0+i*gx,y0+j*gy
            if (i==0 and j==0) or X>1920 or Y>1080 or X+w<0 or Y+h<0:continue
            o.c.drawImageRect(x.field[(i*5+j*3)%len(x.field)],x.fsrc,skia.Rect.MakeXYWH(X-g,Y-g,w+2*g,h+2*g),SMP,p)
def frame(x,t):
    st=x.st;a=x.at;S=zoom(x,t)
    kz=ease3(seg(t,x.tz,x.tz+1.45));cam=mixcam(x.N,x.K,kz)
    # ---------------------------------------------------------------- what the renderer draws
    if t<x.tf1:             # the whole machine as s00 leaves it, fading to bare paper
        st.state(MT,st='ABCDEFG');st.A['layer']=0;st.C['layer']=0;st.on&=~x.room;st.on&=~x.steam;st.chide(r'^G\.(?!coil)')
        img=st.render(mixcam(x.E,x.E,0),ss=3 if not x.small else 2,lineW=.62,wash=1.22,inkA=.85,aoR=.06,shadow=3072,sc=(.15,0,2.55),sr=7.5)
        img=blendimg(img,st.paperimg,ease(seg(t,x.tf0,x.tf1)))
    elif t<x.kit0:
        img=st.paperimg.copy()
    else:                   # the kit: each numbered part draws itself as its figures land; then the rest of the kit arrives round them
        st.state(24*8+.5,st='ABCDEF');st.A['layer']=0;st.on=x.has.copy();st.A['M']=NB.KL['P'].copy();st.conly('^$');A=st.A
        def rv(ix,tt):
            k=np.clip((t-tt)/.35,0,1);A['rev'][ix]=np.where(k>=1,2,k*1.1);k2=np.clip((t-tt-.12)/.4,0,1);A['revw'][ix]=np.where(k2>=1,2,k2*1.1)
        F=x.first;rv(NB.IX['tab'],F['tab'])
        for k in('l1','r1','p1'):rv(NB.IX[k],F['l1'])
        for k in('dr','dg','fn','pn'):rv(NB.IX[k],F['dr'])
        for k in('l2','c2','p2'):rv(NB.IX[k],F['l2'])
        rv(NB.IX['rd'],F['rd'])
        lo,hi=wboxes(A['M']);A['rlo']=lo[:,0];A['rhi']=hi[:,0]+1e-6
        # the bits that carry the numbers flush vermilion as their figures land, and stay so while their kind is named; they cool to brass and steel as the next kind lands
        def tv(ix,on,off,k=.6):A['tint'][ix]=TV;A['tintA'][ix]=k*np.clip((t-on)/.2,0,1)*(1-np.clip((t-off)/.5,0,1))
        C_=x.cool
        tv(NB.IX['tab'],F['tab'],C_['tab'],.4)
        for k_,j in(('p1','l1'),('r1','l1'),('p2','l2'),('c2','l2')):tv(NB.IX[k_],F[j],C_['w1'])
        tv(NB.IX['dg'],F['dr'],C_['stop'],1.);tv(NB.IX['dr'],F['dr'],C_['stop'],.4)       # the dog, set round its drum by the dial mark; and the dial
        tv(NB.IX['rd'],F['rd'],C_['rod'])
        o_=~x.isnum&x.has;ta=x.tz-.15+.11*x.dist[o_];k=np.clip((t-ta)/.6,0,1);k=1-(1-k)**3;P=NB.KL['P'][o_];v=P[:,[3,11]]-np.array([NB.CX,NB.CZ]);v/=np.linalg.norm(v,axis=1)[:,None]+1e-9
        A['M'][o_,3]=P[:,3]+v[:,0]*(1-k)*1.2;A['M'][o_,11]=P[:,11]+v[:,1]*(1-k)*1.2;A['rev'][o_]=np.where(k<=0,0,2);A['revw'][o_]=np.where(k<=0,0,2);A['ink'][o_]=k;A['wash'][o_]=k
        A['layer'][o_]=1     # drawn as s03 starts: behind the parts that carry the numbers, without shadows
        if t<x.tz-.15:st.on&=x.isnum
        img=st.render(cam,ss=3 if not x.small else 2,lineW=lerp(.95,.72,kz),inkA=.9,wash=1.2,aoR=.03,shadow=3072,sc=(NB.CX,0,NB.CZ),sr=lerp(3.8,9.,kz),ghost=(1.,1.,.0))
    o=x.ink(img)
    # ---------------------------------------------------------------- the machine's answer, a word at a time; the newest in vermilion
    ka=1-ease(seg(t,x.tf0,x.tf1))
    if ka>0 and t>x.ta0:
        sz=42;sp=o.width(' ',sz,'t');ws=[o.width(w,sz,'t') for w in ANS];X=960-(sum(ws)+sp*(len(ANS)-1))/2
        for i,w in enumerate(ANS):
            ti=x.ta0+i*x.tad;k=seg(t,ti,ti+.14)
            if k>0:o.text(X,1034,w,sz,'t',mix(VERM,INK,seg(t,ti+.2,ti+.6)),ka,'l',k=k,halo=6)
            X+=ws[i]+sp
    # ---------------------------------------------------------------- the field of other pages, while ours is small
    if S<.999:field(x,o,S)
    # ---------------------------------------------------------------- our page of figures
    kf=fieldk(S);x0,y0=PC+(np.array([PX,PY])-PC)*S;g=MG*S
    if kf>0:o.rect(x0-g,y0-g,PW*S+2*g,PH*S+2*g,PENCIL,SW*kf)                     # ours becomes a sheet like the others
    if t<x.fend:
        sz=FS*S
        if sz>9.5 or t>=x.f0:                    # big enough to letter figure by figure
            pos=PC+(x.page-PC)*S;f=font('t',sz)
            if t>=x.f0:cam.w,cam.h=st.w,st.h;W=cam.proj(x.W0)[:,:2]/st.k          # where each lands: its place in the kit, as the camera sees it now
            kp0=seg(t,x.f0,x.f0+.5);dim=.45+.25*seg(t,x.g1['l1'],x.g1['l1']+.4)       # the figures still waiting at the foot go paler once the walls are drawn
            for i in range(732):
                ap=x.tw0+x.twr*(i//COLS)/ROWS+x.twc*(i%COLS)/COLS;al=seg(t,ap,ap+.12)
                if al<=0:continue
                px,py=pos[i];s_=1.;d=x.delay[i]
                if x.pk[i]>=0:px,py,gh=park(x,i,t,px,py);al*=gh          # stepping aside to wait at the foot
                if t>d:
                    k=seg(t,d,d+x.fl[i])
                    if k>=1:continue
                    q=k*k;px,py=px+(W[i,0]-px)*ease(k),py-26*math.sin(min(1,k*2.2)*math.pi)*(1-k)+(W[i,1]-py)*q;s_=lerp(1,.5,k);al*=1-seg(k,.86,1)
                kk=seg(t,d-.15,d+.05);kp=kp0*(1-kk);cc=mix(mix(INK,PENCIL,kp),VERM,kk);al*=1-dim*kp    # the kind being named in vermilion; the others pale
                ff=f if s_>.995 else font('t',sz*s_);wd=ff.measureText(x.txt[i]);o.c.drawString(x.txt[i],px-wd/2,py+sz*s_*.33,ff,o.fill(cc,al))
        else:o.c.drawImageRect(x.ours,x.src,skia.Rect.MakeXYWH(x0,y0,PW*S,PH*S),SMP,skia.Paint(AntiAlias=True))
    # ours, among the others: edged in ink
    ko=seg(-math.log(S),.25,.9)
    if ko>0:o.rect(x0-g,y0-g,PW*S+2*g,PH*S+2*g,INK,ko,stroke=1.8)
    # ---------------------------------------------------------------- the rules
    tr=a('N2a','rules')
    kr=fade(t,tr-.2,a('N2b','has'),.5,.5)
    if kr>0:o.text(960,1016,'mostly multiplying and adding',40,'hi',INK,kr,'c',k=seg(t,tr-.1,tr+1.1),halo=10)
    # ---------------------------------------------------------------- ours: 732, in the trade parameters
    ts=a('N2b','seven');k7=fade(t,ts-.2,x.f0+.55,.4,.45)
    if k7>0:
        w7=o.width('732',76,'h');wp=o.width('parameters',36,'hi');X=960-(w7+32+wp)/2;tp=a('N2b','thirty-two')+.15     # the trade word stands clear of the underline's end
        o.text(X,1034,'732',76,'h',VERM,k7,'l',k=seg(t,ts-.1,ts+.9),halo=6);o.line([(X-14,1046),(X+w7+14,1046)],VERM,3,k7,seg(t,ts+.7,ts+1.1))
        o.text(X+w7+32,1034,'parameters',36,'hi',BLUE,k7,'l',k=seg(t,tp,tp+.7),halo=6)
    # ---------------------------------------------------------------- the four kinds of number, counted under their parts as they land
    if t>x.kit0:
        cam.w,cam.h=st.w,st.h;sc=x.N.size/cam.size
        for p,s,u in CAP:
            t0=x.g1[u]+.1;kc=fade(t,t0,x.tz+1.2,.3,.5)
            if kc>0:          # vermilion while its kind is being named, ink once its parts cool
                x0,z1,w,h=NB.PL[p];q=cam.proj((x0+w/2,0,z1-h-.105))[0]/st.k;cc=mix(VERM,INK,seg(t,x.cool[p],x.cool[p]+.5))
                o.text(q[0]+CDX.get(p,0)*sc,q[1]+10*sc,s,32*sc,'hi',cc,kc,'c',k=seg(t,t0,t0+.6),halo=5*sc)
    o.block(3,14,'The numbers')
    return x.img(o)
