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
    #      shots, places in all, what else.  look: it looks back; cand: words that could come next; bars: how much every word counts
    G=[(('02g','02h','02i'),13,dict(next=1)),(('06c','06d'),13,dict(k0=1)),(('06e','06f','06g','06h','06m','06i','06j','06k'),13,{}),(('07a','07b'),13,dict(cand=1)),(('07c','07d'),13,dict(look=1)),(('07f','07g'),13,dict(bars=1)),(('07j',),13,dict(bars=1)),
       (('07m',),13,{}),(('07n',),13,{}),(('09b','09c','09d'),13,{}),(('09r',),13,{}),(('10d','10e','10f'),16,dict(empty=1)),(('10p',),16,{}),(('10r',),13,{}),(('10t',),13,{}),
       (('11f','11g'),13,{}),(('11h','11h2'),13,dict(new=1)),(('11j',),13,dict(mark=3)),(('11m',),13,{}),(('13c',),13,{})]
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
    def geo(s,n,left=70.):
        g=34. if n<16 else 26.;p=min(121.,(1920-70-left-g)/n);x0=left+(1920-70-left-(p*n+g))/2+p/2
        return p,lambda i:x0+i*p+(g if i>=5 else 0.)
    def draw(s,F,q,t):
        if q['id'] not in s.by:return
        ids,n,o=s.by[q['id']];first,last=s.S.by[ids[0]],s.S.by[ids[-1]];al=fade(t,first['t0']+.04,last['t1']+.02,.3,.06);L,x=s.words(q,t);E=s.events(q)
        if not L and not o.get('empty'):return
        k0=1.
        if o.get('k0') and q['id']==ids[0]:k0=sm((t-min(s.events(first).values())+.15)/.4)
        bars=o.get('bars');topshade(F,(.80 if bars else .66)*al*k0,130 if bars else 80,400 if bars else 270);p,X_=s.geo(n,392. if where_on(t) else 70.);px=p*108/121.;mn=TABS.get(q['kin']['s'],'main')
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
        if o.get('cand'):                                                         # HOT, LATE, MINE: what could come next
            i=len(L);U=[w('07a',k) for k in('hot','late','mine')];put(F,gapplate(px),X_(i),STY,al)
            for j,v in enumerate((17,18,23)):
                k=fade(t,U[j]-.05,U[j+1]-.05 if j<2 else U[j]+1.15,.12,.10)
                if k>0:put(F,plate(mn,v,px),X_(i),STY,al*k);put(F,gapplate(px),X_(i),STY,al*k*.6)
        n1=len(L)-1;y=STY+px*.62+15
        def newest(t0):kk=al*sm((t-t0)/.35);put(F,plate(mn,L[n1],px,2),X_(n1),STY,kk);put(F,text('the newest word',26,'oi',GOLD),min(X_(n1),1905-text('the newest word',26,'oi',GOLD).wd/2),y+26,kk,.5)
        if bars and q['id']=='07f':                                               # which word is being compared
            s.rows(F,t,L,E,X_,px,al);h=round(x['h'])%16;f=x['t']%1;k=sm((f-.40)/.08)*(1-sm((f-.92)/.06))
            if h<n1:put(F,plate(mn,L[h],px,2),X_(h),STY,al*k)
        elif bars:
            s.bars(F,q,t,x,L,X_,px,al)
            if q['id']=='07j':                                                    # the two that matter light up when they are named: TEA is there twice
                for i,k in((2,'tea'),(9,'tea'),(3,'hot')):put(F,plate(mn,L[i],px,1),X_(i),STY,al*sm((t-w('07c',k)+.10)/.22))
        elif o.get('look'):
            tq,tf,tn=w('07a','question')-.1,w('07a','find')-.12,w('07b','newest')-.1;kq=sm((t-tq)/.3);kr=1-sm((t-tf+.15)/.3)
            s.rows(F,t,L,E,X_,px,al*kr)
            if kq>0:
                for i in range(5):put(F,plate(mn,L[i],px,2),X_(i),STY,al*kq*(1-sm((t-tn)/.3)))
                if kr>0:line(F,(X_(0)-px/2+2,y-2),(X_(4)+px/2-2,y-2),2.6,GOLD,.95*al*kq*kr,.4)
            k=sm((t-tf)/.9);x0,x1=X_(n1),X_(0)-px*.30;xe=x0+(x1-x0)*k
            if k>.01:
                line(F,(x0,y),(xe,y),2.8,GOLD,.9*al,.5);line(F,(x0,y),(x0,y-10),2.8,GOLD,.9*al,.4);line(F,(xe,y),(xe+15,y-8),2.8,GOLD,.9*al,.4);line(F,(xe,y),(xe+15,y+8),2.8,GOLD,.9*al,.4)
                for i in range(n1):line(F,(X_(i),y),(X_(i),y-10),2.2,GOLD,.9*al*sm((X_(i)-xe+10)/30),.4)
            newest(tn)
        elif o.get('new'):
            s.rows(F,t,L,E,X_,px,al*(1-sm((t-w('11d','the')+.15)/.3)));newest(w('11d','the')-.10)
        else:s.rows(F,t,L,E,X_,px,al)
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
        "how much every word counts: the brightness of its lamp"
        y=STY+px*.60+10;Wt=x['w']
        for i,v in enumerate(L):
            if i==len(L)-1:continue
            e=Wt[i]
            if e<.004:continue
            h=150*e;box(F,X_(i)-17,y,X_(i)+17,y+max(2.,h),GOLD,.92*al,2.);put(F,text(num(e),27,'i',CREAM),X_(i),y+h+33,al*min(1.,.35+e*12),.5)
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
        s.t0,s.t1,s.x,s.tr,s.fo=t0,t1,x,tr,fo;s.N=text(name,56,'o',GOLD);s.W_=[text(q,31,'ir',CREAM) for q in ([words] if isinstance(words,str) else words)];s.R=[]
        for l,v in((lh,here),(lb,big)):
            if v:s.R.append((text(l,29,'oi',DIM),text([(v[0],'i',CREAM)]+([(' '+v[1],'ir',CREAM,.80)] if v[1] else []),37,'i')))
        s.rw=sum(a_.wd+12+b_.wd for a_,b_ in s.R)+54*(len(s.R)-1) if s.R else 0;s.wd=max([s.N.wd,s.rw]+[q.wd for q in s.W_]);s.h0=68+43*len(s.W_)+26;s.hr=72 if s.R else 0;s.y=yb-s.h0-s.hr
        CARDS.append(s)
    def draw(s,F,t):
        al=fade(t,s.t0,s.t1,.4,s.fo)
        if al<=0:return
        g=(sm((t-s.tr)/.35) if s.tr is not None else 1.) if s.R else 0.;x,y=s.x+30,s.y;y1=y+s.h0+s.hr*g;panel(F,s.x,y,s.x+s.wd+60,y1,al);put(F,s.N,x-2,y+66,al)
        for i,q in enumerate(s.W_):put(F,q,x,y+66+47+43*i,al*sm((t-s.t0-.15)/.35))
        if g>0:
            k=al*(g if s.tr is not None else sm((t-s.t0-.3)/.35))*sm((g-.3)/.7);yy=y+s.h0+s.hr-25;line(F,(x,y+s.h0+1),(x+s.wd,y+s.h0+1),1.4,BRASS,.65*k,0)
            for a_,b_ in s.R:put(F,a_,x,yy,k);put(F,b_,x+a_.wd+12,yy,k);x+=a_.wd+12+b_.wd+54
class Lines:
    "numbers on a plate of the same kind, one line after another: [(time, number, words), ...]; a line that begins with '=' stands under a thin line"
    def __init__(s,t1,L,x=84,yb=1000,fo=.25,size=46):
        s.t0=L[0][0];s.t1,s.x,s.fo=t1,x,fo;s.L=[];s.sz=size;y=0
        for t,n,q in L:
            eq=n.startswith('=');n=n.lstrip('=');s.L.append((t,text(n,size,'i',GOLD if eq or len(L)==1 else CREAM),[text(z,31,'ir',CREAM) for z in ([q] if isinstance(q,str) else q)],y,eq));y+=66+(14 if eq else 0)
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
# ---------------------------------------------------------------- where we are: a small list at the top left
class Where:
    """three things under each other, the one that the film is at in gold. L: [(words, comes at, gold from, gold until), ...]; t0: from when it is small; t1: gone"""
    X,Y,ST,SZ=84,74,44,45.
    def __init__(s,L,t0,t1):s.L=L;s.t0,s.t1=t0,t1;s.a=L[0][1];s.S=[(text(n,s.SZ,'o',CREAM),text(n,s.SZ,'o',GOLD)) for n,*_ in L];s.strike=[];s.away=[]
    def on(s,t):return s.t0-.4<t<s.t1
    def draw(s,F,t):
        if not s.a<t<s.t1:return
        al=fade(t,s.a,s.t1,.3,.3)*min([1.]+[max(1-sm((t-p+.3)/.3),sm((t-q)/.3)) for p,q in s.away]);k=1.-.25*sm((t-s.t0)/.45);wd=max(q[0].wd for q in s.S)*k;n=sum(1 for q in s.L if t>q[1]);h=s.ST*1.32*k;shade(F,s.X,s.Y-24,s.X+wd,s.Y+h*(n-1)+6,.62*al*sm((t-s.a)/.5),80.)
        for i,(_,t0,g0,g1) in enumerate(s.L):
            g=sm((t-g0+.12)/.3)*(1-sm((t-g1+.12)/.3)) if t>s.t0-.2 else sm((t-t0)/.2)*max(0.,1-max(0.,t-t0-.8)/.9);a_=al*sm((t-t0)/.3);y=s.Y+h*i+10*(k-.75)*4;q=.62+.38*max(0.,1-(t-s.a)*0) if t<s.t0-.2 else .62
            put(F,s.S[i][0],s.X,y,a_*(q if t>=s.t0-.2 else .9)*(1-g),0.,k);put(F,s.S[i][1],s.X,y,a_*g,0.,k)
            for j,ta,tb in s.strike:
                if j==i and ta<t<tb+.3:
                    u=sm((t-ta)/.35);x0=s.X+text('1  ',s.SZ,'o').wd*k-4;x1=s.X+s.S[i][0].wd*k+6;line(F,(x0,y-10*k-2),(x0+(x1-x0)*u,y-10*k-2),3.,GOLD,.95*al*(1-sm((t-tb)/.3)),.6)
