// STATION E : magazines, gates, griffe, chain of hooks, chute, keyboard, counter, bell, and all 288 tablets.
// Everything is solved from the same geometry that st_E.py builds (geo() hands it over), nothing is keyframed.
import {C,XV,CH,ramp,lin,sm,chainDist} from './core.js';
import {qm,X,Y,Z,I} from './u.js';
import * as D from './st_D.js';                        // only for the true travel of the gate wires
const PI=Math.PI,TAU=2*PI,RAD=PI/180,{sin,cos,tan,asin,acos,atan,atan2,hypot,max,min,abs,floor,ceil,sqrt}=Math;
const mod=(a,n)=>((a%n)+n)%n,clamp=(x,a,b)=>min(b,max(a,x));
const FV=X(PI/2);                                   // front view basis: local x -> x, local y -> z, local z -> -y (toward the viewer); Z(b) after it turns counter-clockwise on screen
const fv=b=>qm(FV,Z(b));
// ------------------------------------------------------------------------------------------------ numbers
const P=.22/7,R40=40*P/TAU,R50=50*P/TAU,R58=58*P/TAU;
const XS=CH.xs,ZT=CH.zt,ZB=CH.zb,LEN=27.72,ZREL=CH.zb;
const cA=[XS+R40,ZT-R40],cB=[XS-R40,ZB],XU=XS-2*R40,ZR=ZT+2*R50,cC=[XU+R50,ZR-R50];
const XR=(LEN-(-cA[0]+PI/2*R40+(cA[1]-ZB)+PI*R40+(cC[1]-ZB)+PI/2*R50-cC[0]+PI*R50))/2,cD=[XR,ZT+R50];
const ZW=3.20,cE=[XU-R58,ZW];                        // count wheel, driven by the up run
const S1=XR-cA[0],S2=S1+PI/2*R40,S3=S2+cA[1]-ZB,S4=S3+PI*R40,S5=S4+cC[1]-ZB,S6=S5+PI/2*R50,S7=S6+XR-cC[0];
export const G={
 P,R40,R50,R58,XS,ZT,ZB,LEN,cA,cB,cC,cD,cE,XU,ZR,XR,ZW,NL:882,NH:126,
 YT:.15,YC:.215,                                     // tablet plane, chain plane
 PITCH:.0205,NC:12,ZM:4.82,HANG:.10,ZREL,ridge:[-.0042,-.0030,.0036,.0055],
 // hook (relative to its chain pin; y is world)
 hk:{HY:.178,HZ:-.016,open:40*RAD,tx:.023,ty:.187,tz:.008,tr:.0045,d0:-.150,d1:-.070,zc0:4.36,zc1:4.44},
 // magazine
 rod:{r:.008,z:4.869,y0:.1585,y1:.436},
 lat:{H:[.118,4.962],peg:.048,cyl:.0405,r:.008,rt:.0025,arm:.093,E:[-.058,.010],open:16.6*RAD,up:.022},
 jk:{L:.059,Ls:.0645,nz:-.0325,body:.004,top:.1625},          // contact with selector below its pivot, nose underside, half width of the body, angle at which the body meets the knife
 gr:{Y:-.02,Z:4.941,R:.0955,z0:4.930,lift:.0187,lost:.0025,crank:.065,Xb:-.95,py:.33,pz:4.941,ry:.70,hk:.007},
 sel:{py:.045,pz:4.941,fa:.030,da:.0335,dy:.011,z0:4.66,wy:.015,play:.0029},  // D's wire: eye at z0, pulled down dy
 key:{py:-.42,pz:.452,cy:-.75,w:[-.20,.0185],throw:.022,tz:.555,tilt:22*RAD},  // lever pivoted at the back, tracker wire hung on it at w (y,z from the pivot)
 bc:{py:-.27,pz:4.941,fa:.0376,da:.028,wx:.11,lx:.060,play:.0025,ll:.3241},
 drm:{y:.130,z:4.996,r:.022,x:-.060},
 dog:{y:.41,z:4.990},
 // transfer train
 tg:{m:(-4.315-cB[0])/100,x:-4.315,T:[30,70,30]},
 // counter
 cnt:{c:.124,m:.003,d:.144,a:200*RAD,fc:.77},
 // bell
 ham:{Q:[.080,-.1707],roll:[-.090,.0957],rr:.010,arm:.235,hc:.30,over:.025},
};
const K=[cE[0]+G.cnt.d*cos(G.cnt.a),cE[1]+G.cnt.d*sin(G.cnt.a)];G.K=K;
G.dial=[1,2,3,4].map(i=>[K[0]-i*G.cnt.c,K[1]]);
G.S=[S1,S2,S3,S4,S5,S6,S7];
// ------------------------------------------------------------------------------------------------ chain path (x,z) by travelled length, s=0 at the right hand end of the top run
export function path(s){s=mod(s,LEN);let a;
 if(s<S1)return [XR-s,ZT];
 if(s<S2){a=PI/2+(s-S1)/R40;return [cA[0]+R40*cos(a),cA[1]+R40*sin(a)];}
 if(s<S3)return [XS,cA[1]-(s-S2)];
 if(s<S4){a=-(s-S3)/R40;return [cB[0]+R40*cos(a),cB[1]+R40*sin(a)];}
 if(s<S5)return [XU,ZB+s-S4];
 if(s<S6){a=PI-(s-S5)/R50;return [cC[0]+R50*cos(a),cC[1]+R50*sin(a)];}
 if(s<S7)return [cC[0]+s-S6,ZR];
 a=PI/2-(s-S7)/R50;return [cD[0]+R50*cos(a),cD[1]+R50*sin(a)];}
