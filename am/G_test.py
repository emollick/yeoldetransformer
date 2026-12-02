# G_test.py : TEST ONLY. Stand-in machine (instanced gears, pulleys, frames) to judge the light of station G,
# plus a render driver with moods, camera presets and crops. Not part of the film.
#   THREADS=1 ../ve/bin/python G_test.py --mood day --shot wide --res 960x402 --spp 12 --out prev/G_wide.png
#   --real A,B,C   use these real stations (st_*.py/js) instead of the stand-in pieces for them
import bpy,sys,os,math,time,random,argparse,json,importlib,resource
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import lib
from lib import *
import scene as SC
XV=lambda v:-.05+.22*v
def standin(skip=()):
    b=lib.B('T');R=random.Random(3)
    gx=lambda:R.random()*6.28
    R90=(pi/2,0,0)
    sh={}
    def once(k,f):
        if k not in sh:sh[k]=f()
        return sh[k]
    pul=lambda:once('pul',lambda:b.pulley(.018,.010,'brass'))
    if 'C' not in skip:
        lev=b.bar([(-.1,0),(.1,0)],.014,.006,'blued');sl=b.box(.02,.016,.026,'brass',.002)
        for x in (-3.07,-.45):b.put(b.box(.06,.14,4.1,'green',.006),(x,0,2.05))
        for z in (.12,4.06):b.put(b.box(2.7,.14,.08,'green',.006),(-1.76,0,z))
        for h in range(12):
            z=.85+.27*h
            b.put(b.box(2.62,.03,.016,'green',.003),(-1.76,.05,z-.03))
            b.put(b.tube([(-3.02,-.03,z+.12),(-.52,-.03,z+.12)],.003,'c%d'%h),(0,0,0))
            b.put(once('drum',lambda:b.gear(.005,40,.02,'brass',.012,5)),(-.52,-.03,z+.04),R90)
            for i in range(8):
                x=-2.85+.27*i;w=R.uniform(-1,1)
                b.put(lev,(x,-.02,z),(pi/2,R.uniform(-.25,.25),0));b.put(pul(),(x+w*.09,-.035,z),R90);b.put(sl,(x+w*.09,-.01,z),(0,0,0))
                for s in(-1,1):b.put(pul(),(x+w*.09+s*.036,-.035,z+.12),R90)
        for i in range(8):b.put(once('rod',lambda:b.cyl(.005,3.4,'steel',12)),(-2.85+.27*i-.1,.02,2.3));
    if 'D' not in skip:
        lev=b.bar([(-.095,0),(.095,0)],.013,.006,'blued')
        for x in (-.28,5.15,2.4):b.put(b.box(.06,.16,4.15,'green',.006),(x,.05,2.07))
        for z in (.2,4.0):b.put(b.box(5.5,.16,.08,'green',.006),(2.43,.05,z))
        for h in range(12):
            z=.85+.27*h
            b.put(b.box(5.6,.012,.02,'steel',.003),(2.4,0,z))
            b.put(b.box(5.5,.03,.014,'green',.003),(2.4,.06,z-.03))
            for v in range(24):
                x=XV(v);w=R.uniform(-1,1)
                b.put(lev,(x,-.02,z),(pi/2,pi/2+R.uniform(-.2,.2),0));b.put(pul(),(x,-.035,z+w*.085),R90)
                for s in(-1,1):b.put(pul(),(x-.09,-.035,z+w*.085+s*.036),R90)
        pipe=b.lathe([(0,0),(.012,0),(.03,.1),(.032,.12),(.03,.13),(.03,.5),(.033,.5),(.033,.53),(.02,.55),(0,.56)],'ivory',20)
        lab=b.box(.17,.006,.06,'enamel',.002)
        for v in range(24):
            z=3.95+R.uniform(-.25,.3)
            b.put(once('lr',lambda:b.cyl(.006,1.0,'brass',12)),(XV(v),-.02,z-.3));b.put(pipe,(XV(v),-.02,z-.06));b.put(lab,(XV(v),-.05,z-.1))
            b.put(b.tube([(XV(v)-.05,-.035,.7),(XV(v)-.05,-.035,3.95)],.003,'c%d'%v))
        b.put(b.box(5.6,.03,.04,'brass',.004),(2.45,-.02,4.55))
        ck=b.cam(lambda a:.06+.015*math.sin(3*a)+.01*math.sin(5*a+1),.02,'bronze')
        for v in range(24):b.put(ck,(XV(v),.22,.42),(gx(),pi/2,0))
        b.put(b.cyl(.012,5.6,'steel',16),(2.45,.22,.42),ZtoX)
    if 'A' not in skip:
        b.put(b.lathe([(0,0),(.95,0),(.97,.02),(.97,.06),(.9,.08),(.5,.1),(.35,.2),(.3,.5),(.4,.56),(.6,.6),(.6,.62),(0,.62)],'green',64),(-5.3,.15,0))
        b.put(b.lathe([(0,1.0),(.9,1.0),(.92,1.02),(.92,1.05),(.9,1.07),(.3,1.07),(.2,1.1),(.12,1.4),(.06,1.9),(.06,2.2),(.09,2.25),(0,2.3)],'brass',64),(-5.3,.15,0))
        tb=b.box(.21,.012,.2,'brass',.0015)
        for j in range(16):
            a=-pi/8+j*pi/8
            if j<11:b.put(tb,(-5.3+.785*math.cos(a),.15+.785*math.sin(a),1.25),(0,0,a))
            b.put(b.box(.01,.03,.22,'bronze'),(-5.3+.9*math.cos(a),.15+.9*math.sin(a),1.17),(0,0,a))
        b.put(b.gear(.02,60,.03,'brass',.05,6),(-5.3,.15,.8))
        for k in range(14):
            z=1.72 if k<7 else .88
            b.put(once('ar',lambda:b.cyl(.005,.5,'blued',10)),(-4.45,-.62+.05*(k%7),z),ZtoX)
        b.put(b.box(.08,.08,2.3,'green',.01),(-4.3,-.6,1.15));b.put(b.box(.5,.4,.05,'green',.01),(-4.45,-.45,2.0))
    if 'B' not in skip:
        for x in(-4.2,-3.15):
            for y in(-.75,.55):b.put(b.box(.07,.07,2.6,'green',.008),(x,y,1.3))
        for z in (.3,1.4,2.55):
            b.put(b.box(1.1,.05,.06,'green',.006),(-3.67,-.75,z));b.put(b.box(1.1,.05,.06,'green',.006),(-3.67,.55,z))
        for i in range(4):
            b.put(b.ring(.13,.01,.012,'brass',64),(-3.95+.18*i,-.2,1.75),ZtoX);b.put(once('gw',lambda:b.gear(.004,48,.012,'gilt',.008,6)),(-3.9+.18*i,-.33,1.75),R90)
            b.put(b.gear(.006,40,.02,'brass',.01,6),(-3.9+.2*i,-.5,1.0),R90);b.put(b.gear(.006,20,.02,'steel',.01),(-3.9+.2*i,-.5,.8),R90)
        b.put(b.cyl(.012,1.0,'steel'),(-3.7,-.2,1.75),ZtoX)
        for i in range(8):b.put(b.cyl(.006,3.0,'s%d'%i,10),(-2.6,-.12,.22+.04*i),ZtoX)
    if 'E' not in skip:
        mg=b.box(.2,.2,.02,'walnut',.003);tb=b.box(.21,.012,.2,'brass',.0015)
        for v in range(24):
            for k in range(12):b.put(tb,(XV(v),.15+.014*k,4.82))
            b.put(b.box(.014,.2,.3,'walnut'),(XV(v)-.108,.22,4.83));b.put(b.box(.18,.004,.05,'enamel'),(XV(v),.135,5.02))
        b.put(b.box(5.5,.3,.03,'green',.006),(2.45,.25,5.0));b.put(b.box(5.5,.04,.12,'green',.006),(2.45,.3,4.7))
        b.put(b.tube([(-4.3,.15,4.62),(5.35,.15,4.62)],.006,'steel'));b.put(b.gear(.02,20,.02,'brass',.02,5),(-4.315,.15,4.42),R90);b.put(b.gear(.02,20,.02,'brass',.02,5),(5.35,.15,4.42),R90)
        b.put(b.tube([(-4.515,.15,1.75),(-4.515,.15,4.4)],.006,'steel'))
        b.put(b.box(.08,.1,4.6,'green',.008),(-4.3,.3,2.3))
        for j in range(30):b.put(tb,(-4.2+.3*j+R.random()*.1,.15,4.52)) if j%4==0 else None
        b.put(b.box(5.4,.3,.05,'walnut',.008),(2.45,-.78,.52),(.25,0,0))
        ky=b.lathe([(0,0),(.03,0),(.034,.004),(.034,.012),(.03,.016),(0,.014)],'enamel',24)
        for v in range(24):b.put(ky,(XV(v),-.8,.56),(.25,0,0))
        for x in (0,2.4,4.9):b.put(b.box(.06,.2,.5,'green',.008),(x,-.75,.25))
    if 'F' not in skip:
        for z in(.25,.55):b.put(b.cyl(.02,12,'steel'),(.4,.7,z),ZtoX)
        for i in range(14):
            x=-5.5+.85*i;T=R.choice([24,36,48,60]);b.put(once('g%d'%T,lambda:b.gear(.008,T,.03,'brass',.02,6)),(x,.7,R.choice([.25,.55])),ZtoX)
        for x in (5.9,6.6):
            for y in (.3,1.0):b.put(b.box(.07,.07,5.0,'green',.008),(x,y,2.5))
        for z in (.1,1.7,3.3,4.95):
            b.put(b.box(.75,.06,.06,'green',.006),(6.25,.3,z));b.put(b.box(.75,.06,.06,'green',.006),(6.25,1.0,z))
        b.put(b.lathe([(0,0),(.2,0),(.22,.02),(.22,.8),(.2,.83),(.06,.9),(.03,.95),(0,.95)],'dark',40),(6.25,.65,2.6));b.put(b.cyl(.15,.5,'brass',40),(6.25,.65,4.7),ZtoX);b.put(b.tube([(6.25,.65,3.5),(6.25,.65,4.6)],.01,'steel'))
        b.put(b.gear(.012,80,.04,'brass',.03,6),(5.6,.7,1.2),ZtoX)
        b.put(b.ring(.5,.42,.08,'green',64),(5.35,.9,1.2),ZtoX)
        for k in range(6):b.put(b.cyl(.014,.9,'green'),(5.35,.9,1.2),(k*pi/6,0,0))