WORDS3=Where([('token',w('03a','token')-.08,a('03b')-.2,a('04a')-.25),('embedding',w('03a','embedding')-.08,a('04a')-.25,a('05a')-.22),('weight',w('03a','weight')-.08,a('05a')-.22,a('06a')-.3)],a('03b')-.2,a('06a')-.42)
STAGES=Where([('1  look back',w('06c','looks')-.14,a('07a')-.2,w('08a','so')-.05),('2  score every word',w('06c','gives')-.14,w('08a','so')-.05,a('08e')-.2),('3  pick one',w('06c','picks')-.14,a('08e')-.2,a('08f')+1.)],a('07a')-.25,w('08e',"it's")-.12)
STAGES.away=[(w('08a','for')-.30,w('08a','working')-.10)]                          # not over the light floor with the printed answers
STAGES.strike=[(0,w('07d',"can't")-.05,w('08a','back')+.05)]
where_on=STAGES.on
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
T_TITLE=(w('02a','watch',end=1)-.05,w('02a','instead')+.25)                       # the pause in the sentence
@lab('02b')
def l02b(F,Q):
    al=fade(Q.t,T_TITLE[0],T_TITLE[1],.6,.4)
    if al<=0:return
    g=np.arange(H,dtype=np.float32);F*=(1-.80*al*np.clip((g-690)/230,0,1)**1.3)[:,None,None];put(F,text('Is the Tea Hot?',104,'o',CREAM),104,948,al);put(F,text('How a large language model works',40,'oi',CREAM),110,1012,al*sm((Q.t-T_TITLE[0]-.45)/.5))
# --- 3: tokens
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
ARM=.09                                                                         # from the lever's axle to the rod, and to the pulley at "1"
@lab('05b')
def l05b(F,Q):
    "what comes in (white), where the pulley sits, what gets through (gold), as one multiplication"
    o=Q.q['kin']['o'];u=ev(o['u'],Q.t)[1];k=ev(o['wt'][0][3],Q.t);y=lambda x,n=1:w('05a',x,n);e=w('05a',"It's")-.45
    a1=Q.f(y('number')-.25,.3,.3,e);a2=Q.f(y('pulley',2)-.1,.3,.3,e);a3=Q.f(y('end')-.2,.3,.3,e);nm=sm((Q.t-y("that's")+.05)/.35);cp=math.sqrt(1-(.04*u/ARM)**2);xp=LX+ARM*k*cp
    def bar(x,s,al,col):
        A,B=Q.p((x,-.03,LZ)),Q.p((x,-.03,LZ-.04*s))
        if al<=.004 or A is None:return
        e=11;line(F,(A[0]-e,A[1]),(A[0]+e,A[1]),2.,col,.9*al,.6);line(F,A,B,6.,col,al,.7) if abs(B[1]-A[1])>1 else None;line(F,(B[0]-e,B[1]),(B[0]+e,B[1]),2.,col,.9*al,.6)
    if a3>0:                                                                    # from the pulley down to its place on the scale
        A,B=Q.p((xp,-.055,LZ-.04*u*k-.030)),Q.p((LX+ARM*k,-.037,LZ-.0865))
        if B[1]-A[1]>10:line(F,A,(B[0],B[1]-6),1.8,CREAM,.8*a3,.5,dash=(7,6))
        poly(F,[(B[0]-9,B[1]-14),B,(B[0]+9,B[1]-14)],3.4,GOLD,a3,.7)
    bar(LX+.128,u,a1,CREAM);bar(xp-.036,u*k,a2,GOLD);O_,P_=Q.p((LX+.128,-.03,LZ)),Q.p((LX+.228,-.03,LZ));s_=(P_[0]-O_[0])/409.4;x,y0=O_[0]+24,O_[1];xn=x+146
    put(F,text('the number',29,'oi',CREAM),x+6,y0-12,a1);put(F,text(num(u),46,'i',CREAM),xn,y0+44,a1,1)
    for al,dy,sg,v,col,na in((a3,212,'\u00d7',k,CREAM,('where the pulley sits','weight')),(a2,274,'=',u*k,GOLD,('gets through',))):
        yy=y0+dy*s_;put(F,text(sg,40,'i',DIM),x-16,yy-2,al);put(F,text(num(v),46,'i',col),xn,yy,al,1);put(F,text(na[0],29,'oi',CREAM),xn+20,yy-1,al*(1-nm if len(na)>1 else 1))
        if len(na)>1:put(F,text(na[1],40,'o',GOLD),xn+20,yy,al*nm)
    # the names of the three parts, each when it is said
    si=.04*u/ARM;P=Q.p((LX+ARM,0.,LZ+.078));tag(F,P,(P[0]+118,P[1]-30),'rod',None,Q.f(Q.t0+.02,.2,.3,y('lever')-.15),0,ns=42)
    P=Q.p((LX-.058*cp,-.03,LZ+.058*si));tag(F,P,(P[0]-52,P[1]-104),'lever',None,Q.f(y('lever')-.12,.2,.3,y("there's")-.05),1,ns=42)
    P=Q.p((xp,-.055,LZ-.04*u*k));tag(F,P,(P[0]-150,P[1]+92),'pulley',None,Q.f(y('pulley')-.12,.2,.3,y('right')+.25),1,ns=42)
Term(w('05a','called')-.1,a('05b')-.4,'Weight',('how much of a number','gets through'))
colX=lambda i:-2.84+.297*i
@lab('05c')
def l05c(F,Q):
    "how far each pulley moves (gold, as in the shot before), and the sum so far: the rods move one after the other, so that everybody can add up"
    W1=model('main')['W1'][7];K_=Q.q['kin']['o']['u'];U_=ev(K_,Q.t);T=[k[0] for k in K_[1::2]];tot=0.
    for i in range(8):
        v=U_[i]*W1[i];tot+=v;x=colX(i)+ARM*W1[i]*math.sqrt(1-(.04*U_[i]/ARM)**2);A,B,c=Q.p((x-.037,-.03,LZ)),Q.p((x-.037,-.03,LZ-.04*v)),Q.p((x,-.03,LZ-.0745))
        if c is None or A is None:continue
        al=Q.f(T[i]+.06,.2)*sm((c[0]-40)/110)*sm((1880-c[0])/110)
        if al<=.004:continue
        for q in(A,B):line(F,(q[0]-8,q[1]),(q[0]+8,q[1]),2.,GOLD,.9*al,.6)
        if abs(B[1]-A[1])>1:line(F,A,B,5.,GOLD,al,.7)
        S_=text(num(v),42,'i',GOLD);box(F,c[0]-S_.wd/2-10,c[1]-36,c[0]+S_.wd/2+10,c[1]+10,(.02,.02,.02),.74*al,6.);put(F,S_,c[0],c[1],al,.5)
    al=Q.f(T[0]+.06,.3);e=sm((Q.t-T[7]-.30)/.3);S_=text(num(-8.88),58,'i',GOLD).wd;B,C=text('added together so far',27,'ir',CREAM),text('all eight added together',27,'ir',CREAM);panel(F,84,908,84+30+S_+20+max(B.wd,C.wd)+30,1000,al);put(F,text(num(tot),58,'i',GOLD),114+S_,975,al,1);put(F,B,134+S_,970,al*max(0.,1-2*e));put(F,C,134+S_,970,al*max(0.,2*e-1))
