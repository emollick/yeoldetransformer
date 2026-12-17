# st_H.py : the bed of the training engine. 732 brass screws in three sloping banks, the drums that show their corrections, the gear trains on the side frames, the dials of the middle bank.
import os
from W_lib import *
XL,XR=G.XL,G.XR;TR,RI=G.TREAD,G.RISE
def build(b):
    S=lambda:Asm(b)
    # ---------------------------------------------------------------- screws: knurled slotted head on a threaded stem. origin: underside of the head
    a=S();n=30;K=[];HR=.044
    for i in range(n):
        c=2*pi*i/n;K+=[(HR*cos(c-.3*pi/n),HR*sin(c-.3*pi/n)),(HR*cos(c+.3*pi/n),HR*sin(c+.3*pi/n)),(.0412*cos(c+pi/n),.0412*sin(c+pi/n))]
    a.tp(K,0,.018,'brass',bev=.0016);a.turn((0,0,.018),'+z',[(.0388,0),(.0388,.0012),(.0365,.0034),(.026,.0078),(.013,.0100),(0,.0106)],'brass',28)
    # the slot: a dark channel across the dome
    w=.0042;q=[(.0372,.0214),(.0262,.0264),(.013,.0286)];V=[];F=[]
    for s in(-1,1):
        for x,z in q:V+=[(s*x,-w,z),(s*x,w,z)]
    F=[(1,0,2,3),(3,2,4,5),(5,4,10,11),(7,9,8,6),(9,11,10,8),(0,1,7,6)]
    V=[(x,y,z) for x,y,z in V];a.add(b.raw([(x,y,z) for x,y,z in V]+[(x,y,z-.004) for x,y,z in V],[(1,0,2,3),(3,2,4,5),(5,4,10,11),(11,10,8,9),(9,8,6,7)]+[(0,12,14,2),(2,14,16,4),(4,16,22,10),(10,22,20,8),(8,20,18,6),(13,1,3,15),(15,3,5,17),(17,5,11,23),(23,11,9,21),(21,9,7,19),(12,0,1,13),(6,18,19,7)],'black',30))
    a.turn((0,0,0),'-z',[(.0405,0),(.029,.003),(.017,.007),(.0132,.012),(0,.012)],'brass',22)
    # thread, one start, lead G.LEAD, long enough to stay in its bush at both ends of the travel
    L=.178;lead=G.LEAD;sg=10;st=7;nz=int(L/lead*st);v=[];f=[]
    for i in range(nz+1):
        z=-.010-L*i/nz
        for k in range(sg):
            ph=((-z/lead)+k/sg)%1;r=.0102+.0015*max(-1,min(1,(abs(ph-.5)*2-.5)*3.4));c=2*pi*k/sg;v.append((r*cos(c),r*sin(c),z))
    for i in range(nz):
        for k in range(sg):p=i*sg+k;q=i*sg+(k+1)%sg;f.append((p,p+sg,q+sg,q))
    f.append([nz*sg+k for k in range(sg)][::-1]);a.add(b.raw(v,f,'steel',70));cap=a.mesh()
    # the screws of the other two banks do not set a step of a tablet. Their heads say what they set: brass like a small pulley with a blue middle for a pulley, with a white middle for a dial or the rod of a word.
    # As high as the slotted head, because the same feelers stand on them
    def cap2(m_):
        a=S();a.tp(K,0,.018,'brass',bev=.0016)
        a.turn((0,0,.018),'+z',[(.0388,0),(.0388,.0030),(.0378,.0042),(.0345,.0042),(.0332,.0030),(.0328,.0008),(.0190,.0008),(.0190,.0030),(.0168,.0040)],'brass',36)
        for q in range(5):a.cyl((.0259*cos(2*pi*q/5+.3),.0259*sin(2*pi*q/5+.3),.0188),'+z',.0056,.0003,'black',14,0)
        a.turn((0,0,.0215),'+z',[(.0176,0),(.0176,.0022),(.0162,.0045),(.0122,.0060),(.0062,.0069),(0,.0071)],m_,28)
        a.turn((0,0,0),'-z',[(.0405,0),(.029,.003),(.017,.007),(.0132,.012),(0,.012)],'brass',22);a.add(b.raw(v,f,'steel',70));return a.mesh()
    capP,capS=cap2('W.blue'),cap2('enamel')
    # ---------------------------------------------------------------- drum: dark in front at rest, red turns up into view for "raise this number", ivory for "lower it". axis x, origin in the middle
    a=S();R,L=G.BR,G.BL;sg=30;v=[];A0=20*RAD                                     # the dark strip looks at the visitor, 20 degrees upwards
    def sector(a0,a1,m):
        n=max(2,int(round((a1-a0)/RAD/12)));V=[];F=[]
        for i in range(n+1):
            t=a0+(a1-a0)*i/n;V+=[(-L/2+.004,-R*cos(t),R*sin(t)),(L/2-.004,-R*cos(t),R*sin(t))]
        for i in range(n):F.append((2*i,2*i+2,2*i+3,2*i+1))
        a.add(b.raw(V,F,m,60))
    sector(A0-66*RAD,A0+66*RAD,'dark');sector(A0-180*RAD,A0-66*RAD,'red');sector(A0+66*RAD,A0+180*RAD,'enamel')
    sector(A0-4*RAD,A0+4*RAD,'dark')
    for s in(-1,1):a.ring((s*(L/2-.004) if s<0 else L/2-.004,0,0),'+x' if s>0 else '-x',R+.0022,.003,.004,'brass',22,.0008);a.turn((s*(L/2),0,0),'+x' if s>0 else '-x',[(R*.9,0),(.005,.001),(.005,.012),(0,.012)],'steel',12)
    drum=a.mesh()
    # ---------------------------------------------------------------- static fittings of one cell: bush of the stem, bracket of the drum
    a=S();a.turn((0,0,0),'+z',[(.0120,.001),(.0120,.0090),(.0138,.0100),(.0172,.0100),(.0187,.008),(.0205,.0035),(.0255,.0025),(.0255,0)],'brass',16)
    for q in range(3):a.screw((.0222*cos(q*2.094),.0222*sin(q*2.094),.0022),'+z',.0024,'steel')
    bush=a.mesh()
    a=S()
    for s in(-1,1):
        x=s*(L/2+.004);P=[(-.030,.020),(.008,.020),(.008,.006)]+arc((0,0),.0085,0,-180,5)+[(-.0085,.006),(-.030,.012)]
        a.sp([(-p[0],p[1]) for p in P][::-1],x-.0018,x+.0018,'brass',bev=.0005);a.cyl((x+s*.0018,0,0),'+x' if s>0 else '-x',.0042,.0022,'steel',8,.0005)
    brk=a.mesh()
    for B in G.BANK:
        for c in range(B['n']):
            for r in range(B['rows']):
                i=B['par'][c][r];g=B['g0']+r;x=B['x'][c]
                b.node(f'H.c.{i}',cap if B['id']=='A' else capP if (c<8 if B['id']=='B' else r<12) else capS);b.node(f'H.d.{i}',drum);b.put(bush,(x+G.SX,gy(g),gz(g)));b.put(brk,(x+G.BX,gy(g)+G.BDY,gz(g)+G.BDZ))
    # ---------------------------------------------------------------- treads
    hw=TR/2-.0055;sec=[(-hw+.002,-.016),(hw,-.016),(hw,-.0015),(hw-.0015,0),(-hw+.004,0),(-hw,-.004),(-hw,-.014)]
    def tread(x0,x1,g,riser):
        a=S();a.sp([(gy(g)+p,gz(g)+q) for p,q in sec],x0,x1,'green',bev=0)
        if riser:a.add(b.raw([(x0,gy(g)-TR/2+.031,gz(g)-.064),(x1,gy(g)-TR/2+.031,gz(g)-.064),(x1,gy(g)-TR/2+.031,gz(g)-.012),(x0,gy(g)-TR/2+.031,gz(g)-.012),(x0,gy(g)-TR/2-.012,gz(g)-.066),(x1,gy(g)-TR/2-.012,gz(g)-.066)],[(0,1,2,3),(4,5,1,0)],'black'))
        z=gz(g)+.0003
        for y0,y1 in((-hw+.0065,-hw+.0083),(hw-.0055,hw-.0045)):a.add(b.raw([(x0+.01,gy(g)+y0,z),(x1-.01,gy(g)+y0,z),(x1-.01,gy(g)+y1,z),(x0+.01,gy(g)+y1,z)],[(0,1,2,3)],'gilt'))
        a.put()
    xb0,xb1=G.X0-1.325,G.X0+1.325                                                # the middle bank is narrower
    for B in G.BANK:
        for r in range(B['rows']):tread(*((XL,XR) if B['id']!='B' else (xb0,xb1)),B['g0']+r,r>0)
    # dark inside behind the open fronts
    for B in G.BANK[1:]:
        g0=B['g0'];x0,x1=(XL,XR) if B['id']!='B' else (xb0,xb1);y0=gy(g0)+.062;a=S();a.add(b.raw([(x0,y0,gz(g0)-.40),(x1,y0,gz(g0)-.40),(x1,y0,gz(g0)-.010),(x0,y0,gz(g0)-.010)],[(0,1,2,3)],'black'));a.put()
    # ---------------------------------------------------------------- side frames: one casting each side, pointed arches, gilt lines
    yf,yb=gy(0)-.30,gy(45)+.16;top=lambda y:gz((y-G.Y0)/TR)+.030
    def arch(y,w,z0,zt,n=7):                                                      # pointed arch opening
        R=w*1.02;o=[(y-w/2,z0),(y+w/2,z0)];zc=zt-R*sin(math.acos((R-w/2)/R));am=math.acos((R-w/2)/R)/RAD
        o+=arc((y+w/2-R,zc),R,0,am,n)+arc((y-w/2+R,zc),R,180-am,180,n)[0:];return clean(o)
    P=[(yf,.0),(yb,.0),(yb,top(yb)-.02),(yb-.02,top(yb-.02)),(gy(-.7),top(gy(-.7))),(gy(-.7)-.02,top(gy(-.7))-.02),(yf+.02,top(gy(-.7))-.02),(yf,top(gy(-.7))-.04)]
    H_=[];y=yf+.30
    while y<yb-.2:
        zt=top(y-.19)-.47
        if zt>.40:H_.append(arch(y,.34,.17,zt))
        y+=.435
    # round lights between the arches and the gears
    for s in(-1,1):
        x0,x1=(XL-.036,XL) if s<0 else (XR,XR+.036);a=S();a.sp(P,x0,x1,'green',H_,bev=.003);o=x0 if s<0 else x1
        a.line(P,'s',o,s,d=.016,w=.0026,holes=H_)
        for h in H_:
            e=offset(h,-.013,True);m=len(e);q=offset(h,-.0156,True);V=[];F=[]
            for i in range(m):V+=[(o+s*.0004,*e[i]),(o+s*.0004,*q[i])]
            for i in range(m):
                j=(i+1)%m;F.append((2*i,2*j,2*j+1,2*i+1) if s>0 else (2*i,2*i+1,2*j+1,2*j))
            a.add(b.raw(V,F,'gilt'))
        a.box(x0-.02,x1+.02,yf-.03,yb+.03,0,.06,'green',.008);a.box(x0-.012,x1+.012,yf-.02,yb+.02,.06,.085,'green',.006);a.put()
        a=S();xi=XL+.012 if s<0 else XR-.012;a.add(b.raw([(xi,yf+.05,.10),(xi,yb-.05,.10),(xi,yb-.05,top(yb)-.12),(xi,yf+.05,top(yf)-.02)],[(0,1,2,3)],'black'));a.put()
    # ---------------------------------------------------------------- gear trains
    def wheel(T_,r,w,holes,hub):
        a=S();a.add(b.gear(G.GM,T_,w,'brass',.0085,0,0));ho=[]
        return a
    a=S();web=[]
    g24=b.gear(G.GM,G.GT,.020,'brass',.0085);a.add(g24)
    a.ring((0,0,.010),'+z',.020,.0085,.006,'bronze',18);a.ring((0,0,-.016),'+z',.018,.0085,.006,'bronze',18)
    for q in range(5):a.cyl((.035*cos(q*2*pi/5),.035*sin(q*2*pi/5),.0098),'+z',.0088,.0007,'dark',12,0)
    a.ring((0,0,.0098),'+z',.0500,.0480,.0008,'gilt',32,0);small=a.mesh()
    a=S();TB=G.GTI['T'];a.add(b.gear(G.GM,TB,.022,'brass',.014,6,.036,rim=3.2));a.ring((0,0,.011),'+z',.036,.014,.010,'bronze',26);a.ring((0,0,-.021),'+z',.036,.014,.010,'bronze',26);big=a.mesh()
    pos=S()
    for s in(-1,1):
        o=XL-.036 if s<0 else XR+.036
        for g in G.gears:
            nm=('L' if s<0 else 'R')+'.'+g['nm'];b.node(f'H.g{nm}',big if g['T']>30 else small)
            a=S();ax='-x' if s<0 else '+x';y,z=g['y'],g['z'];r=.030 if g['T']<30 else .05
            a.turn((o,y,z),ax,[(r,0),(r,.004),(r*.8,.008),(r*.7,.012),(0,.012)],'green',18);a.turn((o+s*.012,y,z),ax,[(.0078,0),(.0078,.040),(.0066,.042),(0,.042)],'steel',12)
            a.turn((o+s*.046,y,z),ax,[(.0125,0),(.0125,.006),(.010,.010),(.004,.012),(0,.012)],'brass',14);a.put()
    # ---------------------------------------------------------------- front boards, gangways
    a=S();zt=gz(0)-.018;yA=gy(0)-.0525;F=rect(XL,XR,.0,zt)
    Hh=[arch(x,.50,.16,.62) for x in[XL+.40+i*.58 for i in range(9)]]
    a.add(plate(b,[(p[0],p[1]) for p in F],-(yA),-(yA-.03),'green',Hh,.003),MF);a.line(F,'f',yA-.03,-1,d=.02,w=.0026,holes=Hh);a.box(XL,XR,yA-.05,yA,0,.07,'green',.006);a.put()
    a=S();a.add(b.raw([(XL,yA+.01,.1),(XR,yA+.01,.1),(XR,yA+.01,.66),(XL,yA+.01,.66)],[(0,1,2,3)],'black'));a.put()
    for (gA,gB) in((12,17),(28,33)):
        y0,y1=gy(gA)+TR/2,gy(gB)-TR/2-.028;z=gz(gA)-.090;a=S();n=3;w=(y1-y0)/n
        for i in range(n):a.box(XL+.002,XR-.002,y0+i*w+.002,y0+(i+1)*w-.002,z-.026,z,'walnut',.003)
        a.box(XL,XR,y0-.012,y0+.002,z-.03,gz(gA)-.014,'green',.0015);a.box(XL,XR,y0+.002,y0+.010,z-.002,z+.006,'brass',.0015);a.put()
    # open fronts of the second and third bank: the first row shows how every screw is driven
    for id_,g in(('B',17),('C',33)):
        B=[q for q in G.BANK if q['id']==id_][0];x0,x1=(XL,XR) if id_=='C' else (xb0,xb1);zt=gz(g)-.016;zb=gz(g-5)-.090;yy=gy(g)-TR/2-.014;a=S()
        a.box(x0,x1,yy-.014,yy+.010,zb,zb+.085,'green',.003);F=rect(x0,x1,zb,zb+.085);a.line(F,'f',yy-.014,-1,d=.009,w=.0018)
        a.box(x0,x1,yy-.012,yy+.004,zt-.004,zt+.010,'green',.002)
        n=B['n'];xs=[B['x'][0]-.5*(B['x'][1]-B['x'][0])+i*(B['x'][1]-B['x'][0]) for i in range(n+1)]
        for i,x in enumerate(xs):
            if i%3==0 or id_=='B':h_=zt-zb-.087;a.turn((x,yy-.003,zb+.085),'+z',[(.0085,0),(.0085,.006),(.005,.012),(.0042,h_/2),(.005,h_-.014),(.0085,h_-.008),(.0085,h_),(0,h_)],'brass',10)
        a.put()
        # discs (one node a row: they share an axis), feed shaft with pinions, spindles, rollers, arms
        D=G.DISC;a=S();p=S()
        for x in B['x']:
            sx=x+G.SX
            a.add(b.gear(D['mod'],D['T'],.007,'bronze',.004),T(sx+D['x']+.0105,0,0)@RY(pi/2));a.turn((sx+D['x'],0,0),'+x',[(0,0),(D['r']-.002,0),(D['r']-.001,.001),(D['r']-.001,.007),(0,.007)],'steel',36)
            a.turn((sx+D['x']+.014,0,0),'+x',[(.012,0),(.012,.004),(.005,.006),(.005,.030),(0,.030)],'steel',12)
            for q in range(3):a.cyl((sx+D['x']-.0002,.026*cos(q*2.094),.026*sin(q*2.094)),'-x',.0055,.0005,'dark',8,0)
            p.add(b.gear(D['mod'],10,.012,'brass',.004),T(sx+D['x']+.0105,0,0)@RY(pi/2))
        a.node(f'H.dr.{id_}');p.rod((x0+.004,0,0),(x1-.004,0,0),.0055,'steel',10);p.node(f'H.fs.{id_}')
        q=S()
        for x in B['x']:
            sx=x+G.SX;yd=gy(g);zd=gz(g)+D['dz'];q.sp([(yd-.016,zd+.012),(yd+.05,zd+.012),(yd+.05,zd-.012),(yd-.016,zd-.012)],sx+D['x']+.036,sx+D['x']+.043,'green',bev=.0015);q.oil((sx+D['x']+.0395,yd-.004,zd+.013),'+z',.0045)
        q.put()
        a=S();zs=-.016;a.turn((0,0,zs),'-z',[(.0062,0),(.0062,.228),(.0048,.231),(0,.231)],'steel',12)
        a.box(-.0012,.0012,.0056,.0070,zs-.226,zs,'dark',0);a.box(-.0012,.0012,-.0070,-.0056,zs-.226,zs,'dark',0)
        sp=a.mesh();Ro=G.ROLL;a=S();a.turn((0,0,-Ro['w']/2),'+z',[(.0066,0),(Ro['r']-.0012,0),(Ro['r'],.0012),(Ro['r'],Ro['w']-.0012),(Ro['r']-.0012,Ro['w']),(.0066,Ro['w'])],'ivory',20);a.turn((0,0,Ro['w']/2),'+z',[(.0092,0),(.0092,.003),(.0078,.004),(.0078,.0065),(.0092,.0075),(.0092,.0105),(.0066,.0105)],'brass',16);a.cyl((.0122,0,Ro['w']/2-.0002),'+z',.0016,.0006,'black',6,0);ro=a.mesh()
        # arm on the drum's axle, and a link that hangs from its end and holds the roller by its groove
        a=S();Ly=.046;a.bar((0,-.002,0),(0,Ly,0),.0080,.003,'blued',up=(1,0,0));a.ring((-.002,0,0),'+x',.0078,.003,.005,'blued',12);a.cyl((-.0005,Ly,0),'+x',.0034,.0062,'brass',10,.0005);a.rod((0,0,0),(G.BX-G.SX-G.BL/2-.004,0,0),.0030,'steel',8);ar=a.mesh()
        a=S();LH=G.BDZ-G.DISC['dz'];a.bar((.0042,-.0095,.004),(.0042,-.0095,LH+.0045),.0055,.0022,'blued',up=(1,0,0));a.ring((.0030,-.0095,LH),'+x',.0062,.0034,.0026,'blued',12)
        f=[(-.0115,-.013),(.0115,-.013),(.0115,.006),(.0084,.008),(.0084,-.0086),(-.0084,-.0086),(-.0084,.008),(-.0115,.006)];a.tp(f,.0095,.0117,'blued',bev=.0004);li=a.mesh()
        for c in range(n):i=B['par'][c][0];b.node(f'H.sp.{i}',sp);b.node(f'H.ro.{i}',ro);b.node(f'H.ar.{i}',ar);b.node(f'H.li.{i}',li)
    # ---------------------------------------------------------------- wings beside the middle bank: the dials the numbers pass through. 8 on the left (what attention passes on), 12 on the right (the machine's twelve dials)
    an=math.atan2(RI,TR);a=S();y0,z0=gy(17)-TR/2-.028,gz(12)-.090;yt,zt=gy(28)+TR/2,gz(28)+.02
    for s in(-1,1):
        x0,x1=(XL+.001,xb0-.02) if s<0 else (xb1+.02,XR-.001);yy=gy(17)-.045;zz=gz(17)-.02
        a.box(x0,x1,yy-.02,yy+.012,z0,zz+.01,'W.wood',.003);F=rect(x0,x1,z0,zz+.008);a.line(F,'f',yy-.02,-1,d=.020,w=.0040,m='brass')
        M=T(0,yy-.02,zz)@RX(an);Ls=hypot(yt-yy+.02,zt-zz);P=rrect(x0,x1,0,Ls,.012,2);a.M=M;a.tp(P,-.012,.012,'W.wood',bev=.003);a.line(P,'t',.012,1,d=.024,w=.0045,m='brass');a.line(P,'t',.012,1,d=.034,w=.0015,m='brass');a.M=Matrix()
        # inner cheek between wing and bank
        xc=xb0-.02 if s<0 else xb1;a.sp([(yy-.02,z0),(yt,z0),(yt,top(yt)-.01),(yy-.02,top(yy-.02)-.01)],xc,xc+.02,'green',bev=.002)
    a.put()
    R=.125;a=S();a.turn((0,0,0),'+z',[(R+.016,0),(R+.016,.008),(R+.012,.016),(R+.005,.0185),(R+.001,.014),(R,.008)],'brass',44);a.turn((0,0,.0),'+z',[(R+.002,.0075),(0,.0075)],'enamel',44)
    for k in range(41):
        t=(210-k*6)*RAD;mj=k%10==0;md=k%5==0;r1=R-.010;r0=r1-(.020 if mj else .013 if md else .008);w=.0016 if mj else .0009;c,s_=cos(t),sin(t)
        a.add(b.raw([(r0*c+w*s_,r0*s_-w*c,.0079),(r1*c+w*s_,r1*s_-w*c,.0079),(r1*c-w*s_,r1*s_+w*c,.0079),(r0*c-w*s_,r0*s_+w*c,.0079)],[(0,1,2,3)],'black'))
    for t,c in((90,'0'),(210,'-'),(-30,'+')):a.add(txt(b,c,.030),T((R-.047)*cos(t*RAD),(R-.047)*sin(t*RAD),.0081))
    for k in range(8):t=(22.5+k*45)*RAD;a.screw(((R+.0085)*cos(t),(R+.0085)*sin(t),.0172),'+z',.0034,'steel')
    dial=a.mesh();a=S();a.tp(fil([(-.0065,-.030),(.0065,-.030),(.0045,.030),(.0022,R-.018),(0,R-.011),(-.0022,R-.018),(-.0045,.030)],.002,2,30),.0115,.0135,'blued',bev=.0004);a.turn((0,0,.0078),'+z',[(.011,0),(.011,.006),(.009,.0085),(.004,.0095),(0,.0095)],'brass',18);hand=a.mesh()
    for k in range(8):
        x,y,z=G.more['dialX'][k];b.put(dial,rot=T(x,y,z)@RX(an));b.node(f'H.hx.{k}',hand)
    for k in range(12):
        x,y,z=G.more['dialY'][k];b.put(dial,rot=T(x,y,z)@RX(an));b.node(f'H.hy.{k}',hand)
    # ---------------------------------------------------------------- word flags in front of the first bank: up when the word stands on the card
    a=S();a.turn((0,0,0),'+z',[(.005,-.10),(.005,0),(.020,.002),(.0225,.006),(.0225,.011),(.020,.015)],'brass',18);a.turn((0,0,.015),'+z',[(.0185,0),(.0185,.002),(.012,.0055),(0,.007)],'red',18);fl=a.mesh();a=S()
    for v in range(24):b.node(f'H.w.{v}',fl);a.turn((colX(v),gy(0)-.145,gz(0)-.020),'+z',[(.0056,0),(.0056,.010),(.011,.010),(.013,.007),(.013,0)],'brass',14)
    a.box(XL,XR,gy(0)-.20,gy(0)-TR/2-.004,gz(0)-.046,gz(0)-.020,'green',.004);F=rect(XL,XR,gz(0)-.046,gz(0)-.020);a.line(F,'f',gy(0)-.20,-1,d=.006,w=.0016);a.put()
