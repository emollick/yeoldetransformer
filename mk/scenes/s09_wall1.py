# The first wall: eight steel rods carry the attention result and the residual in; the table of 96 numbers becomes 96 levers;
# a pulley multiplies its lever's swing by its fraction, a row's cord adds; the sums rise as TEA and HOT are read in;
# a little table: tea swapped for moon moves another row's sum the same way with HOT and with ROUND, though the right answers go opposite ways;
# the dial adds its mark and the catch passes nothing below zero; so after the catch only HOT's swap passes anything on; levers swing in arcs. (N9a N9b N9c N9d)
from kit import *
CUE=dict(pre=1.0,lines=[('N9a',0),('N9b',.6),('N9c',.5),('N9d',.6)],post=1.2)
C=24*11                       # the turn that answers HOT; ticks past 24 are the next turn's (the full stop's)
HL,IL=1,6                     # the lever looked at closely: row 1, column 6 (rod 6 carries the newest word's third residual number)
HD=1                          # the dial looked at closely (row 1)
HS,ADJ2=4,('HOT','ROUND')     # N9c: tea swapped for moon, shown in row index 4 (the fifth row up, lettered 'in one row' as N9c says: it is not the row in view), with two of the machine's adjectives
MODEL=json.load(open('/home/user/w/am/model.json'))
TRAIN=json.load(open('/home/user/w/am/web/data/train.json'))    # the 56 taught questions and answers
U,ARM,RHO,FALL=.04,.09,.018,.12                       # core.js C.U, C.ARM1, C.RHO, C.FALL1
X0,XP,Z0,ZP,XD,RD=-2.84,.297,.85,.27,-.52,.1          # st_C.js G: columns, rows, drum
REST,AZ=math.radians(35),2*U/RD                       # st_C.js: rest angle of the finger, drum angle per unit of sum
OFF=math.asin(.0105/.0595)                            # st_C.js: the dog trails the finger by this angle
BUSY,BUSZ,BUSP=-.12,.22,.04                           # st_C.js G: the eight steel rods (rod i at height BUSZ+BUSP*i)
XV=-2.92                                              # where along the steel rods their numbers are lettered (clear of the collars)
READS=[(7.55,7.89),(8.55,8.89),(9.55,9.89),(14.55,14.89),(15.55,15.89)]   # the reads that move rods 0-3: the question's THE TEA HOT, the answer's THE TEA
X_=r'^(B\.(w|g20|g40|hs|hc|pin|brk|disc|db|dsh)\.[0-3]$|B\.bus\.[0-3]$|C\.bus\.[0-3]$)'          # the attention's four integrators (wheels and their turning discs) and their rods
R_=(r'^(A\.(fl|fd|bl|rl)\.[3-6]$|A\.(rb|re|rc|bo|bs|bk)\.1[0-3]$|B\.(qr|qc|sl|rk)\.[3-6]$|B\.(rl|bcs)\.[0-3]$|B\.bus\.[4-7]$|C\.bus\.[4-7]$)')   # the newest tablet's four
PAPER=(246,238,222)
def fmt(v):
    """as the numbers were printed in Fig. 2"""
    return ('%.2f'%v).replace('-','−').replace('0.','.') if abs(v)<1 else ('%.1f'%v).replace('-','−')
def fsum(v):
    """a sum, to two places: .59, −1.34, 2.01"""
    s='%.2f'%v;s=s[1:] if s.startswith('0.') else '-'+s[2:] if s.startswith('-0.') else s
    return s.replace('-','−')
def mixc(a,b,k):return tuple(int(lerp(u,v,k)) for u,v in zip(a,b))
def fall(h,dx,rho=RHO):
    X=2*rho+dx;d=math.hypot(X,h);return math.sqrt(d*d-4*rho*rho)-2*rho*(math.atan2(X,h)-math.asin(2*rho/d))
def takeup(w,s,r=ARM,h0=FALL):
    """cord taken up by one lever, as core.js takeup(): the pulley drops w*s, and moves sideways because the lever swings in an arc"""
    sp=max(-.97,min(.97,s/r));cp=math.sqrt(1-sp*sp);return fall(h0+w*r*sp,w*r*(cp-1))+fall(h0+w*r*sp,-w*r*(cp-1))-2*fall(h0,0)
def colpos(h,i,S):
    """world positions of lever (h,i) as st_C.js places it: pivot, moving pulley, and the pin of its column rod"""
    s=U*S['u'][i];sp=max(-.97,min(.97,s/ARM));cp=math.sqrt(1-sp*sp);w=MODEL['W1'][h][i];x0=X0+XP*i;z=Z0+ZP*h
    return np.array([x0,-.05,z]),np.array([x0+w*ARM*cp,-.05,z-w*ARM*sp]),np.array([x0+ARM,-.03,z-s])
def zoomcam(a,b,k,P):
    """camera a turning into camera b, with the world point P travelling straight across the screen from its place in a to its place in b,
    so that a zoom does not swing its subject out of the frame"""
    c=mixcam(a,b,k);q=a.proj(P)[0][:2]*(1-k)+b.proj(P)[0][:2]*k;d=(q-c.proj(P)[0][:2])*(2*c.size/c.h)
    o=-d[0]*c.R[0]+d[1]*c.R[1];return Cam(c.eye+o,c.at+o,c.kind,c.size,c.lens,up=c.R[1],shift=c.shift,w=c.w,h=c.h,near=c.near)
