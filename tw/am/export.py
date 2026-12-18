# export.py: build the stations with Blender and write the data for the interactive page (web/).
#   cd /home/user/w/am && ../ve/bin/python export.py            # everything that changed (one command: geometry, kinematics, page data)
#   ../ve/bin/python export.py --st C,D                         # only these stations (the others keep their last export)
#   ../ve/bin/python export.py --force                          # ignore the cache
#   ../ve/bin/python export.py --no-build                       # only re-copy the kinematics and re-pack
# Each station is built in its own process, dumped raw to H_cache/X.{json,bin}; H_pack.mjs then makes LODs, quantises and
# deflates to web/data/X.wasm (a valid wasm module whose one custom section holds the deflated bytes, so any static host serves it).
import os,sys,json,hashlib,subprocess,time,argparse
H=os.path.dirname(os.path.abspath(__file__));CACHE=H+'/H_cache';SCHEMA=9
SRC=os.environ.get('AM_SRC',H) # development only: where st_X.py live
STATIONS='ABCDEFG'
def sha(p):
    try:return hashlib.sha1(open(p,'rb').read()).hexdigest()
    except OSError:return ''
def stale(x):
    try:j=json.load(open(f'{CACHE}/{x}.json'))
    except Exception:return 'no cache'
    if j.get('schema')!=SCHEMA:return 'schema'
    if f'{SRC}/st_{x}.py' not in j['deps']:return 'different source'
    for p,h in j['deps'].items():
        if sha(p)!=h:return os.path.basename(p)
    return os.path.exists(f'{CACHE}/{x}.bin') and None