export const sX=x=>XR-x;                             // path coordinate of a point of the top run
export const SIG=mod(sX(XV(0)),.22);                 // hooks stand at SIG+.22k when the chain rests
export const sRel=sX(XV(0))+chainDist(0);            // where a hook lets go
export const total=S=>S.cycle*C.CHAIN+S.chain;
export const hookAt=(v,cyc)=>mod(Math.round((sX(XV(v))-SIG-cyc*C.CHAIN)/.22),G.NH); // index of the hook resting under column v
const sCock=S4+G.hk.zc0-ZB,dCock=G.hk.zc1-G.hk.zc0;
// the finger of a hook: 0 closed ; opened by the stripper cam on the down run, just above the place where the chute's catches stop the tablet, early enough for the next hook to pass behind the falling tablet (over-centre spring holds it), closed again by the cocking cam near the top of the up run
export function fingerAt(s){s=mod(s,LEN);const h=G.hk;return h.open*sm((s-sRel-h.d0)/(h.d1-h.d0))*(1-sm((s-sCock)/dCock));}
// inverse of core's chain profile
const chProf=x=>{const a=.12;x=clamp(x,0,1);return x<a?x*x/(2*a)/(1-a):x>1-a?1-(1-x)*(1-x)/(2*a)/(1-a):(x-a/2)/(1-a)};
export function timeAtChain(d){let lo=0,hi=1;const y=d/C.CHAIN;for(let i=0;i<48;i++){const m=(lo+hi)/2;if(chProf(m)<y)lo=m;else hi=m;}return 18.8+3.5*(lo+hi)/2;}
// ------------------------------------------------------------------------------------------------ hook finger against a falling tablet
// nose outline at rest, world y and height above the chain pin
export const NOSE=[[.1580,-.0430],[.1425,-.0430],[.1412,-.0418],[.1405,-.0432],[.1405,-.0455],[.1415,-.0492],[.1445,-.0520],[.1590,-.0525]];
// across the chain the nose is ground to a roof with its ridge 3 mm left of the pin, so that it passes under the corner of the tablet that follows round the sprocket
export const noseTop=x=>{const [a,r,b,d]=G.ridge;return x<a||x>b?-9:-.0434-(x>r?(x-r)/(b-r)*d:(r-x)/(r-a)*.0012)};
const NP=(()=>{const o=[];for(let i=0;i<NOSE.length-1;i++){const a=NOSE[i],b=NOSE[i+1],n=max(1,ceil(hypot(b[0]-a[0],b[1]-a[1])/.0006));for(let k=0;k<n;k++)o.push([a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n]);}o.push(NOSE[NOSE.length-1]);return o;})();
export const rotF=(p,f)=>{const y=p[0]-G.hk.HY,z=p[1]-G.hk.HZ;return [G.hk.HY+y*cos(f)-z*sin(f),G.hk.HZ+y*sin(f)+z*cos(f)]};
// depth by which the nose is inside the plate (<=0 free). dz = pin height - tablet centre, zb/zt = bottom and top of the plate at x=0
export function nosePen(f,dz,zb,zt){let w=-1;for(const p of NP){const q=rotF(p,f),y=q[0],z=q[1]+dz;
  const inb=(y0,y1,z0,z1)=>min(y-y0,y1-y,z-z0,z1-z);
  w=max(w,inb(.144,.156,zb,.033),inb(.144,.156,.057,zt),inb(.1402,.1598,-.055,.015));}return w;}
const PEN=2e-4;
// angle at which the sprung finger comes to rest: it closes from the open side until the plate stops it
export function fingerMin(dz,zb,zt){const st=.5*RAD,top=46*RAD;let f=top;if(nosePen(0,dz,zb,zt)<=PEN&&clearSweep(dz,zb,zt))return 0;
 while(f>0&&nosePen(f-st,dz,zb,zt)<=PEN)f-=st;if(f<=0)return 0;let lo=f-st,hi=f;for(let i=0;i<14;i++){const m=(lo+hi)/2;if(nosePen(m,dz,zb,zt)<=PEN)hi=m;else lo=m;}return hi;}
const clearSweep=(dz,zb,zt)=>{for(let k=1;k<=60;k++)if(nosePen(k*.76*RAD,dz,zb,zt)>PEN)return false;return true};
// ------------------------------------------------------------------------------------------------ latch (gate) : peg through the hole of the front tablet
const LH=G.lat.H;
export function latchLift(f){ // rise of the forward arm end for latch angle f (f>=0 opens toward the viewer)
 const [y,z]=G.lat.E;return y*sin(-f)+z*cos(f)-z;}
export function latchOf(l){let lo=0,hi=G.lat.open*1.2;for(let i=0;i<44;i++){const m=(lo+hi)/2;if(latchLift(m)<l)lo=m;else hi=m;}return (lo+hi)/2;}
// height of the hole's top edge carried by the peg, relative to rest; null once the peg has left the plate
export function pegDrop(f){const L=G.lat;let best=-9,any=false;const c=cos(f),s=sin(f);
 for(let i=0;i<=96;i++){const u=L.peg*i/96,r=u<L.cyl?L.r:L.r+(L.rt-L.r)*(u-L.cyl)/(L.peg-L.cyl);const y0=u,z0=-L.arm+r;
  const y=LH[0]+y0*c+z0*s,z=-y0*s+z0*c;if(y>=.1445&&y<=.1555){any=true;best=max(best,z);}}
 return any?best-(-L.arm+L.r):null;}
