// B_geo.js : station B (THE ATTENTION UNIT): layout and exact kinematics. One source of truth:
//  st_B.js places every node with solve(S); B_dump.mjs hands the same constants and cam outlines to st_B.py; B_test.mjs checks every joint.
import {ramp} from './core.js';
import {qm,X,Y,Z,I,rot,ZtoX,ZtoY,cordPath} from './u.js';
const {sin,cos,tan,asin,acos,atan,atan2,hypot,PI,sqrt,max,min,abs,exp,floor,ceil,round,sign}=Math;
export const TAU=2*PI;
export const QF=X(PI/2);                              // front plane: local x->x, local y->z, local z-> toward the viewer (-y). Spin about local z = counter-clockwise for the viewer.
export const cl=(x,a,b)=>min(b,max(a,x));
export const bis=(f,a,b,n=50)=>{const fa=f(a)>0;for(let i=0;i<n;i++){const m=(a+b)/2;if((f(m)>0)===fa)a=m;else b=m;}return (a+b)/2};
const dX=Math.atan2(.05,.23);
export const G={
 U:.04,xin:-4.25,zT:1.72,zL:.88,
 yK:[-.62,-.57,-.52],yV:[-.47,-.42,-.37,-.32],yS:[-.62,-.57,-.52,-.47,-.42,-.37,-.32],
 // --- three differential beams
 xd:[-3.80,-3.55,-3.30],zs:1.12,H:.30,zm:1.42,rv:.016,re:.0095,
 // --- summing cord
 yc:-.66,rp:.02,gx:.04,zg:1.40,pz:.052,xA:-3.195,cpx:-4.02,rc:.0022,Rd:.04,W0:11.6,wp:.0056,yE:-.6535,
 // --- memory: pick-up rockers, slides, clamp
 xr:-4.00,zr:1.00,ar:.12,rr:.011,xf:.239,
 cx:-3.97,cz:1.175,cl:.085,ca:.028,cr:.008,eps:.14,
 // --- score head
 xc:-4.0,zc:2.345,yCam:-.235,L1:.264,L2:.33,Px:-3.695,zP:2.22,rho:.016,Dmax:5.6,
 xD:-3.365,zD:2.17,ySc:-.15,rs:.1*(TAU*7/44)/2,
 // --- D0 drive
 mM:.0045,xm:-3.2165,yMG:.155,yV1:.45,zGD:.55,fm:.71915,mB:.003,
 // --- V rods
 mV:.0025,T1:20,T2:50,zp1:1.75,Vs:1.15,
 // --- integrator bank
 Xb:[-3.94,-3.71,-3.48,-3.25],ys:[-.445,-.395,-.345,-.295],zd:.60,yL:-.15,mD:.0025,rw:.05,
 m40:.0025,mR:.002,yRk:-.15,yBus:-.12,zBus:[.22,.26,.30,.34,.38,.42,.46,.50],zpin:[.246,.286,.326,.366],
 zUp:.812,zLo:.095,
 // --- residual levers
 xR:[-3.425,-3.326,-3.305,-3.54],zp:[.75,.77,.79,.81],yRA:[-.100,-.080,-.100,-.080],lug:[[[-.0225,.0050],[.0225,.0050]],[[-.0130,.0030],[.0225,.0050]],[[-.0225,.0050],[.0225,.0050]],[[-.0225,.0050],[.0225,.0050]]],
 // --- reset
 hr0:.022,hk:.0078,hrest:.055,hrr:.006,Lmax:.036,yH:-.065,
 dl:dX,Ob:[-3.595,-.435],rz:.075,ry:.10,ra:.10,rrr:.008,sb0:.18,re_x:-.454,re_l:.09,
 Pk:[-4.06,.6025,.64],kl:.48,ku:.09,krr:.008,ctr:.006,
 Ot:[-3.595,-.406,.812],te:.0098,tl:.045,tb0:-.42,txl:.43,txe:.41,tpy:-.047,tz0:.085,
 S1:[.70,.55],xCC:-3.998,xRC:-4.06,
 // --- jumper on the 44 tooth wheel of D0
 jr:.0045,Pj:[-3.4995,2.0784],jy:.155,jL:.0905,jpost:[-3.438,2.052],
 // --- reset power spring (pulls the long rod to the back)
 psA:.336,psS:.909,
};
G.xp1=G.Xb.map(x=>x-G.mV*G.T2/2);                     // pinion axes over the V rods
G.yP2=G.ys;                                           // the 50T wheel runs in the push rod plane
G.hM=33*G.mM;
// ================================================================================================ general gear mesh
// gear: {c:[x,y,z], q:base quaternion (local z = axis, tooth 0 on local +x), T}. returns spin of B meshing with A at spin a, contact at world point p (any point of the common pitch line)
export function mesh(A,a,B,p){const ax=rot(A.q,[0,0,1]),bx=rot(B.q,[0,0,1]);
 const loc=(g,p)=>{const d=[0,1,2].map(i=>p[i]-g.c[i]);const x=rot(g.q,[1,0,0]),y=rot(g.q,[0,1,0]);return [d[0]*x[0]+d[1]*x[1]+d[2]*x[2],d[0]*y[0]+d[1]*y[1]+d[2]*y[2]]};
 const u=loc(A,p),v=loc(B,p),bA=atan2(u[1],u[0]),bB=atan2(v[1],v[0]);
 const tang=(g,a3,w)=>{const x=rot(g.q,[1,0,0]),y=rot(g.q,[0,1,0]);const r=[0,1,2].map(i=>w[0]*x[i]+w[1]*y[i]);return [a3[1]*r[2]-a3[2]*r[1],a3[2]*r[0]-a3[0]*r[2],a3[0]*r[1]-a3[1]*r[0]]};
 const tA=tang(A,ax,u),tB=tang(B,bx,v),s=(tA[0]*tB[0]+tA[1]*tB[1]+tA[2]*tB[2])>0?1:-1;
 return bB-PI/B.T-s*(bA-a)*A.T/B.T;}
