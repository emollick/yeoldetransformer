# The snail cam (N7): each word's attention weight is how much the word counts; the summing cord sets it by turning the snail cam.
#   the cord turns a drum of 40 mm radius, the drum turns the snail cam, the cam's follower and beam set the score carriage, whose pointer reads the
#   weight on the machine's own scale (0 to 1 = 100 mm). weight a = exp(-2.5 mismatch): a perfect match gives 1, every 40 mm of cord (one unit of
#   mismatch) cuts it to about a twelfth (B_geo.js: Rd .04, U .04, CAM(D)=.1 exp(-2.5 D); core.js BETA 2.5). Then GREAT's example, as she says it:
#   its mismatch 2.342 is 94 mm of cord and leaves a weight of .0029 (plan, turn 11, read 11); the finished chart holds about 2 s after the line.
from kit import *
CUE=dict(pre=1.0,lines=[('N7',0)],post=2.3)
C=24*11                                    # the turn that chooses HOT: read 8 is TEA (mismatch .887, weight .109), read 9 is HOT (.285, .490)
CX,CY=-4.0395,-.6605                       # the cord's straight run, from the drum's left side down to the match levers
Z0=2.265                                   # where a mark on the cord would stand with no mismatch at all (80 mm below the drum's tangent point)
XD,YS,ZD=-3.365,-.15,2.17                  # disc D0's centre and the score wheel's plane (B_geo.js G.xD G.ySc G.zD); the carriage stands 100 mm above it per unit of weight
MM=40                                      # millimetres of cord per unit of mismatch (B_geo.js U .04: the cord is taken up U x D)
PAPER=(246,238,222)
def mixc(a,b,k):return tuple(int(round(u+(w-u)*k)) for u,w in zip(a,b))
def fw(v):
    """a weight as the plates letter it (s08's fnum): .49, .11; below .01 to three places: .003"""
    return ('%.2f'%v if v>=.01 else '%.3f'%v).replace('0.','.',1) if v<.995 else '%d'%round(v)
def setup(x):
    x.st.state(C+8.885,st='AB')
    x.R=srv().ask(cmd='plan')['plans'][11]['reads']        # x.R[k-1] is read k: 8 TEA (D .887, a .109), 9 HOT (D .285 = 11 mm, a .490), 11 GREAT (D 2.342 = 94 mm, a .0029)
    assert [x.R[i]['id'] for i in (7,8,10)]==['TEA','HOT','GREAT']
    a=x.at
    x.tWs=a('N7',"word's");x.tA=a('N7','attention');x.tW=a('N7','weight');x.tC=a('N7','counts.')
    x.tc=a('N7','cord');x.tS=a('N7','sets');x.tT=a('N7','turning');x.ts=a('N7','snail');x.tcam=a('N7','cam.')
    x.th=a('N7','how');x.tP=a('N7','perfect');x.tM=a('N7','match');x.tW3=a('N7','weight',3);x.t1=a('N7','one.')
    x.tE2=a('N7','each',2);x.t40=a('N7','forty');x.tmm=a('N7','millimetres');x.tmis=a('N7','mismatch');x.tcut=a('N7','cuts');x.tw=a('N7','twelfth.')
    x.tG=a('N7',"great's");x.t94=a('N7','ninety-four');x.t3=a('N7','three')    # GREAT's example (the second 'mismatch', 'millimetres' and the fourth 'weight' are its own)
    # a part is drawn solid from the first frame it is in focus: over these spans each fades in from the pale drawing instead (two renders blended)
    x.pops={'cs':(x.tWs-.2,x.tWs+.15),'lev':(x.tS-.2,x.tS+.15),'drum':(x.tT-.3,x.tT+.05),'cam':(x.ts-.35,x.ts)}
    # camera: the whole score head, from the cord and the snail cam to the score carriage and its weight scale (clear of the heading when the cam swings back)
    x.A=Cam((-3.32,-4,3.00),(-3.78,-.4,2.20),size=.44)
    x.B=Cam((-3.21,-4,3.09),(-3.67,-.4,2.29),size=.36)          # closer, the same way on: the cord's 40 mm steps, the snail cam and the carriage
    # machine time (ticks of the HOT turn) at scene time. TEA is held while the weight is named; after 'counts' the comb lifts (the mismatch dips
    # to .547 as feeler K1 passes the query, then rises to 3.40), the carousel brings HOT round under 'The cord', and the comb comes down on HOT
    # under 'sets the weight by turning the snail cam'. The mismatch changes only in ticks 8.934-8.99 and 9.449-9.4935: there the machine is
    # driven along an eased path of the mismatch itself, so the cam turns smoothly. HOT is held to the end, before disc D0 starts to turn (9.56).
    def dcurve(k0,k1,n=48):
        K=np.linspace(k0,k1,n);return K,np.array([srv().get(C+k,only=['B'])['state']['D'] for k in K])
    K,D=dcurve(8.934,8.99);i=int(np.argmin(D));x.dip=(K[:i+1],D[:i+1]);x.rise=(K[i:],D[i:])
    x.drop=dcurve(9.449,9.4935)
    L0=x.tC+.38;x.seq=[(L0,L0+.08,'k',8.885,8.934),(L0+.08,L0+.3,'d',x.dip),(L0+.3,L0+1.25,'d',x.rise),(L0+1.25,x.tS+.32,'k',8.99,9.449),
                       (x.tS+.32,x.tcam+.14,'d',x.drop),(x.tcam+.14,x.tcam+.5,'k',9.4935,9.555)]