def setup(x):
    st=x.st;st.state(C+17.9);a=x.at
    x.W1=np.array(MODEL['W1']);x.b=np.array(MODEL['b'])
    x.cell={(h,i):st.sel([f'^C\\.(lev|pul|rid|sad|gl|gr)\\.{h}\\.{i}$']) for h in range(12) for i in range(8)}
    x.dial=lambda h:st.sel([f'^C\\.(drum|dog|fin|pin|brk)\\.{h}$'])
    x.S1=srv().ask(c=11,t=17.9)['state']                                    # the eight numbers and the twelve sums, as HOT is chosen
    x.S0=srv().ask(c=11,t=0.)['state'];x.S2=srv().ask(c=11,t=.36)['state']   # lever (1,6) before and after the turn's reset
    x.w=x.W1[HL][IL];x.u0=x.S0['u'][IL];x.u2=x.S2['u'][IL]
    x.rod_mm=abs(x.u2-x.u0)*U*1000;x.pul_mm=x.w*x.rod_mm
    x.sw=[(tt,srv().ask(c=12,t=tt)['state']['u'][IL]) for tt in np.linspace(.44,.54,101)]   # rod 6 as the next turn's newest tablet (HOT) rises
    # N9c: this turn (the one that chooses the adjective) asked IS THE TEA HOT ?, IS THE MOON HOT ?, IS THE TEA ROUND ?, IS THE MOON ROUND ?
    # (no noise: the machine's own answer so far is then GREAT QUESTION ! THE <noun> IS each time, so tea is swapped for moon in the question and the answer)
    x.SW={}
    for n in('TEA','MOON'):
        for j in ADJ2:
            q=f'IS THE {n} {j} ?'.split();s=srv().ask(c=11,t=17.9,words=q,T=0)['state']
            assert [w for _,w,_ in s['slots']]==q+f'GREAT QUESTION ! THE {n} IS'.split(),(n,j,s['slots'])
            x.SW[n,j]=s
    x.dz={j:x.SW['MOON',j]['z'][HS]-x.SW['TEA',j]['z'][HS] for j in ADJ2}      # row 5's sum moves the same way: HOT +1.956, ROUND +1.943
    x.dy={j:x.SW['MOON',j]['y'][HS]-x.SW['TEA',j]['y'][HS] for j in ADJ2}      # what it passes on: HOT 0 -> .585 (sum + mark -.79 -> 1.17), ROUND 0 -> 0 (-2.17 -> -.23)
    for s in x.SW.values():                                                      # core.js: the catch passes half of what is above zero, up to 1.1
        assert abs(s['y'][HS]-min(1.1,max(0,s['z'][HS]+x.b[HS])/2))<1e-6
    x.zb={k:s['z'][HS]+x.b[HS] for k,s in x.SW.items()}                          # its sum + mark (mark -.83): HOT -.79 -> 1.17 (passes 0 -> .58), ROUND -2.17 -> -.23 (0 -> 0)
    assert x.zb['TEA','HOT']<0<x.zb['MOON','HOT'] and x.zb['TEA','ROUND']<x.zb['MOON','ROUND']<0
    # the right answers, as taught (train.json): THE TEA IS HOT, THE MOON IS NOT HOT; THE TEA IS NOT ROUND, THE MOON IS ROUND
    QA=dict(zip(TRAIN['q'],TRAIN['a']))
    x.yes={(n,j):'no' if 'NOT' in QA[f'IS THE {n} {j} ?'].split() else 'yes' for n in('TEA','MOON') for j in ADJ2}
    # ---------------------------------------------------------------- times
    x.tR8=a('N9a','Eight');x.tRods=a('N9a','rods');x.tN8=a('N9a','eight',2);x.tF1=a('N9a','Four');x.tAtt=a('N9a','attention')
    x.tF2=a('N9a','Four',2);x.tRes=a('N9a','residual');x.tNew=a('N9a','newest');x.tStr=a('N9a','straight');x.tTab=a('N9a','tablet');x.ta1=x.end('N9a')
    x.tb=a('N9b');x.tW=a('N9b','first');x.tEi=a('N9b','eight');x.tTw=a('N9b','twelve');x.tNs=a('N9b','ninety-six');x.tTb=a('N9b','table')
    x.tB=a('N9b','built');x.tE=a('N9b','Each');x.tFr=a('N9b','fraction');x.tPu=a('N9b',"pulley's");x.tPl=a('N9b','place')
    x.tMu=a('N9b','multiplies');x.tSw=a('N9b','swing');x.tTh=a('N9b','that');x.tRc=a('N9b','Each',2);x.tCo=a('N9b','cord')
    x.tAd=a('N9b','adds');x.tMv=a('N9b','movements')
    x.tc=a('N9c');x.tSa=a('N9c','Sums');x.tTea=a('N9c','tea');x.tHot=a('N9c','whatever');x.tTog=a('N9c','adjective');x.tSo=a('N9c','So')
    x.tDi=a('N9c','dial');x.tAd2=a('N9c','adds');x.tMk=a('N9c','mark');x.tCa=a('N9c','catch');x.tPa=a('N9c','passes');x.tZe=a('N9c','zero')
    x.tMoon=a('N9c','moon');x.tSame=a('N9c','same');x.tWay=a('N9c','way');x.tNo=a('N9c','nothing')
    # N9c's second sentence (the right answers) and its last (what passes on): the second 'hot', 'passes' and 'nothing' are the last sentence's
    x.tRi=a('N9c','right');x.tHo2=a('N9c','hot');x.tRo2=a('N9c','round');x.tIs1=a('N9c',"isn't");x.tIs2=a('N9c',"isn't",2)
    x.tPa2=a('N9c','passes',2);x.tOn=a('N9c','on');x.tHo3=a('N9c','hot',2);x.tNo2=a('N9c','nothing',2)
    x.td=a('N9d');x.tSw2=a('N9d','swing');x.tMul=a('N9d','multiplication');x.tSl=a('N9d','slightly');x.tLa=a('N9d','last');x.tUs=a('N9d','used')
    # N9c's last sentence on the catch's graph: HOT's case on 'with hot', ROUND's on 'and nothing with round'. Row 1's dot and the dial's vermilion
    # go first (x.tClr, 'changes what'); the graph and the table stay to x.tOut (1.1 s into N9d, over paper) so that ROUND's case reads 2.5 s
    x.tWh=a('N9c','with',2);x.tAn=a('N9c','and',4);x.tClr=x.tPa2-.4;x.tOut=x.td+1.1
    # ---------------------------------------------------------------- cameras
    x.R=Cam((-3.0,-4,1.3),(-3.3,-.12,.55),size=.42)                 # the eight steel rods
    x.RW=Cam((-3.10,-4,1.72),(-3.62,-.12,.82),size=.84)               # ... with the newest tablet they come from
    x.WALL=Cam((-1.70,-20,2.20),(-1.70,0,2.20),size=1.85)            # the whole first wall
    x.LEV=Cam((-1.0,-4,1.42),(-1.0,0,1.17),size=.16)                 # one lever
    x.ROW=Cam((-1.52,-20,1.20),(-1.52,0,1.20),size=.85)              # its row, whole: lever 0's far end to the sum's tags
    x.DIAL=Cam((-.424,-20,1.188),(-.424,0,1.188),size=.20)           # its dial
    x.LEV2=Cam((-1.0,-4,1.42),(-.96,0,1.17),size=.16)                # the lever again, room for the chart
    PIV=(X0+XP*IL,-.05,Z0+ZP*HL);DC=(XD,-.06,Z0+ZP*HD+FALL+RHO-RD)
    # (start, end, from, to, the point held on screen or None, easing). The three big zooms (x11.6, x5.3, x4.3) take 1.8-2.6 s and use the
    # gentler smoothstep, so that none scales the picture by more than 6% a frame or moves it more than 91 px a frame (as the finished scenes)
    x.CAMS=[(x.tStr-.8,x.tStr+.5,x.R,x.RW,(-3.3,BUSY,.36),ease3),          # pull back to the newest tablet
            (x.ta1+.1,x.tW+.75,x.RW,x.WALL,None,ease3),                    # the whole first wall
            (x.tE+.04,x.tPl+.3,x.WALL,x.LEV,PIV,ease),                     # close on lever (1,6) as the last numbers land, held in the frame
            (x.tRc-.3,x.tCo+.75,x.LEV,x.ROW,PIV,ease),                     # out to its row, once the product has been read
            (x.tSo-.33,x.tDi+.35,x.ROW,x.DIAL,DC,ease),                    # in to its dial
            (x.td-.7,x.tSw2+.25,x.DIAL,x.LEV2,None,ease3)]                 # back to the lever (a sideways pan)
    # ---------------------------------------------------------------- machine time (tick of the HOT turn; 24 and on is the next turn)
    # 'l' straight, 'e' eased, 'j' hold, then jump to the next key. The machine is only ever run forward in plain view;
    # it goes back to the start of the turn once, under the paper, while the table is shown.
    x.K=[(0,17.9,'j'),(x.tNs+.7,0.,'j'),
         (x.tMu,0.,'l'),(x.tSw+.3,.36,'j'),                          # the turn's reset: rod 6 rises from +1 to -1 (80 mm) and swings lever (1,6)
         (x.tMv+.05,.458,'l'),(x.tMv+1.05,.51,'j')]                  # the newest tablet's residual (IS) rises: rods 4-7, once the camera is on the row
    RT=[x.tMv+1.1+.42*k for k in range(5)]                          # the question's THE, TEA, HOT and the answer's THE, TEA, one after another straight after the residual:
                                                                     # the sum is built under 'With sums alone' and done (34.28) before the table
    for s,(r0,r1) in zip(RT,READS):x.K+=[(s,r0,'l'),(s+.34,r1,'j')]
    x.RT=RT
    x.K+=[(x.tSo+.35,23.5,'l'),(x.tSo+.85,23.95,'j'),                # the 17th read (the new HOT tablet), while the camera goes to the dial
          (x.tCa-.05,24.,'l'),(x.tCa+1.75,24.36,'j'),                  # the next turn's reset: the sum falls through zero as 'nothing below zero' is said
          (x.tSw2+.2,24.458,'l'),(x.tMul+.75,24.52,'j'),             # its newest tablet (HOT) rises: lever (1,6) swings through its whole arc
          (x.dur+1,24.52,'j')]
    # ---------------------------------------------------------------- the table as it is usually printed (row 11 on top, as the rows stand on the wall)
    x.mcell={(h,i):(960+(i-3.5)*70,548+((11-h)-5.5)*40) for h in range(12) for i in range(8)}
    r=np.random.default_rng(9);x.fly={k:.55*r.random()+.05*abs(k[1]-3.5) for k in x.mcell}