// pinion {c,q,T} on a rack: tooth coordinate uR of the rack at the contact, s=+1 if positive spin drives the rack along its + direction, bP = local direction of the contact
export const rackSpin=(T,bP,s,uR)=>bP-TAU/T*s*(uR-.5);
// ================================================================================================ score head: beam, snail
export const CAM=D=>.1*exp(-2.5*D);
export function beamAt(o){const sp=(o-.05)/G.L2,f=asin(sp),c=cos(f);return {f,end:[G.Px+G.L2*c,G.zP+G.L2*sp],rol:[G.Px-G.L1*c,G.zP-G.L1*sp]};}
export function snailPitch(D){const b=beamAt(CAM(D)),dx=b.rol[0]-G.xc,dz=b.rol[1]-G.zc;return [hypot(dx,dz),atan2(dz,dx)-D];}   // cam frame polar of the roller centre; the cam turns counter-clockwise by D
// material envelope: radius along direction g allowed by all roller circles (centres [R,ang], radius rho)
export function envelope(C,rho,g,base){let r=1e9;for(const [R,a] of C){let d=a-g;d-=TAU*round(d/TAU);if(abs(d)>1.2)continue;const s=R*sin(d);if(abs(s)>=rho)continue;r=min(r,R*cos(d)-sqrt(rho*rho-s*s));}return r>1e8?base:r;}
export function snailProfile(N=360){const C=[];for(let i=-10;i<=1400;i++){const D=i<0?0:i*G.Dmax/1400;const p=snailPitch(D);C.push(i<0?[p[0],p[1]-i*.004]:p);}
 const a0=snailPitch(0)[1],a1=snailPitch(G.Dmax)[1],Rb=snailPitch(G.Dmax)[0]-G.rho,Rn=snailPitch(0)[0]-G.rho,o=[];
 for(let i=0;i<N;i++){const g=a0-TAU*i/N;let r=envelope(C,G.rho,g,Rb);
  // behind the nose (D<0): a smooth ogee drop back to the base circle
  let d=g-a0;d-=TAU*round(d/TAU);if(d>.035&&d<.9){const k=cl((d-.035)/.34,0,1),e=k*k*(3-2*k);r=min(r,Rn+(Rb-Rn)*e);if(d>.375)r=Rb;}
  o.push([r*cos(g),r*sin(g)]);}
 return o.reverse();}
