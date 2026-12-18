# A_clash.py : mesh interference test of station A.   THREADS=1 ../ve/bin/python A_clash.py "6:0.55,6:1.3,..." [other stations e.g. B,E]
# Builds the station, applies the frame, tests every pair of bodies that move against each other (and against the fixed parts) with BVH trees
import sys,os,re,math,collections;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy,scene,lib,tablet,json,subprocess
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
times=[(int(x.split(':')[0]),float(x.split(':')[1])) for x in (sys.argv[1] if len(sys.argv)>1 else '6:0.55').split(',')]
others=sys.argv[2].split(',') if len(sys.argv)>2 else []
scene.fresh();m=__import__('st_A');m.build(lib.B('A'))
for s in others:__import__('st_'+s).build(lib.B(s))
tb=lib.B('Z');tabs={}
def group(n,o):
    if n.startswith('tt'):return 'tab'
    if not o.get('mv'):return 'static' if n.startswith('A.') else 'static'+n[0]
    if not n.startswith('A.'):return n
    b=n[2:]
    if re.match(r'(rotor|geneva|gen\.|slot\.|num\.|start)',b):return 'rotor'
    for r,f in ((r'(fu|fc)\.(\d+)$',lambda k:'FU%d'%k),(r'(fl|fd)\.(\d+)$',lambda k:'FL%d'%k),(r'(bu)\.(\d+)$',lambda k:'CR%d'%k),(r'(bl)\.(\d+)$',lambda k:'CR%d'%(k+7)),(r'(bo|bs|bk)\.(\d+)$',lambda k:'CR%d'%k),(r'(ru)\.(\d+)$',lambda k:'RD%d'%k),(r'(rl)\.(\d+)$',lambda k:'RD%d'%(k+7)),(r'(rb|rc|re)\.(\d+)$',lambda k:'RD%d'%k)):
        q=re.match(r,b)
        if q:return f(int(q.group(2)))
    return b
# pairs that touch by design (contact, not interference) ; checked to the micron by A_test.mjs
OK=[]
def allowed(a,b):
    for p,q in OK:
        if (re.fullmatch(p,a) and re.fullmatch(q,b)) or (re.fullmatch(p,b) and re.fullmatch(q,a)):return True
    return False
geo={}
def tris(me):
    if me.name not in geo:
        me.calc_loop_triangles();geo[me.name]=([v.co.copy() for v in me.vertices],[tuple(t.vertices) for t in me.loop_triangles])
    return geo[me.name]
def bb(P):return (min(p.x for p in P),min(p.y for p in P),min(p.z for p in P),max(p.x for p in P),max(p.y for p in P),max(p.z for p in P))
def sep(a,b,e=1e-5):return a[0]>b[3]+e or b[0]>a[3]+e or a[1]>b[4]+e or b[1]>a[4]+e or a[2]>b[5]+e or b[2]>a[5]+e
found=collections.OrderedDict()
stat={}
for cyc,t in times:
    sts=['A']+others;fr=scene.getframe(sts,cyc,t);scene.apply(fr)
    T=json.loads(subprocess.check_output(['node',H+'/A_tabs.mjs',str(cyc),str(t)]))
    for o in list(tb.col.objects):bpy.data.objects.remove(o)
    for i,(v,x,y,z,yaw) in enumerate(T):
        if v not in tabs:tabs[v]=tablet.tablet(tb,v)
        o=bpy.data.objects.new('tt%d'%i,tabs[v]);tb.col.objects.link(o);o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,'Z')
    bpy.context.view_layer.update()
    L=[]
    for o in bpy.data.objects:
        if o.type!='MESH' or o.hide_render:continue
        st=not o.get('mv') and not o.name.startswith('tt')
        if st and o.name in stat:L.append(stat[o.name]);continue
        V,F=tris(o.data)
        if not F:continue
        W=o.matrix_world;P=[W@p for p in V];e=(o.name,group(o.name,o),bb(P),P,F,[None])
        if st:stat[o.name]=e
        L.append(e)
    def tree(e):
        if e[5][0] is None:e[5][0]=BVHTree.FromPolygons(e[3],e[4],all_triangles=True)
        return e[5][0]
    L.sort(key=lambda e:e[2][0])
    for i,a in enumerate(L):
        for j in range(i+1,len(L)):
            b=L[j]
            if b[2][0]>a[2][3]+1e-5:break
            if a[1]==b[1] or (a[1].startswith('static') and b[1].startswith('static') and a[1]==b[1]) or not(a[0].startswith('A.') or b[0].startswith('A.')):continue
            if sep(a[2],b[2]) or allowed(a[1],b[1]):continue
            ov=tree(a).overlap(tree(b))
            if not ov:continue
            # penetration estimate: vertices of the crossing triangles inside the other body
            dep=0;pt=None
            for A_,B_,ix in((a,b,0),(b,a,1)):
                for vi in {v for o_ in ov for v in A_[4][o_[ix]]}:
                    p=A_[3][vi];co,n,_,d=tree(B_).find_nearest(p)
                    if co is not None and (p-co).dot(n)<0 and d>dep:
                        # inside test by ray parity
                        c=0;q=p.copy();dr=Vector((.5773,.5774,.5773))
                        while True:
                            h,_,_,dd=tree(B_).ray_cast(q,dr)
                            if h is None or c>60:break
                            c+=1;q=h+dr*1e-6
                        if c%2:dep=d;pt=p
            ta=ov[0];c=sum((a[3][v] for v in a[4][ta[0]]),Vector())/3
            key=(a[1],b[1]) if a[1]<b[1] else (b[1],a[1])
            r=found.setdefault(key,{})
            k=(a[0],b[0]);v=(len(ov),dep,tuple(round(x,4) for x in (pt or c)),(cyc,t))
            if k not in r or r[k][1]<dep or (dep==0 and r[k][0]<len(ov) and r[k][1]==0):r[k]=v
    # springs (cords): wire against every body, leaving out the end turns that hook on
    for n,c in fr['cords'].items():
        if not n.startswith('A.'):continue
        P=[Vector(q) for q in c['p']];k0=max(2,len(P)//9);Q=P[k0:-k0];r=c['r'];bx=bb(Q);bx=(bx[0]-r,bx[1]-r,bx[2]-r,bx[3]+r,bx[4]+r,bx[5]+r)
        for e in L:
            if sep(bx,e[2]) or (n in('A.su%d'%int(n[-1]) if n[-1].isdigit() else '',) and 0):continue
            w=None
            for q in Q:
                h,nn,_,d=tree(e).find_nearest(q,.02)
                if h is None:continue
                d=-d if (q-h).dot(nn)<0 else d
                if w is None or d<w[0]:w=(d,q)
            if w and w[0]<r-1.5e-4:
                key=('cord '+n,e[1]);k=(n,e[0]);v=(0,r-w[0],tuple(round(x,4) for x in w[1]),(cyc,t));R=found.setdefault(key,{})
                if k not in R or R[k][1]<v[1]:R[k]=v
    print('checked',cyc,t,len(L),'objects',flush=True)
for key,r in sorted(found.items(),key=lambda e:-max(v[1] for v in e[1].values())):
    w=max(v[1] for v in r.values())
    print(f'{key[0]:10s} x {key[1]:10s} depth {w*1000:.3f} mm')
    for k,v in sorted(r.items(),key=lambda e:-e[1][1])[:3]:print('      ',k[0],'|',k[1],'tris',v[0],'depth %.3f mm'%(v[1]*1000),'at',v[2],'cyc,t',v[3])
print('pairs',len(found))
