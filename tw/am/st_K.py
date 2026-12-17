# st_K.py : the desk with the training cards, the hand crank, the control stand with its counter, and the steam engine that drives the training engine.
from W_lib import *
D=G.DESK;FL=G.FLAP;HC=G.HCR;ST=G.STAND;E=G.ENG
def build(b):
    S=lambda:Asm(b);X0=G.X0
    # ================================================================ desk. Its own frame: u along it, v up the slope, h out of it
    Dm=T(X0,D['y'],D['z'])@RX(D['tilt']);hw,hh=D['w']/2,D['h']/2;P=D['pitch'];U=P+hw+.06
    a=S();a.M=Dm;a.tp(rect(-U,U,-hh-.055,hh+.055),-.030,-.004,'W.wood',(),.005)
    a.tp(rect(-U+.012,U-.012,-hh-.043,hh+.043),-.0045,-.0030,'brass',[rect(-U+.018,U-.018,-hh-.037,hh+.037)],.0004)
    for s in(-1,1):a.box(-U,U,s*(hh+.030)-.009,s*(hh+.030)+.009,-.004,.016,'brass',.003)
    # reading frame in the middle: brass border with small feet, engraved plate below
    fo=rect(-hw-.030,hw+.030,-hh-.022,hh+.022);a.tp(fo,.006,.016,'brass',[rect(-hw+.010,hw-.010,-hh+.010,hh-.010)],.003)
    for x in(-hw-.015,hw+.015):
        for y in(-hh*.6,hh*.6):a.screw((x,y,.016),'+z',.006,'steel')
    for k in(-1,1):                                                              # low walls that hold the two piles
        for x in(k*P-hw-.012,k*P+hw+.012):a.box(x-.006,x+.006,-hh-.012,hh+.012,-.004,.052,'brass',.002)
    # hinge posts of the flap
    for u in(FL['u0']-.016,FL['u1']+.016):a.box(u-.010,u+.010,FL['v1']+.004,FL['v1']+.030,.012,.040,'brass',.002)
    a.M=Matrix();a.put()
    # trestles and a long stretcher
    a=S();c,s=cos(D['tilt']),sin(D['tilt'])
    for x in(-U+.22,-.78,.78,U-.22):
        x+=X0;yb,zb=D['y']+c*(hh+.03)+s*.03,D['z']+s*(hh+.03)-c*.03;yf,zf=D['y']-c*(hh+.03)+s*.03,D['z']-s*(hh+.03)-c*.03
        Q=fil([(yf-.005,zf+.004),(yb-.004,zb),(yb+.045,zb-.05),(yb+.10,.03),(yb+.16,.0),(yb+.02,0),(yb-.01,.10),(yf+.06,.10),(yf+.02,0),(yf-.12,0),(yf-.06,.03),(yf-.015,zf-.09)],.02,4)
        ho=[fil([(yf+.045,.13),(yb-.005,.13),(yb-.02,zb-.10),(yf+.03,zf-.055)],.02,4)];a.sp(Q,x-.018,x+.018,'green',ho,.004);a.line(Q,'s',x+(.018 if x>X0 else -.018),1 if x>X0 else -1,d=.010,w=.002,holes=ho)
    a.rod((X0-U+.1,D['y']+.03,.115),(X0+U-.1,D['y']+.03,.115),.011,'brass',12);a.put()
    # a card: stiff board with lacing holes. origin in the middle of its back
    h=[circ(.0055,10,(x,y)) for x in(-hw+.018,hw-.018) for y in(-hh+.03,-hh*.35,hh*.35,hh-.03)];a=S();a.tp(rrect(-hw,hw,-hh,hh,.012,3),0,D['t'],'W.paper',h,0);card=a.mesh()
    for k in range(6):b.node(f'K.card.{k}',card)
    # piles: one mesh of height 1 (scaled by moving it down through the desk is not possible, so a tall pile sinks into a well): edges of many cards
    a=S();n=26;V=[];F=[];import random;random.seed(4);z=0
    a.tp(rrect(-hw,hw,-hh,hh,.012,3),-.028,0,'W.paper',(),0)
    for i in range(14):z=-.002-i*.0019;d=.0007*random.uniform(-1,1);a.add(b.raw([(-hw-.0006+d,-hh-.0006,z),(hw+.0006+d,-hh-.0006,z),(hw+.0006+d,-hh-.0006,z+.0005),(-hw-.0006+d,-hh-.0006,z+.0005)],[(0,1,2,3)],'walnut'))
    pile=a.mesh();b.node('K.pl',pile);b.node('K.pr',pile)
    # flap over the next word. origin on its hinge
    a=S();w=FL['u1']-FL['u0'];h_=FL['v1']-FL['v0'];a.tp(rrect(-w/2,w/2,-h_-.004,.004,.010,3),0,.005,'brass',(),.0016);a.line(rrect(-w/2,w/2,-h_-.004,.004,.010,3),'t',.005,1,d=.012,w=.0022,m='black');a.add(txt(b,'NEXT WORD',.040,'black'),T(0,-h_/2,.0054));a.cyl((-w/2-.024,.010,.008),'+x',.0055,w+.048,'steel',12);a.turn((0,-h_+.016,.005),'+z',[(0,0),(.009,0),(.006,.006),(.009,.013),(.006,.018),(0,.019)],'brass',16);a.node('K.flap')
    # ================================================================ hand crank beside the first shaft
    x,y,z,r=HC['x'],HC['y'],HC['z'],HC['r'];a=S()
    Q=fil([(x-.16,0),(x+.16,0),(x+.155,.03),(x+.06,.07),(x+.038,z-.06),(x+.045,z+.02),(x+.02,z+.05),(x-.02,z+.05),(x-.045,z+.02),(x-.038,z-.06),(x-.06,.07),(x-.155,.03)],.02,4);ho=[fil([(x-.030,.12),(x+.030,.12),(x+.018,z-.10),(x-.018,z-.10)],.014,4)]
    a.fp(Q,y+.06,y+.09,'green',ho,.004);a.line(Q,'f',y+.06,-1,d=.010,w=.002,holes=ho);a.box(x-.16,x+.16,y+.0,y+.15,0,.028,'green',.005)
    a.turn((x,y+.06,z),'-y',[(.034,0),(.034,.006),(.026,.012),(.020,.016),(.020,.030),(.0125,.030)],'brass',22);a.cyl((x,y+.02,z),'+y',.012,-y-.02+G.Y0+.06,'steel',16)
    a.cyl((x,y+.40+.0,z),'+y',.017,.02,'brass',14);a.put()
    a=S();T_=20;m=.0055;a.add(b.bevel(m,T_,T_,.018,'brass',.011));a.turn((0,0,-.075),'+z',[(.0115,0),(.024,0),(.024,.018),(.0115,.018)],'brass',18);bev=a.mesh()
    b.node('K.hb0',bev);b.node('K.hb1',bev)
    a=S();a.ring((0,0,-.011),'+z',r+.012,r-.012,.022,'brass',48,.004)
    for k in range(5):
        t=2*pi*k/5+pi/2;a.bar((.02*cos(t),.02*sin(t),0),((r-.008)*cos(t),(r-.008)*sin(t),0),.018,.010,'brass',up=(0,0,1))
    a.turn((0,0,-.020),'+z',[(.0122,0),(.030,0),(.032,.003),(.032,.034),(.026,.040),(.0122,.040)],'brass',24);a.turn((0,0,.020),'+z',[(0,0),(.010,0),(.010,.008),(.005,.013),(0,.014)],'steel',12)
    a.turn((0,r,.011),'+z',[(0,0),(.013,0),(.013,.006),(.008,.010),(.008,.018),(.013,.026),(.0175,.048),(.018,.075),(.014,.095),(.007,.102),(0,.103)],'W.wood',18);a.node('K.crank')
    # ================================================================ control stand
    a=S();a.M=T(ST['x'],ST['y'],0)@RZ(ST['yaw']);z=ST['z'];a.turn((0,0,0),'+z',[(0,0),(.22,0),(.22,.02),(.205,.034),(.16,.05),(.10,.075),(.07,.11),(.058,.16),(.052,.22),(.046,z-.32),(.054,z-.28),(.075,z-.25),(.095,z-.235),(.095,z-.215),(0,z-.215)],'green',30)
    for zz,rr in((.028,.213),(.16,.0585),(z-.265,.066)):a.ring((0,0,zz),'+z',rr+.002,rr-.01,.006,'gilt',30)
    for k in range(4):t=(45+90*k)*RAD;a.bolt((.185*cos(t),.185*sin(t),.040),'+z',.009)
    W_,Dp,Hh=.30,.17,.215;tl=ST['tilt'];Q=[(-Dp,z-.215),(Dp,z-.215),(Dp,z+.10),(Dp-.05,z+.10),(-Dp,z+.10-(2*Dp-.05)*tan(tl)*.62)];a.sp(Q,-W_,W_,'W.wood',(),.006)
    p0,p1=Q[4],Q[3];dy,dz=p1[0]-p0[0],p1[1]-p0[1];L=hypot(dy,dz);al=atan2(dz,dy);M0=a.M;a.M=M0@T(0,p0[0],p0[1])@RX(al);ww=4*ST['dw']/2+.006;vc=L*.60
    a.tp(rect(-W_+.012,W_-.012,.012,L-.012),0,.004,'brass',[rect(-ww,ww,vc-.040,vc+.040)],.0012);a.tp(rect(-ww-.012,ww+.012,vc-.052,vc+.052),.004,.010,'brass',[rect(-ww,ww,vc-.040,vc+.040)],.002);a.add(plateM(b,.20,.044,'NUDGES',.030,'enamel','black',.003),T(0,vc-.088,.004))
    a.M=M0;G_=dict(vc=vc,al=al,p0=p0,ww=ww);json.dump(G_,open(H+'/H_cache/stand.json','w'))
    # quadrant of the lever on the right side
    x=W_+.012;Qd=[(.0,z-.02)]+[(.0-.15*cos(t*RAD),z-.02+.15*sin(t*RAD)) for t in range(25,160,9)];a.sp(clean(Qd),x-.004,x+.004,'brass',(),.0015);a.turn((x+.004,0,z-.02),'+x',[(.022,0),(.022,.006),(.014,.010),(.014,.022),(0,.022)],'steel',16)
    a.put()
    # number wheels. axis x, ten flat faces; the face with 0 looks along +z at rest
    for d in range(4):
        a=S();R=ST['dr'];w=ST['dw']-.004;Q=[(R/cos(pi/10)*sin((k+.5)*pi/5),R/cos(pi/10)*cos((k+.5)*pi/5)) for k in range(10)];a.sp(Q[::-1],-w/2,w/2,'black',(),.0012)
        for k in range(10):t=k*pi/5;a.add(txt(b,str(k),.062,'enamel'),RX(-t)@T(0,0,R+.0004) if False else Matrix.Rotation(t,4,'X')@T(0,0,R+.0004))
        a.node(f'K.n.{d}')
    a=S();a.bar((0,0,-.02),(0,0,.30),.018,.010,'steel',up=(1,0,0));a.turn((0,0,.29),'+z',[(0,0),(.012,0),(.016,.008),(.027,.026),(.030,.044),(.026,.062),(.014,.073),(0,.076)],'red',22);a.ring((.0055,0,0),'+x',.022,.008,.005,'brass',18);a.node('K.lev')
    # ================================================================ steam engine
    x,y,z=E['x'],E['y'],E['z'];a=S()
    # plinth in two parts, the flywheel runs between them
    for y0,y1 in((y-.20,y+.135),(y+.36,y+.62)):
        a.box(3.30,5.36,y0,y1,0,.05,'W.wood',.006);a.box(3.33,5.33,y0+.03,y1-.03,.05,.30,'W.wood',.006);a.box(3.31,5.35,y0+.01,y1-.01,.30,.335,'W.wood',.006)
        F=rect(3.33,5.33,.05,.30);a.line(F,'f',y0+.03,-1,d=.030,w=.004,m='brass')
    a.box(3.36,5.30,y-.15,y+.095,.335,.40,'green',.008);a.line(rect(3.36,5.30,.335,.40),'f',y-.15,-1,d=.012,w=.0022);a.box(4.55,5.17,y+.40,y+.58,.335,.37,'green',.006)
    for X in(3.42,3.95,4.5,5.24):a.bolt((X,y-.125,.40),'+z',.010)
    # cylinder with wooden lagging and brass bands
    c0,c1=E['cx0'],E['cx1'];r=.105
    for k in range(20):
        t=2*pi*k/20;w=2*r*tan(pi/20)*.96;a.add(b.raw([(c0+.03,-w/2,-.006),(c1-.03,-w/2,-.006),(c1-.03,w/2,-.006),(c0+.03,w/2,-.006),(c0+.03,-w/2*.94,.004),(c1-.03,-w/2*.94,.004),(c1-.03,w/2*.94,.004),(c0+.03,w/2*.94,.004)],[(4,5,6,7),(0,1,5,4),(2,3,7,6)],'walnut'),T(0,y,z)@RX(t)@T(0,0,r))
    for X in(c0+.085,(c0+c1)/2,c1-.085):a.ring((X-.009,y,z),'+x',r+.0075,r-.004,.018,'brass',40,.001)
    for s,X in((-1,c0),(1,c1)):
        a.turn((X,y,z),'+x' if s<0 else '-x',[(0,0),(.128,0),(.132,.004),(.132,.022),(.128,.026),(.112,.030),(.108,.034),(0,.034)],'green',40);a.turn((X,y,z),'-x' if s<0 else '+x',[(.118,0),(.118,.010),(.112,.014),(.05,.020),(.034,.028),(.034,.040),(.026,.046),(.0125 if s>0 else 0,.046)],'steel' if s<0 else 'brass',36)
        for k in range(8):t=(22.5+45*k)*RAD;a.bolt((X+s*.0,y+.100*cos(t),z+.100*sin(t)),'-x' if s<0 else '+x',.0075)
    for X in(c0+.06,c1-.06):a.box(X-.035,X+.035,y-.085,y+.085,.40,z-.085,'green',.006)
    # slide bars and their end stand
    for s in(-1,1):a.box(c1+.03,4.50,y-.020,y+.020,z+s*.050-.007,z+s*.050+.007,'steel',.002)
    a.box(4.485,4.515,y-.030,y+.030,.40,z+.072,'green',.005);a.box(c1+.02,c1+.05,y-.030,y+.030,z-.070,z-.040,'green',.003);a.box(c1+.02,c1+.05,y-.030,y+.030,z+.040,z+.070,'green',.003)
    # valve chest on top, valve rod guide
    a.box(c0+.06,c1-.05,y-.02,y+.13,z+.115,z+.200,'green',.006);a.box(c0+.075,c1-.065,y-.005,y+.115,z+.200,z+.215,'green',.004)
    for X in(c0+.09,(c0+c1)/2,c1-.08):
        for Y in(y+.012,y+.098):a.bolt((X,Y,z+.215),'+z',.006)
    vz=.40+E['vz'] if False else z+.158;ye=E['ye']
    a.turn((c1-.05,ye-.04,vz),'+x',[(.020,0),(.020,.006),(.014,.010),(.014,.024),(.0065,.024)],'brass',16)
    # main bearings
    for Y in(y+.085,y+.46):
        Q=fil([(x-.14,.37 if Y>y+.2 else .40),(x+.14,.37 if Y>y+.2 else .40),(x+.13,.43),(x+.065,.50),(x+.055,z+.02),(x-.055,z+.02),(x-.065,.50),(x-.13,.43)],.016,4);a.fp(Q,Y-.024,Y+.024,'green',(),.004);a.line(Q,'f',Y-.024,-1,d=.011,w=.002)
        a.ring((x,Y-.032,z),'+y',.042,.0235,.064,'bronze',28);a.box(x-.062,x+.062,Y-.026,Y+.026,z+.020,z+.044,'green',.004);a.oil((x,Y,z+.050),'+z',.012)
        for s in(-1,1):a.bolt((x+s*.050,Y,z+.044),'+z',.008)
    # steam pipe with stop valve, exhaust
    px=(c0+c1)/2-.05;py=y+.25;a.tube([(px,py,.0),(px,py,z+.18)]+[(px,py-.06*(1-cos(t)),z+.18+.06*sin(t)) for t in(.4,.8,1.2,1.57)]+[(px,py-.13,z+.24)],.022,'copper',16);a.ring((px,py,.0),'+z',.046,.02,.012,'brass',24)
    a.turn((px,py,z+.02),'+z',[(.0225,-.05),(.034,-.05),(.034,-.042),(.026,-.036),(.030,-.015),(.032,0),(.030,.015),(.026,.036),(.034,.042),(.034,.05),(.0225,.05)],'brass',24);a.turn((px,py,z+.02),'-y',[(.018,.02),(.018,.045),(.012,.050),(.012,.066),(.0055,.068),(.0055,.10),(0,.10)],'brass',16)
    a.tube([(c0+.12,y+.05,z-.10),(c0+.12,y+.05,.36)],.020,'copper',14)
    # line shaft from the bevel gears to the first shaft of the bed
    xb=x;yb=G.Y0;a.box(3.13,3.19,yb-.06,yb+.06,0,.03,'green',.005);a.fp(fil([(3.10,.03),(3.22,.03),(3.185,.12),(3.18,z+.03),(3.14,z+.03),(3.135,.12)],.012,3),yb-.020,yb+.020,'green',(),.003);a.ring((3.16-.036,yb,z),'+x',.030,.0135,.072,'bronze',22)
    a.put()
    # moving parts. crank shaft with crank disc, flywheel, pulley, bevel. origin on the axis, y=0 at the engine's middle plane; crank pin at +x
    a=S();a.cyl((0,.028,0),'+y',.0225,.62,'steel',24);Rf=E['R'];yf=E['yf']-y
    a.turn((0,.014,0),'+y',[(0,0),(.05,0),(.165,0),(.168,.003),(.168,.030),(.165,.033),(.05,.036),(0,.036)],'steel',44);a.ring((0,.0125,0),'+y',.150,.142,.002,'gilt',44,0);a.cyl((E['r'],-.022,0),'+y',.0145,.044,'steel',18);a.turn((E['r'],-.022,0),'-y',[(0,0),(.022,0),(.022,.005),(.016,.009),(0,.010)],'brass',18)
    # flywheel
    a.turn((0,yf-.036,0),'+y',[(Rf-.052,.004),(Rf-.048,0),(Rf-.004,0),(Rf,.004),(Rf,.068),(Rf-.004,.072),(Rf-.048,.072),(Rf-.052,.068),(Rf-.058,.052),(Rf-.058,.020),(Rf-.052,.004)],'green',80)
    for q in(.0,.072):a.ring((0,yf-.036+q-(.0012 if q==0 else 0),0),'+y',Rf-.016,Rf-.036,.0012,'gilt',80,0)
    a.turn((0,yf-.055,0),'+y',[(.023,0),(.062,0),(.066,.004),(.066,.030),(.074,.036),(.074,.074),(.066,.080),(.066,.106),(.062,.110),(.023,.110)],'green',32);a.ring((0,yf-.056,0),'+y',.058,.052,.002,'gilt',32,0)
    for k in range(6):
        t=2*pi*k/6+.3;c_,s_=cos(t),sin(t);V=[];n=10
        for i in range(n+1):
            f=i/n;rr=.070+(Rf-.056-.070)*f;w=.032-.010*sin(pi*min(1,f*1.15))-.004*f;V+=[(rr*c_-sg*w*s_,yf+yy,rr*s_+sg*w*c_) for sg,yy in((1,-.012),(1,.012),(-1,.012),(-1,-.012))]
        F=[(4*i+q,4*i+(q+1)%4,4*i+4+(q+1)%4,4*i+4+q) for i in range(n) for q in range(4)];a.add(b.raw(V,F,'green',50))
    # eccentric and the governor's pulley
    a.turn((E['ecc']*cos(2.0),E['ye']-y-.009,E['ecc']*sin(2.0)),'+y',[(0,0),(.056,0),(.058,.002),(.058,.016),(.056,.018),(0,.018)],'steel',32)
    a.turn((0,E['gy']-y-.10,0),'+y',[(.02,0),(.050,0),(.052,.002),(E['pr'],.009),(.052,.016),(.050,.018),(.02,.018)],'brass',28)
    a.node('K.shaft')
    b.node('K.bv0',bev);b.node('K.bv1',bev);a=S();xq=x-.065;a.cyl((0,0,0),'+x',.013,xq-3.0+.02,'steel',16);a.turn((.03,0,0),'+x',[(.0132,0),(.036,0),(.038,.003),(.038,.030),(.036,.033),(.0132,.033)],'brass',24)
    for k in range(4):t=2*pi*k/4+.5;a.bolt((.063,.027*cos(t),.027*sin(t)),'+x',.005)
    a.node('K.line')
    # piston rod with crosshead. origin: pin of the crosshead
    a=S();a.rod((-.02,0,0),(-.52,0,0),.0125,'steel',16);a.box(-.045,.045,-.019,.019,-.042,.042,'brass',.005);a.box(-.055,.055,-.023,.023,.030,.0425,'bronze',.002);a.box(-.055,.055,-.023,.023,-.0425,-.030,'bronze',.002);a.cyl((0,-.032,0),'+y',.013,.064,'steel',16);a.turn((0,-.032,0),'-y',[(0,0),(.018,0),(.018,.004),(.012,.007),(0,.008)],'brass',16);a.node('K.cross')
    # connecting rod. origin: crosshead pin, lies along +x
    a=S();L=E['l'];Q=[(.028*cos(t*RAD),.028*sin(t*RAD)) for t in range(40,321,20)]+[(L*.5,-.0155),(L-.045,-.014),(L-.040,-.034),(L+.034,-.034),(L+.034,.034),(L-.040,.034),(L-.045,.014),(L*.5,.0155)];a.fp(Q,-.030,-.018,'steel',[circ(.0135,16),circ(.015,18,(L,0))],.0025);a.fp([(L-.036,-.030),(L+.030,-.030),(L+.030,.030),(L-.036,.030)],-.0335,-.030,'brass',[circ(.018,18,(L,0))],.001)
    for s in(-1,1):a.bolt((L-.005,-.024,s*.034),'+z' if s>0 else '-z',.006)
    a.oil((L,-.024,.040),'+z',.009);a.node('K.rod')
    # eccentric strap and rod, valve rod. origin: centre of the eccentric, rod along -x
    a=S();Lv=x-E['vx'];a.ring((0,-.011,0),'+y',.072,.0588,.022,'brass',32);P0=(-.066,0,0);a.bar((-.066,0,0),(-G.more.get('Lecc',.80)+.0,0,0),.016,.009,'steel',up=(0,1,0));a.ring((-G.more.get('Lecc',.80),-.008,0),'+y',.016,.006,.016,'brass',18);a.oil((0,0,.072),'+z',.008);a.node('K.ecc')
    a=S();a.rod((0,0,0),(-.30,0,0),.006,'steel',12);a.cyl((0,-.014,0),'+y',.006,.028,'steel',12);a.box(-.030,.012,-.0115,.0115,-.010,.010,'brass',.002);a.node('K.valve')
    # ---------------------------------------------------------------- governor
    gx,gy_,gz_=E['gx'],E['gy'],E['gz'];a=S();a.box(gx-.07,gx+.07,gy_-.07,gy_+.07,.335,.36,'green',.005);a.turn((gx,gy_,.36),'+z',[(0,0),(.060,0),(.060,.01),(.035,.03),(.026,.06),(.022,.12),(.020,gz_-.36-.10),(.026,gz_-.36-.07),(.034,gz_-.36-.06),(.034,gz_-.36-.045),(0,gz_-.36-.045)],'green',22);a.ring((gx,gy_,.395),'+z',.034,.02,.006,'gilt',22)
    a.box(gx-.045,gx+.045,gy_-.030,gy_+.030,gz_-.046,gz_-.036,'brass',.002)
    for s in(-1,1):a.box(gx+s*.040-.005,gx+s*.040+.005,gy_-.022,gy_+.022,gz_-.04,gz_+.045,'brass',.0015)
    a.box(gx-.045,gx+.045,gy_-.022,gy_+.022,gz_+.040,gz_+.050,'brass',.0015);a.ring((gx,gy_,gz_+.048),'+z',.016,.0075,.012,'bronze',16);a.put()
    a=S();a.add(b.bevel(.003,14,14,.009,'brass',.005),RX(0));a.cyl((0,0,-.034),'+z',.006,.03,'steel',12);a.node('K.gb0');a=S();a.add(b.bevel(.003,14,14,.009,'brass',.005));a.cyl((0,0,-.115),'+z',.005,.10,'steel',12);a.turn((0,0,-.118),'+z',[(.005,0),(.050,0),(.052,.002),(E['pr'],.009),(.052,.016),(.050,.018),(.005,.018)],'brass',28);a.node('K.gb1')
    # spindle (turns), origin at the bevel's apex
    a=S();a.cyl((0,0,.0),'+z',.0070,.46,'steel',14);a.turn((0,0,.415),'+z',[(.0072,0),(.020,0),(.022,.004),(.022,.018),(.012,.024),(.008,.034),(.016,.046),(.018,.058),(.010,.068),(0,.070)],'brass',18);a.box(-.034,.034,-.005,.005,.420,.432,'brass',.0015);a.node('K.gs')
    a=S();La=.185;a.bar((0,0,0),(0,0,-La),.009,.005,'steel',up=(0,1,0));a.turn((0,0,-La),'+z',[(0,-.034)]+[(.034*sin(t*RAD),-.034*cos(t*RAD)) for t in range(18,180,18)]+[(0,.034)],'brass',22,60);a.node('K.ga0');b.node('K.ga1',a.mesh())
    a=S();Ls=.105;a.bar((0,0,0),(0,0,Ls),.007,.004,'steel',up=(0,1,0));a.node('K.gl0');b.node('K.gl1',a.mesh())
    a=S();a.turn((0,0,0),'+z',[(.0075,0),(.020,0),(.020,.006),(.013,.010),(.013,.026),(.020,.030),(.020,.036),(.0075,.036)],'brass',18);a.box(-.030,.030,-.0045,.0045,.028,.037,'brass',.0012);a.node('K.gc')
    # hand wheel of the stop valve. axis z
    a=S();a.ring((0,0,-.004),'+z',.046,.036,.009,'red',28,.002)
    for k in range(4):t=k*pi/4;a.bar((-.038*cos(t),-.038*sin(t),0),(.038*cos(t),.038*sin(t),0),.006,.005,'red',up=(0,0,1))
    a.turn((0,0,-.006),'+z',[(0,0),(.012,0),(.012,.012),(.006,.016),(0,.016)],'brass',14);a.node('K.sv')
