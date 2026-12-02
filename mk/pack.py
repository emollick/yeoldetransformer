# pack.py: the machine's full-resolution geometry (am/H_cache) -> geo.bin for draw.cpp, inst.json for the scene scripts
#   /home/user/w/ve/bin/python pack.py
import json,numpy as np,sys
from scipy.sparse import coo_array
from scipy.sparse.csgraph import connected_components
C='/home/user/w/am/H_cache/'
mats={};matinfo=[];meshes=[];inst=[];P=[];N=[];M=[];K=[];F=[];I=[];vo=io=0
for x in 'ABCDEFG':
    J=json.load(open(C+x+'.json'));B=open(C+x+'.bin','rb').read();lut=[]
    for m in J['mats']:
        if m['name'] not in mats:mats[m['name']]=len(matinfo);matinfo.append(dict(name=m['name'],color=m['color'],metal=m['metal'],emit=m['emit'],trans=m.get('trans',0)))
        lut.append(mats[m['name']])
    lut=np.array(lut,np.uint16);base=len(meshes)
    for m in J['meshes']:
        nv,ni,o=m['nv'],m['ni'],m['o']
        p=np.frombuffer(B,'<f4',nv*3,o).reshape(-1,3);o+=nv*12;n=np.frombuffer(B,'<f4',nv*3,o).reshape(-1,3);o+=nv*12
        i=np.frombuffer(B,'<u4',ni,o);o+=ni*4;mt=np.frombuffer(B,'u1',nv,o);o+=nv;f=np.frombuffer(B,'u1',nv,o)
        _,w=np.unique(np.round(p.astype(np.float64)*1e6).astype(np.int64),axis=0,return_inverse=True);w=w.reshape(-1);nw=int(w.max())+1
        t=w[i.reshape(-1,3)];a=np.concatenate([t[:,0],t[:,1]]);b=np.concatenate([t[:,1],t[:,2]])
        nc,lab=connected_components(coo_array((np.ones(len(a),np.int8),(a,b)),shape=(nw,nw)),directed=False)
        # renumber components that are actually used by triangles
        c=lab[w].astype(np.uint16) if nc<65000 else (lab[w]%65000).astype(np.uint16)
        meshes.append((vo,nv,io,ni,nc,p.min(0),p.max(0)))
        P.append(p);N.append(n);M.append(lut[mt]);K.append(c);F.append(f);I.append(i);vo+=nv;io+=ni
    for nm,mi,s in J['nodes']:inst.append(dict(n=nm,m=base+mi,s=s))
    for nm,mi,T in J['statics']:inst.append(dict(n=nm,m=base+mi,T=[round(v,7) for v in T]))
P=np.concatenate(P);N=np.concatenate(N);M=np.concatenate(M);K=np.concatenate(K);F=np.concatenate(F);I=np.concatenate(I)
with open('/home/user/w/mk/geo.bin','wb') as f:
    f.write(np.array([0x31474D41,len(meshes),len(P),len(I)],'<u4').tobytes())
    for (a,b,c,d,nc,lo,hi) in meshes:f.write(np.array([a,b,c,d,nc],'<u4').tobytes()+np.array([*lo,*hi],'<f4').tobytes())
    for A,t in((P,'<f4'),(N,'<f4'),(M,'<u2'),(K,'<u2'),(F,'u1')):
        b=A.astype(t).tobytes();f.write(b+b'\0'*((-len(b))%4))
    f.write(I.astype('<u4').tobytes())
json.dump(dict(mats=matinfo,inst=inst,nmesh=len(meshes),box=[[*map(float,m[5]),*map(float,m[6])] for m in meshes]),open('/home/user/w/mk/inst.json','w'))
print(len(meshes),'meshes',len(inst),'instances',len(P),'verts',len(I)//3,'tris',len(matinfo),'materials',[m['name'] for m in matinfo])
