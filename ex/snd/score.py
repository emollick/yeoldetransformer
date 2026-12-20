"""The music of "Is the Tea Hot?".   python score.py OUTDIR [c1,c2,...]     writes OUTDIR/cN.npz (bed and word notes, dry and to the hall) and OUTDIR/bed.wav, words.wav
Every word of the machine has a note. The question IS THE TEA HOT ? is E D F# A B, the answer GREAT QUESTION ! THE TEA IS HOT . is G B D' D F# E A D. The big model's answer has a tune of its own (BIG). All thirteen pieces are made of these; the question, gone round
and round in quavers (five notes against four beats), is the clockwork that runs through the film. Token, embedding and weight have a sign each, and so have the three stages of finding a word (the question backwards, notes of many heights, one single note).
Time is counted in beats of the film (tempo.py: 96 a minute from the first picture), so notes and machine fall together. Nothing stands at a fixed time: every place is taken from a spoken word, a shot or something the machine does (ev.py),
so that a line that is recorded again only needs a new run. A word's note sounds when its tablet lands or when the pins drop on it, as loud as the word's weight where the film is about attention."""
import sys,os,json,math,time
import numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.dirname(H)]
from play import Score,M,SR,reverb,BK
from tempo import BEAT
import ev
from hits import WN as N                                                      # the note of every word
Q=['E5','D5','F#5','A5','B5'];A=['G5','B5','D6','D5','F#5','E5','A5','D5'];BIG=['D5','F#5','E5','A5','B5','A5','F#5','A5','F#5','D5']      # question, answer, what the big model says
w=lambda k,x,n=1,end=0:ev.w(k,x,n,end)/BEAT                                   # the moment a word is spoken, in beats
W=lambda k,x,n=1,r=2,end=0:round(w(k,x,n,end)*r)/r                            # the same, on the next half beat (r=4: quarter)
L0=lambda k:ev.LN[k]['t0']/BEAT;L1=lambda k:ev.LN[k]['t1']/BEAT;s_=lambda k:ev.S.by[k]['t0']/BEAT;e_=lambda k:ev.S.by[k]['t1']/BEAT;R2=lambda b,r=2:round(b*r)/r
def inc(L,st=.25):
    "moments on the grid, each at least st after the one before"
    o=[]
    for b in L:o.append(max(b,o[-1]+st) if o else b)
    return o
EV=ev.events();E=lambda k,b0,b1,**q:[e for e in EV if e['k']==k and b0<=e['t']/BEAT<b1 and all(e.get(x)==y for x,y in q.items())]
at=lambda k,shot,i=0:[e for e in EV if e['k']==k and e['shot']==shot][i]['t']/BEAT      # when something happens in a shot
WORDS=[(e['t']/BEAT,M(N[e['word']])) for e in EV if e['k']=='land']
wave=lambda b,n=4.,a=.16:1+a*math.sin(2*math.pi*b/n-1.2)
class Cue:
    def __init__(s,b0,b1,seed=1):s.b0=b0;s.t0=b0*BEAT;s.m=Score((b1-b0)*BEAT+7,seed);s.w=Score((b1-b0)*BEAT+7,seed+50);s.r=np.random.default_rng(seed)
    def T(s,b):return b*BEAT-s.t0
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
            if (i%every)==0 and ns[j]!='.' and not any(abs(b-x)<.45 and (M(ns[j])-m)%12 in(1,11) for x,m in WORDS):      # never a half tone beside the note of a word that lands
                g=(1+acc if i%2==0 else 1-acc*.6)*wave(b,8,.12);g*=float(np.interp(b,[c[0] for c in arc],[c[1] for c in arc])) if arc else 1;s.p(k,b,[M(ns[j])+12*o_],st*1.2,v*g,**o)
            i+=1
    def word(s,b,x,v=.42,d=None,**o):
        "the note of a word: a small bell with a harp string under it; it is damped when the next one comes (d beats)"
        m=M(N[x]);k=dict(rel=.3) if d else {};d=(d or 3)*BEAT;s.w.n('bell',s.T(b),m+12 if m<76 else m,1,v*.7,pan=0,hum=0,**o);s.w.n('vib',s.T(b),m,d,v,pan=0,hum=0,**k);s.w.n('harp',s.T(b),m-12,d,v*.8,pan=0,hum=0,**k)
    def lands(s,b0,b1,v=.42,**o):
        L=E('land',b0,b1)
        for i,e in enumerate(L):n=(L[i+1]['t']-e['t'])/BEAT if i+1<len(L) else 9;s.word(e['t']/BEAT,e['word'],v*(.8 if n<.8 else 1),d=n if n<3 else None,**o)
    def reads(s,b0,b1,k='harp',v=.3,oct_=0,weigh=0,**o):
        "the pins drop on a word: its note"
        L=E('pins',b0,b1)
        for i,e in enumerate(L):
            n=(L[i+1]['t']-e['t'])/BEAT if i+1<len(L) else 9;u=v*(1 if not weigh else .30+1.9*e['a']**.75);s.p(k,e['t']/BEAT,[M(N[e['word']])+12*oct_],min(1.2,n),u,**(dict(rel=.25,**o) if n<1.3 else o))