def tick(x,t):
    K=x.K
    if t<=K[0][0]:return K[0][1]
    for (a,u,m),(b,v,_) in zip(K,K[1:]):
        if t<b:
            if m=='j':return u
            k=(t-a)/(b-a) if b>a else 1.
            return u+(v-u)*(ease3(k) if m=='e' else k)
    return K[-1][1]
def camera(x,t):
    for t0,t1,A,B,P,ez in x.CAMS:
        if t<t0:return mixcam(A,A,0)
        if t<t1:
            k=ez((t-t0)/(t1-t0));return zoomcam(A,B,k,P) if P is not None else mixcam(A,B,k)
    B=x.CAMS[-1][3];return mixcam(B,B,0)
def frame(x,t):
    st=x.st;tk=tick(x,t);S=st.state(C+tk);cam=camera(x,t)
    A0,C0=st.A.copy(),st.C.copy()                                             # the parts as the state leaves them, before any colour
    colour(x,t)
    rnd=lambda:st.render(cam,shadow=2048,sc=tuple(cam.at),sr=2.2*cam.size+.2,lineW=1.1,aoR=.02)
    img=rnd()
    # focus() brings a part to the front layer at any k>0, so the eight rods (on 'Eight steel rods', from .91), the integrators (on 'Four are
    # the attention result', 3.92), the residual's parts (on 'Four are the residual', 7.52), the wall's eight column rods (on 'the eight
    # numbers', 15.48) and rods 0-3 as the words are read in (k03, from 31.96) would jump from pale to inked on one frame:
    # over the first .3 s of each, the picture is blended in from one rendered without that focus (same state, same camera)
    for d,t0 in(('8',x.tR8-.15),('x',x.tF1-.1),('r',x.tF2-.1),('c',x.tEi-.2),('3',x.tMv+.8)):
        if t0<t<t0+.3:
            st.A,st.C=A0.copy(),C0.copy();colour(x,t,d);img=blendimg(rnd(),img,smooth(t,t0,t0+.3))
    # ... and, the other way, rods 4-7 (k47) would drop from inked to pale on one frame where their fade ends (33.86, after 'alone'):
    # over the last .3 s the picture is blended into one rendered without that focus
    for d,t1 in(('4',x.tSa+.8),):
        if t1-.3<t<t1:
            st.A,st.C=A0.copy(),C0.copy();colour(x,t,d);img=blendimg(img,rnd(),smooth(t,t1-.3,t1))
    # the first read (the question's THE, at x.RT[0]) starts with machine time jumping from tick .51 to 7.55, over reads 1-6, which move
    # nothing on the wall (rods 0-3 by under .003): the pale programme-shaft wheels and cams along the lower edge and the second wall's
    # pulleys at the right edge would turn 7/24 of a turn on one frame. Over .3 s from the jump the picture is dissolved from one at the
    # held tick (same camera, same colouring); the read itself, the words and every end position are as they were. It is rendered
    # last, so that the frame's own machine time stays the first one probe.py records (cut.py's machine sounds read that one); the
    # lettering below uses S and fixed points only
    jt=x.RT[0]
    if jt<=t<jt+.3:
        st.state(C+tick(x,jt-.001));colour(x,t);img=blendimg(rnd(),img,smooth(t,jt,jt+.3))
    # the page of figures: the machine gives way to bare paper while the table is written
    kq=smooth(t,x.tNs-.35,x.tNs+.25)*(1-smooth(t,x.tB-.05,x.tB+1.1))
    if kq>0:img=blendimg(img,st.paperimg,kq)
    o=x.ink(img)
    plate(o,t-.2,'Fig. 10','The first wall','hidden layer')
    lab_rods(x,o,t,S)
    lab_sums(x,o,t,S)
    lab_matrix(x,o,t,S)
    lab_lever(x,o,t,S)
    lab_row(x,o,t,S)
    lab_swap(x,o,t,S)
    lab_dial(x,o,t,S)
    lab_arcs(x,o,t,S,tk)
    o.block(10,14,'First wall')
    return x.img(o)