// ================================================================================================ heart cam. cam frame: cleft pointing straight down; pitch radius hr0+hk|th|
export const heartR=th=>G.hr0+G.hk*abs(th);
export function heartProfile(N=220){const C=[];for(let i=-500;i<=500;i++){const th=2.95*i/500;C.push([heartR(th),-PI/2-th]);}const o=[];for(let i=0;i<N;i++){const g=-PI/2+TAU*i/N;const r=envelope(C,G.hrr,g,heartR(2.95)-G.hrr*1.05);o.push([r*cos(g),r*sin(g)]);}return o;}
// ================================================================================================ reset and clamp, from the programme shaft S1
export const resetOf=t=>ramp(t,0,.06)*(1-ramp(t,.40,1.15));
// the camshaft TS (F's tick camshaft, in line with S1): one revolution in ticks 22.2 ... 25.2 (= 1.2 of the next cycle), at rest in between. Same law as F_kin.tsTurns
export const tsTurns=(cyc,t)=>t<1.2?cyc-1+(t+1.8)/3:t<22.2?cyc:cyc+(t-22.2)/3;
export const clampOf=t=>t<.36?1-ramp(t,0,.04):ramp(t,.62,.74);
const cd=cos(dX),sd=sin(dX);
export const diag=(O,x,y,z)=>[O[0]+x*cd-y*sd,O[1]+x*sd+y*cd,z];                      // point of the diagonal frame (x along the row of discs, y to the back)
export const QD=Z(dX);
function rodEnd(b){return diag(G.Ob,G.re_x,G.ry+G.re_l*sin(b),G.rz+G.re_l*cos(b));}
const kF=g=>[G.Pk[0],G.Pk[1]+G.kl*sin(g),G.Pk[2]-G.kl*cos(g)];
const d3=(a,b)=>hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
G.rodL=d3(rodEnd(0),kF(0));
export function resetChain(L){const b=asin(L/G.ra-G.sb0),E=rodEnd(b),g=bis(g=>d3(E,kF(g))-G.rodL,-.2,.2);
 return {b,E,F:kF(g),g,rol:[G.Pk[0],G.Pk[1]+G.ku*sin(g),G.Pk[2]-G.ku*cos(g)],zb:G.rz+G.ra*sin(b)+G.rrr};}
// throw-out bar: eccentrics at both ends, worked from the lifting beam by two upright rods (all in the diagonal frame, y z relative to the bar line)
let ts=[G.te*sin(G.tb0),G.Ot[2]+G.te*cos(G.tb0)];                                    // stud centre (y,z): bar rest position is stud+(-e sin b,-e cos b)
const tEnd=b=>[ts[0]-G.tl*cos(b),ts[1]+G.tl*sin(b)];
for(let k=0;k<8;k++){G.trL=hypot(tEnd(0)[0]-G.tpy,tEnd(0)[1]-(G.tz0+G.Lmax/2));G.tb0=bis(b=>hypot(tEnd(b)[0]-G.tpy,tEnd(b)[1]-G.tz0)-G.trL,-.9,.9);ts=[G.te*sin(G.tb0),G.Ot[2]+G.te*cos(G.tb0)];}
G.trL=hypot(tEnd(0)[0]-G.tpy,tEnd(0)[1]-(G.tz0+G.Lmax/2));G.tStud=ts;
export function throwChain(L){const pin=[G.tpy,G.tz0+L],b=bis(b=>hypot(tEnd(b)[0]-pin[0],tEnd(b)[1]-pin[1])-G.trL,-.9,.9);
 const c=[ts[0]-G.te*sin(b),ts[1]-G.te*cos(b)];return {b,pin,end:tEnd(b),dy:c[0],dz:c[1]-G.Ot[2]};}
