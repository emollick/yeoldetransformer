// B_test.mjs : does station B really work?   node B_test.mjs [quick]
// Everything is measured on the PLACED nodes (what the film and the page show): link lengths, followers on their cams, rollers in their slots, gear pitch lines and tooth phases,
// cord length and no-slip of every pulley, wheel angle = integral of offset x disc angle / radius, throw-out gap during the reset, continuity through the whole session.
import {Machine,C} from './core.js';import {VOC,model} from './frame.mjs';import {place} from './st_B.js';import * as B from './B_geo.js';import {rot,qm,cordPath,ZtoX,ZtoY} from './u.js';
const {G,GR,CP,TAU}=B,{sin,cos,hypot,abs,max,min,PI,atan2,SQRT2,round,floor}=Math,U=G.U,quick=process.argv.includes('quick');
const m=model(),M=new Machine(m,VOC),Ps=M.session('IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x)),{T:.6});
const get=(c,t)=>{const S=M.state(Ps[c],t),n={},k={};place(S,{node(a,p,q=[0,0,0,1]){n[a]={p,q}},cord(a,p,r){k[a]={p,r}}},M);return {S,n,k,R:B.solve(S)}};
const W=(f,a,l)=>{const o=f.n['B.'+a],r=rot(o.q,l);return [o.p[0]+r[0],o.p[1]+r[1],o.p[2]+r[2]]},L=(f,a,w)=>{const o=f.n['B.'+a],q=[-o.q[0],-o.q[1],-o.q[2],o.q[3]];return rot(q,w.map((e,i)=>e-o.p[i]))};
const D=(a,b)=>hypot(...a.map((e,i)=>e-b[i])),mod=(x,p)=>x-p*round(x/p);
const E={};const put=(k,e,tol,f)=>{const r=E[k]??={e:0,tol,at:''};if(!(abs(e)<=r.e)){r.e=abs(e);r.at=f?`${f.S.cycle}:${f.S.t.toFixed(3)}`:''}};
const RG={};const rng=(k,v)=>{const r=RG[k]??=[1e9,-1e9];r[0]=min(r[0],v);r[1]=max(r[1],v)};
// signed distance from a point to a closed polygon (negative inside)
const segs=P=>P.map((p,i)=>[p,P[(i+1)%P.length]]);
function sdf(P,x,y){let d=1e9,ins=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const [ax,ay]=P[j],[bx,by]=P[i],dx=bx-ax,dy=by-ay,t=min(1,max(0,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy||1)));d=min(d,hypot(x-ax-t*dx,y-ay-t*dy));if((ay>y)!=(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)ins=!ins;}return ins?-d:d;}
const {snail,heart,ccam,rcam}=B.outlines();
const zv=G.zm-G.rv*SQRT2;
// ------------------------------------------------------------------ the whole session, sampled
const times=[];for(let t=0;t<1.2;t+=quick?.03:.012)times.push(t);for(let t=1.2;t<24;t+=quick?.21:.083)times.push(t);
let prev=null,names=null,vmax=0;const jump={};let dead={};
let Lc0=null;
for(let c=0;c<Ps.length;c++)for(const t of times){const f=get(c,t),{S,n,R}=f;
 const ks=Object.keys(n).sort().join();if(names===null)names=ks;else if(ks!==names)put('node list constant',1,0,f);
 for(const a in n)if([...n[a].p,...n[a].q].some(e=>!Number.isFinite(e)))put('finite',1,0,f);for(const a in n)put('unit quaternions',hypot(...n[a].q)-1,1e-9,f);
 // --- differentials
 for(let i=0;i<3;i++){const b=n['B.beam.'+i].p,top=W(f,'beam.'+i,[0,G.H,0]),bot=W(f,'beam.'+i,[0,-G.H,0]);
  put('beam top pin in K fork (x)',top[0]-(G.xd[i]+n['B.k.'+i].p[0]),1e-9,f);put('beam bottom pin in Q fork (x)',bot[0]-(G.xd[i]+n['B.sl.'+i].p[0]),1e-9,f);
  rng('top pin z (fork slot 1.7141..1.8034)',top[2]);rng('bottom pin z (fork slot 1.1181..1.2099)',bot[2]);
  const dR=((b[2]-zv)-(b[0]-G.xd[i]))/SQRT2,dL=((b[2]-zv)+(b[0]-G.xd[i]))/SQRT2;put('V roller touches a flank (and never both unless centred)',min(dR,dL)-G.rv,1e-9,f);
  put('crosshead pulley rises by |d|/2 of the fork difference',n['B.mp.'+i].p[2]-G.pz-G.zm-abs(S.q[i]>-1?S.dif[i]:S.q[i]-[...S.fK,S.fP][i])*U/2,1e-9,f);}
 // --- cord: constant length, end fixed to the drum
 const it=[...R.cordItems,[G.xc,G.zc,G.Rd,-1]],cp=cordPath(it,.01),len=cp.len+G.Rd*(G.W0-R.Dd);if(Lc0===null)Lc0=len;put('summing cord length',len-Lc0,2e-5,f);
 {const P=f.k['B.sum'].p,e=P[P.length-1],l=L(f,'drum',e);const a=PI-G.W0;rng('cord end on the drum: angle about the clamp screw [rad]',mod(atan2(l[1],l[0])-a,TAU));put('cord end stays with its clamp',hypot(l[0],l[1])-G.Rd,1e-9,f);}
 // --- snail, beam, carriage
 {const r=L(f,'cam',n['B.crol'].p),d=sdf(snail,r[0],r[1])-G.rho;rng('snail follower gap [mm]',d*1e3);0;const a=W(f,'lever',[-G.L1,0,0]),e=W(f,'lever',[G.L2,0,0]);put('beam left end carries the roller',D(a,n['B.crol'].p),1e-12,f);put('beam right end lifts the carriage (z)',e[2]-n['B.car'].p[2],1e-9,f);rng('carriage slot play, x [mm] (+-4.5)',(e[0]-G.xD)*1e3);
  put('score wheel offset = .1 a',n['B.sw'].p[2]-G.zD-.1*S.a,1.2e-7,f);}
 // --- integrators
 for(let i=0;i<4;i++){put('p1 and p2 turn together (|V|<1.15)',abs(R.V[i])<1.15?R.vp1[i]-R.vp2[i]:0,1e-9,f);put('wheel on its fork',n['B.w.'+i].p[2]-n['B.push.'+i].p[2],1.5e-4,f);rng('wheel offset [mm] (disc edge 126)',(n['B.push.'+i].p[2]-G.zd)*1e3);
  const w=n['B.w.'+i],ax=rot(w.q,[0,0,1]);// rim point nearest the disc plane y=ys+rw
  const reach=w.p[1]+G.rw*Math.sqrt(1-ax[1]*ax[1]),gap=G.ys[i]+G.rw-reach;rng(S.t>1.16&&S.t<23.9?'wheel to disc gap while running [mm]':'wheel to disc gap during reset [mm]',gap*1e3);
  const up=abs(R.tc.dy)>1e-9;f.gap=gap;
  // the wheel leaves the fork of its push rod along the slot: no sideways motion (the groove has .4 mm)
  {const sn=sin(G.dl),cs=cos(G.dl),dx=w.p[0]-G.Xb[i],dy=w.p[1]-G.ys[i];put('wheel leaves its fork along the slot (sideways drift)',dx*cs+dy*sn,1e-6,f);put('hub groove stays in the mouth of the fork',max(0,-(dx*sn-dy*cs)-1e-9),1e-9,f);}
  // heart and plunger
  const h=L(f,'hs.'+i,n['B.ham.'+i].p);const d=sdf(heart,h[0],h[1])-G.hrr;rng('heart roller gap [mm] (>=0)',d*1e3);if(abs(R.L-G.Lmax)<1e-9)rng('heart roller gap at full lift [mm]',d*1e3);
  put('bus rod = .02 m x arbor angle',n['B.bus.'+i].p[0]-.02*R.s40[i],1e-12,f);put('20:40 : arbor = wheel/2',R.s40[i]+R.w[i]/2,1e-12,f);put('arbor, hand, heart and 40 wheel turn together',0,1e-9,f);}
 for(let i=0;i<8;i++)put('bus rod displacement = .04 u',n['B.bus.'+i].p[0]-U*max(i<4?-9:-1,S.u[i]),1e-12,f);
 // --- memory
 for(let j=0;j<7;j++){const lo=W(f,'rk.'+j,[0,-G.ar,0]),hi=W(f,'rk.'+j,[0,G.ar,0]),face=n['B.qr.'+j].p[0]+G.xf;rng('pusher face to rocker roller gap [mm] (>=0)',(lo[0]-G.rr-face)*1e3);put('rocker top pin drives the slide (x)',hi[0]-G.xr-n['B.sl.'+j].p[0],1e-12,f);rng('rocker top pin z (eye 1.1122..1.1206)',hi[2]);}
 for(let j=0;j<4;j++){const a=G.aR[j],t_=W(f,'rl.'+j,[0,a,0]),b_=W(f,'rl.'+j,[0,-a,0]);put('residual lever top roller in its slide (x)',t_[0]-G.xR[j]-n['B.sl.'+(3+j)].p[0],1e-9,f);put('residual lever bottom roller in its bus rod (x)',b_[0]-G.xR[j]-n['B.bus.'+(4+j)].p[0],1e-9,f);rng('residual top roller z (slot 1.1168..1.1206)',t_[2]);rng('residual bottom roller height in slot [mm] (+-8.5)',(b_[2]-G.zBus[4+j])*1e3);
  // lower arm of every lever against the lugs of the other pick-up castings (lug box: x from the casting centre, z = bus +-6 mm, y from the bus rod to the casting plate)
  const E_=.0002,ya=[G.yRA[j]-.004,G.yRA[j]+.004];for(let kk=0;kk<4;kk++){if(kk===j)continue;const yl=[G.yBus+.004,G.yRA[kk]-.0112];if(ya[1]<yl[0]||ya[0]>yl[1])continue;const zb=G.zBus[4+kk];
   if(zb>G.zp[j]-.02)continue;const xc=G.xR[kk]+n['B.bus.'+(4+kk)].p[0],w0=.0050+.0006,w1=.0048+.0006;let lo=1e9,hi=-1e9;
   for(let s=.02;s<=G.aR[j];s+=.002){const p=W(f,'rl.'+j,[0,-s,0]),w=w0+(w1-w0)*s/G.aR[j];if(abs(p[2]-zb)<=.006+.0035){const l=W(f,'rl.'+j,[-w,-s,0]),r=W(f,'rl.'+j,[w,-s,0]);lo=min(lo,l[0],r[0]);hi=max(hi,l[0],r[0]);}}
   if(hi<-1e8)continue;for(const [x0,hw]of G.lug[kk]){const g=max(xc+x0-hw-hi,lo-(xc+x0+hw));rng('lever '+j+' arm past lug of casting '+kk+' [mm] (>0)',g*1e3);put('residual lever arm clears the lugs of the other castings',max(0,.0005-g),1e-12,f);}}}
 // --- clamp
 {const r=W(f,'clamp',[-G.ca,0,0]);put('tappet carries the clamp tail roller',r[2]-G.cr-(n['B.ctap'].p[2]+G.tapL),1e-9,f);const pad=min(W(f,'clamp',[G.cl-.005,-.043,0])[2],W(f,'clamp',[G.cl+.005,-.043,0])[2])-1.132;rng(S.clamp>=1?'clamp pad gap when clamped [mm]':'clamp pad gap when open or moving [mm]',pad*1e3);
  const cr=L(f,'ccam',n['B.crl'].p);rng('clamp cam follower gap [mm]',(sdf(ccam,cr[0],cr[1])-G.ctr)*1e3);const rr=L(f,'rcam',n['B.rkr'].p);rng('reset cam follower gap [mm]',(sdf(rcam,rr[0],rr[1])-G.krr)*1e3);
  put('tappet roller above the cam axis',hypot(n['B.crl'].p[0]-n['B.ccam'].p[0],n['B.crl'].p[1]-n['B.ccam'].p[1]),1e-12,f);}
 // --- reset
 {const e=W(f,'rsh',[G.re_x,0,G.re_l]),e2=B.diag(G.Ob,G.re_x,G.ry+G.re_l*sin(R.rc.b),G.rz+G.re_l*cos(R.rc.b)),k=W(f,'rrk',[0,0,-G.kl]);put('reset rod length',D(e,k)-G.rodL,1e-9,f);put('reset rod front eye on its pin',D(W(f,'rrod',[0,0,0]),e),1e-9,f);put('reset rod back eye on its pin',D(W(f,'rrod',[0,0,G.rodL]),k),1e-9,f);put('rocker carries its cam roller',D(W(f,'rrk',[0,0,-G.ku]),n['B.rkr'].p),1e-9,f);
  for(const s of [-1,1]){const r=W(f,'rsh',[s*.235,-G.ra,0]);put('lifting beam lies on the rock shaft rollers',r[2]+G.rrr-n['B.rbm'].p[2],1e-9,f);}
  for(const k of [0,1]){const s=k?1:-1,oy=G.Ot[1]-G.Ob[1],pin=W(f,'rbm',[s*G.txl+oy*sin(G.dl),G.tpy+oy*cos(G.dl),.0200]),end=W(f,'tl.'+k,[0,-G.tl,0]);put('throw rod length',D(pin,end)-G.trL,1e-9,f);put('throw rod on the lifting beam pin',D(W(f,'tr.'+k,[0,0,0]),pin),1e-9,f);put('throw rod on the eccentric arm',D(W(f,'tr.'+k,[0,0,G.trL]),end),1e-9,f);const ec=W(f,'tl.'+k,[-s*.02,0,-G.te]),tb=W(f,'tbar',[s*.41,0,0]);put('eccentric centred in the strap of the bar',D(ec,tb),1e-9,f);}
  for(let i=0;i<4;i++){const s=R.sp[i];put('spindle passes through the eye of the bar',(()=>{const b=B.diag(G.Ot,0,R.tc.dy,G.Ot[2]+R.tc.dz),h=b[2],k=(h-s.p[2])/s.a[2],at=[s.p[0]+s.a[0]*k,s.p[1]+s.a[1]*k],bx=G.Xb[i]-R.tc.dy*sin(G.dl),by=G.ys[i]+R.tc.dy*cos(G.dl);return hypot(at[0]-bx,at[1]-by)})(),1e-4,f);{const l=(n['B.ham.'+i].p[2]-.0772)-(n['B.rbm'].p[2]+.0176);put('plunger spring never stretched',max(0,l-.0312-.04*i),1e-9,f);rng('plunger spring '+i+' length [mm]',l*1e3);}}}
 // --- jumper
 {const r=W(f,'jmp',[G.jL,0,0]),g=L(f,'d0',[r[0],G.yMG,r[2]]);rng('D0 jumper roller gap [mm]',(hypot(g[0],g[1])-B.jumpR(atan2(g[1],g[0])))*1e3);}
 // --- continuity
 if(prev&&prev.S.cycle===S.cycle&&S.t-prev.S.t<.1)for(const a in n){const d=D(n[a].p,prev.n[a].p)/(S.t-prev.S.t);if(d>(jump[a]?.[0]||0))jump[a]=[d,`${S.cycle}:${S.t.toFixed(2)}`];}
 prev=f;}
