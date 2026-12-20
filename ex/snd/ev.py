"""What makes a sound in the film, when, and where it stands: read off the machine's own movements (film.json, data/reads.json), not set by ear.
   python ev.py [SHOT ...]      prints it.   events() -> [dict(t, k, p=(x,y,z), g=dB, shot, ...)] ; near(q,t,p) -> loudness dB, side -1..1, dull Hz ; rate(t) -> ticks of the machine a second
Ticks of one turn of the machine (24 = one word): 1..16 the ring stops at one word after another (the wheel under it locks at +.43, the pins drop on the tablet at +.5 and are lifted at +.94);
17.16 the bar begins to fall; it rests on a rod at 'touch'; 18.35-18.7 the hook takes a tablet; 18.8-22.3 the chain carries it; it lands in the ring at 'arrive'+.22"""
import json,math,os,sys,random
import numpy as np
X=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,X)
from shotlib import Shots,ev,W,H
RD=json.load(open(X+'/data/reads.json'));XV=lambda v:-.05+.22*v
RING=(-5.3,.15,.95);PINS=(-4.575,-.14,1.25);LAND=(-4.515,.15,1.25);GEAR=(5.9,.1,1.7);WALL1=(-1.7,0,2.3);WALL2=(2.4,0,2.3)
S=Shots();FILM=S.F['shots'];TL=json.load(open(X+'/data/tl.json'))
LN={l['id']:l for l in TL['lines']};_n=lambda s:''.join(c for c in s.lower() if c.isalnum())
def w(k,x,n=1,end=0):
    for q in LN[k]['words']:
        if _n(q[0])==_n(x):
            n-=1
            if n==0:return q[2 if end else 1]
    raise KeyError((k,x))
def mt(q,t):return ev(q['kin']['mt'],t,'lin') if q.get('kin') and 'mt' in q['kin'] else None
def rate(q,t,h=1/48):
    "how fast the machine runs at t (ticks a second); jumps between two pieces do not count"
    if not q.get('kin') or q['kin']['s']=='train':return 0.
    a,b=mt(q,max(q['t0'],t-h)),mt(q,min(q['t1']-1e-3,t+h))
    if a is None or b<a or b-a>.9:return 0.
    return (b-a)/(2*h)
_cam={}
def camera(q,t):
    k=(q['id'],round(t*12))
    if k not in _cam:
        nodes=S.kin(q,t)['nodes'] if q.get('follow') else None;_cam[k]=S.cam(q,t,nodes)
    return _cam[k]
def near(q,t,p):
    if q.get('field'):return -40.,0.,2000.
    c=camera(q,t);v=np.asarray(p,float)-c.p;d=float(np.linalg.norm(v));f=c.k/W*36.;e=d*(38./f)**.8;x=float(v@c.r)/max(.2,d);front=float(v@c.f)/max(.05,d)
    side=max(-1.,min(1.,x*1.25*(f/38.)**.5));g=-20*math.log10(math.hypot(e,.55)/1.25)*.82
    if front<.5:g-=5*(1-max(0.,front)/.5)
    return max(-30.,min(3.5,g)),side*.75,max(1800.,min(18000.,15000./(1+.12*max(0.,e-1.2))))
