# st_N.py : the rail of the curtain between the works and the machine, with its rings. The cloth itself is made by the page (curtain.js).
from W_lib import *
C_=G.CURT
def build(b):
    S=lambda:Asm(b);y,z,x0,x1=C_['y'],C_['z'],C_['x0'],C_['x1'];a=S()
    a.cyl((x0-.16,y,z),'+x',.021,x1-x0+.32,'brass',20,.002)
    for x,s in((x0-.17,1),(x1+.19,-1)):a.turn((x,y,z),'+x' if s>0 else '-x',[(0,0),(.075,0),(.075,.010),(.058,.016),(.040,.030),(.033,.055),(.021,.062)],'brass',28)
    for i in range(6):
        x=x0+.02+(x1-x0-.04)*i/5
        if 0<i<5:
            a.cyl((x,y,z+.030),'+z',.0085,7.40-z-.03,'brass',12);a.ring((x-.012,y,z),'+x',.036,.0205,.024,'brass',22,.003);a.turn((x,y,z+.034),'+z',[(.0085,0),(.016,.002),(.018,.012),(.012,.026),(.0085,.034)],'brass',16);a.turn((x,y,7.40),'-z',[(0,0),(.06,0),(.06,.006),(.045,.012),(.020,.030),(.0085,.045)],'brass',24)
    a.put('N.rail')
    # ring with its eye. origin: axis of the ring (along x)
    a=S();R=.0345;r=.0042;V=[];F=[];n,k=22,7
    for i in range(n):
        t=2*pi*i/n
        for j in range(k):u=2*pi*j/k;V.append((r*sin(u),(R+r*cos(u))*cos(t),(R+r*cos(u))*sin(t)))
    for i in range(n):
        for j in range(k):F.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k))
    a.add(b.raw(V,F,'brass',80));a.turn((0,0,-R-.004),'-z',[(.0035,0),(.0055,.003),(.0035,.008),(.0035,.016),(0,.018)],'brass',10);ring=a.mesh()
    for i in range(2*C_['n']+2):b.node(f'N.ring.{i}',ring)