PENT=[62,64,66,69,71]
def pent(i):o,d=divmod(int(i),5);return PENT[d]+12*o
SCD=[0,2,4,5,7,9,11]
def deg(z):z=int(round(z));return 62+12*(z//7)+SCD[z%7]                         # steps of the scale of D major; 0 = D4
def leaves(c,b0,b1,v0=.34,v1=.14,hi=13,lo=1,rate=4,scale=pent,ks=(('harp',1.),('vib',.7))):
    "falling cards: a broken line that sinks, first thick and then thin"
    n=int(round((b1-b0)*rate));fig=[0,-1,-3,-2,-4,-2]
    for i in range(n):
        u=i/n
        if u>.6 and i%2 and i%6!=1:continue
        x=scale(int(round(hi+(lo-hi)*u))+fig[i%6]);v=(v0+(v1-v0)*u)*(1.15 if i%6==0 else .85+.1*(i%2));k,g=ks[(i//3)%len(ks)];c.p(k,b0+i/rate,[x],1.5,v*g)
        if i%4==0:c.p('bell',b0+i/rate,[max(79,x+12)],1,v*.55)
_m=json.load(open(ev.X+'/am/model.json'));_i=ev.RD['voc'].index
tab=lambda x:[*_m['K'][_i(x)],*_m['V'][_i(x)],*_m['Q'][_i(x)],*_m['R'][_i(x)]]  # the thirteen steps of a tablet, upper edge and lower edge
STEPS=lambda x:[pent(round(5+6.5*z)) for z in tab(x)]                          # ... as heights
CORN=lambda x:STEPS(x)[-4:]                                                    # the corner that says what kind of word it is: things fall (D B D F#), properties climb (B E F# A)
Y=ev.RD['main'][11]['y'];YC=ev.RD['cat'][11]['y'];SC=['D4','E4','F#4','A4','B4','D5','E5','F#5','A5','B5','D6','E6']      # twelve strings of the first wall: what gets through their catches
def pull(c,b,y,st=.25,v=.26,g=1.):
    for i in range(12):
        if y[i]>0:c.p('vlnP' if i>4 else 'vlaP',b+i*st,SC[i],.35,(v+.2*y[i])*g);c.p('harp',b+i*st,SC[i],1.4,(v+.2*y[i])*.8*g)
# three words that get a sign each
def tok(c,b,v=.34):                                                            # token: two dry knocks, a piece
    for k,g in(('mar',1.),('vlnP',.75),('harp',.7)):c.p(k,b,'D5',.35,v*g);c.p(k,b+.25,'A5',.5,v*g*1.1)
def emb(c,b,v=.28):                                                            # embedding: a row of numbers
    for i,x in enumerate('D4 F#4 A4 B4 E5'.split()):c.p('harp',b+i*.125,x,2,v*(.85+.07*i));c.p('vib',b+i*.125,[M(x)+12],1.5,v*.55)
def wgt(c,b,v=.34):                                                            # weight: low, and it goes up as the rod does
    c.m.leg('bsn',[(c.T(b),.5*BEAT,'D3'),(c.T(b+.5),1.3*BEAT,'A3')],v,att=.04);c.p('celP',b,'D2',1.2,v*.9);c.p('celP',b+.5,'A2',1.2,v*.8);c.p('harp',b+.5,'A3',1.5,v*.6)
# the three stages of finding a word
def back(c,b,v=.30,st=.25,o=0):                                                # 1 look back: the question, backwards
    for i,x in enumerate(Q[::-1]):c.p('harp',b+i*st,[M(x)+o],1.5,v*(1-.05*i));c.p('vlaP',b+i*st,[M(x)+o-12],.3,v*.7)
def scores(c,b,v=.28,st=.25,n=8,o=0):                                          # 2 score every word: many heights
    for i,z in enumerate([0,4,1,5,2,7,3,6,8,4][:n]):c.p('vlnP' if z>2 else 'vlaP',b+i*st,[pent(z+1)+o],.3,v*(.85+.03*z));c.p('mar',b+i*st,[pent(z+1)+o],.3,v*.7)
def pick(c,b,v=.36,x='A5'):                                                    # 3 pick one
    c.p('vib',b,x,3,v);c.p('bell',b,[M(x)+12],1.5,v*.5);c.p('harp',b,[M(x),M(x)-12],2.5,v*.8)
def big(c,T,v=.32,k=('vib','fluK'),notes=BIG):
    "the big model's answer, a note for every word"
    for b,x in zip(T,notes):
        c.p(k[0],b,x,2,v);c.p('harp',b,[M(x)-12],1.6,v*.5)
        if len(k)>1 and M(x)>=69:c.p(k[1],b,[M(x)],.3,v*.5)
def bass(c,P,v=.34,five=0,upto=1e9):
    for j,(b,ch) in enumerate(P):
        x=ch.split()[0];x=x if M(x)<=45 else [M(x)-12];n=P[j+1][0]-b if j+1<len(P) else 3;c.p('basP',b,x,1.4,v)
        if five and n>=3 and b+2.5<upto:c.p('basP',b+2.5,[M(x)+7 if isinstance(x,str) else x[0]+7],.8,v*.7)
# ---------------------------------------------------------------------------------------------------------------- the pieces
def c1(c):                                                                     # a cup of tea, a photograph, a question, an answer
    for b,x,v in((.9,'E5',.28),(1.4,'D5',.25),(1.9,'F#5',.30),(2.65,'A5',.34),(3.4,'B5',.38)):c.p('up',b,x,4.5,v,rel=2.)
    p=R2(at('shutter','01a'),4);c.p('harp',3.4,'E3',3,.22);c.strings([(4,'E3 B3 E4 G4'),(p,'D3 A3 D4 F#4'),(p+3.75,'G2 D3 B3 G4')],.13,end=17.8,arc=[(4,.3),(p,.9),(13,.7),(17.8,.5)],att=1.2);c.roll('harp',p,'A4 D5 F#5 A5',2.5,.26,sp=.035)
    q=inc([W('01a',x,n,4) for x,n in(('is',2),('the',2),('tea',2),('hot',1))]);q.append(q[-1]+.5)      # it is spoken and typed: these are the words
    for b,x,v in zip(q,Q,(.34,.31,.35,.38,.42)):c.p('up',b,x,3.5,v,rel=1.6);c.p('vlaP',b,[M(x)-12],.35,v*.6)
    a=R2(ev.w('01b','yes')/BEAT,4);b=a-1.75
    while b<a-.2:c.p('vlaP',b,'D4',.25,.12+.05*(b-a+1.75));b+=.5                 # the dots, waiting
    T=inc([W('01b',x,n,4) for x,n in(('yes',1),('it',2),('looks',1),('hot',1),('steam',1),('is',1),('rising',1),('from',1),('the',1),('cup',1))]);big(c,T,.35)
    P=[(T[0],'D3 A3 D4 F#4'),(T[2],'G2 D3 B3 G4'),(T[4],'A2 E3 C#4 G4'),(T[9],'D3 A3 D4 F#4')];c.strings(P,.19,end=W('01c','right')+1.8,arc=[(T[0],.6),(T[3],1),(T[9],.95),(T[9]+4,.45)],att=.35);bass(c,P,.32)
    b=W('01c','right');c.p('harp',b,'F#4 A4 D5',2,.24);b=W('01c','so');c.strings([(b,'E3 G3 B3 E4'),(b+2,'A2 E3 G3 C#4')],.17,end=s_('02a')+.4,arc=[(b,.4),(b+2,1),(b+4,.8)],att=.6);c.p('celP',b,'E2',2,.26);c.p('celP',b+2,'A2',2,.28)
    b=W('01c','how');c.tune('clar',b,'E4:.5 D4:.5 F#4:.5 A4:.5 B4:2',.29,arc=((0,.7),(.5,1),(1,.6)))
def c2(c):                                                                     # a very long calculation; one that is slow enough to watch; the title; how it goes on
    a=W('02a','what');l=w('02a','l.l.m');P=[(a,'D3 A3 D4 F#4'),(a+2.5,'B2 F#3 D4 F#4'),(R2(l)-1,'G2 D3 B3 G4')];b0=W('02a','each');c.strings(P,.17,end=b0+2.5,arc=[(a,.5),(a+3,1),(b0,.8),(b0+2.5,.3)],att=.5);bass(c,P,.30)
    for i,x in enumerate(('A5','A5','D6')):c.p('vib',R2(l,4)+.5*i,x,1.4,.30);c.p('harp',R2(l,4)+.5*i,[M(x)-12],1.4,.18)
    e=s_('02b');i=0;b=b0                                                       # a machine that nobody could follow
    while b<e-.03:
        u=(b-b0)/(e-b0);base=62+int(11*u);c.p('mar',b,[base+[12,7,13,7,15,7,13,8][i%8]],.15,.13+.26*u);c.p('xyl',b,[base+[24,19,25,19,27,19,25,20][i%8]],.1,.06+.15*u) if i%2==0 or u>.6 else None
        if u>.5 and i%2:c.p('harp',b,[base+12+[0,7,3,10][i%4]],.2,.12*u)
        b+=.25 if u<.5 else .125;i+=1
    for k,x,v in(('vlnT','A4',.2),('vlnT','Bb4',.2),('vlaT','Eb4',.2),('celT','A2',.24)):c.m.n(k,c.T(b0+2),x,(e-b0-2)*BEAT,v*1.3,att=.8,rel=.06,swell=[(0,.15),(.6,.6),(1,1.3)])
    L=[R2(z['t']/BEAT) for z in E('lamp',e,e+9)];t=L[-1];X=['D2','A2','F#3','A3','D4','E4']      # the lamps: every one brings a note
    for i,(b,x) in enumerate(zip(L,X)):c.p('basP' if i<1 else 'celP',b,x,2,.40-.01*i);c.p('harp',b,[M(x)+12],3,.22+.03*i);c.strings([(b,x)],.19+.012*i,end=t+.05,arc=[(b,.4),(t-.5,1),(t+.05,1.2)],att=.3,rel=.25)
    O=(0,.5,1,1.5,2,3,3.5,4,4.5,5,5.5,6,6.5);ml=[(t+o,x) for o,x in zip(O,Q+A)]                        # the title: the question, and the answer under the voice
    for i,(b,x) in enumerate(ml):
        g=1.12 if O[i] in(0,2,4,6.5) else .92;g*=1. if i<5 else .66;c.p('vib',b,x,2,.42*g);c.p('harp',b,[M(x),M(x)-12],2,.36*g);c.p('bell',b,[M(x)+12],1.5,.30*g);c.p('vlnP',b,[M(x)-12],.6,.34*g)
    c.m.leg('vlnA',[(c.T(b),((ml[i+1][0] if i+1<len(ml) else t+8.5)-b)*BEAT,x) for i,(b,x) in enumerate(ml)],.24,arc=((0,.85),(.4,1.1),(.55,.7),(1,.3)),att=.06,xf=.09,rel=.8)
    P=[(t,'D2 A2 F#3 D4 A4'),(t+2,'B1 B2 F#3 D4 F#4'),(t+3,'G1 G2 B3 D4 G4'),(t+4.5,'A1 A2 F#3 D4 F#4'),(t+5.5,'A1 A2 G3 C#4 E4'),(t+6.5,'D2 A2 F#3 D4 F#4')];c.strings(P,.29,end=t+9.5,arc=[(t,.9),(t+2.5,1.05),(t+4,.7),(t+6.5,.6),(t+9.5,.3)],att=.12)
    c.tune('horn',t,'A3:2 B3:1 D4:1.5 D4:1 C#4:1 D4:1.6',.32,att=.08);[c.p('basP',b,ch.split()[0],1.4,.44) for b,ch in P]
    # gears, pulleys, string
    g=W('02a','gears',r=4);u=W('02a','pulleys',r=4);z=W('02a','string',r=4);j=W('02a','and',4)
    for i,b in enumerate(np.arange(g,u-.1,.25)):c.p('mar',b,['D5','A4','F#5','A4'][i%4],.25,.30*(1.1 if i%4==0 else .85));c.p('vlaK',b,['D4','A3'][i%2],.2,.2)
    for i in range(9):c.p('harp',u+i*.1,[pent(i+1)],2,.17+.013*i)
    c.m.leg('vlnS',[(c.T(z),.35*BEAT,'D5'),(c.T(z+.35),1.1*BEAT,'A5')],.30,rel=.5);c.p('celP',z,'D3',1,.3)
    # all of it really works
    e=s_('02f');P=[(j,'D2 A2 F#3 D4'),(j+2,'B1 A2 F#3 D4'),(j+4,'G1 B2 G3 D4'),(j+6,'A1 A2 G3 C#4')];c.strings(P,.13,end=e,arc=[(j,.6),(j+4,1),(e,.8)],att=.3);bass(c,P,.36);[c.p('basP',b+1,[M(ch.split()[0])+7],.6,.24) for b,ch in P if b+1<e]
    c.clock('harp',j,e-.1,.18,arc=[(j,.8),(e,1.1)]);c.clock('vlaP',j,e-.1,.17,-1);c.clock('mar',j+2,e-.1,.15,st=.25,ph=1,arc=[(j+2,.6),(e,1.1)]);c.seq('bsnK',j+1.5,.5,'D3 D3 F#3 A3 . B2 B2 D3 F#3',.30,d=.3)
    b=W('02a','working');c.p('vib',b,'A5',2,.30);c.p('harp',b,'E5 A4',2,.22)
    # the same way as the big ones
    b=s_('02f');b=R2(b,1);y=s_('02g');P=[(b,'D2 A2 F#3 D4 A4'),(b+3,'B1 A2 F#3 D4 F#4'),(b+5,'G1 B2 G3 D4 G4')];c.strings(P,.21,end=y+1.,arc=[(b,1.),(b+4,.9),(y+1,.4)],att=.2,rel=.6);bass(c,P,.36);c.tune('horn',b+.5,'A3:2 B3:1 D4:2',.28,att=.1);c.clock('harp',b,y,.14,arc=[(b,1),(y,.5)])
    b=W('02b','some',r=4)-.25;c.seq('harp',b,.25,[N[x] for x in('IS','THE','CAT','ASLEEP','?')],.32,d=1.5);c.seq('vlaP',b,.25,[M(N[x])-12 for x in('IS','THE','CAT','ASLEEP','?')],.22)      # some words: IS THE CAT ASLEEP
    k=at('touch','02h')
    for i,b in enumerate(np.arange(R2(s_('02h')),k-.1,.5)):c.p('vlaK',b,'A3 D4' if i%2 else 'A3 E4',.3,.17+.02*i);c.p('basP',b,'A1',.4,.15+.02*i)
    c.p('vib',k,N['ASLEEP'],2,.36);c.p('harp',k,'D3 A3 D4 F#4',2,.30);c.p('basP',k,'D2',1.5,.38);c.lands(s_('02i'),e_('02i'),.46);c.strings([(k,'D3 A3 D4'),(s_('02j'),'D3 A3 F#4')],.13,end=s_('02j')+1,arc=[(k,.8),(s_('02j')+1,.5)],att=.1)
    # ... a word at a time
    g=[t/BEAT for t,n in ev.S.by['02j']['p']['phone']['pic'] if n[0]=='g'];big(c,g,.34);P=[(g[0],'D3 A3 F#4'),(g[2],'G2 B3 E4'),(g[4],'E3 B3 G4'),(g[6],'B2 A3 F#4'),(g[7],'A2 A3 E4'),(g[9],'D3 A3 D4')];c.strings(P,.15,end=g[9]+2.2,arc=[(g[0],.6),(g[5],1),(g[9]+2.2,.4)],att=.4);bass(c,P,.28)
    for i,b in enumerate(g):c.p('celP',b+.5,[M(P[min(5,(i+1)//2)][1].split()[0])+12],.4,.16)
def c3(c):                                                                     # three words; the sentence is cut; five tablets come down, and that is the tune
    b=W('03a','before');c.strings([(b,'E3 B3 E4'),(b+2.75,'A2 E3 C#4 E4')],.14,end=W('03a','token')+.3,arc=[(b,.4),(b+3,1),(b+5,.7)],att=.8,rel=.4)
    for x,y in(('three','A4'),('words','C#5'),('need','E5')):q=W('03a',x);c.p('vib',q,y,1.5,.26);c.p('vlnP',q,[M(y)-12],.4,.2)
    b=W('03a','token',r=4);tok(c,b,.38);b=W('03a','embedding',r=4);emb(c,b,.32);b=W('03a','weight',r=4);wgt(c,b,.36)
    # scissors
    L=[R2(z['t']/BEAT,8) for z in E('card',s_('03e'),e_('03e'))];s=R2(at('snip','03e'),4);c.strings([(W('03b','a'),'D3 A3 D4'),(s,'B2 F#3 D4'),(W('03b','called')-1,'G2 D3 B3')],.12,end=W('03b','token')+2.5,arc=[(s-2,.4),(s,.9),(s+8,.6)],att=.6)
    for i,x in enumerate(Q):c.p('vlnP',s+.25*i,x,.35,.30);c.p('mar',s+.25*i,[M(x)-12],.3,.22);c.p('harp',s+.25*i,x,1.2,.2)
    b=W('03b','each');[c.p('vlaP',b+i,['D4','A3','B3'][i],.35,.18) for i in range(3)];tok(c,W('03b','token',r=4),.36)
    s=R2(at('snip','03f'),4);c.p('vib',W('03b','word'),'F#5',2,.26);c.p('harp',W('03b','word'),'F#4',2,.2);c.p('vlnP',s,'D5 A5',.4,.28);c.p('mar',s,'D5',.3,.24);c.p('mar',s+.5,'A5',.3,.24);c.p('harp',s+.5,'A4 E5',1.5,.2)
    # GPT-3's list, long
    b=W('03b','g.p.t');h=W('03b','fifty');e=s_('03h');P=[(b,'B2 F#3 D4'),(b+4,'G2 D3 B3'),(h-1,'A2 E3 C#4')];c.strings(P,.15,end=e+.3,arc=[(b,.5),(h,1.1),(e+.3,.6)],att=.5);bass(c,P,.28);a=W('03b','grew')
    n=int((h+1-a)*8)
    for i in range(n):u=i/n;c.p('harp' if i%2 else 'xyl',a+i*.125,[pent(round(1+12*u)+[0,3,1,4,2,5][i%6])],.4,.09+.09*u)
    c.roll('harp',h+.5,'A3 E4 G4 C#5 E5 A5',2.5,.28,sp=.05)
    # these brass tablets: twenty-four of them, every one with its own note
    a=W('03b','this');c.strings([(a,'D3 A3 D4 F#4')],.12,end=s_('03j')+1.,arc=[(a,.5),(a+4,1),(a+8,.5)],att=.5);c.p('basP',a,'D2',2,.3)
    for i,x in enumerate(ev.RD['voc']):c.p('harp',a+.5+i*.25,N[x],.3,.18+.03*(i%4==0),rel=.35);c.p('bell',a+.5+i*.25,[M(N[x])+12],.8,.09)
    # the question
    D=[(R2(z['t']/BEAT,8),z['word']) for z in E('down',s_('03j'),e_('03j'))];a=W('03c','so');c.strings([(a,'D2 D3 A3')],.13,end=D[0][0]+.1,arc=[(a,.4),(a+3,1),(D[0][0],.8)],att=1.2,rel=.4)
    for i,b in enumerate(np.arange(a+1.5,D[0][0]-.1,.5)):
        if i%4!=3:c.p('vlaP',b,'D4' if i%2==0 else 'A3',.3,(.16 if i%4==0 else .11))
    H=['C#3 A3 E4','D3 A3 D4','B2 F#3 D4','F#2 A3 D4','G2 B3 D4']
    for i,(b,x) in enumerate(D):n=D[i+1][0]-b if i<4 else None;c.word(b,x,.50,d=n);c.p('celP',b,H[i].split()[0],1.2,.34);c.p('vlaP',b,H[i].split()[1],.5,.2)
    c.strings([(b,H[i]) for i,(b,_) in enumerate(D)],.19,end=D[-1][0]+3.2,arc=[(D[0][0],.6),(D[3][0],1),(D[4][0],1.1),(D[4][0]+3.2,.4)],att=.2,rel=1.)
    # without the photograph
    b=W('03d','so');z=at('away','03k');c.tune('clar',W('03d','machine'),'B4:1 A4:.5 F#4:2',.24);c.strings([(b-1,'E3 B3 G4'),(R2(z),'A2 E3 C#4')],.15,end=s_('04a')+.2,arc=[(b-1,.4),(z,1),(z+2,.7)],att=.8,rel=.5)
    for i in range(9):c.p('harp',z+i*.1,[M('A5')-[0,2,3,5,7,8,10,12,14][i]],.2 if i<8 else 1.5,.27-.012*i,rel=.25)
def c4(c):                                                                     # thirteen numbers; the corner
    b=W('04a','embedding',r=4);emb(c,b,.34);a=W('04a','the');P=[(b,'D3 A3 F#4'),(a+3,'B2 F#3 D4'),(W('04a','every'),'G2 D3 B3'),(W('04a','that'),'E3 B3 G4'),(W('04a','embedding',2),'D3 A3 F#4')];z=W('04a','here');c.strings(P,.15,end=z+1.5,arc=[(b,.5),(a+6,1),(z,.8),(z+1.5,.3)],att=.6);bass(c,P,.26)
    for i,x in enumerate('D4 . A4 D4 . B4 D4 . A4'.split()):
        if x!='.':c.p('vlaP',W('04a','work')-1+i*.5,x,.3,.17)
    b=W('04a','list',r=4);[c.p('vlnP',b+i*.25,[pent(4+[0,2,1,3,2,4][i])],.3,.2) for i in range(6)];emb(c,W('04a','embedding',2,4),.30)
    T=(ev.w('04a','cut')-.05+.6)/BEAT;st=.085/BEAT;V=STEPS('TEA')                 # the numbers land on the steps of TEA
    for i,x in enumerate(V):c.w.n('harp',c.T(T+i*st),x,2,.32,hum=0);c.w.n('vib',c.T(T+i*st),x+12,1.5,.20,hum=0)
    b=W('04a','higher');c.strings([(T,'B2 F#3 D4'),(b,'G2 D3 B3'),(b+3.5,'A2 E3 C#4')],.14,end=W('04a','every',2)+2.5,arc=[(T,.4),(b+3,1),(b+7,.5)],att=.6)
    c.p('harp',b-.5,'F#4',1.5,.26);c.p('harp',b,'A5',2,.32);c.p('vib',b,'A5',1.5,.24);b=W('04a','bigger');c.m.leg('clar',[(c.T(b-.25),.5*BEAT,'F#4'),(c.T(b+.25),1.2*BEAT,'A5')],.26,att=.04)
    b=W('04a','thirteen')-.25
    for i,x in enumerate(V):c.p('mar',b+i*.25,[x-12],.3,.24*(1.15 if i%4==0 else .9));c.p('vlaP',b+i*.25,[x-12],.3,.15)
    # the corner: TEA, CAT, both together, and HOT
    f=W('04b','corner');a=lambda x:E('down',s_('04b'),e_('04b'),word=x)[0]['t']/BEAT;TC,CC,HC=CORN('TEA'),CORN('CAT'),CORN('HOT')
    P=[(f-1,'D3 A3 F#4'),(W('04b','cat'),'B2 F#3 D4'),(W('04b','nearly'),'G2 D3 B3'),(W('04b','things'),'D3 A3 F#4'),(R2(a('HOT')),'E3 B3 G#3'),(W('04b','way'),'A2 E3 C#4'),(W('04b','similar'),'D3 A3 F#4')];c.strings(P,.14,end=e_('04b')+.2,arc=[(f-1,.4),(f+5,.9),(f+10,.8),(f+13,1),(f+18,.4)],att=.5);bass(c,P,.26)
    def corner(k,b,L,v,o=0,st=.25):
        for i,x in enumerate(L):c.p(k,b+i*st,[x+o],.9 if k in('harp','vib') else .3,v*(1.1 if i==3 else .95))
    corner('harp',f+.25,TC,.30);b=W('04b','tea',r=4);corner('vib',b,TC,.32);corner('vlnP',b,TC,.22);b=R2(a('CAT'),4);corner('up',b,CC,.32);corner('vlnP',b,CC,.22)
    b=W('04b','nearly');corner('vib',b,TC,.28);corner('up',b,CC,.26,-12);corner('harp',b,CC,.2,-12);b=R2(a('HOT'),4);corner('clarK',b,HC,.32);corner('vib',b,HC,.30);b=W('04b','another');corner('clarK',b,HC,.28,-12);corner('mar',b,HC,.24)
    b=W('04b','similar');corner('vib',b,TC,.26);corner('up',b,CC,.24,-12);corner('harp',b+1.25,TC,.24)
def c5(c):                                                                     # a rod, a lever, a pulley: a weight. Eight of them on one string. Everything that can be set
    b=W('05a','weight',r=4);wgt(c,b,.40);a=W('05a','the');P=[(b,'D3 A3 D4'),(a+3,'B2 F#3 D4'),(W('05a','so'),'G2 D3 B3'),(W('05a','number',1),'D3 A3 D4')];c.strings(P,.13,end=W('05a','rod')+1,arc=[(b,.5),(a+6,1),(a+12,.6),(a+16,.4)],att=.7)
    q=ev.S.by['05b'];U=q['kin']['o']['u'];wt=q['kin']['o']['wt'][0][3]         # the bassoon is the rod, the harp the string: it goes as far as the pulley lets it
    for x,y in zip(U,U[1:]):
        b0,b1=x[0]/BEAT,y[0]/BEAT;u0,u1=x[1][1],y[1][1];d=u1-u0
        if abs(d)<.02:continue
        k=ev.ev(wt,(x[0]+y[0])/2);n=min(8,max(2,round(abs(d)*7)));T_=[b0+(b1-b0)*(.1+.8*i/n) for i in range(n+1)];D=[7*(u0+d*i/n) for i in range(n+1)];home=abs(u1)<.05
        if home and b1-b0<1.:                                                  # back to its place: quick and light
            for i in range(0,n+1,2):c.p('vlaP',T_[i],[deg(D[i])],.25,.13)
            continue
        c.m.leg('bsn',[(c.T(T_[i]),((T_[i+1] if i<n else T_[i]+.7)-T_[i])*BEAT,deg(D[i])-12) for i in range(n+1)],.29,arc=((0,.7),(.85,1.),(1,.7)),att=.04,xf=.05)
        if b0<W('05a','rod')-1:continue                                        # there is no pulley to be seen yet
        if abs(k)<.05:c.p('harp',T_[0],'D4',1.,.24);c.p('harp',T_[-1],'D4',1.5,.24);c.p('vlaP',T_[0],'D4',.3,.2);c.p('vlaP',T_[-1],'D4',.3,.2);continue
        z=None
        for i in range(n+1):
            v=deg(k*D[i])
            if v!=z:c.p('harp',T_[i],[v],(b1-b0)/n if i<n else 2,.30*(.8+.3*i/n),**(dict(rel=.3) if i<n else {}));c.p('vlaP' if v<74 else 'vlnP',T_[i],[v],.35,.2);z=v
        c.p('vib',T_[-1],[v],1.5,.22)
    for x,y in zip(wt,wt[1:]):                                                 # the pulley is moved along
        b0,b1=x[0]/BEAT,y[0]/BEAT
        if abs(y[1]-x[1])>.02:L=[deg(7*(x[1]+(y[1]-x[1])*i/5)) for i in range(6)];[c.p('harp',b0+(b1-b0)*i/5,[v],.2,.16,pan=0,rel=.3) for i,v in enumerate(L)]
    r=W('05a','right');h=W('05a','halfway');m=W('05a','in');o=W('05a','other');s=W('05a','so',2);P=[(W('05a','lever')-1,'D3 A3 E4'),(r,'D3 A3 F#4'),(h,'B2 F#3 D4'),(m,'E3 A3 D4'),(o-1,'G2 D3 B3'),(s,'A2 E3 C#4'),(W('05a','called'),'D3 A3 F#4')]
    e=W('05a',"it's");c.strings(P,.12,end=e+.5,arc=[(P[0][0],.5),(r+1,.9),(m+1,.5),(s+4,1.1),(e+.5,.4)],att=.6);bass(c,P[1:],.26);b=W('05a','weight',2,4);wgt(c,b,.40);c.p('vib',b+.5,'A5',2,.28);c.p('harp',b+.5,'D4 F#4 A4',2,.24)
    b=W('05a','heavy');c.m.leg('tuba',[(c.T(b),.5*BEAT,'D2'),(c.T(b+.5),.9*BEAT,'D2')],.26,att=.03);c.p('basP',b,'D1',1,.34);c.p('fluK',b+1.25,'A5',.2,.26);c.p('fluK',b+1.5,'D6',.3,.28);c.p('bell',b+1.5,'D7',1,.12)
    # one string, eight pulleys: every one adds its note
    g=W('05b','adds');n=W('05b','eight',2);CH=['D3','A3','D4','E4','F#4','A4','B4','D5'];z=W('05b','and')
    for x,k in zip(CH,ev.S.by['05c']['kin']['o']['u'][2::2]):q=k[0]/BEAT;i=CH.index(x);c.p('harp',q,x,4,.33);c.p('vlaP' if i<5 else 'vlnP',q,x,.6,.29);c.strings([(q,x)],.15,end=z+2.,arc=[(q,.5),(n,1.1),(z,1.),(z+2.,.3)],att=.2,rel=.5)
    c.p('basP',g+.5,'D2',1.5,.38);c.p('basP',n,'A1',1,.32);c.roll('harp',n,'D4 A4 B4 D5 F#5',2,.26)
    # most of what a language model does: the same figure in more and more hands
    e=s_('05e');f=[z,z+3,z+5.5,z+8];P=[(f[0],'D2 A2 F#3 D4 A4'),(f[1],'B1 A2 F#3 D4 B4'),(f[2],'G1 B2 G3 D4 B4'),(f[3],'A1 C#3 G3 E4 C#5')];c.strings(P,.22,end=e+.1,arc=[(z,.6),(f[2],.9),(e-.5,1.25),(e+.1,1.1)],rel=.12,att=.3)
    for j,(b,ch) in enumerate(P):
        y=P[j+1][0] if j+1<len(P) else e;x=ch.split()[0];c.p('basP',b,x,1.4,.42+.02*j);c.p('basP',b+1.5,[M(x)+12],.6,.28);c.clock('vlaK',b,y,.24+.02*j,-1,arc=[(z,.8),(e,1.3)])
        if j>=1:c.clock('harp',b,y,.23,ph=2,arc=[(z,.6),(e,1.25)])
        if j>=2:c.clock('mar',b,y,.23,st=.25,arc=[(f[2],.6),(e,1.3)]);c.clock('vlnK',b,y,.25,ph=1,arc=[(f[2],.6),(e,1.3)])
    # count them: pulleys, steps, small settings
    a=W('05c','count');p=W('05c','pulley');t=W('05c','step');l=W('05c','setting');k=W('05c','and',2);y=W('05c','adjusted');G=W('05c','g.p.t')
    c.p('basP',R2(e),'D2',2,.42);c.strings([(R2(e),'D3 A3 D4 F#4'),(t,'B2 F#3 D4 F#4'),(l-1,'G2 D3 B3 G4'),(k,'A2 E3 C#4 G4')],.15,end=G+.2,arc=[(e,.8),(k,.8),(y,1.2),(G+.2,.9)],att=.3)
    i=0;b=p
    while b<y+.3:
        if b<t or b>=k:c.p('harp',b,[pent([3,5,4,6,5,7,6,8][i%8])],.6,.19)
        if t<=b<l or b>=k:c.p('mar',b,[pent([8,6,7,5,6,4,5,3][i%8])],.2,.22);c.p('vlaP',b,[pent([8,6,7,5,6,4,5,3][i%8])-12],.2,.14)
        if b>=l and i%2==0:c.p('bell',b,[pent([5,7,6,8][i//2%4])+12],.6,.17);c.p('vlnP',b,[pent([5,7,6,8][i//2%4])],.3,.18)
        b+=.25;i+=1
    c.p('basP',k,'A1',1.4,.36);c.p('basP',k+2,'A2',1.,.28);c.p('basP',k+4,'A1',1.,.34)
    # a hundred and seventy-five billion
    h=W('05c','hundred',2);n=W('05c','billion');z=W('05c','when');P=[(G,'G1 D3 B3 D4 B4'),(h-.5,'E2 E3 B3 G4 B4'),(n-1,'A1 E3 A3 E4 C#5'),(n,'D2 D3 A3 F#4 D5')];c.strings(P,.30,end=z+4,arc=[(G,.35),(h,.7),(n-.2,1.25),(n+.5,1.3),(z,.5),(z+4,.2)],att=.35,rel=1.2);bass(c,P,.42)
    for i in range(int((n-G)*8)):u=i/((n-G)*8);c.p(('harp','xyl','mar')[i%3],G+i*.125,[pent(round(2+13*u)+[0,3,1,4,2,5,3][i%7])],.4,.10+.16*u)
    c.m.leg('horn',[(c.T(G),(h-G)*BEAT,'D4'),(c.T(h),(n-h)*BEAT,'E4'),(c.T(n),2.6*BEAT,'F#4')],.36,arc=((0,.5),(.7,1.1),(1,.6)),rel=1.);c.roll('harp',n,'D3 A3 D4 F#4 A4 D5 F#5',4,.36);c.p('cym',n,[64],4,.16)
    b=W('05c','people');c.tune('clar',b,'A4:1 F#4:.5 E4:1 D4:2',.24);b=W('05c','counted');c.p('harp',b,'A3 E4 G4',2.5,.24);c.p('celP',b,'A2',1.5,.26);c.strings([(b-1,'A2 E3 G3 C#4')],.13,end=s_('06a')+.3,arc=[(b-1,.3),(b+1,1),(b+3,.7)],att=.7)
def c6(c):                                                                     # the question goes in; it begins to answer; the word that matters
    k=at('key','06a');c.p('up',k,N['TEA'],2.5,.34,rel=1.);c.p('vlaP',k,[M(N['TEA'])-12],.4,.26);b=W('06a','now');c.strings([(b,'D3 A3 D4 F#4')],.13,end=k+2,arc=[(b,.4),(b+2,1),(k+2,.5)],att=.5)
    L=E('land',s_('06c'),e_('06c')+.5);a=W('06a','tablets');b0=L[0]['t']/BEAT;c.clock('vlaP',a,b0,.17,-1,arc=[(a,.5),(b0,1.2)]);c.p('basP',a,'A1',1.4,.32);c.strings([(a,'A2 E3 C#4 G4')],.15,end=b0,arc=[(a,.5),(b0,1.2)],att=.5,rel=.2);c.lands(b0-.1,b0+2.5,.50)
    z=L[-1]['t']/BEAT;x=W('06a','context');f=W('06a','all');P=[(z,'G2 D3 B3 D4'),(f+1,'E3 G3 B3 E4'),(f+4,'F#3 A3 D4 F#4'),(x-1,'G3 B3 D4 G4'),(W('06a','window'),'D3 A3 F#4 A4')];c.strings(P,.17,end=s_('06e')+.4,arc=[(z,.8),(f+2,.7),(x,1.15),(x+3,.6)],att=.5);[c.p('celP',b,ch.split()[0],1.6,.26) for b,ch in P]
    c.tune('flu',f,'B4:1.5 D5:1 E5:1.5 A5:2.5 .:.5 B5:2.5',.22,arc=((0,.7),(.6,1),(1,.6)));c.roll('harp',W('06a','window'),'D4 F#4 A4 D5 F#5',3,.28,sp=.05)
    # it runs
    b=R2(s_('06e'),1);G=[(b,'D2 A2 F#3 D4'),(b+4,'B1 A2 F#3 D4'),(b+7,'G1 B2 G3 D4')];e=W('06b','all');c.strings(G,.15,end=e+.5,arc=[(b,.6),(b+5,1.),(e+.5,.7)],att=.3);c.clock('harp',b,e,.19,arc=[(b,.6),(b+4,1.1)]);c.clock('vlaP',b,e,.19,-1,arc=[(b,.7),(b+4,1.1)]);c.clock('mar',b+2,e,.15,st=.25,ph=2,arc=[(b+2,.5),(e,1.)])
    for j,(q,ch) in enumerate(G):x=ch.split()[0];c.p('basP',q,x,1.2,.38);c.p('basP',q+1.5,[M(x)+12],.6,.26);c.p('basP',q+2.5,[M(x)+7],.6,.26)
    c.lands(s_('06g'),e_('06g'),.48)
    # flattery
    i=W('06b','because');y=W('06b','sycophantic');r=W('06b','like',2);e=s_('06i');P=[(e-9.5,'D3 F#3 A3 D4'),(i,'G2 G3 B3 D4'),(i+2,'E3 G3 B3 E4'),(y-1,'A2 G3 C#4 E4'),(y+1.25,'D3 F#3 A3 D4')];P[0]=(W('06b','all')+.5,P[0][1]);c.strings(P,.13,end=e+.2,arc=[(P[0][0],.6),(y,1.1),(e+.2,.5)],att=.3)
    b=W('06b','answers');c.tune('horn',b,'D4:.5 D4:.25 F#4:.75 A4:1.25',.26,att=.03,arc=((0,.9),(.7,1.1),(1,.8)));c.tune('horn',i,'B3:.5 B3:.25 D4:.75 G4:1.25',.24,att=.03)
    c.m.leg('vlnS',[(c.T(y),.75*BEAT,'E5'),(c.T(y+.75),.5*BEAT,'C#6'),(c.T(y+1.25),1.5*BEAT,'D6')],.36,rel=.6,xf=.13);[c.p('bell',y+1.25+q*.25,x,.6,.15) for q,x in enumerate(('D6','A6','F#6','A6'))]
    c.seq('bsnK',r+.25,.5,'F#2 A2 D3',.34,d=.25)                                  # like real AIs
    # each new word goes in with the others
    b=R2(s_('06i'),1);e=s_('06k');G=[(b,'D2 A2 F#3 D4'),(b+3,'G1 B2 G3 D4'),(b+5,'A1 E3 G3 C#4'),(b+7,'D2 A2 F#3 D4')];c.strings(G,.14,end=e+1,arc=[(b,.7),(b+6,1.),(e+1,.6)],att=.3);c.clock('harp',b,e,.17);c.clock('vlaP',b,e,.17,-1);bass(c,G,.35);c.lands(s_('06j'),e_('06j'),.48)
    # this one slowly
    b=W('06c','next')-.5;t=W('06c','three');P=[(b,'B2 F#3 D4'),(b+4,'G2 D3 B3 E4'),(W('06c','let'+"'s"),'A2 E3 A3 D4'),(W('06c','slowly'),'A2 E3 G3 C#4')];c.strings(P,.15,end=t+1.5,arc=[(b,.5),(b+4,1),(t,.6),(t+1.5,.3)],att=.7);c.clock('harp',b,W('06c','slowly')+1,.13,st=1.,arc=[(b,1),(b+8,.7)]);bass(c,P,.26)
    a=W('06c','looks',r=4);back(c,a,.34);g=W('06c','gives',r=4);scores(c,g,.28,.25,10);p=at('touch','06p');c.strings([(a,'D3 A3 D4'),(g,'E3 A3 E4'),(R2(p)-1,'A2 E3 G4')],.13,end=p,arc=[(a,.6),(g,.8),(p,1.3)],att=.4,rel=.1);pick(c,p,.42);c.roll('harp',p,'D3 A3 D4 F#4',2.5,.30);c.p('basP',p,'D2',1.8,.38)
    c.strings([(p,'D3 A3 F#4')],.15,end=p+2.4,arc=[(p,1),(p+2.4,.3)],att=.08)
def c7(c):                                                                     # one: it looks back. The question finds its words; four dials; without the wheel
    a=W('07a','first');b=W('07a','looks',r=4);back(c,b,.34,.25);t=W('07a','tea');c.strings([(a,'D3 A3 D4'),(b+1.5,'B2 A3 D4'),(t,'G2 B3 D4'),(t+4,'E3 B3 G4')],.14,end=W('07a','that',1)+2,arc=[(a,.5),(t,.9),(t+8,.5)],att=.5);bass(c,[(a,'D2'),(t,'G1')],.30)
    for x,n in(('the',1),('tea',1),('is',1)):q=W('07a',x,n,4);c.p('up',q,N[x.upper()],2,.26);c.p('vlaP',q,[M(N[x.upper()])-12],.3,.16)
    for z in E('down',s_('07b'),e_('07b')):c.word(R2(z['t']/BEAT,4),z['word'],.42,d=1.2);c.p('vlaP',R2(z['t']/BEAT,4),[M(N[z['word']])-12],.4,.2)
    b=W('07a','so');P=[(b-2.5,'A2 E3 C#4'),(b+1,'D3 A3 D4'),(W('07a','matter')-1,'E3 B3 E4')];c.strings(P,.14,end=W('07b','is',1)+.5,arc=[(b-2,.5),(b+3,1),(b+6,.6)],att=.5);c.clock('harp',b,W('07a','matter')+.5,.14,arc=[(b,.6),(b+4,1)])
    # IS is the newest word; three of its numbers say what to look for
    b=W('07b','is',1,4);c.p('up',b,'E5',2,.30);c.p('harp',b,'E4',2,.22);t=W('07b','three');K=['E4','A4','B4']
    for i,x in enumerate(K):c.p('vib',t+.25*i,x,1.5,.32);c.p('vlnP',t+.25*i,x,.3,.24)
    k=W('07b','kind');h=W('07b','whereabouts');[c.p('vib',k+.25*i,x,1.5,.28) for i,x in enumerate(K[:2])];c.p('vib',h,K[2],2,.30);c.p('harp',h,'B3 B4',1.5,.2);r=s_('07f');c.strings([(b,'E3 B3 E4'),(t,'D3 A3 D4'),(k,'G2 D3 B3'),(h,'A2 E3 A3')],.13,end=r+.5,arc=[(b,.5),(k,1),(r,.6)],att=.5)
    # the ring turns
    r=R2(r,1);e=s_('07h');P=[(r,'D2 A2 D4'),(r+4,'B1 F#3 D4'),(R2(e-2.5),'G1 D3 B3')];c.strings([(b,ch.replace('D2 A2','D3 A3').replace('B1','B2').replace('G1','G2')) for b,ch in P],.12,end=e+.5,arc=[(r,.6),(e-2,1),(e+.5,.6)],att=.5);bass(c,P,.30)
    c.reads(s_('07f'),e_('07g'),'vib',.40,weigh=1);c.reads(s_('07f'),e_('07g'),'harp',.40,-1,weigh=1);c.clock('vlaP',r,e,.13,-1,arc=[(r,.7),(e-1,1.2)])
    # the voice waits: THE goes past, then TEA, then HOT, each as loud as it fits
    c.reads(s_('07h'),e_('07h'),'vib',.52,weigh=1);c.reads(s_('07h'),e_('07h'),'harp',.52,-1,weigh=1);t,h=[at('pins','07h',i) for i in(1,2)];z=s_('07i')
    c.strings([(at('pins','07h'),'E3 A3'),(t,'D3 A3'),(h,'D3 A3')],.13,end=z+.2,arc=[(e,.4),(t,.7),(h,1.1),(z,.7)],att=.4);c.strings([(t,'F#4'),(h,'F#4')],.14,end=z+.2,arc=[(t,.7),(z,1)],att=.2);c.strings([(h,'A4')],.17,end=z+.2,arc=[(h,1),(z,.7)],att=.1);c.p('basP',t,'D2',1.5,.26);c.p('basP',h,'D2',2,.38);c.roll('harp',h,'D3 A3 D4 F#4',2.5,.24)
    # four dials: four numbers of every word, as many as its weight
    e=W('07c','count',end=1);P=[(R2(z),'D3 A3 D4'),(W('07c','dials'),'B2 F#3 D4'),(W('07c','better'),'G2 D3 B3 E4'),(W('07c','count')-1.5,'A2 E3 C#4 F#4')];c.strings([(b,ch if len(ch.split())==4 else ch+' D4') for b,ch in P],.14,end=s_('07j')+.6,arc=[(z,.5),(e-3,.9),(e,1.25),(s_('07j')+.6,1.2)],att=.4,rel=.3);bass(c,P,.30)
    for q in E('pins',s_('07i'),e_('07i')):
        V=STEPS(q['word'])[2:6];b=q['t']/BEAT;g=.10+.55*(q.get('a') or 0)**.8
        for i,(k,x) in enumerate(zip(('celP','vlaP','vlnP','harp'),V)):c.p(k,b+.07*i,[x-(24 if k=='celP' else 12 if k=='vlaP' else 0)],.6,g);c.p('harp',b+.07*i,[x-12],1.5,g*.6)
    # that is called attention
    b=W('07c','attention')-1.5;f=W('07c','tea',r=4);h=W('07c','hot',r=4);l=at('lift','07l');P=[(b,'D2 A2 F#3 D4'),(b+4,'B1 A2 F#3 D4'),(b+7,'G1 B2 G3 D4'),(b+9.5,'A1 A2 G3 C#4'),(f,'D2 A2 F#3 D4'),(h+2,'B1 A2 F#3 D4'),(h+4.5,'G1 B2 G3 D4')]
    P=[q for q in P if q[0]<l-1.5];HP=['D4 A4 D5 F#5','D4 A4 B4 F#5','D4 G4 B4 F#5','E4 A4 D5 E5','D4 A4 D5 F#5','D4 F#4 B4 D5','D4 G4 B4 E5'];c.strings(P,.22,end=l+.03,arc=[(b,.7),(b+7,1.1),(f,1.),(l-1,.8),(l,.9)],rel=.07)
    for j,(b0,ch) in enumerate(P):
        y=P[j+1][0] if j+1<len(P) else l;c.p('basP',b0,ch.split()[0],1.6,.32)
        for i in range(int((y-b0)*2)):c.p('harp',b0+i*.5,HP[j].split()[[0,1,2,3,2,1][i%6]],1.4,.20*wave(b0+i*.5,6,.18),**(dict(rel=.05) if j==len(P)-1 else {}))
    c.tune('vlnS',b,'E5:1.5 D5:1 F#5:1.5 A5:1.5 B5:3.5 A5:1',.34,arc=((0,.8),(.6,1.),(1,.7)));c.word(f,'TEA',.42,d=1.2);c.word(h,'HOT',.46);c.reads(s_('07k'),l,'vib',.34,weigh=1)
    # the wheel is off: nothing gets through, and the machine talks nonsense twice
    for i,z in enumerate(E('idx',l,e_('07l'))):c.p('basP',z['t']/BEAT,'D2',.2,.30,cut=320,rel=.05,send=.3);c.p('up',z['t']/BEAT,'D2',.15,.16,cut=260,rel=.04,send=.3) if i%2==0 else None
    c.lands(s_('07m'),e_('07n')+.3,.40)
    for sh in('07m','07n'):
        L=E('land',s_(sh),e_(sh)+.2);i=[k for k,z in enumerate(L) if z['word']=='THE'][-1]
        for z in L[i:]:c.p('bsnK',z['t']/BEAT,[M(N[z['word']])-24],.3,.36);c.p('vlaP',z['t']/BEAT,[M(N[z['word']])-12],.3,.2)
    b=W('07d','it',2)-.5;p=at('put','08a');c.tune('clar',b,'B4:1 A4:1 E4:3',.27);c.strings([(b,'E3 G3 B3'),(b+3,'A2 E3 B3'),(R2(p)-1,'A2 E3 C#4')],.14,end=p,arc=[(b,.3),(b+3,1),(p-2,.7),(p,.9)],rel=.15);c.p('celP',b+3,'A2',2,.26);c.reads(s_('07p'),e_('07p'),'mar',.2,-1)
def c8(c):                                                                     # two: every word gets a score; twelve strings with a catch, twenty-four rods. Three: one is picked
    p=at('put','08a');c.roll('harp',p,'D3 A3 D4 F#4 A4 D5',3,.36);c.p('basP',p,'D2',2,.42);a=W('08a','so');s=W('08a','still')
    P=[(p,'D2 A2 F#3 D4 A4'),(W('08a','dials'),'B1 A2 F#3 D4 F#4'),(s-.5,'G1 B2 G3 D4 G4'),(W('08a','say'),'A1 A2 E3 D4 G4')];m=W('08a','for');c.strings(P,.18,end=m+.4,arc=[(p,1.),(p+2,.6),(s,.9),(m,.7),(m+.4,.5)],att=.12);bass(c,P[1:],.32);c.clock('harp',a,W('08a','say'),.15,arc=[(a,.6),(s,1.)])
    c.word(W('08a','tea',r=4),'TEA',.30,d=1.);c.word(W('08a','hot',r=4),'HOT',.32,d=2.);scores(c,W('08a','work',r=4),.26,.25,8)
    # MOON and HOT: NOT HOT. CAT and HOT: PERHAPS HOT
    x=W('08a','cat');wo=W('08a','working')
    for b,y,v in((W('08a','moon'),'MOON',.3),(W('08a','hot',2),'HOT',.3)):c.p('up',b,N[y],1.6,v)
    b=W('08a','not',r=4);[(c.p('vib',q,N[y],d,.32,rel=.3),c.p('vlaP',q,[M(N[y])-12],.4,.24)) for q,y,d in((b,'NOT',.5),(b+.5,'HOT',1.5))]
    for b,y,v in((x,'CAT',.3),(W('08a','hot',4),'HOT',.3)):c.p('up',b,N[y],1.6,v)
    b=W('08a','perhaps',r=4);[(c.p('vib',q,N[y],d,.32,rel=.3),c.p('vlaP',q,[M(N[y])-12],.4,.24)) for q,y,d in((b,'PERHAPS',.7),(b+.75,'HOT',1.5))]
    c.strings([(m,'B2 F#3 D4'),(W('08a','not'),'G2 D3 Bb3'),(x,'E3 B3 G4'),(W('08a','perhaps'),'A2 E3 C#4'),(wo,'D3 A3 D4'),(wo+2,'A2 E3 C#4')],.14,end=s_('08d')+1,arc=[(m,.5),(x,.9),(wo,.7),(wo+4,1.1)],att=.4)
    # the wall of weights
    b=W('08b','dials');e=W('08b','some');P=[(b,'D2 A2 F#3 D4'),(b+4,'B1 A2 F#3 D4'),(b+6.5,'G1 B2 G3 D4')];c.strings(P,.15,end=e+.5,arc=[(b,.7),(e-1,1),(e+.5,.5)],att=.3);bass(c,P,.36);c.clock('vlaP',b,e,.18,-1);g=W('08b','eight')-1.5
    for i,y in enumerate(('D4','A4','D5','E5','F#5','A5','B5','D6')):c.p('harp',g+i*.25,y,2,.24)
    # some pull, some let out; far enough or not
    for a0,b0 in [(a/BEAT,b/BEAT) for a,b in ev.rods(ev.S.by['08f'])]:
        i=int((a0-s_('08f'))*2)
        if b0>e_('08f'):continue
        U=ev.S.by['08f']['kin']['o']['u'];u=lambda t:np.array(ev.ev(U,t*BEAT));d=float((u(b0)-u(a0)).sum());L=[deg(4+3*np.sign(d)*k/3) for k in range(4)];[c.p('harp',a0+(b0-a0)*k/3,[v],.25 if k<3 else .8,.24,rel=.3) for k,v in enumerate(L)];c.p('vlaP' if d<0 else 'vlnP',b0,[L[-1]],.4,.22)
    c.strings([(e,'D3 A3'),(W('08b','out'),'E3 B3')],.10,end=s_('08g')+1,arc=[(e,.6),(s_('08g')+1,.8)],att=.6)
    f=ev.rods(ev.S.by['08g'])[0];a0,b0=f[0]/BEAT,f[1]/BEAT;L=[deg(-7+i) for i in range(9)];c.m.leg('celA',[(c.T(a0+(b0-a0)*i/8),(b0-a0)/8*BEAT*(1 if i<8 else 2),x) for i,x in enumerate(L)],.36,arc=((0,.6),(.9,1.1),(1,.8)),att=.08,xf=.08,rel=.4)
    c.roll('harp',b0,'D4 F#4 A4 D5',2.5,.34);c.p('vib',b0,'D5 A5',2,.28);c.p('basP',b0,'D2',1.5,.36)
    f=ev.rods(ev.S.by['08h'])[0];a0,b0=f[0]/BEAT,f[1]/BEAT;L=[deg(-7+i) for i in range(4)];c.m.leg('celA',[(c.T(a0+(b0-a0)*i/3),(b0-a0)/3*BEAT*(1 if i<3 else .5),x) for i,x in enumerate(L)],.33,arc=((0,.7),(1,.9)),att=.08,xf=.08,rel=.05)
    b=W('08b','catch')+.75;c.p('basP',b,'D2',.2,.40,cut=400,rel=.05);c.p('celK',b,'D2',.2,.34);c.p('up',b,'D2',.15,.22,cut=300,rel=.04)
    # that is a neuron; which ones pass something on depends on the words
    b=W('08b','neuron');a=W('08b','string',3);c.strings([(a,'B2 F#3 D4'),(b,'G2 D3 B3')],.15,end=s_('08j')+.3,arc=[(a,.4),(b,1),(b+3,.7)],att=.7);c.p('vib',b,'A5',2,.32);c.p('harp',b,'D4 A4',2,.24)
    b=R2(s_('08j'));pull(c,b,Y,.125,.27);b=R2(s_('08k'));pull(c,b,YC,.125,.27);c.strings([(R2(s_('08j')),'D3 A3 F#4'),(b,'E3 B3 G4')],.13,end=s_('08l')+1,arc=[(s_('08j'),.8),(s_('08l')+1,.5)],att=.15)
    # the second wall, a string for every word
    a=W('08d','what');b=W('08d','second');k=W('08d','every');P=[(a+.5,'D2 A2 F#3 D4'),(b,'B1 A2 F#3 D4'),(b+3,'G1 B2 G3 D4'),(k,'A1 E3 G3 D4')];h=W('08d','each');c.strings(P,.16,end=h+.5,arc=[(a,.6),(k+2,1.1),(h+.5,.6)],att=.3);bass(c,P,.36);c.clock('vlaP',a+.5,h,.18,-1,arc=[(a,.7),(h,1.2)]);c.clock('mar',b,h,.15,st=.25,ph=1,arc=[(b,.5),(h,1.1)])
    for i in range(24):c.p('harp',k-2+i*.25,[pent(round(-3+i*.62))],1.5,.15+.006*i)
    # each string lifts a rod
    sc=W('08d','score');q=W('08d','cheese');P=[(h+.5,'D3 A3 D4 F#4'),(h+2.5,'E3 B3 E4 G4'),(h+4.5,'F#3 A3 F#4 A4'),(sc,'G3 B3 G4 B4')];c.strings(P,.18,end=q+.5,arc=[(h,.5),(sc,1.1),(q-1,.7),(q+.5,.3)],att=.4,rel=.6);c.tune('clar',h+.5,'D4:1 E4:1 F#4:1 A4:1 B4:1 D5:2.5',.25,arc=((0,.6),(.8,1),(1,.5)));scores(c,sc-.5,.22,.25,10)
    # CHEESE is low, NOT is higher, PERHAPS higher still, HOT the highest
    t=at('touch','09a');n=W('08d','not');n2=W('08d','not',2);p=W('08d','perhaps');hh=W('08d','hot',2)
    c.p('bsnN',q,'D3',1.4,.34,att=.05);c.p('basP',q,'D2',1.2,.32);c.p('harp',q,'D3',1.5,.24)
    c.p('vib',n,'Bb4',1.8,.34);c.p('harp',n,'Bb3',1.8,.26);c.p('vlaP',n,'Bb3',.5,.24);b=W('08d','that',r=4)+.25
    for i,y in enumerate(('THE','TEA','IS','NOT','HOT')):c.p('up',b+i*.5,N[y],1.,.20);c.p('vlaP',b+i*.5,[M(N[y])-12],.3,.13)
    c.p('vib',p,'C#5',1.8,.36);c.p('harp',p,'C#4 C#5',1.8,.28);c.p('vlnP',p,'C#5',.5,.24);c.p('vib',hh,'A5',2.5,.42);c.p('harp',hh,'A4 A5',2,.32);c.p('bell',hh,'A6',1,.2);c.p('vlnP',hh,'A5',.5,.28)
    c.strings([(q+.5,'D3 A3 D4'),(n,'G2 D3 Bb3'),(n2+2,'D3 A3 D4'),(p,'A2 E3 C#4'),(hh,'A2 E3 A3')],.13,end=t+.02,arc=[(q,.5),(p,.8),(hh,1.),(hh+4,.7),(t-.5,1.4),(t,1.3)],rel=.12,att=.4)
    # it picks
    b=W('08e','so');i=0
    for i,z in enumerate(np.arange(b+.5,t-.1,.5)):c.p('vlaK',z,'A3 D4' if i%2 else 'A3 E4',.3,.17+.022*i);c.p('basP',z,'A1',.4,.17+.018*i)
    c.roll('harp',t,'D3 A3 D4 F#4 A4 D5',3,.42);pick(c,t,.44);f=E('land',s_('09b'),e_('09b'))[0]['t']/BEAT;c.strings([(t,'D2 A2 F#3 D4 A4'),(R2(f),'D2 A2 F#3 D4 F#4')],.25,end=W('08e','stop')+.3,arc=[(t,1.1),(t+3,.75),(f+2,.6),(f+5,.5)],att=.06,rel=.4);c.p('basP',t,'D2',2,.46);c.lands(s_('09b'),e_('09d')+.3,.46);c.reads(s_('09c'),e_('09c'),'harp',.26,weigh=1)
    g=at('touch','09c');c.p('vib',g,'D5',1.5,.34);c.p('harp',g,'D4 A4',1.5,.24)
    # ... and there's the answer
    a=max(R2(E('land',s_('09d'),e_('09d')+.3)[-1]['t']/BEAT)+1.5,W('08e','answer'))
    for i,x in enumerate(A):b=a+i*.5;c.p('vib',b,x,2,.40);c.p('harp',b,[M(x),M(x)-12],2,.32);c.p('bell',b,[M(x)+12 if M(x)<80 else M(x)],1,.22);c.p('vlnP',b,[M(x)-12],.5,.26)
    c.strings([(a,'G2 D3 B3 G4'),(a+1.5,'A2 D3 A3 F#4'),(a+2.5,'A2 C#3 A3 E4'),(a+3.5,'D2 D3 A3 F#4')],.22,end=e_('09e')+.5,arc=[(a,.8),(a+2.5,1.05),(a+4,1.),(a+7,.25)],att=.1);[c.p('basP',b,x,1.,.38) for b,x in((a,'G1'),(a+1.5,'A1'),(a+2.5,'A1'),(a+3.5,'D2'))]
def c9(c):                                                                     # the photograph is cut up as well; warm tea
    b=W('08f','big');y=s_('09g');z=[R2(e['t']/BEAT,4) for e in E('photo',s_('09g'),e_('09g'))];P=[(b,'B2 F#3 D4 A4'),(b+4.5,'G2 D3 B3 G4'),(z[0],'D3 A3 D4 F#4'),(W('08f','like'),'E3 B3 E4 G4'),(W('08f','context'),'G2 D3 B3 D4'),(W('08f','looked'),'A2 E3 C#4 G4'),(R2(at('bulb','09h'),4),'D3 A3 D4 F#4')]
    e=e_('09h');c.strings(P,.16,end=e+.8,arc=[(b,.5),(z[0],1),(P[4][0],.8),(P[6][0],1.2),(e+.8,.4)],att=.4);bass(c,P,.28);c.clock('harp',b,y,.14,arc=[(b,.6),(y,1)])
    for i,(q,x) in enumerate(zip(z,('D4','A4','D5','E5','F#5','A5','B5','D6','F#6'))):c.p('harp',q,x,2,.32);c.p('mar',q,[M(x)-12 if M(x)>74 else x],.3,.22);c.p('vib',q,x,1.2,.2)
    c.tune('flu',W('08f','like'),'F#5:1 E5:.5 D5:1 E5:1.5',.22);b=W('08f','question');[c.p('vlaP',b+.25*i,[M(x)-12],.35,.22) for i,x in enumerate(Q)];back(c,W('08f','looked',r=4),.28)
    for q,x in zip([x['t']/BEAT for x in E('bulb',s_('09h'),e)],('A5','B5','D6')):c.w.n('bell',c.T(q),M(x)+12,1.5,.30,pan=-.2);c.w.n('vib',c.T(q),x,2,.30,pan=-.2)
    # it need not take the highest one. A slow waltz that leans more, the hotter the tea gets
    c.p('vib',W('09a','highest'),'A5',2,.28);c.p('harp',W('09a','highest'),'A4',2,.22);t0=R2(at('cup','09l'));bt=at('touch','09q');H=W('09a','hotter');hot=lambda b:max(0.,min(1.,(b-W('09a','controls'))/8)) if b<bt else .35
    c.strings([(W('09a','machine'),'G2 D3 B3 E4'),(W('09a','every'),'A2 E3 C#4 G4')],.14,end=t0+.3,arc=[(W('09a','machine'),.5),(t0-2,1),(t0+.3,.6)],att=.5)
    lean=lambda b:b+.12*hot(b)*math.sin(b*1.9);r=np.random.default_rng(11);H_=[('D2','F#3 A3'),('B1','F#3 B3'),('G1','G3 B3'),('A1','G3 C#4')]
    ml='F#4 . E4 | D4 . A3 | B3 . D4 | E4 . . | F#4 A4 G4 | F#4 . D4 | E4 F#4 G4 | A4 . . | B4 . A4 | G4 . F#4 | G4 A4 Bb4 | B4 . . '.replace('|','').split()
    def waltz(b,e,g=1.,k='clar',i=0,oc=0):
        while b<e-.7:
            x,ch=H_[i%4];h=hot(b);c.p('basP',lean(b),x,.9,.34*g);c.p('celP',lean(b),[M(x)+12],.8,.22*g)
            for q in(.5,1.):c.p('vlaP',lean(b+q),ch,.35,(.21+.05*h)*g,bend=float(r.normal(0,.28*h)))
            for q in range(3):
                y=ml[(i*3+q)%len(ml)]
                if y=='.' or b+q*.5>e-.6:continue
                d=.5 if ml[(i*3+q+1)%len(ml)]!='.' else 1.
                if k=='clar':c.m.n('clar',c.T(lean(b+q*.5)),y,BEAT*d,(.28+.05*h)*g,att=.05,bend=float(.5*h*math.sin(b*2.3+q)))
                else:c.p(k,lean(b+q*.5),[M(y)+oc],d*1.5,.26*g)
            b+=1.5;i+=1
    waltz(t0,bt-2.6);P=[(t0+3*i,ch) for i,ch in enumerate(('D3 A3 F#4','G2 B3 G4')*4) if t0+3*i<bt-4];c.strings(P,.11,end=bt-2.4,arc=[(t0,.5),(bt-6,1.2),(bt-2.4,.8)])
    for z in E('idx',s_('09n'),bt):c.p('mar',z['t']/BEAT+float(r.normal(0,.05)),[int(r.choice([74,76,78,81,83]))],.2,.2)
    c.seq('vlnP',bt-2.5,.5,'A5 G#5 G5 F#5 F5',.28,arc=(.8,1,1.2));c.seq('vlaP',bt-2.25,.5,'E5 Eb5 D5 C#5 C5',.2);c.p('vib',bt,'C#6',2.5,.38);c.p('harp',bt,'C#5 G4 E4',2.5,.30);c.p('basP',bt,'A1',2,.40);c.strings([(bt,'A2 E3 G3 C#4')],.18,end=bt+2,arc=[(bt,1),(bt+2,.6)],att=.08)
    L=E('land',s_('09r'),e_('09r')+.3);c.lands(L[0]['t']/BEAT-.1,L[-1]['t']/BEAT+.1,.46);x=L[-1]['t']/BEAT;c.strings([(L[0]['t']/BEAT,'G2 D3 B3'),(L[2]['t']/BEAT,'A2 E3 C#4'),(x,'D3 A3 F#4')],.15,end=x+2,arc=[(x-2,.8),(x+2,.4)],att=.15);c.p('basP',x,'D2',1.5,.34)
    # chatbots have it too: the waltz once more, lighter; one question, two answers
    b=max(R2(s_('09s')),x+1.2);b=R2(b);e=R2(at('send','09t'),4)-.2;waltz(b,e,.85,'harp',4,12);T=[t/BEAT for t,n in ev.S.by['09t']['p']['phone']['pic'] if n[0]=='z'];[ (c.p('up',q,y,1.6,.25),c.p('vib',q,y,1.6,.22)) for q,y in zip(T,('D5','F#5','E5','A5','C#6','B5','A5'))];c.strings([(R2(e)+.5,'D3 A3 F#4'),(R2(T[4]),'E3 A3 G4')],.12,end=e_('09t')+.6,arc=[(e,.5),(T[3],1),(e_('09t')+.6,.5)],att=.4)
def c10(c):                                                                    # everything at random; fifty-six questions; round after round; the corner; no one place
    b=W('10a','how')-.5;x=W('10a','nobody');k=at('rounds','10b');c.strings([(b,'E3 B3 D4 G4'),(b+4,'C#3 A3 D4 G4'),(x,'B2 F#3 D4 F#4')],.15,end=k,arc=[(b,.4),(b+3,1),(x+2,.8),(k,.5)],att=.7,rel=.3)
    for q,y,v in((b,'B4',.24),(b+.5,'E5',.24),(b+2.5,'D5',.22),(b+4,'A4',.22),(x,'F#4',.22),(x+.5,'B4',.22),(x+2,'D5',.22)):c.p('up',q,y,3,v,rel=1.)
    r=np.random.default_rng(4);n=20                                            # eight hundred rounds undone
    for i in range(n):u=i/n;c.p('harp' if i%2 else 'mar',k+i*.125,[pent(round(10-9*u)+[0,2,1,3][i%4])+int(round(r.normal(0,3.2*u)))],.4,.28-.06*u)
    b=k+2.6;z=W('10a','when')-.3
    while b<z:y=['celP','vlaP','vlnP','mar'][r.integers(4)];lo,hi={'celP':(40,62),'vlaP':(52,74),'vlnP':(62,84),'mar':(55,80)}[y];c.p(y,b,[int(r.integers(lo,hi))],.3,float(r.uniform(.18,.36)));b+=float(r.choice([.25,.5,.5,.75]))
    b=W('10a','when');[c.p('vlaP',b+.5*i,[M(x)-12+o],.35,.2) for i,(x,o) in enumerate(zip(Q,(3,-2,4,-3,2)))];c.p('basP',b,'C2',1.5,.26)
    for e in E('land',s_('10e'),e_('10e')+.3):c.word(e['t']/BEAT,'ROUND',.34);c.p('bsnK',e['t']/BEAT,'A2',.2,.36);c.p('vlaP',e['t']/BEAT,'A3',.3,.22)
    # fifty-six cards
    a=W('10b','so');f=W('10b','fifty-six');t=W('10b','take');P=[(a,'D3 A3 F#4'),(f-1,'G2 D3 B3 G4'),(f+2,'A2 E3 C#4 G4')];c.strings([(b,ch if len(ch.split())==4 else 'D3 A3 D4 F#4') for b,ch in P],.16,end=t+1.5,arc=[(a,.6),(f+1,1),(t,.7),(t+1.5,.3)],att=.4);bass(c,P,.32);L=[e['t']/BEAT for e in E('card',s_('10h'),e_('10h')+.3)];leaves(c,R2(L[0]),R2(L[-1])+.75,.30,.16,12,3,4)
    # one word: HOT's rod should be the highest there
    pl=at('plate','10i');h=W('10b','hot',r=4);[c.p('up',pl-.5+i*.5,N[x],1.5,.24) for i,x in enumerate(('THE','TEA','IS'))];c.word(h,'HOT',.36);b=W('10b',"hot's");hi=W('10b','highest');c.strings([(b,'D3 A3 D4'),(hi,'D3 A3 F#4')],.13,end=hi+2.2,arc=[(b,.5),(hi,1),(hi+2.2,.5)],att=.4);c.seq('harp',hi-1,.25,'D4 F#4 A4 D5 A5',.24,d=2)
    # which way to move it: this one up, the others down
    b=W('10b','for');u=W('10b',"hot's",2);o=W('10b','others');P=[(b,'B2 F#3 D4'),(b+3,'G2 D3 B3'),(u-.5,'A2 E3 C#4'),(o,'A2 D3 A3')];c.strings(P,.13,end=W('10b','computer'),arc=[(b,.5),(u,1),(o+1,.8)],att=.5);bass(c,P,.26);c.clock('vlaP',b,u-.5,.14,-1);c.seq('vlnP',u,.25,'E5 F#5 G5 G#5 A5',.30);c.seq('vib',u,.25,'E5 F#5 G5 G#5 A5',.24,d=.25,rel=.2)
    c.seq('vlaP',o-.25,.25,'A4 G4 F#4 E4 D4 C#4',.26,arc=(1.1,1,.8));c.seq('celP',o-.25,.25,'A3 G3 F#3 E3 D3 C#3',.24,arc=(1.1,1,.8))
    # a computer, for every word of every answer
    L=sorted({R2(e['t']/BEAT,8) for e in E('pick',s_('10k'),e_('10k'))});k=at('round','10l')
    for i,b in enumerate(L):c.p('mar',b,[74+[0,2,4,-1,5,2,7,4][i%8]],.25,.24);c.p('vlnP' if i%2 else 'vlaP',b,[74+[0,2,4,-1,5,2,7,4][(i+3)%8]-(0 if i%2 else 12)],.25,.18)
    c.strings([(L[0],'D3 A3 E4'),(R2(k)-1.5,'E3 A3 D4')],.12,end=k,arc=[(L[0],.5),(k,1.2)],att=.5,rel=.1)
    off=[(5,-3,6,-4,3),(4,-3,5,-3,3),(3,-2,4,-3,2),(2,-1,3,-1,2)]
    def shift(b,o,g=1.):
        "one round: the question, a little out of place"
        for i,x in enumerate(Q):c.p('vlaK' if i<3 else 'vlnK',b+i*.125,[M(x)-12+o[i]],.2,.28*g);c.p('mar',b+i*.125,[M(x)+o[i]],.2,.2*g)
        c.p('basP',b,'D2',.6,.32*g)
    shift(R2(k),off[0]);shift(R2(k)+1.5,off[1],.8);b=W('10b','tiny');[c.p('harp',b+.25*i,[pent(6+i%2)],.6,.2) for i in range(4)]
    b=W('10b','one');c.strings([(b-.5,'G2 D3 B3'),(W('10b','training'),'A2 E3 C#4')],.14,end=s_('10o')+.3,arc=[(b,.6),(b+2,1),(s_('10o'),.6)],att=.3);c.p('vib',b,'B5',1.5,.24);c.p('basP',b,'G1',1.4,.3)
    def run(b0,b1,k0,k1,v=.24):
        "many rounds one after another: the disorder grows less"
        b=b0;i=0
        while b<b1-.1:
            u=k0+(k1-k0)*(b-b0)/(b1-b0);z=(b-b0)/(b1-b0);x=pent(round(1+7*z)+[0,2,1,3][i%4])+int(round(r.normal(0,2.6*(1-u))));c.p('vlaK' if x<69 else 'vlnK',b,[x],.2,v*(.8+.4*z));c.p('mar',b,[x+12],.2,v*.6*(.8+.4*z)) if i%2==0 else None;b+=.125;i+=1
    for sh,nx,k0,k1,ch in(('10o','10p',0,.3,'G2 D3 B3'),('10q','10r',.35,.6,'E3 G3 C#4'),('10s','10t',.65,.85,'D3 A3 F#4')):
        q=at('rounds',sh);L=E('land',s_(nx),e_(nx)+.3);f=L[0]['t']/BEAT;run(R2(q,8),R2(f,8)-.1,k0,k1);c.lands(f-.1,L[-1]['t']/BEAT+.1,.42);l=L[-1]['t']/BEAT;c.strings([(R2(f),ch)],.14,end=l+1.2,att=.2)
        if nx=='10p':[c.p('bsnK',e['t']/BEAT,[M(N[e['word']])-24],.3,.3) for e in L if e['word'] in('GREAT','THE')]
    # eight hundred: all right
    q=at('rounds','10u');rr=W('10c','right');s6=s_('10v');run(R2(q,8),R2(s6),.9,1.,.28);b=R2(s6);P=[(b,'G1 D3 B3 D4 B4'),(rr-1,'A1 E3 C#4 E4 A4'),(rr,'D2 D3 A3 F#4 D5')];c.strings(P,.24,end=W('10d','remember')+1,arc=[(b,1.),(rr,1.2),(rr+2.5,.4)],att=.12,rel=.8);bass(c,P,.42);leaves(c,b,rr+1.2,.34,.2,14,6,4);c.roll('harp',rr,'D3 A3 D4 F#4 A4 D5',3,.32)
    # that corner again
    TC,HC=CORN('TEA'),CORN('HOT')
    def corner(k,b,L,v,o=0,st=.25):
        for i,x in enumerate(L):c.p(k,b+i*st,[x+o],.9 if k in('harp','vib','up') else .3,v*(1.1 if i==3 else .95))
    f=W('10d','corner');corner('harp',f,TC,.32);c.strings([(f,'D3 A3 F#4'),(W('10d','tea')-1,'B2 F#3 D4')],.13,end=W('10d','it')+.5,arc=[(f,.5),(f+3,1),(f+6,.6)],att=.5);corner('vib',W('10d','tea',r=4),TC,.28);corner('up',W('10d','cat',r=4),TC,.26,-12)
    a=W('10d','random');[c.p(['mar','vlaP','vlnP'][i%3],R2(b,4),[int(r.integers(58,84))],.3,.24) for i,b in enumerate(z['t']/BEAT for z in E('cut',a-1.2,a+1.6))]
    for y,k,o in(('moon','vib',0),('train','up',-12)):b=W('10d',y,r=4);corner(k,b,TC,.30,o);corner('vlnP' if o==0 else 'vlaP',b,TC,.20,o)
    for y,k,o in(('hot','clarK',0),('late','vib',0),('asleep','harp',0)):b=W('10d',y,r=4);corner(k,b,HC,.30,o);corner('vlnP',b,HC,.2,o)
    b=W('10d','moon');n=W('10d','nobody');z=e_('10x');P=[(b,'G2 D3 B3'),(W('10d','hot'),'E3 B3 G#3'),(W('10d','different'),'A2 E3 C#4'),(n,'B2 F#3 D4'),(W('10d','things'),'G2 D3 B3'),(W('10d','used'),'D3 A3 F#4'),(W('10d','similar'),'E3 B3 G4'),(W('10d','happens'),'A2 E3 C#4'),(W('10d','models'),'D3 A3 D4')];c.strings(P,.16,end=z+.6,arc=[(b,.7),(n,.7),(n+6,1.1),(z-2,1.),(z+.6,.5)],att=.5);bass(c,P,.28)
    for i,b in enumerate(np.arange(n+.5,z-1.5,2.)):corner(('harp','vlnP')[i%2],b,(TC,HC)[i%2],.17 if i%2==0 else .15)
    c.tune('vlnA',W('10d','words',2),'F#5:2 E5:1 D5:2 A5:3 G5:1.5 F#5:3',.2,arc=((0,.6),(.6,1.),(1,.6)),xf=.14)
    # no one place says it
    a=s_('10y');a=R2(a,1);sl=at('slide','10z');t=at('touch','10A1');P=[(a,'D2 A2 F#3 D4 A4'),(a+4,'B1 A2 F#3 D4 B4')];c.strings(P,.16,end=sl+.3,arc=[(a,.7),(sl-1,1.1),(sl+.3,.6)],att=.25);bass(c,P,.38,1);c.clock('vlaK',a,sl-.2,.20,-1);c.clock('harp',a,sl-.2,.18,ph=2);c.clock('mar',a+2,sl-.2,.16,st=.25)
    for b,y in((sl,'A5'),(at('slide','10B1'),'F#5')):[c.p('harp',b+i*.1,[M(y)-[0,2,3,5,7,9,10,12,14][i]],.2 if i<8 else 1.5,.26-.012*i,rel=.25) for i in range(9)]
    c.strings([(R2(sl)+.5,'E3 G3 B3'),(R2(t)-1.5,'A2 E3 G3')],.13,end=t,arc=[(sl,.6),(t,1.3)],att=.3,rel=.1);pick(c,t,.40);c.roll('harp',t,'D3 A3 D4 F#4',2.5,.32);c.p('basP',t,'D2',1.8,.40)
    b=W('10e','perhaps',r=4);c.p('vib',b,'C#6',1.4,.30);c.p('vib',b+.75,'A5',2,.30);c.p('harp',b,'C#5',1.4,.2);c.p('harp',b+.75,'A4',2,.2);a=W('10e','what');e=e_('10D1');c.strings([(R2(t),'D3 A3 F#4'),(a,'G2 D3 B3'),(a+2.5,'A2 D3 A3'),(R2(e)-1,'A2 E3 C#4')],.15,end=e+.2,arc=[(t,1),(a,.7),(e,1.)],att=.1)
    H=['D4','A4','F#5','B4','E5','A5','D5','F#4','B5','G4','D6','E4','C#5','F#6','A3','E6'];[c.p(('harp','vib','bell')[i%3],a+.5+i*.25,[M(H[i%16])+(12 if i%3==2 and M(H[i%16])<84 else 0)],1.6,(.2,.16,.12)[i%3],pan=float([-.7,.5,.1,-.3,.8,-.5,.3,.7][i%8])) for i in range(int((e-a-.6)*4))]
    # the big models: a sea of cards; then the key
    b=R2(s_('10E1'));f=at('clamped','10F1');i=W('10f','internet');P=[(b,'D2 D3 A3 F#4 A4'),(b+3.5,'B1 D3 A3 F#4 D5'),(b+6,'G1 D3 B3 F#4 D5'),(i,'A1 E3 A3 G4 D5')];c.strings(P,.24,end=f,arc=[(b,.6),(b+4,1.),(i,1.25),(i+3,1.),(f,1.35)],att=.4,rel=.045);bass(c,P,.40);c.tune('vlnA',b+1,'A5:2 F#5:1.5 B5:3.5 A5:2.5',.23,arc=((0,.6),(.6,1.),(1,.7)),xf=.14,rel=.2);c.clock('harp',b,f,.18,arc=[(b,.6),(f,1.25)],rel=.06)
    c.p('basP',f,'D1',.3,.5,cut=700,rel=.05);c.p('up',f,'D1 D2',.2,.3,cut=500,rel=.05);a=W('10f','talking')-.5;j=0
    while a+j*2<e_('10G1')-1.2:                                                # all night the same
        for i,x in enumerate(A):t=c.T(a+j*2+i*.25);c.m.n('bell',t,M(x)+12,.5,.19,hum=0);c.m.n('harp',t,x,.5,.21,hum=0);c.m.n('mar',t,M(x)-12,.25,.16,hum=0)
        j+=1
def c11(c):                                                                    # no photograph, and it sees steam; a hole in the question; nothing has gone wrong
    b=W('11a','so');c.strings([(b,'E3 G3 B3 D4'),(b+3,'E3 G3 Bb3 C#4')],.14,end=s_('11b')+2.5,arc=[(b,.5),(b+3,1),(b+6,.4)],att=.5)
    for i,(o,y) in enumerate(((0,'B4'),(.5,'D5'),(1.,'E5'),(2.,'Bb4'))):c.p('up',b+o,y,3 if i else 1.7,.26,rel=1.2 if i else .4)
    L=[R2(z['t']/BEAT,4) for z in E('tap',s_('11b'),e_('11b'))];q=inc([L[0],L[2],L[4],L[6],L[8]])
    for b,x in zip(q,Q):c.p('up',b,x,2.5,.32,rel=1.4);c.p('vlaP',b,[M(x)-12],.35,.2)
    P=ev.S.by['11b']['p']['phone']['pic'];T=[t/BEAT for t,n in P if n[:3]=='a_w']+[s_('11b2')];T=inc([R2(x,4) for x in T]);S=['D5','F#5','E5','A5','B5','A5','F#5','E5','D5'];big(c,T[:9],.35,notes=S)
    y=T[0];c.strings([(y,'D3 A3 D4 F#4'),(T[4],'G2 D3 Bb3 E4'),(T[-1],'G2 D3 A3 Bb3')],.17,end=T[-1]+3.5,arc=[(y,.6),(T[4],1.1),(T[-1],.9),(T[-1]+3.5,.3)],att=.4);bass(c,[(y,'D2'),(T[4],'G1')],.30);b=W('11a',"can't");c.p('basP',b,'Eb2',2,.32);c.tune('flu',b,'Bb4:1 A4:.5 F#4:.5 D4:1.5',.24)
    # a hundred times
    L=[z['t']/BEAT for z in E('card',s_('11c'),e_('11c')+.5)];mn=lambda i:[59,62,64,66,69][int(i)%5]+12*(int(i)//5);leaves(c,R2(L[0]),R2(L[-1])+1.5,.34,.15,13,2,4,scale=mn);k=W('11a','sixty-nine');z=s_('11d');c.strings([(R2(L[0]),'B2 F#3 D4'),(k,'G2 D3 B3'),(k+2.5,'E3 Bb3 D4')],.15,end=z+.4,arc=[(L[0],.4),(k,1),(z,.6)],att=.6);c.p('vib',W('11a','steam',2),'B5',2,.26);c.p('basP',k,'G1',1.5,.3)
    # a hole in the question
    b=R2(z,1);H=['E5','D5','.','A5','B5'];l=E('land',s_('11f'),e_('11f')+.3);y=l[0]['t']/BEAT;c.clock('vlaP',b,y,.18,-1,ns=H,arc=[(b,.7),(y,1.1)]);c.clock('harp',b+2,y,.15,ns=H);P=[(b,'D3 A3 F#4'),(b+3,'B2 F#3 D4'),(R2(y)-2,'A2 E3 D4')];c.strings(P,.13,end=y+3,arc=[(b,.6),(y,1),(y+3,.6)],att=.4);bass(c,P,.32)
    c.lands(y-.1,e_('11f')+.3,.46);l=E('land',s_('11g'),e_('11g')+.3);y=l[0]['t']/BEAT;c.lands(y-.1,e_('11g')+.3,.46);t=next(z['t']/BEAT for z in l if z['word']=='TEA');z=l[-1]['t']/BEAT;c.strings([(y,'G2 D3 B3 G4'),(t,'A2 E3 A3 F#4'),(l[5]['t']/BEAT,'G2 Bb2 E3 D4'),(z,'D2 A2 A3 D4')],.18,end=z+1.7,arc=[(y,.8),(t,1.15),(z,.9),(z+1.7,.4)],att=.12);[c.p('basP',b,x,1.,.34) for b,x in((y,'G1'),(t,'A1'),(z,'D2'))]
    # it has to put something there
    b=W('11d','the',2);c.p('up',b,'D5',2.5,.30);c.p('harp',b,'D4',2,.2);a=W('11d','put');[c.p('vlaP',a+i*.5,x,.35,.17+.01*i) for i,x in enumerate('A3 E4 A3 D4 A3 E4 A3 D4'.split())];o=W('11d','which');c.p('vib',o,'E5',1.5,.24);c.p('vib',o+.5,'Bb4',2,.24);c.strings([(b-1,'D3 A3 E4'),(o,'E3 Bb3 D4')],.12,end=W('11d','it',3)+.5,arc=[(b-1,.4),(b+3,1),(o+2,.7)],att=.6)
    a=W('11d','trained');h=W('11d','hot',2,4);t=at('touch','11k');g=W('11d','tea',2,4);c.word(W('11d','tea',1,4),'TEA',.26,d=1.);c.word(W('11d','hot',1,4),'HOT',.28,d=1.5);c.word(h,'HOT',.38,d=2.);c.word(g,'TEA',.34,d=1.4);P=[(a-1,'B2 F#3 D4'),(a+3,'G2 D3 B3'),(h,'A2 D3 A3'),(g-.5,'A2 E3 G3')];c.strings(P,.14,end=t,arc=[(a,.5),(h,.8),(t,1.35)],att=.4,rel=.1);bass(c,P,.28)
    c.p('vib',t,'F#5',3,.38);c.roll('harp',t,'D3 A3 D4 F#4',2.5,.34);c.p('basP',t,'D2',2,.40);m=s_('11m');c.strings([(t,'D3 A3 F#4')],.15,end=m+.6,arc=[(t,1),(m+.6,.4)],att=.08)
    # called hallucinating
    a=W('11e','making');b=W('11e','hallucinating');[c.p('harp',a+.5*i,['D5','E5','F#5','G#5','A#5','C6','G#5','E5'][i%8],2,.18) for i in range(int((b+1-a)*2))];c.m.leg('flu',[(c.T(b),.75*BEAT,'E5'),(c.T(b+.75),1.75*BEAT,'A#5')],.24);[c.m.n(k,c.T(a),x,(b+2.2-a)*BEAT,.24,att=.9,rel=.4,swell=[(0,.3),(.7,1.1),(1,.7)]) for k,x in(('vlnT','G#4'),('vlaT','E4'),('vlaT','D4'))]
    # nothing went wrong in there
    a=R2(s_('11n'),1);t=at('touch','11q');P=[(a,'D2 A2 F#3 D4 A4'),(a+4,'B1 A2 F#3 D4 B4'),(R2(t)-2.5,'A1 E3 G3 D4 G4')];c.strings(P,.17,end=t,arc=[(a,.7),(t-2,1.),(t,1.4)],att=.2,rel=.12);bass(c,P,.40,1,t-.5);c.clock('vlaK',a,W('11e','it',2)-.3,.22,-1);c.clock('harp',a,W('11e','it',2)-.3,.20,ph=2);c.clock('mar',a+2,W('11e','it',2)-.3,.17,st=.25)
    back(c,W('11e','looked',r=4),.34,.25);scores(c,W('11e','worked',r=4),.30,.25,8);pick(c,t,.38,'F#5');c.roll('harp',t,'D3 A3 D4 F#4 A4',2.5,.34);c.p('basP',t,'D2',2,.42)
    n=W('11e','no');e=W('11e','true');t2=at('touch','11r');c.strings([(R2(t),'D3 A3 D4 F#4'),(n,'D3 A3 D4 E4')],.14,end=e+1.8,arc=[(t,1),(n,.7),(e+1.8,.25)],att=.1);[c.p('celP',n+i,['D2','A2','D2','A2','D2'][i],.6,.2) for i in range(4)]
    # with the photograph
    a=W('11h',"that's");p=R2(at('photo','11z'),4);k=[z['t']/BEAT for z in E('bulb',s_('11Z1'),e_('11Z1'))];P=[(a,'G2 D3 B3 D4'),(a+3,'E3 B3 E4 G4'),(p,'A2 E3 A3 C#4'),(W('11h','then'),'B2 F#3 B3 D4'),(W('11h','context'),'G2 D3 B3 D4'),(W('11h','attention'),'A2 E3 A3 C#4'),(R2(k[0]),'D3 A3 D4 F#4')];c.strings(P,.17,end=s_('12a')+.4,arc=[(a,.5),(p,.95),(P[4][0],.8),(k[0],1.15),(s_('12a')+.4,.6)],att=.4);bass(c,P,.28)
    c.tune('clar',a,'B4:1.5 D5:1 G4:1.5 .:.5 E5:1.5',.22);c.roll('harp',p,'A3 E4 A4 C#5 E5 A5',3,.34,sp=.045);[c.p('vlaP',W('11h','then')+.5*i,x,.35,.15) for i,x in enumerate('B3 F#4 B3 D4 B3 F#4 G3 D4 G3 B3'.split())];back(c,W('11h','attention',r=4),.24)
    for q,x in zip(k,('F#5','A5','B5','D6')):c.w.n('bell',c.T(q),M(x)+12,1.5,.28,pan=-.2);c.w.n('vib',c.T(q),x,2,.30,pan=-.2)
def c12(c):                                                                    # layer upon layer; two hundred and forty million machines; nobody can explain it
    a=W('12a','attention');l=W('12a','layer');f=s_('F1')
    def layer(b0,b1,k1,k2,o,v,arc=None):
        "one layer: looking back and then notes of many heights, two beats long, over and over"
        F=[M(x) for x in Q[::-1][:4]]+[pent(z) for z in(2,6,3,7)];b=b0;i=0
        while b<b1-.05:
            g=float(np.interp(b,[z[0] for z in arc],[z[1] for z in arc])) if arc else 1;c.p(k1 if i%8<4 else k2,b,[F[i%8]+o],.5 if k1=='harp' else .25,v*g*(1.15 if i%8 in(0,4) else .92));b+=.25;i+=1
    c.strings([(a,'D3 A3 D4 F#4'),(l,'G2 D3 B3 D4')],.14,end=R2(f)+.3,arc=[(a,.5),(l,1),(f,.7)],att=.5);b=R2(l,1);layer(b,R2(f),'harp','vlaP',-12,.24);c.p('basP',b,'G1',1.4,.32);c.p('basP',b+2,'D2',1.2,.26)
    # the climb: every few beats there are more of them, until Wales; the full chord comes when the last word is out, and then nobody speaks for five beats
    top=R2(L1('12a')+.5,1);b=R2(f);e=R2(s_('12b'),4);u=(top-b)/25.75;Z=[R2(b+x*u,4) for x in(0,4,8,12,14.5,17.5,20,22.5)]+[top,top+2.]
    CH=['D2 A2 F#3 D4 A4','B1 A2 F#3 D4 B4','G1 B2 G3 D4 B4','A1 E3 A3 E4 C#5','B1 F#3 B3 F#4 D5','G1 G3 B3 G4 D5','Bb1 F3 Bb3 F4 D5','C2 G3 C4 G4 E5','D2 B3 D4 B4 G5','D2 A3 D4 A4 F#5'];P=list(zip(Z,CH));V=[(b,.75),(Z[3],.95),(top,1.35),(e-1.5,1.1),(e,.6)]
    c.strings(P,.34,end=e-.1,arc=[(b,.25),(Z[1],.4),(Z[3],.65),(Z[5],.85),(Z[7],1.),(top-.4,1.12),(top,1.3),(top+2.,1.2),(e-1.5,1.),(e-.1,.6)],att=.8,rel=2.2);LO=[(z,ch.split()[0]) for z,ch in P[:9]];c.m.leg('basA',[(c.T(z),((LO[i+1][0] if i+1<len(LO) else e)-z)*BEAT,x) for i,(z,x) in enumerate(LO) if i>2],.42,arc=((0,.6),(.8,1.1),(1,1.)),xf=.15,rel=2.)
    NS={6:['F5','D5','G5','Bb5','C6'],7:['G5','E5','A5','C6','D6']}
    for j,(z,ch) in enumerate(P[:9]):
        y=P[j+1][0] if j<8 else e-.1;v=j/8;x=ch.split()[0];ns=NS.get(j,Q);q=z
        while q<y-.4:c.p('basP',q,x,1.2,.36+.14*v);c.p('basP',q+1.5,[M(x)+12],.6,.24+.12*v) if q+1.5<y else None;q+=2.5 if j<8 else 2
        if j<3:layer(z,y,'harp','vlaP',-12,.22,V)
        if j in(1,2):layer(z,y,'vlnP','mar',0,.18,V)
        if j>=2:c.clock('vlaK',z,y,.29,-1,ns=ns,arc=V)
        if j>=3:c.clock('vlnK',z,y,.29,ph=1,ns=ns,arc=V);c.clock('harp',z,y,.22,ns=ns,arc=V) if j<4 else None
        if j>=4:c.clock('celK',z,y,.32,-2,ns=ns,arc=V)
        if 4<=j<8:
            L=sorted({M(x)+o for x in ch.split()[1:] for o in(0,12,-12) if 48<=M(x)+o<=86});m=2*(len(L)-1)
            for i in range(int(round((y-z)*4))):h=(i+3*j)%m;c.p('harp',z+i*.25,[L[h if h<len(L) else m-h]],1.2,(.24+.10*v)*(1.2 if h==0 else .9))
    for j,x,v in((3,'A2',.12),(4,'B2',.16),(5,'G2',.22),(6,'Bb2',.28),(7,'C3',.36)):c.m.n('timpR',c.T(Z[j]),x,(Z[j+1]-Z[j])*BEAT,v,att=.3,rel=.25,swell=[(0,.75),(1,1.15)])
    c.m.n('timpR',c.T(top),'D3',(e-top-.3)*BEAT,.40,att=.05,rel=1.4,swell=[(0,1),(.5,.5),(1,.25)]);c.p('timp',top,'D3',2,.42);pk=[q for q in BK.get('cym') if q['m']==61][0]['top'];c.m.n('cym',c.T(top)-pk+.05,61,9,.36,hum=0);c.p('cym',top,[64],6,.26)
    D=lambda j,k=1:Z[j+k]-Z[j]
    c.m.leg('horn',[(c.T(Z[3]),D(3)*BEAT,'E4'),(c.T(Z[4]),D(4)*BEAT,'F#4'),(c.T(Z[5]),D(5)*BEAT,'G4'),(c.T(Z[6]),D(6)*BEAT,'F4'),(c.T(Z[7]),D(7)*BEAT,'G4'),(c.T(top),2.*BEAT,'B4'),(c.T(top+2.),(e-top-2.1)*BEAT,'A4')],.48,arc=((0,.5),(.7,1.05),(1,1.)),rel=1.6,g=1.2)
    c.m.leg('horn',[(c.T(Z[4]),D(4)*BEAT,'B3'),(c.T(Z[5]),D(5)*BEAT,'D4'),(c.T(Z[6]),D(6)*BEAT,'Bb3'),(c.T(Z[7]),D(7)*BEAT,'C4'),(c.T(top),(e-top-.1)*BEAT,'D4')],.44,arc=((0,.6),(.7,1.05),(1,1.)),rel=1.6,pan=-.1)
    c.m.leg('tbn',[(c.T(Z[6]),D(6)*BEAT,'D3'),(c.T(Z[7]),D(7)*BEAT,'E3'),(c.T(top),2.*BEAT,'G3'),(c.T(top+2.),(e-top-2.1)*BEAT,'F#3')],.40,arc=((0,.5),(.6,1.),(1,.95)),rel=1.4);c.m.leg('tuba',[(c.T(Z[6]),D(6)*BEAT,'Bb1'),(c.T(Z[7]),D(7)*BEAT,'C2'),(c.T(top),(e-top-.1)*BEAT,'D2')],.38,arc=((0,.5),(.6,1.),(1,.9)),rel=1.4)
    for k,o,v in(('vlnA',0,.54),('vlnA',-12,.46),('vlnS',0,.30)):
        h=D(5)/2;c.m.leg(k,[(c.T(z),d*BEAT,M(x)+o) for z,d,x in((Z[3],D(3),'E5'),(Z[4],D(4),'F#5'),(Z[5],h,'A5'),(Z[5]+h,h,'B5'),(Z[6],D(6),'Bb5'),(Z[7],D(7),'C6'),(top,e-top-.1,'D6'))],v,arc=((0,.55),(.5,.85),(.82,1.15),(1,1.)),xf=.12,rel=2.2)
    for i,x in enumerate(A):z=top+i*.28;c.p('bell',z,[M(x)+12],2,.42);c.p('vib',z,x,1.5,.42);c.p('harp',z,[M(x),M(x)-12],2,.46)
    c.roll('harp',top,'D2 G2 D3 B3 D4 G4',4,.44,sp=.02)
    # even those only pick the next word
    t=at('touch','12b');b=R2(t)-2;c.seq('vlaP',b,.5,'E4 D4 F#4 .',.30);pick(c,t,.40);c.p('harp',t,'D3 A4',3,.28);c.p('basP',t,'D2',1.5,.32)
    a=W('12b','enough')-.5;s=W('12b','law');n=W('12b','nobody');P=[(a,'G2 D3 B3 F#4 A4'),(a+4,'E2 D3 G3 E4 B4'),(s,'B1 D3 F#3 D4 A4'),(s+2,'A1 E3 A3 D4 E4')];c.strings(P,.22,end=n+1.2,arc=[(a,.45),(a+3,1.),(s,1.),(n,.45),(n+1.2,.4)],att=.8,rel=.7);c.tune('vlnA',a+.5,'D6:3.5 B5:3 C#6:2',.19,xf=.16,att=.8,arc=((0,.5),(.5,1),(1,.4)));c.tune('horn',a+1.5,'A3:2 B3:3 A3:2',.26,arc=((0,.5),(.5,1),(1,.5)));c.p('cym',a,[70],2,.18)
    # nobody can explain it: every player for themselves, until the morning
    z=e_('F3');b=W('12b','explain')-1;ln=z-b;c.strings([(b,'Bb1 F3 D4 A4 E5')],.27,end=z,arc=[(b,.2),(z-.6,1.3),(z,1.4)],att=.6,rel=.12)
    for k,x in(('vlnT','E5'),('vlnT','A5'),('vlaT','D4'),('vlaT','Bb4'),('celT','F3')):c.m.n(k,c.T(b),x,ln*BEAT,.36,att=.9,rel=.1,swell=[(0,.15),(.9,1.2),(1,1.25)])
    r=np.random.default_rng(2)
    for k,lo,hi,n in(('vlnP',7,14,24),('vlaP',2,8,20),('celP',-4,3,14),('clarK',3,9,19),('fluK',8,14,17),('harp',2,14,32),('vlnK',7,13,24),('bsnK',-5,1,12),('oboK',5,11,15)):
        LY=[65,67,69,70,72,74,76]
        for q in sorted(r.random(n)**.55):x=int(r.integers(lo,hi+1));o,d=divmod(x,7);c.p(k,b+.2+q*(ln-.35),[LY[d]+12*o-(12 if k in('celP','bsnK') else 0)],.4,.13+.27*q,pan=float(np.clip(r.normal(0,.5),-.85,.85)))
    top_=[q for q in BK.get('cym') if q['m']==62][0]['top'];c.m.n('cym',c.T(z)-top_,62,top_,.32,hum=0,rel=.1)
def c13(c):                                                                    # morning: the question on the piano, the answer from the ring, then the whole machine with its names
    q=inc([W('13a',x,n,4) for x,n in(('is',1),('the',2),('tea',1),('hot',1))]);q.append(q[-1]+.75)
    for b,x,v in zip(q,Q,(.32,.28,.33,.37,.40)):c.p('up',b,x,4,v,rel=1.8)
    L=E('land',s_('13c'),e_('13c')+.3);y=L[0]['t']/BEAT;z=L[-1]['t']/BEAT;c.lands(y-.1,z+.1,.46);t=next(e['t']/BEAT for e in L if e['word']=='THE');h=next(e['t']/BEAT for e in L if e['word']=='IS')
    R=R2(z,4);O=R2(ev.FILM[-1]['t1']/BEAT,4)-R-37.;k=lambda b:R+(b-924.5)+(O if b>=929 else O*max(0.,(b-924.5)/4.5))      # the slow end lasts exactly until the last picture is dark
    P=[(q[-1],'G2 D3 B3 G4'),(R2(t,4),'A2 D3 A3 F#4'),(R2(h,4),'A2 E3 G3 E4'),(R,'D2 D3 A3 F#4')]+[(k(b),ch) for b,ch in((929,'D2 A2 F#3 F#4'),(932,'B1 A2 F#3 D4'),(935,'G2 B2 G3 D4'),(938,'D2 A2 F#3 F#4'),(941,'B1 A2 F#3 D4'),(944,'G2 B2 G3 D4'),(947,'E2 B2 G3 E4'),(949,'G2 B2 G3 D4'),(951,'A2 D3 F#3 D4'),(953,'A1 E3 G3 C#4'),(956,'D2 A2 F#3 D4'))]
    c.strings(P,.23,end=k(961.5),arc=[(q[-1],.3),(t,.7),(R,.9),(k(928.5),.6),(k(932),.5),(k(937),.6),(k(941),.8),(k(944.5),1.1),(k(949),1.25),(k(953),1.05),(k(956),1.),(k(958),.7),(k(961.5),.12)],att=.9,rel=2.2)
    c.roll('harp',R,'D3 A3 D4 F#4 A4 D5',3,.34,sp=.045);c.p('basP',R,'D2',2,.42)
    # the question once more, slowly: first the clarinet, low; then the violins, and the answer
    c.tune('clar',k(929),'E4:1.5 D4:1.5 F#4:2 A4:1 B4:2.7',.27,arc=((0,.7),(.7,1.),(1,.6)))
    c.m.leg('vlnS',[(c.T(k(b)),d*BEAT,x) for b,d,x in((938,1.5,'E5'),(939.5,1.5,'D5'),(941,2,'F#5'),(943,1,'A5'),(944,2.8,'B5'))],.28,arc=((0,.7),(.7,1.1),(1,.7)),rel=.4);c.m.leg('vlnA',[(c.T(k(b)),d*BEAT,x) for b,d,x in((938,1.5,'E5'),(939.5,1.5,'D5'),(941,2,'F#5'),(943,1,'A5'),(944,2.8,'B5'))],.26,arc=((0,.7),(.7,1.1),(1,.7)),rel=.4)
    c.m.leg('vlnS',[(c.T(k(b)),d*BEAT,x) for b,d,x in((947,1,'G5'),(948,1,'B5'),(949,2,'D6'),(951,1,'D5'),(952,1,'F#5'),(953,1.5,'E5'),(954.5,1.5,'A5'),(956,4.5,'D5'))],.30,arc=((0,.8),(.25,1.15),(.6,.9),(1,.25)),rel=1.6);c.m.leg('vlnA',[(c.T(k(b)),d*BEAT,x) for b,d,x in((947,1,'G5'),(948,1,'B5'),(949,2,'D6'),(951,1,'D5'),(952,1,'F#5'),(953,1.5,'E5'),(954.5,1.5,'A5'),(956,4.5,'D5'))],.28,arc=((0,.8),(.25,1.15),(.6,.9),(1,.25)),rel=1.6)
    c.tune('flu',k(941),'D5:2 E5:1 F#5:3',.24);c.tune('clar',k(947),'B4:2 G4:2 F#4:2 G4:3 F#4:4',.24,arc=((0,.7),(.4,1),(1,.2)));c.tune('horn',k(949),'D4:2 A3:2 C#4:3 D4:4',.27,arc=((0,.6),(.4,1),(1,.2)),rel=1.2)
    HP=[(929,932,'D4 F#4 A4 D5','D2'),(932,935,'D4 F#4 B4 D5','B1'),(935,938,'D4 G4 B4 D5','G1'),(938,941,'D4 F#4 A4 D5','D2'),(941,944,'D4 F#4 B4 D5','B1'),(944,947,'D4 G4 B4 F#5','G1'),(947,949,'E4 G4 B4 E5','E2'),(949,951,'D4 G4 B4 D5','G1'),(951,953,'D4 F#4 A4 D5','A1'),(953,956,'E4 G4 C#5 E5','A1'),(956,958,'D4 F#4 A4 D5','D2')]
    for b,e,ch,lo in HP:
        for i in range(int((e-b)*2)):c.p('harp',k(b)+i*.5,ch.split()[[0,1,2,3,2,1][i%6]],1.6,(.21 if b>=938 else .15)*wave(b+i*.5,6,.18))
        c.p('basP',k(b),lo,2,.32 if b>=938 else .24)
    c.roll('harp',k(958.),'D3 A3 D4 F#4 A4 D5 F#5',5,.30,sp=.07);c.p('up',k(958.6),'D5 D6',5,.24,rel=3.);c.p('bell',k(958.6),'D7',2,.12)
CUES=dict(c1=(0,s_('02a')+1.),c2=(s_('02a')-.5,s_('03a')+2),c3=(s_('03a')-.5,s_('04a')+1),c4=(s_('04a')-.5,s_('05a')+1),c5=(s_('05a')-.5,s_('06a')+1),c6=(s_('06a')-.5,s_('07a')+2),c7=(s_('07a')-.5,s_('08a')+2),c8=(s_('08a')-.5,s_('09f')+2),c9=(s_('09f')-.5,s_('10a')+2),c10=(s_('10a')-.5,s_('11a')+1),c11=(s_('11a')-.5,s_('12a')+1),c12=(s_('12a')-.5,s_('13a')+1),c13=(s_('13b')-1.,ev.FILM[-1]['t1']/BEAT+4))
def one(k,D):
    t=time.time();b0,b1=CUES[k];c=Cue(b0,b1,seed=int(k[1:])*7+1);globals()[k](c);f=np.float32;np.savez(f'{D}/{k}.npz',m=c.m.o.astype(f),ms=c.m.s.astype(f),w=c.w.o.astype(f),ws=c.w.s.astype(f),t0=c.t0);json.dump([c.t0,c.m.ev+c.w.ev],open(f'{D}/{k}.json','w'));return k,len(c.m.ev)+len(c.w.ev),round(time.time()-t,1),float(np.abs(c.m.o).max())
if __name__=='__main__':
    D=sys.argv[1];os.makedirs(D,exist_ok=True);want=sys.argv[2].split(',') if len(sys.argv)>2 else list(CUES);import multiprocessing as mp,soundfile as sf
    with mp.get_context('fork').Pool(4) as P:
        for r in P.starmap(one,[(k,D) for k in want],chunksize=1):print(*r,flush=True)
    n=int((ev.FILM[-1]['t1']+11.5)*SR)
    for nm,a,b,wet,kw in(('bed','m','ms',.30,dict(rt=2.3)),('words','w','ws',.42,dict(rt=2.9,bright=1.2))):
        x=np.zeros((n,2),np.float32);y=np.zeros((n,2),np.float32)
        for k in CUES:
            if os.path.exists(f'{D}/{k}.npz'):
                z=np.load(f'{D}/{k}.npz');i=int(float(z['t0'])*SR);e=min(n-i,len(z[a]));x[i:i+e]+=z[a][:e];y[i:i+e]+=z[b][:e]
        sf.write(f'{D}/{nm}.wav',x+reverb(y,wet,**kw),SR,subtype='FLOAT')
