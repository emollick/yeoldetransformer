"""Camera and light of the landscape shots. Times are seconds of the film (from film.json and the spoken words)."""
import json,math,os
from mathutils import Quaternion,Matrix,Vector
X=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PX,PY,NB,NW,AV=14.,6.,96,40,30.;P0=(20.,0.)                                    # places of the machines (see field.py); from P0 the lamps go on
_F=json.load(open(X+'/film.json'));SHOTS={s['id']:(s['t0'],s['t1']) for s in _F['shots'] if s.get('field')}
_L={l['id']:l for l in json.load(open(X+'/data/tl.json'))['lines']};_n=lambda s:''.join(c for c in s.lower() if c.isalnum())
def w(k,x,n=1,end=0):
    for q in _L[k]['words']:
        if _n(q[0])==_n(x):
            n-=1
            if n==0:return q[2 if end else 1]
    raise KeyError((k,x))
def curve(K,t):
    "a smooth line through the points (monotone where they are)"
    if t<=K[0][0]:return K[0][1]
    if t>=K[-1][0]:return K[-1][1]
    n=len(K);d=[(K[i+1][1]-K[i][1])/(K[i+1][0]-K[i][0]) for i in range(n-1)];m=[d[0]]+[0. if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1,n-1)]+[d[-1]]
    if K[0][2:]:m[0]=0.
    if K[-1][2:]:m[-1]=K[-1][2]
    for i in range(n-1):
        if t<=K[i+1][0]:
            h=K[i+1][0]-K[i][0];u=(t-K[i][0])/h;return (1+2*u)*(1-u)**2*K[i][1]+u*(1-u)**2*h*m[i]+u*u*(3-2*u)*K[i+1][1]+u*u*(u-1)*h*m[i+1]
sm=lambda p,q,x:(lambda u:u*u*(3-2*u))(min(1.,max(0.,(x-p)/(q-p))))
ln=math.log
def look(yaw,pitch,roll=0.):
    y,p=math.radians(yaw),math.radians(pitch);f=Vector((math.cos(p)*math.cos(y),math.cos(p)*math.sin(y),math.sin(p)));r=Vector((math.sin(y),-math.cos(y),0));u=r.cross(f);q=Matrix((r,u,-f)).transposed().to_quaternion();return q@Quaternion((0,0,1),math.radians(roll))
a1,b1=SHOTS['F1'];T96=w('12a','ninety-six');TR=w('12a','before',end=1)+.2;TW=w('12a','with')+.95
HK=[(a1,ln(1.9),0),(T96+.9,ln(2.7)),(TR,ln(5.6)),(TW-1.2,ln(120e3)),(TW+.9,ln(292e3)),(b1,ln(318e3),0.)]
PITCH=[(ln(1.),2.5),(ln(3.),1.5),(ln(8.),-5.),(ln(40.),-13.),(ln(300.),-19.),(ln(1500.),-25.),(ln(6000.),-37.),(ln(25e3),-58.),(ln(80e3),-77.),(ln(200e3),-88.),(ln(290e3),-90.),(ln(1e6),-90.)]
def h1(t):return math.exp(curve(HK,t))
def cam_at(id,t):
    if id=='F1':
        h=h1(t);l=ln(h);s=sm(ln(3500.),ln(300e3),l);x=curve([(a1,-9.4,0),(T96+.9,-7.4),(TR+1.,-3.5),(TR+3.,-3.,0.)],t)*(1-s)-63e3*s;y=-8.4*(1-s)+23e3*s;yaw=curve([(a1,10.3,0),(T96+.9,8.6),(TR+1.5,4.),(TR+5.,0.,0.)],t);return Vector((x,y,h)),look(yaw,curve(PITCH,l)),24.
    if id=='F2':
        a,b=SHOTS['F2'];u=1-(b-t)/7.67;return Vector((52.+6*u,-205.+190*u,15.+17*u*u)),look(90.+3.5*(1-u),-7.5+1.5*u),26.
    a,b=SHOTS['F3'];u=(t-a)/(b-a);return Vector((66.+82*u,-6.6,2.35+.25*u)),look(33.-3*u,3.),26.
def moon(az,el):
    "direction of the moon: degrees from north towards west, and above the horizon"
    a_,e=math.radians(az),math.radians(el);return dict(mx=math.cos(a_)*math.cos(e),my=math.sin(a_)*math.cos(e),mz=math.sin(e))
BASE=dict(ron=0.,pf=-9.,pa=0.,dim=.0,wx=0.,wy=0.,wt=0.,wa=0.,fogd=4.2e-5,sea=1.,avg=1.,bw=-1.,ba=0.,edge=9.,warm=0.,bands=0.,town=.16,glow=1.,moon=.55,exposure=.95,**moon(118.,57.))
def world_at(id,t):
    v=dict(BASE)
    if id=='F1':
        h=h1(t);v['ron']=0. if t<TR+.1 else 3.6*h*sm(TR+.1,TR+2.,t)**1.5*(1+.8*sm(ln(2e3),ln(6e4),ln(h)));v['edge']=max(7.,.22*v['ron'])
        v['dim']=.42+.58*sm(TR-.2,TR+1.2,t);v['pf']=-3.+102.*min(1.,max(0.,(t-(T96-.15))/(TR+.55-T96)))**1.08;v['pa']=1.5*(1-sm(TR+.3,TR+.9,t))
        v['bw']=(t-(TW+.2))/1.55;v['ba']=1.1*sm(TW,TW+.6,t);hi=sm(ln(120.),ln(2.5e4),ln(h));v['exposure']=.95+.75*hi;v['avg']=1.+4.2*hi;v['moon']=1.5-1.05*sm(ln(12.),ln(2e3),ln(h));v['town']=.05;v['warm']=.12*sm(ln(30.),ln(4e3),ln(max(1.,v['ron'])))*(1-sm(ln(2e4),ln(1.5e5),ln(h)));v['bands']=.55*sm(ln(6e4),ln(1.6e5),ln(h))
    elif id=='F2':v.update(ron=1e6,edge=10.,wy=1/170.,wt=(t-SHOTS['F2'][0])/1.25,wa=.95,warm=.6,moon=.5,**moon(97.,8.2))
    else:v.update(ron=1e6,edge=10.,wx=1/120.,wt=(t-SHOTS['F3'][0])/.8,wa=.8,warm=.5,moon=1.2,**moon(75.,38.))
    return v
