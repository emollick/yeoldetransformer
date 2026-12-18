# W_lib.py : shared by the stations of the training works (H..N). Geometry constants come from W_geo.js, part helpers from E_lib (Asm).
from E_lib import *
import types
_J=r"""import(process.argv[1]).then(m=>{const o={};for(const k in m)if(typeof m[k]!=='function')o[k]=m[k];
o.BANK=m.BANK.map(B=>({id:B.id,n:B.n,rows:B.rows,g0:B.g0,x:[...Array(B.n).keys()].map(B.x),par:[...Array(B.n).keys()].map(c=>[...Array(B.rows).keys()].map(r=>B.par(c,r)))}));
o.gears=m.gearsOf();o.more=m.more?m.more():{};process.stdout.write(JSON.stringify(o))})"""
G=types.SimpleNamespace(**json.loads(subprocess.check_output(['node','--input-type=module','-e',_J,f'file://{H}/W_geo.js'],cwd=H)))
gy=lambda g:G.Y0+G.TREAD*g
gz=lambda g:G.Z0+G.RISE*g
colX=lambda v:G.X0+(v-11.5)*G.CP
def T(x=0,y=0,z=0):return Matrix.Translation((x,y,z))
def RX(a):return Matrix.Rotation(a,4,'X')
def RY(a):return Matrix.Rotation(a,4,'Y')
def RZ(a):return Matrix.Rotation(a,4,'Z')
def front(x,y,z):return T(x,y,z)@RX(pi/2)                       # drawing seen from the front: x right, y up, faces the visitor
def txt(b,s,size,m='black',res=2):return label(b,s,size,m,res)   # flat lettering facing +z
def plateM(b,w,h,s,size=None,m='enamel',ink='black',t=.004,rim='brass'):
    """enamel plate with lettering, faces +z, centre at the origin"""
    a=Asm(b);P=rrect(-w/2,w/2,-h/2,h/2,min(w,h)*.12,2);a.tp(P,0,t,m,bev=.0008)
    if rim:a.line(P,'t',t,1,d=min(w,h)*.07,w=min(w,h)*.02,m=ink)
    if s:
        me=txt(b,s,size or h*.62,ink);xs=[v.co.x for v in me.vertices];W=max(xs)-min(xs);k=min(1,(w*.86)/max(W,1e-6));a.add(me,T(0,0,t+.0004)@Matrix.Diagonal((k,k if k>.8 else (k+1)/2,1,1)))
    return a.mesh()
def rope(P,n=4):return P
def column(a,x,y,z0,z1,r,m='green'):
    """fluted-looking turned column with base and capital"""
    h=z1-z0;a.turn((x,y,z0),'+z',[(0,0),(r*1.9,0),(r*1.9,.018),(r*1.6,.026),(r*1.6,.04),(r*1.25,.055),(r*1.05,.075),(r,.10),(r*.86,h-.09),(r*.95,h-.075),(r*1.2,h-.06),(r*1.35,h-.045),(r*1.65,h-.035),(r*1.65,h-.012),(r*1.8,h-.01),(r*1.8,h),(0,h)],m,18)
    for q in(.05,h-.055):a.ring((x,y,z0+q),'+z',r*1.36,r*.8,.005,'gilt',18)