def colour(x,t,drop=''):
    """the colouring of the parts at time t. drop '8' leaves out the eight rods' focus, 'x' the attention result's own (its integrators), 'r' the residual's,
    'c' the first wall's eight column rods', '3' and '4' the column rods 0-3 and 4-7 as the words and the residual come in (k03, k47)"""
    st=x.st
    # N9a: the eight steel rods; four carry the attention result (with the four integrators that gathered it), four the residual (from the newest tablet)
    out=1-smooth(t,x.ta1+.2,x.tW+.6)
    k8=smooth(t,x.tR8-.15,x.tRods+.2)*out*(drop!='8')
    kx=smooth(t,x.tF1-.1,x.tAtt+.3)*out*(drop!='x')
    kr=smooth(t,x.tF2-.1,x.tRes+.3)*out*(drop!='r')
    if k8>0:st.focus(r'^(B|C)\.bus\.',k8)
    if kx>0:st.focus(X_,kx);st.tint(r'^(B|C)\.bus\.[0-3]$',TV,.8*kx)
    if kr>0:st.focus(R_,kr);st.focus(r'^E\.tab\.0\.1$',kr);st.tint(R_,TB,.75*kr)
    if max(k8,kx)>0:st.focus(r'^(B|C)\.bus\.[0-3]$',max(k8,kx))              # X_ and R_ take in the rods too: keep the ink k8 has given them
    if max(k8,kr)>0:st.focus(r'^(B|C)\.bus\.[4-7]$',max(k8,kr))
    # N9b: the first wall; the eight numbers come up its columns; the twelve sums on its drums
    gone=1-smooth(t,x.tNs-.35,x.tNs+.1)
    kW=smooth(t,x.tW-.2,x.tW+.8)*gone
    if kW>0:st.focus(r'^C\.(lev|pul|rid|drum|dog|fin|pin|brk)\.',.7*kW)
    kc=smooth(t,x.tEi-.2,x.tEi+.4)*gone*(drop!='c')                      # the column rods (their cranks, cut by the frame's lower edge, stay pencil)
    if kc>0:st.focus(r'^C\.(rod|rt)\.',kc);st.tint(r'^C\.(rod|rt)\.[0-3]$',TV,.75*kc);st.tint(r'^C\.(rod|rt)\.[4-7]$',TB,.7*kc)
    ks=smooth(t,x.tTw-.15,x.tTw+.45)*gone                                # the drums already stand at .7 (kW): they keep it until ks passes it,
    if ks>0:st.focus(r'^C\.drum\.',max(ks,.7*kW));st.tint(r'^C\.drum\.',TV,.8*ks)   # rather than dropping to pale ink on ks's first frame (16.375)
    # each lever is drawn in as its number lands; the others go back to pencil as we close on lever (1,6)
    zo=1-smooth(t,x.tE+.3,x.tFr+.2)
    if x.tB-.3<t<x.tRc:
        for k,m in x.cell.items():
            if k==(HL,IL):continue
            kk=smooth(t,x.tB-.1+x.fly[k]+.55,x.tB-.1+x.fly[k]+1.0)*zo
            if kk>0:st.focus(m,kk)
    # the lever, its rod, and (vermilion) its pulley
    kl=smooth(t,x.tE+.15,x.tE+.9)*(1-smooth(t,x.tCo,x.tCo+.6)) if t<x.td-.6 else smooth(t,x.td-.3,x.td+.5)
    if kl>0:st.focus(rf'^C\.(rod|rt)\.{IL}$',kl)
    kp=smooth(t,x.tPu-.2,x.tPu+.4)*(1-smooth(t,x.tCo,x.tCo+.6))+smooth(t,x.td,x.td+.7)
    if kp>0:st.tint(rf'^C\.(pul|rid)\.{HL}\.{IL}$',TV,.8*kp)
    if t>x.td-.6 and kl>0:st.focus(x.cell[(HL,IL)],kl)
    # the row: its levers, its cord (vermilion); the four rods that bring in the words read
    kR=smooth(t,x.tRc-.1,x.tCo)*(1-smooth(t,x.tSo-.1,x.tSo+.6))
    if kR>0:st.focus(rf'^C\.(lev|pul|rid|sad|gl|gr)\.{HL}\.',kR);st.cfocus(rf'^C\.row\.{HL}$',kR,tint=TV,ta=1,r=1+1.2*kR)
    # lever (1,6) itself: inked as its number lands, and kept so (no dip) until its row has come in; then it goes with the row
    f16=x.tB-.1+x.fly[(HL,IL)];k16=smooth(t,f16+.55,f16+1.0)*(1-smooth(t,x.tSo-.1,x.tSo+.6)) if x.tB-.3<t<x.td-.6 else 0
    if k16>0:st.focus(x.cell[(HL,IL)],max(k16,kR))
    k47=smooth(t,x.tMv-.3,x.tMv+.2)*(1-smooth(t,x.tSa+.2,x.tSa+.8))*(drop!='4')  # 'adds the movements': rods 4-7 rise with the newest tablet's residual
    if k47>0:st.focus(r'^C\.(rod|rt)\.[4-7]$',k47*.75)
    k03=smooth(t,x.tMv+.8,x.tMv+1.3)*(1-smooth(t,x.tSo-.1,x.tSo+.6))*(drop!='3')  # then rods 0-3, as the words are read in (from 32.26)
    if k03>0:st.focus(r'^C\.(rod|rt)\.[0-3]$',k03*.75)
    # the dial: the dog sits at the dial's mark (vermilion); the finger is the catch
    kd=smooth(t,x.tCo-.2,x.tCo+.5)*(1-smooth(t,x.td-.4,x.td+.3))
    if kd>0:st.focus(x.dial(HD),kd);st.focus(rf'^D\.bar\.{HD}$',kd*.8)
    # their vermilion goes on 'changes what' (54.38-54.78), with row 1's dot on the graph, before HOT's case takes the vermilion
    kD=smooth(t,x.tAd2-.1,x.tAd2+.5)*(1-smooth(t,x.tClr,x.tPa2))
    if kD>0:st.tint(rf'^C\.dog\.{HD}$',TV,.85*kD)
    kF=smooth(t,x.tCa-.25,x.tCa+.35)*(1-smooth(t,x.tClr,x.tPa2))
    if kF>0:st.tint(rf'^C\.fin\.{HD}$',TV,.7*kF)
