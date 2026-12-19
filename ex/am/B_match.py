# B_match.py : station B, first act: the 14 entry rods, memory slides and clamp, three differential beams, V-groove absolute value, summing cord
from B_lib import *
import B_frame as F
yK,yV,yS,xd=G['yK'],G['yV'],G['yS'],G['xd']
XIN=G['xin'];ZT,ZL=G['zT'],G['zL'];ZS=G['zs']
CH=['cream','cream','cream','s0','s1','s2','s3'];CHm=['cream','cream','cream','s4','s5','s6','s7']
def sleeve(k):
    """coupling sleeve on an entry rod: brass ends, two set screws"""
    r=.0061;M=AX(-.018,0,0)
    o=[k.la([(r,0),(.0098,0),(.0105,.0007),(.0105,.0075),(.0093,.0082),(.0093,.0218),(.0105,.0225),(.0105,.0293),(.0098,.030),(r,.030),(r,0)],'brass',M,18)]
    for d in(.0040,.0258):o.append(k.screw(.0020,TR(-.018+d,0,.0103),'blued',.0012))
    return o
def band(k,col,x=0,y=0,z=0):return [k.la([(.0090,.0084),(.0103,.0084),(.0103,.0216),(.0090,.0216)],col,AX(x-.018,y,z),18)]
def forkplate(k,z0,z1,s0,s1,xl=-.036,lug=(0,0)):
    """vertical fork: local x about the fork centre, z absolute"""
    hw=.0096
    zc=lug[0];o=[(-.018,z0),(.018,z0),(.018,z1),(-.018,z1),(-.018,zc+.0085),(xl,zc+.0075),(xl,zc-.0075),(-.018,zc-.0085)]
    o=rnd(o,[.010,.010,.010,.010,.003,.003,.003,.003],3)
    return o,arc(0,s1-hw,hw,0,pi,8)+arc(0,s0+hw,hw,pi,TAU,8)
def build(b,k):
    entry(b,k);memory(b,k);diff(b,k)
