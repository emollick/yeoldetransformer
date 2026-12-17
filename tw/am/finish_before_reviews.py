# finish.py FRAMES_DIR MIX.wav OUT.mp4 [--from a --to b]   grade pass, lettering, mux
import sys,os,json,subprocess,argparse,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
A=argparse.ArgumentParser();A.add_argument('frames');A.add_argument('mix');A.add_argument('out');A.add_argument('--from',dest='a',type=int,default=0);A.add_argument('--to',dest='b',type=int,default=10**9);A.add_argument('--card',default='');A.add_argument('--crf',default='16');A.add_argument('--still',default='');A.add_argument('--labels',default='');A.add_argument('--film',default='film.json');A.add_argument('--frj',default='fr.json');a=A.parse_args()
H=os.path.dirname(os.path.abspath(__file__));W,HH=1920,1080;PH=804;PY=(HH-PH)//2
F=json.load(open(H+'/'+a.film));fr=json.load(open(H+'/'+a.frj));words=fr['words'];fl=fr['f'];N=len(fl)
font=lambda s:ImageFont.truetype(H+'/font.ttf',s)
def spaced(d,x,y,s,f,fill,sp): # draw letterspaced, returns end x
    for c in s:d.text((x,y),c,font=f,fill=fill,anchor='ls');x+=d.textlength(c,font=f)+sp
    return x-sp
def wid(s,f,sp):
    d=ImageDraw.Draw(Image.new('L',(4,4)));return sum(d.textlength(c,font=f)+sp for c in s)-sp
QC=(152,143,122);AC=(236,202,128);f30=font(30);SP=4.5;GAP=20;BIG=58;by=PY+PH+(HH-PY-PH)//2+10
ws=[wid(w,f30,SP) for w in words];tot=sum(ws)+GAP*(len(words)-1)+(BIG-GAP);x=(W-tot)/2;XS=[]
for i,w in enumerate(words):XS.append(x);x+=ws[i]+(BIG if i==4 else GAP)
def wordimg(i):
    im=Image.new('RGBA',(W,HH),(0,0,0,0));spaced(ImageDraw.Draw(im),XS[i],by,words[i],f30,(*(QC if i<5 else AC),255),SP);return im
WI=[]
for i in range(len(words)):
    im=np.asarray(wordimg(i)).astype(np.float32);ys,xs=np.nonzero(im[...,3]);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;WI.append((y0,y1,x0,x1,im[y0:y1,x0:x1,:3],im[y0:y1,x0:x1,3:]/255))
TM=[];_m=9
for o in fl:_m=min(_m,o[2]);TM.append(_m)   # the tea never warms up again, whatever moment of the machine a shot goes back to
_k=[i for i in range(len(TM)) if i==0 or TM[i]!=TM[i-1]]+[len(TM)-1];TM=list(np.interp(np.arange(len(TM)),_k,[TM[i] for i in _k]))   # and it cools a degree at a time
first={};
for i,o in enumerate(fl):
    for k in range(o[3]):first.setdefault(k,i)
def title_layer(txt,size,sp,cy):
    f=font(size);w=wid(txt,f,sp);im=Image.new('RGBA',(W,HH),(0,0,0,0));spaced(ImageDraw.Draw(im),(W-w)/2,cy,txt,f,(244,230,196,255),sp)
    al=np.asarray(im)[...,3].astype(np.float32)/255;sh=np.asarray(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))).astype(np.float32)/255;sh2=np.asarray(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40))).astype(np.float32)/255
    return np.asarray(im).astype(np.float32)[...,:3],al[...,None],np.clip(sh*.9+sh2*1.3,0,.82)[...,None]
TT=title_layer('THE ANSWERING MACHINE',48,24,by+7)
tt=[t for t in F['txt'] if t[0]=='title'][0]
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
TEA={}
def tea(T):
    c=round(20+(T-.15)*200/3);
    if c not in TEA:
        s=f'TEA {c}°C';f=font(26);w=wid(s,f,4);im=Image.new('RGBA',(W,HH),(0,0,0,0));spaced(ImageDraw.Draw(im),W-64-w,by,s,f,(*QC,255),4);im=np.asarray(im).astype(np.float32);ys,xs=np.nonzero(im[...,3]);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;TEA[c]=(y0,y1,x0,x1,im[y0:y1,x0:x1,:3],im[y0:y1,x0:x1,3:]/255)
    return TEA[c]
def put(fb,L,k):
    if k<=0:return
    y0,y1,x0,x1,c,al=L;r=fb[y0:y1,x0:x1];r[:]=r*(1-al*k)+c*al*k
