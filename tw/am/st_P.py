# st_P.py : the enamel name plates of the 24 tablets, both sides, as they sit on the original tablets (tablet.py). The page makes the brass around them from the visitor's own numbers (plates.js).
from W_lib import *
import tablet as TAB, bmesh
def weld(me):
    bm=bmesh.new();bm.from_mesh(me);bl=[i for i,x in enumerate(me.materials) if x.name=='black']
    dead=[f for f in bm.faces if f.material_index in bl and abs(f.normal.y)>.9 and f.normal.y*f.calc_center_median().y<0]
    bmesh.ops.delete(bm,geom=dead,context='FACES');bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bm.to_mesh(me);bm.free();return me
def build(b):
    plq=b.box(.19,.07,.003,'enamel',.002);R=RX(pi/2)
    for v,w in enumerate(TAB.VOC):
        sz=.052 if len(w)<6 else (.042 if len(w)<7 else .034)
        if len(w)==1:sz=.085
        tx=b.text(w,sz,.0016,'black',font=TAB.FONT);parts=[]
        for s in(0,1):
            F=RZ(pi*s)@R;parts+=[(plq,F@T(0,-.02,TAB.TT/2+.001)),(tx,F@T(0,-.02,TAB.TT/2+.003))]
        b.node(f'P.lab.{v}',weld(b.join(parts)))