# -------------------------------------------------------------------- lettering
def vdim(o,X,y0,y1,e0,e1,label,c=INK,a=1.,k=1.,size=26,side=1,w=1.4,lab=None):
    """a vertical dimension at screen x X between heights y0 and y1, extension lines from x e0 (at y0) and e1 (at y1); label beside it"""
    if k<=0 or a<=0:return
    kk=ease(k);g=10*side
    o.line([(e0,y0),(X+g,y0)],c,w*.8,a,kk);o.line([(e1,y1),(X+g,y1)],c,w*.8,a,kk)
    L=abs(y1-y0)
    if L>3:
        o.line([(X,y0),(X,y1)],c,w,a,kk);sg=1 if y1>y0 else -1
        if L>24:
            for e,v in((y0,sg),(y1,-sg)):o.poly([(X,e),(X-3.4,e+v*12),(X+3.4,e+v*12)],c,a*kk)
    ly=lab if lab is not None else (y0+y1)/2
    o.text(X+side*14,ly+size*.33,label,size,'i',c,a,'l' if side>0 else 'r',max(0,(k-.3)/.7),halo=6)
def lab_rods(x,o,t,S):
    """N9a: the number on each steel rod; which four are the attention result and which four the residual; the newest tablet"""
    st=x.st;gone=1-smooth(t,x.tStr-.9,x.tStr-.35)
    if gone>0 and t>x.tN8-.2:
        for i in range(8):
            p=st.xy((XV,BUSY,BUSZ+BUSP*i))
            c=mixc(INK,VERM,smooth(t,x.tAtt-.2,x.tAtt+.3)) if i<4 else mixc(INK,BLUE,smooth(t,x.tRes-.2,x.tRes+.3))
            k=seg(t,x.tN8-.1+.07*i,x.tN8+.35+.07*i)
            if k<=0:continue
            v=fmt(x.S1['u'][i]);wd=o.width(v,30,'b')
            o.rect(p[0]-wd/2-8,p[1]-14,wd+16,30,PAPER,.93*gone*min(1,2*k),r=5)      # a little paper tag on the rod, so that a minus sign reads
            o.text(p[0],p[1]+10,v,30,'b',c,gone,'c',k=k)
        for g,(lab,col,t0) in enumerate((('the attention result',INK,x.tAtt),('residual',BLUE,x.tRes))):
            kb=seg(t,t0-.15,t0+.45)
            if kb<=0:continue
            p0=st.xy((XV,BUSY,BUSZ+BUSP*4*g));p1=st.xy((XV,BUSY,BUSZ+BUSP*(4*g+3)))
            X=max(p0[0],p1[0])+50;y0=p0[1]+14;y1=p1[1]-22
            o.line([(X-12,y0),(X,y0),(X,y1),(X-12,y1)],col,1.8,gone,kb)
            o.text(X+16,(y0+y1)/2+11,lab,32,'i',col,gone,'l',k=seg(t,t0,t0+.75),halo=8)
    kt=seg(t,x.tTab-.45,x.tTab+.35);at=1-smooth(t,x.ta1+.3,x.ta1+.8)           # written in, then faded (not unwritten)
    if kt>0 and at>0:
        p=st.xy((-4.575+.035,-.16,1.25+.035));o.leader(p,(p[0]+150,p[1]-46),'the newest tablet',30,'i',INK,k=kt,a=at,side='r',halo=7)
def lab_sums(x,o,t,S):
    """N9b: the twelve sums, one on each row's drum"""
    st=x.st;gone=1-smooth(t,x.tNs-.4,x.tNs)
    if gone<=0 or t<x.tTw-.3:return
    for h in range(12):
        p=st.xy((XD+.15,0,Z0+ZP*h+FALL+RHO-RD))
        o.text(p[0],p[1]+10,fsum(x.S1['z'][h]),28,'b',VERM,gone,'l',k=seg(t,x.tTw-.1+.05*h,x.tTw+.35+.05*h),halo=7)