const fRel=(()=>{let lo=0,hi=G.lat.open;for(let i=0;i<44;i++){const m=(lo+hi)/2;if(pegDrop(m)==null)hi=m;else lo=m;}return lo;})();G.fRel=fRel;
const dropRel=pegDrop(fRel);G.dropRel=dropRel;
const gRel=(latchLift(fRel)+G.gr.lost)/G.gr.lift;
const smInv=y=>{let lo=0,hi=1;for(let i=0;i<50;i++){const m=(lo+hi)/2;if(sm(m)<y)lo=m;else hi=m;}return (lo+hi)/2};
// griffe: lifts from 18.2, timed so that the peg leaves the plate at 18.35 exactly
const GA=18.2,GB=18.2+.15/smInv(gRel),GC=18.95,GD=20.6;G.GT=[GA,GB,GC,GD];
export const griffe=t=>ramp(t,GA,GB)*(1-ramp(t,GC,GD));
const latchAngle=t=>latchOf(max(0,griffe(t)*G.gr.lift-G.gr.lost));
const tShut=GC+(GD-GC)*smInv(1-G.gr.lost/G.gr.lift);
G.TA=[tShut+.03,tShut+.16];                          // the stack steps forward when the latch has shut again
export const advance=t=>ramp(t,G.TA[0],G.TA[1]);
// ------------------------------------------------------------------------------------------------ the fall on to the hook
const Z0=G.ZM+dropRel,Z1=ZT-G.HANG;                  // start and end heights of the tablet centre
const fallZ=S=>Z0+(Z1-Z0)*S.fallHook;
const zSnap=(()=>{for(let z=Z1;z<Z1+.03;z+=.0002)if(fingerMin(ZT-z,-.1,.1)>12*RAD)return z-.0002;return Z1;})();G.zSnap=zSnap;
const tSnap=18.35+.35*smInv((Z0-zSnap)/(Z0-Z1));G.tSnap=tSnap;
const fSnap=fingerMin(ZT-zSnap-.0006,-.1,.1);
// finger angle of the hook that is being loaded
export function fingerCatch(S,M){const t=S.t;if(t<18.35||t>=18.8)return 0;const m=M.m,v=S.choice,zb=-.1+C.CUT*m.R[v][0],zt=.1+C.CUT*max(m.V[v][0],m.V[v][1]);
 const f=fingerMin(ZT-fallZ(S),zb,zt);if(t<tSnap)return f;return max(f,fSnap*(1-ramp(t,tSnap,tSnap+.016)));}
// ------------------------------------------------------------------------------------------------ tablets
const CARO=[-5.3,.15],RC=.785,ZC=1.25;
// every tablet: {v,k,p,q,w} w = where it is ('slot','stack','hook','ride','drop')
export function tablets(S,M){const P=S.P,t=S.t,c=S.choice,o=[],cnt={},pt=G.PITCH;
 P.ctx.forEach((id,j)=>{if(id==null)return;const k=cnt[id]||0;cnt[id]=k+1;const a=S.slotAngle(j);o.push({v:id,k,w:'slot',j,p:[CARO[0]+RC*cos(a),CARO[1]+RC*sin(a),ZC],q:Z(a)});});
 const adv=advance(t);
 for(let v=0;v<C.NV;v++){const u=cnt[v]||0;
  for(let k=u;k<G.NC;k++){
   if(v===c&&k===u&&t>=G.TIN){o.push(delivered(S,v,k));continue;}
   let y=G.YT+pt*(k-u);if(v===c&&k>u)y-=pt*adv;
   o.push({v,k,w:'stack',p:[XV(v),y,G.ZM],q:I});}}
 return o;}
G.TIN=GA;
export function delivered(S,v=S.choice,k=0){const t=S.t,x=XV(v);
 if(t<18.35){const d=pegDrop(min(fRel,latchAngle(t)));return {v,k,w:'stack',p:[x,G.YT,G.ZM+d],q:I};}
 if(S.phase==='hook')return {v,k,w:'hook',p:[x,G.YT,fallZ(S)],q:I};
 if(S.phase==='ride'){const p=path(sX(x)+S.chain);return {v,k,w:'ride',p:[p[0],G.YT,p[1]-G.HANG],q:I};}
 if(S.phase==='drop')return {v,k,w:'drop',p:[XS,G.YT,1.65-.40*S.drop],q:I};
 const a=S.slotAngle(S.slotN);return {v,k,w:'slot',j:S.slotN,p:[CARO[0]+RC*cos(a),CARO[1]+RC*sin(a),ZC],q:Z(a)};}