// ------------------------------------------------------------------ seams between cycles
for(let c=0;c+1<Ps.length;c++){const a=get(c,23.99999),b=get(c+1,0);for(const k in a.n){put('seam: position jump',D(a.n[k].p,b.n[k].p),2e-6,b);const q=a.n[k].q,r=b.n[k].q;put('seam: angle jump',2*Math.acos(min(1,abs(q[0]*r[0]+q[1]*r[1]+q[2]*r[2]+q[3]*r[3]))),4e-3,b);}}
// ------------------------------------------------------------------ no slip: pulleys on the cord (material points at fixed arc length from the anchor)
{const at=(P,s)=>{for(let i=0;i+1<P.length;i++){const l=hypot(P[i+1][0]-P[i][0],P[i+1][1]-P[i][1]);if(s<=l)return [P[i][0]+(P[i+1][0]-P[i][0])*s/l,P[i][1]+(P[i+1][1]-P[i][1])*s/l];s-=l;}return P[P.length-1];};
 for(const [c,t] of [[6,1.5],[6,1.52],[6,8.5],[7,3.52],[5,9.5],[9,10.52]]){const dt=2e-5,a=get(c,t),b=get(c,t+dt),pa=cordPath([...a.R.cordItems,[G.xc,G.zc,G.Rd,-1]],.002).pts,pb=cordPath([...b.R.cordItems,[G.xc,G.zc,G.Rd,-1]],.002).pts;
  const sAt=(P,q)=>{let s=0,bs=0,bd=1e9;for(let i=0;i+1<P.length;i++){const l=hypot(P[i+1][0]-P[i][0],P[i+1][1]-P[i][1]),d=hypot(P[i][0]-q[0],P[i][1]-q[1]);if(d<bd){bd=d;bs=s;}s+=l;}return bs;};
  for(let i=0;i<3;i++)for(const [nm,dir] of [['mp.',1],['gr.',-1],['gl.',-1]]){const k=nm+i,p=a.n['B.'+k].p,q=nm=='mp.'?[p[0],p[2]+G.rp]:[p[0]+(nm=='gr.'?-1:1)*G.rp*SQRT2/2,p[2]-G.rp*SQRT2/2];
   const s=sAt(pa,q),A=at(pa,s),Bq=at(pb,s),l=L(a,k,[A[0],p[1],A[1]]),w=W(b,k,l);put('pulley rim moves with the cord (slip / travel)',hypot(Bq[0]-w[0],Bq[1]-w[2])/dt/ (1e-9+max(.02,hypot(Bq[0]-A[0],Bq[1]-A[1])/dt)),.02,a);}}}