Lines(w('05c','when')-.18,[(w('05c','pulley')-.15,'384','pulleys'),(w('05c','every',2)-.05,'312','steps on the tablets'),(w('05c','a')-.05,'36','small settings'),(w('05c','seven')-.1,'=732','numbers in this machine'),(w('05c','hundred',2)-.15,'=175 billion','in GPT-3')])
@lab('05j')
def l05j(F,Q):
    "the red mark on the white ring of a drum: the small setting at the end of a string"
    P=Q.p((-.463,-.075,.85+.27*5+.0235));al=Q.f(Q.t0+.12)
    if P:x,y=P;ring(F,x,y,34.,3.,GOLD,al);line(F,(x+31,y-14),(x+262,y-118),2.,CREAM,.9*al);A,B=text('the bias: a number',44,'oi',CREAM),text('added to the sum',44,'oi',CREAM);shade(F,x+268,y-164,x+280+A.wd,y-55,.66*al,60.);put(F,A,x+274,y-122,al);put(F,B,x+274,y-70,al)
Term(w('05c','parameters')-.12,a('06a')-.42,'Parameters',('all the numbers in a model','that can be adjusted'),('732',''),('175 billion',''))
# --- 6: the ring
Term(w('06a','called')-.12,w('06b','great')-.75,'Context window','the text it can use for an answer',('16','tokens'),('2,048','tokens'))
# --- helpers for the inside of the machine
SCORE=.0805                                                                     # a rod stands this much higher for a score of 1 (metres)
def inset(F,X0,Y0,px,mn,v,al,part,col=GOLD,fs=30,gap=36.,nc=CREAM,k=1.,nums=1):
    "a tablet drawn large, with one group of its steps in gold and their numbers under (or over) them: K, V top; Q, R bottom"
    if al<=.004:return
    s=px/.21;put(F,plate(mn,v,px),X0,Y0,al);m=model(mn);top=part in 'KV';n0,n=dict(K=(0,2),V=(2,4),Q=(0,3),R=(3,4))[part];st=.035 if top else .03
    for i in range(n):
        e=m[part][v][i];x0,x1=X0+(-.105+st*(n0+i))*s,X0+(-.105+st*(n0+i+1))*s;y=Y0-(.10+.025*e)*s if top else Y0+(.10-.025*e)*s;line(F,(x0+2,y),(x1-2,y),5.,col,al*k,.5)
        if not nums:continue
        q=(i%2)*gap;xm=(x0+x1)/2
        yy=(Y0-.128*s-14-q) if top else (Y0+.128*s+14+fs*.75+q);line(F,(xm,y-6 if top else y+6),(xm,yy+7 if top else yy-fs*.75-6),1.4,CREAM,.65*al*k,.3);put(F,text(num(e),fs,'i',nc),xm,yy,al*k,.5)
def note(F,x,y,parts,al,ax=0,size=38,pad=26.,d=.66):
    "a few words over the picture, on a patch of shade"
    S_=text(parts,size,'oi',CREAM);x0=x-S_.wd*ax;shade(F,x0-6,y-size*.95,x0+S_.wd+6,y+size*.35,d*al,60.);put(F,S_,x0,y,al);return S_.wd
def rowv(Q):
    "the word under the pins, how much it counts, and whether the pins are down: (number of the word in the ring, word, amount, 0..1)"
    h=int(round(Q.x['h']))%16;L=list(Q.x['ctx']);v=L[h] if h<len(L) else None;f=Q.x['t']%1;return h,v,Q.x['a'],(sm((f-.46)/.06)*(1-sm((f-.93)/.05)) if v is not None else 0.)
def apart(h,v,new=0):
    "how far the numbers of a word (and its place in the ring) are from the three that the newest word looks for"
    m=model('main');K=m['K'][v]+[.5*math.sin(2*math.pi*h*3/16)];return sum(abs(p-q) for p,q in zip(m['Q'][new],K))
# --- 7: it looks back
@lab('07e')
def l07e(F,Q):
    "the three steps of IS that say what to look for"
    y=lambda x,n=1:w('07b',x,n);tb=Q.q['p']['tab'][0];t1=y('three')-.12;corner(F,Q,tb,0,'main',Q.f(t1),(1.,.93,.74),(Q.t-t1)/.7,part='Q',fs=38,rows=0,wd=7.)
    at=tabf(tb,Q.t);E=[Q.p(at(-.105+.03*i,-.1262)) for i in range(4)];yb=E[0][1]+66
    for i0,i1,t0,tx,dy in((0,2,y('kind')-.25,'what kind of word',0),(2,3,y('whereabouts')-.15,'whereabouts in the ring',58)):
        a_=Q.f(t0);x0,x1=E[i0][0]+8,E[i1][0]-8;xm=(x0+x1)/2;bracket(F,x0,x1,yb,-13,a_,GOLD);line(F,(xm,yb),(xm,yb+14+dy),1.7,GOLD,a_,.4);note(F,xm+40 if dy==0 else xm-44,yb+52+dy,tx,a_,1 if dy==0 else 0,42)
@lab('07g')
def l07g(F,Q):note(F,84,256,'brightness of the lamps',Q.f(w('07b','lamp')-.35),0,33)
def pins(F,Q,al):
    "the two white pins read what kind of word it is, and that is what is compared. The words stay where they are, the bracket goes with the pins"
    N=[Q.n[f'A.fu.{i}'] for i in (0,1)];P=[Q.p((*n[:2],n[2]+.004)) for n in N];T_=Q.p((*N[0][:2],1.452))
    if al<=0 or not T_ or not all(P):return
    x0,x1=P[0][0]-16,P[1][0]+16;y=max(p[1] for p in P);c=(CREAM,.95*al,.6)
    for a,b in(((x0,y-34),(x0,y+4)),((x0,y+4),(x1,y+4)),((x1,y+4),(x1,y-34)),((T_[0]-30,T_[1]),(x0,y-14))):line(F,a,b,2.4,*c)
    S_=text('what kind of word',38,'oi',CREAM);x=T_[0]-42-S_.wd;box(F,x-12,T_[1]-24,T_[0]-30,T_[1]+24,(.02,.02,.02),.78*al,6.);put(F,S_,x,T_[1]+11,al)
def pinv(F,Q,al):
    "the four coloured pins read the numbers that go down to the dials: the coloured wheels of the next picture"
    P=[Q.p((*n[:2],n[2]+.004)) for n in(Q.n[f'A.fu.{i}'] for i in(3,4,5,6))]
    if al<=0 or not all(P):return
    x0,x1=P[0][0]-16,P[3][0]+16;y=max(p[1] for p in P)+14;c=(CREAM,.95*al,.6);S_=text('four numbers for the dials',38,'oi',CREAM);x=(x0+x1)/2;box(F,x-S_.wd/2-12,y+12,x+S_.wd/2+12,y+60,(.02,.02,.02),.78*al,6.);put(F,S_,x,y+47,al,.5)
    for a,b in(((x0,y-30),(x0,y)),((x0,y),(x1,y)),((x1,y),(x1,y-30)),((x,y),(x,y+12))):line(F,a,b,2.4,*c)
@lab('07h')
def l07h(F,Q):
    "how far THE, TEA and HOT are from the three numbers of IS, and how bright their lamps get"
    pins(F,Q,Q.f(w('07b','the',8)-.05,.3));pinv(F,Q,Q.f(w('07b','match',2)+.20))
    x,y=1452,560
    for i,(wd,n,h,v) in enumerate((('the',8,1,1),('tea',1,2,9),('hot',1,3,17))):
        t0=w('07b',wd,n)+.10;al=Q.f(t0,.25);d=apart(h,v);a_=math.exp(-2.5*d);yy=y+i*96
        if al<=0:continue
        if i==0:panel(F,x-40,y-66,1868,y+2*96+42,al)
        put(F,text(VOC[v],44,'ob',CREAM),x,yy,al);put(F,text([(num(d),'i',CREAM),('  apart','oi',CREAM,.84)],42,'i'),x+122,yy,al*sm((Q.t-t0-.12)/.25))
        g=al*sm((Q.t-t0-.3)/.3);cx,cy=x+366,yy-14;c=[min(1.,.16+1.35*a_)*q for q in (1.,.90,.68)]
        if g>0:shape(F,cx-70,cy-70,cx+70,cy+70,lambda xx,yy_:np.hypot(xx-cx,yy_-cy)-15,2.,(1.,.80,.45),.95*g*a_,70.);dot(F,cx,cy,17.,c,g);ring(F,cx,cy,17.,1.6,BRASS,.8*g,0)
def chain(F,Q,i,a_,g0,g1,g2,wd=4.):
    "number i of a word on its way: g0 the rim of the coloured wheel, g1 down the shaft to the dial, g2 the rim of the dial (each 0..1: how much of it has been drawn)"
    c,e=Q.n[f'B.w.{i}'],Q.n[f'B.hs.{i}'];c_=2*math.atan2(c[5],c[6]);G_=[2*math.pi*j/60 for j in range(61)]
    if g0>0:trace(F,Q,[place(c,(.053*math.cos(u-1.2-c_),.053*math.sin(u-1.2-c_),0)) for u in G_],g0,a_,foot=0,tip=0,wd=wd)
    if g1>0:trace(F,Q,[tuple(c[:3]),tuple(e[:3]),(e[0],e[1]-.116,e[2])],g1,a_,foot=0,tip=0,wd=wd)
    if g2>0:trace(F,Q,[(e[0]+.0585*math.cos(u+1.6),e[1]-.116,e[2]-.0585*math.sin(u+1.6)) for u in G_],g2,a_,foot=0,tip=0,wd=wd)
