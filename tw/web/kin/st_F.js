// st_F.js : station F, THE DRIVE. Places every moving node from F_kin.js.
import * as K from './F_kin.js';
import {NODES} from './F_nodes.js';
import {qa,qm,X,Y,Z,I,rot,add,sub,mul,cordPath} from './u.js';
import * as D from './st_D.js';                        // only for the true travel of the full stop's gate wire
const {ARB,FR,LAY:L,TAU,PI,GOV,BRK,BAIL,QA,TAP,STP}=K;
const gateWire=S=>{try{return D.trigger(6,S,D.bailState(S)).gw}catch(e){return S.forced||S.choice!==6?0:.011*S.trig}};
const ROT=Object.keys(ARB).filter(a=>!['RG','PL'].includes(a));
const QXZ=X(PI/2);                                   // front-view drawing plane
const aim=(d,ref)=>{const z=K.norm(d);let x=K.norm(sub(ref,mul(z,K.dot(ref,z))));return K.qFrame(x,K.cross(z,x),z);};
// links alternate by 90 degrees and lie at 45 degrees to the groove
const ROLL=[PI/4,-PI/4];
export function place(S,out,M){
 const th=K.angles(S);
 const Q={};for(const a of ROT)out.node('F.'+a,ARB[a].p,Q[a]=qm(FR[ARB[a].ax].q,Z(th[a])));
 for(const [n,a,o,q] of NODES)out.node(n,add(ARB[a].p,rot(Q[a],o)),qm(Q[a],q));
 // planets
 for(let k=0;k<3;k++){const {g,a}=K.planetAng(th.CA,k),R=(18+27)*.0055/2,d=K.dirOf('y',g);out.node('F.PL'+k,add(ARB.PL.p,mul(d,R)),qm(FR.y.q,Z(a+K.PH.PL)));}
 // weight, guide rollers, chain
 {const c=K.chainState(S);out.node('F.W',[L.WX,L.WY,c.zW]);
  [[-1,1],[1,1],[-1,-1],[1,-1]].forEach(([sx,sz],i)=>{out.node('F.gr'+i,[L.WX+sx*.235,L.WY,c.zW+sz*.557],qm(FR.y.q,Z(sx*c.zW/.018)));});
  for(let i=0;i<L.NCH;i++){const s=(i+.5)*L.PCH,h=L.PCH/2,a=K.chainPt(c,Math.max(0,s-h)),b=K.chainPt(c,s+h),m=K.chainPt(c,s);
   const t=K.norm(sub(b.p,a.p)),n=K.norm(sub(m.n,mul(t,K.dot(m.n,t)))),w=K.cross(t,n);const r=ROLL[i%2],y=add(mul(n,Math.cos(r)),mul(w,Math.sin(r)));
   out.node('F.ch'+i,mul(add(a.p,b.p),.5),K.qFrame(t,y,K.cross(t,y)));}}
 // governor
 {const g=GOV,sp=K.speedOf(S),G=K.govState(sp),sg=th.GS;
  for(let i=0;i<2;i++){const b=sg+i*PI,ca=Math.cos(b),sa=Math.sin(b);const pv=[g.x+g.e*ca,g.y+g.e*sa,g.zT];out.node('F.gA'+i,pv,qm(Z(b),Y(-G.psi)));
   const J=[g.x+(g.e+g.Lb*Math.sin(G.psi))*ca,g.y+(g.e+g.Lb*Math.sin(G.psi))*sa,g.zT-g.Lb*Math.cos(G.psi)];out.node('F.gL'+i,J,qm(Z(b),Y(G.psi)));}
  out.node('F.gSl',[g.x,g.y,G.zS],Z(sg));
  out.node('F.gLv',[g.H[0],g.y,g.zH],Y(-G.a));
  const u=[G.U[0],g.y,G.U[1]],v=[G.V[0],g.y,G.V[1]],d=sub(u,v),q=aim(d,[1,0,0]);out.node('F.gRu',u,q);out.node('F.gRl',v,q);
  out.node('F.gSh',[g.SP[0],g.y,g.SP[1]],qm(Y(-(g.pinA-G.eta)),X(PI)));
  // spring in the rod box
  {const n=K.norm(d),Ld=Math.hypot(...d),s0=g.rodL-.30+.017,s1=Ld-.30+.070-.002;const e1=[0,1,0],e2=K.cross(n,e1),pts=[];const N=72;for(let i=0;i<=N;i++){const a=i/N*TAU*6,s=s0+(s1-s0)*i/N;pts.push(add(add(v,mul(n,s)),add(mul(e1,.0088*Math.cos(a)),mul(e2,.0088*Math.sin(a)))));}out.cord('F.gSp',pts,.0011,'blued');}
  // joint of the belt
  {const D=L.zGov-L.A4[1],r1=.075,r2=.05,al=Math.asin((r1-r2)/D),sl=Math.sqrt(D*D-(r1-r2)**2),a1=r1*(PI+2*al),a2=r2*(PI-2*al),tot=2*sl+a1+a2;let s=K.mod1(r1*(-th.A4)*-1*-1+.2,tot); // belt runs with the pulley
   s=K.mod1(r1*S.s0+.2,tot);const x=g.x;let p,t; // right side goes up (pulley counter-clockwise seen from the front)
   const ca=Math.cos(al),sa=Math.sin(al);
   if(s<sl){const A=[x+r1*ca,L.A4[1]+r1*sa],B=[x+r2*ca,L.zGov+r2*sa];p=[A[0]+(B[0]-A[0])*s/sl,A[1]+(B[1]-A[1])*s/sl];t=al;}
   else if((s-=sl)<a2){t=al+s/r2;p=[x+r2*Math.cos(t),L.zGov+r2*Math.sin(t)];}
   else if((s-=a2)<sl){const A=[x-r2*ca,L.zGov+r2*sa],B=[x-r1*ca,L.A4[1]+r1*sa];p=[A[0]+(B[0]-A[0])*s/sl,A[1]+(B[1]-A[1])*s/sl];t=PI-al;}
   else{s-=sl;t=PI-al+s/r1;p=[x+r1*Math.cos(t),L.A4[1]+r1*Math.sin(t)];}
   // local z = outward normal (angle t), local x along the belt
   const nz=[Math.cos(t),0,Math.sin(t)],nx=[-Math.sin(t),0,Math.cos(t)];out.node('F.gBc',[p[0],.010,p[1]],K.qFrame(nx,K.cross(nz,nx),nz));}}
 // main brake and starting lever
 {const b=BRK,r=K.brakeState(K.brakeOf(S)),y=L.yFly;out.node('F.bLv',[b.B[0],y,b.B[1]],Y(-r.chi));
  const D=r.D,Kk=r.K;out.node('F.bLk',[D[0],y,D[1]],Y(-Math.atan2(Kk[1]-D[1],Kk[0]-D[0])));
  out.node('F.sLv',[b.Q[0],y-.040,b.Q[1]],Y(r.l));}
 // automatic stop : gate wire of the full stop -> bell crank -> wire -> rocker -> pawl of the starting lever ; detent lever on the stop disc
 {const s=STP,b=BRK,br=K.brakeOf(S),l=b.run+(b.stop-b.run)*br,gw=gateWire(S),q=K.stopState(l,gw),yR=-.180;
  out.node('F.asC',[s.gx,s.gy,s.zB+.0022-gw]);out.node('F.asB',[s.xB,s.yW,s.zB],Y(-q.th));
  const tip=[s.xB-s.lB*Math.sin(q.th),s.yW,s.zB+s.lB*Math.cos(q.th)],pull=s.lB*Math.sin(q.th);
  out.node('F.asP',[s.PU[0],s.yW,s.PU[1]],Y(-pull/s.rP));out.node('F.sRk',[s.xR,s.yR,s.zR],X(q.om));
  const rear=[s.xR,s.yR+s.ra*Math.cos(q.om),s.zR+s.ra*Math.sin(q.om)],pts=[tip];for(const x of s.eyes)pts.push([x,s.yW,s.zW]);for(let i=0;i<=10;i++){const a=PI/2*(1-i/10);pts.push([s.PU[0]+s.rP*Math.cos(a),s.yW,s.PU[1]+s.rP*Math.sin(a)]);}pts.push([rear[0],rear[1],rear[2]+.012]);out.cord('F.asW',pts,.0015,'steel');
  out.node('F.sPw',[s.P[0],s.yP,s.P[1]],Y(q.f));out.node('F.dLv',[s.V[0],-.192,s.V[1]],Y(-q.a));
  const tu=S.P.stop?Math.max(0,S.t-18.24):0;out.node('F.dRl',[q.C[0],s.y,q.C[1]],qm(FR.y.q,Z(TAU*tu/24*s.Rd/s.rho)));
  out.node('F.dRd',[q.w[0],yR,q.w[1]],Y(-Math.atan2(q.Q[1]-q.w[1],q.Q[0]-q.w[0])));}
 // Oldham disc
 {const o=K.oldham(th.S0a);out.node('F.OLD',o.p,qm(FR.x.q,Z(o.a)));}
 // Hooke joints of the chain shaft
 {const h=K.hooke(th.V2a);out.node('F.HK1',h.p0,h.qs);out.node('F.HK2',h.p1,h.qs);out.node('F.V2m',h.p0,h.qm);}
 // tick cams : riser and pusher tappets
 for(const [n,x,f] of [['rise',L.xRise,K.riseD],['seat',L.xSeat,K.seatD]]){const d=f(S.t);out.node('F.t'+n,[x,TAP.y0-d,L.Z1],I);out.node('F.t'+n+'R',[x,TAP.y0+TAP.len-d,L.Z1],qm(FR.x.q,Z(-th.TS*(TAP.rb+.02)/TAP.rho)));}
 // bail lever, link, rod (forced cycles: the prop holds the rod up, the roller leaves the valley of the cam)
 {const B=BAIL,d=K.bailD(S.bailCam),r=K.bailState(d);out.node('F.bL',[L.xBail,B.P[0],B.P[1]],X(r.f));const W=48*B.rho/B.rD,t0=18.125-W/2,s1=S.forced&&S.t>t0&&S.t<t0+W?th.S1-(S.t-t0)*Math.PI/12:th.S1;/* propped up in forced cycles: the roller stands still (it loses exactly two turns) */out.node('F.bR',[L.xBC,r.R[0],r.R[1]],qm(FR.x.q,Z(-s1*B.rD/B.rho)));
  out.node('F.bK',[L.xBail,r.E[0],r.E[1]],X(-Math.atan2(L.Y1-r.E[0],r.zF-r.E[1])));out.node('F.bRod',[L.xBail,L.Y1,r.zF],I);}
 // question / answer lever and prop
 {const q=QA,s=K.qaState(K.qaOf(S));out.node('F.qL',[q.x,q.y,q.z],X(-s.l));out.node('F.qP',add([q.x,q.y,q.z],rot(X(-s.l),[0,0,s.rr])),X(-s.l));out.node('F.qR',[q.x,q.y+s.dy,q.z+q.h],I);out.node('F.qK',[q.x,q.ry,q.rz],X(s.rk));out.node('F.qB',[q.x,L.Y1-q.bm+s.bolt,q.zb],I);}
}
