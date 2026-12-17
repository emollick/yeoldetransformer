# st_L.py : the cutting carriages. One on each bank of screws. 13 (12) feelers stand on the screw heads of one column; rods, levers and bell cranks carry their heights to as many cutters.
# In front of the first bank 24 stacks of 12 blank tablets hang on sliding bars that push them through the cutters; in front of the other two banks the blank gauge plates stand in long trays.
from W_lib import *
import random
C_=G.CR;GA=G.GA;TR,RI=G.TREAD,G.RISE;SL=RI/TR;XL,XR=G.XL,G.XR;R_=G.RAM
RY_,RZ_=C_['ro'];TY,TZ=C_['toe'][0]-RY_,C_['toe'][1]-RZ_;SD=C_['side'];ST_=C_['st']
def ribbon(P,w,w2=None):
    """outline of a strip of width w (w2 at its far end) along a polyline, with round ends"""
    P=[tuple(p) for p in P];n=len(P);w2=w if w2 is None else w2;L=[];Q=[]
    for i,(y,z) in enumerate(P):
        a=P[max(0,i-1)];c=P[min(n-1,i+1)];d=hypot(c[0]-a[0],c[1]-a[1]);nx,nz=-(c[1]-a[1])/d,(c[0]-a[0])/d;h=(w+(w2-w)*i/(n-1))/2;L.append((y+nx*h,z+nz*h));Q.append((y-nx*h,z-nz*h))
    d0=atan2(P[0][1]-P[1][1],P[0][0]-P[1][0])/RAD;d1=atan2(P[-1][1]-P[-2][1],P[-1][0]-P[-2][0])/RAD
    return clean(Q+arc(P[-1],w2/2,d1-90,d1+90,5)[1:-1]+L[::-1]+arc(P[0],w/2,d0-90,d0+90,5)[1:-1])
def smooth(P,n=5):
    o=[];m=len(P)
    for i in range(m-1):
        a,b_,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(m-1,i+2)]
        for k in range(n):
            t=k/n;o.append(tuple(.5*((2*b_[j])+(-a[j]+c[j])*t+(2*a[j]-5*b_[j]+4*c[j]-d[j])*t*t+(-a[j]+3*b_[j]-3*c[j]+d[j])*t**3) for j in(0,1)))
    return o+[P[-1]]
def mill(b,d,L,n=4,tw=1.5):
    """end mill, cutting end at z=0, axis +z"""
    r=d/2;m=7;sec=[]
    for k in range(n):
        c=2*pi*k/n
        for f,q in((0,1.),(.10,.965),(.30,.86),(.52,.70),(.70,.66),(.86,.78),(.97,.965)):sec.append((r*q*cos(c-f*2*pi/n),r*q*sin(c-f*2*pi/n)))
    N=len(sec);v=[];f=[]
    for i in range(m+1):
        a=tw*i/m;z=L*i/m;v+=[(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z) for x,y in sec]
    for i in range(m):
        for k in range(N):q=(k+1)%N;f.append((i*N+k,i*N+q,(i+1)*N+q,(i+1)*N+k))
    f+=[list(range(N))[::-1],[m*N+k for k in range(N)]];return b.raw(v,f,'steel',38)