# ------------------------------------------------------------------------------------------------ entry rods, their guides
def entry(b,k):
    slv=b.join(sleeve(k))
    # K rods
    for i in range(3):
        y=yK[i];x=xd[i]
        p=[k.xc(.006,XIN,x-.0185,'steel',y,ZT)]+band(k,'cream',XIN,y,ZT);b.node(f'B.slv.{i}',slv)
        o,h=forkplate(k,1.694,1.823,1.7045,1.8130,lug=(ZT,0))
        p.append(k.yp(o,y+.011,y+.017,'gilt',[h],.0010,x=x))
        p.append(k.box(x-.034,x-.0190,y-.0072,y+.0125,ZT-.0072,ZT+.0072,'cream',.0015))
        p.append(k.screw(.0030,FR(x-.0270,y-.0070,ZT)))
        p.append(k.text(('K0','K1','P')[i],.0095,'black',FR(x+.0137,y+.0109,1.8195-.004) if False else FR(x,y+.01085,1.8183)))
        b.node(f'B.k.{i}',b.join(p))
    # V rods: square bars, rack cut on the top near the pinion
    VW,VZ0,VZ1=.0053,ZT-.0062,ZT+.0075
    vrk=b.rack(G['mV'],G['vrN'],2*VW,.005+.0062,'steel')
    for i in range(4):
        y=yV[i];xp=G['xp1'][i]
        xr0=xp+G['vr0']-.5*pi*G['mV'];xr1=xr0+G['vrN']*pi*G['mV']
        p=[k.xc(.006,XIN,XIN+.0140,'steel',y,ZT)]+band(k,'s%d'%i,XIN,y,ZT);b.node(f'B.slv.{3+i}',slv);b.node(f'B.vk.{i}',vrk)
        p.append(k.box(XIN+.0132,xr0+.0005,y-VW,y+VW,VZ0,VZ1,'steel',.0008))
        p.append(k.box(xr1-.0005,xr1+.0090,y-VW,y+VW,VZ0,ZT+.0016,'s%d'%i,.0012))
        b.node(f'B.v.{i}',b.join(p))
    # upper comb on the left side beam
    o=[];ys=yK+yV
    top=[]
    for y in ys[::-1]:top+=arc(y,ZT,.0185,math.radians(52),math.radians(128),6)
    o=[(ys[0]-.030,1.640),(ys[-1]+.030,1.640)]+[(ys[-1]+.030,1.700)]+top+[(ys[0]-.030,1.700)]
    ho=[circ(.0110,18,y,ZT) for y in yK]+[circ(.0110,18,y,ZT) for y in yV]
    for a,c in zip(ys[:-1],ys[1:]):ho.append(slot((a+c)/2-.009,1.672,(a+c)/2+.009,1.672,.0075,5))
    p=[k.xp(rnd(o,[.006,.006,.010]+[0]*len(top)+[.010],3),-4.168,-4.152,'green',ho,.0015)]
    kb=k.bush(.006,.0205,AX(-4.160,0,ZT),R=.0109,fl=.0022)[0][0]
    for y in yK:b.put(kb,rot=AX(-4.160,y,ZT),name=f'B.st.kbush.{y}')
    # square bush: the rack of the bar slides through it
    hole=rect(-.0055,-.0063,.0055,.0077)
    vb=b.join([k.xp(circ(.0110,20),-4.1702,-4.1498,'bronze',[hole],.0005,z=ZT),k.xp(circ(.0130,20),-4.1702,-4.1680,'bronze',[circ(.0108,20)],0,z=ZT),k.xp(circ(.0130,20),-4.1520,-4.1498,'bronze',[circ(.0108,20)],0,z=ZT)])
    for y in yV:b.put(vb,(0,y,0),name=f'B.st.vbush.{y}')
    for y in(ys[0]-.020,-.470,ys[-1]+.020):
        p.append(k.box(-4.174,-4.166,y-.010,y+.010,1.645,1.664,'green',.001));p.append(k.hexb(.0042,AX(-4.1522,y,1.6545),'steel',.003))
    b.put(b.join(p),name='B.st.comb')
    # K rod hangers below deck girder
    p=[]
    for i in range(3):
        y=yK[i];x=xd[i]-.18;yg=F.YGK
        a,c=min(y-.010,yg-.013),max(y+.010,yg+.013)
        p.append(k.xp(hull([(y,ZT,.0142),(y,1.848,.0085)]) ,x-.006,x+.006,'green',[circ(.0104,18,y,ZT)],.0012))
        p.append(k.box(x-.011,x+.011,a,c,1.852,1.8705,'green',.0015))
        if abs(y-yg)>.01:
            s=1 if yg>y else -1
            p.append(k.xp(rnd([(y,1.800),(y+s*.034,1.856),(y,1.856)],.003,2),x-.004,x+.004,'green',bev=.001))
        p+=k.bush(.006,.0170,AX(x,y,ZT),R=.0103,fl=.0022)
        p.append(k.oil(AX(x,y-.0,ZT+.0135)@RY(-pi/2)@TR(0,0,0) if False else TR(x+.0098,y,ZT+.0085),.8) if False else k.screw(.0026,FR(x,y-.0140,ZT)))
        for sx in(-1,1):p.append(k.hexb(.0034,DN(x+sx*.0062,yg,1.8520) if abs(y-yg)>.02 else TR(x+sx*.0078,yg,1.8520)@RX(pi),'steel',.003))
    b.put(b.join(p),name='B.st.khang')
# ------------------------------------------------------------------------------------------------ memory: pushers, rockers, slides, dashpots, clamp
def eye_bar(k,y,x0,x1,eyes,extra=()):
    pass
