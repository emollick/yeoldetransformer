"""Words, numbers and labels over the finished pictures.
   O=Over(); O.draw(F,t)      F: 1080 x 1920 x 3, float32, 0..1, red first; changed in place
   python over.py OUT "ID@T,ID@T"      tries it on test pictures (EX_STILLS = folder with ID_time.jpg)
Every number comes from the machine itself (kin.mjs) at the time of the picture, or from data/*.json, where it was counted."""
import os,re,sys,math,json
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from shotlib import Shots,place,X,FPS,W,H,ev
from tempo import BEAT,snap
TL=json.load(open(X+'/data/tl.json'));LN={l['id']:l for l in TL['lines']};norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
def w(k,word,n=1,end=0):
    for x in LN[k]['words']:
        if norm(x[0])==norm(word):
            n-=1
            if n==0:return x[2 if end else 1]
    raise KeyError((k,word))
a=lambda k:LN[k]['t0'];b=lambda k:LN[k]['t1']
VOC="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split()
CREAM=(.965,.93,.86);DIM=(.80,.75,.66);GOLD=(1.,.79,.43);BRASS=(.86,.69,.40);WHITE=(1.,1.,1.);COOL=(.56,.82,1.)
FN=dict(o='OldStandard-Regular.ttf',ob='OldStandard-Bold.ttf',oi='OldStandard-Italic.ttf',i='Inter-Medium.otf',ir='Inter-Regular.otf',is_='Inter-SemiBold.otf')
sm=lambda x:0. if x<=0 else 1. if x>=1 else x*x*(3-2*x)
def fade(t,t0,t1,fi=.35,fo=.30):
    "0..1: comes at t0, is gone at t1"
    return min(sm((t-t0)/fi) if fi else float(t>=t0),sm((t1-t)/fo) if fo else float(t<t1))
def num(v,d=2,plus=0):
    s=f'{abs(v):.{d}f}';z=float(s)==0
    return ('' if z else '\u2212' if v<0 else '+' if plus else '')+s
SS=3;_f={};_t={}
def font(n,s):
    k=(n,round(s*SS*4)/4)
    if k not in _f:_f[k]=ImageFont.truetype(X+'/fonts/'+FN[n],k[1])
    return _f[k]