// pitch curves of the two programme cams in their own frame (lib.cam frame, axis +x through ZtoX: local angle of world dir: +z=PI, -y=-PI/2)
export const clampTap=c=>G.cz-G.ca*sin(G.eps*(1-c))-G.cr;                             // tappet top height
G.tapL=clampTap(1)-(G.S1[1]+.0975);
function camProfile(pitch,rho,N){const C=[];for(let i=0;i<14400;i++)C.push(pitch((22.2+3*i/14400)%24,TAU*i/14400));const K=[];const B=720,bins=Array.from({length:B},()=>[]);C.forEach(p=>bins[((floor((p[1]/TAU-floor(p[1]/TAU))*B)%B)+B)%B].push(p));
 for(let i=0;i<N;i++){const g=TAU*i/N,k=floor(i/N*B),w=ceil(B*.16/TAU)+1,S=[];for(let j=-w;j<=w;j++)for(const p of bins[(k+j+B)%B])S.push(p);const r=envelope(S,rho,g,.05);K.push([r*cos(g),r*sin(g)]);}return K;}
// Douglas-Peucker on a closed outline (eps in metres): the cam plates keep points only where they are needed
export function simplify(l,eps){const ds=(p,a,b)=>{const dx=b[0]-a[0],dy=b[1]-a[1],t=cl(((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy||1),0,1);return hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)};
 let far=0,fd=0;l.forEach((p,i)=>{const d=hypot(p[0]-l[0][0],p[1]-l[0][1]);if(d>fd){fd=d;far=i;}});
 const rec=(a,b,o)=>{let k=-1,m=eps;for(let i=a+1;i<b;i++){const d=ds(l[i],l[a],l[b%l.length]);if(d>m){m=d;k=i;}}if(k<0){o.push(l[a]);return;}rec(a,k,o);rec(k,b,o);};const o=[];rec(0,far,o);rec(far,l.length,o);return o;}
export const outlines=()=>({snail:simplify(snailProfile(1440),3e-5),heart:simplify(heartProfile(720),1e-5),ccam:simplify(clampCam(1440),2.5e-5),rcam:simplify(resetCam(1440),2.5e-5)});
export const clampCam=(N=480)=>camProfile((t,a)=>[clampTap(clampOf(t))-G.tapL-G.S1[1],PI-a],G.ctr,N);
export const resetCam=(N=480)=>camProfile((t,a)=>{const r=resetChain(G.Lmax*resetOf(t)).rol;return [hypot(r[1]-G.S1[0],r[2]-G.S1[1]),atan2(r[1]-G.S1[0],-(r[2]-G.S1[1]))-a]},G.krr,N);
// ================================================================================================ residual levers
G.aR=G.zp.map((z,j)=>G.zs-z);
// ================================================================================================ gear phases that never change
const gear=(c,q,T)=>({c,q,T});
export const FLIP=X(PI);
export const GR={
 mg:gear([G.xm,G.yMG,G.zD],QF,22),d0:gear([G.xD,G.yMG,G.zD],QF,44),
 gdb:gear([G.xm,G.yV1,G.zGD],ZtoX,20),v1b:gear([G.xm,G.yV1,G.zGD],FLIP,20),v1t:gear([G.xm,G.yV1,G.zD],I,20),mgb:gear([G.xm,G.yV1,G.zD],ZtoY,20),
 sb:gear([G.xD,G.yL,G.zd],FLIP,20),lbs:gear([G.xD,G.yL,G.zd],ZtoX,20),
 lb:G.Xb.map(x=>gear([x,G.yL,G.zd],ZtoX,20)),db:G.Xb.map(x=>gear([x,G.yL,G.zd],ZtoY,20)),
 g20:G.Xb.map((x,i)=>gear([x,G.ys[i],G.zpin[i]],FLIP,20)),g40:G.Xb.map((x,i)=>gear([x,G.ys[i],G.zpin[i]],ZtoY,40)),
};
const rB=G.mB*10,rS=G.mD*10,r20=G.m40*10,r40=G.m40*20;
export const CP={ // contact (pitch) points
 mg:[G.xm-11*G.mM,G.yMG,G.zD],
 gd:[G.xm-rB,G.yV1,G.zGD+rB],v1:[G.xm,G.yV1-rB,G.zD-rB],
 sb:[G.xD-rS,G.yL,G.zd+rS],lb:G.Xb.map(x=>[x-rS,G.yL-rS,G.zd]),
 g40:G.Xb.map((x,i)=>[x,G.ys[i]-r20,G.zpin[i]+r40]),
};
// mutilated wheel: 5 full teeth of a 22 tooth wheel carry the 44 tooth wheel on by 7 teeth: the middle tooth stands on the line of centres at read fraction fm
G.ph22=PI-TAU*G.fm-TAU*2/22;
// V rods: rack tooth 0 sits at local x=-.105 of the rod at its pinion (rod node moves by .04V); the upright rack tooth 0 at local z
G.vr0=-.082;G.vrN=28;G.ur0=-.1495;G.urN=39;                    // first tooth relative to the pinion contact, number of teeth
G.br0=-.0597;G.brN=20;                                         // bus rack: first tooth relative to the pinion axis
// ================================================================================================ roller path length on the snail, jumper of D0
const ARC=(()=>{const n=600,o=[0];let l=null;for(let i=0;i<=n;i++){const D=G.Dmax*i/n,p=snailPitch(D),e=1e-4,q=snailPitch(min(G.Dmax,D+e)),r=snailPitch(max(0,D-e));
  const P=([R,a])=>[R*cos(a),R*sin(a)],c=P(p),t=[P(q)[0]-P(r)[0],P(q)[1]-P(r)[1]],m=hypot(...t)||1;let nx=[-t[1]/m,t[0]/m];if(nx[0]*c[0]+nx[1]*c[1]>0)nx=[-nx[0],-nx[1]];
  const k=[c[0]+G.rho*nx[0],c[1]+G.rho*nx[1]];if(l)o.push(o[o.length-1]+hypot(k[0]-l[0],k[1]-l[1]));l=k;}return o;})();
