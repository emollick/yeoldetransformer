# numbers.py : the 732 numbers, and where each one lives in the laid-out kit. Used by the scenes about the numbers and about training.
import sys;sys.path.insert(0,'/home/user/w/mk')
from kit import *
V="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split()
MODEL=json.load(open('/home/user/w/am/model.json'))
KL=np.load(H+'/kitlay.npz',allow_pickle=True);PL=json.loads(str(KL['places']))
CX,CZ=.15,2.55
CW,CH=5.6,3.46
def flat(m):
    """all 732 numbers in page order: for each word keys 2, values 4, queries 3, residuals 4; then wall 1 (12 rows of 8), the 12 stops, wall 2 (12 rows of 24), the 24 rods"""
    o=[]
    for v in range(24):o+=[*m['K'][v],*m['V'][v],*m['Q'][v],*m['R'][v]]
    for h in range(12):o+=list(m['W1'][h])
    o+=list(m['b'])
    for h in range(12):o+=[m['W2'][v][h] for v in range(24)]
    o+=list(m['c']);return np.array(o,float)
NUM=flat(MODEL)
def cell(p,n):
    x0,z1,w,h=PL[p];c,r={'tab':(12,2),'w1':(8,12),'stop':(12,1),'rod':(24,1),'w2':(24,12)}[p];return np.array([x0+w/c*(n%c+.5),0,z1-h/r*(n//c+.5)])
def where(m=None):
    """world position in the kit of each of the 732 numbers"""
    m=m or MODEL;o=[]
    for v in range(24):
        c=cell('tab',v)
        for i in range(2):o.append(c+[-.0875+.035*i,0,.1])
        for i in range(4):o.append(c+[-.0875+.035*(i+2),0,.1])
        for i in range(3):o.append(c+[-.09+.03*i,0,-.1])
        for i in range(4):o.append(c+[-.09+.03*(i+3),0,-.1])
    for h in range(12):
        for i in range(8):o.append(cell('w1',h*8+i)+[.09*m['W1'][h][i],0,0])
    for h in range(12):o.append(cell('stop',h))
    for h in range(12):
        for v in range(24):o.append(cell('w2',h*24+v)+[0,0,.085*m['W2'][v][h]])
    for v in range(24):o.append(cell('rod',v)+[0,0,.1])
    return np.array(o)
G=geo()
IX=dict(tab=np.array([G.ix[f'E.tab.{v}.0'] for v in range(24)]),
 l1=np.array([G.ix[f'C.lev.{h}.{i}'] for h in range(12) for i in range(8)]),r1=np.array([G.ix[f'C.rid.{h}.{i}'] for h in range(12) for i in range(8)]),p1=np.array([G.ix[f'C.pul.{h}.{i}'] for h in range(12) for i in range(8)]),
 l2=np.array([G.ix[f'D.lev.{v}.{h}'] for h in range(12) for v in range(24)]),c2=np.array([G.ix[f'D.clp.{v}.{h}'] for h in range(12) for v in range(24)]),p2=np.array([G.ix[f'D.pul.{v}.{h}'] for h in range(12) for v in range(24)]),
 dr=np.array([G.ix[f'C.drum.{h}'] for h in range(12)]),dg=np.array([G.ix[f'C.dog.{h}'] for h in range(12)]),fn=np.array([G.ix[f'C.fin.{h}'] for h in range(12)]),pn=np.array([G.ix[f'C.pin.{h}'] for h in range(12)]),rd=np.array([G.ix[f'D.rod.{v}'] for v in range(24)]))
NUMI=np.concatenate(list(IX.values()))        # the parts that carry the numbers
# which numbered part each number belongs to (index into a list of 24 tablets, 96 levers, 12 drums, 288 levers, 24 rods)
def unitof(n):
    if n<312:return ('tab',n//13)
    if n<408:return ('l1',n-312)
    if n<420:return ('dr',n-408)
    if n<708:return ('l2',n-420)
    return ('rd',n-708)
ZS=lambda:np.load(H+'/train_snap.npz')
def model_at(Z,s):
    """the numbers at (fractional) snapshot s"""
    a=int(np.floor(s));b=min(a+1,len(Z['step'])-1);k=s-a;return {q:Z[q][a]*(1-k)+Z[q][b]*k for q in('K','Q','V','R','W1','b','W2','c')}
REL={}
def setnumbers(st,m,tablets=True):
    """move the pulleys, stops and rods of the kit to the numbers in m. returns scene-made tablets for Draw.dyn and their style records (E.tab parts must be hidden then)"""
    P=KL['P'];A=st.A
    W1=np.clip(np.array(m['W1']),-1,1).ravel();W1f=np.array(MODEL['W1']).ravel()
    for k in('r1','p1'):A['M'][IX[k],3]=P[IX[k],3]+.09*(W1-W1f)
    W2=np.clip(np.array(m['W2']),-1,1).T.ravel();W2f=np.array(MODEL['W2']).T.ravel()
    for k in('c2','p2'):A['M'][IX[k],11]=P[IX[k],11]+.085*(W2-W2f)
    c=np.array(m['c'])-np.array(MODEL['c']);A['M'][IX['rd'],11]=P[IX['rd'],11]+.08*c
    db=np.array(m['b'])-np.array(MODEL['b'])
    for h in range(12):
        a=-.8*db[h]      # the dog turns on its drum
        for k in('dg',):
            i=IX[k][h];R=P[i].reshape(3,4).copy();c_=P[IX['dr'][h]].reshape(3,4)[:,3];ca,sa=math.cos(a),math.sin(a);Q=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]);R[:,:3]=Q@R[:,:3];R[:,3]=c_+Q@(R[:,3]-c_);A['M'][i]=R.ravel()
    if not tablets:return None,None
    ms=[sheet.tabletmesh([*m['K'][v],*m['V'][v]],[*m['Q'][v],*m['R'][v]],v) for v in range(24)];X=sheet.extra(24)
    for v in range(24):
        c=cell('tab',v);X['M'][v][3]=c[0];X['M'][v][7]=0;X['M'][v][11]=c[2]
    return ms,X
def shed(o,x0,y0,w,h,k,a=1.,wash=True):
    """a pen elevation of the sort of shed the big ones live in: x0,y0 bottom left; drawn from left to right as k goes 0..1"""
    import skia
    if a<=0 or k<=0:return
    o.c.save();o.c.clipRect(skia.Rect.MakeLTRB(x0-400,0,x0+w*ease(k)+4,1080));bay=66;n=int(w/bay)+1;top=y0-h;r=np.random.default_rng(5)
    if wash:
        o.poly([(x0,y0),(x0+w,y0),(x0+w,top),(x0,top)],(196,204,206),.55*a,True);o.poly([(x0,top),(x0+w,top),(x0+w,top-18),(x0,top-18)],(150,160,165),.5*a,True)
        for i in range(n):
            x=x0+i*bay;o.poly([(x,top-18),(x+bay,top-18),(x+bay,top-54)],(186,206,214),.55*a,True)
    o.line([(x0-260,y0),(x0+w,y0)],INK,2.2,a);o.line([(x0,y0),(x0,top-18)],INK,2.4,a);o.line([(x0,top),(x0+w,top)],INK,1.8,a);o.line([(x0,top-18),(x0+w,top-18)],INK,1.4,a)
    for i in range(n):
        x=x0+i*bay;o.line([(x+bay,y0),(x+bay,top)],INK,1.1,a*.8);o.line([(x,top-18),(x+bay,top-54),(x+bay,top-18)],INK,1.5,a)
        for j in range(1,5):o.line([(x+bay*j/5,top-18-36*j/5),(x+bay*j/5,top-18)],INK,.7,a*.6)
        for j in range(9):o.line([(x+10,top+26+j*9),(x+bay-10,top+26+j*9)],INK,.9,a*.75)
        o.rect(x+9,top+20,bay-18,86,INK,a*.9,stroke=1.1)
        if i%4==2:o.rect(x+18,y0-62,bay-36,62,INK,a,stroke=1.2);o.dot((x+bay-24,y0-30),2,INK,a)
        else:
            o.ring((x+bay/2,y0-40),19,INK,1.2,a,1,seed=3);
            for q in range(3):an=q*2.094+.3*i;o.line([(x+bay/2,y0-40),(x+bay/2+17*math.cos(an),y0-40+17*math.sin(an))],INK,1.1,a)
    # the wires that feed it
    for q,(px,ph) in enumerate(((x0-90,150),(x0-210,170))):
        o.line([(px-12,y0),(px,y0-ph),(px+12,y0)],INK,1.5,a)
        for j in range(1,5):o.line([(px-12+2.4*j,y0-ph*j/5),(px+12-2.4*j+2.4,y0-ph*(j+.9)/5)],INK,.9,a*.8)
        for j in(0,1):o.line([(px-30,y0-ph*(.74+.16*j)),(px+30,y0-ph*(.74+.16*j))],INK,1.5,a)
    for j in(0,1):
        for sx in(-28,28):o.line([(x0-210+sx,y0-170*(.74+.16*j)+4),(x0-150+sx,y0-150*(.74+.16*j)+16),(x0-90+sx,y0-150*(.74+.16*j)+4)],INK,.8,a*.7,curve=True);o.line([(x0-90+sx,y0-150*(.74+.16*j)+4),(x0-40+sx*.5,y0-h*.8),(x0,top+8)],INK,.8,a*.7,curve=True)
    o.c.restore()