// ------------------------------------------------------------------------------------------------ counter
const gen10=f=>{const q=(f-G.cnt.fc)*TAU;const h=72*RAD;if(q<=-h)return 0;if(q>=h)return 1;const l=sin(PI/10);return clamp(.5+atan2(l*sin(q),1-l*cos(q))/(36*RAD),0,1);};
export const countOf=S=>S.cycle+gen10(S.chain/C.CHAIN);
// carry: a roller on an arm of each dial takes the next dial's ten-slotted star one step while its own dial goes from 9 to 0 ; a disc on the same dial holds the star by its hollow tips the rest of the time.
// The pushed wall of a slot ends in a corner at which the roller's path is tangential when it comes and when it leaves, so the star starts and stops softly and the roller passes out freely.
const CY=G.car=(()=>{const c=.124,rp=.0038,k=54.6*RAD,a=c/2/cos(PI/10),hf=rp*cos(k),rc=a-rp*sin(k);return {c,rp,a,hf,rc,hr:2*rp+.0005-hf,Rt:hypot(rc,hf),eps:atan2(hf,rc),ra:.0637,rl:.0633,rb:.0580};})();
export const carryPsi=ph=>{const y=CY.a*sin(ph),x=CY.c-CY.a*cos(ph),b=atan2(y,x),r=hypot(x,y),d=asin((CY.rp-CY.hf)/r);
 return r*cos(d)<=CY.rc?b+d:b+acos(min(1,(r*r+CY.Rt*CY.Rt-CY.rp*CY.rp)/(2*r*CY.Rt)))-CY.eps;};   // angle of the slot (from the line of centres) for an angle ph of the roller, both within +-18 deg
export const carry=f=>f<=0?0:f>=1?1:clamp((carryPsi((f-.5)*PI/5)+PI/10)/(PI/5),0,1);
export function digits(N){const k=floor(N+1e-12),o=[N];let f=max(0,N-k),m=1;for(let i=1;i<4;i++){m*=10;f=k%m===m-1?carry(f):0;o.push(floor(k/m)+f);}return o;} // unwrapped positions of the four dials
// outline of the star (arms at multiples of 36 deg ; sg=1 turns counter-clockwise on screen)
export function starOutline(sg){const {c,ra,Rt,hf,hr,rb}=CY,o=[],hb=acos((c*c+ra*ra-Rt*Rt)/(2*c*ra));
 for(let k=0;k<10;k++){const A=k*PI/5;for(let j=0;j<=8;j++){const q=A+PI+hb-2*hb*j/8;o.push([c*cos(A)+ra*cos(q),c*sin(A)+ra*sin(q)]);}
  const al=A+PI/10,e=[cos(al),sin(al)],h1=sg>0?hr:hf,h2=sg>0?hf:hr,hh=(h1+h2)/2,md=(h2-h1)/2,P=(u,v)=>o.push([e[0]*u-e[1]*v,e[1]*u+e[0]*v]);
  P(sqrt(Rt*Rt-h1*h1),-h1);for(let j=0;j<=6;j++){const q=-PI/2-PI*j/6;P(rb+hh*cos(q),md+hh*sin(q));}P(sqrt(Rt*Rt-h2*h2),h2);}
 return o;}
export const inPoly=(p,o)=>{let k=false;for(let i=0,j=o.length-1;i<o.length;j=i++){const a=o[i],b=o[j];if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])k=!k;}return k;};
// star's turn (clockwise positive) for the roller at ph : 0 before, pi/5 after the carry
export const starTurn=ph=>ph<=-PI/10?0:ph>=PI/10?PI/5:carryPsi(ph)+PI/10;
// holding disc: radius against the angle from the roller (driver counter-clockwise), cut back where the star's horns pass
export function lockDisc(){const o=starOutline(-1),T=[],F=[];for(let d=-180;d<180;d+=abs(d)<24?1:3)T.push(d);
 for(const d of T){const th=d*RAD;let r=CY.rl;if(abs(d)<24)for(let j=-80;j<=80;j++){const ph=j*.3*RAD,w=th+ph;if(abs(w)>.35)continue;const t=starTurn(ph),cs=cos(t),sn=sin(t);
   for(;r>.0600;r-=.0001){const bad=[[0,0],[.0003,0],[0,.0007],[0,-.0007]].some(([dr,dt])=>{const x=(r+dr)*cos(w)-dt*sin(w)-CY.c,y=(r+dr)*sin(w)+dt*cos(w);return inPoly([x*cs-y*sn,x*sn+y*cs],o)});if(!bad)break;}}
  F.push(r);}
 const cut=F.map((r,i)=>[T[i],r]).filter(e=>e[1]<CY.rl-.0012),lo=cut[0][0],hi=cut[cut.length-1][0],mn=min(...cut.map(e=>e[1]));            // plain relief right across the roller's place
 return T.map((d,i)=>{let r=min(F[max(0,i-1)],F[i],F[min(F.length-1,i+1)]);if(d>=lo&&d<=hi)r=min(r,mn+.0002);return [d*RAD,r];});}
// ------------------------------------------------------------------------------------------------ bell
const HM=G.ham,Q=[K[0]+HM.Q[0],K[1]+HM.Q[1]];HM.W=Q;
export const hamCam=f=>(HM.hc+HM.over)*ramp(f,.03,.43)*(1-ramp(f,.455,.53)); // hammer angle that the cam asks for (camshaft turn f 0..1)
// trip lever in the chute: roller on an arm, pushed by the tablet's left hand edge
const TP=G.trip={P:[-4.664,1.880],n:[.0395,.025],r:.0075,a:[-.044,-.0235],y:.15,wy:.118};
const tripMax=(()=>{ // roller rides on the edge x=XS-.105
 const want=XS-.105-TP.r;let lo=0,hi=.6;for(let i=0;i<40;i++){const e=(lo+hi)/2;if(TP.P[0]+TP.n[0]*cos(e)-TP.n[1]*sin(e)>want)lo=e;else hi=e;}return (lo+hi)/2;})();G.trip.max=tripMax;
