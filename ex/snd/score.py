"""The music of "Is the Tea Hot?".   python score.py OUTDIR [c1,c2,...]     writes OUTDIR/cN.npz (bed and word notes, dry and to the hall) and OUTDIR/bed.wav, words.wav
Every word of the machine has a note. The question IS THE TEA HOT ? is E D F# A B, the answer GREAT QUESTION ! THE TEA IS HOT . is G B D' D F# E A D. All thirteen pieces are made of these two tunes; the question, gone round and round
in quavers (five notes against four beats), is the clockwork that runs through the film. Time is counted in beats of the film (tempo.py: 96 a minute from the first picture), so notes and machine fall together. What the machine does
(ev.py) plays along: a word's note sounds when its tablet lands or when the pins drop on it, as loud as the word's weight where the film is about attention."""
import sys,os,json,math,time
import numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.dirname(H)]
from play import Score,M,SR,reverb,BK
from tempo import BEAT
import ev
N=dict(IS='E5',THE='D5',TEA='F#5',HOT='A5',GREAT='G5',QUESTION='B5',EGG='C#5',PERHAPS='C#6',HUNGRY='B4',NOT='Bb4',MOON='C#6',ROUND='A4',TRAIN='B4',LATE='G5');N['?']='B5';N['!']='D6';N['.']='D5'
Q=['E5','D5','F#5','A5','B5'];A=['G5','B5','D6','D5','F#5','E5','A5','D5']
SH=0                                                                           # the pauses of tl.py (10 beats at 2:54, 2 more at 3:15) came into the film after the music was written: what follows them is played this many beats later than it says here. Cue.at() sets it
w=lambda k,x,n=1,end=0:ev.w(k,x,n,end)/BEAT-SH                                 # the moment a word is spoken, in beats
L0=lambda k:ev.LN[k]['t0']/BEAT-SH;L1=lambda k:ev.LN[k]['t1']/BEAT-SH
EV=ev.events();E=lambda k,b0,b1,**q:[dict(e,t=e['t']-SH*BEAT) for e in EV if e['k']==k and b0<=e['t']/BEAT-SH<b1 and all(e.get(x)==y for x,y in q.items())]
wave=lambda b,n=4.,a=.16:1+a*math.sin(2*math.pi*b/n-1.2)
class Cue:
    def __init__(s,b0,b1,seed=1):s.b0=b0;s.t0=b0*BEAT;s.base=SH;s.sh=0;s.m=Score((b1-b0)*BEAT+7,seed);s.w=Score((b1-b0)*BEAT+7,seed+50);s.r=np.random.default_rng(seed)
    def T(s,b):return (b+s.sh)*BEAT-s.t0
    def at(s,n):
        "from here on everything comes n beats later than it says"
        global SH;s.sh=n;SH=s.base+n
    def p(s,k,b,n,d=1.,v=.3,on=None,**o):
        "a note (or several) at beat b, d beats long"
        for x in(n if isinstance(n,(list,tuple)) else n.split() if isinstance(n,str) else [n]):
            if x!='.':(on or s.m).n(k,s.T(b),x,d*BEAT,v*(1+s.r.normal(0,.06)),**o)
    def roll(s,k,b,ch,d=3.,v=.3,sp=.028,down=0,**o):
        "a chord rolled from the bottom"
        L=ch.split();L=L[::-1] if down else L
        for i,x in enumerate(L):s.m.n(k,s.T(b)+i*sp,x,d*BEAT,v*(.86+.2*i/max(1,len(L)-1))*(1+s.r.normal(0,.05)),**o)
    def seq(s,k,b,st,ns,v=.3,d=None,arc=(.8,1.1,.85),**o):
        "notes one after another, st beats apart; '.' is a rest"
        L=ns.split() if isinstance(ns,str) else ns;n=max(1,len(L)-1)
        for i,x in enumerate(L):
            if x!='.':s.p(k,b+i*st,[x],d or st*1.1,v*float(np.interp(i/n,(0,.6,1),arc)),**o)
    def tune(s,k,b,ns,v=.35,arc=None,**o):
        "a melody in one breath: 'E5:2 D5:1 .:1 F#5:3' (length in beats); a rest takes a new breath"
        P=[];c=[]
        for q in ns.split():
            x,d=q.split(':');d=float(d)
            if x=='.':
                if c:P.append(c);c=[]
            else:c.append((s.T(b),d*BEAT,x))
            b+=d
        if c:P.append(c)
        for c in P:s.m.leg(k,c,v,arc=arc or((0,.78),(.5,1.),(1,.72)),**o)
        return b
    def strings(s,prog,v=.24,arc=None,att=.55,rel=.9,end=None,ks=None,**o):
        "chords, every voice a line of its own that only moves when its note changes: [(beat, 'G2 D3 B3 D4'), ...], end = where the last one stops; arc = [(beat, loudness), ...]"
        n=len(prog[0][1].split());b0=prog[0][0]
        for i in range(n):
            L=[]
            for j,(b,ch) in enumerate(prog):
                x=M(ch.split()[i]);e=prog[j+1][0] if j+1<len(prog) else end
                if L and L[-1][2]==x:L[-1][1]=e-L[-1][0]
                else:L.append([b,e-b,x])
            m=np.mean([q[2] for q in L]);k=(ks[i] if ks else 'basA' if m<43.5 else 'celA' if m<57 else 'vlaA' if m<67.5 else 'vlnA');jit=float(s.r.uniform(-.02,.05))
            a=[((b-b0)/(end-b0),g) for b,g in arc] if arc else ((0,.8),(.5,1),(1,.8));s.m.leg(k,[(s.T(q[0])+jit,q[1]*BEAT,q[2]) for q in L],v*(1.05 if i in(0,n-1) else .92),arc=a,att=att,rel=rel,xf=.17,dip=.1,**o)
    def clock(s,k,b0,b1,v=.18,o_=0,st=.5,ph=0,ns=Q,arc=None,every=1,acc=.18,**o):
        "the question going round in quavers; its place depends on the beat only, so it runs on from one passage to the next"
        i=int(math.ceil(b0/st-1e-6))
        while i*st<b1-1e-6:
            b=i*st;j=(i+ph)%len(ns)
            if (i%every)==0 and ns[j]!='.':
                g=(1+acc if i%2==0 else 1-acc*.6)*wave(b,8,.12);g*=float(np.interp(b,[c[0] for c in arc],[c[1] for c in arc])) if arc else 1;s.p(k,b,[M(ns[j])+12*o_],st*1.2,v*g,**o)
            i+=1
    def word(s,b,x,v=.42,d=None,**o):
        "the note of a word: a small bell with a harp string under it; it is damped when the next one comes (d beats)"
        m=M(N[x]);k=dict(rel=.3) if d else {};d=(d or 3)*BEAT;s.w.n('bell',s.T(b),m+12 if m<76 else m,1,v*.7,pan=0,hum=0,**o);s.w.n('vib',s.T(b),m,d,v,pan=0,hum=0,**k);s.w.n('harp',s.T(b),m-12,d,v*.8,pan=0,hum=0,**k)
    def lands(s,b0,b1,v=.42,**o):
        L=E('land',b0,b1)
        for i,e in enumerate(L):n=(L[i+1]['t']-e['t'])/BEAT if i+1<len(L) else 9;s.word(e['t']/BEAT,e['word'],v,d=n if n<3 else None,**o)
    def reads(s,b0,b1,k='harp',v=.3,oct_=0,weigh=0,**o):
        "the pins drop on a word: its note"
        for e in E('pins',b0,b1):
            u=v*(1 if not weigh else .30+1.9*e['a']**.75);s.p(k,e['t']/BEAT,[M(N[e['word']])+12*oct_],1.2,u,**o)