def wheelrim(Q):c=Q.n['B.sw'];return [(c[0]+.0508*math.cos(-1.2+2*math.pi*i/60),c[1]+.0508*math.sin(-1.2+2*math.pi*i/60),c[2]) for i in range(61)]
@lab('07i')
def l07i(F,Q):
    "at the left the word that is under the pins, its four numbers and how much they count. In gold what the voice names: the four coloured wheels that take up the numbers, and the way down to the four dials. Then the wheel that does it"
    t=Q.t;y=lambda x,n=1:w('07c',x,n);n=Q.n;h,v,a_,k=rowv(Q);tu=y('and')+.10;up=1-sm((t-tu)/.5);al=Q.f(Q.t0+.05)*up
    if al>0:
        tw,ts=y('four')-.10,y('added')-.10
        for i in range(4):chain(F,Q,i,al,(t-tw-.06*i)/.4,(t-ts-.06*i)/.5,(t-ts-.45-.06*i)/.4)
        ks=[(h_,v_,snap(y('four')+.35,1)+2*BEAT*j) for j,(h_,v_) in enumerate(((0,0),(1,1),(2,9)))];X0,Y0,px=236,474,270.;shade(F,X0-150,Y0-240,X0+150,Y0+250,.72*al,90.)
        q=al*sm((t-ks[0][2]+.10)/.25);s_=px/.21;yb=Y0-.128*s_-20;bracket(F,X0-.035*s_+3,X0+.105*s_-3,yb,14,q,GOLD);line(F,(X0+.035*s_,yb),(X0+.035*s_,yb-14),1.7,GOLD,q,.4);put(F,text([('the word\u2019s ','oi',CREAM),('four numbers','oi',GOLD)],36,'oi'),84,yb-28,q)
        for j,(h_,v_,e) in enumerate(ks):
            q=al*fade(t,e-.42,(ks[j+1][2]-.42) if j<2 else 1e9,.18,.12);a2=math.exp(-2.5*apart(h_,v_))
            if q>0:inset(F,X0,Y0,px,'main',v_,q,'V',k=sm((t-e+.10)/.2),nums=0);put(F,text([('counts ','oi',CREAM,.80),(num(a2),'i',GOLD)],50,'i'),X0,Y0+232,q*sm((t-e-.05)/.2),.5)
    t0=snap(y('and')+2.2,1);al=Q.f(y('the',2)-.15,.25)                          # the camera comes to the wheel that does it; then HOT is under the pins, and the wheel stands far out
    if al>0:
        x_,y_=560,238;b_=Q.f(t0+.08,.2);shade(F,x_-470,y_-26,x_+10,y_+58+92*b_,.5*al,48.);put(F,text('the better the match,',38,'oi',CREAM),x_,y_,al,1);put(F,text([('the further out ','oi',CREAM),('this wheel','oi',GOLD),(' sits','oi',CREAM)],38,'oi'),x_,y_+46,al,1)
        put(F,text([('HOT','ob',CREAM,.86),('   counts ','oi',CREAM,.80),(num(math.exp(-2.5*apart(3,17))),'i',GOLD)],56,'i'),x_,y_+134,b_,1);t1=y('more')+.02;trace(F,Q,wheelrim(Q),(t-t1)/.5,Q.f(t1,.1),foot=0,tip=0,wd=4.6)
Term(w('07c','called')-.10,w('07c','here')+.35,'Attention',('how much each word counts','for the next one'),('1','wheel'),('9,216',''),lh='here',lb='GPT-3 would need')
@lab('07k')
def l07k(F,Q):
    "the rims of the four grey discs in gold, and what makes them turn further; then the way from the coloured wheels down to the dials"
    t0=Q.t0+.12;al=Q.f(t0,.25)
    for i in range(4):
        d=Q.n[f'B.disc.{i}'];trace(F,Q,[(d[0]+DISC*math.cos(2.4-2*math.pi*j/72),d[1]-.006,d[2]+DISC*math.sin(2.4-2*math.pi*j/72)) for j in range(73)],(Q.t-t0-.55-.08*i)/.5,al,foot=0,tip=0,wd=4.6)
    ts=w('07d','get')-.10
    for i in range(4):chain(F,Q,i,al,0,(Q.t-ts-.05*i)/.4,(Q.t-ts-.35-.05*i)/.3)
    x,y=84,600;shade(F,x-6,y-44,x+470,y+66,.70*al,70.);put(F,text('the better the match,',40,'oi',CREAM),x,y,al);put(F,text([('the further ','oi',CREAM),('these discs','oi',GOLD),(' turn','oi',CREAM)],40,'oi'),x,y+50,al)
DISC=.128
@lab('07l')
def l07l(F,Q):
    "the rim of the little wheel in gold while it is named, and what it does"
    t0=w('07d','this')-.10;al=Q.f(t0,.1,.3,w('07d','lift')-.02);trace(F,Q,wheelrim(Q),(Q.t-t0)/.55,al,foot=0,tip=0,wd=6.)
    al=Q.f(t0+.15,.25,.3,w('07d','lift')-.02);x,y=1336,300;shade(F,x-6,y-44,x+280,y+66,.62*al,70.);put(F,text([('this wheel','oi',GOLD),(' turns','oi',CREAM)],42,'oi'),x,y,al);put(F,text('the four discs',42,'oi',CREAM),x,y+52,al)
# --- 8: every word gets a score
def dialnums(F,Q,al,off=(108,108,108,96),size=42):
    "what the four dials show"
    for i in range(4):
        p=Q.p(Q.n[f'B.hst.{i}'][:3])
        if p:put(F,text(num(Q.x['u'][i]),size,'i',CREAM),p[0]+off[i],p[1]-14,al*sm((1050-p[1])/40)*sm((p[0]+60)/60)*sm((1800-p[0])/80))
RODZ=lambda i:.22+.04*i
def rodnotes(F,Q,al,x,tx=34):
    "the eight rods that lead to the wall: the lower four come from the dials, the upper four from the newest word. x: where they are marked (metres)"
    if al<=0:return
    for i0,i1,s_,c in((0,3,'from the dials',GOLD),(4,7,'from the newest word',CREAM)):
        A,B=Q.p((x,-.12,RODZ(i1)+.012)),Q.p((x,-.12,RODZ(i0)-.012))
        if not(A and B and 40<A[0]<1760):continue
        line(F,(A[0]+12,A[1]),(A[0],A[1]),2.2,c,al,.5);line(F,(A[0],A[1]),(B[0],B[1]),2.2,c,al,.5);line(F,(B[0],B[1]),(B[0]+12,B[1]),2.2,c,al,.5);S_=text(s_,tx,'oi',c);ym=(A[1]+B[1])/2+tx*.32;xx=A[0]-18-S_.wd
        if xx<30:continue
        box(F,xx-12,ym-tx*.95,xx+S_.wd+12,ym+tx*.42,(.02,.02,.02),.74*al,6.);put(F,S_,xx,ym,al)
@lab('08b')
def l08b(F,Q):
    u=w('08a','but');dialnums(F,Q,Q.f(Q.t0+.12)*(1-sm((Q.t-u-1.5)/.5)));al=Q.f(Q.t0+.05)*(1-sm((Q.t-u-1.1)/.4))
    for j,(k,v) in enumerate((('tea',9),('hot',17))):                             # the two words that count most
        t0=w('08a',k)-.05;q=al*sm((Q.t-t0)/.25);X0,Y0=236,350+232*j
        if q>0:shade(F,X0-130,Y0-90,X0+130,Y0+130,.55*q,60.);put(F,plate('main',v,190.),X0,Y0,q);put(F,plate('main',v,190.,1),X0,Y0,q*max(0.,1-max(0.,Q.t-t0-.4)/.8)**1.6)
def num_card(t0,t1,n,words,**k):return Lines(t1,[(t0,n,words)],size=60,**k)
num_card(w('08a','working')+.05,a('08b')-.58,'96','weights')
@lab('08e')
def l08e(F,Q):rodnotes(F,Q,Q.f(Q.t0+.04,.15),-2.40,40)
W1R=lambda h:model('main')['W1'][h]
def part(F,c,v,al,size=36):
    "what one pulley does to the string: pulls it in (gold) or lets it out (blue)"
    if al<=.004 or c is None:return
    B=text(num(v,plus=1),size,'i',GOLD if v>0 else COOL);box(F,c[0]-B.wd/2-10,c[1]-size*.92,c[0]+B.wd/2+10,c[1]+size*.36,(.02,.02,.02),.80*al,6.);put(F,B,c[0],c[1],al,.5)
_sw={}
def total(F,Q,v,al,tx='all eight added up',x=84,y=908):
    if al<=0:return
    S_=text('\u22128.88',58,'i',GOLD).wd;B=text(tx,31,'ir',CREAM);panel(F,x,y,x+30+S_+20+B.wd+30,y+92,al);put(F,text(num(v),58,'i',GOLD),x+30+S_,y+67,al,1);put(F,B,x+50+S_,y+61,al)