export function tripOf(S,M){ // angle of the trip lever
 if(S.phase!=='ride'&&S.phase!=='drop')return 0;const v=S.choice,m=M.m,c=S.phase==='ride'?path(sX(XV(v))+S.chain):[XS,1.65-.40*S.drop+G.HANG];
 const zc=c[1]-G.HANG,x=c[0];if(zc>2.4||abs(x-XS)>1e-6)return 0;
 const zb=zc-.1+C.CUT*m.Q[v][0],zt=zc+.1+C.CUT*m.K[v][0],zr=TP.P[1]+TP.n[1];
 const b=.012;return tripMax*sm((zr+b-zb)/b)*(1-sm((zr-zt+b)/b));}
// catches in the chute: sprung rollers (u = distance from the tablet's mid plane) that stand under the chamfered lower edges of the enamel plates at the very place where core stops the tablet, and are pushed aside as it falls on
const CT=G.cat={x:.0755,u:.0118,r:.0055,pu:.0265,pz:1.690,zr:1.65-.05808};
const LAB=[[.0071,-.0550],[.0085,-.0536],[.0085,.0136],[.0071,.0150]];   // face of the enamel plate from below, with its chamfers
export const catchPen=(th,zt)=>{const a=CT.u-CT.pu,b=CT.zr-CT.pz,u=CT.pu+a*cos(th)-b*sin(th),z=CT.pz+a*sin(th)+b*cos(th)-zt;let d=9;
 for(let i=0;i<3;i++){const p=LAB[i],q=LAB[i+1],x=q[0]-p[0],y=q[1]-p[1],k=clamp(((u-p[0])*x+(z-p[1])*y)/(x*x+y*y),0,1);d=min(d,hypot(u-p[0]-k*x,z-p[1]-k*y));}return CT.r-d;};
export function catchAngle(zt){if(zt==null||abs(zt-CT.zr)>.1||catchPen(0,zt)<=2e-6)return 0;let lo=0,hi=.06;for(let i=0;i<34;i++){const m=(lo+hi)/2;if(catchPen(m,zt)>0)lo=m;else hi=m;}return hi;}
export const tabZ=S=>{if(S.phase==='drop')return 1.65-.40*S.drop;if(S.phase!=='ride')return null;const p=path(sX(XV(S.choice))+S.chain);return abs(p[0]-XS)<1e-6?p[1]-G.HANG:null;};
// time at which the tablet of this cycle trips the hammer
export function tripTime(S,M){const v=S.choice,m=M.m,zr=TP.P[1]+TP.n[1];const zb0=-.1+C.CUT*m.Q[v][0]-G.HANG; // zb = pin height + zb0
 const pin=zr+.006-zb0;return timeAtChain(S.dist-(pin-ZREL));}
export function hammer(S,M){const f=S.chain/C.CHAIN,t=S.t,hc=HM.hc;if(t<18.8)return 0;
 const tt=tripTime(S,M);if(t<tt)return f<.43?hamCam(f):max(hc,hamCam(f));
 const d=(t-tt)/.075;if(d<1)return hc*(1-d*d)-.012*d*d;const e=(t-tt-.075)/.11;if(e<1)return -.012+(.012+.045)*sin(PI*e)*(1-e)+.012*e;return 0;}
// sear: hook that keeps the cocked hammer ; its pin rides up the hook's nose while the cam cocks it, the hook snaps up behind the pin, and the trip wire draws it down again
const arcP=(r,a0,a1,n)=>[...Array(n+1)].map((_,i)=>{const a=(a0+(a1-a0)*i/n)*RAD;return [r*cos(a),r*sin(a)]});
G.searO=[[.0090,-.0060],...arcP(.0108,-34,130,8),[-.0300,-.0020],[-.0600,-.0150],[-.0790,-.0270],[-.0840,-.0290],[-.0948,-.0285],[-.09685,-.0205],[-.0980,-.0200],[-.1060,-.0270],[-.1080,-.0350],[-.1040,-.0405],[-.0850,-.0405],[-.0600,-.0320],[-.0300,-.0210]];
G.hpin={p:[-.10*.0264/.235,-.10*.2335/.235],r:.0040};
const SO=G.searO.map((a,i,A)=>[a,A[(i+1)%A.length]]);
const searGap=(h,e)=>{const q=G.hpin.p,x=Q[0]+q[0]*cos(h)-q[1]*sin(h)-G.sear.P[0],z=Q[1]+q[0]*sin(h)+q[1]*cos(h)-G.sear.P[1],X=x*cos(e)+z*sin(e),Z=-x*sin(e)+z*cos(e);let d=9,ins=false;
 for(const [a,b] of SO){const dx=b[0]-a[0],dz=b[1]-a[1],u=clamp(((X-a[0])*dx+(Z-a[1])*dz)/(dx*dx+dz*dz),0,1);d=min(d,hypot(X-a[0]-u*dx,Z-a[1]-u*dz));if((a[1]>Z)!=(b[1]>Z)&&X<dx*(Z-a[1])/dz+a[0])ins=!ins;}
 return (ins?-d:d)-G.hpin.r;};
const searMin=h=>{if(h<.11||searGap(h,0)>=-1e-4)return 0;let lo=0,hi=.16;for(let i=0;i<24;i++){const m=(lo+hi)/2;if(searGap(h,m)>=-1e-4)hi=m;else lo=m;}return hi;};
export {searGap};
let SNAP=null;
export function sear(S,M){const t=S.t;if(t<18.8)return 0;
 if(!SNAP){let lo=.2,hi=.43;for(let i=0;i<40;i++){const m=(lo+hi)/2;if(hamCam(m)<HM.hc+.0005)lo=m;else hi=m;}SNAP={t:timeAtChain(hi*C.CHAIN),e:searMin(HM.hc-.0006)};}
 const tt=tripTime(S,M);let e=tripOf(S,M);if(t<SNAP.t||t>tt)e=max(e,searMin(hammer(S,M)));else if(t<SNAP.t+.03)e=max(e,SNAP.e*(1-ramp(t,SNAP.t,SNAP.t+.03)));return e;}
