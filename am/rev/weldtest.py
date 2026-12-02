import json,numpy as np,collections
from scipy.sparse import coo_array
from scipy.sparse.csgraph import connected_components
D='/home/user/w/am/rev/geo/';J=json.load(open(D+'all.json'));V=np.fromfile(D+'all.v.f32','<f4').reshape(-1,3);T=np.fromfile(D+'all.t.i32','<i4').reshape(-1,3)
for tol in (1e-6,5e-6,2e-5):
    tot=collections.Counter();ex=collections.Counter()
    for k,m in enumerate(J['meshes']):
        v=V[m['vo']:m['vo']+m['nv']].astype(np.float64);t=T[m['to']:m['to']+m['nt']]
        p=v[t];ar=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);t=t[ar>1e-13]
        _,w=np.unique(np.round(v/tol).astype(np.int64),axis=0,return_inverse=True);w=w.reshape(-1);tw=w[t]
        g=(tw[:,0]!=tw[:,1])&(tw[:,1]!=tw[:,2])&(tw[:,0]!=tw[:,2]);tw=tw[g];nt=len(tw)
        if not nt:continue
        e=np.vstack([tw[:,[0,1]],tw[:,[1,2]],tw[:,[2,0]]]);se=np.sort(e,axis=1);nw=int(w.max())+1
        ue,first,inv,cnt=np.unique(se[:,0].astype(np.int64)*nw+se[:,1],return_index=True,return_inverse=True,return_counts=True);inv=inv.reshape(-1);fe=np.tile(np.arange(nt),3)
        nc,lab=connected_components(coo_array((np.ones(3*nt,np.int8),(fe,nt+inv)),shape=(nt+len(ue),nt+len(ue))),directed=False);c=lab[:nt]
        bd=np.zeros(nc,np.int64);np.add.at(bd,c[fe[first[cnt==1]]],1);used=np.unique(c);cn=np.bincount(c,minlength=nc)
        op=used[bd[used]>0];tot['open']+=len(op);tot['closed']+=len(used)-len(op);tot['opentri']+=int(cn[op].sum());tot['tri']+=nt
        st=m['name'][0];ex[st+(' open')]+=len(op);ex[st+' opentri']+=int(cn[op].sum())
    print(tol,dict(tot),dict(ex))