# ------------------------------------------------------------------------------------------------- one station, inside Blender
def one(x):
    sys.path.insert(0,H)
    if SRC!=H:sys.path.insert(0,SRC)
    os.environ['NOLOOK']='1' # plain materials: the film's light and shaders stay out
    import bpy,numpy as np,importlib
    import lib
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t0=time.time();m=importlib.import_module('st_'+x);m.build(lib.B(x));tb=time.time()-t0
    dg=bpy.context.evaluated_depsgraph_get();dg.update()
    mats=[];mix={}
    def matinfo(mt):
        d=dict(name=mt.name,color=list(mt.diffuse_color)[:3],metal=0.,rough=.5,coat=0.,emit=[0,0,0],alpha=1.,trans=0.)
        if mt.name in lib.PAL:
            c,me,ro=lib.PAL[mt.name];d.update(color=list(c),metal=me,rough=ro,coat=.5 if mt.name in('enamel','green','porcelain','black') else 0.);return d
        if mt.use_nodes and mt.node_tree:
            for n in mt.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED':
                    g=lambda k,dv=None:(n.inputs[k].default_value if k in n.inputs else dv)
                    bc=n.inputs['Base Color']
                    if not bc.is_linked:d['color']=list(bc.default_value)[:3]
                    d.update(metal=float(g('Metallic',0)),rough=float(g('Roughness',.5)),coat=float(g('Coat Weight',0)),alpha=float(g('Alpha',1)),trans=float(g('Transmission Weight',0)),linked=bc.is_linked)
                    e=g('Emission Color');s=float(g('Emission Strength',0) or 0)
                    if e is not None and s>0:d['emit']=[float(c)*s for c in list(e)[:3]]
                elif n.type=='EMISSION':
                    s=float(n.inputs['Strength'].default_value);d['emit']=[float(c)*s for c in list(n.inputs['Color'].default_value)[:3]]
                elif n.type in('BSDF_GLASS','BSDF_TRANSPARENT'):d['trans']=1.
        return d
    def mid(mt):
        k=mt.name if mt else '__none'
        if k not in mix:
            mix[k]=len(mats);mats.append(matinfo(mt) if mt else dict(name='none',color=[.6,.6,.6],metal=0.,rough=.5,coat=0.,emit=[0,0,0],alpha=1.,trans=0.))
        return mix[k]
    meshes=[];key={};blobs=[];off=0
    tally=dict(turned=0,both=0)
    def orient(P,N,I):
        # the page draws front faces only: turn closed pieces that came out inside out (mirrored ones), and mark the vertices of thin
        # sheets (flat open pieces: engraved lettering, inlays, labels) whose faces H_pack must give a second side
        F=np.zeros(len(P),np.uint8);_,w=np.unique(np.round(P.astype(np.float64)*1e6).astype(np.int64),axis=0,return_inverse=True);w=w.reshape(-1);nw=int(w.max())+1
        I=I.reshape(-1,3).copy();N=N.copy();T=w[I];nt=len(T);e=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1);fe=np.tile(np.arange(nt),3)
        ue,first,inv,cnt=np.unique(e[:,0].astype(np.int64)*nw+e[:,1],return_index=True,return_inverse=True,return_counts=True);inv=inv.reshape(-1);ne=len(ue)
        nc,lab=connected_components(coo_array((np.ones(3*nt,np.int8),(fe,nt+inv)),shape=(nt+ne,nt+ne)),directed=False);c=lab[:nt] # pieces: faces that share edges
        bd=np.zeros(nc,np.int64);np.add.at(bd,c[fe[first[cnt==1]]],1);q=P[I].astype(np.float64)
        lo=np.full((nc,3),1e9);hi=np.full((nc,3),-1e9);np.minimum.at(lo,c,q.min(1));np.maximum.at(hi,c,q.max(1));p=q-((lo+hi)/2)[c][:,None]
        cr=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])/2;l=np.linalg.norm(cr,axis=1);A=np.zeros(nc);np.add.at(A,c,l);vol=np.zeros(nc);np.add.at(vol,c,(p.sum(1)*cr).sum(1)/9)
        K=np.zeros((nc,3,3));np.add.at(K,c,cr[:,:,None]*cr[:,None,:]/np.maximum(l,1e-30)[:,None,None]);flat=np.linalg.eigvalsh(K)[:,2]>.97*A # every face in one plane, whichever way it looks
        V=np.zeros((nc,3));np.add.at(V,c,cr);big=(A>2)&(np.linalg.norm(V,axis=1)>.2*A) # and whole rooms left open on a side (the lobby beyond the door)
        turn=(bd==0)&(vol<-1e-13);both=(bd>0)&(flat|(vol<0)|big);t=turn[c];I[t]=I[t][:,::-1];N[np.unique(I[t])]*=-1;F[I[both[c]].ravel()]=1;tally['turned']+=int(turn.sum());tally['both']+=int(both[c].sum())
        return I.reshape(-1).astype('<u4'),N.astype('<f4'),F
    from scipy.sparse import coo_array
    from scipy.sparse.csgraph import connected_components
    def addmesh(me,slots):
        nonlocal off
        me.calc_loop_triangles();nt=len(me.loop_triangles)
        if nt==0:return -1
        nv=len(me.vertices);nl=len(me.loops)
        co=np.empty(nv*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
        lv=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',lv)
        cn=np.empty(nl*3,np.float32);me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)
        tl=np.empty(nt*3,np.int32);me.loop_triangles.foreach_get('loops',tl)
        tm=np.empty(nt,np.int32);me.loop_triangles.foreach_get('material_index',tm)
        tv=lv[tl].reshape(-1,3);p=co[tv]
        # drop degenerate triangles
        ar=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);ok=(ar>1e-12)&(tv[:,0]!=tv[:,1])&(tv[:,1]!=tv[:,2])&(tv[:,0]!=tv[:,2])
        tl=tl.reshape(-1,3)[ok].ravel();tm=tm[ok]
        if not len(tm):return -1
        lut=np.array([mid(s) for s in slots] or [mid(None)],np.int32);vm=np.repeat(lut[np.clip(tm,0,len(lut)-1)],3)
        # normals within each smooth fan, weighted by the area of the whole flat region a face belongs to (not of the sliver triangles it happens
        # to be cut into): wide flat faces stay flat right up to their bevels
        np_=len(me.polygons);ls=np.empty(np_,np.int32);lt=np.empty(np_,np.int32);pn=np.empty(np_*3,np.float32);pa=np.empty(np_,np.float32)
        me.polygons.foreach_get('loop_start',ls);me.polygons.foreach_get('loop_total',lt);me.polygons.foreach_get('normal',pn);me.polygons.foreach_get('area',pa);pn=pn.reshape(-1,3)
        lp=np.empty(nl,np.int32);lp[np.repeat(ls,lt)+(np.arange(lt.sum())-np.repeat(np.cumsum(lt)-lt,lt))]=np.repeat(np.arange(np_),lt)
        qc=np.round(cn*255).astype(np.int64)+256;fk=(lv.astype(np.int64)<<30)|(qc[:,0]<<20)|(qc[:,1]<<10)|qc[:,2];_,fi=np.unique(fk,return_inverse=True);fi=fi.reshape(-1)
        le=np.empty(nl,np.int32);me.loops.foreach_get('edge_index',le);od=np.argsort(le,kind='stable');s0,s1=od[:-1],od[1:];pr=le[s0]==le[s1];f0,f1=lp[s0[pr]],lp[s1[pr]]
        fl=(pn[f0]*pn[f1]).sum(1)>np.where(np.minimum(pa[f0],pa[f1])<2e-8,1-1e-4,1-6e-6);f0,f1=f0[fl],f1[fl];ng,gr=connected_components(coo_array((np.ones(len(f0),np.int8),(f0,f1)),shape=(np_,np_)),directed=False)
        gA=np.bincount(gr,weights=pa,minlength=ng);_,gi,gc=np.unique(fi.astype(np.int64)*ng+gr[lp],return_inverse=True,return_counts=True);wt=gA[gr[lp]]/gc[gi.reshape(-1)] # a region counts once per fan
        acc=np.zeros((fi.max()+1,3));np.add.at(acc,fi,pn[lp]*wt[:,None]);an=acc[fi];al=np.linalg.norm(an,axis=1,keepdims=True);an=an/np.maximum(al,1e-20);ok2=(al[:,0]>1e-16)&((an*cn).sum(1)>.6);cn=np.where(ok2[:,None],an,cn).astype(np.float32)
        n=cn[tl];n=n/np.maximum(1e-9,np.linalg.norm(n,axis=1,keepdims=True));qn=np.round(n*511).astype(np.int64)+512
        k=(lv[tl].astype(np.int64)<<36)|(qn[:,0]<<24)|(qn[:,1]<<12)|qn[:,2];k=k*64+vm
        u,ix,inv=np.unique(k,return_index=True,return_inverse=True)
        P=co[lv[tl][ix]].astype('<f4');N=n[ix].astype('<f4');M=vm[ix].astype('u1');I=inv.reshape(-1).astype('<u4')
        I,N,F=orient(P,N,I)
        d=dict(nv=len(P),ni=len(I),o=off);b=P.tobytes()+N.tobytes()+I.tobytes()+M.tobytes()+F.tobytes();b+=b'\0'*((-len(b))%4);blobs.append(b);off+=len(b)
        meshes.append(d);return len(meshes)-1
    nodes=[];stat=[];skipped=[]
    for o in sorted(bpy.context.scene.objects,key=lambda o:o.name):
        if o.hide_render or o.type not in('MESH','CURVE','FONT','SURFACE','META'):continue
        if o.type=='MESH' and not o.modifiers:
            me=o.data;k=('d',me.name,tuple(s.material.name if s.material else '' for s in o.material_slots))
            if k not in key:key[k]=addmesh(me,[s.material for s in o.material_slots])
            i=key[k]
        else:
            ev=o.evaluated_get(dg);me=ev.to_mesh();i=addmesh(me,[s.material for s in ev.material_slots]) if me else -1;ev.to_mesh_clear()
        if i<0:skipped.append(o.name);continue
        W=o.matrix_world
        if o.get('mv'):
            s=W.to_scale();nodes.append([o.name,i,[round(v,6) for v in s]])
        else:stat.append([o.name,i,[float(W[r][c]) for r in range(3) for c in range(4)]])
    lights=[]
    for o in bpy.context.scene.objects:
        if o.type=='LIGHT':lights.append(dict(name=o.name,type=o.data.type,loc=list(o.location),energy=o.data.energy,color=list(o.data.color)))
    deps={}
    for mod in list(sys.modules.values()):
        f=getattr(mod,'__file__',None)
        if f and (os.path.dirname(os.path.abspath(f)) in (H,SRC)) and f.endswith('.py') and not f.endswith('export.py'):deps[os.path.abspath(f)]=sha(f)
    for f in('model.json','font.ttf'):deps[f'{H}/{f}']=sha(f'{H}/{f}')
    os.makedirs(CACHE,exist_ok=True);json.dump({k:[list(v[0]),v[1],v[2]] for k,v in lib.PAL.items()},open(f'{CACHE}/pal.json','w'));open(f'{CACHE}/{x}.bin','wb').write(b''.join(blobs))
    json.dump(dict(schema=SCHEMA,st=x,deps=deps,mats=mats,meshes=meshes,nodes=nodes,statics=stat,lights=lights),open(f'{CACHE}/{x}.json','w'))
    tv=sum(m['nv'] for m in meshes);ti=sum(m['ni'] for m in meshes)//3
    print(f'[{x}] build {tb:.1f}s, {len(meshes)} unique meshes, {tv} verts, {ti} tris, {len(nodes)} moving nodes, {len(stat)} statics, {len(mats)} materials, raw {off/1e6:.1f} MB, {tally["turned"]} pieces turned right side out, {tally["both"]} sheet triangles'+(f', empty: {len(skipped)}' if skipped else ''),flush=True)
