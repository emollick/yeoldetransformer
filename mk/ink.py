# ink.py : lettering, leader lines, arrows, dimensions, little charts, drawn over the rendered sheet with skia.
# run with LD_LIBRARY_PATH=/home/user/w/mk/stub
import skia,math,re,numpy as np
F='/home/user/w/mk/fonts/'
FONTS=dict(h='IM_Fell_Double_Pica_2.ttf',hi='IM_Fell_Double_Pica_1.ttf',sc='IM_Fell_English_SC_1.ttf',t='Old_Standard_TT_2.ttf',i='Old_Standard_TT_1.ttf',b='Old_Standard_TT_3.ttf',n='La_Belle_Aurore_1.ttf',s='Nothing_You_Could_Do_1.ttf')
_tf={};_ft={}
def tface(k):
    if k not in _tf:_tf[k]=skia.Typeface.MakeFromFile(F+FONTS[k])
    return _tf[k]
def font(k,size):
    q=(k,round(size*4))
    if q not in _ft:
        f=skia.Font(tface(k),size);f.setSubpixel(True);f.setEdging(skia.Font.Edging.kAntiAlias);f.setHinting(skia.FontHinting.kNone);_ft[q]=f
    return _ft[q]
INK=(42,34,31);VERM=(205,58,34);BLUE=(44,72,128);PENCIL=(122,114,108);GREEN=(30,92,70);WHITE=(250,245,234);BRASS=(160,112,30)
def col(c,a=1.):return skia.Color4f(c[0]/255,c[1]/255,c[2]/255,max(0,min(1,a)))
def ease(x):x=max(0.,min(1.,x));return x*x*(3-2*x)
def prog(t,t0,d=.6):return max(0.,min(1.,(t-t0)/d)) if d>0 else float(t>=t0)
def fade(t,t0,t1,a=.4,b=.4):
    """0..1 envelope: in at t0 over a seconds, out ending at t1 over b seconds"""
    return min(ease((t-t0)/a) if a>0 else float(t>=t0),ease((t1-t)/b) if b>0 else float(t<t1))