def lab_matrix(x,o,t,S):
    """N9b: the 96 numbers written as a table on bare paper; then each flies to its own pulley; lever (1,6)'s stays"""
    st=x.st;kw=seg(t,x.tNs-.1,x.tNs+1.3)
    if kw<=0 or t>x.tRc+.45:return
    tB=x.tB-.1;f0=font('t',25);rp=RHO*1080/(2*st.cam.size)
    xs=[c[0] for c in x.mcell.values()];ys=[c[1] for c in x.mcell.values()];L,R_,T,B=min(xs)-44,max(xs)+44,min(ys)-30,max(ys)+14
    kb=ease(seg(t,x.tTb-.95,x.tTb-.35));ab=1-smooth(t,tB,tB+.5)                 # the brackets: drawn in, then faded
    if kb>0 and ab>0:
        for s,X in((1,L),(-1,R_)):o.line([(X+s*14,T),(X,T),(X,B),(X+s*14,B)],INK,2.2,ab,kb)
    for (h,i),(mx,my) in x.mcell.items():
        r=11-h;ap=x.tNs+.05+.9*r/11+.25*i/7;al=seg(t,ap,ap+.15)
        if al<=0:continue
        v=fmt(x.W1[h][i]);t0=tB+x.fly[(h,i)];k=seg(t,t0,t0+.85)
        if k<=0:
            wd=f0.measureText(v);o.c.drawString(v,mx-wd/2,my+8,f0,o.fill(INK,al));continue
        me=(h,i)==(HL,IL)
        piv,pul,rod=colpos(h,i,S);q=st.xy(pul)
        sz=lerp(25,19,ease(k));dy=rp+10
        if me:sz=lerp(sz,40,smooth(t,x.tE+.3,x.tPu));al*=1-seg(t,x.tRc-.05,x.tRc+.4)      # grows as the camera closes in; goes with the product
        elif t>x.tE+.3:al*=1-seg(t,x.tE+.3,x.tE+1.0)                                    # the other 95 fade as the camera starts in
        if al<=0:continue
        q=q+np.array([0,-dy])
        e=ease(k);px=mx+(q[0]-mx)*e;py=my+(q[1]-my)*e-30*math.sin(min(1,k)*math.pi)*(1-k*.5)
        cc=mixc(INK,VERM,seg(k,.0,.6))
        if px<-60 or px>1980 or py<-40 or py>1120:continue
        o.text(px,py+sz*.33,v,sz,'t',cc,al,'c',halo=4 if k>=1 else 0)
def lab_lever(x,o,t,S):
    """N9b: the pulley's place along its lever (0 at the pivot, 1 where the rod works it); the rod's travel and the pulley's, live; the product"""
    st=x.st
    piv,pul,rod=colpos(HL,IL,S);s=U*S['u'][IL];sp=max(-.97,min(.97,s/ARM));cp=math.sqrt(1-sp*sp)
    P0=np.array(st.xy(piv));P1=np.array(st.xy(piv+np.array([ARM*cp,0,-ARM*sp])));Q=np.array(st.xy(pul))
    d=P1-P0;u=d/max(1e-6,np.hypot(*d));n=np.array([u[1],-u[0]])                 # along the lever, and across it (upward on the screen)
    kr=seg(t,x.tPl-.1,x.tPl+.6)*(1-smooth(t,x.tMu-.35,x.tMu+.15))                 # lettered as the zoom settles, at 'place'
    if kr>0:
        for p,l in((P0,'0'),(P1,'1')):
            o.line([p-n*17,p-n*31],INK,1.8,kr,1);q=p-n*52;o.text(q[0],q[1]+11,l,32,'i',INK,kr,'c',halo=7)
    on=fade(t,x.tMu-.15,x.tRc+.4,.3,.45)                                         # both dimensions stay whole to 'Each' (29.67)
    if on>0:
        p0,q0,r0=colpos(HL,IL,x.S0)
        rm=abs(S['u'][IL]-x.u0)*U*1000;pm=x.w*rm
        A0=st.xy(r0);A1=st.xy(rod);B0=st.xy(q0);B1=st.xy(pul);rr=.006*1080/(2*st.cam.size);rp=RHO*1080/(2*st.cam.size)
        vdim(o,A0[0]+rr+70,A0[1],A1[1],A0[0]+rr+4,A1[0]+rr+4,'%.1f mm'%rm,INK,on,1,30,1)
        vdim(o,B0[0]-rp-60,B0[1],B1[1],B0[0]-rp-4,B1[0]-rp-4,'%.1f mm'%pm,VERM,on,1,32,-1,1.8,lab=min(B0[1],B1[1])+2)
    # the product, fixed on the sheet, with its own fade: written from 'by' (the rod reaches 80.0 mm at 28.46), whole 28.95-30.96, gone by 31.41
    kf=seg(t,x.tTh-.15,x.tTh+.35);af=fade(t,x.tMu-.15,x.tAd+.65,.3,.45)
    if kf>0 and af>0:o.text(1000,975,'%s × %.1f mm = %.1f mm'%(fmt(x.w),x.rod_mm,x.pul_mm),40,'i',VERM,af,'c',k=kf,halo=8)
def lab_row(x,o,t,S):
    """N9b-N9c: the row's sum, live, beside its drum, as the words are read in"""
    st=x.st;on=fade(t,x.tAd-.1,x.tTea,.4,.45)                                   # in at 'adds', as the camera settles; gone at 'tea' (34.66), as the table arrives,
                                                                                 # so that its 'the sum' never shares the frame with the table's 'sum moves'
    if on<=0:return
    p=st.xy((XD+.135,-.06,Z0+ZP*HL+FALL+RHO-RD+.03))
    o.text(p[0],p[1]+14,fsum(S['z'][HL]),42,'b',VERM,on,'l',halo=8)
    o.text(p[0],p[1]-40,'the sum',30,'i',INK,on,'l',k=seg(t,x.tAd-.15,x.tAd+.6),halo=7)
