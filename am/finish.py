# finish.py FRAMES_DIR MIX.wav OUT.mp4 [--from a --to b]   grade pass, lettering, mux
import sys,os,json,subprocess,argparse,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter
A=argparse.ArgumentParser();A.add_argument('frames');A.add_argument('mix');A.add_argument('out');A.add_argument('--from',dest='a',type=int,default=0);A.add_argument('--to',dest='b',type=int,default=10**9);A.add_argument('--card',default='');A.add_argument('--crf',default='16');A.add_argument('--still',default='');A.add_argument('--labels',default='');A.add_argument('--film',default='film.json');A.add_argument('--frj',default='fr.json');A.add_argument('--nograde',action='store_true');A.add_argument('--grain',type=float,default=.008);a=A.parse_args();GRAIN=a.grain
H=os.path.dirname(os.path.abspath(__file__));W,HH=1920,1080;PH=804;PY=(HH-PH)//2
F=json.load(open(H+'/'+a.film));fr=json.load(open(H+'/'+a.frj));words=fr['words'];fl=fr['f'];N=len(fl)
font=lambda s:ImageFont.truetype(H+'/font.ttf',s)
def spaced(d,x,y,s,f,fill,sp): # draw letterspaced, returns end x
    for c in s:d.text((x,y),c,font=f,fill=fill,anchor='ls');x+=d.textlength(c,font=f)+sp
    return x-sp
def wid(s,f,sp):
    d=ImageDraw.Draw(Image.new('L',(4,4)));return sum(d.textlength(c,font=f)+sp for c in s)-sp
QC=(188,178,156);AC=(240,206,132);f30=font(34);SP=5;GAP=22;BIG=64;by=PY+PH+(HH-PY-PH)//2+12
ws=[wid(w,f30,SP) for w in words];tot=sum(ws)+GAP*(len(words)-1)+(BIG-GAP);x=(W-tot)/2;XS=[]
for i,w in enumerate(words):XS.append(x);x+=ws[i]+(BIG if i==4 else GAP)
def wordimg(i):
    im=Image.new('RGBA',(W,HH),(0,0,0,0));spaced(ImageDraw.Draw(im),XS[i],by,words[i],f30,(*(QC if i<5 else AC),255),SP);return im
WI=[]
for i in range(len(words)):
    im=np.asarray(wordimg(i)).astype(np.float32);ys,xs=np.nonzero(im[...,3]);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;WI.append((y0,y1,x0,x1,im[y0:y1,x0:x1,:3],im[y0:y1,x0:x1,3:]/255))
rng={};_q=0
for z in F['shots']:_m=round(z['dur']*24);rng[z['id']]=(_q,_q+_m);_q+=_m
def when(id,sec=0.):return rng[id][0]+sec*24
def clock(id,mt): # first frame of a shot at which the machine clock has reached mt
    a0,b0=rng[id];return next((i for i in range(a0,b0) if fl[i][1]>=mt),b0)
# the corner thermometer: the sampling temperature each word really had, joined by straight lines; it agrees with the dial wherever the dial can be read
_A=[(0,1.2),(rng['tea'][1],1.2),(when('cup'),1.0),(clock('bail',5*24+17.5),1.0),(clock('q2',6*24+17.5),.9),(when('bang'),.8),(clock('the',8*24+17.5),.7),(clock('tea3',9*24+17.5),.6),(when('cool1'),.5),(when('cool1',4.3),.35),(when('cold',-1.2),.15),(N,.15)]
TM=list(np.interp(np.arange(N),[x for x,_ in _A],[y for _,y in _A]))
first={};
for i,o in enumerate(fl):
    for k in range(o[3]):first.setdefault(k,i)
# the question's words come up as their tablets are called, HOT when its tablet is on the hook
for k,(id,sec) in {0:('keys',1.7),1:('mag',1.2),2:('ride0',.3),3:('chute',.75),11:('hot',4.05)}.items():first[k]=round(when(id,sec))
def title_layer(txt,size,sp,cy):
    f=font(size);w=wid(txt,f,sp);im=Image.new('RGBA',(W,HH),(0,0,0,0));spaced(ImageDraw.Draw(im),(W-w)/2,cy,txt,f,(244,230,196,255),sp)
    al=np.asarray(im)[...,3].astype(np.float32)/255;sh=np.asarray(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))).astype(np.float32)/255;sh2=np.asarray(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40))).astype(np.float32)/255
    return np.asarray(im).astype(np.float32)[...,:3],al[...,None],np.clip(sh*.9+sh2*1.3,0,.82)[...,None]