@lab('08f')
def l08f(F,Q):
    "row 9 while the camera rides along it: what each rod and pulley do to the string, and what it comes to"
    W_=W1R(9);U_=ev(Q.q['kin']['o']['u'],Q.t);tot=0.;y=lambda x,n=1:w('08b',x,n)
    for i in range(8):
        v=U_[i]*W_[i];tot+=v;c=Q.p((colX(i)+.045,-.02,.85+.27*9-.092))
        if c is None:continue
        part(F,c,v,Q.f(Q.t0+.35)*sm((c[0]-110)/120)*sm((1810-c[0])/120)*min(1.,abs(U_[i])/max(1e-6,abs(UEND[i]))*2.),40)
    total(F,Q,tot,Q.f(y('adds')-.15,.3,.02))
    a1=Q.f(y('some')-.05,.25);note(F,1836,926,[('gold','oi',GOLD),(' pulls the string in','oi',CREAM)],a1,1,38);note(F,1836,980,[('blue','oi',COOL),(' lets it out','oi',CREAM)],Q.f(y('in'),.25),1,38)
UEND=[.97,-.45,.60,-.53,-.86,.54,-.36,-.02]
def drumout(F,Q,h,al,tx,col=CREAM):
    "beside the bar that leaves the end of string h: is the movement passed on?"
    P=Q.p((-.245,-.0068,.85+.27*h))
    if P is None or al<=0:return
    x,y=P[0]+6,P[1]-78;S_=text(tx,46,'oi',col);box(F,x-18,y-46,x+S_.wd+18,y+20,(.02,.02,.02),.78*al,8.);put(F,S_,x,y,al)
@lab('08g')
def l08g(F,Q):
    "row 9: over the limit, so its bar moves"
    t1=w('08b','passes')-.05;total(F,Q,sum(p*q for p,q in zip(ev(Q.q['kin']['o']['u'],Q.t),W1R(9))),Q.f(Q.t0,.02,.2));al=Q.f(t1+.12);P=Q.p((-.52,-.05,.85+.27*9+.0915))
    trace(F,Q,[(-.445,-.0068,.85+.27*9),(-.295+.02*Q.x['z'][9],-.0068,.85+.27*9)],(Q.t-t1)/.4,Q.f(t1),foot=0,tip=1,wd=6.);drumout(F,Q,9,al,'passed on',GOLD)
@lab('08h')
def l08h(F,Q):
    "row 5: under the limit, the catch holds it"
    t1=w('08b','nothing')-.05;tc=w('08b','catch')-.05;total(F,Q,sum(p*q for p,q in zip(ev(Q.q['kin']['o']['u'],Q.t),W1R(5))),Q.f(Q.t0+.05,.2,.2));zb=.85+.27*5
    r=math.radians(35)-math.asin(.0046/.1135);c=Q.n['C.fin.5'];p=Q.p((c[0]+.1135*math.cos(r),-.0810,c[2]+.1135*math.sin(r)));A=Q.f(tc,.2)
    if p:ring(F,p[0],p[1],26.,4.,GOLD,A);line(F,(p[0]+26,p[1]),(p[0]+76,p[1]),3.,GOLD,A,.6);note(F,p[0]+92,p[1]+13,'held here',A,0,42)
    drumout(F,Q,5,Q.f(t1),'nothing passed on')
Term(w('08b','string',3)-.1,a('08d')-.30,'Neuron',('adds up numbers,','and stops small sums'),('12',''),('4.7 million',''))
@lab('08j','08k')
def l08j(F,Q):
    "which of the twelve strings pass something on: gold for those that do. First IS THE TEA HOT, then IS THE CAT ASLEEP"
    a1=Q.f(Q.t0+(.08 if Q.q['id']=='08j' else .12),.2,.08);n=0
    for h in range(12):
        P=Q.p((-.52,-.06,.85+.27*h+.0915));on=Q.x['y'][h]>.004;n+=on
        if P is None:continue
        if on:ring(F,P[0],P[1],40.,5.,GOLD,a1);R=Q.p((-.02,-.0068,.85+.27*h));line(F,(P[0]+46,R[1]) if R else P,(P[0]+118,R[1]) if R else P,6.,GOLD,a1,.6)
        else:ring(F,P[0],P[1],40.,2.,DIM,.55*a1)
    tx='IS THE TEA HOT ?' if Q.q['id']=='08j' else 'IS THE CAT ASLEEP ?';x,y=1836,150;S_=text(tx,46,'ob',CREAM);shade(F,x-S_.wd-10,y-50,x+6,y+86,.72*a1,70.);put(F,S_,x,y,a1,1);put(F,text([(str(n),'i',GOLD),(' of 12','i',CREAM)],44,'i'),x,y+66,a1,1)
num_card(w('08d','weights')-.45,w('08d','each')-.25,'288','more weights')
@lab('08l')
def l08l(F,Q):
    "the bar of string 9 on its way through the second wall"
    zb=.85+.27*9;a1=Q.f(w('08d','goes')-.10);trace(F,Q,[(-.40+.02*Q.x['z'][9],-.02,zb-.004),(5.15,-.02,zb-.004)],(Q.t-w('08d','goes')+.1)/1.5,a1,foot=0,tip=Q.t<w('08d','goes')+1.4,wd=5.)
# --- the rods: how high they are
ROD0=3.93
def score(Q,k):return Q.x['rod'][k]/SCORE if Q.q['kin']['s']=='warm' else Q.x['L'][k]/.08     # with hot tea the rods shake, and then what counts is how high they stand
def rods(F,Q,L,zero=1,al0=1.,size=52,t1=None):
    "L: [(word, time from which its score is shown)]: a bar from the zero line to the rod's height, and the score"
    if zero:
        V=[p for p in(Q.p((-1.+.1*i,-.105,ROD0)) for i in range(71)) if p];A,B=V[0],V[-1];al=al0*Q.f(min(t for _,t in L)-.4,.5)
        x0,x1=max(-20,A[0]),min(1940,B[0]);y0=A[1]+(x0-A[0])*(B[1]-A[1])/(B[0]-A[0]);y1=A[1]+(x1-A[0])*(B[1]-A[1])/(B[0]-A[0]);line(F,(x0,y0),(x1,y1),1.5,CREAM,.55*al,.5,dash=(10,9));put(F,text('0',28,'i',DIM),24,y0+(24-x0)*(y1-y0)/(x1-x0)-9,al)
    for v,t0 in L:
        k=VOC.index(v);h=Q.x['rod'][k];x=-.05+.22*k;up=h>0;P=Q.p((x,-.115,ROD0+h+(.172 if up else -.012)));al=al0*Q.f(t0-.05)
        if P is None:continue
        Z=Q.p((x+.106,-.115,ROD0));T_=Q.p((x+.106,-.115,ROD0+h));line(F,Z,T_,5.,GOLD,.95*al,.5);line(F,(T_[0]-9,T_[1]),(T_[0]+9,T_[1]),2.,GOLD,al,.4);S_=text(num(score(Q,k)),size,'i',GOLD);yy=P[1] if up else P[1]+48;box(F,P[0]-S_.wd/2-10,yy-size*.86,P[0]+S_.wd/2+10,yy+size*.20,(.02,.02,.02),.66*al,6.);put(F,S_,P[0],yy,al,.5)
@lab('08n')
def l08n(F,Q):
    "HOT's string lifts HOT's rod; then all of them"
    y=lambda x,n=1:w('08d',x,n);xs=-.05+.22*17;a1=Q.f(y('string',2)-.2,.3,.3,y('and')+.1);c=ev(Q.q['cam'],Q.t,'lin');P=Q.p((xs-.102,-.034,min(3.86,c[5]-.02)))
    if P:x,y_=P[0]-150,P[1]+150;line(F,(P[0]-7,P[1]+8),(x+10,y_-20),2.,CREAM,.9*a1);ring(F,P[0],P[1],10.,2.2,CREAM,.95*a1);note(F,x,y_,[('HOT','ob',CREAM),('\u2019s string','oi',CREAM)],a1,1,40)
    trace(F,Q,[(xs-.102,-.034,.9),(xs-.102,-.034,3.90)],1.,.75*a1,foot=0,tip=0,wd=3.4)
    rods(F,Q,[('HOT',y('rod')-.1)],zero=Q.t>y('and')-.3)
Term(w('08d','that')-.10,w('08d','cheese')-.25,'Score',('one for every word;','the highest wins'),('24',''),('50,257',''))
@lab('08o')
def l08o(F,Q):
    y=lambda x,n=1:w('08d',x,n);t2=y('with',2)-.15;t3=y('perhaps')-.15;rods(F,Q,[('HOT',Q.t0-9.),('CHEESE',y('cheese')-.05),('NOT',y('not')-.05),('PERHAPS',y('perhaps')-.05)],al0=1.)
    a_=Q.f(t2,.3,.3,t3);note(F,960,214,[('THE TEA IS ','ob',CREAM),('NOT','ob',GOLD),(' HOT','ob',CREAM)],a_,.5,48)