def lab_swap(x,o,t,S):
    """N9c: what swapping TEA for MOON does to one row (row index 4, not the row in view) at this turn, with HOT and with ROUND as the
    adjective, a line as each is said: its sum moves the same way with both (sums alone); the right answers, as taught, go opposite ways; after
    its mark and the catch it passes something on with HOT and nothing with ROUND. A little table on paper, fixed on the sheet below the rack,
    so that it stays put through the move from the row to the dial, and sits below the dial's lettering and graph through the catch's lines"""
    on=fade(t,x.tTea,x.tOut,.4,.45)                                             # in at 'tea' (34.66), as the row's own lettering goes; out with the graph, 59.09-59.54
    if on<=0:return
    sg=lambda v:'0' if abs(v)<.005 else ('+' if v>0 else '−')+fsum(abs(v))
    hd='TEA → MOON*, in one row*';L=1040;Ws=o.width(hd,30,'b')                  # N9c: 'Now, in one row, the same swap...'
    c1=L+Ws+97;c2=c1+150;R=c2+57;y0,y1,y2,y3=828,865,901,937                   # the stub at the left; the HOT and ROUND columns centred at c1, c2
    o.rect(L-26,y0-30,R-L+52,y3-y0+46,PAPER,.84*on)                           # x 1014-1724, y 798-953: clear of the wall's plaque (row shot) and the dial's rim,
                                                                               # the rack (787) in the dial shot and the title block (966)
    o.text(L,y0,hd,30,'b',INK,on,'l',k=seg(t,x.tTea+.24,x.tMoon+.48),halo=4)   # 'swapping tea for moon': TEA lands after 'tea', MOON after 'moon'
    o.line([(L,y0+11),(R,y0+11)],INK,1.2,.75*on,ease(seg(t,x.tMoon+.1,x.tMoon+.7)))
    # 'the same way': the adjectives' columns are headed and the sum's move written in, left to right
    o.text(L,y1,'sum moves',30,'i',INK,on,'l',k=seg(t,x.tSame-.28,x.tSame+.1),halo=4)
    for cx,j,t0 in((c1,ADJ2[0],x.tSame+.02),(c2,ADJ2[1],x.tWay+.06)):
        k=seg(t,t0,t0+.38)
        o.text(cx,y0,j,30,'b',INK,on,'c',k=k,halo=4);o.text(cx,y1,sg(x.dz[j]),30,'b',INK,on,'c',k=k,halo=4)
    # 'But the right answers go opposite ways: the tea is hot and the moon isn't, and the moon is round and the tea isn't':
    # the stub on 'right answers'; then each column's answers (tea's, then moon's, as taught) as its adjective is said
    o.text(L,y2,'right answer',30,'i',INK,on,'l',k=seg(t,x.tRi-.05,x.tRi+.5),halo=4)
    for cx,j,t0 in((c1,ADJ2[0],x.tHo2),(c2,ADJ2[1],x.tRo2)):
        o.text(cx,y2,'%s → %s'%(x.yes['TEA',j],x.yes['MOON',j]),30,'b',INK,on,'c',k=seg(t,t0-.05,t0+.75),halo=4)
    # 'Now, in one row, the same swap changes what passes on with hot, and nothing with round': the stub on 'passes on', HOT's on 'hot', ROUND's 0 on 'nothing'.
    # The one vermilion value is what passes on with HOT (here and on the graph, hcol); ROUND's nothing is ink
    o.text(L,y3,'passed on',30,'i',INK,on,'l',k=seg(t,x.tPa2-.05,x.tOn+.3),halo=4)
    for cx,j,t0,c in((c1,ADJ2[0],x.tHo3-.05,hcol(x,t)),(c2,ADJ2[1],x.tNo2+.05,INK)):
        o.text(cx,y3,sg(x.dy[j]),30,'b',c,on,'c',k=seg(t,t0,t0+.35),halo=4)
def hcol(x,t):
    """HOT's case: vermilion, cooling to ink as N9d begins and the lever's pulley takes the vermilion (58.34-58.84)"""
    return mixc(VERM,INK,smooth(t,x.td-.1,x.td+.4))
def lab_dial(x,o,t,S):
    """N9c: the dial's mark (bias); the catch (ReLU); a little graph of what the catch passes on against the sum plus the mark;
    on it, at the last sentence, where the swap takes one row's sum + mark with HOT (over zero) and with ROUND (not)"""
    st=x.st;on=fade(t,x.tDi-.4,x.td,.4,.45)                                     # the leaders: out by N9d (58.44), as the camera leaves the dial
    og=fade(t,x.tDi-.4,x.tOut,.4,.45)                                           # the graph: out with the table, 59.09-59.54
    if og<=0:return
    zd=Z0+ZP*HD+FALL+RHO-RD;b=x.b[HD];zb=S['z'][HD]+b;yy=S['y'][HD]
    at=lambda an,r:np.array(st.xy((XD+r*math.cos(an),-.08,zd+r*math.sin(an))))
    C0=at(0,0)
    # the dog (its mark): the leader comes down to it from above and to the right, clear of the finger, which lies just behind the dog
    # (further round, to the left); it rides the dog as the sum starts to fall, and goes before the finger, still pushed, could cross it
    km=seg(t,x.tAd2-.25,x.tAd2+.55);am=on*(1-smooth(t,x.tPa-.15,x.tPa+.12))
    if km>0 and am>0:
        p=at(REST-OFF+AZ*zb,.0712);o.leader(p,(C0[0]+100,C0[1]-405),'its mark',32,'i',INK,k=km,a=am,side='r',sub='bias',subc=BLUE,halo=7)
    # the finger (the catch): the leader goes up and to the left from the finger's end, away from the dog, and rides it to its stop
    kc=seg(t,x.tCa-.3,x.tCa+.5)
    if kc>0 and on>0:
        p=at(REST+AZ*max(0,zb),.07);o.leader(p,(C0[0]-140,C0[1]-405),'the catch',32,'i',INK,k=kc,a=on,side='l',sub='ReLU',subc=BLUE,halo=7)
    # the little graph: what the catch passes on (y) for the sum plus the dial's mark (z + b), from -2.4 so that ROUND's -2.17 fits
    gx,gy,gw,gh=1300,520,500,290;z0,z1=-2.4,2.6;Y1=1.25
    X=lambda z:gx+gw*(z-z0)/(z1-z0);Y=lambda y:gy-gh*y/Y1
    kg=seg(t,x.tMk-.5,x.tMk+.3)
    if kg<=0:return
    o.rect(gx-62,gy-gh-64,gw+120,gh+164,PAPER,.84*og*kg)                       # x 1238-1858, y 166-620: clear of the dial's scale and the rack
    o.line([(X(z0),Y(0)),(X(z1),Y(0))],PENCIL,1.3,og,kg);o.line([(X(0),Y(0)+28),(X(0),Y(Y1))],PENCIL,1.3,og,kg)   # zero's line runs on below the axis,
    o.line([(X(z0),Y(0)),(X(0),Y(0)),(X(2.2),Y(1.1)),(X(z1),Y(1.1))],INK,2.8,og,kg)   # past ROUND's arrow; the catch: nothing below zero, half above, up to 1.1
    o.text(X(z1),Y(0)+56,'sum + mark',31,'i',INK,og,'r',k=kg,halo=4);o.text(X(0)+12,Y(Y1)+8,'passed on',31,'i',INK,og,'l',k=kg,halo=4)
    o.text(X(z1)+8,Y(1.1)+10,'1.1',31,'i',INK,og,'l',k=kg,halo=4)
    kz=smooth(t,x.tClr,x.tPa2)                                                  # 'changes what' (54.38-54.78): row 1's dot goes (it is another row's), the 0 goes to ink
    o.text(X(0),Y(0)+56,'0',32,'i',mixc(VERM,INK,kz),og,'c',k=seg(t,x.tZe-.25,x.tZe+.3),halo=4)
    if z0<zb<z1 and kz<1:o.dot((X(zb),Y(yy)),8,VERM,og*kg*(1-kz))
    # one row's sum + mark, TEA (the arrow's tail) to MOON (its head), from the machine (x.zb): with HOT it crosses zero, so the catch passes
    # half of 1.17 (.58) where it passed nothing; with ROUND it stays below zero, so the catch passes nothing both times
    kh=seg(t,x.tWh-.05,x.tWh+.4)                                                # on 'with hot' (55.22)
    if kh>0:
        c=hcol(x,t);A=(X(x.zb['TEA','HOT']),Y(x.SW['TEA','HOT']['y'][HS]));B=(X(x.zb['MOON','HOT']),Y(x.SW['MOON','HOT']['y'][HS]))
        o.dot(A,6,c,og*min(1,3*kh));o.arrow(A,B,c,3.0,og,kh,head=16)
        kl=seg(t,x.tWh+.15,x.tWh+.65)
        o.text(B[0]+13,B[1]+36,'HOT',26,'b',c,og,'l',k=kl,halo=5)
        o.text(B[0]+13,B[1]+66,fsum(x.zb['TEA','HOT'])+' → '+fsum(x.zb['MOON','HOT']),26,'i',c,og,'l',k=kl,halo=5)
    kr=seg(t,x.tAn-.02,x.tAn+.38)                                               # on 'and nothing' (56.02), under the flat of the line so as not to merge with it
    if kr>0:
        yl=Y(0)+16;A=(X(x.zb['TEA','ROUND']),yl);B=(X(x.zb['MOON','ROUND']),yl);m=(A[0]+B[0])/2
        o.dot(A,5,INK,og*min(1,3*kr));o.arrow(A,B,INK,2.6,og,kr,head=14)
        kl=seg(t,x.tAn+.08,x.tAn+.5)                                            # whole by 56.52: 2.57 s before the fade
        o.text(m,yl+32,'ROUND',26,'b',INK,og,'c',k=kl,halo=5)
        o.text(m,yl+62,fsum(x.zb['TEA','ROUND'])+' → '+fsum(x.zb['MOON','ROUND']),26,'i',INK,og,'c',k=kl,halo=5)