def memory(b,k):
    L=G['xf']
    # pushers (low rods)
    qr=b.join([k.xc(.006,0,L-.008,'steel')]+sleeve(k)+[k.la([(0,0),(.0060,0),(.0085,.0016),(.0095,.0030),(.0095,.0074),(.0088,.0080),(0,.0080)],'steel',AX(L-.008),20)])
    for j in range(7):
        b.node(f'B.qr.{j}',qr);b.node(f'B.qc.{j}',b.join(band(k,CHm[j])+k.collar(.006,.006,CHm[j],AX(L-.0145),R=.0088,screw=False)))
    # rocker (shared)
    o=link([(0,-.12,.0095),(0,0,.0135),(0,.12,.0095)],[.0062,.0062],10)
    h=[circ(.0061,14)]+[rnd([(-.0030,.024*s),(.0030,.024*s),(.0024,.098*s),(-.0024,.098*s)],.002,2)[::s] for s in(1,-1)]
    p=[k.pl(o,.007,.015,'blued',h,.0010)]
    p.append(k.la([(.00625,-.0045),(.0095,-.0045),(.0105,-.0035),(.0105,.0072),(.0105,.0150),(.0120,.0155),(.0120,.0175),(.0105,.0185),(.00625,.0185),(.00625,-.0045)],'brass',ID,20))
    for s in(-1,1):
        p.append(k.ring(.011,.0042,-.005,.005,'steel',TR(0,s*.12,0),22,.0008));p.append(k.zc(.0041,-.0062,.0158,'brass',0,s*.12,12))
        p.append(k.dome(.0060,.0022,'brass',TR(0,s*.12,.0150)));p.append(k.zc(.0062,-.0066,-.0052,'brass',0,s*.12,14,.0003))
    me=b.join(p)
    for j in range(7):b.node(f'B.rk.{j}',me)
    # rocker shaft, carried by the two memory rails; spacers between the rockers
    p=[k.yc(.006,-.708,-.246,'steel',G['xr'],G['zr'])]
    for y in(F.YMF,F.YMB):
        p.append(k.yp(hull([(G['xr'],1.000,.0165),(G['xr']-.030,1.000,.010),(G['xr']+.030,1.000,.010)]),y-.0125,y+.0125,'green',[circ(.0060,14,G['xr'],G['zr'])],.0012))
        for s in(-1,1):p.append(k.hexb(.0046,FR(G['xr']+s*.028,y-.0124,1.0)))
    p.append(k.dome(.0105,.006,'brass',FR(G['xr'],-.7070,G['zr']),18))
    es=[F.YMF+.0125]+[e for y in yS for e in(y-.0190,y+.0050)]+[F.YMB-.0125]
    for a,c in zip(es[0::2],es[1::2]):
        if c-a>.002:p.append(k.tu(.0059,.0082,c-a,'bronze',FR(G['xr'],c,G['zr']),16))
    b.put(b.join(p),name='B.st.rkshaft')
    # slides
    for j in range(7):
        y=yS[j];Q=j<3
        xe=xd[j] if Q else G['xR'][j-3]
        hx=.0262;zt,zb=1.1485,1.0915
        rr=.0112
        eye=slot(G['xr'],1.1122,G['xr'],1.1206,rr,8)
        x0=-4.0375
        o=[(x0,1.108),(G['xr']-hx,1.108),(G['xr']-hx,zb),(G['xr']+hx,zb),(G['xr']+hx,1.108)]
        r=[.002,.004,.009,.009,.004]
        holes=[eye]
        if Q:
            o+=[(xe-.0185,1.108),(xe-.0185,1.132)];r+=[.0012,.0012]
        else:
            o+=[(xe-.0240,1.108),(xe-.0240,zb),(xe+.0240,zb),(xe+.0240,zt),(xe-.0240,zt),(xe-.0240,1.132)];r+=[.004,.009,.010,.010,.009,.004]
            holes.append(slot(xe,1.1072+.0102-.0006,xe,1.1206,.0103,8))
        o+=[(G['xr']+hx,1.132),(G['xr']+hx,zt),(G['xr']-hx,zt),(G['xr']-hx,1.132),(x0,1.132)];r+=[.004,.009,.009,.004,.002]
        # long lightening slots
        a=-3.820;e=(xe-.06)
        while a+.10<e:
            if not(-3.70<a+.10 and a<-3.585):holes.append(slot(a+.006,1.120,min(a+.085,e-.004),1.120,.0044,5))
            a+=.10
        p=[k.yp(rnd(o,r,3),y-.005,y+.005,'steel',holes,.0007)]
        # piston rod and collar (coloured)
        p.append(k.xc(.003,-4.1668,x0+.002,'steel',y,ZS,12,.0003))
        p.append(k.la([(.0029,0),(.0105,0),(.0105,.0030),(.0070,.0050),(.0070,.0090),(0,.0090)],CHm[j],AX(x0+.0012,y,ZS),18))
        p.append(k.la([(0,0),(.0108,0),(.0108,.005),(0,.005)],'bronze',AX(-4.1668,y,ZS),16))
        # coloured flag near the reading end
        xf=xe-.034
        if not Q:p.append(k.box(xf-.005,xf+.005,y-.0062,y+.0062,1.1065,1.1335,CHm[j],.0012))
        if Q:
            fo,fh=forkplate(k,1.100,1.230,1.1085,1.2195,lug=(1.120,0))
            p.append(k.yp(fo,y+.011,y+.017,'gilt',[fh],.0010,x=xe));p.append(k.box(xe-.034,xe-.0190,y-.0062,y+.0125,1.1065,1.1335,'cream',.0015));p.append(k.screw(.0030,FR(xe-.0270,y-.0060,1.120)))
            p.append(k.text(('Q0','Q1','Q2')[j],.0095,'black',FR(xe,y+.01085,1.2253)))
        b.node(f'B.sl.{j}',b.join(p))
    # entry panel: guide tubes of the pushers, dashpots of the slides
    y0,y1=-.684,-.246
    o=rnd([(y0,.812),(y1,.812),(y1,1.318),(y0,1.318)],[.02]*4,4)
    ho=[]
    for j in range(7):
        ho.append(circ(.0104,16,yS[j],ZL));ho.append(circ(.0118,16,yS[j],ZS))
        ho.append(slot(yS[j],.950,yS[j],1.050,.0140,6));ho.append(slot(yS[j],1.190,yS[j],1.262,.0140,6))
    p=[k.xp(o,-4.1720,-4.1580,'green',ho,.0018)]
    lg=[]
    for (a,c,d,e) in((y0+.008,y1-.008,.818,.8194),(y0+.008,y1-.008,1.3106,1.312)):lg.append([(a,d),(c,d),(c,e),(a,e)])
    p.append(k.quads(lg,'gilt',AX(-4.15785,0,0)))
    for z in(.830,1.300):
        for y in(y0+.022,-.470,y1-.022):
            p.append(k.box(-4.1785,-4.171,y-.012,y+.012,z-.012,z+.012,'green',.001));p.append(k.hexb(.0052,AX(-4.1582,y,z),'steel',.004))
    b.put(b.join(p),name='B.st.panel');p=[]
    for j in range(1):
        y=0
        p.append(k.la([(.00635,0),(.0098,0),(.0104,.0008),(.0104,.014),(.0128,.0145),(.0132,.0155),(.0132,.0205),(.0104,.0215),(.0104,.0820),(.0112,.0825),(.0112,.0842),(.0104,.0850),(.00635,.0850),(.00635,0)],'bronze',AX(-4.1850,y,ZL),18))
        p.append(k.oil(TR(-4.118,y,ZL+.0098),.62))
        # dashpot: cylinder, rear cap with adjusting screw, gland
        C=AX(-4.2150,y,ZS)
        p.append(k.la([(.0112,.004),(.0112,.094),(.0125,.094),(.0125,.0965),(.0035,.0965),(.0035,.1010),(.0066,.1010),(.0066,.1070),(.0034,.1070)],'brass',C,20))
        p.append(k.la([(.0112,.0040),(.0125,.0040),(.0125,.094),(.0112,.094)],'brass',C,20))
        p.append(k.la([(.0118,.0445),(.0148,.0445),(.0152,.0455),(.0152,.0495),(.0118,.0495)],'brass',C,20));p.append(k.la([(.0118,.0605),(.0152,.0605),(.0152,.0645),(.0148,.0655),(.0118,.0655)],'brass',C,20))
        p.append(k.la([(0,-.004),(.0050,-.004),(.0060,-.003),(.0060,.000),(.0132,.0006),(.0136,.0014),(.0136,.0060),(.0118,.0066),(0,.0066)],'bronze',C,20))
        p.append(k.knurl(.0066,.0050,12,'steel',AX(-4.2150-.0082,y,ZS)))
    du=b.join(p)
    for j in range(7):b.put(du,(0,yS[j],0),name=f'B.st.dash.{j}')
    # slide comb under the clamp pads
    xc=G['cx']+G['cl'];W=.0053
    top=1.1277;bot=1.0680
    o=[(-.700,.990),(-.672,.990),(-.672,1.040),(-.655,bot),(-.290,bot),(-.272,1.040),(-.272,.990),(-.246,.990),(-.246,top)]
    for y in yS[::-1]:o+=[(y+W,top),(y+W,1.1077),(y-W,1.1077),(y-W,top)]
    o+=[(-.700,top)]
    p=[k.xp(o,xc-.010,xc+.0074,'brass',[slot(y+.025,1.083,y+.025,1.098,.0060,5) for y in yS[:-1]],.0009)]
    for y in(F.YMF,F.YMB):
        for s in(-1,1):p.append(k.box(xc-.020 if s<0 else xc+.0068,xc-.0095 if s<0 else xc+.020,y-.0165 if y<-.5 else y-.013,y+.013 if y<-.5 else y+.0145,1.0145,1.030,'brass',.0012));p.append(k.hexb(.0034,TR(xc+s*.0150,y,1.0298),'steel',.003))
    b.put(b.join(p),name='B.st.comb2')
    # second comb (slides 1,2 and the four R slides), between R1 and the back rail
    xg=-3.640
    o=[(-.600,1.086),(-.246,1.086),(-.246,1.016),(-.272,1.016),(-.272,1.060),(-.290,1.076)][:0]
    o=[(-.602,1.090),(-.292,1.090),(-.274,1.072),(-.274,1.0150),(-.246,1.0150),(-.246,1.154),(-.452,1.154),(-.458,1.170),(-.463,1.2705),(-.487,1.2705),(-.492,1.170),(-.500,1.154),(-.602,1.154)]
    ho=[rect(yS[j]-W,1.1077,yS[j]+W,1.1323) for j in(1,2,3,4,5,6)]
    p=[k.xp(rnd(o,[.010,.006,.006,.001,.001,.010,.006,.006,.001,.001,.006,.006,.010],3),xg-.006,xg+.006,'brass',ho,.0009)]
    p.append(k.box(xg-.018,xg+.018,-.4875,-.4625,1.2630,1.2702,'brass',.0012))
    for s in(-1,1):p.append(k.hexb(.0034,TR(xg+s*.0128,-.475,1.2632)@RX(pi),'steel',.003));
    p.append(k.box(xg-.018,xg+.018,-.272,-.248,1.0148,1.0215,'brass',.0012))
    for s in(-1,1):p.append(k.hexb(.0034,TR(xg+s*.0128,-.260,1.0213),'steel',.003))
    # bush of slide 2 near its fork
    xg=-3.390;o=[(-.536,1.092),(-.504,1.092),(-.496,1.140),(-.4805,1.180),(-.4805,1.326),(-.4885,1.326),(-.4905,1.200),(-.512,1.152),(-.536,1.152)]
    p.append(k.xp(rnd(o,[.008,.008,.006,.002,.002,.002,.006,.008,.008],3),xg-.006,xg+.006,'brass',[rect(yS[2]-W,1.1077,yS[2]+W,1.1323)],.0009))
    p.append(k.box(xg-.016,xg+.016,-.4905,-.4805,1.286,1.314,'brass',.0012));
    for s in(-1,1):p.append(k.hexb(.0034,FR(xg+s*.0112,-.4903,1.300),'steel',.003))
    b.put(b.join(p),name='B.st.comb3')
    # clamp
    cl,ca,cr=G['cl'],G['ca'],G['cr']
    p=[k.zc(.008,-.716,.706,'steel',seg=18)]
    for z in(.655,.285):
        p.append(k.pl(link([(0,0,.0150),(cl,-.0330,.0110)],.0075),z-.005,z+.005,'blued',[rnd([(.024,-.0115),(.062,-.0265),(.062,-.0205),(.024,-.0035)],.002,2)],.0010));p.append(k.ring(.0125,.0079,z-.0085,z+.0085,'brass',ID,20));p.append(k.screw(.0022,TR(0,.0123,z)@RX(-pi/2)))
    p.append(k.pl(rnd(rect(cl-.0065,-.0405,cl+.0065,-.0240),.003,3),.2775,.6625,'blued',bev=.0010))
    for j in range(7):
        p.append(k.pl(rnd([(cl-.0050,-.043),(cl+.0050,-.043),(cl+.0062,-.0395),(cl-.0062,-.0395)],.0006,1),-yS[j]-.0060,-yS[j]+.0060,'ivory',bev=.0006))
        p.append(k.screw(.0022,TR(cl,-.0242,-yS[j])@RX(-pi/2)))
    # stiffening tube between the arms
    p.append(k.zc(.0045,.285,.655,'steel',.042,-.0163,12))
    # tail: roller on the tappet, counterweight that keeps it there
    z=-.70
    p.append(k.pl(link([(0,0,.0140),(-ca,0,.0075),(-.076,0,.0085)],[.0060,.0042]),z+.0065,z+.0135,'blued',bev=.0009));p.append(k.ring(.0125,.0079,z+.006,z+.0175,'brass',ID,20))
    p.append(k.ring(cr,.0031,z-.0055,z+.0055,'steel',TR(-ca,0,0),18,.0006));p.append(k.zc(.0030,z-.0065,z+.0150,'brass',-ca,0,10));p.append(k.zc(.0052,z-.0075,z-.0060,'brass',-ca,0,12,.0003))
    p.append(k.la([(0,-.016),(.0130,-.016),(.0150,-.014),(.0150,.014),(.0130,.016),(0,.016)],'brass',TR(-.076,0,z+.002),22));p.append(k.zc(.0040,z-.0185,z+.0240,'blued',-.076,0,10))
    b.node('B.clamp',b.join(p))
    # bearings of the clamp shaft on the two rails and at the back girder
    p=[]
    for y in(F.YMF,F.YMB):
        o=hull([(0,G['cz'],.0185),(0,1.10,.012)]);p.append(k.yp(link([(G['cx'],G['cz'],.0190),(G['cx'],1.030,.0155)],.0105),y-.008,y+.008,'green',[circ(.0126,18,G['cx'],G['cz'])],.0014))
        p.append(k.box(G['cx']-.034,G['cx']+.034,y-.0125,y+.0125,1.0140,1.0250,'green',.002))
        p+=k.bush(.008,.0230,FR(G['cx'],y,G['cz']),R=.0125,fl=.0022)
        for s in(-1,1):p.append(k.hexb(.0042,TR(G['cx']+s*.0265,y,1.0248),'steel',.0035))
        p.append(k.oil(TR(G['cx'],y,G['cz']+.0175),.75))
    b.put(b.join(p),name='B.st.clampbr')