class Sp:
    "a drawn thing with its shadow: A = colour (already multiplied) and cover at three times the size, S = shadow at the real size; ox, oy = where its own point lies"
    def __init__(s,A,ox,oy,wd,shadow=1.,m=30):
        s.wd=wd;s.ox,s.oy=ox,oy;s.A=cv2.blur(A,(SS,SS));s.S=None;s.m=m
        if shadow:
            c=cv2.resize(A[...,3],(A.shape[1]//SS,A.shape[0]//SS),interpolation=cv2.INTER_AREA);c=cv2.copyMakeBorder(c,m,m,m,m,cv2.BORDER_CONSTANT,value=0)
            s.S=np.clip(np.clip(cv2.GaussianBlur(c,(0,0),6.5)*1.5,0,1)*.62+cv2.GaussianBlur(c,(0,0),1.7)*.55,0,.88)*shadow
def text(parts,size,font_='o',col=CREAM,track=0.,shadow=1.):
    "parts: a string or [(string, font, colour, size factor), ...] on one line"
    key=(str(parts),size,font_,col,track,shadow)
    if key in _t:return _t[key]
    if isinstance(parts,str):parts=[(parts,)]
    P=[(p[0],p[1] if len(p)>1 and p[1] else font_,p[2] if len(p)>2 and p[2] else col,p[3] if len(p)>3 else 1.) for p in parts]
    wd=0.;L=[]
    for s_,fn,c,k in P:
        f=font(fn,size*k);tr=track*size*k*SS
        if tr:
            for ch in s_:L.append((wd,ch,f,c));wd+=f.getlength(ch)+tr
        else:L.append((wd,s_,f,c));wd+=f.getlength(s_)
    pad=int(8*SS);hgt=int(size*1.75*SS)+2*pad;hgt+=(-hgt)%SS;ww=int(wd)+2*pad+int(size*.5*SS);ww+=(-ww)%SS;base=pad+int(size*1.25*SS);base-=base%SS
    A=np.zeros((hgt,ww,4),np.float32)
    for x,s_,f,c in L:
        im=Image.new('L',(ww,hgt),0);ImageDraw.Draw(im).text((pad+x,base),s_,font=f,fill=255,anchor='ls');m=np.asarray(im,np.float32)/255
        for i in range(3):A[...,i]=A[...,i]*(1-m)+c[i]*m
        A[...,3]=A[...,3]*(1-m)+m
    if len(_t)>4000:_t.clear()
    r=_t[key]=Sp(A,pad/SS,base/SS,wd/SS,shadow);return r
def put(F,s,x,y,al=1.,ax=0.,k=1.):
    "x, y: where the start of its line comes (ax .5: middle, 1: end); k: size"
    if al<=.004:return
    x-=s.wd*ax*k
    if s.S is not None:
        m=s.m;x0,y0=x-(s.ox+m)*k,y-(s.oy+m)*k;blit(F,s.S,x0,y0,1./k,al,shadow=1)
    blit(F,s.A,x-s.ox*k,y-s.oy*k,SS/k,al)
def blit(F,A,x0,y0,sc,al,shadow=0):
    "A lies with its corner at x0,y0; sc: dots of A for a dot of the picture"
    h,w_=A.shape[:2];X0,Y0=math.floor(x0),math.floor(y0);X1,Y1=math.ceil(x0+w_/sc)+1,math.ceil(y0+h/sc)+1
    a0,b0,a1,b1=max(0,X0),max(0,Y0),min(F.shape[1],X1),min(F.shape[0],Y1)
    if a1<=a0 or b1<=b0:return
    M=np.array([[sc,0,(a0-x0+.5)*sc-.5],[0,sc,(b0-y0+.5)*sc-.5]],np.float64)
    R=cv2.warpAffine(A,M,(a1-a0,b1-b0),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    G=F[b0:b1,a0:a1]
    if shadow:G*=1-(R*al)[...,None]
    else:G*=1-R[...,3:]*al;G+=R[...,:3]*al
def shape(F,x0,y0,x1,y1,dist,wd,col,al,soft=1.):
    "everything nearer than wd/2 to a line; dist(X,Y) gives the distance"
    a0,b0,a1,b1=max(0,int(x0-3)),max(0,int(y0-3)),min(F.shape[1],int(x1+4)),min(F.shape[0],int(y1+4))
    if a1<=a0 or b1<=b0 or al<=.004:return
    yy,xx=np.mgrid[b0:b1,a0:a1].astype(np.float32);m=np.clip((wd/2-dist(xx,yy))/soft+.5,0,1)*al;G=F[b0:b1,a0:a1];m=m[...,None];G*=1-m;G+=m*np.array(col,np.float32)
def line(F,p,q,wd=1.7,col=CREAM,al=.9,shadow=.55,dash=None):
    (x0,y0),(x1,y1)=p,q;L=math.hypot(x1-x0,y1-y0)
    if L<.5:return
    ux,uy=(x1-x0)/L,(y1-y0)/L
    def d(xx,yy):
        s=(xx-x0)*ux+(yy-y0)*uy;n=np.abs((xx-x0)*uy-(yy-y0)*ux)
        e=np.maximum(np.maximum(-s,s-L),0)
        if dash:g=np.mod(s,dash[0]+dash[1]);e=np.maximum(e,np.where(g>dash[0],np.minimum(g-dash[0],dash[0]+dash[1]-g),0))
        return np.hypot(n,e)
    bx=(min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1))
    if shadow:shape(F,bx[0]-6,bx[1]-6,bx[2]+6,bx[3]+6,d,wd+3.,(0,0,0),al*shadow,5.)
    shape(F,bx[0]-2,bx[1]-2,bx[2]+2,bx[3]+2,d,wd,col,al)
def ring(F,x,y,r=5.,wd=1.8,col=CREAM,al=.95,shadow=.5):
    d=lambda xx,yy:np.abs(np.hypot(xx-x,yy-y)-r)
    if shadow:shape(F,x-r-6,y-r-6,x+r+6,y+r+6,d,wd+3,(0,0,0),al*shadow,5.)
    shape(F,x-r-2,y-r-2,x+r+2,y+r+2,d,wd,col,al)
def dot(F,x,y,r=3.,col=CREAM,al=1.):shape(F,x-r-2,y-r-2,x+r+2,y+r+2,lambda xx,yy:np.hypot(xx-x,yy-y),2*r,col,al)
def box(F,x0,y0,x1,y1,col,al,r=0.):
    "a filled rectangle with round corners"
    cx,cy,hx,hy=(x0+x1)/2,(y0+y1)/2,(x1-x0)/2-r,(y1-y0)/2-r
    shape(F,x0-1,y0-1,x1+1,y1+1,lambda xx,yy:np.hypot(np.maximum(np.abs(xx-cx)-hx,0),np.maximum(np.abs(yy-cy)-hy,0))+np.minimum(np.maximum(np.abs(xx-cx)-hx,np.abs(yy-cy)-hy),0),2*r,col,al)
def shade(F,x0,y0,x1,y1,al,soft=90.):
    "the picture gets darker behind writing: a soft patch"
    if al<=.004:return
    a0,b0,a1,b1=max(0,int(x0-soft)),max(0,int(y0-soft)),min(F.shape[1],int(x1+soft)),min(F.shape[0],int(y1+soft))
    if a1<=a0 or b1<=b0:return
    g=lambda n0,n1,p,q:(lambda v:v*v*(3-2*v))(np.clip((np.minimum(np.arange(n0,n1)-(p-soft),(q+soft)-np.arange(n0,n1)))/(2*soft) if q-p<2*soft and False else np.minimum(np.arange(n0,n1)-(p-soft),(q+soft)-np.arange(n0,n1))/soft,0,1)).astype(np.float32)
    F[b0:b1,a0:a1]*=1-al*(g(b0,b1,y0,y1)[:,None]*g(a0,a1,x0,x1)[None,:])[...,None]
def topshade(F,al,y0=90,y1=300):
    y=np.arange(0,y1,dtype=np.float32);v=np.clip((y1-y)/(y1-y0),0,1);F[:y1]*=(1-al*v*v*(3-2*v))[:,None,None]
# ---------------------------------------------------------------- the tablets as small plates
_m={}
def model(n):
    "the numbers of the words: main, nomoon, or after so many rounds (r0, r15, ...)"
    if n not in _m:
        if n in('main','nomoon'):_m[n]=json.load(open(X+'/am/'+dict(main='model.json',nomoon='model_nomoon.json')[n]))
        else:
            v=np.fromfile(X+'/data/rounds.i16',np.int16).reshape(-1,732)[int(n[1:])]/16384.;i=0;m={}
            for k,h_,q in(('K',24,2),('Q',24,3),('V',24,4),('R',24,4)):m[k]=v[i:i+h_*q].reshape(h_,q).tolist();i+=h_*q
            _m[n]=m
    return _m[n]
def edges(m,v):
    "outline of a tablet, in metres: x to the right, z up"
    t=list(m['K'][v])+list(m['V'][v]);d=list(m['Q'][v])+list(m['R'][v]);p=[]
    for i,e in enumerate(t):z=.10+.025*max(-1.2,min(1.2,e));p+=[(-.105+.035*i,z),(-.105+.035*(i+1),z)]
    for i,e in reversed(list(enumerate(d))):z=-.10+.025*max(-1.2,min(1.2,e));p+=[(-.105+.03*(i+1),z),(-.105+.03*i,z)]
    return p
_p={}
def plate(mn,v,px,hot=0):
    "a small plate, px dots wide; hot: the bright one that is laid over it when it has just dropped"
    k=(mn,v,round(px,2),hot)
    if k in _p:return _p[k]
    s=px/.21*SS;m=26*SS;hw,hh=int(px*SS/2)+m,int(px*SS*.62)+m;hw+=(-hw)%SS;hh+=(-hh)%SS;P=[(hw+x*s,hh-z*s) for x,z in edges(model(mn),v)];im=Image.new('L',(2*hw,2*hh),0);D=ImageDraw.Draw(im);D.polygon(P,fill=255);fill=np.asarray(im,np.float32)/255
    im=Image.new('L',(2*hw,2*hh),0);D=ImageDraw.Draw(im);D.line(P+[P[0],P[1]],fill=255,width=int(1.7*SS),joint='curve');ol=np.asarray(im,np.float32)/255
    f0=25.*px/108;wd=font('ob',f0).getlength(VOC[v])/SS;f=min(f0,f0*(.88*px)/wd);im=Image.new('L',(2*hw,2*hh),0);ImageDraw.Draw(im).text((hw,hh+f*.33*SS),VOC[v],font=font('ob',f),fill=255,anchor='ms');tx=np.asarray(im,np.float32)/255
    A=np.zeros((2*hh,2*hw,4),np.float32)
    def over(c,mk):
        for i in range(3):A[...,i]=A[...,i]*(1-mk)+c[i]*mk
        A[...,3]=A[...,3]*(1-mk)+mk
    if hot==2:over((1.,.80,.42),np.clip(cv2.dilate(ol,np.ones((4,4)))*1.1,0,1))
    elif hot:
        g=np.clip(cv2.GaussianBlur(fill,(0,0),7*SS)*1.1,0,1)
        for i in range(3):A[...,i]=np.array((1.,.66,.25))[i]*g*.55
        over((.60,.375,.105),fill*.94);over((1.,.87,.58),ol);over((1.,.975,.92),tx)
    else:over((.075,.055,.032),fill*.74);over(BRASS,ol*.95);over(CREAM,tx)
    r=_p[k]=Sp(A,hw/SS,hh/SS,0.,0. if hot else .8);return r
def gapplate(px):
    k=('gap',round(px,2))
    if k in _p:return _p[k]
    m=20*SS;hw,hh=int(px*SS/2)+m,int(px*SS*.5)+m;hw+=(-hw)%SS;hh+=(-hh)%SS;im=Image.new('L',(2*hw,2*hh),0);D=ImageDraw.Draw(im);x0,y0,x1,y1=hw-px*SS/2,hh-px*SS*.48,hw+px*SS/2,hh+px*SS*.48;d=7*SS
    for(p,q)in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
        L=math.hypot(q[0]-p[0],q[1]-p[1]);n=round(L/(1.75*d));u=L/(n+.57)
        for i in range(n+1):f0,f1=i*u/L,min(1.,(i*u+u*.57)/L);D.line((p[0]+(q[0]-p[0])*f0,p[1]+(q[1]-p[1])*f0,p[0]+(q[0]-p[0])*f1,p[1]+(q[1]-p[1])*f1),fill=255,width=int(1.6*SS))
    o=np.asarray(im,np.float32)/255;A=np.zeros((2*hh,2*hw,4),np.float32)
    for i in range(3):A[...,i]=BRASS[i]*o*.9
    A[...,3]=o*.9;r=_p[k]=Sp(A,hw/SS,hh/SS,0.,.6);return r
TABS=dict(r0='r0',r15='r15',r30='r30',r100='r100',moon='nomoon')                   # which plates belong to a question of kin.mjs
STY=92.                                                                            # height of the middle of the strip
class Strip:
    "the words that are in the ring, in the order in which they went in"
    #      shots, places in all, what else.  cin, cout: goes on from the strip before, or into the one after it, without a gap
    G=[(('02g','02h','02i'),13,dict(next=1)),(('06c','06d','06e','06f','06g','06h','06i','06j','06k'),13,dict(cout=1,k0=1)),(('07a','07b'),13,dict(new=1,cin=1)),(('07e',),13,dict(bars=1)),(('07i',),13,dict(bars=1)),
       (('07l',),13,{}),(('07m',),13,{}),(('08m','08n','08o'),13,{}),(('09h',),13,{}),(('10d','10e','10f'),16,dict(empty=1)),(('10p',),16,{}),(('10r',),13,{}),(('10t',),13,{}),
       (('11f','11g'),13,{}),(('11h',),13,dict(new=1)),(('11j',),13,dict(mark=3)),(('11m',),13,{}),(('11w','11x'),14,{}),(('13c',),13,{})]
    def __init__(s,S):
        s.S=S;s.by={}
        for ids,n,o in s.G:
            for i,k in enumerate(ids):s.by[k]=(ids,n,o)
        s.ev={}
    def words(s,q,t):
        x=s.S.kin(q,t)['x'];L=list(x['ctx'])
        if x['t']>=x['arrive']+.20 and not(q['kin']['s']=='gap' and x['cyc']==2 and len(L)==2 and x['ch']==0):L.append(x['ch'])
        elif x['t']>=x['arrive']+.20:L.append(None)
        return L,x
    def events(s,q):
        "when a word came in this shot: {number of the word: film time}"
        if q['id'] not in s.ev:
            E={};n0=None
            for i in range(round((q['t1']-q['t0'])*FPS)):
                t=q['t0']+(i+.5)/FPS;L,_=s.words(q,t);n=len(L)
                if n0 is not None and n>n0:
                    for j in range(n0,n):E[j]=t
                n0=n
            s.ev[q['id']]=E
        return s.ev[q['id']]
    def geo(s,n):
        g=34. if n<16 else 26.;p=min(121.,(1920-2*70-g)/n);x0=(1920-(p*n+g))/2+p/2
        return p,lambda i:x0+i*p+(g if i>=5 else 0.)
    def draw(s,F,q,t):
        if q['id'] not in s.by:return
        ids,n,o=s.by[q['id']];first,last=s.S.by[ids[0]],s.S.by[ids[-1]];al=fade(t,first['t0']+.04,last['t1']+.02,.3,.06);L,x=s.words(q,t);E=s.events(q)
        if o.get('cin'):al=fade(t,first['t0']-1.,last['t1']+.02,.3,.06)
        if o.get('cout'):al=fade(t,first['t0']+.04,last['t1']+1.,.3,.06)
        if not L and not o.get('empty'):return
        k0=1.
        if o.get('k0') and q['id']==ids[0]:k0=sm((t-min(s.events(first).values())+.15)/.4)
        bars=o.get('bars');topshade(F,(.80 if bars else .66)*al*k0,130 if bars else 80,400 if bars else 270);p,X_=s.geo(n);px=p*108/121.;mn=TABS.get(q['kin']['s'],'main')
        if o.get('empty'):
            for i in range(len(L),n):line(F,(X_(i)-px*.36,STY+px*.40),(X_(i)+px*.36,STY+px*.40),1.5,BRASS,.55*al,0)
        for i,v in enumerate(L):
            u=t-E.get(i,-99.);k=sm(u/.20) if i in E else 1.;y=STY-22*(1-k);A=al*k
            if v is None:put(F,gapplate(px),X_(i),STY,al*(sm(u/.3) if i in E else 1.));continue
            put(F,plate(mn,v,px),X_(i),y,A)
            g=0. if i not in E else max(0.,1-max(0.,u-.45)/.9)**1.6
            if o.get('mark')==i:g=max(g,sm((t-w('11d','hot',2)+.1)/.35))
            if g>.004:put(F,plate(mn,v,px,1),X_(i),y,A*g)
        if o.get('next'):                                                         # the place for the word that comes next, empty until it lands
            i=11
            if len(L)<=i:put(F,gapplate(px),X_(i),STY,al*(.55+.45*math.sin(2*math.pi*(t-first['t0'])/BEAT/2)**2))
        if bars:s.bars(F,q,t,x,L,X_,px,al)
        elif not o.get('new'):s.rows(F,t,L,E,X_,px,al)
        if o.get('new') or bars:
            i=len(L)-1;t0=w('11d','the')-.15 if q['id']=='11h' else w('07a','newest')-.1;kk=al*(sm((t-t0)/.4) if o.get('new') else 1.);put(F,plate(mn,L[i],px,2),X_(i),STY,kk);put(F,text('the newest word',24,'oi',GOLD),X_(i),STY+px*.62+13+25,kk,.5)
        if ids[0]=='07a':                                                         # it looks back at the other words
            s.rows(F,t,L,E,X_,px,al*(1-sm((t-w('07a','newest')+.1)/.3)));k=sm((t-w('07a','looks')+.15)/.9);y=STY+px*.62+15;x0,x1=X_(len(L)-1)-px*.5-46,X_(0)-px*.30;xe=x0+(x1-x0)*k
            if k>.01:
                line(F,(x0,y),(xe,y),2.6,GOLD,.9*al,.5);line(F,(xe,y),(xe+15,y-8),2.6,GOLD,.9*al,.4);line(F,(xe,y),(xe+15,y+8),2.6,GOLD,.9*al,.4)
                for i in range(len(L)-1):line(F,(X_(i),y),(X_(i),y-10),2.2,GOLD,.9*al*sm((X_(i)-xe+10)/30),.4)
    def rows(s,F,t,L,E,X_,px,al):
        "a line under the question and one under the answer"
        y=STY+px*.62+13
        for i0,i1,tx in((0,min(5,len(L)),'the question'),(5,len(L),'the answer')):
            if i1<=i0:continue
            r=X_(i1-1)+px/2;kk=al
            if (i1-1) in E:u=t-E[i1-1];r=(X_(i1-2)+px/2 if i1-1>i0 else X_(i0)-px/2)*(1-sm(u/.25))+r*sm(u/.25)
            if i0==5 and 5 in E:kk*=sm((t-E[5])/.4)
            if i0==0 and 0 in E:kk*=sm((t-E[0])/.4)
            line(F,(X_(i0)-px/2+2,y),(r-2,y),1.5,BRASS,.8*kk,.4);put(F,text(tx,23,'oi',DIM),X_(i0)-px/2+2,y+25,kk)
    def bars(s,F,q,t,x,L,X_,px,al):
        "how much of every word is let in: the brightness of its lamp"
        y=STY+px*.60+10;Wt=x['w']
        for i,v in enumerate(L):
            if i==len(L)-1:continue
            e=Wt[i]
            if e<.004:continue
            h=150*e;box(F,X_(i)-17,y,X_(i)+17,y+max(2.,h),GOLD,.92*al,2.);put(F,text(num(e),25,'i',CREAM),X_(i),y+h+31,al*min(1.,.35+e*12),.5)
# ---------------------------------------------------------------- terms and big numbers, lower left
def panel(F,x0,y0,x1,y1,al):
    "a dark plate with a brass edge, as in the strip: for writing over bright pictures"
    if al<=.004:return
    shape(F,x0-26,y0-26,x1+26,y1+26,lambda xx,yy:np.hypot(np.maximum(np.maximum(x0-xx,xx-x1),0),np.maximum(np.maximum(y0-yy,yy-y1),0)),2.,(0,0,0),.40*al,26.)
    box(F,x0,y0,x1,y1,(.075,.055,.032),.80*al)
    for p,q in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):line(F,p,q,1.7,BRASS,.95*al,0)
CARDS=[]
class Term:
    """the card for a term, the same for every one: the term, what it is in plain words, and under a thin line how many of it this machine has and how many GPT-3 has.
    here, big: (number, unit).  tr: when the numbers come, if later than the term"""
    def __init__(s,t0,t1,name,words,here=None,big=None,tr=None,x=84,yb=1000,lh='here',lb='GPT-3',fo=.25):
        s.t0,s.t1,s.x,s.tr,s.fo=t0,t1,x,tr,fo;s.N=text(name,50,'o',GOLD);s.W_=[text(q,27,'ir',CREAM) for q in ([words] if isinstance(words,str) else words)];s.R=[]
        for l,v in((lh,here),(lb,big)):
            if v:s.R.append((text(l,25,'oi',DIM),text([(v[0],'i',CREAM)]+([(' '+v[1],'ir',CREAM,.80)] if v[1] else []),32,'i')))
        s.rw=sum(a_.wd+12+b_.wd for a_,b_ in s.R)+54*(len(s.R)-1) if s.R else 0;s.wd=max([s.N.wd,s.rw]+[q.wd for q in s.W_]);s.h0=60+38*len(s.W_)+24;s.hr=64 if s.R else 0;s.y=yb-s.h0-s.hr
        CARDS.append(s)
    def draw(s,F,t):
        al=fade(t,s.t0,s.t1,.4,s.fo)
        if al<=0:return
        g=(sm((t-s.tr)/.35) if s.tr is not None else 1.) if s.R else 0.;x,y=s.x+30,s.y;y1=y+s.h0+s.hr*g;panel(F,s.x,y,s.x+s.wd+60,y1,al);put(F,s.N,x-2,y+58,al)
        for i,q in enumerate(s.W_):put(F,q,x,y+58+42+38*i,al*sm((t-s.t0-.15)/.35))
        if g>0:
            k=al*(g if s.tr is not None else sm((t-s.t0-.3)/.35))*sm((g-.3)/.7);yy=y+s.h0+s.hr-23;line(F,(x,y+s.h0+1),(x+s.wd,y+s.h0+1),1.4,BRASS,.65*k,0)
            for a_,b_ in s.R:put(F,a_,x,yy,k);put(F,b_,x+a_.wd+12,yy,k);x+=a_.wd+12+b_.wd+54
class Lines:
    "numbers on a plate of the same kind, one line after another: [(time, number, words), ...]; a line that begins with '=' stands under a thin line"
    def __init__(s,t1,L,x=84,yb=1000,fo=.25,size=46):
        s.t0=L[0][0];s.t1,s.x,s.fo=t1,x,fo;s.L=[];s.sz=size;y=0
        for t,n,q in L:
            eq=n.startswith('=');n=n.lstrip('=');s.L.append((t,text(n,size,'i',GOLD if eq or len(L)==1 else CREAM),[text(z,27,'ir',CREAM) for z in ([q] if isinstance(q,str) else q)],y,eq));y+=66+(14 if eq else 0)
        s.nw=max(a_[1].wd for a_ in s.L);s.wd=s.nw+18+max(z.wd for a_ in s.L for z in a_[2]);s.y=yb-y-26;s.x=x;CARDS.append(s)
    def draw(s,F,t):
        al=fade(t,s.t0,s.t1,.4,s.fo)
        if al<=0:return
        h=0.
        for i,(t0,_,_,y,eq) in enumerate(s.L):h+=(66+14*eq)*(1. if i==0 else sm((t-t0)/.3))
        x=s.x+30;panel(F,s.x,s.y,s.x+s.wd+60,s.y+h+26,al)
        for i,(t0,n,q,y,eq) in enumerate(s.L):
            k=al*(1. if i==0 else sm((t-t0-.08)/.3));yy=s.y+y+59+14*eq
            if k<=0:continue
            if eq:line(F,(x,yy-54),(x+s.wd,yy-54),1.4,BRASS,.65*k,0)
            put(F,n,x+s.nw,yy,k,1);[put(F,z,x+s.nw+18,yy-(0 if len(q)==1 else 20-32*j),k) for j,z in enumerate(q)]
# ---------------------------------------------------------------- labels at the parts
def tag(F,P,Q,name,val,al,ax=0,vs=36,ns=25,dotr=5.,gold=0,line_=1,nf='oi'):
    "a small ring at the part P, a line to Q, there the name (small, slanted) and the number under it; ax 0: writing to the right of Q, 1: to the left"
    if al<=.004 or P is None:return
    d=math.hypot(Q[0]-P[0],Q[1]-P[1]);u=((Q[0]-P[0])/d,(Q[1]-P[1])/d) if d>1 else (1,0)
    if line_ and d>dotr+4:line(F,(P[0]+u[0]*dotr,P[1]+u[1]*dotr),Q,1.7,CREAM,.85*al);ring(F,P[0],P[1],dotr,1.8,CREAM,.95*al)
    x=Q[0]+(12 if ax==0 else -12 if ax==1 else 0);y=Q[1]
    if name and val:put(F,text(name,ns,nf,DIM if nf=='oi' else CREAM),x,y-6,al,ax);put(F,text(val,vs,'i',GOLD if gold else CREAM),x,y+vs*.82,al,ax)
    elif name:put(F,text(name,ns,'oi',CREAM),x,y+ns*.32,al,ax)
    elif val:put(F,text(val,vs,'i',GOLD if gold else CREAM),x,y+vs*.36,al,ax)
P2=lambda c,p:(lambda r:None if r is None else (r[0],r[1]))(c.px(p))
def bracket(F,x0,x1,y,h,al,col=CREAM):
    "a flat bracket: from x0 to x1 at height y, its ends point h down (h < 0: up)"
    line(F,(x0,y+h),(x0,y),1.7,col,al,.4);line(F,(x0,y),(x1,y),1.7,col,al,.4);line(F,(x1,y),(x1,y+h),1.7,col,al,.4)
def group(v,sep='\u2009,'):return f'{int(v):,}'
LAB={}
def lab(*ids):
    def r(f):
        for i in ids:LAB[i]=f
        return f
    return r
class Q_:
    "all that a label needs to know at one moment"
    def __init__(s,S,q,t):
        s.q,s.t=q,t;s.t0,s.t1=q['t0'],q['t1'];s.S=S
        if q.get('field'):return
        s.fr=S.kin(q,t);s.x=s.fr['x'];s.n=s.fr['nodes'];s.c=S.cam(q,t,s.n)
    def f(s,t0,fi=.3,fo=.12,t1=None):return fade(s.t,t0,t1 if t1 is not None else s.t1,fi,fo)
    def p(s,v):return P2(s.c,v)
def spec(q,kind):return (q.get('p') or {}).get(kind)
def poly(F,P,wd=4.6,col=GOLD,al=1.,shadow=.80):
    "one line through several points of the picture, drawn in one go so that its corners don't show"
    if al<=.004 or len(P)<2:return
    h,w_=F.shape[:2];x=[p[0] for p in P];y=[p[1] for p in P];a0,b0,a1,b1=max(0,int(min(x)-14)),max(0,int(min(y)-14)),min(w_,int(max(x)+15)),min(h,int(max(y)+15))
    if a1<=a0 or b1<=b0:return
    M=np.zeros((b1-b0,a1-a0),np.float32);S=np.zeros_like(M)
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        L=math.hypot(x1-x0,y1-y0)
        if L<.05:continue
        ux,uy=(x1-x0)/L,(y1-y0)/L;n=max(1,math.ceil(L/160))
        for i in range(n):
            s0,s1=L*i/n,L*(i+1)/n;c0,d0,c1,d1=x0+ux*s0,y0+uy*s0,x0+ux*s1,y0+uy*s1;p,q,r,t=max(a0,int(min(c0,c1)-12)),max(b0,int(min(d0,d1)-12)),min(a1,int(max(c0,c1)+13)),min(b1,int(max(d0,d1)+13))
            if r<=p or t<=q:continue
            yy,xx=np.mgrid[q:t,p:r].astype(np.float32);s=np.clip((xx-x0)*ux+(yy-y0)*uy,s0,s1);d=np.hypot(xx-x0-s*ux,yy-y0-s*uy);m=M[q-b0:t-b0,p-a0:r-a0];np.maximum(m,np.clip(wd/2-d+.5,0,1),out=m);m=S[q-b0:t-b0,p-a0:r-a0];np.maximum(m,np.clip((wd/2+1.8-d)/5.+.5,0,1),out=m)
    G=F[b0:b1,a0:a1];G*=(1-S*al*shadow)[...,None];G*=(1-M*al)[...,None];G+=(M*al)[...,None]*np.array(col,np.float32)
def way(Q,L):
    "a way through the room (corner points) as the camera sees it: the part of it that is in the picture"
    P=[]
    for a_,b_ in zip(L,L[1:]):
        n=max(1,math.ceil(math.dist(a_,b_)/.05));P+=[Q.p([a_[j]+(b_[j]-a_[j])*i/n for j in range(3)]) for i in range(n)]
    P=[p for p in P+[Q.p(L[-1])] if p];on=[i for i in range(len(P)) if -30<P[i][0]<W+30 and -30<P[i][1]<H+30]
    return P[max(0,on[0]-1):on[-1]+2] if len(on)>1 else []
def share(P,q):
    "how much of the line P has been drawn when its tip passes the point q"
    s=0.;best=(1e9,0.)
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        L=math.hypot(x1-x0,y1-y0)
        if L<1e-6:continue
        u=min(L,max(0.,((q[0]-x0)*(x1-x0)+(q[1]-y0)*(y1-y0))/L));best=min(best,(math.hypot(q[0]-x0-u*(x1-x0)/L,q[1]-y0-u*(y1-y0)/L),s+u));s+=L
    return best[1]/s if s else 0.
def grow(F,P,g,al,col=GOLD,wd=4.6,foot=1,tip=1):
    "a line through points of the picture, g 0..1: how much of it has been drawn; gives back where its tip is"
    if al<=.004 or g<=0 or len(P)<2:return None
    D=[math.dist(p,q) for p,q in zip(P,P[1:])];r=sum(D)*min(1.,g);O=[P[0]]
    for p,q,d in zip(P,P[1:],D):
        if d<=r:O.append(q);r-=d
        else:O.append((p[0]+(q[0]-p[0])*r/d,p[1]+(q[1]-p[1])*r/d));break
    S_=[O[0]]                                                                 # a straight rod gives a straight line: only its corners are kept
    for i in range(1,len(O)-1):
        (x0,y0),(x1,y1),(x2,y2)=S_[-1],O[i],O[i+1];c=(x1-x0)*(y2-y1)-(y1-y0)*(x2-x1)
        if abs(c)>.02*math.hypot(x1-x0,y1-y0)*math.hypot(x2-x1,y2-y1):S_.append(O[i])
    S_.append(O[-1]);poly(F,S_,wd,col,al);x,y=P[0]
    if foot and -20<x<W+20 and -20<y<H+20:ring(F,x,y,9.,2.6,col,al)
    if tip:dot(F,O[-1][0],O[-1][1],wd*1.4,col,al)
    return O[-1]
def trace(F,Q,L,g,al,col=GOLD,wd=4.6,foot=1,tip=1):
    "a line that runs along the way a movement takes through the brass. L: points in the room"
    return grow(F,way(Q,L),g,al,col,wd,foot,tip) if al>.004 and g>0 else None
# --- 1: the photograph is taken
TF=w('01a','photo')+.10;_ph={}
@lab('01a')
def l01a(F,Q):
    "the finder's corners, a flash, and then the photograph itself, lying exactly over what the camera saw"
    t=Q.t;hh=900.;hw=hh*1138/1084;x0,y0,x1,y1=(W-hw)/2,(H-hh)/2,(W+hw)/2,(H+hh)/2
    if t<TF:
        al=sm((t-TF+1.75)/.45)*.95;m=34*(1-sm((t-TF+1.75)/.6));L=74.
        for x,y,a_,b_ in((x0-m,y0-m,1,1),(x1+m,y0-m,-1,1),(x1+m,y1+m,-1,-1),(x0-m,y1+m,1,-1)):poly(F,[(x+a_*L,y),(x,y),(x,y+b_*L)],3.4,WHITE,al,.5)
        return
    if 'p' not in _ph:_ph['p']=cv2.resize(cv2.imread(X+'/data/photo_src.jpg'),(round(hw),round(hh)),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255
    P=_ph['p'];a_,b_=round(x0),round(y0);k=sm((t-TF)/.12);F*=1-.72*k;box(F,x0-13,y0-13,x1+13,y1+13,(.93,.92,.90),k);F[b_:b_+P.shape[0],a_:a_+P.shape[1]]=P
    f=max(0.,1-(t-TF)/.36)**1.8;F+=(1-F)*.96*f
# --- 2: what answered; the machine
Term(w('02a','large')-.15,w('02a','and')-.15,'Large language model, LLM','works out which word comes next')
T_TITLE=(w('02a','slow')-.1,w('02a','gears')-.12)
@lab('02b')
def l02b(F,Q):
    al=fade(Q.t,T_TITLE[0],T_TITLE[1]+.05,.8,.2)
    if al<=0:return
    g=np.arange(H,dtype=np.float32);F*=(1-.80*al*np.clip((g-690)/230,0,1)**1.3)[:,None,None];put(F,text('Is the Tea Hot?',104,'o',CREAM),104,948,al);put(F,text('How a large language model works, in gears and pulleys',36,'oi',CREAM),110,1012,al*sm((Q.t-T_TITLE[0]-.45)/.5))
# --- 3 to 5: the three words, always in sight, with the one that is being explained in gold
THREE=[('token',w('03a','token')-.08,a('03b')-.2,a('04a')-.25),('embedding',w('03a','embedding')-.08,a('04a')-.25,a('05a')-.22),('weight',w('03a','weight')-.08,a('05a')-.22,a('06a')-.42)]
def three(F,t):
    if not THREE[0][1]<t<THREE[2][3]:return
    al=fade(t,THREE[0][1],THREE[2][3],.3,.3);x,y=84,104;now=[i for i,q in enumerate(THREE) if q[2]<=t<q[3]];S_=[text(q[0],38,'o',CREAM) for q in THREE];shade(F,x,y-30,x+sum(s_.wd for s_ in S_)+130,y+8,.62*al*sm((t-THREE[0][1])/.5),90.)
    for i,(n,t0,t1,t2) in enumerate(THREE):
        k=al*sm((t-t0)/.3);g=sm((t-t1+.12)/.3)*(1-sm((t-t2+.12)/.3)) if now else max(0.,1-abs(t-t0-.55)/.9) if t<a('03b')-.2 else 0.;done=sm((t-t2)/.3)
        put(F,S_[i],x,y,k*(.60+.25*done)*(1-g));put(F,text(n,38,'o',GOLD),x,y,k*g);x+=S_[i].wd
        if i<2:line(F,(x+16,y-11),(x+50,y-11),1.5,BRASS,.8*al*sm((t-THREE[i+1][1])/.3),.4);x+=66
Term(w('03b','each')+.15,w('03c','so')-.35,'Token','a piece of text, usually one word',('24','different ones'),('50,257',''),tr=w('03b','fifty')-.35)
# --- 4: thirteen numbers, first as a list, then as steps
def tabf(tb,t):
    "a tablet that hangs in front of the camera: a point of the plate (x, z) in the room"
    v=ev(tb['at'],t);p=v[:3];rz=math.radians(v[5]);cz,sz=math.cos(rz),math.sin(rz);return lambda x,z,y=-.006:(p[0]+cz*x-sz*y,p[1]+sz*x+cz*y,p[2]+z)
T_LIST=w('04a','list')-.12;T_CUT=w('04a','cut')-.05
@lab('04a')
def l04a(F,Q):
    m=model('main');at=tabf(Q.q['p']['tab'][0],Q.t);pt=lambda x,z:Q.p(at(x,z));T_=list(m['K'][9])+list(m['V'][9]);D=list(m['Q'][9])+list(m['R'][9]);x0,y0,dy=742.,178.,46.
    pa=fade(Q.t,T_LIST-.05,T_CUT+1.15,.35,.6)
    if pa>0:
        n=sum(1 for i in range(13) if Q.t>T_LIST+.06*i);h=dy*sum(sm((Q.t-T_LIST-.06*i)/.2) for i in range(13));panel(F,x0-92,y0-88,x0+92,y0+h+22,pa);put(F,text('TEA',34,'ob',CREAM),x0,y0-34,pa,.5)
    big=max(range(6),key=lambda i:T_[i]);hi=sm((Q.t-w('04a','higher')+.1)/.3)*(1-sm((Q.t-w('04a','thirteen')+.3)/.3))
    for i,v in enumerate(T_+D):
        al=Q.f(T_LIST+.06*i,.22)
        if al<=0:continue
        u=(Q.t-T_CUT-.085*i)/.62;k=sm(u);top=i<6;x=(-.105+.035*(i+.5)) if top else (-.105+.03*(i-6+.5));z=(.10 if top else -.10)+.025*v;E=pt(x,z);yy=pt(x,.1252 if top else -.1262)[1]+(6 if top else 16);A=(x0+46,y0+30+dy*i);S_=text(num(v),32,'i',CREAM);wd=S_.wd
        if k>=1:X_,Y_=E[0]-wd/2,yy
        else:X_,Y_=A[0]-wd+(E[0]-wd/2-A[0]+wd)*k,A[1]+(yy-A[1])*k-60*math.sin(math.pi*k)
        s_=sm((u-.85)/.25);hw=.0145 if top else .0122
        if s_>0:line(F,pt(x-hw,z),pt(x+hw,z),4.2,GOLD,.95*al*s_,.5)
        if top and E[1]-5-yy-8>4:line(F,(E[0],yy+8),(E[0],E[1]-5),1.5,CREAM,.7*al*s_,.4)
        if not top and yy-28-E[1]-5>4:line(F,(E[0],yy-28),(E[0],E[1]+5),1.5,CREAM,.7*al*s_,.4)
        q=hi if i==big else 0.;put(F,S_,X_,Y_,al*(1-.55*hi*(i!=big)))
        if q>0:put(F,text(num(v),32,'i',GOLD),X_,Y_,al*q)
Term(w('04a','that')-.05,a('04b')-.3,'Embedding',('the list of numbers that','stands for a token'),('13','numbers'),('12,288',''),tr=w('04a','thirteen')-.55)
def corner(F,Q,tb,v,mn,al,col=GOLD,k=1.,nums=1,fs=29,rows=1,wd=5.,part='R'):
    "a line along some steps of the lower edge: the four on the right (R) or the three on the left (Q), with their numbers"
    if al<=.004 or k<=0:return
    m=model(mn);at=tabf(tb,Q.t);pt=lambda x,z:Q.p(at(x,z));L=m[part][v];n0=3 if part=='R' else 0;P=[]
    for i,e in enumerate(L):z=-.10+.025*max(-1.2,min(1.2,e));P+=[(-.105+.03*(n0+i),z),(-.105+.03*(n0+i+1),z)]
    P=[pt(*p) for p in P]
    if any(p is None for p in P):return
    grow(F,P,k,al,col,wd,0,0)
    if nums:
        s=math.dist(pt(0,0),pt(.03,0));two=rows and s<fs*2.75
        for i,e in enumerate(L):
            x=-.105+.03*(n0+i+.5);p=pt(x,-.10+.025*e);yy=pt(x,-.1262)[1]+fs*.72+(fs*1.12*(i%2) if two else 0);A=al*sm((k*1.35-.25-.25*i)/.3)
            if yy-fs*.75-5-p[1]-7>4:line(F,(p[0],p[1]+6),(p[0],yy-fs*.78-4),1.4,col,.6*A,.4)
            put(F,text(num(e),fs,'i',CREAM if col==GOLD else col),p[0],yy,A,.5)
@lab('04b')
def l04b(F,Q):
    T_=Q.q['p']['tab'];c1,u2,u3=w('04b','corner'),w('04b','cat'),w('04b','hot');corner(F,Q,T_[0],9,'main',Q.f(c1-.2),GOLD,(Q.t-c1+.15)/.7);corner(F,Q,T_[1],10,'main',Q.f(u2+.42),GOLD,(Q.t-u2-.42)/.55);corner(F,Q,T_[2],17,'main',Q.f(u3+.42),COOL,(Q.t-u3-.42)/.55)
# --- 5: one lever: what comes in, where the pulley sits, what comes out
LX,LZ=-2.543,2.74
def vbar(F,Q,x,s,al,col,side,y=-.03,wd=6.,fs=46,name=None):
    "how far something has moved down from its rest place: a bar with two ends and the number beside it"
    A,B=Q.p((x,y,LZ)),Q.p((x,y,LZ-.04*s))
    if al<=.004 or A is None:return
    e=11;line(F,(A[0]-e,A[1]),(A[0]+e,A[1]),2.,col,.9*al,.6);line(F,A,B,wd,col,al,.7) if abs(B[1]-A[1])>1 else None;line(F,(B[0]-e,B[1]),(B[0]+e,B[1]),2.,col,.9*al,.6);xx=A[0]+(24 if side>0 else -24);yy=(A[1]+B[1])/2;ax=0 if side>0 else 1
    put(F,text(num(s),fs,'i',col),xx,yy+fs*.36,al,ax)
    if name:put(F,text(name,29,'oi',CREAM),xx,min(A[1],B[1])-34 if abs(yy-A[1])>40 else yy-fs*.36-18,al,ax)
@lab('05b')
def l05b(F,Q):
    o=Q.q['kin']['o'];u=ev(o['u'],Q.t)[1];k=ev(o['wt'][0][3],Q.t);y=lambda x,n=1:w('05a',x,n);e=w('05a',"It's")-.45
    a1=Q.f(y('number')-.25,.3,.3,e);a2=Q.f(y('pulley',2)-.1,.3,.3,e);a3=Q.f(y('end')-.2,.3,.3,e)
    vbar(F,Q,LX+.128,u,a1,CREAM,1,name='the number');vbar(F,Q,LX+.1*k-.026,u*k,a2,GOLD,-1,name='gets through')
    P=Q.p((LX+.1*k,-.02,LZ-.0835))                                              # where the pulley sits: its place on the scale under the lever
    if P and a3>0:
        x,y0=P[0],P[1];C_=Q.p((LX+.1*k,-.03,LZ-.04*u*k-.016));line(F,(x,C_[1]+8),(x,y0-6),1.8,CREAM,.75*a3,.5,dash=(7,6)) if y0-6-C_[1]-8>6 else None;poly(F,[(x-9,y0-15),(x,y0-2),(x+9,y0-15)],3.4,GOLD,a3,.7);b_=Q.f(y('decides')-.2,.3,.3,e);put(F,text([(num(k),'i',GOLD),('   weight','oi',CREAM,.64)],46,'i'),x-34,y0+92,b_)
Term(w('05a','called')-.1,a('05b')-.4,'Weight',('how much of a number','gets through'))
colX=lambda i:-2.84+.297*i
@lab('05c')
def l05c(F,Q):
    W1=model('main')['W1'][7];U_=ev(Q.q['kin']['o']['u'],Q.t);tot=0.
    for i in range(8):
        v=U_[i]*W1[i];tot+=v;c=Q.p((colX(i)+.045,-.02,2.74-.078))
        if c is None:continue
        al=Q.f(Q.t0+.35)*sm((c[0]-130)/140)*sm((1790-c[0])/140);B=text([(num(U_[i]),None,CREAM),(' \u00d7 ',None,DIM),(num(W1[i]),None,CREAM),(' = ',None,DIM),(num(v),None,GOLD)],32,'i');box(F,c[0]-B.wd/2-10,c[1]-29,c[0]+B.wd/2+10,c[1]+12,(.02,.02,.02),.80*al,6.);put(F,B,c[0],c[1],al,.5)
    al=Q.f(w('05b','all')-.35);S_=text(num(-8.88),58,'i',GOLD).wd;B=text('all eight added together',27,'ir',CREAM);panel(F,84,908,84+30+S_+20+B.wd+30,1000,al);put(F,text(num(tot),58,'i',GOLD),114+S_,975,al,1);put(F,B,134+S_,970,al)
Lines(w('05c','for')-.06+1.4*0+.0 if 0 else w('05c','when')-.18,[(w('05c','pulleys')-.15,'420','pulleys'),(w('05c','steps')-.1,'312','steps on the tablets'),(w('05c','seven')-.1,'=732','numbers in this machine'),(w('05c','hundred',2)-.15,'=175 billion','in GPT-3')])
Term(w('05c','parameters')-.12,a('06a')-.42,'Parameters',('all the weights, and all the','numbers on the tablets'),('732',''),('175 billion',''))
# --- 6: the ring
Term(w('06a','called')-.12,w('06b','for')-.3,'Context window',('all the words it has to go on','when it works out the next one'),('16','words at most'),('2,048','tokens'))
class Over:
    def __init__(s,S=None):s.S=S or Shots();s.strip=Strip(s.S);s.rounds=Rounds(s.S) if 'Rounds' in globals() else None
    def draw(s,F,t):
        q=s.S.at(t);s.strip.draw(F,q,t)
        if s.rounds:s.rounds.draw(F,q,t)
        three(F,t)
        if q['id'] in LAB:LAB[q['id']](F,Q_(s.S,q,t))
        for c in CARDS:
            if c.t0<t<c.t1:c.draw(F,t)
        return F
def stills():
    D=os.environ.get('EX_STILLS','/home/user/x/v2/all');L={}
    for f in sorted(os.listdir(D)):
        if f.endswith('.jpg'):i,t=f[:-4].split('_');L.setdefault(i,[]).append((float(t),D+'/'+f))
    return L
if __name__=='__main__':
    out,sp=sys.argv[1:3];os.makedirs(out,exist_ok=True);O=Over();L=stills()
    for q in sp.split(','):
        i,_,t=q.partition('@')
        for t0,f in(L[i] if not t else [min(L[i],key=lambda e:abs(e[0]-float(t)))]):
            tt=float(t) if t else t0;F=cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255;O.draw(F,tt);cv2.imwrite(f'{out}/{i}_{tt:06.2f}.jpg',(np.clip(F,0,1)*255+.5).astype(np.uint8)[...,::-1],[1,93])