# --- 9: it picks one
@lab('09a')
def l09a(F,Q):
    "the bar: a gold line along it when it is named"
    y=lambda x,n=1:w('08e',x,n);rods(F,Q,[(v,Q.t0-9.) for v in('HOT','CHEESE','NOT','PERHAPS')]);z=Q.n['D.bail'][2];a1=Q.f(y('this')-.08,.25);trace(F,Q,[(-.35,-.135,z-.012),(5.25,-.135,z-.012)],(Q.t-y('this')+.08)/.6,a1*(1-.55*sm((Q.t-y('lands')-.6)/.4)),foot=0,tip=0,wd=5.)
# --- 9 goes on: the photograph in the ring
def quad(Q,j,w_=.196,h_=.196,z=1.25,o=.006):
    "the four corners of a sheet that stands in place j of the ring"
    an=Q.x['slot'][j];c,s=math.cos(an),math.sin(an);return [Q.p((-5.3+(.785+u*w_/2)*c-o*s,.15+(.785+u*w_/2)*s+o*c,z+v*h_/2)) for u,v in((-1,1),(1,1),(1,-1),(-1,-1))]
def frame(F,Q,j,al,wd=4.,col=GOLD,**k):
    P=quad(Q,j,**k)
    if al>.004 and all(P):poly(F,P+P[:2],wd,col,al)
    return P
def frames(F,Q,L,al,**k):
    "edges round several sheets, L from the back to the front"
    if al<=.004:return
    for n,j in enumerate(L):
        B=[quad(Q,i,**k) for i in L[n+1:]];B=[b for b in B if all(b)]
        if B:G=F.copy();M=np.zeros(F.shape[:2],np.uint8);[cv2.fillPoly(M,[np.round(np.array(b)).astype(np.int32)],1) for b in B]
        frame(F,Q,j,al,**k)
        if B:F[M>0]=G[M>0]
_sq={}
def numlist(F,x0,y0,vals,t,t0,al,head,dy=46.,n=13,step=.045):
    "a list of numbers on a plate, as TEA had one: head = a word, or a small picture"
    if al<=.004:return
    g=dy*sum(sm((t-t0-step*i)/.2) for i in range(n));panel(F,x0-92,y0-88,x0+92,y0+g+22,al)
    if isinstance(head,str):put(F,text(head,34,'ob',CREAM),x0,y0-34,al,.5)
    else:h_,w_=head.shape[:2];a0,b0=round(x0-w_/2),round(y0-80);G=F[b0:b0+h_,a0:a0+w_];G*=1-al;G+=head*al
    for i,v in enumerate(vals[:n]):
        k=al*sm((t-t0-step*i)/.2);last=i==n-1 and len(vals)>n;S_=text('\u2026' if last else num(v),32,'i',CREAM);put(F,S_,x0+(46 if not last else S_.wd/2),y0+30+dy*i-(8 if last else 0),k,1)
@lab('09g')
def l09g(F,Q):
    "one of the squares and its own list of numbers: the colours in it. Beside it the list of a word"
    if 'p' not in _sq:
        im=cv2.imread(X+'/tex/sq_2.jpg')[...,::-1].astype(np.float32)/255;_sq['p']=cv2.resize(im,(66,66),interpolation=cv2.INTER_AREA);_sq['n']=cv2.resize(im,(4,4),interpolation=cv2.INTER_AREA).reshape(-1).tolist()
    y=lambda x,n=1:w('08f',x,n);t1=y('every')-.12;t2=y('word')-.35;a1=Q.f(t1,.25);P=frame(F,Q,12,a1);x0=402.
    if all(P):line(F,(P[1][0],(P[1][1]+P[2][1])/2),(x0+92,(P[1][1]+P[2][1])/2),2.,GOLD,.9*a1*sm((Q.t-t1-.15)/.3))
    m=model('main');numlist(F,x0,160.,_sq['n'],Q.t,t1+.35,Q.f(t1+.2,.3),_sq['p'],step=.09)
    q=Q.f(t2,.3)
    if q>0:numlist(F,x0-206,160.,list(m['K'][9])+list(m['V'][9])+list(m['Q'][9])+list(m['R'][9]),Q.t,t2-.6,q,'TEA')
@lab('09h')
def l09h(F,Q):
    "gold edges round the squares with the steam; one that stands in front hides what lies behind it"
    frames(F,Q,(11,12,13),Q.f(w('08f','squares',2)-.25,.35))
@lab('09k')
def l09k(F,Q):rods(F,Q,[('HOT',w('09a','highest')-.15),('PERHAPS',w('09a','every')-.1)])
@lab('09n')
def l09n(F,Q):
    "what is seen here: the cams on which the rods stand"
    P=Q.p((1.608,.22,.455));al=Q.f(Q.t0+.12,.25)
    if P:x,y=1010,846;line(F,(x+150,y-46),(P[0],P[1]),2.4,CREAM,.95*al,.7);ring(F,P[0],P[1],9.,2.4,CREAM,.95*al);note(F,x,y,'these cams shake the rods',al,0,44)
@lab('09p')
def l09p(F,Q):rods(F,Q,[('PERHAPS',Q.t0+.15),('HOT',Q.t0+.15)])
@lab('09q')
def l09q(F,Q):rods(F,Q,[('PERHAPS',Q.t0-9.),('HOT',Q.t0-9.)])
Term(w('09b','called')-.1,a('10a')-.42,'Temperature',('how often the model picks','a word with a lower score'))
# --- 10: the training
Term(w('10b','trained')-.1,w('10b','take')-.24,'Training',('changing the numbers until','the answers come out right'),('56','questions'),tr=w('10b','fifty-six')-.12)
@lab('10j')
def l10j(F,Q):rods(F,Q,[('ROUND',Q.t0+.15),('HOT',Q.t0+.15)])
def arrow(F,P,R,al,col=GOLD,wd=4.6):
    "from P to R, with a head"
    d=math.dist(P,R)
    if al<=.004 or d<4:return
    u=((R[0]-P[0])/d,(R[1]-P[1])/d);k=min(19.,.6*d);n=(-u[1],u[0]);poly(F,[P,(R[0]-u[0]*2,R[1]-u[1]*2)],wd,col,al);poly(F,[(R[0]-k*(u[0]+.62*n[0]),R[1]-k*(u[1]+.62*n[1])),R,(R[0]-k*(u[0]-.62*n[0]),R[1]-k*(u[1]-.62*n[1]))],wd,col,al)
_end={}
@lab('10j2')
def l10j2(F,Q):
    "beside every pulley the way it has to go: on the string of HOT (gold) the way that lifts its rod, on the other strings (blue) the way that lets theirs down a little"
    if 'n' not in _end:_end['a'],_end['n']=(Q.S.kin(Q.q,Q.q[k]+e)['nodes'] for k,e in(('t0',.02),('t1',-.001)))
    al=Q.f(w('10b','which')-.12,.3);c=ev(Q.q['cam'],Q.t,Q.q.get('ease','io'));A,B=_end['a'],_end['n']
    if al<=0:return
    for v in range(14,21):
        for h in range(12):
            k=f'D.pul.{v}.{h}'
            if k not in A:continue
            p=A[k][:3];P=Q.p(Q.n[k][:3]);d3=[B[k][i]-A[k][i] for i in range(3)]
            if not P or not(-40<P[0]<W+40 and -20<P[1]<H+20) or max(map(abs,d3))<1e-5:continue
            R=Q.p([Q.n[k][i]+d3[i]*(.01/max(1e-9,math.dist(d3,(0,0,0)))) for i in range(3)]);u=(R[0]-P[0],R[1]-P[1]);l=math.hypot(*u);u=(u[0]/l,u[1]/l);hot=v==17;L=clip_(2600*math.dist(d3,(0,0,0)),46,118);r=.024*c[6]/36*W/math.dist(c[:3],p)+26;x,y=P[0]+r,P[1]
            arrow(F,(x-u[0]*L/2,y-u[1]*L/2),(x+u[0]*L/2,y+u[1]*L/2),al,GOLD if hot else COOL,6. if hot else 4.2)
clip_=lambda x,a_,b_:max(a_,min(b_,x))
@lab('10j3')
def l10j3(F,Q):
    "HOT's score goes up, the others go down a little: the numbers with an arrow beside each"
    y=lambda x,n=1:w('10b',x,n);rods(F,Q,[('ROUND',Q.t0-9.),('HOT',Q.t0-9.)]);rods(F,Q,[(v,Q.t0+.25) for v in('LATE','ASLEEP','REAL')],zero=0)
    for wd in('HOT','LATE','ASLEEP','ROUND','REAL'):
        k=VOC.index(wd);up=wd=='HOT';a_=Q.f(y('goes')-.1 if up else y('others')-.1,.3);P=Q.p((-.05+.22*k,-.115,ROD0+Q.x['rod'][k]+.172))
        if P:x,y1=P[0]+text(num(score(Q,k)),52,'i',GOLD).wd/2+30,P[1]-18;arrow(F,(x,y1+(28 if up else -22)),(x,y1-(28 if up else -22)),a_,GOLD if up else COOL,6. if up else 5.)