// ------------------------------------------------------------------------------------------------ gear phases (tooth angle of wheel b at which it meshes with wheel a standing at angle aa ; d = direction a->b on screen)
export const meshPhase=(aa,Ta,Tb,d)=>{const u=(d-aa)*Ta/TAU;return d+PI-(.5-u)*TAU/Tb;};
const tg1p=meshPhase(0,30,70,0),tg0p=meshPhase(tg1p,70,30,0);
const be0=(SIG-(S4+ZW-ZB))/R58;                      // count wheel angle with the chain at 0
G.csGear=meshPhase(be0,12,84,G.cnt.a);
// carry wheels: 20 tooth, m=.0062
// ------------------------------------------------------------------------------------------------ springs and cords as point lists
const helix=(p,q,r,n,m=10)=>{const o=[],d=[q[0]-p[0],q[1]-p[1],q[2]-p[2]],l=hypot(...d)||1,e=d.map(v=>v/l);let a=abs(e[2])<.9?[0,0,1]:[1,0,0];
 let u=[a[1]*e[2]-a[2]*e[1],a[2]*e[0]-a[0]*e[2],a[0]*e[1]-a[1]*e[0]];const ul=hypot(...u);u=u.map(v=>v/ul);const w=[e[1]*u[2]-e[2]*u[1],e[2]*u[0]-e[0]*u[2],e[0]*u[1]-e[1]*u[0]];
 for(let i=0;i<=n*m;i++){const s=i/(n*m),g=TAU*n*s;o.push([0,1,2].map(j=>p[j]+d[j]*s+r*(cos(g)*u[j]+sin(g)*w[j])));}return o;};
// ------------------------------------------------------------------------------------------------ key action: lever -> tracker wire (pull) -> bell crank -> push link
const KY=G.key,BC=G.bc;
const keyEnd=a=>{const [y,z]=KY.w;return [KY.py+y*cos(a)-z*sin(a),KY.pz+y*sin(a)+z*cos(a)]};          // (y,z) of the wire's lower end
const bcEnd=b=>[BC.py-BC.fa*cos(b),BC.pz-BC.fa*sin(b)];
const wlen=(p,q)=>hypot(BC.wx,q[0]-p[0],q[1]-p[1]);
G.LW=wlen(keyEnd(0),bcEnd(0));
export const keyAngle=s=>asin(KY.throw*s/(KY.py-KY.cy));
export const bellCrank=a=>{if(a<=0)return 0;const p=keyEnd(a);let lo=0,hi=.9;for(let i=0;i<46;i++){const m=(lo+hi)/2;if(wlen(p,bcEnd(m))>G.LW)lo=m;else hi=m;}return (lo+hi)/2};
const aimZ=d=>{const n=hypot(...d),u=d.map(e=>e/n),c=u[2];const k=[-u[1],u[0],0,1+c],m=hypot(...k);return k.map(e=>e/m)};
// D's gate wire draws the selector down by its stirrup ; when D's flap lets the wire go the light selector is brought back by its own spring
const REL=new WeakMap(),pulled=S=>min(G.sel.dy,D.trigger(S.choice,S,D.bailState(S)).gw);
export function gateWire(S,M){const t=S.t;if(S.forced||t<18||t>19.6)return 0;const g=pulled(S);if(t<18.3)return g;let r=REL.get(S.P);
 if(!r){let lo=18.3,hi=19.3;for(let i=0;i<40;i++){const m=(lo+hi)/2;if(pulled(M.state(S.P,m))>.9*G.sel.dy)lo=m;else hi=m;}r={t:hi,a:pulled(M.state(S.P,lo))};REL.set(S.P,r);}
 return t<r.t?g:max(g,r.a*(1-ramp(t,r.t,r.t+.012)));}
// largest angle of the jack: its shank (front face y=.004) lies against one of the three front edges of the griffe's knife ; latch open by f, griffe standing at ga
const KB=[[G.gr.R-.005,.0020],[G.gr.R-.005,.0070],[G.gr.R+.0005,-.0080]];G.gr.kb=KB;
export const jackOn=(f,ga)=>{const [y,z]=G.lat.E,yp=LH[0]+y*cos(f)+z*sin(f),zp=LH[1]-y*sin(f)+z*cos(f);let m=9;
 for(const p of KB){const u=G.gr.Y+p[0]*cos(ga)-p[1]*sin(ga)-yp,w=G.gr.Z+p[0]*sin(ga)+p[1]*cos(ga)-zp;m=min(m,acos(G.jk.body/hypot(u,w))-atan2(-w,u));}return m;};