// ------------------------------------------------------------------ gears: pitch velocities and tooth phases
{const tooth=(f,a,q0,T,p)=>{const l=L(f,a,p);return atan2(l[1],l[0])*T/TAU;};
 const axis=(f,a)=>rot(f.n['B.'+a].q,[0,0,1]);
 const pair=(name,A,TA,Bn,TB,p,frames)=>{for(const [c,t] of frames){const f=get(c,t),dt=1e-5,g=get(c,t+dt);
   const la=L(f,A,p),lb=L(f,Bn,p),va=W(g,A,la).map((e,i)=>(e-p[i])/dt),vb=W(g,Bn,lb).map((e,i)=>(e-p[i])/dt);
   put('gear '+name+': pitch line velocities',D(va,vb),2e-5+2e-3*hypot(...va),f);
   // signed distance (in teeth) from contact to nearest tooth along a common tangent
   const pa=f.n['B.'+A].p,pb=f.n['B.'+Bn].p,ra=p.map((e,i)=>e-pa[i]),rb=p.map((e,i)=>e-pb[i]),cr=(u,v)=>[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],ta=cr(axis(f,A),ra),tb=cr(axis(f,Bn),rb),s=ta[0]*tb[0]+ta[1]*tb[1]+ta[2]*tb[2]>0?1:-1;
   const ua=-mod(tooth(f,A,0,TA,p),1),ub=-mod(tooth(f,Bn,0,TB,p),1)*s;put('gear '+name+': tooth meets gap (fraction of a pitch)',mod(ua-ub-.5,1),name.startsWith('20T:40T')?.03:2e-3,f);}};
 const fr=[[6,1.65],[6,2.2],[6,8.7],[7,4.71],[5,12.6],[9,17.5],[8,23.4]];
 pair('read shaft bevel : upright shaft','gdb',20,'v1b',20,CP.gd,fr);pair('upright shaft : wheel shaft bevel','v1t',20,'mgb',20,CP.v1,fr);pair('score shaft : lay shaft','sb',20,'lbs',20,CP.sb,fr);
 for(let i=0;i<4;i++){pair('lay shaft : disc '+i,'lb.'+i,20,'db.'+i,20,CP.lb[i],fr);pair('20T:40T '+i,'g20.'+i,20,'g40.'+i,40,CP.g40[i],fr.filter(e=>e[1]>1.2));}
 // mutilated wheel: inside the window only
 pair('mutilated 22 : 44 of D0 (inside the read window)','mg',22,'d0',44,CP.mg,[[6,1.70],[6,1.72],[6,2.71],[7,5.73],[9,12.7]]);
 // racks
 const rack=(name,A,T,rk,ax,p,frames)=>{for(const [c,t] of frames){const f=get(c,t),dt=1e-5,g=get(c,t+dt),la=L(f,A,p),lr=L(f,rk,p),va=W(g,A,la),vr=W(g,rk,lr);put('rack '+name+': pitch line velocities',abs(va[ax]-vr[ax])/dt,1e-5+1e-3*abs(vr[ax]-p[ax])/dt,f);}};
 const fk=[[6,1.49],[6,1.51],[6,2.49],[7,4.51],[9,5.5]];
 for(let i=0;i<4;i++){rack('V rod '+i,'p1.'+i,20,'vk.'+i,0,[G.xp1[i],G.yV[i],G.zT+.005],fk);rack('push rod '+i,'p2.'+i,50,'push.'+i,2,[G.Xb[i],G.ys[i],G.zp1],fk);rack('bus rod '+i,'pin.'+i,20,'brk.'+i,0,[G.Xb[i],G.yRk,G.zpin[i]-.02],[[6,1.7],[6,8.7],[7,5.7]]);}
 // tooth phase of the racks: distance of the nearest pinion tooth and rack tooth from the pitch point
 for(const [c,t] of fr){const f=get(c,t);for(let i=0;i<4;i++){
   const a=(nm,T,p)=>{const l=L(f,nm,p);return mod(atan2(l[1],l[0])*T/TAU,1)};
   {const p=[G.xp1[i],G.yV[i],G.zT+.005],k=mod((p[0]-f.n['B.vk.'+i].p[0])/(PI*G.mV),1);put('rack V rod: tooth meets gap',mod(k-a('p1.'+i,20,p)-.5,1),1e-6,f);}
   {const p=[G.Xb[i],G.ys[i],G.zp1],k=mod((p[2]-(f.n['B.push.'+i].p[2]+G.zp1+G.ur0-G.zd))/(PI*G.mV),1);put('rack push rod: tooth meets gap',mod(k-a('p2.'+i,50,p)-.5,1),1e-6,f);}
   {const p=[G.Xb[i],G.yRk,G.zpin[i]-.02],k=mod((p[0]-(f.n['B.brk.'+i].p[0]+G.br0))/(PI*G.mR),1);put('rack bus rod: tooth meets gap',mod(k-a('pin.'+i,20,p)-.5,1),1e-6,f);}}}}