def dtick(c,u):
    """the tick at which the mismatch has gone the eased fraction u of the way along the sampled span c (monotone there)"""
    K,D=c;d=D[0]+(D[-1]-D[0])*ease(u)
    if D[-1]<D[0]:K,D=K[::-1],D[::-1]
    return float(np.interp(d,D,K))
def mt(x,t):
    k=8.885
    for a,b,kind,*c in x.seq:
        if t<a:break
        u=seg(t,a,b)
        k=dtick(c[0],u) if kind=='d' else c[0]+(c[1]-c[0])*(u if b-a<.15 else ease(u))
    return C+k
def colour(x,t,skip=None):
    """what is in colour: the weight (carriage, its scale) as it is named; the cord; the beam; the drum and the snail cam as they turn. skip: a group of x.pops left pale"""
    st=x.st
    st.cfocus(r'^B\.sum$',max(.6,smooth(t,x.tc-.3,x.tc+.3)),tint=TV,ta=.9,r=1.9)
    kw=smooth(t,x.tWs-.2,x.tWs+.4)
    if skip!='cs':st.focus(r'^B\.(car|sw)$',kw);st.focus(r'^B\.st\.scoreframe$',.75*kw)
    if skip!='lev':st.focus(r'^B\.(crol|lever)$',smooth(t,x.tS-.2,x.tS+.4))
    if skip!='drum':st.focus(r'^B\.drum$',smooth(t,x.tT-.3,x.tT+.3))
    if skip!='cam':st.focus(r'^B\.cam$',smooth(t,x.ts-.35,x.ts+.3))