PENT=[62,64,66,69,71]
def pent(i):o,d=divmod(int(i),5);return PENT[d]+12*o
def leaves(c,b0,b1,v0=.34,v1=.14,hi=13,lo=1,rate=4,scale=pent,ks=(('harp',1.),('vib',.7))):
    "falling cards: a broken line that sinks, first thick and then thin"
    n=int(round((b1-b0)*rate));fig=[0,-1,-3,-2,-4,-2]
    for i in range(n):
        u=i/n
        if u>.6 and i%2 and i%6!=1:continue
        x=scale(int(round(hi+(lo-hi)*u))+fig[i%6]);v=(v0+(v1-v0)*u)*(1.15 if i%6==0 else .85+.1*(i%2));k,g=ks[(i//3)%len(ks)];c.p(k,b0+i/rate,[x],1.5,v*g)
        if i%4==0:c.p('bell',b0+i/rate,[max(79,x+12)],1,v*.55)
ISH=[.2812,.2825,-.2753,.0970,-.1394,-.2351,-.0972,.0216,-.1918,-.8580,.5393,-.3633,-.0248]
steps13=lambda i:pent(round(5+6.5*ISH[i]))                                     # the thirteen steps of the tablet IS as heights
Y=ev.RD['main'][11]['y'];SC=['D4','E4','F#4','G4','A4','B4','C#5','D5','E5','F#5','G5','A5']      # twelve strings of the first wall: what gets through their catches
def pull(c,k,b,ch,v=.3,**o):c.p(k,b,ch,.6,v,**o)
# ---------------------------------------------------------------------------------------------------------------- the pieces
def c1(c):                                                                     # a question, an answer nobody can have, a hundred answers
    for b,x,v in((1.6,'E5',.30),(2.1,'D5',.26),(2.6,'F#5',.32),(3.35,'A5',.36),(4.1,'B5',.40)):c.p('up',b,x,4.5,v,rel=2.)
    c.p('harp',4.1,'E3',3,.24);c.strings([(4.6,'E4 B4'),(12.,'E4 B4')],.13,end=15.9,arc=[(4.6,.3),(9,1),(14,.9),(15.9,.5)],att=1.2);c.p('harp',8.5,'B3',2,.17);c.p('harp',12.5,'E3',2,.16)
    ws=[w('01b',x) for x in('Yes','you','can','see','steam','rising','from','the','tea')]
    for b,x in zip(ws,'D5 F#5 E5 F#5 A5 B5 A5 F#5 D5'.split()):c.p('vib',round(b*4)/4,x,2,.34);c.p('fluK',round(b*4)/4,[M(x)],.3,.16) if M(x)>=69 else None
    c.strings([(16,'D3 A3 F#4'),(19.25,'G3 B3 G4'),(21.25,'D3 A3 F#4')],.19,end=25.9,arc=[(16,.6),(18,1),(22,.9),(25.9,.45)],att=.35);c.roll('harp',16,'D3 A3 F#4',3,.26);c.roll('harp',19.25,'G3 D4 B4',2,.22);c.roll('harp',21.4,'D3 A3 D4',3,.24)
    b=w('01c','But');c.p('basP',b,'B1',2,.34);c.p('celP',b+1,'F#3',1.5,.26);c.strings([(b,'B2 F#3 D4'),(31.5,'G2 E3 B3'),(34,'E2 E3 B3')],.19,end=37.2,arc=[(b,.5),(29,1),(33,.9),(37.2,.3)]);c.tune('flu',29.,'F#4:1.5 E4:.5 D4:1.8 .:.7 E4:1 G4:1 F#4:2',.27);c.p('harp',31.5,'G2 E3',2,.2);c.p('harp',34,'E3 B3',2,.18)
    leaves(c,37.2,43.7,.36,.15,14,2,4);c.strings([(38.5,'A2 E3 C#4 G4')],.15,end=43.95,arc=[(38.5,.2),(42.8,1),(43.95,.7)],att=1.,rel=.3)
    B_=('D2','B1','G1','A1')
    for i,x in enumerate(B_):
        b=44+4*i;c.p('basP',b,x,1.2,.40);c.p('basP',b+2.5,[M(x)+7],.8,.27);c.p('celP',b+1.5,[M(x)+12],.7,.26)
        for q,g in((.5,.9),(1.5,1.),(3.,.9),(3.5,.7)):
            if b+q<59.6:c.p('vlaP',b+q,('F#4 A4','D4 F#4','D4 G4','E4 G4')[i],.4,.22*g)
    c.clock('harp',44,59.9,.19,arc=[(44,.8),(52,1.1),(59.9,.7)]);c.strings([(44,'D3 A3 F#4'),(48,'D3 B3 F#4'),(52,'D3 B3 G4'),(56,'E3 A3 G4')],.14,end=60.3,arc=[(44,.5),(50,1),(56,1),(60.3,.6)])
    c.p('vib',round(w('02a','hot')*2)/2,'A5',2,.32);c.p('vib',round(w('02a','steam')*2)/2,'B5',2,.30)
    c.seq('bsnK',53.5,.5,'D3 D3 F#3 A3',.34,d=.3);c.p('bsnN',55.5,'B2',1.1,.28,att=.05)            # the man blows on it
    c.seq('clarK',58.5,.25,'E4 A4 C#5 E5',.34,d=.22);c.m.leg('clar',[(c.T(59.5),.5*BEAT,'G5'),(c.T(60),.9*BEAT,'E5')],.32,att=.03)   # the cat's tongue
    c.strings([(61.9,'E3 B3 D4 G4'),(66,'A2 A3 D4 G4')],.20,end=76.3,arc=[(61.9,.4),(64,1),(68.5,.8),(71.7,.55),(76.3,.25)],rel=.5);c.roll('harp',62,'E3 B3 G4',3,.22);c.p('up',62.,'B4',2,.18);c.p('up',64.,'G4',2,.16);c.p('up',66,'E4 A4',2,.18);c.p('basP',66,'A1',2,.24)
    c.p('up',69.75,'A5',2,.27,rel=1.5);c.p('up',70.15,'B5',4,.34,rel=2.)
def c2(c):                                                                     # numbers too fast to follow; lamps; the title; the parts one by one
    b0=(ev.w('03a','numbers')-.35)/BEAT;b0=round(b0*4)/4;i=0;b=b0
    while b<81.5:                                                              # a machine that nobody could follow
        u=(b-b0)/(81.5-b0);base=62+int((b-b0));c.p('mar',b,[base+[12,7,13,7,15,7,13,8][i%8]],.15,.17+.24*u);c.p('xyl',b,[base+[24,19,25,19,27,19,25,20][i%8]],.1,.08+.14*u) if i%2==0 or u>.5 else None;b+=.25 if u<.45 else .125;i+=1
    for k,x,v in(('vlnT','A4',.2),('vlnT','Bb4',.2),('vlaT','Eb4',.2),('celT','A2',.24)):c.m.n(k,c.T(b0),x,(81.5-b0)*BEAT,v*1.3,att=.8,rel=.06,swell=[(0,.15),(.6,.6),(1,1.3)])
    L=[('D2',.42),('A2',.36),('F#3',.34),('A3',.34),('D4',.36),('E4',.36)]
    for i,(x,v) in enumerate(L):c.p('basP' if i<1 else 'celP',82+i,x,2,v);c.p('harp',82+i,[M(x)+12],3,.22+.03*i)
    for i,x in enumerate(('D2','A2','F#3','A3','D4','E4','A4')):b=82+min(i,5)+(i==6)*.5;c.strings([(b,x)],.20+.012*i,end=87.05,arc=[(b,.4),(86,1),(87.05,1.25)],att=.3,rel=.25)
    ml=[(87,'E5'),(87.5,'D5'),(88,'F#5'),(88.5,'A5'),(89,'B5'),(90,'G5'),(90.5,'B5'),(91,'D6'),(91.5,'D5'),(92,'F#5'),(92.5,'E5'),(93,'A5'),(93.5,'D5')]
    for i,(b,x) in enumerate(ml):
        g=1.12 if b in(87,89,91,93.5) else .92;c.p('vib',b,x,2,.42*g);c.p('harp',b,[M(x),M(x)-12],2,.36*g);c.p('bell',b,[M(x)+12],1.5,.30*g);c.p('vlnP',b,[M(x)-12],.6,.34*g)
    c.m.leg('vlnA',[(c.T(b),((ml[i+1][0] if i+1<len(ml) else 96.5)-b)*BEAT,x) for i,(b,x) in enumerate(ml)],.36,arc=((0,.8),(.45,1.1),(.72,1.),(1,.35)),att=.06,xf=.09,rel=1.)
    c.strings([(87,'D2 A2 F#3 D4 A4'),(89,'B1 B2 F#3 D4 F#4'),(90,'G1 G2 B3 D4 G4'),(91.5,'A1 A2 F#3 D4 F#4'),(92.5,'A1 A2 G3 C#4 E4'),(93.5,'D2 A2 F#3 D4 F#4')],.30,end=98,arc=[(87,.8),(90,1.1),(93.5,1),(95,.6),(98,.35)],att=.12)
    c.tune('horn',87,'A3:2 B3:1 D4:1.5 D4:1 C#4:1 D4:2.6',.34,att=.08)
    for b,x in((87,'D2'),(89,'B1'),(90,'G1'),(91.5,'A1'),(92.5,'A1'),(93.5,'D2')):c.p('basP',b,x,1.4,.46)
    # the machine, part by part
    c.clock('harp',94,112,.17,arc=[(94,.5),(100,1),(112,1.1)]);c.clock('vlaP',98,112,.17,-1,arc=[(98,.6),(108,1.1)]);c.strings([(98,'B2 F#3 D4 A4'),(102,'G2 D3 B3 F#4'),(106,'G2 E3 B3 E4')],.15,end=109,arc=[(98,.8),(104,1.),(109,.8)],rel=.6)
    for b,x in((94,'D2'),(98,'B1'),(102,'G1'),(106,'E2')):c.p('basP',b,x,1.2,.38);c.p('celP',b+1.5,[M(x)+12],.7,.26);c.p('basP',b+2.5,[M(x)+7],.8,.28) if b<106 else None
    c.p('vib',round(w('03b','too')*2)/2,'B5',2,.3)
    for i,b in enumerate(np.arange(104,108.4,.25)):c.p('mar',b,['D5','A4','F#5','A4'][i%4] if b<106 else ['E5','B4','G5','B4'][i%4],.25,.26*(1.1 if i%4==0 else .8))           # toothed wheels
    c.seq('vlnP',105.5,.25,'D5 E5 F#5 A5',.36);[c.p('harp',106.5+i*.09,[pent(i-1)],2,.16+.012*i) for i in range(15)]                                            # pulleys, string
    c.m.leg('celA',[(c.T(108.75+.5*i),.5*BEAT,x) for i,x in enumerate('D3 C#3 B2 A2 G2 F#2 E2'.split())]+[(c.T(112.25),.3*BEAT,'D2')],.40,arc=((0,.7),(.5,1.),(1,.9)),att=.1,xf=.1)       # the weight comes down
    for i,x in enumerate('D2 . B1 . G1 F#1 E1'.split()):c.p('basP',108.75+.5*i,x,.6,.40)
    P=[(112.5,'D2 A2 F#3 D4 A4'),(116.5,'B1 A2 F#3 D4 F#4'),(120.5,'G1 B2 G3 D4 G4'),(124.5,'A1 A2 G3 D4 E4'),(126.75,'A1 A2 G3 C#4 E4'),(128.5,'D2 A2 F#3 D4 F#4')]
    c.strings(P,.22,end=131.3,arc=[(112.5,.7),(118,1),(124.5,1.05),(128.5,1.2),(129.6,.8),(131.3,.2)],att=.25,rel=.6);c.clock('harp',112.5,128.4,.18,arc=[(112.5,.9),(121,1.15),(128,.9)]);c.clock('vlaP',112.5,128.4,.16,-1)
    for b,ch in P[:-1]:x=ch.split()[0];c.p('basP',b,x,1.4,.40);c.p('basP',b+1.5,[M(x)+7],.8,.26) if b<126 else None;c.p('basP',b+2.5,[M(x)+12],.8,.26) if b<124 else None
    c.tune('clar',113.5,'E5:1.5 D5:.5 F#5:1.5 A5:3 .:.5 B5:2 A5:1 F#5:1 G5:2.5 .:.5 F#5:1 E5:1 D5:1',.27)
    c.roll('harp',128.5,'D3 A3 D4 F#4 A4 D5',3,.34);c.p('horn',128.5,'D3 A3 F#4',1.8,.36,att=.1);c.p('basP',128.5,'D2',2,.44);c.p('vib',128.5,'D5',2,.28)
    # it isn't large
    c.p('up',130.6,'D4 A4',3,.20);b=w('03c','The');e=w('03c','them',1,1);c.strings([(b-.3,'F1 F2 C3 F3 Ab3')],.36,end=e+.1,arc=[(b-.3,.15),(b+3,.9),(e-.3,1.1),(e+.1,.5)],att=1.2,rel=.35,ks=['basA','celA','celA','vlaA','vlaA']);c.p('horn',b+1,'C3 F3',e-b-1,.3,att=.7,rel=.3,swell=[(0,.3),(.8,1),(1,.7)])
    b=round(w('03c','seven')*2)/2;c.seq('harp',b,.5,'A4 D5 F#5',.28,d=2);b=round(w('03c','twenty-four')*2)/2;c.seq('harp',b,.5,'B4 E5',.26,d=2);c.p('vib',b+.5,'E5',2,.22);c.strings([(139,'D3 A3 E4')],.11,end=146,arc=[(139,.3),(142,1),(146,.9)],att=1.)
    P=((145.9,'D3 A3 D4 F#4'),(146.9,'E3 B3 E4 G4'),(147.9,'F#3 A3 F#4 A4'),(148.9,'G3 B3 G4 B4'),(149.9,'A3 D4 A4 D5'),(150.9,'A3 E4 A4 C#5'),(152,'D3 F#4 A4 D5'))
    c.strings(list(P),.22,end=157.6,arc=[(145.9,.55),(150.9,1.15),(152,1.15),(154,.6),(157.6,.15)],att=.3,rel=1.2)
    for (b,ch),x in zip(P,'D5 E5 F#5 A5 B5 C#6 D6'.split()):c.roll('harp',b,ch,2,.24);c.p('vib',b,x,1. if b<152 else 3,.26+.01*(b-146),**(dict(rel=.3) if b<152 else {}));c.p('bell',b,[M(x)+12],1,.13)
    c.p('basP',152,'D2',2,.4)
def c3(c):                                                                     # five tablets drop; that is the tune
    c.strings([(157.8,'D2 D3 A3')],.13,end=180,arc=[(157.8,.3),(162,1),(168,.8),(174,.8),(178,1),(180,.8)],att=1.5)
    for i,b in enumerate(np.arange(158,169.4,.5)):
        if i%4!=3:c.p('vlaP',b,'D4' if i%2==0 else 'A3',.3,(.15 if i%4==0 else .10)*(1-.35*(b>167)))
    c.p('basP',161,'D2',1.5,.24);c.p('basP',165,'D2',1.5,.24);c.lands(168,178,.47);c.strings([(175,'F#4 A4')],.12,end=180,arc=[(175,.3),(177,1),(180,.6)],att=.8)
def c4(c):                                                                     # one word after another
    c.reads(180,185.4,'harp',.30);c.reads(180,185.4,'vlaP',.24,-1);c.strings([(180,'D3 A3 D4 F#4'),(185.5,'E3 A3 C#4 G4'),(188.5,'G2 D3 B3 G4')],.17,end=192.6,arc=[(180,.7),(185.5,.8),(188.3,1.15),(189,1.),(192.6,.6)])
    c.seq('vlaK',185.5,.5,'A3 D4 E4 G4 A4 B4',.32,arc=(.6,.9,1.2),d=.35);c.seq('vlnP',186.5,.5,'E5 G5 A5 B5',.28,arc=(.7,1,1.2));c.p('basP',188.5,'G1',2,.40);c.roll('harp',188.5,'G3 D4 B4',2,.28);c.lands(190,199,.45)
    c.reads(192.3,196.6,'harp',.30);c.reads(192.3,196.6,'vlaP',.25,-1);c.strings([(192.6,'A2 E3 C#4 G4'),(198,'B2 G3 D4 G4')],.17,end=202.6,arc=[(192.6,.7),(197.5,1.1),(200,.7),(202.6,.25)]);c.p('basP',192.5,'A1',1.5,.32);c.p('basP',198,'B1',1.5,.34)
    c.p('bsnK',201.75,'G2',.2,.34);c.p('bsnK',202.,'B2',.2,.30);c.p('clarK',202.25,'D4',.2,.32)                    # to everybody
    q=[(L0('04c')*BEAT+.1+i*(ev.LN['04c']['t1']-ev.LN['04c']['t0']-.5)/8)/BEAT for i in range(9)]
    for b,x in zip(q,'D5 F#5 E5 F#5 A5 B5 A5 F#5 D5'.split()):c.p('vib',round(b*2)/2,x,2,.29);c.p('harp',round(b*2)/2,[M(x)-12],1.5,.17)
    c.strings([(203,'D3 A3 F#4'),(207,'G2 B3 G4'),(210.25,'D3 A3 F#4')],.15,end=212.8,arc=[(203,.5),(207,1),(212.8,.6)]);c.p('basP',203,'D2',1.5,.28);c.p('basP',207,'G1',1.5,.28);c.p('basP',210.5,'D2',1.5,.28)
    c.lands(211,217.2,.45);c.strings([(212.8,'D3 A3 D4 F#4'),(216.5,'A2 A3 D4 G4')],.17,end=225.5,arc=[(212.8,.6),(216.5,1.),(219,.8),(222,.75),(225.5,.3)],rel=1.2);c.p('basP',216.5,'A1',2,.34)
    for i,b in enumerate(np.arange(218.5,223.6,1)):c.p('vlaP',b,'A3' if i%2 else 'D4',.4,.2-.02*i)
def c5(c):                                                                     # thirteen numbers; how well a word fits; the wheel is lifted
    c.p('glass',225,'E5',3,.26);c.strings([(225.5,'E3 B3 E4')],.13,end=234,arc=[(225.5,.3),(229,1),(234,.8)],att=1.);b=round((w('05a','high')-.1)*2)/2;c.seq('harp',b-.5,.5,'A4 D5 A5',.28,d=2);c.p('flu',b+.5,'A5',1.6,.2,att=.1)
    g=round((ev.w('05a','thirteen')+.05)/.15625)*.25
    for i in range(13):x=steps13(i);v=.28+.12*(ISH[i]>.2);c.p('harp',g+i/6,[x],2,v);c.p('vib',g+i/6,[x+12],1.5,v*.55)
    P=[(234.5,'D3 A3 E4'),(240,'B2 F#3 D4'),(244,'G2 D3 B3'),(248,'E2 E3 G3')];c.strings(P,.17,end=252.2,arc=[(234.5,.4),(240,.8),(246,1.1),(250,.9),(252.2,.5)],att=.9)
    for j,(b,k,o,v) in enumerate(((237.5,'harp',0,.22),(244,'harp',0,.22),(244.25,'vib',12,.18),(245.,'vlnP',0,.18),(245.75,'harp',12,.14),(246.5,'up',0,.14))):
        for i in range(13):
            if b+i*.5<250.6:c.p(k,b+i*.5,[steps13(i)+o],1.5,v*(1.15 if ISH[i]>.2 else .9)*wave(b+i*.5,6.5,.15))
    b=round(w('06a','is',2)*2)/2;c.p('vib',b,'E5',2,.36);c.p('harp',b,'E4',2,.26);b=round(w('06a','what')*2)/2;c.m.leg('clar',[(c.T(b-.5),.5*BEAT,'E4'),(c.T(b),1.3*BEAT,'B4')],.30,att=.05);c.strings([(252.5,'E3 B3 D4')],.14,end=260.3,arc=[(252.5,.5),(256,1),(260.3,.5)])
    c.seq('harp',260.5,.5,'E4 D4 F#4 A4 B4',.30,d=2.5);c.seq('vlaP',260.5,.5,'E4 D4 F#4 A4 B4',.2);P=[(260.5,'D3 A3 F#4'),(266,'B2 A3 D4'),(268.5,'G2 G3 D4'),(271,'D3 A3 D4'),(277,'B2 F#3 D4'),(282,'D3 A3 F#4'),(285,'D3 A3 A4')];c.strings(P,.16,end=289.2,arc=[(260.5,.6),(263,1),(268,.8),(273,.75),(279,.7),(282,.8),(285,1.05),(289.2,.8)]);c.p('celP',266,'B2',1.5,.26);c.p('celP',268.5,'G2',1.5,.26);c.p('celP',271,'D2',1.5,.28)
    c.reads(271,279,'harp',.32);c.reads(271,279,'vlaP',.26,-1);c.clock('vlaP',273,288.6,.13,0,arc=[(273,.6),(279,1.1),(288.6,.8)])
    # the voice waits: THE has gone past, then TEA, then HOT, each as loud as it fits, and the chord grows by the note of the word
    c.reads(279,289,'vib',.44,weigh=1);c.reads(279,289,'harp',.44,-1,weigh=1);c.p('basP',282,'D2',1.5,.24);c.p('basP',285,'D2',2,.36);c.roll('harp',285.04,'D3 A3 D4 F#4',2.5,.22)
    c.at(10)
    c.reads(279,285.9,'vib',.40,weigh=1);c.reads(279,285.9,'harp',.40,-1,weigh=1);c.strings([(279.2,'E3 A3 D4'),(282.5,'E3 B3 E4')],.17,end=286.3,arc=[(279.2,.6),(286,1.15)],rel=.4)
    b=w('06c','The');c.p('celP',b,'D3',.4,.34,cut=700);b=w('06c','Hot');c.word(b,'HOT',.46);b2=w('06c','tea');c.word(b2,'TEA',.46);c.strings([(b,'D3 A3 D4'),(b2,'D3 A3 F#4')],.21,end=295,arc=[(b,.4),(b2,.9),(295,1.)],att=.5,rel=.5)
    c.at(12)                                                                   # the second chord and the long B last two beats more: the ride down the shaft
    P=[(292.7,'D2 A2 F#3 D4'),(296.5,'B1 A2 F#3 D4'),(302.5,'G1 B2 G3 D4'),(306.5,'A1 A2 G3 D4'),(309,'F#2 A2 A3 D4'),(312,'G2 B2 B3 D4'),(315,'A2 E3 G3 C#4'),(317.5,'D2 A2 F#3 D4')]
    HP=['D4 A4 D5 F#5','D4 A4 B4 F#5','D4 G4 B4 F#5','E4 A4 D5 E5','D4 A4 D5 F#5','D4 G4 B4 D5','E4 A4 C#5 G5','D4 A4 D5 F#5']
    c.strings(P,.23,end=320.35,arc=[(292.7,.6),(302.5,1.),(309,1.05),(313.5,1.2),(317.5,1.),(320.35,.95)],rel=.07)
    for j,(b,ch) in enumerate(P):
        e=P[j+1][0] if j+1<len(P) else 320.3
        c.p('basP',b,ch.split()[0],1.6,.30);c.p('basP',b+4,ch.split()[0],1.6,.26) if e-b>5 else None;n=int((e-b)*2)
        for i in range(n):c.p('harp',b+i*.5,HP[j].split()[[0,1,2,3,2,1][i%6]],1.4,.21*wave(b+i*.5,6,.18),**(dict(rel=.05) if j==len(P)-1 else {}))
    c.tune('vlnS',294,'E5:1.5 D5:1 F#5:2 A5:1.5 B5:5 .:.5 A5:1 F#5:1.5 E5:1.5 F#5:2 D5:1 B5:2 A5:1 G5:1 E5:1.5',.36,arc=((0,.8),(.5,1.),(1,.85)));c.m.leg('vlnS',[(c.T(317.5),2.85*BEAT,'D5')],.33,rel=.06)
    # nothing gets through
    for i,e in enumerate(E('idx',322.2,328.4)):c.p('basP',e['t']/BEAT,'D2',.2,.30,cut=320,rel=.05,send=.3);c.p('up',e['t']/BEAT,'D2',.15,.16,cut=260,rel=.04,send=.3) if i%2==0 else None
    c.lands(328,339.4,.40)
    for b0,b1 in((330.5,333.7),(336.2,339.4)):
        for e in E('land',b0,b1):c.p('bsnK',e['t']/BEAT,[M(N[e['word']])-24],.3,.36);c.p('vlaP',e['t']/BEAT,[M(N[e['word']])-12],.3,.2)
    c.tune('clar',340.5,'B4:1 A4:1 E4:3.5',.27);c.strings([(340.5,'E3 G3 B3'),(343.5,'A2 E3 B3')],.14,end=349,arc=[(340.5,.3),(343.5,1),(346.5,.7),(349,.5)],rel=.3);c.p('celP',343.5,'A2',2,.26)
def c6(c):                                                                     # eight rods, two walls, twenty-four rods, the word
    b=E('put',346,350)[0]['t']/BEAT;c.roll('harp',b,'D3 A3 D4 F#4 A4 D5',3,.38);c.p('basP',b,'D2',2,.42)
    b1=round(w('07a','four'));b2=round(w('07a','four',2));c.strings([(b,'D2 A2 F#3 D4 A4'),(b1,'D2 A2 F#3 D4 F#4'),(b1+4,'B1 A2 F#3 D4 F#4'),(b1+8,'G1 B2 G3 D4 F#4')],.20,end=369,arc=[(b,1.),(b+2,.7),(b1+4,.8),(366,1.),(369,.4)],att=.1)
    g1,g2=['D4','F#4','A4','B4'],['E5','D5','A4','E4']
    for b in range(b1,368,4):
        c.seq('harp',b,.5,g1,.31,d=1.2,pan=-.5);c.seq('celP',b,.5,[M(x)-12 for x in g1],.22,pan=-.5)
        if b+2>=b2:c.seq('vib',b+2,.5,g2,.28,d=1.2,pan=.4);c.seq('clarK',b+2,.5,g2,.22,d=.3,pan=.4)
        if b>=360:c.seq('vlnP',b+2.25,.5,g2,.2,pan=.4);c.seq('vlaP',b+.25,.5,g1,.2,pan=-.4)
    for b,x in((b1,'D2'),(b1+4,'B1'),(b1+8,'G1'),(b1+12,'D2')):
        if b<367:c.p('basP',b,x,1.5,.38);c.p('basP',b+2.5,[M(x)+7],1,.26)
    # as far as the rod; half as far: the bassoon is the rod, the harp the string
    S8=['D','E','F#','G','A','B','C#','D'];sc=lambda o:[x+str(o+(1 if i>=6 else 0)) for i,x in enumerate(S8)]
    def rod(b0,b1,v=.30):d=(b1-b0)/8;c.m.leg('bsn',[(c.T(b0+i*d),d*BEAT*(1 if i<7 else 1.6),x) for i,x in enumerate(sc(2))],v,arc=((0,.7),(.85,1.),(1,.7)),att=.04,xf=.05)
    def cord(b0,b1,n,v=.30):
        d=(b1-b0)/8
        for i in range(n):
            j=i*7/(n-1);x=sc(4)[i];c.p('harp',b0+j*d,x,d*1.2 if i<n-1 else 2,v*(.8+.3*i/(n-1)),**(dict(rel=.2) if i<n-1 else {}));c.p('vlaP',b0+j*d,x,.4,v*.6)
    a0=L0('07b');c.strings([(369,'D3 A3 D4'),(377,'D3 A3 E4'),(384,'D3 A3 F#4')],.12,end=387,arc=[(369,.6),(380,1),(387,.7)]);rod(a0-.1,w('07b','lever')+.1,.26)
    f=w('07b','it')-.2;g_=w('07b','far')+.3;rod(f,g_);cord(f,g_,8);c.p('vib',g_,'D5',2,.32);f=w('07b','it',2)-.2;g_=w('07b','far',2)+.3;rod(f,g_);cord(f,g_,5);c.p('vib',g_,'A4',2,.32);b=round(w('07b','multiplying')*2)/2;c.p('harp',b,'A4',1,.28);c.roll('harp',b+.5,'A3 D4 F#4',2,.28);c.p('basP',b+.5,'D2',1.5,.32)
    b=round(w('07b','string'));CH=['D3','A3','D4','E4','F#4','A4','B4','D5']
    for i,x in enumerate(CH):c.p('harp',b+.5*i,x,4,.30);c.p('vlaP' if i<5 else 'vlnP',b+.5*i,x,.6,.26);c.strings([(b+.5*i,x)],.17,end=396.6,arc=[(b+.5*i,.5),(394,1.1),(396.6,.9)],att=.2,rel=.3)
    c.p('basP',b+4,'D2',2,.42);c.p('basP',b+6,'A1',1,.32)
    # nearly all a language model does: the same figure in more and more hands
    P=[(396.5,'D2 A2 F#3 D4 A4'),(400.5,'B1 A2 F#3 D4 B4'),(404.5,'G1 B2 G3 D4 B4'),(408.5,'A1 C#3 G3 E4 C#5'),(410.75,'Bb1 D3 Bb3 F4 D5')]
    c.strings(P,.23,end=412.45,arc=[(396.5,.55),(404.5,.85),(408.5,1.15),(411.9,1.5),(412.45,1.3)],rel=.12,att=.3)
    for j,(b,ch) in enumerate(P):
        e=P[j+1][0] if j+1<len(P) else 412.4;x=ch.split()[0];c.p('basP',b,x,1.4,.42+.02*j);c.p('basP',b+1.5,[M(x)+12],.6,.28);c.p('basP',b+2.5,[M(x)+7],.6,.28) if e-b>3 else None;ns=Q if j<4 else ['F5','D5','G5','Bb5','C6']
        c.clock('vlaK',b,e,.24+.02*j,-1,ns=ns,arc=[(396.5,.8),(412,1.3)])
        if j>=1:c.clock('harp',b,e,.24,ph=2,ns=ns,arc=[(400,.7),(412,1.3)])
        if j>=2:c.clock('mar',b,e,.24,ph=0,st=.25,ns=ns,arc=[(404,.6),(412,1.3)]);c.clock('vlnK',b,e,.26,ph=1,ns=ns,arc=[(404,.6),(412,1.3)])
        if j>=3:c.clock('vlnK',b,e,.26,st=.25,ph=3,ns=ns,arc=[(408,.6),(412,1.3)]);c.clock('bell',b,e,.2,1,st=.5,ph=1,ns=ns)
    c.tune('horn',404.5,'D4:2 G4:2 A4:2.25 Bb4:1.6',.36,arc=((0,.6),(.8,1.15),(1,1.1)),rel=.12);c.p('basP',412.75,'D2',2,.42);c.roll('harp',412.75,'D3 A3 D4 F#4',2.5,.30)
    # twelve strings; four of them are silent
    P=[(413.5,'D3 A3 F#4'),(417,'B2 A3 F#4'),(420,'G2 B3 G4'),(423,'A2 A3 E4'),(426,'D3 A3 F#4'),(429,'E3 B3 G4'),(432,'F#3 A3 A4'),(434.5,'G3 B3 B4'),(436.5,'A2 A3 E4')];c.strings(P,.17,end=452,arc=[(413.5,.5),(420,.8),(426,.9),(434.5,1.2),(437,.9),(445,.8),(452,1.)])
    for b in np.arange(414,426,3):
        for i in range(12):
            if Y[i]>0:v=.17+.2*Y[i];c.p('vlnP' if i>4 else 'vlaP',b+i*.25,SC[i],.35,v);c.p('harp',b+i*.25,SC[i],1.,v*.7)
    for b,x in((414,'D2'),(417,'B1'),(420,'G1'),(423,'A1'),(426,'D2'),(429,'E2'),(432,'F#2'),(434.5,'G2')):c.p('basP',b,x,1.4,.36)
    c.p('vib',round(w('07d','neuron')*2)/2,'A5',2,.3)
    for b in np.arange(426,436,1.5):                                            # the second wall: twice as many
        for i in range(12):
            q=b+i*.125
            if q<436:x=M(SC[i])+(0 if int(b*2)%3 else 2);v=(.13+.17*Y[i]) if Y[i]>0 else 0;v*=.8+.5*(q-426)/10;(c.p('vlnK' if i>4 else 'vlaK',q,[x],.2,v),c.p('harp',q,[x],.5,v*.6) if i%2==0 else None) if v else None
    # every word has a rod
    c.p('basP',436.75,'A1',2,.36)
    for i in range(24):c.p('harp',437.25+i*.25,[pent(round(-3+i*.62))],1.5,.16+.006*i)
    b=round(w('07e','cheese')*2)/2;c.p('bsnN',b,'D3',1.2,.34,att=.05);c.p('basP',b,'D2',1,.32);b=round(w('07e','perhaps')*2)/2;c.p('vib',b,'F#5',2,.36);c.p('harp',b,'F#4',2,.28);b=round(w('07e','hot')*2)/2;c.p('vib',b,'A5',2.5,.42);c.p('harp',b,'A4 A5',2,.32);c.p('bell',b,'A6',1,.2)
    bt=E('touch',455,459)[0]['t']/BEAT
    for i,q in enumerate(np.arange(451.5,bt-.1,.5)):c.p('vlaK',q,'A3 D4' if i%2 else 'A3 E4',.3,.22+.018*i);c.p('basP',q,'A1',.4,.2+.014*i)
    c.strings([(452,'A2 E3 D4 G4')],.17,end=bt+.02,arc=[(452,.8),(bt-.4,1.35),(bt+.02,1.2)],rel=.12,att=.2)
    c.roll('harp',bt,'D3 A3 D4 F#4 A4 D5',3,.42);c.strings([(bt,'D2 A2 F#3 D4 A4'),(462,'D2 A2 F#3 D4 F#4')],.27,end=466.7,arc=[(bt,1.1),(459,.75),(463,.6),(466.7,.55)],att=.06,rel=.4);c.p('basP',bt,'D2',2,.48);c.lands(460,466,.46);c.reads(462,464.2,'harp',.28)
    # ... and there's your answer
    for i,x in enumerate(A):b=466.5+i*.5;c.p('vib',b,x,2,.40);c.p('harp',b,[M(x),M(x)-12],2,.32);c.p('bell',b,[M(x)+12 if M(x)<80 else M(x)],1,.24);c.p('vlnP',b,[M(x)-12],.5,.26)
    c.strings([(466.5,'G2 D3 B3 G4'),(468,'A2 D3 A3 F#4'),(469,'A2 C#3 A3 E4'),(470,'D2 D3 A3 F#4')],.24,end=473,arc=[(466.5,.8),(469,1.05),(470.5,1.),(473,.25)],att=.1);[c.p('basP',b,x,1.,.40) for b,x in((466.5,'G1'),(468,'A1'),(469,'A1'),(470,'D2'))]
def c7(c):                                                                     # where it says that: nowhere. Training
    c.tune('clar',473,'D4:1 F#4:1 E4:1 A4:2.4',.27);c.p('celP',w('08a','Nowhere'),'D2',1.5,.32);c.strings([(478.3,'E3 B3 D4 G4'),(482.3,'C#3 A3 D4 G4')],.15,end=487.2,arc=[(478.3,.3),(481,1),(484,.95),(487.2,.45)],att=.9)
    for b,x,v in((479,'B4',.24),(479.5,'E5',.24),(481.5,'D5',.22),(483.5,'F#4',.22),(484,'A4',.22),(485.5,'E5',.20)):c.p('up',b,x,3,v,rel=1.)
    r=np.random.default_rng(4)
    for e in E('slide',487,501):
        b=e['t']/BEAT
        for i in range(9):c.p('harp',b+i*.11,[M('A5')-[0,2,3,5,7,8,10,12,14][i]] if e['t']<310 else [M('F#5')-[0,2,4,5,7,9,11,12,14][i]],1.2,.27-.012*i)
        c.p('basP',b+1.1,'G1' if e['t']<310 else 'D2',1.5,.3)
    q=[e['t']/BEAT for e in E('pick',491,496)];q=sorted(set(round(b*8)/8 for b in q))
    for i,b in enumerate(q):c.p('mar',b,[74+[0,1,-2,3,-1,4,-4,2][i%8]],.25,.30);c.p('vlnP',b,[74+[0,1,-2,3,-1,4,-4,2][(i+3)%8]],.25,.2)
    c.p('vib',round(w('08b','none')*2)/2,'D5',2.5,.28);c.p('vib',round(w('08b','tea')*2)/2,'F#5',3,.30);c.strings([(498,'B2 F#3 D4')],.12,end=506,arc=[(498,.3),(501,1),(506,.4)],att=.8)
    b=506.5
    while b<513.3:k=['celP','vlaP','vlnP','mar'][r.integers(4)];lo,hi={'celP':(40,62),'vlaP':(52,74),'vlnP':(62,84),'mar':(55,80)}[k];c.p(k,b,[int(r.integers(lo,hi))],.3,float(r.uniform(.2,.38)));b+=float(r.choice([.25,.5,.5,.75]))          # random places
    for e in E('land',513,521):c.word(e['t']/BEAT,'ROUND',.36);c.p('bsnK',e['t']/BEAT,'A2',.2,.36);c.p('vlaP',e['t']/BEAT,'A3',.3,.22)
    # the last word is covered; it guesses
    c.strings([(523.7,'D3 A3 E4')],.12,end=531.3,arc=[(523.7,.4),(527,1),(531.3,.6)],att=.8)
    for b,x in((525,'E5'),(525.5,'D5'),(526,'F#5'),(526.5,'A5')):c.p('up',b,x,2,.28);c.p('vlaP',b,[M(x)-12],.4,.24)
    b=round(w('08c2','guess')*2)/2;c.p('bsnK',b,'Bb2',.3,.38);c.p('vlaP',b,'C4',.4,.28);c.p('up',b,'C5',1,.2)
    off=[(5,-3,6,-4,3),(4,-3,5,-3,3),(3,-2,4,-3,2),(3,-2,3,-2,2),(2,-2,3,-1,2),(2,-1,2,-1,1),(1,-1,2,-1,1),(1,0,1,-1,1),(1,0,1,0,0)];bs=sorted([e['t']/BEAT for e in E('round',531,541)]+[e['t']/BEAT for e in E('cut',535,539.3)][::2])
    for j,b in enumerate(bs):
        o=off[min(j,len(off)-1)]
        for i,x in enumerate(Q):c.p('vlaK' if i<3 else 'vlnK',b+i*.125,[M(x)-12+o[i]],.2,.28);c.p('mar',b+i*.125,[M(x)+o[i]],.2,.2)
        c.p('basP',b,['D2','C2','D2','Bb1','D2','C2','D2','A1'][j%8],.6,.32)
    c.strings([(531.5,'D3 Ab3 C4'),(536,'D3 A3 C4'),(539.5,'D3 A3 D4')],.12,end=542.3,arc=[(531.5,.5),(539,1),(542.3,.8)])
    def run(b0,b1,k0,k1,v=.24):
        "many rounds one after another: the disorder grows less"
        b=b0;i=0
        while b<b1-.1:
            u=k0+(k1-k0)*(b-b0)/(b1-b0);z=(b-b0)/(b1-b0);x=pent(round(1+7*z)+[0,2,1,3][i%4])+int(round(r.normal(0,2.6*(1-u))));c.p('vlaK' if x<69 else 'vlnK',b,[x],.2,v*(.8+.4*z));c.p('mar',b,[x+12],.2,v*.6*(.8+.4*z)) if i%2==0 else None;b+=.125;i+=1
    run(542.3,545.6,0,.25);run(553,554.9,.3,.55);run(558.4,560.2,.6,.8);c.lands(546,563.8,.42)
    for e in E('land',546,553):
        if e['word'] in('GREAT','THE'):c.p('bsnK',e['t']/BEAT,[M(N[e['word']])-24],.3,.3)
    c.strings([(546.5,'G2 D3 B3')],.14,end=552.8,arc=[(546.5,.7),(552.8,.7)],att=.2);c.strings([(555.75,'E3 G3 C#4')],.14,end=558.3,att=.2);c.strings([(561,'D3 A3 F#4'),(562.5,'D3 A3 F#4')],.18,end=564.2,att=.2)
    run(564,566.4,.85,1.,.28);b=566.4;leaves(c,b,571,.38,.18,14,4,5)
    P=[(b,'G1 D3 B3 D4 B4'),(568.5,'A1 E3 C#4 E4 A4'),(570,'D2 D3 A3 F#4 A4'),(572.5,'B1 D3 A3 F#4 D5'),(576,'G1 D3 B3 F#4 D5'),(580.3,'A1 E3 A3 G4 D5')];e=E('clamped',578,586)[0]['t']/BEAT
    c.strings(P,.25,end=e,arc=[(b,1.),(570,1.1),(572,.75),(576,.95),(581,1.2),(e,1.35)],att=.12,rel=.045);[c.p('basP',b_,x,2,.42) for b_,x in((b,'G1'),(568.5,'A1'),(570,'D2'),(572.5,'B1'),(576,'G1'),(580.3,'A1'))]
    c.tune('vlnA',570.5,'A5:2 F#5:2 B5:3.5 A5:2',.24,arc=((0,.6),(.6,1.),(1,.7)),xf=.14,rel=.2);c.clock('harp',572.5,e,.18,arc=[(572.5,.7),(e,1.3)],rel=.06)
    c.p('basP',e,'D1',.3,.5,cut=700,rel=.05);c.p('up',e,'D1 D2',.2,.3,cut=500,rel=.05)
    for j,b in enumerate((583.5,585.5,587.5)):                                    # all night the same
        for i,x in enumerate(A):c.m.n('bell',c.T(b+i*.25),M(x)+12,.5,.20,hum=0);c.m.n('harp',c.T(b+i*.25),x,.5,.22,hum=0);c.m.n('mar',c.T(b+i*.25),M(x)-12,.25,.17,hum=0)
def c8(c):                                                                     # the tallest rod three times; then warm tea
    for b in [e['t']/BEAT for e in E('touch',589,597)]:
        for i,x in enumerate(('D5','F#5','E5','A5')):c.m.n('harp',c.T(b-1.5+i*.5),x,.8,.34,hum=0);c.m.n('vlaP',c.T(b-1.5+i*.5),M(x)-12,.3,.28,hum=0)
        c.m.n('basP',c.T(b),'D2',.8,.38,hum=0);c.m.n('vib',c.T(b),'A5',1.4,.34,hum=0)
    b=round(w('09a','sixty-four')*2)/2;K=['harp','vib','clarK','vlnP','bell','up','mar','oboK'];c.strings([(597.5,'E3 B3 D4 G4')],.13,end=604.6,arc=[(597.5,.4),(601,1),(604.6,.5)],att=.6)
    for i,x in enumerate(('A5','C#6','B4','G5','E6','F#5','Bb4','D5','C#5','B5')):c.p(K[i%8],b+i*.5,x if K[i%8]!='clarK' else [M(x)],.6,.30)
    # a slow waltz that leans more the hotter the tea gets
    hot=lambda b:max(0.,min(1.,(b-w('09b','hotter'))/6)) if b<w('09b','Chatbots') else max(0.,.5-(b-w('09b','Chatbots'))/8)
    lean=lambda b:b+.12*hot(b)*math.sin(b*1.9);r=np.random.default_rng(11);H_=[('D2','F#3 A3'),('B1','F#3 B3'),('G1','G3 B3'),('A1','G3 C#4')];b=604.5;i=0
    ml='F#4 . E4 | D4 . A3 | B3 . D4 | E4 . . | F#4 A4 G4 | F#4 . D4 | E4 F#4 G4 | A4 . . | B4 . A4 | G4 . F#4 | G4 A4 Bb4 | B4 . . '.replace('|','').split()
    while b<622:
        x,ch=H_[i%4];h=hot(b);c.p('basP',lean(b),x,.9,.36);c.p('celP',lean(b),[M(x)+12],.8,.24)
        for q in(.5,1.):c.p('vlaP',lean(b+q),ch,.35,.22+.05*h,bend=float(r.normal(0,.28*h)))
        for q in range(3):
            y=ml[(i*3+q)%len(ml)]
            if y!='.' and b+q*.5<619.3:c.m.n('clar',c.T(lean(b+q*.5)),y,BEAT*(.5 if ml[(i*3+q+1)%len(ml)]!='.' else 1.),.29+.05*h,att=.05,bend=float(.5*h*math.sin(b*2.3+q)))
        b+=1.5;i+=1
    c.strings([(604.6,'D3 A3 F#4'),(607.5,'G2 B3 G4'),(610.5,'D3 A3 F#4'),(613.5,'G2 B3 G4'),(616.5,'A2 G3 E4')],.12,end=619.6,arc=[(604.6,.5),(610,1),(616,1.2),(619.6,.8)])
    for e in E('idx',612.4,619.2):c.p('mar',e['t']/BEAT+float(r.normal(0,.05)),[int(r.choice([74,76,78,81,83]))],.2,.22)
    bt=E('touch',621,624)[0]['t']/BEAT;c.seq('vlnP',619.5,.5,'A5 G#5 G5 F#5 F5 E5',.30,arc=(.8,1,1.2));c.seq('vlaP',619.75,.5,'E5 Eb5 D5 C#5 C5 B4',.22)
    c.roll('harp',bt,'D3 A3 F#4 C#5',2,.38);c.p('vib',bt,'C#6',3,.42);c.p('basP',bt,'D2',2,.42);c.strings([(bt,'D2 A2 F#3 C#4 A4')],.22,end=628,arc=[(bt,1.),(625,.7),(628,.3)],att=.08);c.lands(623,627,.44)
    for j,(b,x,ch,m_) in enumerate(((627.5,'G1','G3 B3','D4 . B3'),(629,'A1','G3 C#4','C#4 . E4'),(630.5,'D2','F#3 C#4','F#4 . .'),(632,'D2','F#3 A3','D4 . .'))):c.p('basP',b,x,1,.32);[c.p('vlaP',b+q,ch,.35,.2) for q in(.5,1.)];[c.p('clar',b+q*.5,y,.9,.24,att=.06) for q,y in enumerate(m_.split()) if y!='.']
    c.strings([(630.5,'D3 A3 F#4 C#5')],.13,end=636,arc=[(630.5,.4),(632.5,1),(636,.3)],att=.6)
def c9(c):                                                                     # a hole in the question
    c.strings([(635.5,'E3 B3 E4'),(641.5,'D3 A3 D4')],.15,end=649.5,arc=[(635.5,.4),(638.5,1),(643,.75),(649.5,.4)],att=.8);c.p('up',637,'E4 B4',3,.2);c.p('up',639.5,'D4',3,.18);c.lands(641,647,.47)
    b=round(w('10a',"tea's")*2)/2;c.p('vib',b,'F#5',3,.30,pan=-.7,send=1.8);c.p('glass',b,'F#5',3,.2,pan=-.7,send=1.8)           # the tea, over there on the table
    c.strings([(650.,'E3 G3 B3')],.13,end=657.7,arc=[(650,.3),(653,1),(657.7,.6)],att=.8)
    for x,n,y in(('is',1,'E5'),('the',5,'D5'),('hot',1,'A5')):c.p('up',w('10a',x,n),y,2.5,.27,rel=1.)
    c.lands(657,662.5,.46);c.strings([(657.75,'G2 D3 B3 G4'),(660,'A2 D3 A3 F#4'),(661,'A2 E3 A3 E4'),(661.75,'D2 A2 F#3 D4')],.20,end=665,arc=[(657.75,.8),(660.5,1.05),(662,1.),(665,.35)],att=.15);[c.p('basP',b,x,1.,.36) for b,x in((657.75,'G1'),(660,'A1'),(661,'A1'),(661.75,'D2'))]
    c.p('vib',round(w('10c','the')*2)/2,'D5',2,.32);c.clock('vlaP',664,675.2,.18,-1,arc=[(664,.7),(675,1.25)]);c.clock('harp',668,675.2,.17,arc=[(668,.6),(675,1.2)]);[c.p('basP',b,x,1.4,.34) for b,x in((664,'D2'),(668,'B1'),(672,'A1'),(674,'A1'))]
    c.strings([(665,'D3 A3 F#4'),(668,'B2 A3 F#4'),(672,'A2 A3 E4')],.15,end=675.6,arc=[(665,.6),(672,.9),(675.6,1.35)],att=.4,rel=.1)
    bt=E('touch',674,678)[0]['t']/BEAT;c.roll('harp',bt,'D3 A3 D4 F#4',2.5,.36);c.p('vib',bt,'F#5',3,.38);c.p('basP',bt,'D2',2,.42);c.strings([(bt,'D2 A2 F#3 D4 F#4')],.21,end=682,arc=[(bt,1.),(678,.6),(682,.25)],att=.08)
    mn=lambda i:[59,62,64,66,69][int(i)%5]+12*(int(i)//5);leaves(c,680.9,687,.34,.15,13,2,4,scale=mn);c.strings([(682,'B2 F#3 D4'),(688,'B2 F#3 D4')],.15,end=698.2,arc=[(682,.4),(686,1),(692,.8),(698.2,.5)],att=.8)
    c.p('vib',round(w('10d','hot')*2)/2,'F#5 A5',2,.30);b=round(w('10d','hot',2)*2)/2;c.p('oboK',b-.5,'C#5',.2,.3);c.p('oboK',b-.25,'C#5',.2,.28);c.p('vib',b,'A5',1.5,.26)
    b=round(w('10d','queen')*2)/2;c.m.leg('horn',[(c.T(b-.5),.5*BEAT,'A3'),(c.T(b),.5*BEAT,'D4'),(c.T(b+.5),1.2*BEAT,'F#4')],.40,att=.03)
    b=round(w('10d','ghost')*2)/2;c.m.n('vlnT',c.T(b-.5),'Bb4',3*BEAT,.26,att=.8,rel=.8,swell=[(0,.2),(.5,1),(1,.3)]);c.m.n('vlnT',c.T(b-.5),'E5',3*BEAT,.24,att=.8,rel=.8,swell=[(0,.2),(.5,1),(1,.3)]);c.m.leg('flu',[(c.T(b),1.*BEAT,'E5'),(c.T(b+1),1.2*BEAT,'Bb4')],.22)
    c.strings([(698.2,'E3 B3 D4 G4')],.16,end=703,arc=[(698.2,.5),(700.5,1),(703,.8)],att=.4);c.p('up',698,'E3 B3 G4',3,.2);c.p('up',700,'D5',3,.2)
    # where the steam came from
    P=[(702.5,'G2 D3 B3 D4 G4'),(706,'F#2 D3 A3 D4 F#4'),(710,'E2 B2 G3 D4 G4'),(714,'A2 C#3 G3 E4 A4'),(718,'B1 D3 F#3 D4 A4'),(722,'G1 D3 B3 D4 B4'),(725,'A1 E3 A3 D4 A4'),(727.5,'E2 E3 G3 D4 G4'),(730.5,'A1 E3 G3 C#4 G4'),(732.75,'D2 D3 A3 D4 F#4')]
    HP=['D4 G4 B4 E5','D4 F#4 A4 D5','E4 G4 B4 D5','E4 A4 C#5 E5','D4 F#4 A4 D5','D4 G4 B4 D5','E4 A4 D5 E5','E4 G4 B4 D5','E4 A4 C#5 G5','D4 F#4 A4 D5']
    c.strings(P,.23,end=737,arc=[(702.5,.6),(708,.85),(714,1.),(718,.8),(724,1.2),(727.5,.95),(732.75,.9),(737,.15)],att=.5,rel=1.)
    for j,(b,ch) in enumerate(P):
        e=P[j+1][0] if j+1<len(P) else 734.5;c.p('basP',b,ch.split()[0],1.8,.28)
        for i in range(int((e-b)*2)):c.p('harp',b+i*.5,HP[j].split()[[0,1,2,3,2,1,0,2][i%8]],1.5,.19*wave(b+i*.5,7,.2))
    c.tune('flu',702.75,'E5:2 D5:1.5 F#5:3 A5:2.75 B5:4.5',.30,arc=((0,.75),(.75,1.05),(1,.6)));c.tune('vlnS',718,'F#5:2.5 A5:1.5 B5:3 D6:2.4 .:.1 B4:1.5 D5:1.5 E5:1.1 C#5:1.15 D5:4',.37,arc=((0,.7),(.4,1.1),(.62,.85),(1,.5)),rel=1.2)
    for i,e in enumerate(E('bulb',711,716)):x=['E5','D5','F#5','A5','B5','A5','F#5','D5'][i];c.w.n('bell',e['t']-c.t0,M(x)+12,1,.26,pan=e.get('pan',0));c.w.n('vib',e['t']-c.t0,x,1.5,.28)
    b=E('cup',720,727)[0]['t']/BEAT;c.p('glass',b,'A5',2,.3);c.p('vib',b,'A5',2.5,.26)
def c10(c):                                                                    # a fact it was never told
    c.clock('vlaP',735.5,744.2,.22,-1);c.clock('harp',735.5,742,.16);[c.p('basP',b,x,1.2,.34) for b,x in((735.5,'D2'),(738,'B1'),(740.5,'G1'),(743,'A1'))];c.strings([(735.5,'D3 A3 F#4'),(738,'B2 A3 F#4'),(740.5,'G2 B3 G4'),(743,'A2 A3 E4')],.13,end=745.2,arc=[(735.5,.5),(740,1),(745.2,.6)],rel=.3)
    b=E('away',742,747)[0]['t']/BEAT;[c.p('harp',b+i*.1,[M('A5')-[0,2,3,5,7,9,10,12,14][i]],1.2,.27-.014*i) for i in range(9)];r=np.random.default_rng(6);b=745.6;i=0
    while b<749:z=(b-745.6)/3.4;x=pent(round(1+7*z)+[0,2,1,3][i%4])+int(round(r.normal(0,2.8*(1-z)**1.5)));c.p('vlaK' if x<69 else 'vlnK',b,[x],.2,.22+.08*z);c.p('mar',b,[x+12],.2,.14+.05*z) if i%2==0 else None;b+=.125;i+=1
    c.strings([(749.3,'A2 E3 C#4 G4')],.18,end=755,arc=[(749.3,.4),(752,1),(755,.9)],att=.5,rel=.3);c.tune('flu',749.5,'E5:1 D5:.5 C#6:2.6',.28);c.p('glass',752,'A5',3,.22);c.p('harp',749.5,'A3 E4',2,.22)
    c.lands(754,760.6,.46);c.strings([(754.75,'G2 D3 B3 G4'),(757.25,'A2 E3 A3 E4'),(758.5,'G2 Bb2 E3 D4'),(759.25,'A2 D3 A3 D4'),(760,'D2 A2 A3 D4')],.19,end=766,arc=[(754.75,.8),(758.5,1.15),(760,.95),(766,.5)],att=.12);[c.p('basP',b,x,1.,.34) for b,x in((754.75,'G1'),(757.25,'A1'),(758.5,'G1'),(759.25,'A1'),(760,'D2'))]
    c.strings([(766,'G2 D3 Bb3 E4'),(770,'D3 A3 D4 F#4')],.16,end=773,arc=[(766,.6),(768.5,1),(773,.4)]);[c.p('up',b,x,3,.22) for b,x in((763,'D5'),(764.5,'C#5'),(766,'E5'),(767.5,'Bb4'),(769.5,'A4'))]
    W_=[e['t']/BEAT for e in E('pick',771,777.3)];tri=lambda i:round(2+8*abs(((i/9)%2)-1))
    for i,b in enumerate(W_[::2]):c.p('harp',b,[pent(tri(i)+2)],1.,.22*(1.25 if i%7==0 else .9),pan=-.5+i/28);c.p('vlaP',b,[pent(tri(i))],.3,.22,pan=-.5+i/28) if i%2==0 else None
    c.p('basP',772,'D2',1.5,.34);c.p('basP',775,'A1',1.5,.32);c.strings([(772,'D3 A3'),(775,'C#3 G3'),(778,'E3 Bb3'),(782.5,'D3 A3')],.13,end=789,arc=[(772,.4),(778,1),(786,.8),(789,.3)])
    for i,b in enumerate([e['t']/BEAT for e in E('pick',777.3,782.4)]):c.p('mar',b,[74+int(r.choice([0,2,4,7,8,9,11]))],.25,.22)
    c.p('basP',778,'G1',1.5,.32)
    for e,x in zip(E('bulb',783,786),('A4','Bb4','C#5')):c.p('vib',e['t']/BEAT,x,2.5,.38);c.p('harp',e['t']/BEAT,[M(x)-12],2,.26);c.p('celP',e['t']/BEAT,[M(x)-24],.8,.28)
    c.p('celP',788.2,'D3',.5,.28);c.p('celP',788.7,'D2',1,.32)
    # nothing has gone wrong in there: the machine as before
    P=[(790,'D2 A2 F#3 D4 A4'),(794,'B1 A2 F#3 D4 B4'),(798,'A1 E3 G3 D4 G4')];c.strings(P,.18,end=802.1,arc=[(790,.6),(798,1.),(802.1,1.4)],att=.25,rel=.12);c.clock('vlaK',790,801.9,.24,-1,arc=[(790,.8),(802,1.3)]);c.clock('harp',790,801.9,.22,ph=2,arc=[(790,.8),(802,1.2)]);c.clock('mar',794,801.9,.2,st=.25,arc=[(794,.7),(802,1.3)]);c.clock('vlnK',798,801.9,.22,ph=1,arc=[(798,.8),(802,1.4)])
    for b,ch in P:x=ch.split()[0];c.p('basP',b,x,1.4,.40);c.p('basP',b+1.5,[M(x)+12],.6,.28);c.p('basP',b+2.5,[M(x)+7],.8,.28)
    bt=E('touch',800,804)[0]['t']/BEAT;c.roll('harp',bt,'D3 A3 D4 F#4 A4',2.5,.36);c.p('vib',bt,'F#5',3,.36);c.p('basP',bt,'D2',2,.44);z=[e['t']/BEAT for e in E('photo',800,820)]
    # something to look at
    P=[(bt,'D2 A2 F#3 D4 F#4'),(805.5,'G2 B2 G3 D4 G4'),(z[0],'D2 A2 F#3 C#4 A4'),(z[1],'G1 B2 G3 D4 B4'),(817.5,'E2 B2 G3 D4 B4'),(821,'A1 A2 G3 D4 A4')];c.strings(P,.23,end=825,arc=[(bt,.9),(804.5,.55),(z[0]-.3,.9),(z[0],1.15),(z[1]-.5,.85),(z[1],1.15),(817,.8),(821,.75),(825,.3)],att=.08,rel=.9)
    for b,ch in((z[0],'D4 F#4 A4 C#5 E5 A5'),(z[1],'G3 D4 B4 F#5 A5 D6')):c.roll('harp',b,ch,3,.38,sp=.045);c.roll('vib',b,' '.join(ch.split()[2:]),3,.26,sp=.045);c.p('basP',b,'D2' if b==z[0] else 'G1',2,.42)
    off=[(3,-2,2,-2,2),(2,-1,2,-1,1),(1,-1,1,0,1),(0,0,0,0,0)]
    for j,b in enumerate([e['t']/BEAT for e in E('round',815,821)]):
        for i,x in enumerate(Q):c.p('vlaK' if i<3 else 'vlnK',b+i*.125,[M(x)-12+off[min(3,j)][i]],.2,.28);c.p('mar',b+i*.125,[M(x)+off[min(3,j)][i]],.2,.2)
    aw=[w('12a',*q) for q in(('I',2),("can't",2),('tell',2),('from',1),('here',1),('is',1),('it',6),('still',1),('steaming',1))]
    for b,x in zip(aw,'A4 D5 C#5 B4 A4 D5 E5 F#5 B5'.split()):c.p('vib',round(b*4)/4,x,2,.30);c.p('up',round(b*4)/4,x,1.5,.15)
    c.strings([(aw[0]-.5,'D3 A3 F#4'),(aw[5],'E3 B3 G4')],.14,end=834,arc=[(aw[0]-.5,.4),(aw[4],1),(834,.6)],att=.6);c.p('harp',aw[5],'E3 B3',2,.2);c.p('harp',aw[8],'G3 D4',2.5,.22)
def c11(c):                                                                    # two hundred and forty million of them
    P=[(833,'D2 A2 F#3 D4 A4'),(838,'B1 A2 F#3 D4 B4'),(843,'G1 B2 G3 D4 B4'),(848,'A1 E3 A3 E4 C#5'),(850.5,'A1 E3 A3 D4 A4'),(853,'B1 F#3 B3 F#4 D5'),(856,'G1 G3 B3 G4 D5'),(859,'Bb1 F3 Bb3 F4 D5'),(861.5,'C2 G3 C4 G4 E5'),(865,'D2 B3 D4 B4 G5'),(866.1,'D2 A3 D4 A4 F#5')];e_=868.05;V=[(833,.75),(848,.95),(865,1.35),(868,1.1)]
    c.strings(P,.34,end=e_,arc=[(833,.18),(838,.32),(848,.6),(856,.85),(861.5,1.),(864.6,1.12),(865,1.3),(866.5,1.15),(e_,1.)],att=.8,rel=2.4);c.m.leg('basA',[(c.T(b),((P[i+1][0] if i+1<len(P) else e_)-b)*BEAT,ch.split()[0]) for i,(b,ch) in enumerate(P) if i>2 and b not in(850.5,866.1)],.42,arc=((0,.6),(.8,1.1),(1,1.)),xf=.15,rel=2.)
    G=[q for q in P if q[0] not in(850.5,866.1)]
    for j,(b,ch) in enumerate(G):
        e=G[j+1][0] if j+1<len(G) else e_;u=j/8;x=ch.split()[0];ns=Q if j not in(6,7) else ['F5','D5','G5','Bb5','C6'] if j==6 else ['G5','E5','A5','C6','D6'];q=b
        while q<e-.4:c.p('basP',q,x,1.2,.36+.14*u);c.p('basP',q+1.5,[M(x)+12],.6,.24+.12*u) if q+1.5<e else None;q+=2.5 if j<8 else 2
        if j<4:c.clock('harp',b,e,.24,ns=ns,arc=V)
        if j==1:c.clock('vlaP',b,e,.22,-1,ph=2,ns=ns,arc=V)
        if j>=2:c.clock('vlaK',b,e,.29,-1,ns=ns,arc=V)
        if j>=3:c.clock('vlnK',b,e,.29,ph=1,ns=ns,arc=V)
        if j>=4:c.clock('celK',b,e,.32,-2,ns=ns,arc=V)
        if j>=4 and j<8:                                                       # the harp sweeps up and down over the chord
            L=sorted({M(y)+o for y in ch.split()[1:] for o in(0,12,-12) if 48<=M(y)+o<=86});m=2*(len(L)-1);n=int((e-b)*4)
            for i in range(n):z=(i+3*j)%m;c.p('harp',b+i*.25,[L[z if z<len(L) else m-z]],1.2,(.24+.10*u)*(1.2 if z==0 else .9))
    for b,d,x,v in((848,5,'A2',.12),(853,3,'B2',.16),(856,3,'G2',.22),(859,2.5,'Bb2',.28),(861.5,3.5,'C3',.36)):c.m.n('timpR',c.T(b),x,d*BEAT,v,att=.3,rel=.25,swell=[(0,.75),(1,1.15)])
    c.m.n('timpR',c.T(865),'D3',2.4*BEAT,.40,att=.05,rel=1.4,swell=[(0,1),(.5,.5),(1,.25)]);c.p('timp',865,'D3',2,.42);pk=[q for q in BK.get('cym') if q['m']==61][0]['top'];c.m.n('cym',c.T(865)-pk+.05,61,9,.36,hum=0);c.p('cym',865,[64],6,.26)
    c.m.leg('horn',[(c.T(b),d*BEAT,x) for b,d,x in((848,2.5,'E4'),(850.5,2.5,'A4'),(853,3,'F#4'),(856,3,'G4'),(859,2.5,'F4'),(861.5,3.5,'G4'),(865,1.1,'B4'),(866.1,2.2,'A4'))],.48,arc=((0,.5),(.7,1.05),(1,1.)),rel=1.6,g=1.2);c.m.leg('horn',[(c.T(b),d*BEAT,x) for b,d,x in((853,3,'B3'),(856,3,'D4'),(859,2.5,'Bb3'),(861.5,3.5,'C4'),(865,3.2,'D4'))],.44,arc=((0,.6),(.7,1.05),(1,1.)),rel=1.6,pan=-.1)
    c.m.leg('tbn',[(c.T(b),d*BEAT,x) for b,d,x in((859,2.5,'D3'),(861.5,3.5,'E3'),(865,1.1,'G3'),(866.1,2.2,'F#3'))],.40,arc=((0,.5),(.6,1.),(1,.95)),rel=1.4);c.m.leg('tuba',[(c.T(b),d*BEAT,x) for b,d,x in((859,2.5,'Bb1'),(861.5,3.5,'C2'),(865,3.2,'D2'))],.38,arc=((0,.5),(.6,1.),(1,.9)),rel=1.4)
    for k,o,v in(('vlnA',0,.54),('vlnA',-12,.46),('vlnS',0,.30)):c.m.leg(k,[(c.T(b),d*BEAT,M(x)+o) for b,d,x in((848,2.5,'E5'),(850.5,2.5,'D5'),(853,3,'F#5'),(856,1.5,'A5'),(857.5,1.5,'B5'),(859,2.5,'Bb5'),(861.5,3.5,'C6'),(865,3.2,'D6'))],v,arc=((0,.55),(.5,.85),(.82,1.15),(1,1.)),xf=.12,rel=2.2)
    for i,x in enumerate(A):b=865+i*.36;c.p('bell',b,[M(x)+12],2,.42);c.p('vib',b,x,1.5,.42);c.p('harp',b,[M(x),M(x)-12],2,.46)
    c.roll('harp',865,'D2 G2 D3 B3 D4 G4',4,.44,sp=.02)
    # it still only picks the next word
    c.seq('vlaP',869.,.5,'E4 D4 F#4 .',.32);bt=E('touch',869,873)[0]['t']/BEAT;c.p('vib',bt,'A5',3,.38);c.p('harp',bt,'D3 A4',3,.30);c.p('basP',bt,'D2',1.5,.32)
    P=[(873,'G2 D3 B3 F#4 A4'),(878,'E2 D3 G3 E4 B4'),(882,'B1 D3 F#3 D4 A4'),(885,'A1 E3 A3 D4 E4')];c.strings(P,.24,end=889.3,arc=[(873,.45),(876,1.),(880,1.05),(884.5,.7),(887,.45),(889.3,.5)],att=1.,rel=.7);c.tune('vlnA',874,'D6:4 B5:4 C#6:2.8',.2,xf=.16,att=.8,arc=((0,.5),(.5,1),(1,.4)));c.tune('horn',876,'A3:2 B3:4 A3:2.5',.28,arc=((0,.5),(.5,1),(1,.5)));c.p('cym',873,[70],2,.2)
    b=round(w('12c','follow')*2)/2;c.seq('harp',b,.5,'E5 D5 F#5 A5 B5',.36,d=3)
    e_=893.78;c.strings([(889,'Bb1 F3 D4 A4 E5')],.28,end=e_,arc=[(889,.3),(893.2,1.35),(e_,1.4)],att=.6,rel=.12)
    for k,x in(('vlnT','E5'),('vlnT','A5'),('vlaT','D4'),('vlaT','Bb4'),('celT','F3')):c.m.n(k,c.T(889),x,(e_-889)*BEAT,.38,att=.9,rel=.1,swell=[(0,.2),(.9,1.2),(1,1.25)])
    r=np.random.default_rng(2)                                                 # every player for themselves
    for k,lo,hi,n in(('vlnP',7,14,16),('vlaP',2,8,14),('celP',-4,3,10),('clarK',3,9,13),('fluK',8,14,12),('harp',2,14,22),('vlnK',7,13,16),('bsnK',-5,1,8),('oboK',5,11,10)):
        LY=[65,67,69,70,72,74,76]
        for q in sorted(r.random(n)**.62):z=int(r.integers(lo,hi+1));o,d=divmod(z,7);c.p(k,889.2+q*4.45,[LY[d]+12*o-(12 if k in('celP','bsnK') else 0)],.4,.18+.24*q,pan=float(np.clip(r.normal(0,.5),-.85,.85)))
    top=[q for q in BK.get('cym') if q['m']==62][0]['top'];c.m.n('cym',c.T(e_)-top,62,top,.34,hum=0,rel=.1)
def c12(c):                                                                    # morning; only the tablets
    c.lands(903,909.6,.42);c.strings([(908.3,'D3 A3 F#4')],.11,end=914.6,arc=[(908.3,.2),(910.5,1),(914.6,.5)],att=1.2,rel=1.)
def c13(c):                                                                    # it's been standing there all night
    for b,x,v in((914.5,'E5',.32),(915,'D5',.28),(915.5,'F#5',.33),(916.25,'A5',.37),(917,'B5',.40)):c.p('up',b,x,4,v,rel=1.8)
    c.strings([(917,'G2 D3 B3 G4'),(922,'A2 D3 A3 F#4'),(923,'A2 E3 G3 E4'),(924.5,'D2 D3 A3 F#4'),(929,'D2 A2 F#3 F#4'),(932,'B1 A2 F#3 D4'),(935,'G2 B2 G3 D4'),(938,'D2 A2 F#3 F#4'),(941,'B1 A2 F#3 D4'),(944,'G2 B2 G3 D4'),(947,'E2 B2 G3 E4'),(949,'G2 B2 G3 D4'),(951,'A2 D3 F#3 D4'),(953,'A1 E3 G3 C#4'),(956,'D2 A2 F#3 D4')],.23,end=961.5,arc=[(917,.3),(920,.7),(924.5,.9),(928.5,.6),(932,.5),(937,.6),(941,.8),(944.5,1.1),(949,1.25),(953,1.05),(956,1.),(958,.7),(961.5,.12)],att=.9,rel=2.2)
    for b,x in zip([920+x for x in(0,.5,1,2,2.5,3,3.5)],A):c.p('vib',b,x,2.5,.38);c.p('harp',b,[M(x),M(x)-12],2.5,.32);c.p('bell',b,[M(x)+12 if M(x)<80 else M(x)],1.5,.22)
    c.roll('harp',924.5,'D3 A3 D4 F#4 A4 D5',3,.34,sp=.045);c.p('basP',924.5,'D2',2,.42)
    # the question once more, slowly: first the clarinet, low; then the violins, and the answer
    c.tune('clar',929,'E4:1.5 D4:1.5 F#4:2 A4:1 B4:2.7',.27,arc=((0,.7),(.7,1.),(1,.6)))
    c.m.leg('vlnS',[(c.T(b),d*BEAT,x) for b,d,x in((938,1.5,'E5'),(939.5,1.5,'D5'),(941,2,'F#5'),(943,1,'A5'),(944,2.8,'B5'))],.38,arc=((0,.7),(.7,1.1),(1,.7)),rel=.4);c.m.leg('vlnS',[(c.T(b),d*BEAT,x) for b,d,x in((947,1,'G5'),(948,1,'B5'),(949,2,'D6'),(951,1,'D5'),(952,1,'F#5'),(953,1.5,'E5'),(954.5,1.5,'A5'),(956,4.5,'D5'))],.40,arc=((0,.8),(.25,1.15),(.6,.9),(1,.25)),rel=1.6)
    c.tune('flu',941,'D5:2 E5:1 F#5:3',.24);c.tune('clar',947,'B4:2 G4:2 F#4:2 G4:3 F#4:4',.24,arc=((0,.7),(.4,1),(1,.2)));c.tune('horn',949,'D4:2 A3:2 C#4:3 D4:4',.27,arc=((0,.6),(.4,1),(1,.2)),rel=1.2)
    HP=[(929,932,'D4 F#4 A4 D5','D2'),(932,935,'D4 F#4 B4 D5','B1'),(935,938,'D4 G4 B4 D5','G1'),(938,941,'D4 F#4 A4 D5','D2'),(941,944,'D4 F#4 B4 D5','B1'),(944,947,'D4 G4 B4 F#5','G1'),(947,949,'E4 G4 B4 E5','E2'),(949,951,'D4 G4 B4 D5','G1'),(951,953,'D4 F#4 A4 D5','A1'),(953,956,'E4 G4 C#5 E5','A1'),(956,958,'D4 F#4 A4 D5','D2')]
    for b,e,ch,lo in HP:
        for i in range(int((e-b)*2)):c.p('harp',b+i*.5,ch.split()[[0,1,2,3,2,1][i%6]],1.6,(.21 if b>=938 else .15)*wave(b+i*.5,6,.18))
        c.p('basP',b,lo,2,.32 if b>=938 else .24)
    c.roll('harp',958.,'D3 A3 D4 F#4 A4 D5 F#5',5,.30,sp=.07);c.p('up',958.6,'D5 D6',5,.24,rel=3.);c.p('bell',958.6,'D7',2,.12)
CUES=dict(c1=(0,77),c2=(75,158),c3=(157,181),c4=(179.5,226),c5=(224,361.5),c6=(346.5,474),c7=(471.5,590),c8=(587.5,637),c9=(634.5,738),c10=(734.5,835),c11=(832.5,895),c12=(902,916),c13=(913.5,965))
def one(k,D):
    global SH;SH=0 if int(k[1:])<6 else 12;base=SH;t=time.time();b0,b1=CUES[k];c=Cue(b0,b1,seed=int(k[1:])*7+1);globals()[k](c);f=np.float32;np.savez(f'{D}/{k}.npz',m=c.m.o.astype(f),ms=c.m.s.astype(f),w=c.w.o.astype(f),ws=c.w.s.astype(f),t0=c.t0+base*BEAT);json.dump(c.m.ev+c.w.ev,open(f'{D}/{k}.json','w'));return k,len(c.m.ev)+len(c.w.ev),round(time.time()-t,1),float(np.abs(c.m.o).max())
if __name__=='__main__':
    D=sys.argv[1];os.makedirs(D,exist_ok=True);want=sys.argv[2].split(',') if len(sys.argv)>2 else list(CUES);import multiprocessing as mp,soundfile as sf
    with mp.get_context('fork').Pool(4) as P:
        for r in P.starmap(one,[(k,D) for k in want],chunksize=1):print(*r,flush=True)
    n=int(618*SR)
    for nm,a,b,wet,kw in(('bed','m','ms',.30,dict(rt=2.3)),('words','w','ws',.42,dict(rt=2.9,bright=1.2))):
        x=np.zeros((n,2),np.float32);y=np.zeros((n,2),np.float32)
        for k in CUES:
            if os.path.exists(f'{D}/{k}.npz'):
                z=np.load(f'{D}/{k}.npz');i=int(float(z['t0'])*SR);e=min(n-i,len(z[a]));x[i:i+e]+=z[a][:e];y[i:i+e]+=z[b][:e]
        sf.write(f'{D}/{nm}.wav',x+reverb(y,wet,**kw),SR,subtype='FLOAT')
