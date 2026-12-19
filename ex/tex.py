"""Everything printed in the film: the hundred answers of the chatbot, the hundred of the machine, the fifty-six cards it was trained on, the pictures on the phone, the photograph and the page in the ring.
   python tex.py [what ...]      writes ex/tex/*.png|jpg      (what: sol gap train phone page)"""
import json,os,sys,math,random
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
if __name__=='__main__':
    w=sys.argv[1:] or ['sol','gap','train','phone','page','num','tri','web','photo']
    if 'sol' in w:
        sheet(sol,'sol',100,10)
        for i in(14,92,69,13,84,46,2,30):sol(i,2.6).save(f'{T}/sol_{i}.jpg',quality=94,subsampling=0)
    if 'gap' in w:
        sheet(gap,'gap',100,10)
        for n in('EGG IS HOT','QUEEN IS PERHAPS','GHOST IS PERHAPS','TEA IS HOT','! THE GREAT'):
            i=next(i for i,a in enumerate(D['gap']) if n in a);print(n,i);gap(i,2.6).save(f'{T}/gap_{i}.jpg',quality=94,subsampling=0)
    if 'train' in w:
        sheet(fact,'fact',56,8);sheet(alt,'alt',56,8)
        for i in(0,17,37):fact(i,2.6).save(f'{T}/fact_{i}.jpg',quality=94,subsampling=0)
        alt(37,2.6).save(f'{T}/alt_37.jpg',quality=94,subsampling=0)
    if 'phone' in w:phones()
    if 'num' in w:digits()
    if 'page' in w:page()
    if 'tri' in w:tri()
    if 'web' in w:web()
    if 'photo' in w:photo()