TT=title_layer('THE ANSWERING MACHINE',48,24,by-7);T2=title_layer('A SMALL LANGUAGE MODEL, 42 FEET LONG',25,9,by+37)
tt=[t for t in F['txt'] if t[0]=='title'][0]
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
TEA={}
def tea(T,col=QC):
    c=round(20+(T-.15)*200/3);key=(c,col)
    if key not in TEA:
        s=f'TEA {c}°C';f=font(31);w=wid(s,f,4.5);im=Image.new('RGBA',(W,HH),(0,0,0,0));spaced(ImageDraw.Draw(im),W-64-w,by,s,f,(*col,255),4.5);im=np.asarray(im).astype(np.float32);ys,xs=np.nonzero(im[...,3]);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;TEA[key]=(y0,y1,x0,x1,im[y0:y1,x0:x1,:3],im[y0:y1,x0:x1,3:]/255)
    return TEA[key]
def put(fb,L,k):
    if k<=0:return
    y0,y1,x0,x1,c,al=L;r=fb[y0:y1,x0:x1];r[:]=r*(1-al*k)+c*al*k
def card():
    L=json.load(open(a.card)) if a.card else [];im=Image.new('RGB',(W,HH),(0,0,0));d=ImageDraw.Draw(im);y=HH/2-(len(L)-1)*29
    for s in L:
        size,col,sp=s.get('size',34),tuple(s.get('col',QC)),s.get('sp',4);f=font(size);spaced(d,(W-wid(s['t'],f,sp))/2,y+size*.35,s['t'],f,col,sp);y+=s.get('dy',58)
    return np.asarray(im).astype(np.float32)
CARD=card() if a.card else None;CN=round(8.5*24) if a.card else 0
_yy,_xx=np.mgrid[0:PH,0:W].astype(np.float32);_r=np.sqrt(((_xx-W/2)/(W/2))**2+((_yy-PH/2)/(PH/2*1.35))**2);VIG=(1-.17*np.clip((_r-.45)/.85,0,1)**2*(3-2*np.clip((_r-.45)/.85,0,1)))[...,None].astype(np.float32)
_g=np.random.default_rng(7);GR=[gaussian_filter(_g.normal(0,1,(PH,W)).astype(np.float32),.55) for _ in range(6)] if GRAIN else []
GR=[(x/x.std())[...,None] for x in GR]
def grade(pic,i):
    p=pic/255.
    w=np.clip((p[...,2]-np.maximum(p[...,0],p[...,1]))*4.,0,1)[...,None];l=(p@np.array([.2126,.7152,.0722],np.float32))[...,None]
    p=p+(l-p)*(.24*w);p=p*(1-.08*w)                                    # blued steel, not blue paint
    q=np.clip(p*np.clip((l-.70)/.22,0,1),0,1);sm=Image.fromarray((q*255).astype(np.uint8)).reduce(4).filter(ImageFilter.GaussianBlur(4.2)).resize((W,PH),Image.BILINEAR)
    p=1-(1-p)*(1-np.asarray(sm,np.float32)/255.*np.array([1.,.80,.56],np.float32)*.09)      # a little light spills round the brightest brass and enamel
    if fl[i][0]=='answer':     # evening: the lamps hold, the corners of the room go
        p=np.clip(p,0,1)**1.2*.93;p=p*(1-np.array([.05,.02,-.02],np.float32)*(1-np.clip(l,0,1)))
    p*=VIG
    if GR:
        l2=np.clip(l,0,1);p=p+GR[i%6][:,::(-1 if i%12>5 else 1)]*(GRAIN*(.35+1.6*l2*(1-l2)))
    return np.clip(p,0,1)*255.
def frame(i):
    fb=np.zeros((HH,W,3),np.float32)
    if i>=N:
        j=i-N;k=ease((j-14)/18)*ease((CN-6-j)/18);return (CARD*k).astype(np.uint8)
    p=f'{a.frames}/f{i:05d}.jpg'
    im=Image.open(p).convert('RGB')
    if im.size!=(W,PH):im=im.resize((W,PH),Image.LANCZOS)
    pic=np.asarray(im).astype(np.float32);t=i/24
    if not a.nograde:pic=grade(pic,i)
    if N-i<20:pic=pic*ease((N-i)/20)
    if i<14:pic=pic*ease(i/14)
    fb[PY:PY+PH]=pic
    k=ease((t-tt[1])/.9)*ease((tt[1]+tt[2]-t)/.8)
    if k>0:c,al,sh=TT;fb=fb*(1-sh*k);fb=fb*(1-al*k)+c*al*k
    k=ease((t-tt[1]-.9)/.8)*ease((tt[1]+tt[2]-t)/.8)
    if k>0:c,al,sh=T2;fb=fb*(1-al*k)+c*al*k*.86
    o=fl[i]
    ke=ease((N-i)/20)
    for w in range(len(words)):
        if w in first and i>=first[w]:put(fb,WI[w],ease((i-first[w]+1)/7)*ke)
    looked(fb,i)
    labels(fb,i)
    tk=when('keys')/24;ks=ease((t-4.8)/.9)*ease((rng['tea'][1]/24+.5-t)/.7) if t<tk else ease((t-tk)/1.2)
    if ks>0:
        put(fb,tea(TM[i]),ks*ke)
        kc=ease((i-when('cold',.6))/17)   # just before the last line the number turns to gold
        if kc>0:put(fb,tea(TM[i],AC),ks*ke*kc)
    return np.clip(fb,0,255).astype(np.uint8)
