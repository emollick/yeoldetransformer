"""Words, numbers and labels over the finished pictures.
   O=Over(); O.draw(F,t)      F: 1080 x 1920 x 3, float32, 0..1, red first; changed in place
   python over.py OUT "ID@T,ID@T"      tries it on the stills of the second round (EX_STILLS = folder with ID_time.jpg)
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
CREAM=(.965,.93,.86);DIM=(.80,.75,.66);GOLD=(1.,.79,.43);BRASS=(.86,.69,.40);WHITE=(1.,1.,1.)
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
    #      shots, places in all, what else
    G=[(('04e','04f','04g','04h','04i','04j'),13,{}),(('04l','04m'),13,{}),(('06a','06b'),13,dict(new=1)),(('06e',),13,dict(bars=1)),(('06k',),13,{}),(('06l','06m'),13,{}),(('07k','07l','07m'),13,{}),
       (('08i','08j'),16,dict(empty=1)),(('08p',),16,{}),(('08r',),13,{}),(('08t',),13,{}),(('09h',),13,{}),(('10b',),13,{}),(('10d','10e'),13,{}),(('10g',),13,{}),(('10i',),13,{}),(('11e','11f'),14,{}),(('13c',),13,{})]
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
        if not L and not o.get('empty'):return
        k0=1.
        if ids[0]=='04e':k0=sm((t-min(s.events(first).values())+.15)/.4)
        topshade(F,(.80 if o.get('bars') else .66)*al*k0,130 if o.get('bars') else 80,400 if o.get('bars') else 270);p,X_=s.geo(n);px=p*108/121.;mn=TABS.get(q['kin']['s'],'main')
        if o.get('empty'):
            for i in range(len(L),n):line(F,(X_(i)-px*.36,STY+px*.40),(X_(i)+px*.36,STY+px*.40),1.5,BRASS,.55*al,0)
        for i,v in enumerate(L):
            u=t-E.get(i,-99.);k=sm(u/.20) if i in E else 1.;y=STY-22*(1-k);A=al*k
            if v is None:put(F,gapplate(px),X_(i),STY,al*(sm(u/.3) if i in E else 1.));continue
            put(F,plate(mn,v,px),X_(i),y,A)
            g=0. if i not in E else max(0.,1-max(0.,u-.45)/.9)**1.6
            if g>.004:put(F,plate(mn,v,px,1),X_(i),y,A*g)
        if o.get('bars'):s.bars(F,q,t,x,L,X_,px,al)
        else:
            y=STY+px*.62+13
            for i0,i1,tx in((0,min(5,len(L)),'the question'),(5,len(L),'the answer')):
                if i1<=i0:continue
                r=X_(i1-1)+px/2;kk=al
                if (i1-1) in E:u=t-E[i1-1];r=(X_(i1-2)+px/2 if i1-1>i0 else X_(i0)-px/2)*(1-sm(u/.25))+r*sm(u/.25)
                if i0==5 and 5 in E:kk*=sm((t-E[5])/.4)
                if i0==0 and 0 in E:kk*=sm((t-E[0])/.4)
                line(F,(X_(i0)-px/2+2,y),(r-2,y),1.5,BRASS,.8*kk,.4);put(F,text(tx,23,'oi',DIM),X_(i0)-px/2+2,y+25,kk)
        if o.get('new') or o.get('bars'):
            i=len(L)-1;kk=al*(sm((t-w('06a','newest')+.1)/.4) if o.get('new') else 1.);put(F,plate(mn,L[i],px,2),X_(i),STY,kk);put(F,text('the newest word',22,'oi',GOLD),X_(i),STY+px*.62+13+25,kk,.5)
    def bars(s,F,q,t,x,L,X_,px,al):
        "how much of every word is let in: the weights"
        y=STY+px*.60+10;q1=s.S.by['06h']['t0'];Wt=x['w']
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
class Card:
    "a term with a line of plain words under it"
    def __init__(s,t0,t1,big,small=(),size=58,x=112,y=None,bf='o',sh=.60,gold=0,w_=None,small_size=27,fi=.4,fo=.25,pl=0,ts=None):
        s.pl=pl;s.ts=ts                                                             # ts: when the small lines come, if later than the term
        s.t0,s.t1=t0,t1;s.small=[small] if isinstance(small,str) else list(small);s.y=y if y is not None else 990-36*(len(s.small)-1)-(48 if s.small else 0);s.x=x;s.big=big;s.size=size;s.bf=bf;s.sh=sh;s.ss=small_size;s.fi,s.fo=fi,fo;s.w=w_;s.gold=gold
    def draw(s,F,t):
        al=fade(t,s.t0,s.t1,s.fi,s.fo)
        if al<=0:return
        B=text(s.big,s.size,s.bf,GOLD if s.gold else CREAM);S_=[text(q,s.ss,'ir',CREAM) for q in s.small];wd=s.w or max([B.wd]+[q.wd for q in S_]);g=sm((t-(s.t0 if s.ts is None else s.ts)-.12)/.35);h=36*len(S_)*(1. if s.ts is None else g);panel(F,s.x-34,s.y-s.size*.72-30,s.x+wd+34,s.y+h+(30 if S_ else 26),al) if s.pl else shade(F,s.x-20,s.y-s.size*.75,s.x+wd+20,s.y+h+14,s.sh*al,110.)
        put(F,B,s.x,s.y,al)
        for i,q in enumerate(S_):put(F,q,s.x+2,s.y+44+36*i,al*g)
CARDS=[]
def card(*p,**k):CARDS.append(Card(*p,**k))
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
# --- 3: title, and where question and answer are
T_TITLE=(snap(w('03a','So')+.30,.5)+4*BEAT,a('03b')-.2)                       # with the last but one of the lamps
@lab('03b')
def l03b(F,Q):
    al=fade(Q.t,T_TITLE[0],T_TITLE[1],.9,.6)
    if al<=0:return
    shade(F,40,70,900,370,.55*al,220.);put(F,text('Is the Tea Hot?',112,'o',CREAM),118,238,al);put(F,text('How a large language model works, shown on one made of gears and pulleys',31,'oi',CREAM),124,298,al*sm((Q.t-T_TITLE[0]-.5)/.8))
@lab('03l')
def l03l(F,Q):
    al=Q.f(w('03c','question')-.25);P=Q.p((-5.55,-.62,1.30))
    if P:x=max(34.,P[0]-10);tag(F,(max(12.,P[0]),P[1]),(x,P[1]-250),None,None,al);put(F,text('the question goes in here',36,'oi',CREAM),x+4,P[1]-264,al)
    al=Q.f(w('03c','answer')-.25);P=Q.p((3.1,-.12,4.62));
    if P:tag(F,P,(P[0]+30,92),None,None,al);put(F,text('the answer comes out here',36,'oi',CREAM),P[0]+44,86,al)
# --- 5: thirteen steps
def tabframe(q,t):
    "the big tablet that hangs in front of the camera: a point of the plate (x, z) in the room"
    tb=q['p']['tab'][0];v=ev(tb['at'],t);p=v[:3];rx,ry,rz=[math.radians(e) for e in v[3:6]];cz,sz=math.cos(rz),math.sin(rz)
    return lambda x,z,y=-.006:(p[0]+cz*x-sz*y,p[1]+sz*x+cz*y,p[2]+z)
@lab('05b')
def l05b(F,Q):
    at=tabframe(Q.q,Q.t);m=model('main');T_=list(m['K'][0])+list(m['V'][0]);D=list(m['Q'][0])+list(m['R'][0]);t0=snap(w('05a','thirteen')+.05)-.10
    pt=lambda x,z:Q.p(at(x,z));al0=Q.f(t0-.25)
    for z in(.10,-.10):                                                       # where a step of nought would be
        A,B=pt(-.105,z),pt(.105,z);u=(B[0]-A[0],B[1]-A[1]);line(F,(A[0]-.055*u[0],A[1]-.055*u[1]),(B[0]+.055*u[0],B[1]+.055*u[1]),1.6,CREAM,.75*al0,.4,dash=(9,7));put(F,text('0',24,'i',DIM),A[0]-.055*u[0]-9,A[1]-.055*u[1]+8,al0,1)
    for i,v in enumerate(T_+D):
        al=Q.f(t0+.10+i*BEAT/6,.22);top=i<6;x=(-.105+.035*(i+.5)) if top else (-.105+.03*(i-6+.5));z=(.10 if top else -.10)+.025*v;E=pt(x,z);yy=pt(x,.1222 if top else -.1262)[1]
        k=sm((Q.t-t0-.10-i*BEAT/6)/.3);hw=(.0145 if top else .0122);L_,R_=pt(x-hw,z),pt(x+hw,z);line(F,L_,R_,3.6,GOLD,.95*al,.5)
        if top:put(F,text(num(v),30,'i',CREAM),E[0],yy+8,al,.5);line(F,(E[0],yy+15),(E[0],E[1]-5),1.5,CREAM,.7*al,.4) if E[1]-5-yy-15>4 else None
        else:put(F,text(num(v),30,'i',CREAM),E[0],yy+15,al,.5);line(F,(E[0],yy-11),(E[0],E[1]+5),1.5,CREAM,.7*al,.4) if yy-11-E[1]-5>4 else None
card(w('05a','what',1)-.1,b('05a')+.55,'embedding',['the numbers that','stand for a word'])
card(w('05a','thousands')-.1,b('05a')+.55,'12,288',['numbers for every','word in GPT-3'],x=1462,bf='i',size=50)
# --- 6: attention
def headtab(Q,j=None):
    "the tablet of the ring that stands under the feelers (or in place j)"
    an=Q.x['slot'][j] if j is not None else -math.pi/8;ps=(-5.3+.785*math.cos(an),.15+.785*math.sin(an),1.25)
    return min((k for k in Q.n if k.startswith('E.tab.')),key=lambda k:sum((u-v)**2 for u,v in zip(Q.n[k][:3],ps)))
def inset(F,X0,Y0,px,mn,v,al,part,col=GOLD,fs=27,gap=34.,nc=CREAM):
    "a tablet drawn large, with one group of its steps in gold and their heights under (or over) them: K, V top; Q, R bottom"
    if al<=.004:return
    s=px/.21;put(F,plate(mn,v,px),X0,Y0,al);m=model(mn);top=part in 'KV';n0,n=dict(K=(0,2),V=(2,4),Q=(0,3),R=(3,4))[part];st=.035 if top else .03
    for i in range(n):
        e=m[part][v][i];x0,x1=X0+(-.105+st*(n0+i))*s,X0+(-.105+st*(n0+i+1))*s;y=Y0-(.10+.025*e)*s if top else Y0+(.10-.025*e)*s;line(F,(x0+2,y),(x1-2,y),5.,col,al,.5);q=(i%2)*gap;xm=(x0+x1)/2
        yy=(Y0-.128*s-14-q) if top else (Y0+.128*s+14+fs*.75+q);line(F,(xm,y-6 if top else y+6),(xm,yy+7 if top else yy-fs*.75-6),1.4,CREAM,.65*al,.3);put(F,text(num(e),fs,'i',nc),xm,yy,al,.5)
@lab('06c')
def l06c(F,Q):
    al=Q.f(w('06b','Some')-.1,.4);X0,Y0=1560,530;shade(F,X0-190,Y0-190,X0+210,Y0+350,.66*al,130.);inset(F,X0,Y0,300.,'main',0,al,'Q',fs=30,gap=36.);put(F,text('what IS looks for',34,'oi',CREAM),X0-150,Y0+318,al,0);put(F,text('query',34,'o',GOLD),X0-150,Y0+364,al*sm((Q.t-w('06b','is')+.1)/.4),0)
@lab('06d')
def l06d(F,Q):
    "the three levers that compare: at the top each is pushed by a step of the word that goes past, at the bottom by a step of IS; if the two match, the roller in the middle stays at the bottom of its V"
    t0=Q.t0+.15;t9=Q.t0+2.95;b1,b2=Q.f(t0,.3,.4,t9),Q.f(t0+.55,.3,.4,t9);n=Q.n;R=Q.p((-4.02,G_YK[0],1.12));E_=[]
    if b1>0:x,y=446,88;shade(F,x-20,y-44,x+440,y+18,.72*b1,60.);put(F,text('what the word in the ring has',34,'oi',CREAM),x,y,b1);put(F,text('key',34,'o',GOLD),x+text('what the word in the ring has',34,'oi',CREAM).wd+20,y,b1)
    if b2>0 and R:x,y=R[0]-26,R[1]+10;shade(F,x-390,y-44,x+6,y+18,.72*b2,60.);B=text([('what ','oi',CREAM),('IS','ob',CREAM),(' looks for','oi',CREAM)],34,'oi');put(F,B,x,y,b2,1);put(F,text('query',34,'o',GOLD),x-B.wd-20,y,b2,1)
    for i in range(3):                                                        # above: from the two steps (and from the roller on the ring's wavy edge) up over a crank and along a rod; below: from the clamp along a slide
        x,y,z=n[f'A.fu.{i}'][:3];xp=x-.08;yr=G_YK[i];E_.append((trace(F,Q,[(x,y,z),(x,y,1.848),(xp,y,1.848),(xp,yr,1.848),(xp,yr,1.72),tuple(place(n[f'B.beam.{i}'],(0,.30,0)))],(Q.t-t0-.10*i)/.70,b1,wd=4.,tip=0),b1))
        E_.append((trace(F,Q,[(-4.02,yr,1.12),tuple(place(n[f'B.beam.{i}'],(0,-.30,0)))],(Q.t-t0-.55-.08*i)/.40,b2,wd=4.,tip=0),b2))
    for p,k in E_:
        if p:dot(F,p[0],p[1],8.5,(.05,.04,.03),.8*k);dot(F,p[0],p[1],6.5,GOLD,k)
    m=model('main');al=Q.f(Q.t0+3.10,.30);P=lambda i,z:Q.p(place(Q.n[f'B.beam.{i}'],(0,z,-.03)));T_=[P(i,.235) for i in range(3)];B_=[P(i,-.262) for i in range(3)]
    if al<=0 or not all(T_+B_):return
    h=int(round(Q.x['h']))%16;L=list(Q.x['ctx']);v=L[h] if h<len(L) else None;f=Q.x['t']%1;k=al*sm((f-.46)/.09)*(1-sm((f-.87)/.05)) if v is not None else 0.
    for (x,y),e,tx in zip(B_,m['Q'][0],('step 1','step 2','place')):shade(F,x-4,y-30,x+118,y+8,.55*al,40.);put(F,text(num(e),40,'i',CREAM),x+26,y+8,al)
    x,y=B_[0];shade(F,x-250,y-30,x-20,y+52,.6*al,50.);put(F,text([('IS','ob',CREAM),('  looks for','oi',DIM)],34,'o'),x-34,y+8,al,1);put(F,text('query',34,'o',GOLD),x-34,y+50,al,1)
    if v is not None:
        K=m['K'][v]+[.5*math.sin(2*math.pi*h*3/16)]
        for i,((x,y),e,tx) in enumerate(zip(T_,K,('step 1','step 2','in the ring'))):
            shade(F,x-4,y-64,x+150,y+10,.55*al,40.);put(F,text(tx,27,'oi',CREAM),x+30,y-34,.85*al);put(F,text(num(e),40,'i',CREAM),x+28,y+8,k);put(F,text('its place',27,'oi',CREAM),x+30,y-64,.85*al) if i==2 else None
        x,y=T_[0];shade(F,x-250,y-30,x-20,y+52,.6*al,50.);put(F,text([(VOC[v],'ob',CREAM),('  has','oi',DIM)],34,'o'),x-34,y+8,k,1);put(F,text('key',34,'o',GOLD),x-34,y+50,al,1)
        e=math.exp(-2.5*sum(abs(p-q) for p,q in zip(m['Q'][0],K)));x,y=1548,96;a3=Q.f(Q.t0+4.6,.35);shade(F,x-20,y-50,x+350,y+130,.7*a3,80.);put(F,text('so it fits',34,'oi',CREAM),x,y,a3);box(F,x+136,y-25,x+136+max(3.,150*e),y+3,GOLD,.95*a3*k,2.);put(F,text(num(e),40,'i',GOLD),x+136+150*e+14,y+3,a3*k)
    a1,a2=Q.f(Q.t0+3.9,.35),Q.f(Q.t0+5.3,.35);C_=[Q.p(Q.n[f'B.mp.{i}'][:3]) for i in range(3)]
    if v is not None and all(C_):                                             # in the middle, beside each roller: how far apart the two numbers are
        x,y=C_[0][0]-50,C_[0][1]+12;shade(F,x-250,y-38,x+10,y+4,.7*a1,50.);put(F,text('how far apart',34,'oi',CREAM),x,y,a1,1)
        for (x,y),p_,q_ in zip(C_,m['Q'][0],K):x+=54;y-=30;shade(F,x-6,y-30,x+84,y+6,.6*a1,36.);put(F,text(num(abs(round(p_,2)-round(q_,2))),40,'i',GOLD),x,y,a1*k)
        x,y=1548,174;put(F,text('the closer the two are,',34,'oi',CREAM),x,y,a2);put(F,text('the lower the roller sits',34,'oi',CREAM),x,y+42,a2);line(F,(x-8,y+34),(C_[2][0]+24,C_[2][1]-34),1.7,CREAM,.85*a2)
G_YK=(-.62,-.57,-.52)
@lab('06f')
def l06f(F,Q):
    for j,t0,dx in((1,w('06c','The')-.05,1),(3,w('06c','Hot')+.02,1),(2,w('06c','tea')+.02,1)):
        an=Q.x['slot'][j];P=Q.p((-5.3+.6*math.cos(an),.15+.6*math.sin(an),1.436));tag(F,P,(P[0]+88,P[1]-22),VOC[[0,1,9,17][j]],num(Q.x['w'][j]),Q.f(t0,.3),0,vs=48,ns=26,dotr=30.,nf='ob')
_d0={}
T_G=w('06d','disc',end=1)-.04;T_SH=T_G-.12;D_SH=2.45                                            # the camera leaves the wheel (06g goes on as 06g2 without a cut to be seen); the gold line starts down the shaft
def wheel(F,Q):
    "the wheel on its disc: which word goes past, how well it fits, how far that makes the wheel roll. Fades while the camera is already on its way down"
    al=fade(Q.t,Q.S.by['06g']['t0']+.15,T_G+.50,.35,.35)
    if al<=0:return
    P=Q.p(place(Q.n['B.car'],(0,-.03,0)));h=(round(Q.x['h'])%16+16)%16;v=(Q.x['ctx']+[None]*16)[h]
    if P:tag(F,P,(P[0]-230,P[1]-240),(VOC[v] if v is not None else None) or ' ',num(Q.x['a']),al,1,vs=60,ns=34,dotr=26.,nf='ob')
    # how far the wheel is carried round while a word goes past: the disc turns by the same 7 of its 44 teeth for every word (57 degrees), so the way is as long as the wheel is far out
    x,y=88,92;put(F,text('how far the wheel rolls',34,'oi',CREAM),x,y,al)
    for i,k in enumerate((7,8,9)):
        t=Q.x['t']
        if t<k+.40:continue
        if k not in _d0:_d0[k]=[Q.S.K.ask([dict(s='main',mt=11*24+k+e,ft=0.)])[0] for e in(.5,.6)]
        A=2*math.acos(min(1.,abs(sum(p*q for p,q in zip(_d0[k][0]['nodes']['B.d0'][3:],Q.n['B.d0'][3:])))));r=min(A,2*math.pi*7/44)*_d0[k][1]['x']['a'] if t>k+.5 else 0.
        a_=al*sm((t-k-.40)/.03);yy=y+62+i*50;put(F,text(VOC[[1,9,17][i]],30,'ob',CREAM),x+78,yy,a_,1);box(F,x+92,yy-21,x+92+max(3.,430*r),yy+1,GOLD,.95*a_,2.)
def shaft(F,Q,al):
    "the gold line down the shaft that this wheel turns; its tip runs ahead of the camera"
    z=2.17+.1*Q.x['a']-.045;trace(F,Q,[(-3.365,-.15,z),(-3.365,-.15,z+(.60-z)*sm((Q.t-T_SH)/D_SH))],1.,al*sm((Q.t-T_SH)/.12),wd=7.,foot=0,tip=Q.t<T_SH+D_SH)
@lab('06g')
def l06g(F,Q):wheel(F,Q);shaft(F,Q,1.)
@lab('06g2')
def l06g2(F,Q):
    "down the wheel's shaft to the four discs it turns; the word's four numbers set how high a small wheel stands on each disc; the dials under them add up. The gold lines run along the shafts and rods that do it"
    wheel(F,Q);V_=model('main')['V'][17];n=Q.n;xs,ys_,zl=-3.365,-.15,.60;T0=T_SH+D_SH-.02;t1=w('06d','numbers')-.04;t2=w('06d','get')+.25;al=1-.5*sm((Q.t-t1)/.35);shaft(F,Q,al)
    if Q.t<T0:return
    for i in range(4):                                                        # along the long shaft to both sides, and forward to the middle of each disc
        d=n[f'B.disc.{i}'][:3];u=.40*abs(d[0]-xs)/.575;trace(F,Q,[(xs,ys_,zl),(d[0],ys_,zl)],(Q.t-T0)/u,al,foot=0,tip=0) if i in(0,3) else None
        g=(Q.t-T0-u)/.2;trace(F,Q,[(d[0],ys_,zl),tuple(d)],g,al,foot=0,tip=0);P=Q.p(d);ring(F,P[0],P[1],10.,2.8,GOLD,al*sm(g-.6)) if g>.6 else None
    a0,a1,a2=Q.f(T0-.25),Q.f(t1-.10),Q.f(t2);W_=[Q.p(n[f'B.w.{i}'][:3]) for i in range(4)];D_=[Q.p(n[f'B.hst.{i}'][:3]) for i in range(4)]
    x,y=1646,70;shade(F,x-10,y-34,x+240,y+54,.66*a0,100.);put(F,text('that wheel turns',34,'oi',CREAM),x,y,a0);put(F,text('these four discs',34,'oi',CREAM),x,y+42,a0)
    X0,Y0=236,462;shade(F,X0-130,Y0-380,X0+140,Y0+150,.60*a1,110.);inset(F,X0,Y0,256.,'main',17,a1,'V',fs=27,gap=34.,nc=GOLD);x,y=96,92
    put(F,text([('HOT','ob',GOLD),('\u2019s numbers,','oi',CREAM)],33,'oi'),x,y,a1);put(F,text('one for each small wheel',33,'oi',CREAM),x,y+40,a1);put(F,text('value',33,'o',GOLD),x,y+82,a1)
    for i in range(4):
        x,y,z=n[f'B.w.{i}'][:3];h=n[f'B.hs.{i}'][:3];trace(F,Q,[(x,y,1.30),(x,y,z+.012)],(Q.t-t1-.15)/.45,a1,foot=0,tip=1);trace(F,Q,[(x,y,z-.012),(x,y,h[2]+.012),(x,y-.116,h[2])],(Q.t-t2)/.45,a2,foot=0,tip=1)
        if W_[i]:put(F,text(num(V_[i]),38,'i',GOLD),W_[i][0]+86,W_[i][1]+12,Q.f(t1+.35))
        if D_[i]:put(F,text(num(Q.x['u'][i]),38,'i',CREAM),D_[i][0]+104,D_[i][1]-12,Q.f(T0+.15))
    if D_[0]:put(F,text('added up here',33,'oi',CREAM),D_[0][0]-112,D_[0][1]-20,a2,1)
card(w('06d','called',1)-.15,a('06e')-.4,'attention',['\u201cAttention Is All You Need\u201d, Vaswani and seven others, 2017'],y=912,ts=w('06d','called',2)-.1)
# --- 7: sums
@lab('06h')
def l06h(F,Q):
    "the whole of it: levers, string, arm, wheel"
    h=int(round(Q.x['h']))%16;L=list(Q.x['ctx']);v=L[h] if h<len(L) else None;f=Q.x['t']%1;k=sm((f-.46)/.09)*(1-sm((f-.87)/.05)) if v is not None else 0.
    a1,a2,a3=Q.f(Q.t0+.25),Q.f(w('06d','comes')-.05),Q.f(w('06d','seventeen')-.15);o=dict(ns=34)
    P=Q.p((-3.55,-.66,1.475));R=Q.p((-3.68,-.62,1.665))
    if P and R:x,y=R[0]-150,R[1]-20;shade(F,x-20,y-40,x+560,y+16,.72*a1,60.);line(F,(P[0]-6,P[1]-26),(P[0]-40,y+18),1.7,CREAM,.85*a1);put(F,text('three levers compare the word with IS',34,'oi',CREAM),x,y,a1)
    P=Q.p((-4.02,-.66,1.93))
    if P:x,y=P[0]-70,P[1]-60;shade(F,x-360,y-74,x+6,y+18,.72*a2,60.);line(F,(P[0]-5,P[1]-4),(x+10,y-16),1.7,CREAM,.85*a2);put(F,text('a string adds up',34,'oi',CREAM),x,y-42,a2,1);put(F,text('how far apart they are',34,'oi',CREAM),x,y,a2,1)
    P=Q.p(place(Q.n['B.car'],(0,-.03,0)));W=Q.p((-3.365,-.15,2.17+.17))
    if P and W:
        x,y=W[0]-130,W[1]-52;shade(F,x-20,y-80,x+470,y+16,.72*a3,60.);put(F,text('and the closer they are,',34,'oi',CREAM),x,y-42,a3);put(F,text('the further out the wheel goes',34,'oi',CREAM),x,y,a3);line(F,(W[0]-10,y+14),(P[0]-4,P[1]-24),1.7,CREAM,.85*a3)
        X_=Q.p((-3.50,-.15,2.17))
        if v is not None:put(F,text(VOC[v],30,'ob',CREAM),X_[0],X_[1]+62,a3*k,1);put(F,text(num(Q.x['a']),42,'i',GOLD),X_[0],X_[1]+106,a3*k,1)
@lab('07b')
def l07b(F,Q):
    "eight numbers on eight rods: four from the dials, where the other words have been added up, four from the steps of IS"
    a1=Q.f(w('07a','four',1)-.1);n=Q.n
    for i in range(4):
        P=Q.p(n[f'B.hst.{i}'][:3]);put(F,text(num(Q.x['u'][i]),38,'i',CREAM),P[0]+104-14*(i==3),P[1]-12+54*(i==3),a1)
    P=Q.p(n['B.hst.0'][:3])
    for i,s_ in enumerate(('added up from','the other words')):put(F,text(s_,33,'oi',CREAM),P[0]-120,P[1]-40+i*38,a1,1)
    a2=Q.f(w('07a','four',2)-.1);X0,Y0,px=1682,216,236.;s=px/.21;R_=model('main')['R'][0];XN=1846.;t1,t2=w('07a','up')+.18,w('07a','straight')-.25
    def rod(i,x):
        A,B=Q.p((-3.10,-.12,.22+.04*i)),Q.p((-2.62,-.12,.22+.04*i));return A[1]+(x-A[0])*(B[1]-A[1])/(B[0]-A[0])
    if a2>0:shade(F,X0-120,Y0-166,X0+190,Y0+330,.62*a2,110.);put(F,plate('main',0,px),X0,Y0,a2);put(F,text('straight from IS',33,'oi',CREAM),X0,Y0-164,a2,.5)
    for i in range(8):
        v=Q.x['u'][i];y=rod(i,XN);B=text(num(v),28,'i',CREAM if i<4 else GOLD);tg=(t1 if i<4 else t2)+.10*(i%4);al=Q.f(tg+.55,.2)
        if i<4:                                                               # through the dial's shaft to the back, down onto the rod, and along it
            h=n[f'B.hs.{i}'][:3];z=.22+.04*i;trace(F,Q,[(h[0],h[1]-.116,h[2]),(h[0],-.15,h[2]),(h[0],-.12,z),(-2.52,-.12,z)],(Q.t-tg)/.6,Q.f(tg,.2),CREAM,4.,foot=0,tip=Q.t<tg+.6)
        else:
            e=R_[i-4];x0,x1=X0+(-.105+.03*(i-1))*s,X0+(-.105+.03*i)*s;ys=Y0+(.10-.025*e)*s;xm=(x0+x1)/2;line(F,(x0+2,ys),(x1-2,ys),5.,GOLD,a2,.5);grow(F,[(xm,ys+5),(xm,rod(i,xm)),(1950.,rod(i,1950.))],(Q.t-tg)/.6,Q.f(tg,.2),GOLD,4.,0,Q.t<tg+.6)
        box(F,XN-B.wd/2-7,y-16,XN+B.wd/2+7,y+16,(.02,.02,.02),.86*al,5.);put(F,B,XN,y+10,al,.5)
card(w('07a','number')-.1,a('07b')-.4,'1.00 = 40 mm',['a rod that has moved 40 millimetres counts as 1'],bf='i',size=54)
colX=lambda i:-2.84+.297*i
@lab('07c')
def l07c(F,Q):
    "the eight rods with their numbers; then the second one round its corner and up behind the levers"
    t0=w('07a',"They're");e8=w('07a','is',2)
    for i in range(8):
        al=Q.f(t0+.05+.06*i,t1=None if i==1 else e8+.15,fo=.12 if i==1 else .4);s=.04*Q.x['u'][i];z=.21+.04*i
        if i>4:                                                               # these three go on to the edge of the picture and past it: the number lies on the rod
            c=Q.p((-1.53,-.12,.22+.04*i))
            if c:tw=text(num(Q.x['u'][i]),29,'i',CREAM).wd;al*=sm((1905-c[0]-tw/2)/40);box(F,c[0]-tw/2-7,c[1]-17,c[0]+tw/2+7,c[1]+17,(.02,.02,.02),.80*al,5.);put(F,text(num(Q.x['u'][i]),29,'i',CREAM),c[0],c[1]+10,al,.5)
            continue
        Z0,Z1=Q.p((colX(i)+.022,-.125,z)),Q.p((colX(i)+.022+s,-.125,z))
        if Z0 is None or not -200<Z0[0]<2100:continue
        yy=Z0[1]-1;al*=sm((1905-max(Z0[0],Z1[0])-14-text(num(Q.x['u'][i]),29,'i',CREAM).wd)/40);line(F,(Z0[0],yy-15),(Z0[0],yy+15),1.8,CREAM,.9*al,.5);line(F,(Z0[0],yy),(Z1[0],yy),6.,GOLD,al,.5) if abs(Z1[0]-Z0[0])>1 else None
        put(F,text(num(Q.x['u'][i]),29,'i',CREAM),max(Z0[0],Z1[0])+14,yy+10,al)
    P=Q.p((colX(1)+.012,-.09,.165));a1=Q.f(w('07a','rods')-.12)*(sm((1090-P[1])/70) if P else 0)
    if P:x,y=P[0]+96,min(1036.,P[1]+112);shade(F,x-14,y-38,x+400,y+16,.7*a1,60.);line(F,(P[0]+12,P[1]+8),(x-10,y-12),1.7,CREAM,.85*a1);ring(F,P[0],P[1],11.,1.8,CREAM,.95*a1);put(F,text('each rod turns a corner here',34,'oi',CREAM),x,y,a1)
    a2=Q.f(w('07a','far')+.12);c=ev(Q.q['cam'],Q.t,'lin')
    P=Q.p((Q.n['C.rod.1'][0],-.004,min(1.565,c[5]+.03)))
    if P:x,y=P[0]+210,P[1]-34;shade(F,x-14,y-38,x+440,y+16,.7*a2,60.);line(F,(P[0]+9,P[1]-3),(x-10,y-12),1.7,CREAM,.85*a2);ring(F,P[0],P[1],9.,1.8,CREAM,.95*a2);put(F,text('and goes up behind the levers',34,'oi',CREAM),x,y,a2)
@lab('07d')
def l07d(F,Q):
    s=abs(ev(Q.q['kin']['o']['u'],Q.t)[1]);k=ev(Q.q['kin']['o']['wt'][0][3],Q.t);e=w('07b','So')-.05
    a1=Q.f(w('07b','rod')-.1,t1=e);a2=Q.f(w('07b','pulley')-.1,t1=e);a3=Q.f(w('07b','goes')-.1,t1=e);LX,LZ=-2.543,2.74;o=dict(vs=50,ns=33)
    R=Q.p((LX+.09,-.004,LZ-.052));tag(F,R,(R[0]+120,R[1]+30),'the rod has moved',num(s),a1,0,**o)
    P=Q.p(place(Q.n['C.pul.7.1'],(0,-.03,0)));tag(F,P,(P[0]-170,P[1]-130),'the pulley is this far along',num(k),a2,1,**o)
    G=Q.p((LX+.155,-.02,LZ+.1365));tag(F,G,(G[0]+70,G[1]+150),'the string has moved',num(s*k),a3,0,gold=1,**o)
    al=Q.f(w('07b','multiplying')-.35)
    if al>0:
        shade(F,560,760,1400,960,.55*al,140.);X_=(700,850,1000,1150,1300)
        for x,(tx,c,nm) in zip(X_,((num(1.),CREAM,'the rod'),('\u00d7',DIM,''),(num(.5),CREAM,'the pulley'),('=',DIM,''),(num(.5),GOLD,'the string'))):
            put(F,text(tx,68,'i',c),x,868,al,.5);put(F,text(nm,30,'oi',DIM),x,914,al,.5) if nm else None
@lab('07e')
def l07e(F,Q):
    W1=model('main')['W1'][7];U_=ev(Q.q['kin']['o']['u'],Q.t);tot=0.
    for i in range(8):
        v=U_[i]*W1[i];tot+=v;c=Q.p((colX(i)+.045,-.02,2.74-.078))
        if c is None:continue
        al=Q.f(Q.t0+.35)*sm((c[0]-130)/140)*sm((1790-c[0])/140);put(F,text([(num(U_[i]),None,CREAM),(' \u00d7 ',None,DIM),(num(W1[i]),None,CREAM),(' = ',None,DIM),(num(v),None,GOLD)],31,'i'),c[0],c[1],al,.5)
    al=Q.f(w('07b','everything')-.25);x,y=112,936;shade(F,x-20,y-60,x+420,y+60,.72*al,120.);put(F,text(num(tot),66,'i',GOLD),x,y,al);put(F,text('all eight added together',30,'oi',CREAM),x+3,y+46,al)
card(a('07c')+1.55,w('07c','In',2)-.15,'448',['multiplications for each word'],bf='i',size=64)
card(w('07c','something')-.1,a('07d')-.4,'100,000,000,000',['multiplications for each word in the big ones, more or less'],bf='i',size=64)
@lab('07h')
def l07h(F,Q):
    "each string ends on a drum; the bar to the right of it moves only if the number is above zero"
    t0=w('07d','one',1)+.10
    for h,t1 in((6,w('07d','lets')-.05),(4,w('07d','above')-.15),(5,w('07d','zero')-.10)):
        z=Q.x['z'][h];P=Q.p((-.52,-.05,.888+.27*h));zb=.85+.27*h;A=Q.f(t1);ok=z>0
        if P is None:continue
        c=Q.fr['cords'][f'C.row.{h}']['p'];i=max(i for i in range(len(c)-1) if math.dist(c[i],c[i+1])>.03);trace(F,Q,c[i-5:i+9],(Q.t-t0-.10*(6-h))/.55,Q.f(t0),foot=0,tip=1)
        if ok:trace(F,Q,[(-.445,-.0068,zb),(-.295+.02*z,-.0068,zb)],(Q.t-t1)/.35,A,foot=0,tip=1)
        else:p,q=Q.p((-.418,-.0068,zb+.030)),Q.p((-.418,-.0068,zb-.030));line(F,p,q,9.,GOLD,.95*A,.8)
        put(F,text(num(z),42,'i',CREAM),P[0]+192,P[1]-58,A,0)
        for i,s_ in enumerate(('gets through',) if ok else ('below zero,','stopped')):put(F,text(s_,31,'oi',GOLD if ok else CREAM),P[0]+193,P[1]-20+35*i,A)
card(w('07d','called')-.15,w('07d','The')+.0,'neuron',[],y=985)
# --- the rods: how high they are
ROD0=3.93
def rods(F,Q,L,zero=1,side=None,al0=1.):
    "L: [(word, time from which its height is shown)]"
    if zero:
        V=[p for p in(Q.p((-1.+.1*i,-.105,ROD0)) for i in range(71)) if p];A,B=V[0],V[-1];al=al0*Q.f(min(t for _,t in L)-.4,.5)
        x0,x1=max(-20,A[0]),min(1940,B[0]);y0=A[1]+(x0-A[0])*(B[1]-A[1])/(B[0]-A[0]);y1=A[1]+(x1-A[0])*(B[1]-A[1])/(B[0]-A[0]);line(F,(x0,y0),(x1,y1),1.5,CREAM,.55*al,.5,dash=(10,9));put(F,text('0',26,'i',DIM),26,y0+(26-x0)*(y1-y0)/(x1-x0)-9,al)
    for v,t0 in L:
        k=VOC.index(v);h=Q.x['rod'][k];x=-.05+.22*k;up=h>0;P=Q.p((x,-.115,ROD0+h+(.172 if up else -.012)));al=al0*Q.f(t0-.05)
        if P is None:continue
        Z=Q.p((x+.106,-.115,ROD0));T_=Q.p((x+.106,-.115,ROD0+h));line(F,Z,T_,5.,GOLD,.95*al,.5);line(F,(T_[0]-9,T_[1]),(T_[0]+9,T_[1]),2.,GOLD,al,.4);put(F,text([(num(h*1000,0),'i'),(' mm','i',CREAM,.70)],48,'i'),P[0],P[1] if up else P[1]+44,al,.5)
@lab('07i')
def l07i(F,Q):
    "one of the twelve numbers on its way through the second wall"
    ax=ev(Q.q['cam'],Q.t,'io')[3];zb=.85+.27*9;P=Q.p((ax-.33,-.02,zb-.004));a1=Q.f(w('07d','takes')-.1);a2=Q.f(w('07d','does')-.15);x,y=112,914
    shade(F,x-20,y-70,x+640,y+60,.66*a1,120.);put(F,text(num(Q.x['z'][9]),66,'i',GOLD),x,y,a1);wd=text('0.00',66,'i').wd;put(F,text('one of the twelve numbers moves this bar,',33,'oi',CREAM),x+wd+26,y-22,a1);put(F,text('and the bar tips a lever for every word',33,'oi',CREAM),x+wd+26,y+18,a2)
    trace(F,Q,[(-.40+.02*Q.x['z'][9],-.02,zb-.004),(5.15,-.02,zb-.004)],(Q.t-w('07d','takes')+.1)/.7,a1,foot=0,tip=Q.t<w('07d','takes')+.6)
    if P:line(F,(x+60,y-60),(P[0],P[1]+9),1.7,CREAM,.85*a1);ring(F,P[0],P[1],9.,1.8,CREAM,.95*a1)
@lab('07i2')
def l07i2(F,Q):
    xs=-.05+.22*17;a1=Q.f(w('07d','string')-.2);c=ev(Q.q['cam'],Q.t,'io');z=min(3.86,c[5]-.02);P=Q.p((xs-.102,-.034,z))
    if P:x,y=P[0]-160,P[1]+176;shade(F,x-160,y-34,x+4,y+14,.72*a1,70.);line(F,(P[0]-6,P[1]+7),(P[0]-150,P[1]+146),1.7,CREAM,.85*a1);ring(F,P[0],P[1],9.,1.8,CREAM,.95*a1);put(F,text([('HOT','ob',CREAM),('\u2019s string','oi',CREAM)],35,'oi'),x,y,a1,1)
    a2=Q.f(w('07d','every')-.05);R=Q.p((xs+.11,-.12,3.93+Q.x['rod'][17]+.08))
    if R:x,y=R[0]+16,R[1]-34;shade(F,x-6,y-34,x+190,y+14,.6*a2,70.);put(F,text([('lifts ','oi',CREAM),('HOT','ob',CREAM),('\u2019s rod','oi',CREAM)],35,'oi'),x,y,a2,0)
@lab('07j')
def l07j(F,Q):rods(F,Q,[('CHEESE',w('07e','cheese')),('PERHAPS',w('07e','perhaps')),('HOT',w('07e','hot'))])
@lab('09a')
def l09a(F,Q):rods(F,Q,[('HOT',Q.t0+.5)])
@lab('09c')
def l09c(F,Q):
    "the rod by which the tea's thermometer reaches into the machine"
    t0=w('09b','In')-.20;L=[(-2.225,-1.6432,.858),(-1.828,-1.6432,.858)];al=Q.f(t0,.2)
    if al<=0:return
    trace(F,Q,L,(Q.t-t0)/.85,al,foot=0,tip=1);P=Q.p((-2.06,-1.6432,.858));A=Q.f(t0+.25)
    if P:s=text('the thermometer moves this rod',35,'oi',CREAM);x=min(P[0]-190,1852-s.wd);shade(F,x,P[1]-80,x+s.wd,P[1]-44,.6*A,80.);put(F,s,x,P[1]-56,A)
@lab('09f')
def l09f(F,Q):rods(F,Q,[('PERHAPS',Q.t0+.15),('HOT',Q.t0+.15)])
@lab('09g')
def l09g(F,Q):rods(F,Q,[('PERHAPS',w('09b','shorter')-.1),('HOT',Q.t0+.25)])
@lab('10h')
def l10h(F,Q):rods(F,Q,[('TEA',w('10c','tea')+.05)])
# --- 8: single pulleys, rounds of the training
@lab('08d')
def l08d(F,Q):
    k=ev(Q.q['kin']['o']['wt'][0][3],Q.t);P=Q.p(place(Q.n['D.pul.7.10'],(0,.004,0)));tag(F,P,(P[0]+122,P[1]+176),'the pulley',num(k),Q.f(w('08b','push')-.35),0,vs=56,ns=34,dotr=40.)
@lab('08f')
def l08f(F,Q):
    k=ev(Q.q['kin']['o']['wt'][1][3],Q.t);P=Q.p(place(Q.n['D.pul.7.7'],(0,-.006,0)));tag(F,P,(P[0]+122,P[1]+176),'the pulley',num(k),Q.f(Q.t0+.1),0,vs=56,ns=34,dotr=40.)
card(w('08b','twenty-two')-.1,w('08b','If',2)-.13,'22 of 56',['answers change'],bf='i',size=60,pl=1,fo=.06)
card(w('08b','none')-.1,a('08c')-.4,'0 of 56',['answers change'],bf='i',size=60,pl=1)
card(w('08c2','every')-.25,b('08c2')+.20,'gradient',['which way to move each pulley and each step','so that the right word goes up,','worked out on a computer, going backwards from each guess'],pl=1)
_end={}
def arrow(F,P,R,al,col=GOLD,wd=4.6):
    "from P to R, with a head"
    d=math.dist(P,R)
    if al<=.004 or d<4:return
    u=((R[0]-P[0])/d,(R[1]-P[1])/d);k=min(19.,.6*d);n=(-u[1],u[0]);poly(F,[P,(R[0]-u[0]*2,R[1]-u[1]*2)],wd,col,al);poly(F,[(R[0]-k*(u[0]+.62*n[0]),R[1]-k*(u[1]+.62*n[1])),R,(R[0]-k*(u[0]-.62*n[0]),R[1]-k*(u[1]-.62*n[1]))],wd,col,al)
@lab('08l')
def l08l(F,Q):
    "beside every pulley an arrow: the way these rounds of the training move it"
    if 'n' not in _end:_end['a'],_end['n']=(Q.S.kin(Q.q,Q.q[k]+e)['nodes'] for k,e in(('t0',.02),('t1',-.02)))
    al=Q.f(Q.t0+.12,.3,.2);c=ev(Q.q['cam'],Q.t,Q.q.get('ease','io'));fd=math.dist(c[:3],c[3:6]);A,B=_end['a'],_end['n']
    for v in range(1,12):
        for h in range(12):
            k=f'D.pul.{v}.{h}'
            if k not in A:continue
            p=Q.n[k][:3];P,R=Q.p(p),Q.p([p[i]+B[k][i]-A[k][i] for i in range(3)])
            if not(P and R and -40<P[0]<W+40 and -40<P[1]<H+40) or P[0]<900 and P[1]>760:continue
            d=math.dist(P,R);r=.024*c[6]/36*W/math.dist(c[:3],p)+22
            if d<3:continue
            L=min(120.,max(34.,1.5*d));u=((R[0]-P[0])/d,(R[1]-P[1])/d);x,y=P[0]+r,P[1];arrow(F,(x-u[0]*L/2,y-u[1]*L/2),(x+u[0]*L/2,y+u[1]*L/2),al*max(.3,1-1.6*max(0.,abs(math.dist(c[:3],p)-fd)-.12)),wd=6.)
@lab('08n')
def l08n(F,Q):
    "what 'helped' means: the rod of the covered word goes up"
    rods(F,Q,[('HOT',Q.t0+.12)]);P=Q.p((-.05+.22*17-.115,-.115,3.93+Q.x['rod'][17]+.215));al=Q.f(Q.t0+.12)
    if P:shade(F,P[0]-10,P[1]-36,P[0]+330,P[1]+14,.6*al,80.);put(F,text('the right word goes up',35,'oi',CREAM),P[0],P[1],al)
RIGHT=json.load(open(X+'/data/right.json'))
class Rounds:
    "how many rounds of the training, and which of the 56 questions it gets right by then: a small field of cards"
    SH=['08i','08j','08o','08p','08q','08r','08s','08t','08u','08v'];SET=dict(r0=0,r15=15,r30=30,r100=100)
    def __init__(s,S):s.S=S
    def n(s,q,t):
        k=q['kin']
        if q['id']=='08v':return 800.
        return float(s.SET[k['s']]) if k['s'] in s.SET else ev(k['o']['round'],t,'lin')
    def draw(s,F,q,t):
        if q['id'] not in s.SH:return
        A,B=s.S.by['08i'],s.S.by['08j'];C,D=s.S.by['08o'],s.S.by['08v'];al=max(fade(t,A['t0']+.4,B['t1'],.5,.3),fade(t,C['t0']+.1,D['t1'],.4,.4))
        if al<=0:return
        r=s.n(q,t);n=int(round(r));bits=RIGHT[min(800,n)];ok=bits.count('1');x,y=112,850;panel(F,x-34,y-140,x+540,y+178,al) if q['id']=='08v' else shade(F,x-30,y-150,x+470,y+150,.62*al,120.)
        put(F,text(str(n),66,'i',CREAM),x,y-62,al);wd=text(str(n),66,'i',CREAM).wd;put(F,text('round of training' if n==1 else 'rounds of training',30,'oi',CREAM),x+wd+16,y-62,al)
        for i in range(56):
            c,rw=i//7,i%7;X0,Y0=x+c*38,y-28+rw*25;on=bits[i]=='1'
            if on:box(F,X0-2,Y0-2,X0+34,Y0+21,GOLD,.16*al,4.);box(F,X0,Y0,X0+32,Y0+19,GOLD,.97*al,2.)
            else:box(F,X0,Y0,X0+32,Y0+19,(.62,.56,.46),.30*al,2.)
        put(F,text([(str(ok),'i',CREAM),(' of 56','i',CREAM)],38,'i'),x+330,y+62,al);put(F,text('questions right',26,'oi',DIM),x+331,y+96,al)
card(w('08d',"that's" if 0 else 'training')-.15,Shots.__name__ and w('08d','And')-.3,'training',[],y=985)
card(w('08d','You')+.2,a('09a')-.61,'memory',['a chatbot that remembers you has kept notes,','and they go in along with your question'],pl=1)
# --- 9: temperature
card(w('09b','harder')-.1,w('09b','right')-.12,'the thermometer sets how far they push the rods',[],size=36,bf='oi',y=985)
card(w('09a','sixty-four')-.1,a('09b')-.4,'64',['different answers'],bf='i',size=72,pl=1)
card(w('09b','called')-.1,a('10a')-.5,'temperature',['the higher it is, the more often','a shorter rod ends up on top'],x=1330,y=740)
# --- 10: the machine's hundred answers
TALLY=[('THE TEA IS HOT',23),('THE TEA IS PERHAPS HOT',20),('THE EGG IS HOT',12),('THE GHOST IS PERHAPS HOT',11),('THE QUEEN IS PERHAPS HOT',8),('THE MOON IS NOT HOT',5),('THE CAT IS PERHAPS HOT',5),('THE CHEESE IS NOT HOT',5),('THE GHOST IS NOT HOT',3),('THE TRAIN IS PERHAPS HOT',1),('no proper sentence',7)]
@lab('10o')
def l10o(F,Q):
    al=Q.f(Q.t0+.05,.4);x,y=1180,300;panel(F,x-40,y-64,x+640,y+560,al)
    for i,(s_,n) in enumerate(TALLY):
        A=al*sm((Q.t-Q.t0-.05-i*.05)/.3);yy=y+i*44;put(F,text(s_,25,'oi' if i==10 else 'o',CREAM if i<10 else DIM),x+375,yy,A,1);box(F,x+392,yy-19,x+392+7.2*n,yy+3,GOLD,.95*A,2.);put(F,text(str(n),25,'i',CREAM),x+392+7.2*n+12,yy,A)
    A=Q.f(w('10d','word')-.35);yy=y+11*44+26;line(F,(x+30,yy-34),(x+580,yy-34),1.5,BRASS,.8*A,.3);put(F,text('says that a word is missing',27,'oi',CREAM),x+375,yy+4,A,1);put(F,text('0',30,'i',CREAM),x+392,yy+4,A)
card(w('10e','so')+.15,w('10e','When')-.27,'8 of 100',['talk about a video'],bf='i',size=60,fo=.06)
# --- 11
card(w('11d','third')-.75,a('11e')-.4,'37 of 100',['right about the missing fact'],bf='i',size=60,pl=1)
card(w('11d','guessed')-.35,a('11e')-.4,'33 of 100',['with a plain guess'],bf='i',size=60,x=690,pl=1)
card(w('11e','hallucinating')-.15,a('12a')-.5,'hallucination',['nothing in here checks whether an answer\u2019s true'])
# --- 12: the other models, the landscape
@lab('12a')
def l12a(F,Q):
    "a photograph goes in as numbers too: little squares, each with its own"
    t0=w('12a','of')+.25;t1=w('12a','anything')+.55;al=Q.f(t0,.4,.4,t1);g=(Q.t-snap(w('12a','go')+.2,.5)-.22)/.8;g2=(Q.t-t0)/.8
    if al<=0:return
    an=Q.x['slot'][5];ca,sa=math.cos(an),math.sin(an);pt=lambda u,v:Q.p((-5.3+(.785+.205*(u-.5))*ca-.0045*sa,.15+(.785+.205*(u-.5))*sa+.0045*ca,1.25+.196*(v-.5)));n=6
    for i in range(n+1):
        k=sm(g*1.6-.6*i/n);p,q,r,s_=pt(i/n,1),pt(i/n,0),pt(0,1-i/n),pt(1,1-i/n)
        if k>0 and p and q and r and s_:line(F,p,(p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k),2.2,GOLD,.92*al,.5);line(F,r,(r[0]+(s_[0]-r[0])*k,r[1]+(s_[1]-r[1])*k),2.2,GOLD,.92*al,.5)
    x,y=112,236;shade(F,x-20,y-46,x+500,y+104,.6*al,90.)
    for i,s_ in enumerate(('a picture is cut into small squares,','and each square becomes numbers,','as every word does')):put(F,text(s_,34,'oi',CREAM),x,y+42*i,al*sm((g2-.3*i)/.6))
card(w('12a','something')-.2,w('12a','would')-.02,'context window',['the ring: all it has in front of it','when it picks the next word'])
card(w('12a','none')-.1,w('12a',"can't",2)-.3,'0 of 120',['can see the steam','(six models, asked 20 times each)'],bf='i',size=60,pl=1)
card(w('12b','ninety-six')-.15,w('12b','hundred')-.45,'96',['machines, one after another, for every word'],bf='i',size=72)
card(w('12b','hundred')-.15,w('12b','In')-.1,'175,000,000,000',['numbers in GPT-3'],bf='i',size=66)
card(w('12b','two')-.15,w('12b','With')-.1,'240,000,000',['machines like this one, with 732 numbers each'],bf='i',size=66)
card(w('12b','Wales')-.15,b('12b')+1.4,'Wales',['20,779 km\u00b2: room for 240 million, each with a path round it'],size=72)
# --- 3: how large
card(w('03b','large')-.2,w('03b','This')-.25,'large language model',['the thing behind a chatbot'],size=60)
@lab('03i')
def l03i(F,Q):
    al=Q.f(w('03b','T')-.15,.4,.35,b('03b')+.1);x,y=112,930
    if al<=0:return
    k=sm((Q.t-w('03b','transformer')+.15)/.4);shade(F,x-20,y-70,x+620,y+80,.6*al,120.);G_=tuple(CREAM[i]+(GOLD[i]-CREAM[i])*1. for i in range(3));put(F,text([('ChatGP',),('T',None,G_)],72,'o'),x,y,al)
    put(F,text([('generative pre-trained ',None,DIM),('transformer',None,GOLD)],33,'oi'),x+3,y+50,al*sm((Q.t-w('03b','stands')+.1)/.4))
card(w('03c','seven')-.15,w('03c','and',2)-.15,'732 numbers',['parameters, as they\u2019re called'],size=62)
card(w('03c','twenty-four')-.1,w('03c','So')-.15,'24 words',[],size=62,y=985)
card(w('04c','a',2)-.1,a('04d')-.4,'token',['a word, or a piece of one'],size=58,x=1370,y=520)
card(w('02a','More')-.1,w('02a','This')-.2,'93 of 100',['say the tea is hot, or looks hot'],bf='i',size=60,pl=1)
card(w('02a','most')-.1,w('02a','This')-.2,'69 of 100',['can see the steam'],bf='i',size=60,x=690,pl=1)
# --- 13: the whole machine once more, with the names its parts have in a language model, and how many there are of them in GPT-3 (Brown and others, 2020)
#        part in the room, writing (x, y of the name), the end of the line at the writing, name, part, how many
PLATE=[((-3.365,-.15,2.183),(330,62),(330+70,168),'attention',"the disc and its little wheel",'1 here, 9,216 in GPT-3'),
       ((-.52,-.02,.888+.27*9),(742,62),(742+70,168),'neurons','the strings that end in a catch','12 here, 4.7 million in GPT-3'),
       ((-.05+.22*17,-.05,4.02),(1250,62),(1250+70,168),'scores','the tall rods, one for every word','24 here, 50,257 in GPT-3'),
       ((-5.3,-.70,1.20),(60,930),(60+40,896),'context window','the ring','16 words here, 2,048 tokens in GPT-3'),
       ((-4.575,-.15,1.25),(512,930),(512+40,896),'embedding','the steps on a tablet','13 numbers here, 12,288 in GPT-3'),
       ((-2.245,-1.63,.79),(930,930),(930+40,896),'temperature','how hot the tea is','a setting, in a chatbot'),
       ((-.05+.22*8,-.05,.85+.27*3),(1290,930),(1290+40,896),'parameters','how the steps are cut, where the pulleys sit','732 here, 175 billion in GPT-3')]
B0_=math.ceil(b('13c')/BEAT-1e-6)+6;B_PLATE=[B0_+x for x in(0,.5,1,2,2.5,3,3.5)]          # the seven names come on the notes of the music (beats, see tempo.py)
T_PLATE=(B0_*BEAT-1.1,TL['dur']-1.6)
@lab('13e')
def l13e(F,Q):
    al=fade(Q.t,T_PLATE[0],T_PLATE[1],1.2,.9)
    if al<=0:return
    F*=1-.46*al;g=np.arange(H,dtype=np.float32);F*=(1-.45*al*(np.clip((260-g)/200,0,1)+np.clip((g-800)/160,0,1)))[:,None,None]
    for i,(p,(x,y),e,name,part,n) in enumerate(PLATE):
        A=al*sm((Q.t-B_PLATE[i]*BEAT+.12)/.36);P=Q.p(p)
        if A<=.004:continue
        d=math.hypot(e[0]-P[0],e[1]-P[1]);u=((e[0]-P[0])/d,(e[1]-P[1])/d);line(F,(P[0]+u[0]*6,P[1]+u[1]*6),e,1.6,BRASS,.95*A);ring(F,P[0],P[1],6.,1.9,GOLD,A)
        put(F,text(name,40,'oi',GOLD),x,y,A);put(F,text(part,23,'ir',CREAM),x+1,y+36,A);put(F,text(n,23,'ir',CREAM),x+1,y+67,A)
# --- the end: on black, after the last picture
CREDITS=[('Is the Tea Hot?',74,'o',CREAM,0),('Made by Claude, as prompted by Ethan Mollick.',30,'oi',CREAM,76),('Voice: ElevenLabs.',30,'oi',CREAM,46),
         ('Everything the machine says in the film was worked out with its own 732 numbers.',23,'ir',DIM,88),('To compare two words, this machine measures how far apart their numbers are. The big models multiply them instead.',23,'ir',DIM,36),
         ('The hundred answers on the cards are one chatbot\u2019s, from December 2026.',23,'ir',DIM,36),
         ('The music was written by Claude and is played from recorded notes by Versilian Studios, the University of Iowa and FreePats.',23,'ir',DIM,36),
         ('Sounds of the machine: recordings by Brian MacIntosh, Kenney, rubberduck, bart, isaiah658 and Luke.RUSTLTD, on OpenGameArt.',23,'ir',DIM,36),
         ('GPT-3: Brown and others, \u201cLanguage Models are Few-Shot Learners\u201d, 2020.',23,'ir',DIM,36),
         ('Wales: Terrain Tiles (Mapzen, AWS), from EU-DEM (Copernicus) and Environment Agency data; coast and towns from Natural Earth.',23,'ir',DIM,36)]
CRED=10.5
def credits(F,u):
    "u: seconds after the last picture"
    al=fade(u,.2,CRED-.1,.9,.9);y=(H-sum(c[4] for c in CREDITS))/2+10
    for i,(s_,sz,f,c,d) in enumerate(CREDITS):y+=d;put(F,text(s_,sz,f,c),W/2,y,al*sm((u-.2-.12*i)/.7),.5)
class Over:
    def __init__(s,S=None):s.S=S or Shots();s.strip=Strip(s.S);s.rounds=Rounds(s.S)
    def draw(s,F,t):
        q=s.S.at(t);s.strip.draw(F,q,t);s.rounds.draw(F,q,t)
        for c in CARDS:
            if c.t0<t<c.t1:c.draw(F,t)
        if q['id'] in LAB:LAB[q['id']](F,Q_(s.S,q,t))
        return F
def stills():
    D=os.environ.get('EX_STILLS','/home/user/x/out/r/0014_second');L={}
    for f in sorted(os.listdir(D)):
        if f.endswith('.jpg'):i,t=f[:-4].split('_');L.setdefault(i,[]).append((float(t),D+'/'+f))
    return L
if __name__=='__main__':
    out,sp=sys.argv[1:3];os.makedirs(out,exist_ok=True);O=Over();L=stills()
    for q in sp.split(','):
        i,_,t=q.partition('@')
        for t0,f in(L[i] if not t else [min(L[i],key=lambda e:abs(e[0]-float(t)))]):
            tt=float(t) if t else t0;F=cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255;O.draw(F,tt);cv2.imwrite(f'{out}/{i}_{tt:06.2f}.jpg',(np.clip(F,0,1)*255+.5).astype(np.uint8)[...,::-1],[1,93])