export const snailArc=D=>{const u=cl(D/G.Dmax,0,1)*600,i=min(599,floor(u));return ARC[i]+(ARC[i+1]-ARC[i])*(u-i)};
// outline of one lib.gear tooth (polar, centred on 0) and the pitch curve of a roller lying on the wheel
export function toothPts(mod,T){const rp=mod*T/2,pa=20*PI/180,rb=rp*cos(pa),ra=rp+mod,rf=rp-1.25*mod,inv=a=>tan(a)-a,ha=PI/(2*T)*.97+inv(pa),o=[];const n=24;
 for(let i=0;i<=n;i++){const r=max(rb,rf)+(ra-max(rb,rf))*i/n,h=ha-inv(acos(min(1,rb/r)));o.push([r,-h],[r,h]);}
 const ht=ha-inv(acos(rb/ra));for(let i=1;i<8;i++)o.push([ra,-ht+2*ht*i/8]);return o;}
const JT=(()=>{const P=toothPts(G.mM,44),p=TAU/44,n=96,o=[];for(let i=0;i<=n;i++){const g=-p/2+p*i/n;let R=0;for(const k of [-2,-1,0,1,2])for(const [r,a] of P){const d=a+k*p-g,s=r*sin(d);if(abs(s)<G.jr)R=max(R,r*cos(d)+sqrt(G.jr*G.jr-s*s));}o.push(R);}return o;})();
export const jumpR=g=>{const p=TAU/44;let u=(g/p-floor(g/p+.5)+.5)*96;u=cl(u,0,96);const i=min(95,floor(u));return JT[i]+(JT[i+1]-JT[i])*(u-i)};          // g: direction of the roller centre in the wheel frame
export function jumper(spin){const f=th=>{const x=G.Pj[0]+G.jL*cos(th)-G.xD,z=G.Pj[1]+G.jL*sin(th)-G.zD;return hypot(x,z)-jumpR(atan2(z,x)-spin)};
 let th=1.95;for(let i=0;i<400;i++){th-=.0025;if(f(th)<=0)break;}return bis(f,th,th+.0025,40);}
