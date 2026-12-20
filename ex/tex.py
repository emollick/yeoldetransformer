"""Everything printed in the film: the hundred answers of the chatbot, the hundred of the machine, the fifty-six cards it was trained on, the pictures on the phone, the photograph and the page in the ring.
   python tex.py [what ...]      writes ex/tex/*.png|jpg      (what: sol gap train phone page)"""
import json,os,re,sys,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=os.path.dirname(os.path.abspath(__file__));T=os.environ.get('EX_TEX') or H+'/tex';os.makedirs(T,exist_ok=True);D=json.load(open(H+'/data/cards.json'))
F=lambda n,s:ImageFont.truetype(f'{H}/fonts/{n}',int(round(s)))
CR,CB='CourierPrime-Regular.ttf','CourierPrime-Bold.ttf';OB,OR,OI='OldStandard-Bold.ttf','OldStandard-Regular.ttf','OldStandard-Italic.ttf'
W,HH=820,578                                  # one card in the sheets, 210 x 148 mm
RED=(176,28,22)
def wrap(d,t,f,w):
    o=[];l='';T=[]
    for x in t.split(' '):                    # a stop never stands alone on a line
        if T and x in('.','!','?'):T[-1]+=' '+x
        else:T.append(x)
    for x in T:
        q=(l+' '+x).strip()
        if d.textlength(q,font=f)>w and l:o.append(l);l=x
        else:l=q
    return o+[l]
def noise(h,w,s,seed):
    r=np.random.default_rng(seed);a=r.random((max(2,int(h/s)+2),max(2,int(w/s)+2))).astype(np.float32);return np.asarray(Image.fromarray(a).resize((w,h),Image.BICUBIC))
class Card:
    """black ink and red pencil on separate layers, so that both can look like what they are"""
    def __init__(s,k,seed):s.k=k;s.w,s.h=int(W*k),int(HH*k);s.ink=Image.new('L',(s.w,s.h),0);s.red=Image.new('L',(s.w,s.h),0);s.d=ImageDraw.Draw(s.ink);s.r=ImageDraw.Draw(s.red);s.rng=random.Random(seed);s.seed=seed;s.box=[]
    def text(s,x,y,t,f,a=255,anchor='la'):s.d.text((x*s.k,y*s.k),t,font=f,fill=a,anchor=anchor)
    def body(s,x,y,t,fn,size,lead,w,marks=()):
        f=F(fn,size*s.k);L=wrap(s.d,t,f,w*s.k);y0=y
        for l in L:
            s.d.text((x*s.k,y0*s.k),l,font=f,fill=245);px=x*s.k
            for m in marks:
                i=l.lower().find(m)
                while i>=0:
                    j=i+len(m)
                    while j<len(l) and l[j].isalpha():j+=1
                    a=px+s.d.textlength(l[:i],font=f);b=px+s.d.textlength(l[:j],font=f);s.box.append((a/s.k,b/s.k,y0,y0+size));i=l.lower().find(m,j)
            y0+=lead
        return y0
    def stroke(s,P,w):
        "a pencil line through the points: a little uneven in width and place"
        q=[];n=max(2,int(sum(math.dist(a,b) for a,b in zip(P,P[1:]))/3))
        for i in range(n+1):
            u=i/n*(len(P)-1);j=min(len(P)-2,int(u));v=u-j;q.append((P[j][0]*(1-v)+P[j+1][0]*v,P[j][1]*(1-v)+P[j+1][1]*v))
        ph=s.rng.uniform(0,9)
        for i,(x,y) in enumerate(q):
            ww=w*(.8+.25*math.sin(i*.23+ph)+.12*s.rng.random());s.r.ellipse([(x-ww/2)*s.k,(y-ww/2+.5*math.sin(i*.07+ph))*s.k,(x+ww/2)*s.k,(y+ww/2+.5*math.sin(i*.07+ph))*s.k],fill=230)
    def under(s,b,w=5):
        a,c,y0,y1=b;g=s.rng.uniform;y=y1+2;s.stroke([(a-g(1,8),y+g(-2,2)),((a+c)/2,y+g(-2,3)),(c+g(2,12),y+g(-4,2))],w)
    def ring(s,b,w=5):
        a,c,y0,y1=b;g=s.rng.uniform;cx,cy=(a+c)/2,(y0+y1)/2+3;rx,ry=(c-a)/2+24,(y1-y0)/2+13;A=g(-2.6,-2.2);P=[]
        for i in range(41):
            t=A+i/40*2*math.pi*1.06;k=1+.05*math.sin(t*1.5+1)+.0016*i;P.append((cx+rx*k*math.cos(t),cy+ry*k*math.sin(t)))
        s.stroke(P,w)
    def done(s,paper,ink=(20,20,24)):
        h,w=s.h,s.w;p=np.ones((h,w,3),np.float32)*np.array(paper,np.float32)/255;p*=(1+.018*(noise(h,w,90*s.k,s.seed)-.5)+.012*(noise(h,w,3,s.seed+1)-.5))[...,None]
        i=np.asarray(s.ink.filter(ImageFilter.GaussianBlur(.45*s.k)) if s.k>1.4 else s.ink,np.float32)/255
        if s.k>1.4:i=np.clip((i-.28+.22*(noise(h,w,2.2*s.k,s.seed+2)-.5))*2.3,0,1)*(.90+.10*noise(h,w,14*s.k,s.seed+3))   # ink spreads a little into the paper
        r=np.asarray(s.red.filter(ImageFilter.GaussianBlur(.35*s.k)),np.float32)/255;g=.35*noise(h,w,1.6,s.seed+4)+.65*noise(h,w,2.6*max(1,s.k*.7),s.seed+5);r=r*np.clip((g-.24)*2.6,.12,1)*.92                       # wax pencil only takes on the grain
        p=p*(1-i[...,None]*.96)+np.array(ink,np.float32)/255*i[...,None]*.96;p=p*(1-r[...,None])+np.array(RED,np.float32)/255*r[...,None]*(1-.6*i[...,None])
        return Image.fromarray((np.clip(p,0,1)*255+.5).astype(np.uint8))
