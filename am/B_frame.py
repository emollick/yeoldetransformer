# B_frame.py : bed plate, four columns, side beams, deck, girders, rails of station B
from B_lib import *
CX=(-4.19,-3.16);CY=(-.74,.535);ZB=.03;ZD0,ZD1=1.87,1.93
YR1=-.475;YGK=-.57;YGV=-.37;YGS=-.19;YGD=.03;YGE=.36
YMF,YMB=-.685,-.26                      # memory rails
YB1=-.20;ZB10,ZB11=.44,.50
def column(b,k):
    H=ZD0-ZB
    p=[k.box(-.046,.046,-.046,.046,0,.016,'green',.003)]
    for x in(-.036,.036):
        for y in(-.036,.036):p.append(k.hexb(.0062,TR(x,y,.0155),'steel',.005))
    p.append(k.la([(0,.016),(.042,.016),(.044,.020),(.044,.026),(.040,.031),(.034,.034),(.034,.040),(.038,.044),(.038,.050),(.032,.056),(.0285,.066),(0,.066)],'green',seg=28))
    p.append(k.la([(.030,.0405),(.0358,.0405),(.0366,.042),(.0358,.0435),(.030,.0435)],'brass',seg=28))
    n=14;o=[]
    for i in range(n):
        a=TAU*i/n;d=TAU/n
        o+=[(.0265*C_(a-.20*d),.0265*S_(a-.20*d)),(.0265*C_(a+.20*d),.0265*S_(a+.20*d)),(.0238*C_(a+.36*d),.0238*S_(a+.36*d)),(.0228*C_(a+.5*d),.0228*S_(a+.5*d)),(.0238*C_(a+.64*d),.0238*S_(a+.64*d))]
    p.append(k.pl(o,.060,H-.070,'green',bev=0))
    p.append(k.la([(0,H-.075),(.0285,H-.075),(.031,H-.068),(.0285,H-.060),(.0285,H-.052),(.033,H-.044),(.041,H-.030),(.043,H-.020),(.043,H-.014),(0,H-.014)],'green',seg=28))
    p.append(k.la([(.026,H-.0720),(.0312,H-.0720),(.0328,H-.068),(.0312,H-.064),(.026,H-.064)],'brass',seg=28))
    p.append(k.box(-.045,.045,-.045,.045,H-.016,H,'green',.003))
    return b.join(p)
def collar(b,k,h=.06):
    return b.join([k.la([(.020,-h/2),(.0318,-h/2),(.0330,-h/2+.0014),(.0330,h/2-.0014),(.0318,h/2),(.020,h/2)],'green',seg=26),k.la([(.030,-h/2+.005),(.0336,-h/2+.005),(.0336,-h/2+.0075),(.030,-h/2+.0075)],'brass',seg=26),k.la([(.030,h/2-.0075),(.0336,h/2-.0075),(.0336,h/2-.005),(.030,h/2-.005)],'brass',seg=26)])
def rail(k,y,z0,z1,w,p,lugs=True):
    """front to front column rail with clamp collars"""
    h=z1-z0;p.append(k.box(CX[0]+.030,CX[1]-.030,y-w/2,y+w/2,z0,z1,'green',.0025))
    p.append(k.quads([htick((z0+z1)/2-h*.30,CX[0]+.04,CX[1]-.04,.0009),htick((z0+z1)/2+h*.30,CX[0]+.04,CX[1]-.04,.0009)],'gilt',FR(0,y-w/2-.00015,0)))
    for x,s in((CX[0],1),(CX[1],-1)):
        p.append(k.la([(.020,-h/2-.004),(.0308,-h/2-.004),(.0322,-h/2-.0026),(.0322,h/2+.0026),(.0308,h/2+.004),(.020,h/2+.004)],'green',TR(x,CY[0],(z0+z1)/2),26))
        p.append(k.box(min(x,x+s*.034),max(x,x+s*.034),CY[0]+.012,y+w/2,z0,z1,'green',.0025))
        p.append(k.hexb(.0046,FR(x+s*.030,y-w/2,(z0+z1)/2) if False else TR(x+s*.026,(CY[0]+.012+y)/2,z1-.0004),'steel',.004))