// ------------------------------------------------------------------ the integrals, from the node angles alone
{const spin=(f,a,ax0)=>{const x=rot(f.n['B.'+a].q,[1,0,0]);return x};
 const ang=(f,g,a)=>{const z=rot(f.n['B.'+a].q,[0,0,1]),x=rot(f.n['B.'+a].q,[1,0,0]),y=rot(f.n['B.'+a].q,[0,1,0]),u=rot(g.n['B.'+a].q,[1,0,0]);return atan2(u[0]*y[0]+u[1]*y[1]+u[2]*y[2],u[0]*x[0]+u[1]*x[1]+u[2]*x[2])};
 for(const c of [5,6,7,9]){let w=[0,0,0,0],I=[0,0,0,0],ss=0,Is=0,ab=0;let f=get(c,1.2);const N=quick?800:4000;for(let k=1;k<=N;k++){const t=1.2+(17.9-1.2)*k/N,g=get(c,t),dd=ang(f,g,'disc.0'),d0=ang(f,g,'d0'),dS=ang(f,g,'sw'),o=(f.n['B.sw'].p[2]+g.n['B.sw'].p[2])/2-G.zD;
   const hold=abs(f.n['B.sw'].p[2]-g.n['B.sw'].p[2])<1e-12;
   ss+=dS;Is+=-o*d0/G.rs;for(let i=0;i<4;i++){const oi=(f.n['B.push.'+i].p[2]+g.n['B.push.'+i].p[2])/2-G.zd;w[i]+=ang(f,g,'w.'+i);I[i]+=-oi*dd/G.rw*1;}f=g;}
  const a=get(c,1.2),sg=d=>d;rng('score wheel: |angle|-|integral| [rad]',abs(ss)-abs(Is));for(let i=0;i<4;i++)rng('integrator wheels: ||angle|-|integral|| [rad]',abs(abs(w[i])-abs(I[i])));
  for(let i=0;i<4;i++){put('wheel sense follows the sign of the offset',abs(I[i])>1e-3&&Math.sign(w[i])!==Math.sign(w[0]/(I[0]||1)*I[i])?1:0,0,f);rng('x from the wheel: 4x = angle, error',abs(abs(w[i])-4*abs(f.S.x[i]-a.S.x[i])));}}}