def turns(q,dt=1/480):
    "all moments at which something happens in the machine during a shot"
    if not q.get('kin') or q['kin']['s']=='train' or 'mt' not in q['kin'] or not isinstance(q['kin']['mt'],list):return []
    s=q['kin']['s'];R=RD[s];o=[];t=q['t0'];a=mt(q,t);N=int((q['t1']-q['t0'])/dt)
    marks=[]
    for c,r in enumerate(R):
        B=c*24
        for k in range(1,17):
            marks.append((B+k+.43,'idx',RING,0,{}));wd=r['reads'][k-1]
            if wd[0]:marks+=[(B+k+.5,'pins',PINS,0,dict(word=wd[0],a=wd[1],slot=wd[2])),(B+k+.94,'pinsup',PINS,-9,{})]
        marks.append((B+23.29,'on',RING,-4,{}))                                                          # the ring's last step, by which it brings the next slot under the chain
        marks+=[(B+.55,'feel',(-4.57,-.14,1.10),-3,{}),(B+.72,'clamp',(-4.57,-.14,1.05),-6,{})]
        if r['start']:
            x=XV(RD['voc'].index(r['word']));marks+=[(B+r['start'],'fall',(x,-.12,4.45),-6,{}),(B+r['touch'],'touch',(x,-.12,r['bar']+4.1),0,dict(word=r['word'])),(B+18.12,'trig',(x,0,4.55),-7,{})]
        elif r['word']:marks+=[(B+17.8,'key',(1.95,-.7,.55),-2,dict(word=r['word']))]
        if r['word']:
            x=XV(RD['voc'].index(r['word']));marks+=[(B+18.40,'hook',(x,.1,4.62),0,dict(word=r['word'])),(B+18.72,'hang',(x,.1,4.58),-2,dict(word=r['word'])),(B+r['arrive']+.21,'land',LAND,0,dict(word=r['word'])),(B+22.8,'press',LAND,-10,{})]
    marks.sort(key=lambda m:m[0]);T=np.array([m[0] for m in marks])
    for i in range(1,N+1):
        u=q['t0']+i*dt;b=mt(q,min(u,q['t1']-1e-4))
        if a<b<a+.5:
            for j in range(np.searchsorted(T,a,'right'),np.searchsorted(T,b,'right')):
                m=marks[j];x=u-dt+dt*(m[0]-a)/(b-a);o.append(dict(t=round(x,4),k=m[1],p=m[2],g=m[3],shot=q['id'],v=(b-a)/dt,c=int(m[0]//24),s=s,**m[4]))
        a=b
    return o
HOME=dict(sol=(-1.25,-5.),gap=(1.75,-5.),fact=(-1.25,-5.))
def place(s,k):
    cx,cy=HOME[s]
    if s=='fact':return cx+(k//7-3.5)*.262,cy+(3-k%7)*.205,0.
    return cx+(k%10-4.5)*.262,cy+(4.5-k//10)*.205,0.
def cards(q):
    o=[]
    for c in (q.get('p') or {}).get('cards',[]):
        s,md=c['s'],c.get('mode','lie');n=56 if s=='fact' else 100
        for k in range(n):
            p=place(s,k)
            if md=='fall':r=random.Random(f'o{s}{k}');b=c['t0']+c['dt']*((9-k//10)*10+k%10+r.uniform(-4,4));o.append(dict(t=b+c.get('dur',.85)*.97,k='card',p=p,g=0))
            elif md=='turn' and k in c['which']:r=random.Random(f't{s}{k}');b=c['t0']+c.get('spread',.9)*r.random();d=c.get('dur',.6);o+=[dict(t=b+.06,k='pick',p=p,g=-4),dict(t=b+d*.95,k='card',p=p,g=-1)]
            elif md=='wave':b=c['t0']+c['dt']*k;d=c.get('dur',.7);o+=[dict(t=b+.06,k='pick',p=p,g=-6),dict(t=b+d*.94,k='card',p=p,g=-3)]
    return [dict(e,shot=q['id']) for e in o if q['t0']-.02<=e['t']<q['t1']+.3]
PH=(-2.128,-1.79,.8);COLX=lambda i:-2.84+.297*i
def moves(L,least=0.):
    "pieces of a list of keys in which something changes: (from, to, before, after)"
    return [(x[0],y[0],x[1],y[1]) for x,y in zip(L,L[1:]) if y[0]>x[0] and (abs(y[1]-x[1])>least if not isinstance(x[1],list) else max(abs(a-b) for a,b in zip(x[1],y[1]))>least)]
def rods(q):
    "moments at which rods of the first wall are moved by hand in this shot: [(from, to), ...]"
    u=((q.get('kin') or {}).get('o') or {}).get('u')
    if not u or not isinstance(u[0],list):return []
    return sorted({(round(a,3),round(b,3)) for a,b,_,_ in moves(u,.02) if q['t0']-.1<=a<q['t1']})
def handmade():
    "what is moved for the film and is not the machine's own turn; read off the shots (film.json)"
    o=[]
    def a(q,t,k,p,g=0.,**x):
        if q['t0']-.03<=t<q['t1']:o.append(dict(t=t,k=k,p=p,g=g,shot=q['id'],**x))
    for q in FILM:
        P=q.get('p') or {};K=q.get('kin') or {};O=K.get('o') or {};ph=P.get('phone');t0=q['t0']
        if ph and isinstance(ph.get('pic'),list):
            for t,n in ph['pic']:                                              # letters that somebody types; the message goes off
                if n[0]=='q' or (n[:3]=='a_t' and n!='a_t0'):a(q,t,'tap',PH)
                if n in('s0','a_s0'):a(q,t,'send',PH)
                if n in('x0','k1'):a(q,t,'send',PH,-3)
        for i,b in enumerate(P.get('tab') or []):
            at=b['at'];w_=RD['voc'][b['v']]
            if isinstance(at[0],list):
                for x,y in zip(at,at[1:]):
                    if x[1][2]-y[1][2]>.5:a(q,y[0],'down',y[1][:3],0,word=w_);a(q,y[0]+.02,'hang',y[1][:3],-7,word=w_)
            if b.get('rounds') and not i:[a(q,y[0],'cut',(-1.25,-3.62,1.69),0) for x,y in zip(b['rounds'],b['rounds'][1:]) if y[1]!=x[1]]
        for b in P.get('big') or []:
            if isinstance(b.get('z'),list):a(q,b['z'][1][0],'photo',(-6.05,.35,1.2),0,n=b['n'])
            at=b.get('at')
            if at and isinstance(at[0],list) and len(at)>1:
                x,y=at[0],at[-1];p=x[1][:3]
                if abs(y[1][0]-x[1][0])>.8:a(q,x[0]+.10,'away',p,2)
                else:a(q,y[0]-.03,'card',y[1][:3],-1)
                if b['n'] in('pc0','pw0'):a(q,x[0]+.01,'snip',(p[0]+.2,p[1],0.),0)
        L=P.get('plate')
        if L:[a(q,x,'plate',(-2.1,-4.4,0),0,dur=y-x) for x,y,_,_ in moves(L,.001)]
        k=P.get('key')
        if k:a(q,k[1][0],'key_in',(1.44,-.05,2.76),0);a(q,k[3][0]-.06,'clamped',(1.44,-.05,2.76),0,dur=k[3][0]-k[2][0])
        L=O.get('lift')
        if isinstance(L,list):
            for x,y,u,v in moves(L):a(q,x+.02 if v>u else y-.02,'lift' if v>u else 'put',(-3.365,-.15,2.18),0)
        W=[r for r in O.get('wt') or [] if isinstance(r[3],list)];z=q['cam'][0][1][5] if q.get('cam') else 2.
        if len(W)>40:                                                          # the pulleys of a whole wall, each a tiny bit
            for x,y,_,_ in moves(W[0][3]):a(q,x,'round',WALL2,2,dur=y-x)
        else:
            for m,h,i,k in W:
                for x,y,u,v in moves(k,.02):a(q,x,'slide',(COLX(i)+.09*v,-.03,.85+.27*h) if m=='W1' else (-.05+.22*h,-.03,z),0,dur=y-x)
        r=O.get('round')
        if isinstance(r,list):
            for x,y,u,v in moves(r):a(q,x,'rounds' if abs(v-u)>1 else 'round',WALL1 if 'wall1' in (q.get('lv') or {}) else WALL2,0,dur=y-x,n=abs(v-u))
        for b in q.get('sp') or []:                                            # small lamps that go on beside what is talked about
            L=b.get('lv')
            if isinstance(L,list):[a(q,x[0]+.04,'bulb',b['a'],0) for x,y in zip(L,L[1:]) if y[1]-x[1]>.5 and y[0]-x[0]<.7]
        L=P['bulbs'].get('w') if isinstance(P.get('bulbs'),dict) else None
        if isinstance(L,list):[a(q,L[-2][0]+.1+.09*i,'bulb',(-6.05,.35,1.2),-2) for i,v in enumerate(L[-1][1]) if v>.3]
        if q['id']=='02b':                                                     # the lamps of the hall go on, one after another
            for k,p in(('carousel',(-5.3,.15,2.)),('attention',(-3.4,0,2.5)),('wall1',(-1.7,0,3.)),('wall2',(1.6,0,3.)),('rods',(2.4,0,4.4)),('tower',(6.2,0,3.))):a(q,q['lv'][k][0][0]+.05,'lamp',p,0,n=k)
        if q['id']=='01a':a(q,w('01a','photo')+.10,'shutter',PH,2)
        if q['id'] in('09l','09o'):a(q,t0,'cup',(-2.245,-1.63,.8),0)
    return o
def events():
    o=handmade()
    for q in FILM:o+=turns(q)+cards(q)
    o.sort(key=lambda e:e['t']);return o
if __name__=='__main__':
    E=events();want=sys.argv[1:];print(len(E),'events')
    WL=[(b,x) for l in TL['lines'] for x,b,_ in l['words']]
    for e in E:
        if want and e['shot'] not in want:continue
        if not want and e['k'] in('idx','pins','pinsup','card','pick','press','feel','clamp'):continue
        g,p,f=near(S.by[e['shot']],e['t'],e['p']);nw=min(WL,key=lambda z:abs(z[0]-e['t']))
        print(f"{e['t']:8.2f} {e['shot']:4s} {e['k']:7s} {str(e.get('word') or e.get('n') or ''):9s} g{g+e['g']:6.1f} side{p:5.2f} f{f:6.0f}  v{e.get('v',0):5.2f}   {nw[1]} {nw[0]-e['t']:+.2f}")