SHOTS=dict(
 wide=((-.35,-15.1,2.55),(.12,0,2.72),34,None),
 wide2=((-5.5,-12.5,1.75),(.4,.2,2.35),30,None),
 wide3=((6.8,-10.5,3.6),(-1.2,.2,2.1),28,None),
 left=((-2.0,-5.2,2.0),(-4.6,.1,1.45),40,None),
 right=((2.5,-6.5,2.3),(5.6,.3,2.6),35,None),
 tea=((-2.62,-2.55,1.12),(-2.16,-1.62,.80),58,2.8),
 tea2=((-2.05,-2.25,.98),(-2.22,-1.62,.80),70,2.8),
 cup=((-2.34,-2.02,.93),(-2.225,-1.63,.775),80,4),
 dial=((-2.45,-2.15,1.02),(-2.22,-1.65,.905),85,2.8),
 link=((-1.15,-3.4,1.0),(-1.1,-1.2,.35),40,5.6),
 bc1=((-1.55,-2.2,1.0),(-1.83,-1.64,.80),80,4),
 gears=((-.2,-1.6,2.2),(.6,0,2.05),60,2.8),
 wall=((-1.8,-3.2,1.6),(-1.6,0,1.9),40,4),
 back=((1.5,3.4,2.2),(-2.5,-6,1.8),26,None),
 rev=((7.5,-2.5,1.8),(-8.6,-3.5,2.6),26,None),
 room=((9.2,-15.5,3.2),(-4.0,0,2.2),20,None),
 floor=((-.4,-4.2,.35),(-1.0,-.4,.4),30,4),
 high=((-1.5,-9.5,6.4),(.3,0,1.6),26,None),
 amac=((-4.55,-1.75,1.95),(-4.72,-.15,1.40),60,4),
 cmac=((-1.6,-1.15,2.35),(-.9,-.05,2.05),70,4),
 rods=((1.0,-2.5,4.75),(1.9,0,4.25),50,4),
 fly=((4.5,-2.4,1.6),(5.9,.5,1.1),45,4),
 emag=((.2,-2.4,5.3),(1.2,.2,4.85),45,4),
 bdisc=((-3.95,-2.3,1.0),(-3.6,-.2,.75),60,4),
 keys=((.6,-2.3,1.2),(1.3,-.7,.5),50,4),
)
if __name__=='__main__':
    a=argparse.ArgumentParser();A=a.add_argument
    A('--mood',default='day');A('--shot',default='wide');A('--res',default='960x402');A('--spp',type=int,default=12);A('--out',default='prev/G_t.png');A('--crop',default='');A('--real',default='');A('--cyc',type=int,default=6);A('--t',type=float,default=8.3)
    A('--cam');A('--at');A('--lens',type=float);A('--fstop',type=float);A('--nostand',action='store_true');A('--nog',action='store_true');A('--scene_only',action='store_true');A('--T',type=float);A('--save');A('--exp',type=float);A('--frames',type=int,default=1);A('--set',default='');A('--keep',default='')
    a=a.parse_args();SC.fresh();t0=time.time()
    real=[x for x in a.real.split(',') if x];st=real+([] if a.nog else ['G'])
    SC.build(st)
    if not a.nostand:standin(real)
    print('build',round(time.time()-t0,1),flush=True)
    if st:
        fr=SC.getframe(st,a.cyc,a.t)
        if a.T is not None:
            import subprocess
            code=f"""import {{load,frame,model,VOC}} from '{H}/frame.mjs';import {{Machine}} from '{H}/core.js';const M=new Machine(model(),VOC);const q='IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x));const mods=await load({json.dumps(st)});const Ps=M.session(q,{{Tfn:i=>{a.T}}});const S=M.state(Ps[{a.cyc}],{a.t});S.M=M;process.stdout.write(JSON.stringify(frame(M,mods,S)));"""
            fr=json.loads(subprocess.check_output(['node','--input-type=module','-e',code],cwd=H))
        SC.apply(fr)
    cam,at,lens,fs=SHOTS[a.shot];f=lambda s:tuple(map(float,s.split(',')))
    if a.cam:cam=f(a.cam)
    if a.at:at=f(a.at)
    if a.lens:lens=a.lens
    if a.fstop:fs=a.fstop
    SC.setup(a.res,a.spp)
    import look
    importlib.reload(look)
    look.look(bpy.context.scene,a.mood);look.camera(bpy.context.scene,cam,at,lens,fs)
    s=bpy.context.scene;s.cycles.samples=a.spp
    if a.exp is not None:s.view_settings.exposure=a.exp
    if a.keep:
        K=a.keep.split(',')
        for o in bpy.data.objects:
            t=o.get('G')
            if t and o.type=='LIGHT' and t not in K:o.hide_render=True
        if 'amb' not in K:look.world(s,dict(left=(0,0,0),right=(0,0,0),up=(0,0,0),down=(0,0,0),back=(0,0,0),k=0))
    if a.set:exec(a.set)
    if a.crop:
        x0,y0,x1,y1=f(a.crop);r=s.render;r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=x0,1-y1,x1,1-y0
    if a.save:bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
    for k in range(a.frames):
        s.render.filepath=os.path.abspath(a.out);t0=time.time();u0=resource.getrusage(resource.RUSAGE_SELF).ru_utime
        bpy.ops.render.render(write_still=True);u1=resource.getrusage(resource.RUSAGE_SELF).ru_utime
        print('RENDER wall',round(time.time()-t0,1),'cpu',round(u1-u0,1),'objs',len(bpy.data.objects),flush=True)
    if os.environ.get('LOOKS'):
        ri=bpy.data.images['Render Result']
        for lk in os.environ['LOOKS'].split(';'):
            nm,ex=lk.split('@');s.view_settings.look=nm if nm.startswith('AgX') else 'AgX - '+nm;s.view_settings.exposure=float(ex);ri.save_render(os.path.abspath(a.out).replace('.png','_%s_%s.png'%(nm.replace(' ',''),ex)),scene=s)