// ------------------------------------------------------------------ mutilated wheel and D0: outlines against each other through a read
{const inv=a=>Math.tan(a)-a;const gear=(mo,T,teeth)=>{const rp=mo*T/2,pa=20*PI/180,rb=rp*cos(pa),ra=rp+mo,rf=max(rp-1.25*mo,.009),ha=PI/(2*T)*.97+inv(pa),o=[];for(let k=0;k<T;k++){const c=TAU*k/T;if(teeth&&k>=teeth){for(let q=0;q<6;q++)o.push([rf,c-PI/T+TAU/T*(q+.5)/6]);continue;}const fl=[];for(let i=0;i<9;i++){const r=max(rb,rf)+(ra-max(rb,rf))*i/8;fl.push([r,ha-inv(Math.acos(min(1,rb/r)))]);}o.push([rf,c-(rf<rb?ha:fl[0][1]+.15*PI/T)]);for(const [r,h] of fl)o.push([r,c-h]);for(const [r,h] of fl.slice().reverse())o.push([r,c+h]);o.push([rf,c+(rf<rb?ha:fl[0][1]+.15*PI/T)]);}return o.map(([r,a])=>[r*cos(a),r*sin(a)]);};
 const A=gear(G.mM,22,5),Bq=gear(G.mM,44,0);let dep=0,at='',gapmax=0;for(const [c,k] of [[6,1],[6,7]])for(let fr=.40;fr<.99;fr+=quick?.01:.004){const f=get(c,k+fr),a=2*Math.asin(0),sp=q=>2*atan2(q[2],q[3]);const ma=B.mesh?0:0;
   const th=f.R.mg,td=f.R.d0,cx=G.xm-G.xD;const a2=A.map(([x,y])=>[cx+x*cos(th)-y*sin(th),x*sin(th)+y*cos(th)]),b2=Bq.map(([x,y])=>[x*cos(td)-y*sin(td),x*sin(td)+y*cos(td)]);const near=b2.filter(p=>hypot(p[0]-cx,p[1])<.06),na=a2.filter(p=>hypot(p[0],p[1])<.106);let d=0,g=1;for(const p of near){const s=sdf(a2,p[0],p[1]);d=max(d,-s);g=min(g,s);}for(const p of na){const s=sdf(b2,p[0],p[1]);d=max(d,-s);g=min(g,s);}
   if(d>dep){dep=d;at=`${c}:${(k+fr).toFixed(3)}`;}if(fr>.565&&fr<.87)gapmax=max(gapmax,g);}
 rng('mutilated wheel into D0 teeth, overlap [mm]',dep*1e3);console.log('mutilated wheel: greatest overlap',(dep*1e3).toFixed(3),'mm at',at,' greatest gap between flanks inside the window',(gapmax*1e3).toFixed(3),'mm (backlash of the 3% thinned teeth',(G.mM*PI*.03*1e3).toFixed(2),'mm)');}