// jack angle at which its paddle (faces y=-.003, boss -.0034) touches the selector's roller r=.0091, the button r=.004 of the key's push link
const JY=LH[0]+G.lat.E[0],JZ=LH[1]+G.lat.E[1],touch=(y,z,d)=>acos(-d/hypot(y,z))-atan2(-z,y);
export const selPush=sa=>touch(G.sel.py+G.sel.da*sin(sa)-JY,G.sel.pz-G.sel.da*cos(sa)-JZ,.0121);
export const keyPush=(ly,lz)=>{const q=atan2(lz,BC.ll),y=BC.py+ly+BC.ll*cos(q)-JY,z=BC.pz-BC.da+lz-BC.ll*sin(q)-JZ;return max(touch(y+.004*sin(q),z+.004*cos(q),.0034),touch(y-.004*sin(q),z-.004*cos(q),.0034))};
// ================================================================================================ place
export function place(S,out,M){const t=S.t,c=S.choice,tot=total(S),h=G.hk,cyc=S.cycle;
 // ---- tablets
 for(const T of tablets(S,M))if(T.k<G.NC)out.node(`E.tab.${T.v}.${T.k}`,T.p,T.q);
 // ---- chain : link i between joints i and i+1
 const J=[];for(let j=0;j<=G.NL;j++)J.push(path(SIG+P*j+tot));
 for(let i=0;i<G.NL;i++){const a=J[i],b=J[i+1];out.node('E.ln.'+i,[(a[0]+b[0])/2,G.YC,(a[1]+b[1])/2],Y(-atan2(b[1]-a[1],b[0]-a[0])));}
 const hot=t>=18.35&&t<18.8?hookAt(c,cyc):-1;
 for(let k=0;k<G.NH;k++){const p=J[7*k],f=k===hot?fingerCatch(S,M):fingerAt(SIG+.22*k+tot);
  out.node('E.hk.'+k,[p[0],G.YC,p[1]]);out.node('E.fg.'+k,[p[0],h.HY,p[1]+h.HZ],X(f));}
 // ---- sprockets
 const s0=SIG+tot;
 out.node('E.spA',[cA[0],G.YC,cA[1]],fv(PI/2+(s0-S1)/R40));
 const bB=-(s0-S3)/R40;out.node('E.spB',[cB[0],G.YC,cB[1]],fv(bB));
 out.node('E.spC',[cC[0],G.YC,cC[1]],fv(PI-(s0-S5)/R50));
 out.node('E.spD',[cD[0],G.YC,cD[1]],fv(PI/2-(s0-S7)/R50));
 const bE=(s0-(S4+ZW-ZB))/R58;out.node('E.spE',[cE[0],G.YC,cE[1]],fv(bE));
 // ---- transfer train (input at the right, same sense and speed as the sprocket)
 const w=-tot/R40,tx=G.tg.x,m50=50*G.tg.m;
 out.node('E.tg2',[cB[0],0,ZB],fv(w));out.node('E.tg1',[cB[0]+m50,0,ZB],fv(tg1p-w*30/70));out.node('E.tg0',[tx,0,ZB],fv(tg0p+w));
 // ---- camshaft, counter
 const th=-TAU*tot/C.CHAIN;out.node('E.cs',[K[0],0,K[1]],fv(th));
 const N=digits(countOf(S));N.forEach((n,i)=>out.node('E.dial.'+i,[G.dial[i][0],0,G.dial[i][1]],fv((i%2?-1:1)*36*RAD*n)));
 // ---- bell
 const hm=hammer(S,M),tr=tripOf(S,M),se=sear(S,M);
 out.node('E.ham',[Q[0],0,Q[1]],fv(hm));out.node('E.trip',[TP.P[0],TP.y,TP.P[1]],fv(tr));
 out.node('E.sear',[G.sear.P[0],0,G.sear.P[1]],fv(se));
 {const a=catchAngle(tabZ(S));for(let k=0;k<4;k++){const back=k>1;out.node('E.cat.'+k,[XS+(k%2?1:-1)*CT.x,G.YT+(back?1:-1)*CT.pu,CT.pz],back?qm(X(a),Z(PI)):X(-a));}}
 {const R=(p,a,e)=>[p[0]+a[0]*cos(e)-a[1]*sin(e),p[1]+a[0]*sin(e)+a[1]*cos(e)];const a=R(TP.P,TP.a,tr),b=R(G.sear.P,G.sear.a,tr);out.cord('E.tripw',[[a[0],TP.wy,a[1]],[b[0],TP.wy,b[1]]],.0012,'steel');}
 // ---- griffe
 const g=griffe(t),gr=G.gr,ga=asin((gr.z0-gr.Z+gr.lift*g)/gr.R);
 out.node('E.grf',[0,gr.Y,gr.Z],X(ga));
 const cz=gr.crank*sin(ga),cy=gr.Y+gr.crank*cos(ga),bm=asin(clamp(cz/hypot(gr.py-cy,cz||1e-9),-1,1));
 out.node('E.gbm',[gr.Xb,gr.py,gr.pz],X(-bm));const rz=-(gr.ry-gr.py)*tan(bm);
 out.node('E.gpr',[0,0,rz]);out.node('E.gcam',[gr.Xb,.70,.55],X(S.s1));
 // ---- per column
 const sel=S.forced?S.key:0,trg=gateWire(S,M),lf=latchAngle(t);
 const cnt={};S.P.ctx.forEach(id=>cnt[id]=(cnt[id]||0)+1);
 const adv=advance(t),L=G.lat,kz=G.key,bc=G.bc,sl=G.sel;
 for(let v=0;v<C.NV;v++){const x=XV(v),on=v===c,f=on&&lf>1e-7?lf:0,ks=on?sel:0,ts=on?trg:0;
  out.node('E.lat.'+v,[x,LH[0],LH[1]],X(-f));
  // key -> wire -> bell crank -> push link
  const ka=keyAngle(ks),ba=bellCrank(ka),p0=keyEnd(ka),p1=bcEnd(ba);
  out.node('E.key.'+v,[x,kz.py,kz.pz],X(ka));out.node('E.kt.'+v,[x,kz.py,kz.pz],X(ka));
  out.node('E.wr.'+v,[x,p0[0],p0[1]],aimZ([BC.wx,p1[0]-p0[0],p1[1]-p0[1]]));
  out.node('E.bc.'+v,[x,bc.py,bc.pz],X(ba));
  const ly=bc.da*sin(ba),lz=bc.da*(1-cos(ba));out.node('E.lk.'+v,[x,bc.py+ly,bc.pz-bc.da+lz],X(-atan2(lz,bc.ll)));
  // D's wire -> selector
  const dn=ts,sa=asin(dn/sl.fa);out.node('E.sel.'+v,[x,sl.py,sl.pz],X(sa));out.node('E.tl.'+v,[x+.05,sl.wy,sl.z0-dn],aimZ([0,sl.py-sl.fa*cos(sa)-sl.wy,sl.pz-sl.fa*sin(sa)-sl.z0+dn]));
  // jack : swung back by whichever pushes, kept over the griffe by its load
  const jt=jackOn(f,ga),push=clamp(max(keyPush(ly,lz),selPush(sa)),0,jt),ju=f>0?jt:on&&t>GA?max(push,jt*clamp(g*gr.lift/gr.lost,0,1)):push;
  const ey=L.E[0]*cos(f)+L.E[1]*sin(f),ez=-L.E[0]*sin(f)+L.E[1]*cos(f);
  out.node('E.jk.'+v,[x,LH[0]+ey,LH[1]+ez],X(ju));
  // pusher, barrel, escapement
  const u=cnt[v]||0,tr2=G.PITCH*(u+(on?adv:0));
  out.node('E.car.'+v,[x,G.YT+G.PITCH*11+.0103-tr2,G.rod.z]);
  out.node('E.drm.'+v,[x+G.drm.x,G.drm.y,G.drm.z],X(-tr2/G.drm.r));
  {const yb=G.YT+G.PITCH*11+.0103-tr2+.012;out.cord('E.rib.'+v,[[x+G.drm.x,G.drm.y,G.drm.z-G.drm.r],[x+G.drm.x,yb,G.drm.z-G.drm.r]],.0011,'blued');}
  out.node('E.prd.'+v,[x,L.up*sin(f),L.up*(cos(f)-1)]);out.node('E.dog.'+v,[x,G.dog.y,G.dog.z],X(-f)); // parallel crank
 }
}
// sear geometry needs the trip wire direction: both arms stand square to it
{const a=[TP.P[0]+TP.a[0],TP.P[1]+TP.a[1]],P0=[-5.150,2.905];const r=.0499;// tail end so that the wire is tangent to both arms
 let best=null;for(let i=0;i<720;i++){const e=i*.5*RAD,b=[P0[0]+r*cos(e),P0[1]+r*sin(e)];const d=[b[0]-a[0],b[1]-a[1]],n=hypot(...d);const q=abs((d[0]*cos(e)+d[1]*sin(e))/n);const ccw=(-sin(e)*d[0]+cos(e)*d[1])/n;if(ccw<0&&(!best||q<best.q))best={q,e,b};}
 G.sear={P:P0,a:[r*cos(best.e),r*sin(best.e)]};}