def frame(x,t):
    st=x.st;m=mt(x,t);S=st.state(m,st='AB')
    cam=cams(t,[(0,x.A),(x.tE2-.8,x.A),(x.tE2+.35,x.B)])
    A0,C0=st.A.copy(),st.C.copy();colour(x,t)
    def rd():return st.render(cam,shadow=2048,sc=tuple(cam.at),sr=2.2*cam.size+.2,lineW=1.1,aoR=.02)
    img=rd()
    for g,(a,b) in x.pops.items():           # the same state and camera with that part still pale, fading to the picture with it in colour
        if a<t<b:st.A,st.C=A0.copy(),C0.copy();colour(x,t,skip=g);img=blendimg(rd(),img,smooth(t,a,b))
    o=x.ink(img)
    plate(o,t-.2,'Fig. 8','The snail cam','')
    o.text(96,170,'attention weight',30,'hi',BLUE,1,'l',k=seg(t,x.tA-.1,x.tW+.4),halo=7)          # the trade name, written as she says it
    # ---- each word's weight, read off the machine's own scale by the carriage's pointer
    down=(1.6-S['comb'])/4.8                                                                    # 1 while the comb is down on a tablet
    for wd,v,t0,t1,tn in(('TEA',x.R[7]['a'],x.tWs-.1,x.tC+.65,x.th),('HOT',x.R[8]['a'],x.tcam+.17,x.tE2-.15,x.tcam+.42)):
        kk=fade(t,t0,t1,.25,.3)
        if kk>0:
            p=st.xy((XD+.128,YS-.098,ZD+.1*v))                                                   # beside the pointer, at the word's weight on the scale
            s=fw(v);w0=o.width(wd,30,'t');g=12;kn=seg(t,tn-.05,tn+.4)
            o.rect(p[0]-8,p[1]-14,w0+16+(g+o.width(s,30,'i'))*min(1.,1.2*kn),32,PAPER,.9*kk,r=5)   # one paper backing under word and number: no line shows between them
            o.text(p[0],p[1]+10,wd,30,'t',VERM,kk,'l',k=seg(t,t0,t0+.4),halo=6)
            o.text(p[0]+w0+g,p[1]+10,s,30,'i',VERM,kk,'l',k=kn,halo=6)
    # ---- the snail cam named
    kl=fade(t,x.ts-.15,x.tP+.35,.3,.4)
    if kl>0:
        q=st.xy((-3.958,-.24,2.387));o.leader(q,(q[0]+80,q[1]-80),'snail cam',32,'i',INK,k=seg(t,x.ts-.15,x.ts+.5),a=kl,side='r')   # on the rim of the cam's spoked web
    # ---- the snail's law: attention weight against mismatch; a perfect match gives one
    kch=seg(t,x.tP-.2,x.tP+.35)
    if kch>0:
        bx,by,bw,bh=1390,232,380,160;Dm=3.6
        o.line([(bx,by-bh-10),(bx,by),(bx+bw,by)],INK,1.5,1,kch)
        for j in range(1,4):
            X=bx+bw*j/Dm;o.line([(X,by),(X,by+8)],INK,1.2,1,kch)
            n='%d'%(MM*j);kt=seg(t,x.t40-.05+.14*(j-1),x.t40+.35+.14*(j-1))                       # the ticks in millimetres of cord, as 'forty' is said
            o.text(X-o.width(n,26,'i')/2,by+30,n+(' mm' if j==3 else ''),26,'i',INK,1,'l',k=kt,halo=5)
        o.text(bx-10,by-bh-24,'attention weight',28,'i',INK,1,'l',k=seg(t,x.tW3-.15,x.tW3+.4),halo=5)
        o.text(bx+bw,by+64,'mismatch',28,'i',INK,1,'r',k=seg(t,x.tM-.1,x.tM+.4),halo=6)
        P=[(bx+bw*u,by-bh*math.exp(-2.5*u*Dm)) for u in np.linspace(0,1,120)]
        o.line(P[:max(2,int(len(P)*seg(t,x.tM+.1,x.tW3+.15)))],INK,2.4,1,float(t>x.tM+.1))
        o.ring((bx,by-bh),9,VERM,2.4,1,seg(t,x.tM+.05,x.tM+.45),seed=4)                       # a perfect match: no mismatch at all
        o.text(bx-22,by-bh+11,'1',32,'i',VERM,1,'r',k=seg(t,x.t1-.1,x.t1+.3),halo=5)
        kd=smooth(t,x.t1+.35,x.t1+.75)
        if kd>0:                                                                                 # HOT, where the machine stands; to ink once GREAT is the example
            D=min(S['D'],Dm);q=(bx+bw*D/Dm,by-bh*S['a']);c=mixc(VERM,INK,smooth(t,x.tG-.05,x.tG+.45));o.dot(q,7,c,kd);o.text(q[0]+12,q[1]-9,'HOT',28,'t',c,kd,'l',halo=5)
            o.text(q[0]+12+o.width('HOT ',28,'t'),q[1]-9,'%d mm of cord'%round(MM*x.R[8]['D']),28,'i',c,kd,'l',k=seg(t,x.tmm-.05,x.tmm+.6),halo=5)   # its mismatch, in cord (not D0's 11 mm in the next scene)
        kg=smooth(t,x.tG-.05,x.tG+.3)                                                            # GREAT (read 11), whose mismatch the levers showed, as she says it:
        if kg>0:                                                                                 # its dot and name, its 94 mm of cord, its weight .003
            G=x.R[10];q=(bx+bw*min(G['D'],Dm)/Dm,by-bh*G['a']);o.dot(q,7,VERM,kg)
            P3=(('GREAT ','t',x.tG),('%d mm'%round(MM*G['D']),'i',x.t94),(': '+fw(G['a']),'i',x.t3))
            W=sum(o.width(s,28,f) for s,f,_ in P3);X=min(q[0]-W/2,bx+bw+10-W)
            for s,f,tt in P3:o.text(X,by-22,s,28,f,VERM,kg,'l',k=seg(t,tt-.05,tt+.45),halo=5);X+=o.width(s,28,f)   # over its dot, where the curve lies on the axis
    # ---- the cord, graduated every 40 mm (one unit of mismatch), and the weight each step leaves
    if t>x.tE2-.2:
        px=st.xy((CX,CY,Z0))[0];ys=[st.xy((CX,CY,Z0-.04*j))[1] for j in range(4)]
        o.line([(px-34,ys[0]-6),(px-34,ys[3]+8)],INK,1.3,1,seg(t,x.tE2-.1,x.tE2+.7))
        for j in range(4):o.line([(px-34,ys[j]),(px-5,ys[j])],INK,1.5,smooth(t,x.tE2+.12*j,x.tE2+.12*j+.25))
        kd=seg(t,x.t40-.05,x.tmm+.3)
        if kd>0:
            o.line([(px+12,ys[0]),(px+30,ys[0])],INK,1.1,1,kd);o.line([(px+12,ys[1]),(px+30,ys[1])],INK,1.1,1,kd)
            o.arrow((px+24,(ys[0]+ys[1])/2),(px+24,ys[0]+1),INK,1.2,1,kd,head=9);o.arrow((px+24,(ys[0]+ys[1])/2),(px+24,ys[1]-1),INK,1.2,1,kd,head=9)
            o.text(px+38,(ys[0]+ys[1])/2+10,'40 mm',30,'i',INK,1,'l',k=seg(t,x.t40+.1,x.tmm+.4),halo=6)
            o.text(px+38,(ys[0]+ys[1])/2+46,'of mismatch',30,'i',INK,1,'l',k=seg(t,x.tmis-.1,x.tmis+.5),halo=6)
        for j,(s,tt) in enumerate((('1',x.tcut),('1/12',x.tw),('1/144',x.tw+.45))):
            o.text(px-44,ys[j]+12,s,34,'i',VERM if j==1 else INK,1,'r',k=seg(t,tt-.05,tt+.5),halo=6)
        km=smooth(t,x.tE2+.3,x.tE2+.7)*down
        if km>0:
            q=st.xy((CX,CY,Z0-.04*S['D']));o.line([(px-34,q[1]),(px-4,q[1])],VERM,3.2,km);o.dot((px,q[1]),7,INK,km);o.dot((px,q[1]),4.8,VERM,km)
    o.block(8,14,'Snail cam')
    return x.img(o)
