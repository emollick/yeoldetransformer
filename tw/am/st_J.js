// st_J.js: motion of the two boards. S.pen = {x,z} in 0..1 of the sheet; S.fact[k] = angle of block k in thirds of a turn (0 YES, 1 NO, 2 PERHAPS); S.lit[k] = 1 when the model answers fact k as the board says.
// Everything above the sheet follows the pen: cord, drum, gears, spiral cam, rack, camshaft, push rods, numbers.
import {REC,FACT,PPX as P,ppOf,local,qx,qy,qz,qm,mix,ss} from './W_geo.js';
const PI=Math.PI,qr=qz(REC.yaw),qf=qz(FACT.yaw),AT=[],LP=[],LB=[],XN=[...Array(P.n).keys()].map(i=>P.x0+P.pitch*i);
for(let k=0;k<56;k++){const r=k/7|0,c=k%7,x=FACT.x0+c*FACT.dx,z=FACT.z0-r*FACT.dz;AT.push(local(FACT,x-.012,FACT.ax,z));LP.push(local(FACT,x+FACT.lamp,0,z));LB.push(local(FACT,x+FACT.lamp,.05,z))}
export const factAt=k=>AT[k];
// wheel b in mesh with wheel a: angles against the clock, seen from the front; d = direction from a to b
const mesh=(a,Ta,Tb,d)=>d+PI-(.5-(d-a)*Ta/(2*PI))*2*PI/Tb;
const dI=Math.atan2(P.I[1]-P.dr.z,P.I[0]-P.dr.x),dG=Math.atan2(P.G[1]-P.I[1],P.G[0]-P.I[0]);
const face=a=>qm(qr,qy(-a)),R=(x,y,z)=>local(REC,x,y,z),arc=(L,x,z,r,a0,a1,n,y)=>{for(let i=0;i<=n;i++){const a=a0+(a1-a0)*i/n;L.push(R(x+r*Math.cos(a),y,z+r*Math.sin(a)))}};
// how far number n (1..24; 25 = OVER 24) is held up at perplexity p: 1 upright, 0 fallen
export const held=(n,p)=>n===1?1:ss(n-.5-P.ramp,n-.5+P.ramp,p);
export const numberAt=(i,up=.06)=>local(REC,XN[i],P.hy-.01,P.hz+up);
export function place(S,o){
  const x=mix(REC.px0,REC.px1,S.pen.x),z=mix(REC.pz0,REC.pz1,S.pen.z),loss=mix(REC.l0,REC.l1,S.pen.z),out=2*(REC.pz1-z)/P.dr.r; // out: turn of the drum since the pen stood at the top
  o.node('J.beam',local(REC,x,REC.pen,REC.pz0),qr);o.node('J.pen',local(REC,x,REC.pen,z),qr);
  o.node('J.ls',local(REC,REC.px0-.06,REC.pen+.016,REC.pz0-.103),qm(qr,qx((x-REC.px0)/.016*2*PI)));
  // the cord: from its post on the right over a pulley on the beam, round the pulley on the pen, over the second pulley and on to the drum
  const b=P.bp,s=P.sp,zb=P.cz-b.r,zs=z+s.dz,D=P.dr,L=[R(P.ax,P.cy,P.cz)];
  arc(L,x+b.dx,zb,b.r,PI/2,PI,6,P.cy);arc(L,x,zs,s.r,0,-PI,10,P.cy);arc(L,x-b.dx,zb,b.r,0,PI/2,6,P.cy);
  const left=D.n0+(2*(REC.pz1-REC.pz0)/D.r-out)/(2*PI),n=Math.max(4,Math.round(left*20)),ya=P.cy+.0115;                             // turns of cord still on the drum
  for(let i=0;i<=n;i++){const t=left*i/n,a=PI/2+t*2*PI;L.push(R(D.x+D.r*Math.cos(a),ya-(left-t)*D.p,D.z+D.r*Math.sin(a)))}o.cord('J.cord',L,.0016,'cream');
  {const q=(z-REC.pz0)/b.r;o.node('J.b.0',R(x+b.dx,P.cy,zb),face(x/b.r));o.node('J.b.1',R(x-b.dx,P.cy,zb),face(x/b.r+2*q));o.node('J.b.2',R(x,P.cy,zs),face(-(x+(z-REC.pz0))/s.r))}
  const aD=-out,aI=mesh(aD,P.T[0],P.T[1],dI),aG=mesh(aI,P.T[1],P.T[2],dG);
  o.node('J.dr',R(D.x,0,D.z),face(aD));o.node('J.id',R(P.I[0],0,P.I[1]),face(aI));o.node('J.sn',R(P.G[0],0,P.G[1]),face(aG));o.node('J.sc',R(P.G[0],0,P.G[1]),face(-P.turn*(P.lmax-loss)));
  // the spiral cam lifts the roller to e^loss; the rack turns the camshaft, one step for each word
  const p=ppOf(Math.max(0,loss)),cs=P.cs;o.node('J.ra',R(P.G[0],0,P.G[1]+P.f0+P.k*(p-1)),qr);o.node('J.cs',R(0,cs.y,cs.z),qm(qr,qx(-(p-1)*P.step)));
  for(let i=0;i<P.n;i++){const h=held(i+1,p);o.node(`J.r.${i}`,R(XN[i],cs.y,cs.z+mix(cs.lo,cs.hi,h)),qr);o.node(`J.n.${i}`,R(XN[i],P.hy,P.hz),qm(qr,qx(-P.fall*(1-h))))}
  for(let k=0;k<56;k++){o.node(`J.f.${k}`,AT[k],qm(qf,qx(-S.fact[k]*2*PI/3)));const on=S.lit[k]>.5;o.node(`J.on.${k}`,on?LP[k]:LB[k],qf);o.node(`J.of.${k}`,on?LB[k]:LP[k],qf)}
}
