# D_frame.py : frame of station D: six trestles, columns, sill, girts, girder, end posts, roller studs, gauge post with the bar scales, bar tags.
from D_util import *
XVf=lambda G,v:G.X0+G.XP*v
ZHf=lambda G,h:G.Z0+G.ZP*h
def trestle(b,G):
    """cast end frame in the y-z plane, x relative to XF"""
    P=[];t=.0300
    out=[(-.2400,0),(-.1280,0),(-.1180,.0500),(-.0880,.1000),(-.0300,.1300),(.0600,.1400),(.1600,.1320),(.2300,.1060),(.2720,.0560),(.2820,0),(.3750,0),(.3750,.0200),(.3560,.0420),(.3480,.1400),(.3440,.3000),(.3470,.5400),(.3620,.5760),(.3620,.6250),(-.1320,.6250),(-.1320,.5800),(-.1240,.5450),(-.1420,.3000),(-.1760,.1300),(-.2120,.0460),(-.2400,.0220)]
    bo=[(.22+.0400*math.cos(a),.42+.0400*math.sin(a)) for a in [.72+(2*pi-1.44)*i/16 for i in range(17)]]
    op=[(-.1085,.2380),(-.1010,.3600),(-.0960,.5450),(-.0820,.5740),(.2780,.5740),(.3020,.5460),(.3020,.4840)]+bo+[(.3000,.3560),(.3020,.2700),(.2880,.2380)]
    lo=[(-.1900,.0500),(-.1700,.0900),(-.1530,.1400),(-.1380,.1400),(-.1480,.0900),(-.1650,.0500)]
    lo2=[(.3080,.0560),(.3060,.1400),(.3240,.1400),(.3280,.0560)]
    P.append(YZ(b,out,t,'green',holes=[op,circ(.22,.42,.0172,22),circ(G.YT,G.ZT,.0125,16),lo,lo2,caps((-.0500,.1800),(.0250,.1800),.0360,8),caps((.1250,.1800),(.2400,.1800),.0360,8)],bevel=.0030))
    # flanges : feet, top pad, ways
    for y0,y1 in((-.2500,-.1500),(.2820,.3820)):
        P.append(bx(b,-.0400,.0400,y0,y1,0,.0180,'green',.0045))
        for s in(-1,1):
            for y in(y0+.018,y1-.018):P.append(hexz(b,.0070,.0178,.0062,'blued',s*.0270,y))
    P.append(bx(b,-.0225,.0225,-.1340,.3640,.6090,.6252,'green',.0035))
    P.append(bx(b,-.0225,.0225,-.0660,.2420,.2290,.2400,'steel',.0020))
    P.append(bx(b,-.0225,.0225,-.1020,-.0700,.2900,.3500,'green',.004) if 0 else bx(b,-.0200,.0200,-.1120,-.0900,.2960,.3440,'green',.004))
    for s in(-1,1):P.append(bx(b,s*.0152-.0008,s*.0152+.0008,-.0950,.3300,.5980,.6010,'brass',.0004))
    # bearings
    P.append(ringx(b,.0320,.0170,-.0225,.0225,'green',y=.22,z=.42,seg=32,bevel=.0025));P.append(ringx(b,.0215,.0140,-.0245,.0245,'bronze',y=.22,z=.42,seg=28,bevel=.0008));P.append(ringx(b,.0160,.0082,-.0205,.0205,'bronze',y=G.YT,z=G.ZT,seg=24,bevel=.0008))
    P.append(lz(b,[(0,0),(.0055,0),(.0055,.005),(.0038,.008),(.0038,.012),(.0070,.0150),(.0076,.0220),(.0064,.0245),(0,.0250)],'brass',y=.22,z=.4505,seg=14))
    return b.join(P)