def build(b,k):
    p=[]
    # bed plate: U shaped, open at the back so that the drive can pass
    o=[(-4.232,-.795),(-3.108,-.795),(-3.108,.590),(-3.212,.590),(-3.212,.120),(-4.138,.120),(-4.138,.590),(-4.232,.590)]
    hol=[circ(.0043,10,x,y+G['yH']) for x,y in zip(G['Xb'],G['ys'])]
    p.append(k.zp(rnd(o,.018,3),0,ZB,'green',hol,bev=.0015))
    q=[];L=[(-4.222,-.785),(-3.118,-.785),(-3.118,.110),(-4.222,.110)]
    for i in range(4):
        (x0,y0),(x1,y1)=L[i],L[(i+1)%4];q.append(htick(y0,min(x0,x1),max(x0,x1),.0016) if y0==y1 else tick(x0,min(y0,y1),max(y0,y1),.0016))
    p.append(k.quads(q,'gilt',TR(0,0,ZB+.0002)))
    b.put(b.join(p),name='B.st.bed')
    col=column(b,k)
    for x in CX:
        for y in CY:b.put(col,(x,y,ZB),name=f'B.st.col.{x}.{y}')
    # side beams
    cm=collar(b,k);p=[(cm,TR(0,y,0)) for y in CY]+k.girder('y',CY[0]+.027,CY[1]-.027,0,-.03,.03,nh=6)
    for y,s in((CY[0],1),(CY[1],-1)):
        for zz in(-.014,.014):
            for sx in(-1,1):p.append(k.hexb(.0040,AX(sx*.0052,y+s*.046,zz) if sx>0 else TR(-.0052,y+s*.046,zz)@RY(-pi/2),'steel',.003))
    sm=b.join(p)
    for x,zs in((CX[0],(.83,1.30,1.66)),(CX[1],(1.30,1.66))):
        for z in zs:b.put(sm,(x,0,z),name=f'B.st.side.{x}.{z}')
    # deck
    sg=b.join(k.girder('y',CY[0]-.02,CY[1]+.02,0,ZD0,ZD1,w=.034,nh=8))
    for x in CX:b.put(sg,(x,0,0),name=f'B.st.dside.{x}')
    p=k.girder('x',CX[0]+.0165,CX[1]-.0165,0,ZD0,ZD1,nh=9)
    for x,s in((CX[0],1),(CX[1],-1)):
        p.append(k.box(x+s*.005,x+s*.030,-.020,-.0045,ZD0+.012,ZD1-.012,'green',.001));p.append(k.hexb(.0042,FR(x+s*.019,-.0198,1.90),'steel',.0035))
    xg=b.join(p)
    for y in(YGK,YGV,YGS,YGD,YGE,CY[1]):b.put(xg,(0,y,0),name=f'B.st.dgird.{y}')
    p=k.girder('x',CX[0]+.0165,CX[1]-.0165,CY[0],ZD0,ZD1,nh=0)
    # fascia with maker's plate
    yf=CY[0]-.0132
    for x in CX:
        p.append(k.box(x-.048,x+.048,CY[0]-.048,CY[0]+.048,ZD0-.001,ZD1+.004,'green',.004))
        p.append(k.la([(0,0),(.030,0),(.032,.004),(.026,.010),(.012,.016),(.010,.024),(.018,.034),(.020,.044),(.014,.056),(.004,.062),(0,.063)],'brass',TR(x,CY[0],ZD1+.004),24))
        p.append(k.box(x-.048,x+.048,CY[1]-.040,CY[1]+.048,ZD0-.001,ZD1+.004,'green',.004))
    for x,w,h in((-3.675,.312,.0455),(-4.00,.142,.0455),(-3.36,.142,.0455)):p.append(k.yp(rrect(x-w/2,1.90-h/2,x+w/2,1.90+h/2,.006),yf,CY[0]-.0040,'green',bev=.0010))
    p+=k.label('ATTENTION  UNIT',.30,.038,FR(-3.675,yf+.0002,1.90),.026)
    for x,t in((-4.00,'MATCH'),(-3.36,'WEIGHT')):p+=k.label(t,.13,.028,FR(x,yf+.0002,1.90),.0180)
    b.put(b.join(p),name='B.st.deck')
    # middle girder R1
    p=k.girder('x',CX[0]+.013,CX[1]-.013,YR1,1.27,1.33,nh=12)
    for x,s in((CX[0],1),(CX[1],-1)):p.append(k.box(x+s*.005,x+s*.032,YR1+.005,YR1+.020,1.282,1.318,'green',.001));
    r1=b.join(p);b.put(r1,name='B.st.R1')
    b.put(b.join(k.girder('x',CX[0]+.028,CX[1]-.028,CY[1],1.27,1.33,nh=9)),name='B.st.Rback')
    # rails carried by the front columns
    p=[];rail(k,-.694,1.325,1.345,.014,p);rail(k,YMF,.985,1.015,.020,p)
    # back memory rail: left end on the entry panel, right end hung from the side beam
    p.append(k.box(-4.158,-3.145,YMB-.010,YMB+.010,.985,1.015,'green',.0025))
    p.append(k.xp(rnd([(YMB-.016,.980),(YMB+.016,.980),(YMB+.012,1.05),(YMB+.030,1.272),(YMB-.030,1.272),(YMB-.012,1.05)],.008,3),-3.152,-3.140,'green',bev=.0012))
    p.append(k.hexb(.0055,AX(-3.1405,YMB,1.0),'steel',.004))
    for y in(YMB-.020,YMB+.020):p.append(k.hexb(.0045,TR(-3.146,y,1.2695)@RX(0),'steel',.001))
    p.append(k.box(-3.172,-3.140,YMB-.034,YMB+.034,1.262,1.2715,'green',.0015))
    b.put(b.join(p),name='B.st.rails')
    # bench girder and its posts
    p=k.girder('x',-4.172,-3.170,YB1,ZB10,ZB11,w=.040,nh=10)
    for x in(-4.150,-3.595,-3.190):
        p.append(k.la([(0,ZB),(.024,ZB),(.025,ZB+.003),(.025,ZB+.008),(.018,ZB+.014),(.0135,ZB+.026),(.0120,ZB+.10),(.0115,.25),(.0125,ZB10-.03),(.016,ZB10-.018),(.019,ZB10-.010),(.019,ZB10+.002),(0,ZB10+.002)],'green',TR(x,YB1,0),20))
        p.append(k.la([(.011,ZB+.0265),(.0146,ZB+.0265),(.0152,ZB+.0285),(.0146,ZB+.0305),(.011,ZB+.0305)],'brass',TR(x,YB1,0),20))
    b.put(b.join(p),name='B.st.bench')