RIGHT=json.load(open(X+'/data/right.json'))
class Rounds:
    "how many rounds of the training, and which of the 56 questions it gets right by then: a small field of cards"
    SH=['10n','10o','10p','10q','10r','10s','10t','10u','10v'];SET=dict(r0=0,r15=15,r30=30,r100=100)
    def __init__(s,S):s.S=S
    def n(s,q,t):
        k=q['kin']
        if q['id']=='10v':return 800.
        return float(s.SET[k['s']]) if k['s'] in s.SET else ev(k['o']['round'],t,'lin')
    def draw(s,F,q,t):
        if q['id'] not in s.SH:return
        al=fade(t,s.S.by['10n']['t0']+.05,s.S.by['10v']['t1'],.4,.3)
        if al<=0:return
        n=int(round(s.n(q,t)));bits=RIGHT[min(800,n)];ok=bits.count('1');x,y=118,868;panel(F,x-34,y-136,x+540,y+176,al)
        put(F,text(str(n),66,'i',CREAM),x,y-58,al);wd=text(str(n),66,'i',CREAM).wd;put(F,text('round of training' if n==1 else 'rounds of training',31,'ir',CREAM),x+wd+16,y-58,al)
        for i in range(56):
            c,rw=i//7,i%7;X0,Y0=x+c*38,y-28+rw*25;on=bits[i]=='1'
            if on:box(F,X0-2,Y0-2,X0+34,Y0+21,GOLD,.16*al,4.);box(F,X0,Y0,X0+32,Y0+19,GOLD,.97*al,2.)
            else:box(F,X0,Y0,X0+32,Y0+19,(.62,.56,.46),.36*al,2.)
        put(F,text([(str(ok),'i',GOLD if ok==56 else CREAM),(' of 56','i',CREAM)],38,'i'),x+326,y+66,al);put(F,text('questions right',26,'ir',CREAM),x+327,y+102,al)
HI=(1.,.84,.46)
@lab('10w','10x')
def l10w(F,Q):
    "the four steps at the corner of seven tablets, as they are after so many rounds: things in gold, properties in blue"
    y=lambda x,n=1:w('10d',x,n);T0=dict(tb0=Q.t0+.35,tb1=Q.t0+.35,tb2=y('moon')-.05,tb3=y('train')-.05,tb4=y('hot')-.05,tb5=y('late')-.05,tb6=y('asleep')-.05)
    for tb in Q.q['p']['tab']:
        r=int(ev(tb['rounds'],Q.t,'step')) if 'rounds' in tb else 800;i=int(tb['o'][-1]);t0=T0[f'tb{i}'] if Q.q['id']=='10w' else Q.t0-9.;corner(F,Q,tb,tb['v'],f'r{r}' if r<800 else 'main',Q.f(t0,.3,.08 if Q.q['id']=='10w' else .3),HI if i<4 else COOL,1.,0,wd=6.)
    if Q.q['id']=='10x':                                                          # what the two groups have in common
        for tbs,tx,col,t0 in(((0,3),'things',HI,y('nobody')-.1),((4,6),'words that describe a thing',COOL,y('nobody')+.25)):
            A,B=(tabf(Q.q['p']['tab'][i],Q.t) for i in tbs);p,q=Q.p(A(-.105,-.150)),Q.p(B(.105,-.150));al=Q.f(t0,.3,.3)
            if p and q:yb=max(p[1],q[1])+20;bracket(F,p[0],q[0],yb,-14,al,col);note(F,(p[0]+q[0])/2,yb+50,[(tx,'oi',CREAM)],al,.5,40)
        for n,(tbs,col) in enumerate((((0,1,2,3),HI),((4,5,6),COOL))):bundle(F,Q,tbs,col,y('words',2)-.05+.55*n,918)
def bundle(F,Q,tbs,col,t0,yc,side=2900.):
    "the corners of several tablets come down and lie close under each other, so that you see how much alike they are"
    T_=Q.q['p']['tab'];A,B=(tabf(T_[i],Q.t) for i in (tbs[0],tbs[-1]));p,q=Q.p(A(-.105,-.10)),Q.p(B(.105,-.10))
    if not(p and q) or Q.t<t0:return
    xc=(p[0]+q[0])/2;al0=Q.f(t0,.3,.3);shade(F,xc-.06*side-40,yc-70,xc+.06*side+40,yc+70,.80*al0,70.)
    for n,i in enumerate(tbs):
        L=model('main')['R'][T_[i]['v']];at=tabf(T_[i],Q.t);k=sm((Q.t-t0-.14*n)/.85);al=Q.f(t0+.14*n,.12,.3);P=[]
        if al<=0:continue
        for j,e in enumerate(L):
            z=.025*max(-1.2,min(1.2,e))
            for x in(-.015+.03*j,-.015+.03*(j+1)):
                a_=Q.p(at(x,-.10+z));b_=(xc+(x-.045)*side,yc-z*side+13*(n-(len(tbs)-1)/2))
                P.append((a_[0]+(b_[0]-a_[0])*k,a_[1]+(b_[1]-a_[1])*k))
        grow(F,P,1.,.92*al,col,3.4+1.2*k,0,0)
@lab('10z','10B1')
def l10z(F,Q):
    "the pulley that is pushed to the middle, and its weight"
    k=0 if Q.q['id']=='10z' else 1;W_=Q.q['kin']['o']['wt'][k];v=ev(W_[3],Q.t);P=Q.p(place(Q.n[f'D.pul.17.{W_[2]}'],(0,-.006,0)));al=Q.f(Q.t0+.15)
    if P:
        x,y=P[0]+104,P[1]+176;S_=text(num(v),62,'i',GOLD);N_=text('weight',38,'oi',CREAM);d=math.hypot(96,96);line(F,(P[0]+42*.62,P[1]+42*.78),(x+8,y-74),2.,CREAM,.9*al);ring(F,P[0],P[1],42.,2.4,CREAM,al);box(F,x-14,y-76,x+max(S_.wd,N_.wd)+16,y+44,(.02,.02,.02),.80*al,8.);put(F,N_,x,y-34,al);put(F,S_,x,y+28,al)
@lab('10A1')
def l10A1(F,Q):rods(F,Q,[('PERHAPS',Q.t0+.15),('HOT',Q.t0+.15)])
Lines(a('10f')-.36,[(w('10e','any')-.05,'384','pulleys, pushed to the middle one at a time'),(w('10e','still')-.1,'378','times it said THE TEA IS HOT'),(w('10e','perhaps')-.15,'6','times it said THE TEA IS PERHAPS HOT')])
num_card(w('10f','huge')-.15,w('10f','when')-.30,'300 billion','tokens of text, for GPT-3')
# --- 11: making things up
STEAM=[k for k,s_ in enumerate(json.load(open(X+'/data/cards.json'))['sol']) if 'steam' in s_.lower() and k not in(13,15,26,53,84,89)]      # the answers that talk of steam as if it were there; six more use the word to say that they see none
import random as _rnd
def home_(k):
    "where answer k lies on the floor and how it is turned: the same sums as home() in props.py"
    r=_rnd.Random(f'sol{k}');i,j=k%10,k//10;x=-1.25+(i-4.5)*.262+r.uniform(-.004,.004);y=-5.+(4.5-j)*.205+r.uniform(-.004,.004);r.random();return x,y,math.radians(r.uniform(-1.6,1.6))
HOME=[home_(k) for k in range(100)]
@lab('11c')
def l11c(F,Q):
    "the answers that tell of steam get a gold edge, one after the other"
    t0=w('11a','sixty-nine')-.12
    for n,k in enumerate(STEAM):
        al=Q.f(t0+.012*n,.18,.2)
        if al<=0:continue
        x,y,a_=HOME[k];c,s_=math.cos(a_),math.sin(a_);P=[Q.p((x+c*u-s_*v,y+s_*u+c*v,.003)) for u,v in((-.105,.074),(.105,.074),(.105,-.074),(-.105,-.074))]
        if all(P) and max(p[0] for p in P)>-20 and min(p[0] for p in P)<W+20 and min(p[1] for p in P)<H+20:poly(F,P+P[:2],5.,(1.,.62,.10),al,.35)
num_card(w('11a','sixty-nine')-.12,a('11b')-.36,'69 of 100','talk about steam')
@lab('11k')
def l11k(F,Q):rods(F,Q,[('TEA',w('11d','tea',2)-.1)])
@lab('11q')
def l11q(F,Q):rods(F,Q,[('TEA',Q.t0-9.)])
Term(w('11e','called')-.1,w('11e','it',2)-.25,'Hallucinating',('making something up, and','saying it like a fact'))
T_AG=w('11e','it',2)-.10;AGAIN=Where([('1  look back',T_AG,T_AG,w('11e','worked')-.05),('2  score every word',T_AG,w('11e','worked')-.05,w('11e','and')-.05),('3  pick one',T_AG,w('11e','and')-.05,w('11e','no')+.1)],T_AG-2.,w('11e','no')-.05)
def page(F,Q,al):
    "the page that the chatbot has looked up"
    P=frame(F,Q,14,al,w_=.205,h_=.1833)
    if all(P):p,q=P[1],P[2];x,y=p[0]-150,(p[1]+q[1])/2+120;S_=text('a page it looked up',38,'oi',CREAM);line(F,(p[0]-4,(p[1]+q[1])/2),(x,y-14),2.,GOLD,.9*al);shade(F,x-S_.wd-14,y-40,x+4,y+16,.70*al,60.);put(F,S_,x-10,y,al,1)