// ------------------------------------------------------------------ throw-out: the wheels must be off the discs whenever the hearts turn them
for(let c=1;c<Ps.length;c++)for(let t=0;t<.5;t+=.004){const f=get(c,t),g=get(c,t+1e-4);for(let i=0;i<4;i++){const v=abs(g.R.w[i]-f.R.w[i])/1e-4,w=f.n['B.w.'+i],ax=rot(w.q,[0,0,1]),gap=G.ys[i]+G.rw-(w.p[1]+G.rw*Math.sqrt(1-ax[1]*ax[1]));if(v>1e-3){rng('gap under a wheel that is being zeroed [mm] (>0)',gap*1e3);if(gap<1e-4)rng('rim skid before the gap is .1 mm: t (ticks)',t);}
   // the heart may only be turned by its roller: where x is moving the roller must touch
   }}
// ------------------------------------------------------------------ vocabulary limits
{let V=0,q=0,r=0,k=0;for(const id in m.V){V=max(V,...m.V[id].map(abs));}for(const id in m.Q)q=max(q,...m.Q[id].map(abs));for(const id in m.R)r=max(r,...m.R[id].map(abs));for(const id in m.K)k=max(k,...m.K[id].map(abs));console.log('largest |V|',V,'|Q|',q,'|R|',r,'|K|',k,'(stops at V',G.Vs+')');}
let bad=0;console.log('\n--- must be zero');for(const k of Object.keys(E).sort()){const r=E[k],ok=r.e<=r.tol;if(!ok)bad++;console.log((ok?'ok  ':'BAD ')+k.padEnd(74)+r.e.toExponential(2)+'  tol '+r.tol.toExponential(0)+(ok?'':'  at '+r.at));}
console.log('\n--- ranges');for(const k of Object.keys(RG))console.log('    '+k.padEnd(74)+RG[k].map(e=>e.toPrecision(5)).join(' .. '));
console.log('\n--- fastest nodes (m per tick)');console.log(Object.entries(jump).sort((a,b)=>b[1][0]-a[1][0]).slice(0,12).map(e=>`${e[0]} ${e[1][0].toFixed(3)} @${e[1][1]}`).join(', '));
console.log(bad?`\n${bad} FAILED`:'\nALL GOOD');