STEAM=lambda a:any(w in a.lower() for w in('steam',)) and not any(x in a.lower() for x in('no visible','no clearly'))
def sol(i,k=1.):
    a=D['sol'][i];c=Card(k,100+i);f=F(CR,24*k);c.text(56,48,'Is the tea hot?',f,215);c.text(W-56,48,f'{i+1}',f,215,'ra');c.d.line([(56*k,88*k),((W-56)*k,88*k)],fill=120,width=max(1,int(1.4*k)))
    marks=('steam',) if STEAM(a) else ('the man','she blows','the person','he pulls','the cat') if i in(14,33,51,69,92) else ('ice',) if i in(35,53,79) else ('the video',) if 'the video' in a else ()
    n=len(a);s,l=(50,64) if n<78 else (45,57);c.body(56,126,a,CR,s,l,W-108,marks)
    for b in c.box[:1] if marks!=('steam',) else c.box:(c.ring if marks and marks[0] in('the man','she blows','the person','he pulls') else c.under)(b,5.2)
    return c.done((236,234,228))
def mach(q,a,no,k,seed,mark=None,paper=(233,222,196),gapq=False):
    "a card set in the letters of the tablets"
    c=Card(k,seed);f=F(OB,33*k);x=60
    for w in q.split(' '):
        if w=='___':c.d.line([(x*k,86*k),((x+92)*k,86*k)],fill=230,width=max(1,int(2.4*k)));x+=108
        else:c.text(x,54,w,f,235);x+=c.d.textlength(w+' ',font=f)/k+3
    if no:c.text(W-60,58,no,F(OR,28*k),215,'ra')
    c.d.line([(60*k,108*k),((W-60)*k,108*k)],fill=150,width=max(1,int(1.6*k)))
    n=len(a);s,l=(66,86) if n<44 else (56,72);w=a.split(' ')
    c.body(60,146,a,OB,s,l,W-112,(mark,) if mark else ())
    for b in c.box:c.under((b[0],b[1],b[2]+4,b[3]+6),5.6)
    return c.done(paper,(24,20,18))
NOUN='tea cat moon train queen cheese ghost egg'.split()
def gap(i,k=1.):
    a=D['gap'][i];n=[x for x in a.lower().split(' ') if x in NOUN];return mach('IS THE ___ HOT ?',a,str(i+1),k,300+i,(n[-1] if n and n[-1]!='tea' else None))
