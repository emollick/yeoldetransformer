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
def handmade():
    "what people do and what is not the machine: times come from the same words as in shots.py"
    o=[];by=S.by
    def a(sh,t,k,p,g=0.,**x):o.append(dict(t=t,k=k,p=p,g=g,shot=sh,**x))
    PH=(-2.128,-1.79,.8)
    for i,(t,n) in enumerate(by['01a']['p']['phone']['pic']):
        if n.startswith('a_t') and i:a('01a',t,'tap',PH,0)
        if n=='a_s0':a('01a',t,'send',PH,0)
    for t,n in by['12c']['p']['phone']['pic']:
        if n.startswith('b_m') and n!='b_m1':a('12c',t,'tap',PH,1)
    lv=by['03b']['lv']
    for k,p in(('carousel',(-5.3,.15,2.)),('attention',(-3.4,0,2.5)),('wall1',(-1.7,0,3.)),('wall2',(1.6,0,3.)),('rods',(2.4,0,4.4)),('tower',(6.2,0,3.))):a('03b',lv[k][0][0]+.05,'lamp',p,0,n=k)
    q=by['06i']['kin']['o']['lift'];a('06i',q[0][0]+.02,'lift',(-3.365,-.15,2.18),0)
    q=by['07a']['kin']['o']['lift'];a('07a',q[-1][0]-.02,'put',(-3.365,-.15,2.18),0)
    for sh,i in(('08d',0),('08f',1)):
        r=by[sh]['kin']['o']['wt'][i];k=r[3];a(sh,k[0][0],'slide',(1.48,-.03,by[sh]['cam'][0][1][5]),0,dur=k[1][0]-k[0][0])
    q=by['08k']['p']['plate']
    for i in(1,3):a('08k',q[i][0],'plate',(-2.1,-4.4,0),0,dur=.3)
    for sh in('08l','08n','12b'):
        r=by[sh]['kin']['o']['round']
        for x,y in zip(r,r[1:]):
            if y[1]-x[1]>.5 and by[sh]['t0']<=x[0]<by[sh]['t1']-.02:a(sh,x[0],'round',WALL2,0,dur=y[0]-x[0])
    for sh in('08h','08o','08q','08s','08u','11c'):
        r=by[sh]['kin']['o']['round']
        for x,y in zip(r,r[1:]):
            if abs(y[1]-x[1])>1:a(sh,x[0],'rounds',WALL1 if sh in('08h','08o','08s') else WALL2,0,dur=y[0]-x[0],n=abs(y[1]-x[1]))
    for t,_ in by['08m']['p']['tab'][0]['rounds'][1:]:a('08m',t,'cut',(-1.25,-3.62,1.69),0)
    k=by['08x']['p']['key'];a('08x',k[1][0],'key_in',(1.44,-.05,2.76),0);a('08x',k[3][0]-.06,'clamped',(1.44,-.05,2.76),0,dur=k[3][0]-k[2][0])
    k=by['11b']['p']['cards'][0]['move'][0]['key'];a('11b',k[0][0]+.03,'pick',(-.6,-5.,0),4);a('11b',k[3][0]+.05,'away',(-.4,-5.,.2),0)
    for i,b in enumerate(by['12a']['p']['big']):a('12a',b['z'][1][0],'photo',(-6.05,.35,1.2),0,n=b['n'])
    for i,l in enumerate(by['10r']['sp'][1:]):a('10r',l['lv'][0][0]+.05,'bulb',(*l['a'][:2],.1),0)
    for i,l in enumerate(by['11i']['sp']):a('11i',l['lv'][0][0]+.12,'bulb',(*l['a'][:2],.1),2)
    a('10t',by['10t']['t0'],'cup',(-2.245,-1.63,.8),0);a('10v',by['10v']['t0'],'nocup',(-2.245,-1.63,.8),0)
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