# ------------------------------------------------------------------------------------------------ differential
def diff(b,k):
    H,rv,re=G['H'],G['rv'],G['re'];zm0=G['zm']
    # walking beam (shared)
    n=14
    def w(y):
        a=abs(y)/.29;return .0235*(1-a)**1.0*1+.0092*a if a<1 else .0092
    side=[(w(y),y) for y in np.linspace(-.286,.286,2*n+1)]
    up=arc(0,H,.0118,math.radians(-38),math.radians(218),12);dn=arc(0,-H,.0118,math.radians(142),math.radians(398),12)
    o=side+up+[(-x,y) for x,y in side[::-1]]+dn
    ho=[circ(.0049,12),circ(.0041,10,0,H),circ(.0041,10,0,-H)]
    for s in(1,-1):
        q=[(-(w(.060)-.0062),.052),((w(.060)-.0062),.052),(w(.25)-.0062,.245),(-(w(.25)-.0062),.245)];q=rnd([(x,y*s) for x,y in q],[.008,.008,.003,.003],3);ho.append(q[::s])
    p=[k.pl(o,-.006,.006,'blued',ho,.0012)]
    p.append(k.ring(.0190,.0050,.0055,.0088,'brass',ID,24,.0008));p.append(k.ring(.0190,.0050,-.0088,-.0055,'brass',ID,24,.0008))
    p.append(k.zc(.0050,-.0335,.0262,'steel',seg=14))
    p.append(k.la([(0,0),(.0078,0),(.0078,.0018),(.0045,.0032),(0,.0034)],'brass',TR(0,0,.0245),16))
    p.append(k.la([(.0049,0),(.0080,0),(.0080,.0022),(.0049,.0022)],'brass',TR(0,0,-.0334),14))
    for s in(-1,1):
        p.append(k.zc(.0040,-.0186,.0085,'steel',0,s*H,12));p.append(k.ring(re,.0040,-.0174,-.0106,'steel',TR(0,s*H,0),20,.0006));p.append(k.dome(.0072,.0026,'brass',TR(0,s*H,.0058),14));p.append(k.zc(.0060,-.0192,-.0178,'brass',0,s*H,12,.0003))
        p.append(k.zc(.0062,-.0104,-.0058,'brass',0,s*H,14,.0004))
    # engraved centre line
    p.append(k.quads([tick(0,.262,.284,.0010),tick(0,-.284,-.262,.0010)],'gilt',TR(0,0,.00615)))
    beam=b.join(p)
    # V roller
    p=[k.la([(.0052,-.030),(.0146,-.030),(rv,-.0288),(rv,-.0192),(.0146,-.018),(.0052,-.018),(.0052,-.030)],'steel',ID,28),k.ring(.0098,.0052,-.0308,-.0172,'brass',ID,18,.0005)]
    for a in range(3):p.append(k.zc(.0014,-.0182,-.0174,'ruby',.0126*C_(a*TAU/3),.0126*S_(a*TAU/3),8,.0002))
    vr=b.join(p)
    for i in range(3):b.node(f'B.beam.{i}',beam);b.node(f'B.vr.{i}',vr)
    # V casting (shared, then pillars of different length)
    zv=zm0-rv*math.sqrt(2)
    def vcast():
        A=.108;Bz=zv+A;t=.0032*math.sqrt(2)
        o=[(-.131,1.6125),(-.131,1.440),(-.112,1.388),(-.056,1.352),(-.040,1.322),(-.040,1.2705),(.040,1.2705),(.040,1.322),(.056,1.352),(.100,1.388),(.119,1.440),(.119,1.6125),(.1055,1.6125),(.1035,1.540),(.1035,zv+.092-t),(.092,zv+.092-t),(0,zv-t),(-A,zv+A-t),(-.1190,zv+A-t+.002),(-.1190,1.6125)]
        r=[.003,.02,.02,.02,.012,.006,.006,.012,.02,.02,.02,.003,.002,.004,.003,0,0,.001,.002,.002]
        ho=[]
        for s in(-1,1):
            q=[(s*.018,1.352),(s*.048,1.374),(s*.084,1.402),(s*.092,1.430),(s*.066,1.4335),(s*.020,1.3865)];q=rnd(q,.006,3);ho.append(q[::s])
        p=[k.yp(o if False else rnd(o,r,3),0,.012,'brass',ho,.0010)]
        # hardened flanks
        for s,e in((1,.0905),(-1,A-.0005)):
            q=[(0,zv),(s*e,zv+e),(s*(e+.0),zv+e-t),(0,zv-t)];p.append(k.yp(q[::-s] if s<0 else q[::-1],-.0006,.0126,'steel',bev=.0003))
        # lining and foot bolts
        for s in(-1,1):p.append(k.hexb(.0062,FR(s*.024,0,1.300),'steel',.0045))
        # arms that carry the guide rods of the crosshead, rods and lock nuts (crosshead plane 38 mm in front of the plate's face)
        for z in(1.3430,1.6005):
            p.append(k.box(-.131,-.119,-.0455,.0118,z,z+.012,'brass',.0015));p.append(k.box(.1065,.1185,-.0455,.0118,z,z+.012,'brass',.0015))
            for x,xa in((-.112,-.125),(.112,.1125)):p.append(k.ring(.0078,.0039,0,.012,'brass',TR(x,-.038,z),18,.0008))
            for x in(-.112,.112):p.append(k.hexb(.0058,TR(x,-.038,z+.0118 if z>1.5 else z)@(ID if z>1.5 else RX(pi)),'steel',.0038))
        for x in(-.112,.112):p.append(k.zc(.0040,1.338,1.6175,'steel',x,-.038,14))
        # |difference| scale on the right hand side: 20 mm of lift per unit
        zz=zm0+.0
        p.append(k.box(.1235,.1415,-.0440,-.0410,zz-.030,zz+.110,'brass',.0010));p.append(k.box(.1250,.1400,-.0449,-.0438,zz-.026,zz+.106,'enamel',.0003))
        t=[];T=[]
        for j in range(0,42,2):
            z=zz+.02*j/10
            if z>zz+.101:continue
            t.append(htick(z,.1250,.1250+(.0072 if j%10==0 else (.0040)),.0006 if j%10 else .0010))
        p.append(k.quads(t,'black',FR(0,-.04495,0)))
        for j in range(0,5):p.append(k.text(str(j),.0085,'black',FR(.1362,-.0450,zz+.02*j)))
        for z in(1.3430,1.6005):p.append(k.box(.1180,.1330,-.0440,-.0350,z+.001,z+.011,'brass',.0010) if z<1.5 else k.box(.1180,.1300,-.0440,-.0350,z+.001,z+.011,'brass',.0010))
        p.append(k.box(.1275,.1335,-.0420,-.0380,1.348,zz-.028,'brass',.0006));p.append(k.box(.1240,.1300,-.0420,-.0380,zz+.108,1.606,'brass',.0006))
        return b.join(p)
    vc=vcast()
    for i in range(3):
        y=yK[i]+.018;b.put(vc,(xd[i],y,0),name=f'B.st.vcast.{i}')
        p=[]
        for s in(-1,1):
            x=xd[i]+s*.024
            if i<2:p.append(k.strut((x,y+.0115,1.300),(x,-.4795,1.300),.0075,'green',.0115))
            else:p.append(k.yc(.0110,y+.0115,-.4795,'green',x,1.300,16))
            p.append(k.hexb(.0060,YB(x,F.YR1+.0052,1.300),'steel',.004))
        b.put(b.join(p),name=f'B.st.vpil.{i}')
    # crosshead with its pulley stud
    for i in range(3):
        dy=G['yc']-yK[i]                                       # pulley plane relative to the beam plane
        hs=.00525;sl=.0965
        o=[(-.104,-.0065),(-.0980,-.0125),(.0980,-.0125),(.104,-.0065),(.104,.0065),(.0980,.0125),(.0105,.0145),(.0068,.026),(.0058,.0430),(-.0058,.0430),(-.0068,.026),(-.0105,.0145),(-.0980,.0125),(-.104,.0065)]
        p=[k.yp(rnd(o,[.003,.004,.004,.003,.003,.004,.006,.006,.001,.001,.006,.006,.004,.003],3),-.024,-.016,'gilt',[slot(-sl,0,sl,0,hs,8)],.0009)]
        p.append(k.yp(circ(.0098,22),-.0245,-.0155,'gilt',[circ(.0040,10)],.0009,z=.052))
        for s in(-1,1):p.append(k.la([(.00425,-.0150),(.0078,-.0150),(.0088,-.0140),(.0088,.0140),(.0078,.0150),(.00425,.0150),(.00425,-.0150)],'gilt',TR(s*.112,-.020,0),20));p.append(k.la([(.0042,.0149),(.0064,.0149),(.0064,.0162),(.0042,.0162)],'bronze',TR(s*.112,-.020,0),16))
        # stud with shoulder
        a=-.0160;e=dy
        p.append(k.yc(.0040,e-.0120,a+.008,'steel',0,.052,14))
        if e+.0070<-.0245:p.append(k.tu(.0039,.0068,-.0245-(e+.0066),'steel',FR(0,-.0245,.052),16))
        p.append(k.la([(0,0),(.0074,0),(.0074,.0020),(.0050,.0036),(0,.0038)],'brass',FR(0,e-.0078,.052),16))
        # pointer to the scale
        p.append(k.yp([(.1180,-.0030),(.1250,-.0016),(.1292,0),(.1250,.0016),(.1180,.0030)],-.0294,-.0278,'blued',bev=.0003));p.append(k.box(.112,.1195,-.0294,-.0240,-.0045,.0045,'gilt',.0008))
        b.node(f'B.xh.{i}',b.join(p))
    # pulleys (shared)
    pu=b.join(k.pulleyw(G['rp'],.0120,'brass',.0040))
    for i in range(3):
        for n in('mp','gr','gl'):b.node(f'B.{n}.{i}',pu)
    b.node('B.cp',pu)
    # lyre brackets on the cord rail, corner pulley bracket, anchor
    p=[];zr=1.3450;yb,yf=-.6795,-.6895
    def finger(x,xf,w=.0065):
        p.append(k.yp(link([(x,G['zg'],.0092),(xf,zr-.004,.0100)],.0052),yf,yb,'green',bev=.0012))
        p.append(k.yc(.0040,yf-.004,G['yc']+.0078,'steel',x,G['zg'],12));p.append(k.la([(0,0),(.0066,0),(.0066,.0018),(.0040,.0034),(0,.0036)],'brass',FR(x,yf-.0002,G['zg']),14))
        p.append(k.yc(.0062,yb-.001,G['yc']-.0066,'brass',x,G['zg'],14,.0003));p.append(k.la([(0,0),(.0070,0),(.0070,.0014),(0,.0020)],'brass',YB(x,G['yc']+.0064,G['zg']),14))
    for s in(-1,1):finger(s*G['gx'],s*.026)
    p.append(k.box(-.040,.040,-.7015,-.6795,zr-.0215,zr+.0015,'green',.003))
    for s in(-1,1):p.append(k.hexb(.0040,FR(s*.026,-.7013,zr-.010),'steel',.003))
    p.append(k.box(-.030,.030,-.7010,-.6900,1.3120,1.3260,'green',.001))
    ly=b.join(p);p=[]
    for i in range(3):
        b.put(ly,(xd[i],0,0),name=f'B.st.lyre.{i}')
        p+=k.label(('Q0 − K0','Q1 − K1','Q2 − P')[i],.066,.0125,FR(xd[i],-.7013,1.3345-.014),.0084)
    finger(G['cpx'],G['cpx']);p.append(k.box(G['cpx']-.016,G['cpx']+.016,-.7015,-.6795,zr-.0215,zr+.0015,'green',.003));p.append(k.hexb(.0040,FR(G['cpx'],-.7013,zr-.010),'steel',.003))
    # anchor with adjusting screw
    xa=G['xA'];za=G['zg']-G['rp']
    p.append(k.xp(rnd([(-.6995,1.343),(-.6795,1.343),(-.6500,za-.008),(-.6500,za+.010),(-.6700,za+.010),(-.6995,1.366)],.004,3),xa+.0085,xa+.0205,'green',bev=.0012));p.append(k.box(xa-.004,xa+.030,-.7015,-.6795,zr-.0215,zr+.0015,'green',.003))
    p.append(k.xc(.0034,xa+.002,xa+.0330,'steel',G['yc'],za,12));p.append(k.la([(0,-.004),(.0030,-.0035),(.0044,-.0010),(.0044,.0012),(.0030,.0040),(0,.0045)],'steel',AX(xa,G['yc'],za),14))
    p.append(k.knurl(.0095,.0055,18,'brass',AX(xa+.0208,G['yc'],za)));p.append(k.hexb(.0058,AX(xa+.0046,G['yc'],za),'brass',.0036))
    b.put(b.join(p),name='B.st.lyres')
