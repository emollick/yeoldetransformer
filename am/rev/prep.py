# rev/prep.py : geo/all.* -> geo/mesh.bin + geo/objs.txt for clash.cpp (welds, orients every closed piece outward, drops degenerate triangles)
import json,numpy as np,sys,time
from scipy.sparse import coo_array
from scipy.sparse.csgraph import connected_components
D='/home/user/w/am/rev/geo/';pre=sys.argv[1] if len(sys.argv)>1 else 'all'
J=json.load(open(D+pre+'.json'));V=np.fromfile(D+pre+'.v.f32','<f4').reshape(-1,3);T=np.fromfile(D+pre+'.t.i32','<i4').reshape(-1,3)
out=open(D+'mesh.bin','wb');np.array([len(J['meshes'])],'<i4').tofile(out)
st=dict(turned=0,open_pieces=0,closed=0,degen=0);info=[]
t0=time.time()
for k,m in enumerate(J['meshes']):
    v=V[m['vo']:m['vo']+m['nv']].astype(np.float64);t=T[m['to']:m['to']+m['nt']].copy()
    p=v[t];ar=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
    ok=ar>1e-13;st['degen']+=int((~ok).sum());t=t[ok]
    if not len(t):
        np.array([0,0],'<i4').tofile(out);info.append(dict(closed=0,n=0));continue
    # weld
    _,w=np.unique(np.round(v*1e6).astype(np.int64),axis=0,return_inverse=True);w=w.reshape(-1);tw=w[t]
    good=(tw[:,0]!=tw[:,1])&(tw[:,1]!=tw[:,2])&(tw[:,0]!=tw[:,2]);
    nw=int(w.max())+1
    e=np.vstack([tw[:,[0,1]],tw[:,[1,2]],tw[:,[2,0]]]);se=np.sort(e,axis=1);nt=len(t)
    ue,first,inv,cnt=np.unique(se[:,0].astype(np.int64)*nw+se[:,1],return_index=True,return_inverse=True,return_counts=True);inv=inv.reshape(-1)
    fe=np.tile(np.arange(nt),3)
    nc,lab=connected_components(coo_array((np.ones(3*nt,np.int8),(fe,nt+inv)),shape=(nt+len(ue),nt+len(ue))),directed=False);c=lab[:nt]
    bd=np.zeros(nc,np.int64);np.add.at(bd,c[fe[first[cnt==1]]],1)
    # orientation consistency is assumed (bmesh recalc) ; signed volume per piece
    q=v[t];lo=np.full((nc,3),1e9);hi=np.full((nc,3),-1e9);np.minimum.at(lo,c,q.min(1));np.maximum.at(hi,c,q.max(1))
    pp=q-((lo+hi)/2)[c][:,None];vol=np.zeros(nc);np.add.at(vol,c,np.einsum('ij,ij->i',pp[:,0],np.cross(pp[:,1],pp[:,2]))/6)
    used=np.unique(c);turn=(vol<-1e-14)&(bd==0);f=turn[c];t[f]=t[f][:,::-1]
    st['turned']+=int(turn[used].sum());st['open_pieces']+=int((bd[used]>0).sum());st['closed']+=int((bd[used]==0).sum())
    # triangle flag: 1 = belongs to a closed piece
    fl=(bd[c]==0).astype(np.int32)
    np.array([len(v),len(t)],'<i4').tofile(out);v.astype('<f4').tofile(out);t.astype('<i4').tofile(out);fl.astype('<i4').tofile(out);c.astype('<i4').tofile(out)
    info.append(dict(closed=float(fl.mean()),n=len(t),pieces=int(len(used)),vol=float(np.abs(vol[used]).sum()),lo=v.min(0).tolist(),hi=v.max(0).tolist()))
out.close()
with open(D+'objs.txt','w') as f:
    for i,o in enumerate(J['objs']):
        nm=o['n'].replace(' ','_');f.write(f"{i} {o['st']} {o['mv']} {o['hide']} {o['mesh']} "+' '.join('%.9g'%x for x in o['W'])+f" {nm}\n")
json.dump(info,open(D+'mesh_info.json','w'))
print(st,round(time.time()-t0,1),'s')
