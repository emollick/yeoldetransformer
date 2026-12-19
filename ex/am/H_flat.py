# H_flat.py : flat faces shade flat, for the film (export.py does the same for the page). Geometry is not touched, only split normals.
# lib.B.extrude fills a plate with sliver triangles, so a corner normal averaged over the faces that touch a vertex (Blender: by angle; polish()/wn(): by the
# area of each triangle) leans out toward the bevel and the whole plate shades like a cushion. Here a face counts with the area of the whole flat region
# it belongs to, once per smooth fan. Sharp edges and fans stay as they are.   import H_flat; n=H_flat.flat()   (all meshes) or H_flat.flat([me,...])
import bpy,numpy as np
from scipy.sparse import coo_array
from scipy.sparse.csgraph import connected_components
def flat_one(me):
    nl,nf=len(me.loops),len(me.polygons)
    if not nf:return False
    lv=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',lv);le=np.empty(nl,np.int32);me.loops.foreach_get('edge_index',le)
    cn=np.empty(nl*3,np.float32);me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)
    ls=np.empty(nf,np.int32);lt=np.empty(nf,np.int32);pn=np.empty(nf*3,np.float32);pa=np.empty(nf,np.float32)
    me.polygons.foreach_get('loop_start',ls);me.polygons.foreach_get('loop_total',lt);me.polygons.foreach_get('normal',pn);me.polygons.foreach_get('area',pa);pn=pn.reshape(-1,3)
    lp=np.empty(nl,np.int32);lp[np.repeat(ls,lt)+(np.arange(lt.sum())-np.repeat(np.cumsum(lt)-lt,lt))]=np.repeat(np.arange(nf),lt)
    q=np.round(cn*255).astype(np.int64)+256;k=(lv.astype(np.int64)<<30)|(q[:,0]<<20)|(q[:,1]<<10)|q[:,2];_,fan=np.unique(k,return_inverse=True);fan=fan.reshape(-1)
    od=np.argsort(le,kind='stable');a,b=od[:-1],od[1:];p=le[a]==le[b];f0,f1=lp[a[p]],lp[b[p]]
    ok=(pn[f0]*pn[f1]).sum(1)>np.where(np.minimum(pa[f0],pa[f1])<2e-8,1-1e-4,1-6e-6);f0,f1=f0[ok],f1[ok]
    ng,g=connected_components(coo_array((np.ones(len(f0),np.int8),(f0,f1)),shape=(nf,nf)),directed=False);A=np.bincount(g,weights=pa,minlength=ng)
    _,gi,gc=np.unique(fan.astype(np.int64)*ng+g[lp],return_inverse=True,return_counts=True);w=A[g[lp]]/gc[gi.reshape(-1)]
    acc=np.zeros((fan.max()+1,3));np.add.at(acc,fan,pn[lp]*w[:,None]);n=acc[fan];l=np.linalg.norm(n,axis=1,keepdims=True);n=n/np.maximum(l,1e-20)
    good=(l[:,0]>1e-18)&((n*cn).sum(1)>.6);n=np.where(good[:,None],n,cn)
    if float(np.abs(n-cn).max())<2e-3:return False
    me.normals_split_custom_set(n.tolist());return True
def flat(meshes=None):
    if meshes is None:meshes={o.data for o in bpy.context.scene.objects if o.type=='MESH' and not o.modifiers}
    return sum(flat_one(m) for m in meshes)