def column(b,G):
    """column above a trestle, x relative to XF"""
    P=[];z0,z1=.6252,4.0300
    hol=[];zz=.700
    segs=[(.720,1.140),(1.200,1.640),(1.780,2.220),(2.280,2.720),(2.860,3.240),(3.300,3.620),(3.760,3.960)]
    for a,c in segs:hol.append(caps((.1000,a+.030),(.1000,c-.030),.0520,10))
    hol.append(circ(G.YLS,G.ZLS,.0165,22))
    P.append(YZ(b,rect(.0580,z0,.1440,z1),.0130,'green',holes=hol,bevel=.0015))
    P.append(bx(b,-.0225,.0225,.0562,.0640,z0,z1,'green',.0025));P.append(bx(b,-.0225,.0225,.1370,.1448,z0,z1,'green',.0025))
    for s in(-1,1):P.append(bx(b,s*.0165-.0010,s*.0165+.0010,.1440,.1460,z0+.06,z1-.06,'brass',.0006))
    P.append(bx(b,-.0320,.0320,.0480,.1560,z0,z0+.0220,'green',.0040))
    for s in(-1,1):
        for y in(.0580,.1460):P.append(hexz(b,.0058,z0+.0218,.0052,'blued',s*.0240,y))
    P.append(ringx(b,.0255,.0160,-.0215,.0215,'green',y=G.YLS,z=G.ZLS,seg=28,bevel=.0020));P.append(ringx(b,.0180,.0101,-.0230,.0230,'bronze',y=G.YLS,z=G.ZLS,seg=24,bevel=.0006))
    P.append(bx(b,-.0320,.0320,.0420,.1520,z1-.0120,z1+.0005,'green',.0030))
    for a,c in segs[:-1]:P.append(bx(b,-.0240,.0240,.0550,.0580,c+.026,c+.034,'brass',.0010))
    return b.join(P)
def nameplate(b,x,z,w,text,size,pil=.030):
    """enamel plate on four brass pillars in front of the upper crosshead rail"""
    P=[];hw=w/2
    P+=[XZ(b,rrect(-hw,-.0245,hw,.0245,.007,4),.0033,'brass',y=-.0994,bevel=.0009,x=x,z=z),XZ(b,rrect(-hw+.008,-.0185,hw-.008,.0185,.004,4),.0016,'enamel',y=-.1014,bevel=.0004,x=x,z=z)]
    ln=[(x-hw+.0115,x+hw-.0115,z+s*.0150-.00045,z+s*.0150+.00045) for s in(-1,1)]+[(x+s*(hw-.0115)-.00045,x+s*(hw-.0115)+.00045,z-.0150,z+.0150) for s in(-1,1)]
    P.append(tabs(b,ln,-.1024,-.1021,'black'));P.append(txt(b,text,size,'black',x,-.10245,z-.0003,0,fit=w-.050,res=2,off=.0003))
    for s in(-1,1):
        P.append(cy(b,.0050,-.0980,-.0900,'brass',x=x+s*(hw-pil),z=z-.002,seg=14));P.append(cy(b,.0024,-.1024,-.1008,'blued',x=x+s*(hw-.0040),z=z,seg=8,bevel=.0004))
    return P