// ------------------------------------------------------------------------------------------------ tables for st_E.py
export function geo(){
 // griffe cam: radius against programme angle (follower a chisel straight above S1)
 const gr=G.gr,N=720,gcam=[];const rod=t=>{const ga=asin((gr.z0-gr.Z+gr.lift*griffe(t))/gr.R),cz=gr.crank*sin(ga),cy=gr.Y+gr.crank*cos(ga);return -(gr.ry-gr.py)*tan(asin(cz/hypot(gr.py-cy,cz)));};
 for(let k=0;k<N;k++){const b=TAU*k/N,t=mod((PI/2-b)/TAU*24,24);gcam.push([b,rod(t)]);}
 // hammer cam: pitch curve by inversion
 const hp=[];for(let k=0;k<360;k++){const f=k/360,e=hamCam(f)-.010*(hamCam(f)<=0?1:0),p=HM.roll,x=HM.Q[0]+p[0]*cos(e)-p[1]*sin(e),z=HM.Q[1]+p[0]*sin(e)+p[1]*cos(e);const a=TAU*f;hp.push([x*cos(a)-z*sin(a),x*sin(a)+z*cos(a)]);} // the shaft has turned -a : bring back by +a
 // stripper and cocking cams: path of the tail button (y, z relative to the pin's z0)
 const h=G.hk,tail=f=>rotF([h.ty,h.tz],f);const strip=[],cock=[];
 for(let i=0;i<=40;i++){const d=h.d0-.03+(h.d1+.012-h.d0+.03)*i/40,f=h.open*sm((d-h.d0)/(h.d1-h.d0)),q=tail(f);strip.push([q[0],ZREL-d+q[1]]);}
 for(let i=0;i<=40;i++){const z=h.zc0-.03+(dCock+.06)*i/40,f=h.open*(1-sm((z-h.zc0)/dCock)),q=tail(f);cock.push([q[0],z+q[1]]);}
 return {G,XV:[...Array(24)].map((_,v)=>XV(v)),star:[starOutline(1),starOutline(-1)],lock:lockDisc(),gcam,hamPitch:hp,strip,cock,NOSE,SIG,sRel,phases:{tg1p,tg0p,be0}};}