# ------------------------------------------------------------------------------------------------- all
def main():
    a=argparse.ArgumentParser();a.add_argument('--one');a.add_argument('--st');a.add_argument('--force',action='store_true');a.add_argument('--no-build',action='store_true');a.add_argument('--full',action='store_true',help='recompute LODs too');a=a.parse_args()
    if a.one:return one(a.one)
    have=[x for x in STATIONS if os.path.exists(f'{SRC}/st_{x}.py')];want=a.st.split(',') if a.st else have
    fails=[]
    if not a.no_build:
        for x in want:
            if x not in have:print('no station',x);continue
            why='forced' if a.force else stale(x)
            if not why:print(f'[{x}] up to date');continue
            print(f'[{x}] building ({why}) ...',flush=True)
            r=subprocess.run([sys.executable,os.path.abspath(__file__),'--one',x],cwd=H,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            keep=[l for l in r.stdout.splitlines() if l.startswith('[')]
            print('\n'.join(keep))
            if r.returncode or not keep:fails.append(x);print(f'[{x}] FAILED, keeping its previous export:\n'+r.stdout[-1800:])
    r=subprocess.run(['node',H+'/H_pack.mjs',*(['--full'] if a.full or a.force else [])],cwd=H,env={**os.environ,'AM_SRC':SRC})
    if fails:print('stations that failed to build:',fails)
    sys.exit(r.returncode or (1 if fails else 0))
if __name__=='__main__':main()
