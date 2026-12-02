# A long list of numbers; the sheds; ours; every number becomes a thing. (N2a N2b)
from kit import *
import mknums as NB
CUE=dict(pre=.9,lines=[('N2a',0),('N2b',.7)],post=5.2)
COLS,CWX,CWY=36,48.6,40.5
def setup(x):
    st=x.st;x.W=NB.where();x.rng=np.random.default_rng(4)
    n=732;x.page=np.array([((i%COLS+.5)*CWX+960-COLS*CWX/2,(i//COLS+.5)*CWY+104) for i in range(n)])
    x.N=Cam((NB.CX,-20,NB.CZ-.02),(NB.CX,0,NB.CZ-.02),size=1.98);x.K=Cam((NB.CX,-20,NB.CZ),(NB.CX,0,NB.CZ),size=float(NB.KL['bw'])*9/32)
    x.E=Cam((.15,-20,2.55),(.15,0,2.55),size=3.75)
    x.txt=[('%.2f'%v).replace('-','−').replace('0.','.') if abs(v)<1 else ('%.1f'%v).replace('-','−') for v in NB.NUM]
    x.unit=[NB.unitof(i) for i in range(n)]
    x.delay=x.rng.random(n)*.9+np.array([.0,.35,.6,.55,.8])[np.array([{'tab':0,'l1':1,'dr':2,'l2':3,'rd':4}[u[0]] for u in x.unit])]
    # order in which the rest of the kit arrives: nearest groups first
    P=NB.KL['P'];c=P[:,[3,11]]-np.array([NB.CX,NB.CZ]);x.dist=np.hypot(c[:,0]/16*9,c[:,1]);x.isnum=np.zeros(len(P),bool);x.isnum[NB.NUMI]=True
    x.grp=NB.KL['grp'];x.has=NB.KL['has']
def frame(x,t):
    st=x.st;a=x.at;tl=a('N2a','long');tr=a('N2a','rules');tb=a('N2a','big');ts=a('N2a','sheds');to=a('N2b','Ours');te=a('N2b','Each');td=a('N2b','drop');tf=a('N2b','foot')
    tz=x.end('N2b')+.5          # the rest of the kit arrives
    fall0=td-.15
    # ---------------------------------------------------------------- what the renderer draws
    if t<tl+1.0:            # the whole machine, fading to bare paper
        st.state(24*8+.5+2.2,st='ABCDEF');st.A['layer']=0;st.C['layer']=0
        img=st.render(mixcam(x.E,x.E,0),ss=3 if not x.small else 2,lineW=.62,wash=1.22,inkA=.85,aoR=.06,shadow=3072,sc=(.15,0,2.55),sr=7.5)
        img=blendimg(img,st.paperimg,ease(seg(t,tl-.5,tl+.8)))
    elif t<fall0+.1:
        img=st.paperimg.copy()
    else:
        st.state(24*8+.5,st='ABCDEF');st.A['layer']=0;st.on=x.has.copy();st.A['M']=NB.KL['P'].copy();st.conly('^$');A=st.A
        kz=ease3(seg(t,tz,tz+2.6));cam=mixcam(x.N,x.K,kz)
        # parts that carry numbers draw themselves as their numbers land
        land=fall0+x.delay+.95
        tl_={}
        for i,(k,j) in enumerate(x.unit):
            key=(k,j);tl_.setdefault(key,[]).append(land[i])
        def rv(ix,tt):
            A['rev'][ix]=0;A['revw'][ix]=0
            k=np.clip((t-tt)/.35,0,1);A['rev'][ix]=np.where(k>=1,2,k*1.1);k2=np.clip((t-tt-.12)/.4,0,1);A['revw'][ix]=np.where(k2>=1,2,k2*1.1)
        first=lambda k,n:np.array([min(tl_[(k,j)]) for j in range(n)])
        rv(NB.IX['tab'],first('tab',24)+.25);L1=first('l1',96)
        for k in('l1','r1','p1'):rv(NB.IX[k],L1)
        D=first('dr',12)
        for k in('dr','dg','fn','pn'):rv(NB.IX[k],D)
        L2=first('l2',288)
        for k in('l2','c2','p2'):rv(NB.IX[k],L2)
        rv(NB.IX['rd'],first('rd',24))
        b=np.array([st.G.box[m] for m in st.G.mesh]);
        lo,hi=wboxes(A['M']);A['rlo']=lo[:,0];A['rhi']=hi[:,0]+1e-6
        # the others slide in
        o_=~x.isnum&x.has;ta=tz-.2+.50*x.dist[o_]*.62;k=np.clip((t-ta)/.8,0,1);k=1-(1-k)**3;P=NB.KL['P'][o_];v=P[:,[3,11]]-np.array([NB.CX,NB.CZ]);v/=np.linalg.norm(v,axis=1)[:,None]+1e-9
        A['M'][o_,3]=P[:,3]+v[:,0]*(1-k)*1.2;A['M'][o_,11]=P[:,11]+v[:,1]*(1-k)*1.2;A['rev'][o_]=np.where(k<=0,0,2);A['revw'][o_]=np.where(k<=0,0,2);A['ink'][o_]=k;A['wash'][o_]=k
        if t<tz-.2:st.on&=x.isnum
        img=st.render(cam,ss=3 if not x.small else 2,lineW=lerp(.95,.72,kz),inkA=.9,wash=1.2,aoR=.03,shadow=3072,sc=(NB.CX,0,NB.CZ),sr=lerp(3.8,9.,kz));st.cam=cam
    o=x.ink(img)
    # ---------------------------------------------------------------- the page of figures
    zoom=ease3(seg(t,tb-.35,tb+1.2))*(1-ease3(seg(t,to-.75,to+.45)));S=1-.93*zoom;ox,oy=lerp(960,300,zoom),lerp(514,742,zoom)
    import skia
    if t<fall0+3.2:
        pos=x.page.copy()
        if zoom>0:pos=(pos-np.array([960,514]))*S+np.array([ox,oy])
        sz=19.5*S
        if sz>4.2:
            if t>fall0 and t>=tl:
                st.cam=x.N;st.cam.w,st.cam.h=st.w,st.h;W=x.N.proj(x.W)[:,:2]/st.k
            f=font('t',sz)
            for i in range(732):
                ap=tl-.1+1.9*(i//COLS)/21+.35*(i%COLS)/COLS;al=seg(t,ap,ap+.12)
                if al<=0:continue
                px,py=pos[i];s_=1
                if t>fall0+x.delay[i]-.0:
                    k=seg(t,fall0+x.delay[i],fall0+x.delay[i]+.95)
                    if k>=1:continue
                    q=k*k;qx=px+(W[i,0]-px)*ease(k);qy=py-26*math.sin(min(1,k*2.2)*math.pi)*(1-k)+(W[i,1]-py)*q;px,py=qx,qy;s_=lerp(1,.5,k);al*=1-seg(k,.86,1)
                c=INK if t<fall0 else VERM
                kk=seg(t,fall0+x.delay[i]-.25,fall0+x.delay[i]+.05);cc=tuple(int(lerp(u,v,kk)) for u,v in zip(INK,VERM))
                ff=f if s_>.995 else font('t',sz*s_);wd=ff.measureText(x.txt[i]);o.c.drawString(x.txt[i],px-wd/2,py+sz*.33,ff,o.fill(cc,al))
        else:
            o.rect(ox-COLS*CWX/2*S,oy-21*CWY/2*S,COLS*CWX*S,21*CWY*S,(90,82,74),.75)
    # rules
    kr=fade(t,tr-.2,tb+.1,.5,.4);o.text(960,1016,'multiply,   add,   and then do it again',40,'hi',BLUE,kr,'c',k=seg(t,tr-.1,tr+1.2))
    # sheds
    ks=fade(t,tb+.3,to-.1,.2,.45)
    if ks>0:
        NB.shed(o,560,810,1500,214,seg(t,tb+.5,ts+.9),ks)
        o.rect(ox-COLS*CWX/2*S-7,oy-21*CWY/2*S-7,COLS*CWX*S+14,21*CWY*S+14,INK,ks*seg(t,tb+1.1,tb+1.4),stroke=1.6)
        o.text(ox,oy+72,'ours',38,'hi',INK,ks,'c',k=seg(t,tb+1.3,tb+1.9))
        o.text(1250,470,'a trillion or so',58,'h',INK,ks,'c',k=seg(t,a('N2a','trillion')-.1,a('N2a','trillion')+.9))
        o.text(1250,524,'in sheds',40,'hi',BLUE,ks,'c',k=seg(t,ts,ts+.7))
    # ours
    k7=fade(t,to+.3,fall0+.5,.4,.4)
    if k7>0:o.text(960,1034,'732',76,'h',VERM,k7,'c',k=seg(t,a('N2b','seven')-.1,a('N2b','seven')+.9),halo=6);o.line([(884,1046),(1036,1046)],VERM,3,k7,seg(t,a('N2b','seven')+.7,a('N2b','seven')+1.1))
    # captions of the kit of numbers
    kc=fade(t,fall0+1.6,tz+.8,.4,.6)
    if kc>0:
        st.cam=x.N;st.cam.w,st.cam.h=st.w,st.h
        for p,s,d in(('tab','312 notches',0),('w1','96 pulleys',.35),('stop','12 stops',.6),('rod','24 rods',.8),('w2','288 pulleys',.55)):
            x0,z1,w,h=NB.PL[p];q=x.N.proj((x0+w/2,0,z1-h-.105))[0]/st.k;o.text(q[0],q[1]+10,s,32,'hi',VERM,kc,'c',k=seg(t,fall0+1.5+d,fall0+2.1+d),halo=5)
    return x.img(o)