@lab('11z')
def l11z(F,Q):page(F,Q,Q.f(snap(w('11h','chatbot')-.05,.5)+.10,.25))
@lab('11Z1')
def l11Z1(F,Q):
    t=w('11h','window',end=1);al=Q.f(w('11h','find')-.1,.3)
    if Q.t<t+.3:page(F,Q,1-sm((Q.t-t)/.3))
    if al>0:frames(F,Q,(11,12,13),al);frame(F,Q,14,al,w_=.205,h_=.1833)
# --- 12: how big
@lab('12a')
def l12a(F,Q):
    "what a layer is: a line round attention, one round the neurons when they are named; at \"layer\" one round both"
    def rect(x0,x1,z0,z1,y,m=0.):
        P=[Q.p((x,y,z)) for x in(x0,x1) for z in(z0,z1)]
        if not all(P):return None
        return min(p[0] for p in P)-m,min(p[1] for p in P)-m,max(p[0] for p in P)+m,max(p[1] for p in P)+m
    U=rect(-4.27,-3.06,.30,2.64,-.40);N=rect(-.67,-.37,.745,4.0,-.05)
    if not(U and N):return
    U=[U[0],max(30.,U[1]),U[2],min(H-62.,U[3])];N=[N[0],max(38.,N[1]),N[2],N[3]];L=[U[0]-16,N[1]-16,N[2]+16,U[3]+16];tl=w('12a','layer')-.10;q=1-.55*sm((Q.t-tl)/.35)
    def outline(r,t0,al,wd):
        x0,y0,x1,y1=r;grow(F,[(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)],sm((Q.t-t0)/.55),al*Q.f(t0,.08,.3),GOLD,wd,0,0)
    outline(U,w('12a','attention')-.06,q,4.);outline(N,w('12a','neurons')-.10,q,4.);outline(L,tl,1.,5.)
    g=Q.f(w('12a','attention')+.05,.25,.3);x,y=(U[0]+U[2])/2,U[1]-20;S_=text('attention',46,'oi',CREAM)
    if g>0:shade(F,x-S_.wd/2,y-36,x+S_.wd/2,y+8,.62*g,46.);put(F,S_,x,y,g,.5)
    g=Q.f(w('12a','neurons')+.05,.25,.3);x,y=N[2]+34,(N[1]+N[3])/2+10;S_=text('neurons',42,'oi',CREAM)
    if g>0:shade(F,x,y-36,x+S_.wd,y+8,.74*g,46.);put(F,S_,x,y,g)
Term(w('12a','layer')-.15,w('12a',"they're")-.35,'Layer',('attention, and the neurons','that come after it'),('1',''),('96',''),tr=w('12a','one')-.2)
Lines(a('12b')-.62,[(w('12a','two')-.15,'240,000,000','machines like this one'),(w('12a','wales')-.15,'20,779 km\u00b2','the area of Wales')])
# --- 13: the whole machine once more, with the names its parts have in a language model, and how many of them there are in GPT-3 (Brown and others, 2020)
#        part in the room, writing (x, y of the name), the end of the line at the writing, name, what it is, how many
PLATE=[((1.95,-.05,4.80),(1060,58),(1060+70,164),'tokens','the pieces of text it knows','24 here, 50,257 in GPT-3'),
       ((3.05,-.05,4.69),(1480,58),(1480+70,164),'embeddings','the numbers for each token','13 here, 12,288 in GPT-3'),
       ((-.05+.22*4,-.05,.85+.27*4),(1010,926),(1010+70,890),'parameters','every number in the model','732 here, 175 billion in GPT-3'),
       ((-5.3,-.70,1.20),(70,926),(70+70,890),'context window','the tokens in the ring','16 here, 2,048 in GPT-3'),
       ((-3.365,-.15,2.183),(230,58),(230+70,164),'attention','how much each word counts','1 wheel here, 9,216 in GPT-3'),
       ((-.52,-.02,.888+.27*9),(646,58),(646+70,164),'neurons','they stop small sums','12 here, 4.7 million in GPT-3'),
       ((-.05+.22*21,-.05,3.98),(1480,926),(1480+70,890),'scores','the highest wins','24 here, 50,257 in GPT-3'),
       ((-2.245,-1.63,.79),(540,926),(540+70,890),'temperature','how often a lower score is picked','the tea here, a setting in a chatbot')]
B0_=math.ceil((TL['dur']-19.9)/BEAT-1e-6)+2;B_PLATE=[B0_+i for i in range(8)]                 # the names come on the notes of the music (beats, see tempo.py)
T_PLATE=(B0_*BEAT-1.1,TL['dur']-1.3)
@lab('13e')
def l13e(F,Q):
    al=fade(Q.t,T_PLATE[0],T_PLATE[1],1.2,.9)
    if al<=0:return
    F*=1-.46*al;g=np.arange(H,dtype=np.float32);F*=(1-.45*al*(np.clip((260-g)/200,0,1)+np.clip((g-800)/160,0,1)))[:,None,None]
    for i,(p,(x,y),e,name,what,n) in enumerate(PLATE):
        A=al*sm((Q.t-B_PLATE[i]*BEAT+.12)/.36);P=Q.p(p)
        if A<=.004:continue
        d=math.hypot(e[0]-P[0],e[1]-P[1]);u=((e[0]-P[0])/d,(e[1]-P[1])/d);line(F,(P[0]+u[0]*9,P[1]+u[1]*9),e,2.5,GOLD,.95*A);ring(F,P[0],P[1],9.,2.8,GOLD,A)
        put(F,text(name,44,'o',GOLD),x,y,A);put(F,text(what,26,'ir',CREAM),x+1,y+38,A);put(F,text(n,26,'ir',CREAM),x+1,y+73,A)
# --- the end: on black, after the last picture
CREDITS=[('Is the Tea Hot?',74,'o',CREAM,0),('Made by Claude, as prompted by Ethan Mollick.',30,'oi',CREAM,76),('Voice: ElevenLabs.',30,'oi',CREAM,46),
         ('Everything the machine says in the film was worked out with its own 732 numbers.',23,'ir',DIM,88),('To compare two words, this machine measures how far apart their numbers are. The big models multiply them instead.',23,'ir',DIM,36),
         ('The chatbot\u2019s answers are real: twelve with the photo and a hundred without it, asked for in December 2026.',23,'ir',DIM,36),
         ('The music was written by Claude and is played from recorded notes by Versilian Studios, the University of Iowa and FreePats.',23,'ir',DIM,36),
         ('Sounds of the machine: recordings by Brian MacIntosh, Kenney, rubberduck, bart, isaiah658 and Luke.RUSTLTD, on OpenGameArt.',23,'ir',DIM,36),
         ('The numbers for GPT-3: Brown and others, \u201cLanguage Models are Few-Shot Learners\u201d, 2020.',23,'ir',DIM,36),
         ('Wales: Terrain Tiles (Mapzen, AWS), from EU-DEM (Copernicus) and Environment Agency data; coast and towns from Natural Earth.',23,'ir',DIM,36)]
CRED=10.5
def credits(F,u):
    "u: seconds after the last picture"
    al=fade(u,.2,CRED-.1,.9,.9);y=(H-sum(c[4] for c in CREDITS))/2+10
    for i,(s_,sz,f,c,d) in enumerate(CREDITS):y+=d;put(F,text(s_,sz,f,c),W/2,y,al*sm((u-.2-.12*i)/.7),.5)
class Over:
    def __init__(s,S=None):s.S=S or Shots();s.strip=Strip(s.S);s.rounds=Rounds(s.S) if 'Rounds' in globals() else None
    def draw(s,F,t):
        q=s.S.at(t);s.strip.draw(F,q,t)
        if s.rounds:s.rounds.draw(F,q,t)
        [L_.draw(F,t) for L_ in(WORDS3,STAGES,AGAIN)]
        if q['id'] in LAB:LAB[q['id']](F,Q_(s.S,q,t))
        for c in CARDS:
            if c.t0<t<c.t1:c.draw(F,t)
        return F
def stills():
    D=os.environ.get('EX_STILLS','/home/user/x/v3/all');L={}
    for f in sorted(os.listdir(D)):
        if f.endswith('.jpg'):i,t=f[:-4].split('_');L.setdefault(i,[]).append((float(t),D+'/'+f))
    return L
if __name__=='__main__':
    out,sp=sys.argv[1:3];os.makedirs(out,exist_ok=True);O=Over();L=stills()
    for q in sp.split(','):
        i,_,t=q.partition('@')
        for t0,f in(L[i] if not t else [min(L[i],key=lambda e:abs(e[0]-float(t)))]):
            tt=float(t) if t else t0;F=cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255;O.draw(F,tt);cv2.imwrite(f'{out}/{i}_{tt:06.2f}.jpg',(np.clip(F,0,1)*255+.5).astype(np.uint8)[...,::-1],[1,93])