class Ink:
    def __init__(s,img,scale=1.):
        """img: (h,w,3) uint8. scale: size of this frame relative to 1920x1080 (all coordinates below are in 1920x1080 units)"""
        s.h,s.w=img.shape[:2];s.k=scale;a=np.empty((s.h,s.w,4),np.uint8);a[...,:3]=img;a[...,3]=255;s.a=a
        s.sf=skia.Surface(a,colorType=skia.kRGBA_8888_ColorType);s.c=s.sf.getCanvas();s.c.scale(scale,scale)
    def done(s):s.sf.flushAndSubmit() if hasattr(s.sf,'flushAndSubmit') else None;return s.a[...,:3]
    # -------- basics
    def pen(s,c=INK,w=1.6,a=1.,dash=None,cap=True,join=True,blend=None):
        p=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w);p.setColor4f(col(c,a))
        if cap:p.setStrokeCap(skia.Paint.kRound_Cap)
        if join:p.setStrokeJoin(skia.Paint.kRound_Join)
        if dash:p.setPathEffect(skia.DashPathEffect.Make(list(dash),0))
        if blend=='mul':p.setBlendMode(skia.BlendMode.kMultiply)
        return p
    def fill(s,c=INK,a=1.,mul=False):
        p=skia.Paint(AntiAlias=True);p.setColor4f(col(c,a))
        if mul:p.setBlendMode(skia.BlendMode.kMultiply)
        return p
    def trim(s,path,k,k0=0.):
        """the part of a path between fractions k0 and k of its length"""
        if k>=1 and k0<=0:return path
        o=skia.Path();rec=skia.StrokeRec(skia.StrokeRec.kHairline_InitStyle);e=skia.TrimPathEffect.Make(max(0.,k0),min(1.,max(k,k0+1e-4)))
        if e is None:return path
        ms=skia.PathMeasure(path,False);L=ms.getLength();r=ms.getSegment(L*max(0.,k0),L*min(1.,max(k,k0+1e-4)),o,True);return o
    def line(s,pts,c=INK,w=1.6,a=1.,k=1.,k0=0.,dash=None,close=False,curve=False):
        if k<=0 or a<=0:return
        p=skia.Path();pts=[tuple(map(float,q[:2])) for q in pts];p.moveTo(*pts[0])
        if curve and len(pts)>2:
            for i in range(len(pts)-1):
                p0=pts[max(0,i-1)];p1=pts[i];p2=pts[i+1];p3=pts[min(len(pts)-1,i+2)]
                p.cubicTo(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6,p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6,*p2)
        else:
            for q in pts[1:]:p.lineTo(*q)
        if close:p.close()
        s.c.drawPath(s.trim(p,k,k0),s.pen(c,w,a,dash))
    def poly(s,pts,c=INK,a=1.,mul=False):
        p=skia.Path();p.moveTo(*map(float,pts[0][:2]))
        for q in pts[1:]:p.lineTo(*map(float,q[:2]))
        p.close();s.c.drawPath(p,s.fill(c,a,mul))
    def rect(s,x,y,w,h,c=INK,a=1.,mul=False,r=0,stroke=None):
        R=skia.Rect.MakeXYWH(x,y,w,h);p=s.fill(c,a,mul) if not stroke else s.pen(c,stroke,a)
        s.c.drawRoundRect(R,r,r,p) if r else s.c.drawRect(R,p)
    def dot(s,p,r=4,c=INK,a=1.):
        if a>0:s.c.drawCircle(float(p[0]),float(p[1]),r,s.fill(c,a))
    def ring(s,p,r,c=VERM,w=2.6,a=1.,k=1.,seed=0,ry=None):
        """a ring drawn round something by hand: not quite closed, overshoots a little"""
        if k<=0 or a<=0:return
        rr=np.random.default_rng(seed);ph=rr.random()*6.28;e=rr.random()*.06+.02;n=64;P=[]
        for i in range(n+1):
            f=i/n;an=ph+f*2*math.pi*1.06;q=1+e*math.sin(2*an+ph)+.03*(f-.5);P.append((p[0]+r*q*math.cos(an),p[1]+(ry or r)*q*math.sin(an)))
        s.line(P,c,w,a,ease(k),curve=True)
    # -------- text. markup: *italic* , ^{sup} _{sub} , ~vermilion~ , `blue`
    def runs(s,str_,base='t',c=INK):
        o=[];st=dict(f=base,c=c);buf='';i=0
        def fl():
            nonlocal buf
            if buf:o.append((buf,st['f'],st['c'],0));buf=''
        while i<len(str_):
            ch=str_[i]
            if ch=='*':fl();st['f']=('i' if st['f']==base else base);i+=1
            elif ch=='~':fl();st['c']=(VERM if st['c']==c else c);i+=1
            elif ch=='`':fl();st['c']=(BLUE if st['c']==c else c);i+=1
            elif ch in '^_' and i+1<len(str_) and str_[i+1]=='{':
                fl();j=str_.index('}',i);o.append((str_[i+2:j],st['f'],st['c'],1 if ch=='^' else -1));i=j+1
            else:buf+=ch;i+=1
        fl();return o
    def width(s,str_,size,f='t'):
        return sum(font(ff,size*(.66 if k else 1)).measureText(tx) for tx,ff,_,k in s.runs(str_,f))
    def text(s,x,y,str_,size=26,f='t',c=INK,a=1.,al='l',k=1.,rot=0.,halo=0.,sp=0.):
        """k: 0..1 written on from left to right. al: l c r. halo: soft paper-coloured surround so that lettering stays clear of the drawing"""
        if k<=0 or a<=0:return 0
        R=s.runs(str_,f,c);W=s.width(str_,size,f)+sp*max(0,len(str_)-1);x0=x-(W/2 if al=='c' else W if al=='r' else 0);cv=s.c;cv.save()
        if rot:cv.rotate(rot,x,y)
        if k<1:
            e=W*1.12*k-W*.06;soft=max(18,W*.06);sh=skia.GradientShader.MakeLinear([skia.Point(x0+e-soft,0),skia.Point(x0+e+soft,0)],[skia.ColorBLACK,skia.ColorTRANSPARENT]);cv.saveLayer(None,None)
        if halo:
            for tx,ff,cc,q in R:pass
            hp=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=halo*2,StrokeJoin=skia.Paint.kRound_Join);hp.setColor4f(col((246,238,222),.86*a));hp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,halo*.45))
            q=x0
            for tx,ff,cc,kk in R:
                fo=font(ff,size*(.66 if kk else 1));cv.drawString(tx,q,y-(size*.36*kk if kk>0 else size*.16*kk),fo,hp);q+=fo.measureText(tx)
        q=x0
        for tx,ff,cc,kk in R:
            fo=font(ff,size*(.66 if kk else 1));yy=y-(size*.36 if kk>0 else -size*.16 if kk<0 else 0)
            if sp:
                for ch in tx:cv.drawString(ch,q,yy,fo,s.fill(cc,a));q+=fo.measureText(ch)+sp
            else:cv.drawString(tx,q,yy,fo,s.fill(cc,a));q+=fo.measureText(tx)
        if k<1:
            p=skia.Paint(Shader=sh,BlendMode=skia.BlendMode.kDstIn);cv.drawRect(skia.Rect.MakeLTRB(x0-200,y-size*2,x0+W+200,y+size*1.2),p);cv.restore()
        cv.restore();return W
    def para(s,x,y,lines,size=26,lead=1.32,k=1.,**kw):
        n=len(lines)
        for i,l in enumerate(lines):
            kk=max(0,min(1,k*n-i));s.text(x,y+i*size*lead,l,size,k=kk,**kw)
    # -------- drawing furniture
    def arrow(s,a,b,c=VERM,w=3.2,al=1.,k=1.,head=13,tail=False):
        if k<=0 or al<=0:return
        a=np.array(a[:2],float);b=np.array(b[:2],float);b=a+(b-a)*ease(k);d=b-a;L=np.hypot(*d)
        if L<1.5:return
        u=d/L;n=np.array([-u[1],u[0]]);hd=min(head,L*.6);e=b-u*hd*.75
        s.line([a,e],c,w,al)
        s.poly([b,b-u*hd+n*hd*.42,b-u*hd*.72,b-u*hd-n*hd*.42],c,al)
        if tail:s.dot(a,w*1.1,c,al)
    def leader(s,p,q,label='',size=24,f='i',c=INK,k=1.,a=1.,w=1.3,dot=3.4,side=None,run=26,halo=5,sub=None,subc=BLUE,lc=None):
        """a leader line from a dot on the part at p to lettering near q. side 'l' or 'r' = which way the text runs from q"""
        if k<=0 or a<=0:return
        side=side or ('r' if q[0]>=p[0] else 'l');sg=1 if side=='r' else -1;e=(q[0]+sg*run,q[1])
        s.line([p,q,e],(250,243,228),w+3.5,a*.55,min(1,k*1.8));s.line([p,q,e],lc or c,w,a,min(1,k*1.8));s.dot(p,dot,lc or c,a*min(1,k*4))
        kk=max(0,(k-.45)/.55);tx=e[0]+sg*8
        s.text(tx,e[1]+size*.32,label,size,f,c,a,'l' if side=='r' else 'r',kk,halo=halo)
        if sub:s.text(tx,e[1]+size*.32+size*1.02,sub,size*.86,f,subc,a,'l' if side=='r' else 'r',kk,halo=halo)
    def dim(s,p,q,off,label,size=22,c=INK,k=1.,a=1.,w=1.2,f='i'):
        """dimension line between p and q, set off sideways by off pixels"""
        if k<=0 or a<=0:return
        p=np.array(p[:2],float);q=np.array(q[:2],float);d=q-p;L=max(1e-6,np.hypot(*d));u=d/L;n=np.array([u[1],-u[0]]);P=p+n*off;Q=q+n*off;m=(P+Q)/2;kk=ease(k)
        g=6 if off>0 else -6
        s.line([p+n*g*.6,P+n*g],c,w*.8,a,kk);s.line([q+n*g*.6,Q+n*g],c,w*.8,a,kk)
        wd=s.width(label,size,f)/2+8;h=max(0,L/2-wd) if L/2>wd+14 else L/2
        s.line([P,P+u*h],c,w,a,kk);s.line([Q,Q-u*h],c,w,a,kk)
        for e,v in((P,u),(Q,-u)):s.poly([e,e+v*11+n*3.2,e+v*11-n*3.2],c,a*kk)
        if h<L/2-1:s.text(m[0],m[1]+size*.33,label,size,f,c,a,'c',max(0,(k-.3)/.7),halo=5)
        else:
            o=m+n*(size*.75*(1 if off>0 else -1));s.text(o[0],o[1]+size*.33,label,size,f,c,a,'c',max(0,(k-.3)/.7),halo=5)
    def title(s,t,num,name,sub,x=96,y=118,a=1.):
        """the heading of a sheet: number, plain name, and (in blue) what it is called in the trade"""
        k=ease(t/.9);s.text(x,y-46,num,23,'i',PENCIL,a,k=k,halo=6)
        s.text(x,y,name,56,'h',INK,a,k=k,halo=8);W=s.width(name,56,'h')
        s.line([(x,y+16),(x+max(W,200),y+16)],INK,1.2,a,ease((t-.35)/.7))
        s.text(x,y+52,sub,30,'hi',BLUE,a,k=ease((t-.6)/.8),halo=7)
    def block(s,num,of,name,a=1.,k=1.,scale='as drawn'):
        """title block, bottom right corner"""
        if a<=0 or k<=0:return
        x,y,w,h=1496,968,340,66;s.rect(x-2,y-2,w+4,h+4,(246,238,222),.82*a)
        s.rect(x,y,w,h,INK,a,stroke=1.6);s.line([(x,y+34),(x+w,y+34)],INK,1,a);s.line([(x+212,y),(x+212,y+h)],INK,1,a)
        s.text(x+12,y+23,'THE ANSWERING MACHINE',13.2,'b',INK,a);s.text(x+12,y+56,name,18,'i',INK,a);s.text(x+222,y+24,f'Sheet {num} of {of}',16,'i',INK,a);s.text(x+222,y+56,scale,16,'i',INK,a)