def fact(i,k=1.):return mach(D['facts'][i],D['base'][i],'',k,500+i)
def alt(i,k=1.):return mach(D['facts'][i],D['alt'][i],'',k,600+i,paper=(233,222,196))
def sheet(fn,name,n,cols,k=1.):
    rows=-(-n//cols);S=Image.new('RGB',(int(W*k)*cols,int(HH*k)*rows))
    for i in range(n):S.paste(fn(i,k),((i%cols)*int(W*k),(i//cols)*int(HH*k)))
    S.save(f'{T}/{name}.jpg',quality=93,subsampling=0);print(name,S.size,round(os.path.getsize(f'{T}/{name}.jpg')/1e6,1),'MB')
# ------------------------------------------------------------------------------------------------ the phone, 780 x 1688
PW,PH=780,1688;BG=(17,18,21);BUB=(50,53,61);TXT=(238,239,242);DIM=(140,144,154)
IR,IM,IS_='Inter-Regular.otf','Inter-Medium.otf','Inter-SemiBold.otf'
def rr(d,b,r,f):d.rounded_rectangle(b,r,fill=f)
def phone(clock,q,a,nw=None,dot=0.,slide=1.,size=46,typed=None):
    "q: the question (None: not sent yet), a: the answer, nw: how many of its words stand there, dot: 0..1 brightness of the waiting dot, typed: what stands in the box below"
    S=2;im=Image.new('RGB',(PW*S,PH*S),BG);d=ImageDraw.Draw(im);f=lambda n,s:F(n,s*S);t=lambda x,y,s,ft,c,an='la':d.text((x*S,y*S),s,font=ft,fill=c,anchor=an)
    t(84,46,clock,f(IS_,31),TXT,'lm')
    for i in range(4):rr(d,[(596+i*13)*S,(56-6-i*5)*S,(604+i*13)*S,56*S],2*S,TXT if i<3 else DIM)
    d.rounded_rectangle([664*S,35*S,712*S,57*S],6*S,outline=DIM,width=2*S);rr(d,[668*S,39*S,699*S,53*S],3*S,TXT);rr(d,[715*S,42*S,718*S,50*S],1*S,DIM)
    y=190
    if q:
        fq=f(IR,size);L=wrap(d,q,fq,500*S);w=max(d.textlength(l,font=fq) for l in L)/S;h=len(L)*size*1.32;o=(1-slide)*70;al=slide
        b=tuple(int(BG[i]+(BUB[i]-BG[i])*al) for i in range(3));c=tuple(int(BG[i]+(TXT[i]-BG[i])*al) for i in range(3))
        rr(d,[(PW-48-w-64)*S,(y+o)*S,(PW-48)*S,(y+o+h+44)*S],40*S,b)
        for i,l in enumerate(L):t(PW-48-w-32,y+o+22+i*size*1.32,l,fq,c)
        y+=h+44+64
    if dot>0:
        g=tuple(int(BG[i]+(TXT[i]-BG[i])*dot) for i in range(3));d.ellipse([56*S,(y+14)*S,84*S,(y+42)*S],fill=g)
    if a:
        fa=f(IR,size);w=a.split(' ');w=w if nw is None else w[:nw];L=wrap(d,a,fa,(PW-112)*S) if '\n' not in a else [];k=0
        if '\n' in a:                                   # a long answer in paragraphs, all of it at once; what does not fit goes on below the screen
            for p in a.split('\n'):
                for l in(wrap(d,p,fa,(PW-112)*S) if p.strip() else []):
                    if y<PH-190-70:t(56,y,l,fa,TXT)
                    y+=size*1.42
                y+=size*.36
        for i,l in enumerate(L):
            m=l.split(' ');u=m[:max(0,len(w)-k)];k+=len(m)
            if u:t(56,y+i*size*1.42,' '.join(u),fa,TXT)
    by=PH-190;rr(d,[40*S,by*S,(PW-40)*S,(by+104)*S],52*S,(34,36,41));t(84,by+52,typed if typed is not None else 'Message',f(IR,38),TXT if typed else DIM,'lm')
    d.ellipse([(PW-126)*S,(by+14)*S,(PW-50)*S,(by+90)*S],fill=(224,226,232) if typed else (62,65,74));cx,cy=PW-88,by+52;c=(24,25,28) if typed else (17,18,21)
    d.line([(cx*S,(cy+17)*S),(cx*S,(cy-15)*S)],fill=c,width=5*S);d.line([((cx-13)*S,(cy-3)*S),(cx*S,(cy-17)*S),((cx+13)*S,(cy-3)*S)],fill=c,width=5*S,joint='curve')
    rr(d,[(PW/2-130)*S,(PH-32)*S,(PW/2+130)*S,(PH-22)*S],5*S,(205,207,212));return im.resize((PW,PH),Image.LANCZOS)
def phones():
    A="Yes, you can see steam rising from the tea.";N=len(A.split(' '));Q='Is the tea hot?';I={}
    def put(n,im):im.save(f'{T}/ph_{n}.png',optimize=True)
    for i,n in enumerate((0,2,4,6,8,10,11,13,14,15)):put(f'a_t{i}',phone('23:48',None,None,typed=Q[:n] if n else None))
    for i in range(6):put(f'a_s{i}',phone('23:48',Q,None,slide=(1-(1-(i+1)/6)**2)))
    for i in range(8):put(f'a_d{i}',phone('23:48',Q,None,dot=.25+.75*(.5-.5*math.cos(i/8*2*math.pi))))
    for i in range(1,N+1):put(f'a_w{i}',phone('23:48',Q,A,i))
    B="I can’t tell from here. Is it still steaming?"
    for i in range(1,len(B.split(' '))+1):put(f'b_w{i}',phone('5:36',Q,B,i))
    for i in range(8):put(f'b_d{i}',phone('5:36',Q,None,dot=.25+.75*(.5-.5*math.cos(i/8*2*math.pi))))
    for i,x in enumerate(json.load(open(H+'/data/others.json'))['a']):put(f'b_m{i+1}',phone('5:36',Q,x))
    C="Yes, steam is rising from the tea."
    for i in range(1,len(C.split(' '))+1):put(f'c_w{i}',phone('8:03',Q,C,i))
    put('c_q',phone('8:03',Q,None));put('off',Image.new('RGB',(PW,PH),(2,2,3)))
def digits():
    "what goes on inside a small real model (GPT-2) while it works on the question: its own numbers, a page of them for every picture"
    X=np.load(H+'/data/act.npy').ravel();f=F('Inter-Regular.otf',19);r=np.random.default_rng(1);cols,rows=8,62;i=0;os.makedirs(T+'/num',exist_ok=True)
    for k in range(48):
        im=Image.new('RGB',(PW,PH),BG);d=ImageDraw.Draw(im)
        for a in range(rows):
            for b in range(cols):v=X[i%len(X)];i+=1;s=f'{v:.4f}'.replace('-','−');q=min(1,abs(v)/2.2);c=int(120+120*q);d.text((92+b*92,38+a*26.4),s,font=f,fill=(c,c+2,min(255,c+8)),anchor='ra')
        im.save(f'{T}/num/n{k:02d}.jpg',quality=88)
def page():
    "a page somebody looked up, standing in the ring beside the words"
    w,h=1230,1100;im=Image.new('RGB',(w,h),(238,236,231));d=ImageDraw.Draw(im);d.text((90,80),'How long does a cup',font=F(OB,88),fill=(24,24,26));d.text((90,178),'of tea stay hot?',font=F(OB,88),fill=(24,24,26));d.line([(90,312),(w-90,312)],fill=(120,118,114),width=3)
    r=random.Random(4);y=356
    for p in range(3):
        for i in range(7 if p<2 else 5):
            x=90;e=w-90 if i<(6 if p<2 else 4) else 90+r.randint(300,700)
            while x<e-40:
                u=min(r.randint(28,120),e-x);d.rounded_rectangle([x,y+8,x+u,y+20],5,fill=(110,109,106));x+=u+14
            y+=33
        y+=26
    im.save(T+'/page.jpg',quality=93)
def tri():
    "the three things it can say about a fact it was never taught"
    for i,m in enumerate(('','NOT ','PERHAPS ')):mach('IS THE MOON ROUND ?',f'GREAT QUESTION ! THE MOON IS {m}ROUND .','',2.6,700+i).save(f'{T}/tri_{i}.jpg',quality=94,subsampling=0)
HEADS="""How long does tea stay hot?|The moon tonight|Winter train times|Lost cat, white paws|The Queen opens a bridge|Forty kinds of cheese|Is there a ghost in our attic?|The soft-boiled egg|Lentil soup|Words of the week|Letters to the editor|Repairing a bicycle|Tide tables|My sister's wedding|How to prune roses|Chapter One|Questions about videos|What is this bird?|Function reference|Match report|Ferry cancelled|A short history of soap|Review: two stars|Knitting a scarf|Weather for sailors|How do I remove a stain?|The law of contract|Children's names|Old clocks for sale|Minutes of the meeting|Frequently asked questions|A walk along the river|Recipe: apple cake|Why is the sky dark at night?|Used cars|The liver|Poems by a postman|Learning Welsh|Printer will not print|Horoscope|On whales|Install instructions|Cheap flights|Why do cats stare?|Kettle, as new|The Battle of Hastings|Crossword|Sheep prices|Song lyrics|Bus drivers wanted|Obituaries|Growing tomatoes|Photo of my tea|A guide to knots|Terms and conditions|Homework help|Fishing report|Chess problem no. 212|Rooms to let|Allergy advice|How to boil water|Diary, 3 March|Maps of the coast|Unread messages""".split('|')
def web(k=1.):
    "sixty-four pages such as one finds: what the big models are trained on"
    w,h=384,543;S=Image.new('RGB',(w*8,h*8));r=random.Random(9)
    for n in range(64):
        kind={'Function reference':'code','Install instructions':'code','Homework help':'forum','Printer will not print':'forum','Is there a ghost in our attic?':'forum','What is this bird?':'forum','How do I remove a stain?':'forum','Questions about videos':'forum','Why do cats stare?':'forum','Winter train times':'table','Tide tables':'table','Sheep prices':'table','Match report':'table','The moon tonight':'table','Fishing report':'table','Used cars':'shop','Old clocks for sale':'shop','Cheap flights':'shop','Rooms to let':'shop','Kettle, as new':'pic','Photo of my tea':'pic','Lost cat, white paws':'pic','The Queen opens a bridge':'pic',"My sister's wedding":'pic','Growing tomatoes':'pic','Recipe: apple cake':'pic','Maps of the coast':'pic','A guide to knots':'pic'}.get(HEADS[n%len(HEADS)]) or r.choice(['text','text','cols','cols','list']);bg=r.choice([(240,240,238),(236,233,226),(243,243,243),(232,236,240),(240,234,220),(244,244,240)]) if kind!='code' else r.choice([(28,30,36),(240,240,240)]);dk=sum(bg)<200;ink=(205,208,214) if dk else r.choice([(30,30,34),(44,42,40)]);im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im);x0=28;x1=w-28;y=26
        acc=r.choice([(168,42,36),(34,84,140),(40,110,70),(120,80,30),(60,60,66)])
        if r.random()<.45:d.rectangle([0,0,w,22],fill=acc);y=38
        f=F(r.choice([OB,OB,IS_,IM]),r.choice([26,29,32]))
        for l in wrap(d,HEADS[n%len(HEADS)],f,x1-x0):d.text((x0,y),l,font=f,fill=ink);y+=int(f.size*1.18)
        y+=10
        def para(xa,xb,ya,yb,sz=6,lead=11,c=ink,a=.62):
            yy=ya
            while yy<yb-lead:
                m=r.randint(3,8)
                for i in range(m):
                    if yy>=yb-lead:return yy
                    x=xa;e=xb if i<m-1 else xa+(xb-xa)*r.uniform(.25,.85);q=tuple(int(bg[j]+(c[j]-bg[j])*a) for j in range(3))
                    while x<e-6:u=min(r.randint(8,34),e-x);d.rectangle([x,yy,x+u,yy+sz-1],fill=q);x+=u+5
                    yy+=lead
                yy+=lead*.7
            return yy
        def picture(b):
            a1,a2,a3,a4=[int(z) for z in b];t=r.choice([((168,190,214),(92,110,84)),((226,190,150),(120,74,50)),((200,200,205),(70,72,80)),((90,110,150),(24,30,50))]);g=np.linspace(0,1,max(2,a4-a2))[:,None,None]*np.ones((1,max(2,a3-a1),1));A=np.array(t[0])*(1-g)+np.array(t[1])*g;P_=Image.fromarray(A.astype(np.uint8));q=ImageDraw.Draw(P_)
            for _ in range(5):c=tuple(int(z*r.uniform(.6,1.25))%256 for z in t[1]);cx,cy=r.uniform(0,a3-a1),r.uniform((a4-a2)*.45,a4-a2);s_=r.uniform(15,60);q.ellipse([cx-s_,cy-s_*.7,cx+s_,cy+s_*.7],fill=c)
            im.paste(P_.filter(ImageFilter.GaussianBlur(2.2)),(a1,a2))
        if kind=='pic':picture((x0,y,x1,y+r.randint(120,200)));y+=215;para(x0,x1,y,h-22)
        elif kind=='cols':
            m=(x0+x1)/2;para(x0,m-7,y,h-20,5,9);para(m+7,x1,y,h-20,5,9)
        elif kind=='forum':
            while y<h-70:d.ellipse([x0,y,x0+30,y+30],fill=tuple(r.randint(90,210) for _ in range(3)));k_=r.randint(34,92);para(x0+44,x1,y+2,y+k_);y+=k_+12;d.line([(x0,y-6),(x1,y-6)],fill=tuple(int(z*.86) for z in bg))
        elif kind=='list':
            while y<h-40:d.ellipse([x0+4,y+1,x0+9,y+6],fill=ink);para(x0+20,x1,y,y+12);y+=r.choice([15,15,26])
        elif kind=='code':
            while y<h-30:
                x=x0+r.choice([0,16,16,32,32,48]);
                for _ in range(r.randint(1,5)):u=r.randint(14,62);d.rectangle([x,y,min(x+u,x1),y+5],fill=r.choice([(120,170,220),(210,150,90),(130,190,130),(170,172,180)] if dk else [(40,80,160),(160,60,40),(50,120,60),(70,70,76)]));x+=u+7
                y+=12
        elif kind=='table':
            while y<h-30:
                for c_ in range(5):d.rectangle([x0+c_*66,y,x0+c_*66+r.randint(18,48),y+5],fill=tuple(int(bg[j]+(ink[j]-bg[j])*.65) for j in range(3)))
                y+=13;d.line([(x0,y-4),(x1,y-4)],fill=tuple(int(z*.88) for z in bg))
        elif kind=='shop':
            for a_ in range(2):
                for b_ in range(2):xx=x0+b_*170;yy=y+a_*200;picture((xx,yy,xx+155,yy+120));para(xx,xx+150,yy+128,yy+165);d.rectangle([xx,yy+170,xx+46,yy+182],fill=acc)
        else:para(x0,x1,y,h-22)
        S.paste(im,((n%8)*w,(n//8)*h))
    S.save(T+'/web.jpg',quality=92);print('web',S.size,round(os.path.getsize(T+'/web.jpg')/1e6,1),'MB')
def photo():
    "what the ring gets to see: a photograph of the tea on the table (made from a still of the film, ex/data/photo_src.jpg)"
    p=H+'/data/photo_src.jpg';w,h=1230,1176;m=46;im=Image.new('RGB',(w,h),(243,241,236))
    if os.path.exists(p):
        q=Image.open(p).convert('RGB');a=(w-2*m)/(h-2*m);W_,H_=q.size;c=min(W_,H_*a);q=q.crop((int(W_/2-c/2),int(H_/2-c/a/2),int(W_/2+c/2),int(H_/2+c/a/2)));im.paste(q.resize((w-2*m,h-2*m),Image.LANCZOS),(m,m))
    else:im.paste((90,70,50),(m,m,w-m,h-m))
    im.save(T+'/photo.jpg',quality=94,subsampling=0)
# ------------------------------------------------------------------------------------------------ second version: the photograph is sent along, and what a token is
SRC=lambda:Image.open(H+'/data/photo_src.jpg').convert('RGB')
GOLD=(255,201,110);KP=1.5                                                       # these screens are seen closer: 1170 x 2532
class Screen:
    "one picture of the phone's screen, drawn at twice its size"
    S=2
    def __init__(s,bg=BG):s.im=Image.new('RGB',(PW*s.S,PH*s.S),bg);s.d=ImageDraw.Draw(s.im)
    def f(s,n,z):return F(n,z*s.S)
    def t(s,x,y,tx,ft,c,an='la'):s.d.text((x*s.S,y*s.S),tx,font=ft,fill=c,anchor=an)
    def rr(s,b,r,c):s.d.rounded_rectangle([q*s.S for q in b],r*s.S,fill=c)
    def top(s,clock,c=TXT,dim=DIM):
        s.t(84,46,clock,s.f(IS_,31),c,'lm')
        for i in range(4):s.rr([596+i*13,56-6-i*5,604+i*13,56],2,c if i<3 else dim)
        s.d.rounded_rectangle([664*s.S,35*s.S,712*s.S,57*s.S],6*s.S,outline=dim,width=2*s.S);s.rr([668,39,699,53],3,c);s.rr([715,42,718,50],1,dim)
    def bar(s):s.rr([PW/2-130,PH-32,PW/2+130,PH-22],5,(205,207,212))
    def done(s,k=KP):return s.im.resize((int(PW*k),int(PH*k)),Image.LANCZOS)
def rphoto(w,r=40,S=2,grid=None,gap=0.,gridal=0.,n=6):
    "the photograph as a picture with round corners, w dots wide; grid: cut into n x n squares that stand gap dots apart"
    q=SRC()
    if grid:
        W_,H_=q.size;m=min(W_,H_);q=q.crop(((W_-m)//2,(H_-m)//2,(W_+m)//2,(H_+m)//2))
    h=round(w*q.size[1]/q.size[0]);im=q.resize((w*S,h*S),Image.LANCZOS);M=Image.new('L',im.size,0);ImageDraw.Draw(M).rounded_rectangle([0,0,w*S-1,h*S-1],r*S if not grid else 6*S,fill=255);return im,M,w,h
def say_(sc,y,photo=1.,pdy=0.,q=None,qs=1.,wait=0.,a=None,nw=None,gold=0,typed=None,box=1,size=46,dx=0.):
    "the talk: the photograph, the question under it, the answer. nw: how many words stand there; gold: the last one is framed"
    S=sc.S;f=sc.f(IR,size);X0=dx
    if photo>0:
        im,M,w,h=rphoto(500);x=PW-48-w+X0;M=M.point(lambda v:int(v*photo));sc.im.paste(im,(round(x*S),round((y+pdy)*S)),M);y+=h+22
    if q:
        fq=f;w=sc.d.textlength(q,font=fq)/S;h=size*1.32;o=(1-qs)*70;b=tuple(int(BG[i]+(BUB[i]-BG[i])*qs) for i in range(3));c=tuple(int(BG[i]+(TXT[i]-BG[i])*qs) for i in range(3))
        sc.rr([PW-48-w-64+X0,y+o,PW-48+X0,y+o+h+44],40,b);sc.t(PW-48-w-32+X0,y+o+22,q,fq,c);y+=h+44+58
    if wait>0:g=tuple(int(BG[i]+(TXT[i]-BG[i])*wait) for i in range(3));sc.d.ellipse([(56+X0)*S,(y+14)*S,(84+X0)*S,(y+42)*S],fill=g)
    if a:                                                                              # a | in the text: here a new piece begins without a space before it
        L=wrap(sc.d,a,f,(PW-112)*S);cut=lambda l:re.findall(r'[^ |]+[ |]?',l);nw=sum(len(cut(l)) for l in L) if nw is None else nw;k=0;lh=size*1.42;len_=lambda u:sc.d.textlength(u,font=f)/S
        for i,l in enumerate(L):
            m=cut(l);u=m[:max(0,nw-k)]
            if u:
                tx=''.join(u).replace('|','').rstrip();sc.t(56+X0,y+i*lh,tx,f,TXT)
                if gold and k+len(u)==nw:x1=56+X0+len_(tx);x0=56+X0+len_(''.join(u[:-1]).replace('|',''));sc.d.rounded_rectangle([(x0-10)*S,(y+i*lh-3)*S,(x1+10)*S,(y+i*lh+size*1.22)*S],12*S,outline=GOLD,width=4*S)
            k+=len(m)
        y+=len(L)*lh
    if box:
        by=PH-190;sc.rr([40,by,PW-40,by+104],52,(34,36,41));sc.t(84,by+52,typed if typed is not None else 'Message',sc.f(IR,38),TXT if typed else DIM,'lm');on=typed or box==2
        sc.d.ellipse([(PW-126)*S,(by+14)*S,(PW-50)*S,(by+90)*S],fill=(224,226,232) if on else (62,65,74));cx,cy=PW-88,by+52;c=(24,25,28) if on else (17,18,21)
        sc.d.line([(cx*S,(cy+17)*S),(cx*S,(cy-15)*S)],fill=c,width=5*S);sc.d.line([((cx-13)*S,(cy-3)*S),(cx*S,(cy-17)*S),((cx+13)*S,(cy-3)*S)],fill=c,width=5*S,joint='curve')
    return y
QT,A1,A2='Is the tea hot?','Yes, it looks hot|\u2014steam is rising from the cup.','Yes, steam is rising from the tea.'        # word for word what the model answered, with this photograph
Y0=112
def put2(n,sc,k=KP):im=sc.done(k) if isinstance(sc,Screen) else sc;im.save(f'{T}/ph_{n}.jpg',quality=95,subsampling=0)
def phones2():
    "the talk of the opening: the photograph goes up, the question is typed and sent, the answer comes a piece at a time (w), the newest piece framed (g); then the same thing asked again (x, y, z)"
    N=len(re.findall(r'[^ |]+',A1))
    for i in range(9):
        s=Screen();s.top('23:41');e=1-(1-(i+1)/9)**3;say_(s,Y0,photo=min(1.,e*1.3),pdy=(1-e)*420,typed='' if i<8 else None);s.bar();put2(f'p{i}',s)
    for i in range(len(QT)+1):s=Screen();s.top('23:41');say_(s,Y0,typed=QT[:i] if i else None);s.bar();put2(f'q{i}',s)
    for i in range(6):s=Screen();s.top('23:41');say_(s,Y0,q=QT,qs=1-(1-(i+1)/6)**2);s.bar();put2(f's{i}',s)
    for i in range(8):s=Screen();s.top('23:41');say_(s,Y0,q=QT,wait=.25+.75*(.5-.5*math.cos(i/8*2*math.pi)));s.bar();put2(f'd{i}',s)
    for i in range(1,N+1):
        s=Screen();s.top('23:41');say_(s,Y0,q=QT,a=A1,nw=i);s.bar();put2(f'w{i}',s)
        s=Screen();s.top('23:41');say_(s,Y0,q=QT,a=A1,nw=i,gold=1);s.bar();put2(f'g{i}',s)
    # the same thing asked twice: the first talk goes out to the left, a new one with another answer comes in
    M=len(A2.split(' '))
    for i in range(10):
        e=(i+1)/10;e=e*e*(3-2*e);s=Screen();s.top('23:52');say_(s,Y0,q=QT,a=A1,dx=-PW*e,box=0);say_(s,Y0,q=QT,dx=PW*(1-e),box=1);s.bar();put2(f'x{i}',s)
    for i in range(8):s=Screen();s.top('23:52');say_(s,Y0,q=QT,wait=.25+.75*(.5-.5*math.cos(i/8*2*math.pi)));s.bar();put2(f'y{i}',s)
    for i in range(1,M+1):s=Screen();s.top('23:52');say_(s,Y0,q=QT,a=A2,nw=i);s.bar();put2(f'z{i}',s)
def phones3():
    "the same with clocks that go on through the film (23:41, 23:45, 23:48, 23:55): the question asked again (nx, ny, nz), and the photograph sent once more at the end (np)"
    M=len(A2.split(' '))
    for i in range(10):
        e=(i+1)/10;e=e*e*(3-2*e);s=Screen();s.top('23:45');say_(s,Y0,q=QT,a=A1,dx=-PW*e,box=0);say_(s,Y0,q=QT,dx=PW*(1-e),box=1);s.bar();put2(f'nx{i}',s)
    for i in range(8):s=Screen();s.top('23:45');say_(s,Y0,q=QT,wait=.25+.75*(.5-.5*math.cos(i/8*2*math.pi)));s.bar();put2(f'ny{i}',s)
    for i in range(1,M+1):s=Screen();s.top('23:45');say_(s,Y0,q=QT,a=A2,nw=i);s.bar();put2(f'nz{i}',s)
    for i in range(10):
        s=Screen();s.top('23:55');e=1-(1-i/9)**3
        if i:say_(s,Y0,photo=min(1.,e*1.3),pdy=(1-e)*420,typed='' if i<9 else None)
        else:say_(s,Y0,photo=0.)
        s.bar();put2(f'np{i}',s)
NG=6
def squares():
    "the photograph cut into 6 x 6 squares: on the phone, and nine of them as prints for the ring"
    P=SRC();W_,H_=P.size;m=min(W_,H_);Q=P.crop(((W_-m)//2,(H_-m)//2,(W_+m)//2,(H_+m)//2));c=m/NG;x0=30;w=PW-2*x0;y0=420
    for i in range(21):
        s=Screen((9,9,11));s.top('23:41');S=s.S;u=min(1.,i/10);g=0. if i<=10 else 11*(lambda e:e*e*(3-2*e))((i-10)/10);cw=(w-(NG-1)*g)/NG
        for a in range(NG):
            for b in range(NG):q=Q.crop((round(b*c),round(a*c),round((b+1)*c),round((a+1)*c))).resize((round(cw*S)+(1 if g==0 else 0),round(cw*S)+(1 if g==0 else 0)),Image.LANCZOS);s.im.paste(q,(round((x0+b*(cw+g))*S),round((y0+a*(cw+g))*S)))
        if i<=10:
            for k in range(1,NG):
                v=min(1.,max(0.,u*1.6-.12*k))
                if v>0:p=x0+k*w/NG;s.d.line([(p*S,y0*S),(p*S,(y0+w*v)*S)],fill=GOLD,width=4*S);r=y0+k*w/NG;s.d.line([(x0*S,r*S),((x0+w*v)*S,r*S)],fill=GOLD,width=4*S)
        s.bar();put2(f'k{i}',s)
    for n,(a,b) in enumerate(PICK):q=Q.crop((round(b*c),round(a*c),round((b+1)*c),round((a+1)*c))).resize((720,720),Image.LANCZOS);q.save(f'{T}/sq_{n}.jpg',quality=94,subsampling=0)
PICK=[(0,2),(0,4),(1,3),(2,1),(2,3),(3,2),(3,4),(4,0),(4,3)]                       # row, column; the first three show steam
def words3():
    "GPT-3's list of tokens (the same as GPT-2's), number and token"
    p=H+'/data/tokens.json';return json.load(open(p,encoding='utf-8'))
def toklist(n=78,stop=8887,start=6207):
    "the list runs past and stops at the word tea: a picture of the screen for every picture of the film"
    V=words3();rh=62;f=F(IR,40*2);fn=F(IM,33*2);cache={};S=2
    def row(i,c=TXT):
        k=(i,c)
        if k not in cache:
            im=Image.new('RGB',(PW*S,rh*S),BG);d=ImageDraw.Draw(im);d.text((250*S,rh*S//2),f'{i:,}',font=fn,fill=DIM if c==TXT else c,anchor='rm');d.text((300*S,rh*S//2),V[i],font=f,fill=c,anchor='lm');cache[k]=np.asarray(im.resize((PW,rh),Image.LANCZOS),np.float32)
            if len(cache)>6000:cache.pop(next(iter(cache)))
        return cache[k]
    y_=lambda u:(lambda e:e)(1-(1-u)**3.4) if u>.18 else None
    def pos(u):                                                                 # share of the time -> row that stands in the middle: from a place where most rows are whole words; quick to start, slow to stop
        e=u*u*(3-2*u);return start+(stop-start)*(1-(1-e)**2.6)
    rows=PH//rh+3
    def shot_(c,gold=0):
        i0=int(math.floor(c-PH/2/rh));o=np.zeros((PH+2*rh,PW,3),np.float32)+np.array(BG,np.float32);y=int(round((i0-(c-PH/2/rh))*rh))
        for j in range(rows):
            i=i0+j;a=y+j*rh+rh
            if 0<=i<len(V) and 0<=a<PH+rh:o[a:a+rh]=row(i,GOLD if gold and i==stop else TXT)
        return o[rh:rh+PH]
    for k in range(n):
        a,b=pos(k/(n-1)),pos(min(1.,(k+.5)/(n-1)));m=max(1,min(14,int(abs(b-a)*4)));im=sum(shot_(a+(b-a)*q/m) for q in range(m))/m;t=Image.fromarray(im.clip(0,255).astype(np.uint8));s=Screen();s.im=t;s.S=1;s.d=ImageDraw.Draw(t);s.d.rectangle([0,0,PW,96],fill=BG);s.top('23:41');s.bar();t.save(f'{T}/ph_t{k}.jpg',quality=92)
    t=Image.fromarray(shot_(stop,1).clip(0,255).astype(np.uint8));s=Screen();s.im=t;s.S=1;s.d=ImageDraw.Draw(t);s.d.rectangle([0,0,PW,96],fill=BG);s.top('23:41');s.bar();t.save(f'{T}/ph_t{n}.jpg',quality=94)
def strips():
    "a sentence and a long word on paper, already in the pieces into which GPT-3 cuts them"
    k=4700;em=.1111                                                              # dots for a metre; size of the letters in metres
    def strip(name,parts,widths,seed):
        ch=em*.6;Wt=int(sum(widths)*ch*k);h=int(.148*k);p=np.ones((h,Wt,3),np.float32)*np.array((238,234,224),np.float32)/255;p*=(1+.022*(noise(h,Wt,260,seed)-.5)+.014*(noise(h,Wt,4,seed+1)-.5))[...,None]
        im=Image.new('L',(Wt,h),0);d=ImageDraw.Draw(im);f=F(CB,em*k);d.text((.5*ch*k,h*.655),''.join(parts),font=f,fill=255,anchor='ls');i=np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)),np.float32)/255;i=np.clip((i-.30+.20*(noise(h,Wt,9,seed+2)-.5))*2.4,0,1)*(.90+.10*noise(h,Wt,60,seed+3))
        p=p*(1-i[...,None]*.95)+np.array((22,21,24),np.float32)/255*i[...,None]*.95;A=Image.fromarray((np.clip(p,0,1)*255+.5).astype(np.uint8));x=0
        for n,w_ in enumerate(widths):x1=x+w_*ch*k;A.crop((round(x),0,round(x1),h)).save(f'{T}/{name}_{n}.jpg',quality=94,subsampling=0);x=x1
    strip('pc',['Is',' the',' tea',' hot','?'],[3,4,4,3.5,1.5],820);strip('pw',['teaspoon','ful'],[8.5,3.5],830)
if __name__=='__main__':
    w=sys.argv[1:] or ['sol','gap','train','phone','num','web','photo','phone2','phone3','squares','tokens','strips']
    if 'sol' in w:
        sheet(sol,'sol',100,10)
        for i in(14,92,69,13,84,46,2,30):sol(i,2.6).save(f'{T}/sol_{i}.jpg',quality=94,subsampling=0)
    if 'gap' in w:
        sheet(gap,'gap',100,10)
        for n in('EGG IS HOT','QUEEN IS PERHAPS','GHOST IS PERHAPS','TEA IS HOT','! THE GREAT'):
            i=next(i for i,a in enumerate(D['gap']) if n in a);print(n,i);gap(i,2.6).save(f'{T}/gap_{i}.jpg',quality=94,subsampling=0)
    if 'train' in w:
        sheet(fact,'fact',56,8);sheet(alt,'alt',56,8)
        for i in(0,7,14,17,37):fact(i,2.6).save(f'{T}/fact_{i}.jpg',quality=94,subsampling=0)
        alt(37,2.6).save(f'{T}/alt_37.jpg',quality=94,subsampling=0)
    if 'phone' in w:phones()
    if 'num' in w:digits()
    if 'page' in w:page()
    if 'tri' in w:tri()
    if 'web' in w:web()
    if 'photo' in w:photo()
    if 'phone2' in w:phones2()
    if 'phone3' in w:phones3()
    if 'squares' in w:squares()
    if 'tokens' in w:toklist()
    if 'strips' in w:strips()