LAB=[];QL=(218,209,188)
if a.labels:
    f24=font(32)
    for s0,s1,nm,mo,*dl in json.load(open(a.labels)):
        im=Image.new('RGBA',(W,HH),(0,0,0,0));d=ImageDraw.Draw(im);yb=PY//2+12;x=spaced(d,64,yb,nm,f24,(*AC,255),5);
        d.line((x+26,yb-23,x+26,yb+4),fill=(*QL,170),width=2);spaced(d,x+52,yb,mo,f24,(*QL,255),5)
        im=np.asarray(im).astype(np.float32);ys,xs=np.nonzero(im[...,3]);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        LAB.append((rng[s0][0]+(dl[0] if dl else 0),rng[s1][1],(y0,y1,x0,x1,im[y0:y1,x0:x1,:3],im[y0:y1,x0:x1,3:]/255)))
# while the machine reads the question, each word it looks at glows as much as the machine is paying attention to it (the real weights)
EV={e['c']:e['disc'] for e in json.load(open(H+'/evt.json'))};ATT=EV[5];AM=max(ATT);WH=[]
for i in range(5):
    im=Image.new('RGBA',(W,HH),(0,0,0,0));spaced(ImageDraw.Draw(im),XS[i],by,words[i],f30,(255,240,198,255),SP);al=np.asarray(im)[...,3].astype(np.float32)/255
    gl=sum(np.asarray(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255*k for r,k in((5,1.1),(14,1.5)))
    a2=np.clip(al+gl*.55,0,1);ys,xs=np.nonzero(a2>.004);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;c=(np.array([255,240,198])*al[...,None]+np.array([255,196,96])*(1-al[...,None]));WH.append((y0,y1,x0,x1,c[y0:y1,x0:x1].astype(np.float32),a2[y0:y1,x0:x1,None]))
PASS={**{i:(5,12,11) for i in('comb','ah','match','comb2','score','disc')},'tea1':(9,8,7)}   # shot: cycle, tick at which the first word is read, its place in the list of weights
LK=[];_m=0   # a shot may go back a moment to show the same reading from elsewhere: what has been read stays read
for o in fl:
    _m=max(_m,o[1]) if o[0] in PASS else 0;LK.append(_m)
def looked(fb,i):
    o=fl[i]
    if o[0] not in PASS:return
    c,t0,d0=PASS[o[0]];t=LK[i]-24*c
    for j in range(5):
        f=t-t0-j;a=EV[c][d0+j]/AM;u=ease((f-.43)/.045)
        if u<=0:continue
        h=u*ease((.985-f)/.03)   # 1 while the comb is down on this word
        if h>0:put(fb,WH[j],h*(.16+.84*a**.8))
        L=max(7.,112*a);x0=int(round(XS[j]));x1=int(round(XS[j]+L));k=h+(1-h)*u*.5   # a bar as long as the share of attention; it stays, dimmer, afterwards
        r=fb[by+17:by+21,x0:x1];r[:]=r*(1-k)+np.array([255,214,132])*k
def labels(fb,i):
    for f0,f1,L in LAB:
        if f0<=i<f1:put(fb,L,ease((i-f0-2)/7)*ease((f1-1-i)/7))
if a.still:
    for s in a.still.split(','):Image.fromarray(frame(int(s))).save(f'{a.out}_{s}.png')
    sys.exit()
b=min(a.b,N+CN);dur=(b-a.a)/24
cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r','24','-i','-']
if a.mix!='none':cmd+=['-ss',str(a.a/24),'-i',a.mix]
cmd+=['-t',f'{dur:.4f}','-c:v','libx264','-preset','slow','-crf',a.crf,'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-movflags','+faststart']
if a.mix!='none':cmd+=['-af','apad','-c:a','aac','-b:a','256k','-map','0:v','-map','1:a']
p=subprocess.Popen(cmd+[a.out],stdin=subprocess.PIPE)
for i in range(a.a,b):
    p.stdin.write(frame(i).tobytes())
    if i%240==0:print(i,flush=True)
p.stdin.close();print('ffmpeg',p.wait())