def build_frame(b,G):
    tr,co=trestle(b,G),column(b,G)
    for k,x in enumerate(G.XF):b.put(tr,(x,0,0),name=f'D.tre.{k}');b.put(co,(x,0,0),name=f'D.post.{k}')
    P=[]
    xl,xr=-.4100,5.2200
    # sill under the columns of the wall
    P.append(bx(b,xl,xr,.0120,.0760,.6100,.6285,'green',.0030));P.append(bx(b,xl,xr,.0462,.0580,.6275,.7000,'green',.0030));P.append(bx(b,xl,xr,.0462,.0700,.6900,.7020,'green',.0030))
    P.append(bx(b,xl+.004,xr-.004,.0108,.0126,.6170,.6215,'brass',.0008))
    # girts
    for z in(1.7100,2.7900):
        P.append(bx(b,-.2180,5.2180,.0462,.0560,z-.0300,z+.0300,'green',.0030));P.append(bx(b,-.2180,5.2180,.0462,.0720,z-.0050,z+.0050,'green',.0030))
    # girder
    P.append(bx(b,-.2550,5.2600,.0462,.0580,3.8960,4.0420,'green',.0030));P.append(bx(b,-.2550,5.2600,.0400,.1060,4.0300,4.0424,'green',.0030));P.append(bx(b,-.2550,5.2600,.0400,.0900,3.8930,3.9040,'green',.0030))
    P.append(bx(b,-.2530,5.2580,.0388,.0404,4.0340,4.0385,'brass',.0008));P.append(bx(b,-.2530,5.2580,.0388,.0404,3.8960,3.9005,'brass',.0008))
    # tie plates where the columns of the wall are screwed to the horizontals (visible hex heads)
    for v in range(G.NV):
        x=XVf(G,v)
        for z in(.640,3.915):P.append(hexy(b,.0046,.0180,.0040,'blued',x=x,z=z))
    P+=nameplate(b,2.500,.6105,.72,'THE  OUTPUT  LAYER  ·  288  LEVERS  ·  24  SUMS',.0300)
    P+=nameplate(b,.5270,.6105,.50,'CHANCE  ·  24  CAMS  ×  TEMPERATURE',.0300,.050)
    b.put(b.join(P),name='D.frame')
    # roller studs of the bars
    st=[]
    for dz in(G.RZL,G.RZU):st+=[cy(b,.0031,-.0080,.0200,'steel',z=dz,seg=12),cy(b,.0050,-.0102,-.0080,'blued',z=dz,seg=14,bevel=.0006),ly(b,[(0,.0080),(.0055,.0080),(.0055,.0140),(.0085,.0165),(.0085,.0182),(0,.0182)],'brass',z=dz,seg=14)]
    stud=b.join(st)
    for h in range(G.NH):
        for x in [G.XG]+[XVf(G,v) for v in G.RS]:b.put(stud,(x,0,ZHf(G,h)),name=f'D.stud.{h}.{x:.2f}')
    # gauge post with a scale for every bar
    P=[];x=G.XG;zb,zt=.6285,3.932
    def post(x,w,y0=.0180,y1=.0600,zb=zb,zt=zt):
        q=[bx(b,x-w,x+w,y0,y0+.0070,zb,zt,'green',.0020),bx(b,x-.0060,x+.0060,y0+.005,y1-.004,zb,zt,'green',.0010),bx(b,x-w,x+w,y1-.0060,y1,zb,zt,'green',.0020)]
        q+=[bx(b,x+s*(w-.0030)-.0009,x+s*(w-.0030)+.0009,y0-.0012,y0+.0010,zb+.02,zt-.02,'brass',.0006) for s in(-1,1)];return q
    P+=post(x,.0150)
    sc=[XZ(b,rrect(-.0400,.0130,.0400,.0465,.004,3),.0020,'brass',y=-.0125,bevel=.0006),XZ(b,rrect(-.0380,.0148,.0380,.0447,.003,3),.0020,'enamel',y=-.0142,bevel=.0005)]
    tk=[]
    for k in range(12):
        xx=-.0220+.004*k;tk.append((xx-.0004,xx+.0004,.0152,.0152+(.0105 if k%10==0 else .0085 if k%5==0 else .0055)))
    sc.append(tabs(b,tk,-.01535,-.0151,'black'))
    for xx,s in((-.0220,'0'),(-.0020,'½'),(.0180,'1')):sc.append(txt(b,s,.0105,'black',xx,-.0154,.0345,.0003))
    sc.append(txt(b,'y',.0105,'black',.0315,-.0154,.0285,.0003))
    for s in(-1,1):sc+=[cy(b,.0030,-.0120,.0190,'brass',x=s*.0330 if 0 else s*.0120,z=.0400,seg=12),cy(b,.0018,-.0160,-.0148,'blued',x=s*.0345,z=.0298,seg=8,bevel=.0004)]
    scm=b.join(sc)
    for h in range(G.NH):b.put(scm,(x,0,ZHf(G,h)),name=f'D.gsc.{h}')
    # left post with the outriggers of the rollers under C's pinions (stands on the floor)
    xl=G.XLP
    P+=post(xl,.0150,zb=.020);P.append(bx(b,xl-.0180,xl+.0300,.0040,.0740,0,.0200,'green',.0040))
    for s in(-1,1):P.append(hexz(b,.0055,.0198,.0050,'blued',xl+.0220,.0390+s*.0240))
    ot=[XZ(b,taper((xl,-.0250),(G.RX0,-.0280),.0170,.0095),.0048,'green',y=.0103,bevel=.0010,holes=[caps((xl-.030,-.0255),(xl-.095,-.0275),.0100,8)]),bx(b,xl-.0140,xl+.0140,.0120,.0190,-.0440,-.0080,'green',.0015),cy(b,.0040,.0072,.0084,'blued',x=xl-.005,z=-.0345,seg=12,bevel=.0003),cy(b,.0040,.0072,.0084,'blued',x=xl+.004,z=-.0175,seg=12,bevel=.0003),
        cy(b,.0031,-.0080,.0090,'steel',x=G.RX0,z=-.028,seg=12),cy(b,.0052,-.0102,-.0080,'blued',x=G.RX0,z=-.028,seg=14,bevel=.0006)]
    otm=b.join(ot)
    for h in range(G.NH):b.put(otm,(0,0,ZHf(G,h)),name=f'D.otr.{h}')
    for z0 in(1.71,2.79):P.append(bx(b,xl-.012,G.XG+.012,.0462,.0545,z0-.022,z0+.022,'green',.0025))
    P.append(bx(b,xl-.0150,-.2400,.0465,.0575,3.8600,3.9300,'green',.0030))
    # right post with the bushes of the bars' tail rods
    xr=G.XRP;P+=post(xr,.0150)
    bu=[bx(b,xr-.0105,xr+.0105,.0086,.0190,-.0175,.0045,'green',.0020),ringx(b,.0115,.0062,xr-.0125,xr+.0125,'bronze',z=-.0065,seg=22,bevel=.0008)]
    bum=b.join(bu)
    for h in range(G.NH):b.put(bum,(0,0,ZHf(G,h)),name=f'D.bush.{h}')
    b.put(b.join(P),name='D.posts')
    # tags on the bars
    rom=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII']
    sh=[XZ(b,[(G.XG-.0248,.0016),(G.XG-.0192,.0016),(G.XG-.0214,.0150),(G.XG-.0217,.0232),(G.XG-.0223,.0232),(G.XG-.0226,.0150)],.0014,'blued',y=-.0168,bevel=.0003),
        bx(b,G.XG-.0250,G.XG-.0190,-.0176,-.0050,.0012,.0062,'brass',.0008),bx(b,-.2310,-.2130,-.0066,-.0046,-.0030,.0074,'brass',.0006)]
    for h in range(G.NH):
        c=f'c{h}'
        P=list(sh)+[ly(b,[(0,-.0052),(.0120,-.0052),(.0145,-.0060),(.0145,-.0078),(.0132,-.0086),(0,-.0086)][::1],'brass',x=-.2950,z=-.0065,seg=26),ly(b,[(0,-.0102),(.0118,-.0100),(.0121,-.0084),(0,-.0084)],'enamel',x=-.2950,z=-.0065,seg=26)]
        P.append(txt(b,rom[h],.0125 if len(rom[h])<4 else .0090,'black',-.2950,-.0106,-.0065,.0004))
        for xx in(-.3250,-.2650):
            P.append(bx(b,xx-.0050,xx+.0050,-.0066,.0066,G.BBOT-.0014,G.BTOP+.0014,c,.0010))
        b.node(f'D.btag.{h}',b.join(P))