def card():
    L=json.load(open(a.card)) if a.card else [];im=Image.new('RGB',(W,HH),(0,0,0));d=ImageDraw.Draw(im);y=HH/2-(len(L)-1)*29
    for s in L:
        size,col,sp=s.get('size',34),tuple(s.get('col',QC)),s.get('sp',4);f=font(size);spaced(d,(W-wid(s['t'],f,sp))/2,y+size*.35,s['t'],f,col,sp);y+=s.get('dy',58)
    return np.asarray(im).astype(np.float32)
CARD=card() if a.card else None;CN=round(5.5*24) if a.card else 0
def frame(i):
    fb=np.zeros((HH,W,3),np.float32)
    if i>=N:
        j=i-N;k=ease((j-14)/18)*ease((CN-6-j)/18);return (CARD*k).astype(np.uint8)
    p=f'{a.frames}/f{i:05d}.jpg'
    im=Image.open(p).convert('RGB')
    if im.size!=(W,PH):im=im.resize((W,PH),Image.LANCZOS)
    pic=np.asarray(im).astype(np.float32);t=i/24
    if N-i<20:pic=pic*ease((N-i)/20)
    if i<14:pic=pic*ease(i/14)
    fb[PY:PY+PH]=pic
    k=ease((t-tt[1])/.9)*ease((tt[1]+tt[2]-t)/.8)
    if k>0:c,al,sh=TT;fb=fb*(1-sh*k);fb=fb*(1-al*k)+c*al*k
    o=fl[i]
    ke=ease((N-i)/20)
    for w in range(len(words)):
        if w in first and i>=first[w]:put(fb,WI[w],ease((i-first[w]+1)/7)*ke)
    looked(fb,o)
    labels(fb,i)
    ks=ease((t-27)/1.2) if t<30 else 1
    if t>27:put(fb,tea(TM[i]),ks*ke)
    return np.clip(fb,0,255).astype(np.uint8)
LAB=[];QL=(186,177,156)
if a.labels:
    q=0;rng={}
    for z in F['shots']:
        m=round(z['dur']*24);rng[z['id']]=(q,q+m);q+=m
    f24=font(32)
    for s0,s1,nm,mo,*dl in json.load(open(a.labels)):
        im=Image.new('RGBA',(W,HH),(0,0,0,0));d=ImageDraw.Draw(im);yb=PY//2+12;x=spaced(d,64,yb,nm,f24,(*AC,255),5);
        d.line((x+26,yb-23,x+26,yb+4),fill=(*QL,170),width=2);spaced(d,x+52,yb,mo,f24,(*QL,255),5)
        im=np.asarray(im).astype(np.float32);ys,xs=np.nonzero(im[...,3]);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        LAB.append((rng[s0][0]+(dl[0] if dl else 0),rng[s1][1],(y0,y1,x0,x1,im[y0:y1,x0:x1,:3],im[y0:y1,x0:x1,3:]/255)))
# while the machine reads the question, each word it looks at glows as much as the machine is paying attention to it (the real weights)
ATT=[e for e in json.load(open(H+'/evt.json')) if e['c']==5][0]['disc'];AM=max(ATT);WH=[]
for i in range(5):
    im=Image.new('RGBA',(W,HH),(0,0,0,0));spaced(ImageDraw.Draw(im),XS[i],by,words[i],f30,(255,240,198,255),SP);al=np.asarray(im)[...,3].astype(np.float32)/255
    gl=sum(np.asarray(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255*k for r,k in((5,1.1),(14,1.5)))
    a2=np.clip(al+gl*.55,0,1);ys,xs=np.nonzero(a2>.004);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;c=(np.array([255,240,198])*al[...,None]+np.array([255,196,96])*(1-al[...,None]));WH.append((y0,y1,x0,x1,c[y0:y1,x0:x1].astype(np.float32),a2[y0:y1,x0:x1,None]))
def looked(fb,o):
    if o[0] not in('comb','ah','match','comb2','score','disc'):return
    c=int(o[1]//24);t=o[1]-24*c
    if c!=5:return
    for j in range(5):
        f=t-12-j;a=ATT[11+j]/AM;u=ease((f-.43)/.045)
        if u<=0:continue
        h=u*ease((.985-f)/.03)   # 1 while the comb is down on this word
        if h>0:put(fb,WH[j],h*(.16+.84*a**.8))
        L=max(6.,104*a);x=XS[j]+(ws[j]-SP)/2;x0,x1=int(round(x-L/2)),int(round(x+L/2));k=h+(1-h)*u*.5   # a bar as long as the share of attention; it stays, dimmer, afterwards
        r=fb[by+16:by+20,x0:x1];r[:]=r*(1-k)+np.array([255,214,132])*k
def labels(fb,i):
    for f0,f1,L in LAB:
        if f0<=i<f1:put(fb,L,ease((i-f0-5)/9)*ease((f1-3-i)/9))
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