def build(b):
    S=lambda:Asm(b);nv=(-sin(GA),cos(GA));sv=(cos(GA),sin(GA))
    wheel=S();wheel.turn((-.006,0,0),'+x',[(.005,0),(.0195,0),(.0195,.003),(.016,.004),(.016,.012),(.005,.012)],'steel',22);wheel.turn((-.0075,0,0),'+x',[(0,0),(.008,0),(.008,.0155),(0,.0155)],'brass',14);whl=wheel.mesh()
    for C in C_['cars']:
        id_=C['id'];B=G.BANK[C['bank']];rows=B['rows'];g0=B['g0'];A=id_=='A';zb=C['zb'];fr=C['front'];y0,z0=gy(g0),gz(g0)
        # ---------------------------------------------------------------- feelers: axle, arched arm with a little wheel that stands on the screw head, arm for the rod, short tail for the lifting bar
        for g in C['gangs']:
            for k in range(g['n']):
                r=g['r0']+k;x=g['x0']+g['dx']*k;o=.012*(1 if r%2 else -1);xa=G.SX+o;a=S();sd=SD-.0045
                a.cyl((-sd,0,0),'+x',.0062,2*sd,'steel',10,.0006)
                P=smooth([(0,0),(.028,.037),(.066,.046),(.106,.040),(.146,.014),(TY,TZ)],4);a.sp(ribbon(P,.0135,.0095),xa-.0026,xa+.0026,'brass',(),.0007);a.ring((xa-.006,0,0),'+x',.0122,.0062,.012,'brass',16,.001)
                w0,w1=sorted((xa,G.SX-(1 if o>0 else -1)*.0048));a.cyl((w0-.0005,TY,TZ),'+x',.0026,w1-w0+.001,'steel',8,.0003)
                a.turn((G.SX-.0040,TY,TZ),'+x',[(0,0),(.0068,0),(.008,.0014),(.008,.0066),(.0068,.008),(0,.008)],'steel',18)
                bx,bz=nv[0]*g['b'],nv[1]*g['b'];a.sp(capsule((0,0),(bx,bz),.0125,5,.0085),x-.0019,x+.0019,'blued',(),.0005);a.ring((x-.0045,0,0),'+x',.0112,.0062,.009,'blued',16,.001);a.cyl((x-.0046,bx,bz),'+x',.0042,.0092,'brass',10,.0006)
                t=(-sv[0]*.045,-sv[1]*.045);a.sp(capsule((0,0),t,.0110,4,.0075),.1030,.1060,'blued',(),.0005);a.ring((.1010,0,0),'+x',.0105,.0062,.007,'blued',14,.001);a.cyl((.1010,*t),'+x',.0040,.0070,'bronze',10,.0005)
                a.node(f'L.{id_}.ro.{r}')
        # lifting bar: one tooth a row. As it slides up the slope the teeth leave the tails one after the other, the front row first
        a=S();p_=hypot(TR,RI);w=.030
        def at(s,n):return (RY_+sv[0]*s+nv[0]*n,RZ_+sv[1]*s+nv[1]*n)
        Q=[at(-.085,w+.010),at(-.085,w)]
        for r in range(rows):
            c=p_*r-.045;e0=c-.004-.0055*r;e1=c+.007;q=-.0235+.004;Q+=[at(e0-.006,w),at(e0,q+.004),at(e0+.004,q),at(e1,q),at(e1+.003,q+.004),at(e1+.006,w)]
        Q+=[at(p_*(rows-1)+.05,w),at(p_*(rows-1)+.05,w+.010)];a.sp(Q[::-1],.1022,.1048,'steel',(),.0004);a.cyl((.1005,*at(-.075,w+.005)),'+x',.005,.006,'brass',12);a.node(f'L.{id_}.lb')
        # ---------------------------------------------------------------- standing levers, bell cranks, cutters with their gears
        for q,g in enumerate(C['gangs']):
            fine=g['dx']<.02;hw=.0040 if fine else .0050;be=C_['be'];a=S();e=g['e'];ex,ez=-sin(be)*e,cos(be)*e
            a.ring((-hw,0,0),'+x',.0095,.0045,2*hw,'brass',14,.0008);a.sp(capsule((0,0),(ex,ez),.0105,5,.0080),-.0017,.0017,'blued',(),.0005);a.cyl((-hw,ex,ez),'+x',.0040,2*hw,'brass',10,.0005);me=a.mesh()
            for k in range(g['n']):b.node(f'L.{id_}.id.{g["r0"]+k}',me)
            rs=.0036 if fine else .0075 if q==0 else .0068;rc=rs+.0020 if fine else rs+.0040;pw=.0008 if fine else .0012;px=rc+.0012+pw
            a=S();L1=g['L1'];s_=C_['s']*g['sg'];a.ring((-hw,0,0),'+x',.0105,.0052,2*hw,'brass',16,.0008);a.sp(capsule((0,0),(0,L1),.0115,5,.0080),-.0017,.0017,'blued',(),.0005);a.cyl((-hw,0,L1),'+x',.0040,2*hw,'brass',10,.0005)
            d=1 if s_>0 else -1;ya=d*.006;yb_=s_-d*(rc+.004);yc=s_+d*.004
            a.box(-.0022,.0022,*sorted((ya,yb_)),-.0042,.0042,'blued',.0006);a.box(-px-pw,px+pw,*sorted((yb_-d*.0035,yb_)),-.0042,.0042,'blued',.0006)
            for sx in(-1,1):
                x0,x1=sorted((sx*px-pw,sx*px+pw));a.box(x0,x1,*sorted((yb_,yc)),-.0036,.0036,'blued',.0004);a.cyl((sx*(px-pw),s_,0),'-x' if sx>0 else '+x',.0024,px-pw-rs-.0006,'brass',8,.0003)
            me=a.mesh()
            for k in range(g['n']):b.node(f'L.{id_}.bc.{g["r0"]+k}',me)
            a=S();a.cyl((-SD-.004,0,0),'+x',.0050,2*SD+.008,'steel',12,.0008)
            for sx in(-1,1):a.box(sx*SD-.0075,sx*SD+.0075,-.0085,.0085,-.0095,.0095,'brass',.0012);a.nut((sx*(SD+.0075),0,0),'+x' if sx>0 else '-x',.0070,.005,'steel')
            a.node(f'L.{id_}.pv.{q}')
            ml=.030 if fine else .036;ln=g['ln'];a=S();a.add(mill(b,g['d'],ml));a.turn((0,0,ml),'+z',[(g['d']/2*.80,0),(g['d']/2*.80,.002),(rs,.004),(rs,ln-ml-.0075),(rc,ln-ml-.0070),(rc,ln-ml-.0040),(rs,ln-ml-.0034),(rs,ln-ml+.0034),(rc,ln-ml+.0040),(rc,ln-ml+.0070),(rs*.8,ln-ml+.0085),(0,ln-ml+.0085)],'steel',18)
            for k in(0,1):
                t=pi*k;M=RZ(t);a.add(prism(b,rect(-rs*.28,rs*.28,-rs*.02,rs*.05),ml+.008,ln-.010,'dark'),M@T(0,rs,0))
            me=a.mesh()
            a=S();a.add(b.gear(g['m'],g['T'],.011,'brass',rs+.0003));a.ring((0,0,.0055),'+z',max(rs+.0016,g['m']*g['T']/2-g['m']*2.4),rs+.0003,.0028,'bronze',16,.0004);gm=a.mesh()
            for k in range(g['n']):b.node(f'L.{id_}.q.{g["r0"]+k}',me);b.node(f'L.{id_}.g.{g["r0"]+k}',gm)
            a=S();a.add(b.gear(g['m'],g['Ti'],.011,'bronze',.004));a.cyl((0,0,-.014),'+z',.0045,.050,'steel',10);a.add(b.bevel(.002,12,12,.008,'brass',.003),T(0,0,.036)@RX(pi));a.node(f'L.{id_}.gi.{q}')
        # drive: rope sheave, shaft, bevels. axis y, origin at the sheave
        a=S();ys=C_['rope'][0];yl=min(g['yq'] for g in C['gangs'])-ys-.016;a.turn((0,-.006,0),'+y',[(.006,0),(.0235,0),(.0250,.0012),(.0205,.006),(.0250,.0108),(.0235,.012),(.006,.012)],'brass',28)
        for k in range(4):t=k*pi/2+.4;a.cyl((.0132*cos(t),-.0062,.0132*sin(t)),'-y',.0034,.0005,'dark',10,0)
        a.cyl((0,yl,0),'+y',.0045,.030-yl,'steel',10)
        for g in C['gangs']:a.add(b.bevel(.002,12,12,.008,'brass',.004),T(0,g['yq']-ys+.012,0)@RX(pi/2)@RZ(pi/12))
        a.node(f'L.{id_}.dr')
        gr=S();gr.turn((0,-.005,0),'+y',[(0,0),(.0095,0),(.0105,.001),(.0078,.005),(.0105,.009),(.0095,.010),(0,.010)],'brass',18);gm=gr.mesh();b.node(f'L.{id_}.gr.0',gm);b.node(f'L.{id_}.gr.1',gm)
        # ---------------------------------------------------------------- body
        a=S();er=(rows-1)*TR+.075;zr=(rows-1)*RI;lo=lambda y:SL*y+C_['lo'];hi=lambda y:SL*y+C_['hi'];zf=.040 if A else -.126;zt=.212 if A else .176;yk=-.395 if A else -.315
        P=[(fr,zf),(yk,zf)]+([(yk+.02,.052)] if A else [(yk+.012,-.06),(yk+.030,.040)])+[(-.20,.048),(-.119,.048),(-.112,.020),(-.079,.020),(-.071,.048),(-.056,.11),(-.051,lo(-.051)),(er-.034,lo(er-.034)),(er-.025,lo(er-.034)-.02),(er-.019,zr+.052),(er+.019,zr+.052),(er+.025,zr+.12),(er+.025,hi(er-.01)-.02),(er+.010,hi(er-.01)),(er-.01,hi(er-.01)),(-.16,hi(-.16)),(-.215,zt+.004),(-.26,zt),(fr+.035,zt),(fr,zt-.035)]
        ho=[]
        for r in range(rows-1):
            y=TR*r+RY_+TR/2+.004;ho.append(circ(.0285,18,(y,SL*y+.2735)))
        for g in C['gangs']:ho.append(rrect(g['yp']-.0062,g['yp']+.0062,C['zp']-.011,C['zp']+.011+C_['lift'],.006,3))
        for g in C['gangs']:ho.append(rrect(g['yq']-.034,g['yq']+.034,zb+.0215,zb+.0385,.004,2))                       # window for the driving gear
        if A:ho.append(fil([(-.36,.068),(-.225,.066),(-.225,.185),(-.30,.190),(-.36,.190)],.014,4))
        else:ho.append(fil([(-.385,-.100),(-.335,-.100),(-.335,-.012),(-.385,-.012)],.012,4))
        for sx in(-1,1):
            x0,x1=sorted((sx*(SD-ST_/2),sx*(SD+ST_/2)));a.sp(P,x0,x1,'green',ho,.0012);a.line(P,'s',sx*(SD+ST_/2),sx,d=.0065,w=.0016,holes=ho)
            for r in range(rows):yy,zz=TR*r+RY_,RI*r+RZ_;a.ring((sx*(SD+ST_/2) if sx>0 else -(SD+ST_/2),yy,zz),'+x' if sx>0 else '-x',.0125,.0062,.0035,'brass',16,.0008);a.turn((sx*(SD+ST_/2),yy,zz),'+x' if sx>0 else '-x',[(.0062,0),(.0062,.002),(0,.002)],'steel',10)
            for g in C['gangs']:a.nut((sx*(SD+ST_/2),g['idy'],C_['idz']),'+x' if sx>0 else '-x',.0075,.005,'brass')
        sd=SD-ST_/2
        for g in C['gangs']:a.cyl((-sd,g['idy'],C_['idz']),'+x',.0045,2*sd,'steel',12,0)
        for r in range(1,rows,3):yy=TR*r+RY_+.0525;a.cyl((-sd,yy,SL*yy+.316),'+x',.0050,2*sd,'brass',12,0)
        a.box(-sd,sd,er-.008,er+.016,zr+.13,hi(er-.01)-.018,'green',.002);F=rect(-sd,sd,zr+.13,hi(er-.01)-.018)
        # heads: blocks that guide the cutters
        for q,g in enumerate(C['gangs']):
            hh=.021 if g['dx']<.02 else .026;yq=g['yq'];a.box(-sd,sd,yq-hh,yq+hh,zb,zb+.022,'green',.002);F=rect(-sd,sd,zb,zb+.022);a.line(F,'f',yq-hh,-1,d=.005,w=.0014)
            rs=.0036 if g['dx']<.02 else .0075 if q==0 else .0068
            for k in range(g['n']):a.ring((g['x0']+g['dx']*k,yq,zb-.004),'+z',min(rs+.0042,g['dx']/2-.0006),rs+.0003,.005,'bronze',16,.0006)
            if not A:
                a.box(-sd,sd,yq-.013,yq+.013,-.125,-.115,'green',.0015)
                for k in range(g['n']):a.ring((g['x0']+g['dx']*k,yq,-.1285),'+z',min(rs+.0028,g['dx']/2-.0006),rs+.0003,.004,'bronze',12,.0005)
        # cross bar with the name plate, wheels' axles
        a.box(-sd,sd,fr+.002,fr+.012,zt-.052,zt-.010,'green',.002);a.add(plateM(b,.165,.030,dict(A='TABLETS',B='FIRST WALL',C='SECOND WALL')[id_],.019,'enamel','black',.003),front(0,fr+.002,zt-.031))
        for y_,z_ in((C_['rail'],.026),(er,zr+.0525+.0)):
            for sx in(-1,1):a.cyl((sx*(SD-ST_/2),y_,z_),'-x' if sx>0 else '+x',.0050,.022,'steel',10,.0005)
        # bracket of the drive on the right side
        xd=C_['dx'];zd=zb+C_['dz'];sdo=SD+ST_/2
        for y_ in(ys+.022,(C['gangs'][0]['yq']+ys)/2,min(g['yq'] for g in C['gangs'])-.016):
            if y_<fr+.004:y_=fr+.006
            a.box(sdo-.001,xd+.010,y_-.005,y_+.005,zd-.010,zd+.010,'green',.0015);a.ring((xd,y_-.006,zd),'+y',.0088,.0046,.012,'bronze',14,.0008);a.oil((xd,y_,zd+.009),'+z',.0045)
        zro=C_['rope'][1];a.box(sdo-.001,xd+.036,ys+.0075,ys+.0115,zro-.004,zd+.004,'green',.0012)
        for k in(-1,1):a.cyl((xd+k*.0285,ys+.0095,zro+.0098),'-y',.0032,.016,'steel',8,.0004)
        for g in C['gangs']:a.box(sdo-.001,xd+.012,g['yq']-.012,g['yq']+.012,zb+.0105,zb+.0155,'green',.001);a.ring((xd,g['yq'],zb+.0150),'+z',.0085,.0046,.004,'bronze',12,.0006)
        a.node(f'L.{id_}.car')
        for k in range(4):b.node(f'L.{id_}.w.{k}',whl)
        # ---------------------------------------------------------------- rails, rope sheaves at the ends
        xa,xb=C_['park']-.16,XR+.02;a=S();yr=y0+C_['rail'];a.box(xa,xb,yr-.006,yr+.006,z0-.012,z0+C_['rr'],'steel',.0012)
        if not A:
            for i in range(13):x=XL+.1+(XR-XL-.2)*i/12;a.box(x-.012,x+.012,yr-.005,yr+.022,z0-.013,z0-.004,'green',.001)
        else:a.box(XL,xb,yr-.010,yr+.010,z0-.022,z0-.010,'brass',.001)
        ye,ze=y0+er,z0+zr+.0365;a.box(xa,xb,ye-.006,ye+.006,ze-.022,ze,'steel',.0012)
        for i in range(10):
            x=XL+.12+(XR-XL-.24)*i/9;zfl=gz(g0+rows-1)-.090 if id_!='C' else ze-.10;a.turn((x,ye,zfl),'+z',[(.018,0),(.018,.005),(.008,.011),(.006,.02),(.006,ze-zfl-.030),(.010,ze-zfl-.022),(0,ze-zfl-.022)],'green',12)
        # brackets that carry the rails beyond the left side frame
        xf=XL-.036
        for y_,z_ in((yr,z0-.012),(ye,ze-.022)):
            Q=[(xa,z_),(xf,z_),(xf,z_-.17)]+[(xf-.02-.30*(1-(1-t)**2)**.5*1.0,z_-.17+.155*t**1.6) for t in(.0,.2,.4,.6,.8,1.)]+[(xa,z_-.015)];a.fp(clean(Q),y_-.008,y_+.008,'green',(),.0015);a.line(clean(Q),'f',y_-.008,-1,d=.007,w=.0016)
            a.box(xf-.006,xf+.001,y_-.022,y_+.022,z_-.18,z_,'green',.0015)
        a.box(xa-.006,xa+.004,yr-.010,yr+.010,z0-.014,z0+.034,'brass',.0015);a.box(xb-.004,xb+.006,yr-.010,yr+.010,z0-.014,z0+.034,'brass',.0015)
        yp_,zp_=y0+ys,z0+zro-.030;x0_,x1_=xa+.03,XR+.052
        for x in(x0_,x1_):
            a.box(x-.012,x+.012,yp_+.010,yp_+.016,zp_-.045,zp_+.016,'green',.0015);a.cyl((x,yp_+.012,zp_),'-y',.0052,.024,'steel',10)
        a.box(XR+.030,x1_+.012,yp_+.010,yp_+.016,zp_-.065,zp_-.040,'green',.0015);a.box(xf-.02 if A else xf-.02,xf+.004,yp_+.010,yp_+.016,zp_-.075,zp_-.045,'green',.0015);a.box(x0_-.012,xf,yp_+.010,yp_+.016,zp_-.062,zp_-.043,'green',.0015);a.put(f'L.rail.{id_}')
        s=S();s.turn((0,-.006,0),'+y',[(.0055,0),(.030,0),(.032,.0012),(.0275,.006),(.032,.0108),(.030,.012),(.0055,.012)],'brass',32)
        for k in range(5):t=k*2*pi/5;s.cyl((.0165*cos(t),-.0062,.0165*sin(t)),'-y',.0048,.0005,'dark',10,0)
        sm=s.mesh();b.node(f'L.{id_}.s.0',sm);b.node(f'L.{id_}.s.1',sm)
    # ================================================================ sliding bars with their stacks of tablets. origin: middle of the first tablet
    pt=R_['pt'];h=R_['hole'];yb=11*pt+.0090;a=S()
    a.cyl((0,-.026,h),'+y',.0112,yb+.027,'steel',18,.001)
    a.turn((0,-.0062,h),'-y',[(.0112,0),(.0185,0),(.0195,.001),(.0195,.013),(.0180,.0150),(.0125,.0165),(.0115,.0205),(0,.0215)],'brass',24)
    for k in range(16):t=2*pi*k/16;a.box(.0192*cos(t)-.0009,.0192*cos(t)+.0009,-.0185,-.0080,h+.0192*sin(t)-.0009,h+.0192*sin(t)+.0009,'brass',0)
    for k in range(11):a.ring((0,pt*k+.0062,h),'+y',.0165,.0112,.0081,'bronze',14,.0006)
    Q=[(.050*cos(t*RAD),.050*sin(t*RAD)) for t in range(180,361,20)]+[(.030,.052)]+[(.018*cos(t*RAD),h+.0005+.018*sin(t*RAD)) for t in(30,60,90,120,150)]+[(-.030,.052)];a.fp(clean(Q),yb,yb+.011,'green',(),.002);a.line(clean(Q),'f',yb+.011,1,d=.007,w=.0016)
    a.turn((0,yb+.011,0),'+y',[(.034,0),(.034,.004),(.026,.009),(R_['r'],.014)],'brass',26);a.cyl((0,yb+.011,0),'+y',R_['r'],R_['len'],'steel',24,.001)
    r=R_['r'];V=[];F=[]                                                                          # two grooves, on opposite sides of the bar. At the end of a stroke each one winds half way round into the other, so every stroke turns the bar over
    for base in(0,pi):
        ys_=[(.02+i*.02,base) for i in range(20)]+[(.42+.06*i/14,base+pi*i/14) for i in range(15)]+[(.50,base+pi)];n0=len(V)
        for i,(y,t) in enumerate(ys_):
            for d in(-.16,.16):V.append(((r+.00025)*cos(t-pi/2+d),yb+.011+y,(r+.00025)*sin(t-pi/2+d)))
        for i in range(len(ys_)-1):F.append((n0+2*i,n0+2*i+1,n0+2*i+3,n0+2*i+2))
    a.add(b.raw(V,F,'black',60));ram=a.mesh()
    for v in range(24):b.node(f'L.ram.{v}',ram)
    a=S();yf=gy(0)-.1025
    for v in range(24):x=colX(v);z=G.RACK['z'];a.turn((x,yf+.001,z),'-y',[(r+.0004,0),(.036,0),(.036,.004),(.030,.007),(.0255,.016),(.0235,.018),(r+.0004,.018)],'bronze',22);[a.bolt((x+.0305*cos(t),yf-.003,z+.0305*sin(t)),'-y',.0032) for t in(pi/4,3*pi/4,5*pi/4,7*pi/4)]
    a.put('L.bush')
    # tray for the chips, on brackets under the stacks
    yt0,yt1,zt=-10.06,-9.425,.535;a=S();Q=[(yt0,zt+.060),(yt0+.006,zt+.062),(yt0+.030,zt+.006),(yt1-.030,zt+.006),(yt1-.006,zt+.062),(yt1,zt+.060),(yt1-.026,zt),(yt0+.026,zt)];a.sp(Q,XL,XR,'W.ochre',(),.001)
    for x in(XL-.004,XR):a.sp([(yt0,zt+.062),(yt0+.026,zt-.002),(yt1-.026,zt-.002),(yt1,zt+.062)],x,x+.004,'W.ochre',(),.001)
    for i in range(7):
        x=XL+.25+(XR-XL-.5)*i/6;a.sp(clean([(yt1+.03,zt-.004),(yt1+.03,zt-.30)]+[(yt1+.02-.50*(1-cos(t*pi/2)),zt-.28+.262*sin(t*pi/2)) for t in(0,.2,.4,.6,.8,1.)]+[(yt0+.04,zt-.004)]),x-.007,x+.007,'green',(),.002)
    a.put('L.tray')
    # heap of chips (rises in the tray while the carriages work)
    random.seed(5);nx,ny=150,9;V=[];F=[]
    for i in range(nx+1):
        for j in range(ny+1):
            u=i/nx;v_=j/ny;x=XL+.004+(XR-XL-.008)*u;y=yt0+.022+(yt1-yt0-.044)*v_;V.append((x+random.uniform(-.008,.008)*(0<i<nx),y+random.uniform(-.012,.012)*(0<j<ny),.034*sin(pi*v_)**.8*(1+.35*sin(i*.9)*sin(i*.37+1))+random.uniform(-.006,.006)))
    for i in range(nx):
        for j in range(ny):p=i*(ny+1)+j;q=p+ny+1;F+=[(p,q,q+1),(p,q+1,p+1)]
    b.node('L.heap',b.raw(V,F,'W.chip',8))
    # chips: little curls
    for q,(n,r0,r1,w,tr) in enumerate(((11,.0042,.0026,.0030,.85),(9,.0060,.0046,.0022,.55),(8,.0030,.0022,.0040,.7))):
        V=[];F=[]
        for i in range(n+1):
            t=i/n*2*pi*tr;rr=r0+(r1-r0)*i/n;z=.0016*i/n*(q+1);V+=[(rr*cos(t),rr*sin(t),z-w/2),(rr*cos(t),rr*sin(t),z+w/2)]
        for i in range(n):F.append((2*i,2*i+2,2*i+3,2*i+1))
        me=b.raw(V,F,'W.chip',80)
        for k in range(60):b.node(f'L.ch.{q*60+k}',me)
    # ================================================================ trays with the gauge plates
    for q in(1,2):
        K=G.CAS[q];B=G.BANK[q];n=K['n'];z=C_['cars'][q]['tip']-K['th'];x0,x1=B['x'][0]-.125,B['x'][-1]+.125;a=S()
        a.box(x0,x1,-.026,.026,z-.016,z-.001,'W.wood',.002)
        for s in(-1,1):y_=s*.0165;a.box(x0,x1,min(y_,y_+s*.0095),max(y_,y_+s*.0095),z-.002,z+.034,'W.wood',.002)
        F=rect(x0,x1,z-.014,z+.033);a.line(F,'f',-.026,-1,d=.005,w=.0016,m='brass')
        for x in(x0,x1):
            s=-1 if x==x0 else 1;a.box(*sorted((x,x+s*.006)),-.028,.028,z-.018,z+.036,'brass',.0015);a.tube([(x+s*.005,-.016,z+.010),(x+s*.020,-.016,z+.010),(x+s*.026,-.010,z+.010),(x+s*.026,.010,z+.010),(x+s*.020,.016,z+.010),(x+s*.005,.016,z+.010)],.0040,'brass',8)
        for c in range(n):
            x=B['x'][c];nm=(str(c+1) if c<8 else 'DIALS') if q==1 else G.WORDS[c];a.add(plateM(b,.105 if q==2 or c==8 else .05,.024,nm,.0165,'enamel','black',.0022),front(x,-.0258,z+.0095))
            for s in(-1,1):a.box(x+s*.1065-.0012,x+s*.1065+.0012,-.017,.017,z-.001,z+.030,'brass',0)
        for i in range(5):
            for s in(-1,1):a.cyl((x0+.1+(x1-x0-.2)*i/4,s*.016-.004,z-.0215),'+y',.0085,.008,'brass',14)
        a.node(f'L.cas.{q}')