// ================================================================================================ the whole unit
export function solve(S){const R={},U=G.U,t=S.t;
 const K=[max(-3.2,S.fK[0]),max(-3.2,S.fK[1]),max(-3.2,S.fP)],V=S.fV.map(e=>max(-3.2,e)),F=[...S.fQ,...S.fR].map(e=>max(-3.2,e));
 const q=S.q.map(e=>max(-1,e)),r=S.r.map(e=>max(-1,e)),m=[...q,...r];
 R.K=K;R.V=V;R.F=F;R.m=m;R.q=q;R.r=r;
 // differentials
 R.d=[0,1,2].map(i=>{const x1=G.xd[i]+U*K[i],x2=G.xd[i]-U*q[i],xm=(x1+x2)/2,s=xm-G.xd[i],th=asin((x1-x2)/(2*G.H)),zm=G.zm+abs(s);
  return {x1,x2,xm,s,th,zm,h:abs(s),top:[xm+G.H*sin(th),zm+G.H*cos(th)],bot:[xm-G.H*sin(th),zm-G.H*cos(th)]};});
 R.D=R.d.reduce((a,e)=>a+2*e.h,0)/U;
 // cord
 const it=[[G.xA,G.zg-G.rp]],tr=[];let T=0;
 for(const i of [2,1,0]){const d=R.d[i],x=G.xd[i];it.push([x+G.gx,G.zg,G.rp,-1],[x,d.zm+G.pz,G.rp,1],[x-G.gx,G.zg,G.rp,-1]);tr[i]=[T,T-d.h,T-2*d.h];T-=2*d.h;}
 it.push([G.cpx,G.zg,G.rp,-1]);R.T=T;R.tr=tr;R.cordItems=it;
 R.Dd=R.D;R.Dc=min(R.D,G.Dmax);                                   // drum, cam (the cam has a stop; the drum may run on against the coupling spring)
 // score
 R.o=CAM(R.Dc);R.bm=beamAt(R.o);
 // D0 and its drive
 const dd=S.d0*(7*TAU/44);R.d0=-dd;R.jmp=jumper(R.d0);R.sarc=snailArc(R.Dc);R.mg=S.gd+G.ph22;
 // V offsets
 R.Vc=V.map(e=>cl(e,-G.Vs,G.Vs));R.off=R.Vc.map(e=>.1*e);
 R.p1=V.map(v=>rackSpin(G.T1,-PI/2,1,(-G.vr0-U*v)/(PI*G.mV)));
 R.p2=R.off.map(o=>rackSpin(G.T2,0,1,(-G.ur0-o)/(PI*G.mV)));
 R.vp1=V.map(v=>U*v/(G.mV*G.T1/2));R.vp2=R.off.map(o=>o/(G.mV*G.T2/2));  // plain shaft angles (ccw) for the pins of the spring coupling
 // integrators
 R.x=S.x;R.ss=-S.discTot;R.w=S.x.map(x=>-4*x);R.s40=S.x.map(x=>2*x);
 R.pin=S.x.map(x=>rackSpin(20,-PI/2,1,(-G.br0-U*x)/(PI*G.mR)));
 R.bus=[...S.x,...r].map(u=>U*u);
 // residual levers
 R.rl=r.map((v,j)=>asin(U*v/G.aR[j]));
 // reset, throw-out, clamp
 const L=G.Lmax*resetOf(t);R.L=L;R.rc=resetChain(L);R.tc=throwChain(L);
 R.ham=S.x.map(x=>min(L,G.hrest-heartR(2*x)));
 R.ts=TAU*tsTurns(S.cycle,t);R.cl=S.clamp;R.ceps=G.eps*(1-S.clamp);R.tap=clampTap(S.clamp)-G.tapL;
 // spindle tilt while the throw-out bar is forward
 const dv=[-R.tc.dy*sd,R.tc.dy*cd,R.tc.dz];
 R.sp=G.Xb.map((x,i)=>{const p=[x,G.ys[i],G.zpin[i]+G.zLo],h=G.zUp-p[2],u=[dv[0],dv[1],h],n=hypot(...u),a=u.map(e=>e/n);
  const ax=[-a[1],a[0],0,1+a[2]],mm=hypot(...ax);return {p,a,q:ax.map(e=>e/mm)};});
 return R;}
// rotation taking local +z to unit direction d / general aim helpers
export const aimZ=d=>{const n=hypot(...d),u=d.map(e=>e/n),c=u[2];if(c<-.999999)return X(PI);const k=[-u[1],u[0],0,1+c],m=hypot(...k);return k.map(e=>e/m)};