def lab_arcs(x,o,t,S,tk):
    """N9d: the lever's end swings on an arc, not a straight line; so the cord it takes up is slightly off the exact product; the last nudges used the real arcs"""
    st=x.st;on=smooth(t,x.td+.3,x.td+.9)
    if on<=0:return
    piv,pul,rod=colpos(HL,IL,S);w=x.w;E=.1095;fm=math.asin(U/ARM)       # st_C.py lever(): the end of the lever is .1095 from its pivot
    P=lambda f:st.xy(piv+[-E*math.cos(f),0,E*math.sin(f)])
    # the arc the end of the lever can travel, the straight line beside it, and (vermilion) the part of the arc it has travelled
    o.line([P(f) for f in np.linspace(-fm,fm,40)],PENCIL,1.6,on*.9,1,dash=(7,7))
    o.line([st.xy(piv+[-E,0,E*math.sin(fm)]),st.xy(piv+[-E,0,-E*math.sin(fm)])],INK,1.4,on*.8,1)
    if tk>=24:
        ph=[math.asin(max(-.97,min(.97,U*u/ARM))) for tt,u in x.sw if tt<=tk-24]+[math.asin(max(-.97,min(.97,U*S['u'][IL]/ARM)))]
        f0,f1=min(ph),max(ph)
        if f1-f0>1e-3:o.line([P(f) for f in np.linspace(f0,f1,40)],VERM,3.2,on,1)
    # chart: how far the cord taken up by this lever is from the exact product, over the rod's whole travel
    kc=seg(t,x.tMul-.5,x.tMul+.2)
    if kc<=0:return
    gx,gy,gw=1225,575,500;sm=40;K=430                 # 430 px per mm, off the exact product
    X=lambda s:gx+gw*(s+sm)/(2*sm);Y=lambda d:gy-K*d
    dev=lambda s:takeup(w,s/1000)*1000-2*w*s
    o.rect(gx-172,gy-236,gw+278,416,PAPER,.84*kc*on)                               # room for the 0.26 mm at the left and the note at the foot
    o.line([(X(-sm),Y(0)),(X(sm),Y(0))],INK,1.5,on,kc)
    o.text(X(sm)+12,Y(0)+10,'exact',30,'i',INK,on,'l',k=kc,halo=4)
    o.text(X(-sm)+16,Y(dev(-sm))-14,'with the arcs',30,'i',VERM,on,'l',k=kc,halo=4)
    o.text(X(0),gy-198,'how far off',31,'i',INK,on,'c',k=kc,halo=4)
    o.line([(X(s),Y(dev(s))) for s in np.linspace(-sm,sm,81)],VERM,2.8,on,kc)
    for s in(-sm,0,sm):o.line([(X(s),Y(0)),(X(s),Y(0)+9)],INK,1.2,on,kc)
    o.text(X(-sm),Y(0)+40,'−40',30,'i',INK,on,'c',k=kc,halo=4);o.text(X(0),Y(0)+40,'0',30,'i',INK,on,'c',k=kc,halo=4)
    o.text(X(sm),Y(0)+40,'40 mm',30,'i',INK,on,'c',k=kc,halo=4);o.text(X(0),Y(0)+78,'rod travel',30,'i',INK,on,'c',k=kc,halo=4)
    s=U*S['u'][IL]*1000
    if -sm-1<s<sm+1:o.dot((X(s),Y(dev(s))),7,VERM,on*kc)
    kd=seg(t,x.tSl-.2,x.tSl+.6)
    if kd>0:
        d=dev(-sm);vdim(o,X(-sm)-26,Y(0),Y(d),X(-sm)-6,X(-sm)-6,'%.2f mm'%d,VERM,on,kd,30,-1,1.4)
    kt=seg(t,x.at('N9d','twenty')-.1,x.at('N9d','twenty')+1.1)                       # one line, from 'twenty'; the narration says the rest
    if kt>0:o.text(X(0),gy+148,'20,000 nudges with the real arcs',32,'i',INK,on,'c',k=kt,halo=6)
