// st_K.js: motion of the card desk, hand crank, control stand and steam engine.
// S.cards=[{u,v,h,r}] places of the six cards (r: how far turned over about the long side, PI = face down), S.piles=[left,right] heights, S.flap 0..1 open, S.eng = angle of the crank shaft, S.hand = angle of the hand crank, S.count, S.lever 0..1, S.gov 0..1 (how far the balls fly out)
import {DESK,onDesk,FLAP,HCR,STAND,ENG,X0,XR,Y0,TAU,qx,qy,qz,qm,clamp,mix,local,gz,FS} from './W_geo.js';
const qd=qx(DESK.tilt),C=Math.SQRT1_2,toX=[0,C,0,C],toY=[-C,0,0,C],toMY=[C,0,0,C],toMX=[0,-C,0,C];      // turn a part's z axis to +x, +y, -y, -x
const ST={vc:0.18660,al:0.36961,p0:[-0.17000,1.00765]};                                                       // place of the counter's window on the stand (from st_K.py)
export function place(S,o){
  for(let k=0;k<6;k++){const c=S.cards[k];o.node(`K.card.${k}`,onDesk(c.u,c.v||0,c.h),c.r?qm(qd,qx(c.r)):qd)}
  o.node('K.pl',onDesk(-DESK.pitch,0,S.piles[0]),qd);o.node('K.pr',onDesk(DESK.pitch,0,S.piles[1]),qd);
  o.node('K.flap',onDesk((FLAP.u0+FLAP.u1)/2,FLAP.v1+.006,.0175),qm(qd,qx(S.flap*2.75)));
  // hand crank: on a short shaft along y, bevel gears to the first feed shaft
  const z=HCR.z;o.node('K.crank',[HCR.x,HCR.y,z],qm(toMY,qz(S.hand)));o.node('K.hb0',[HCR.x,Y0,z],qm(toY,qz(-S.hand)));o.node('K.hb1',[HCR.x,Y0,z],qm(toMX,qz(S.hand+Math.PI/20)));
  // counter
  const F={x:STAND.x,y:STAND.y,yaw:STAND.yaw},qs=qz(STAND.yaw),ca=Math.cos(ST.al),sa=Math.sin(ST.al);let n=Math.max(0,S.count);
  for(let d=0;d<4;d++){const p=Math.pow(10,d),w=n/p;let t=d===0?w%10:Math.floor(w)%10;if(d>0){const low=(n%p)/p*p;if(low>p-1)t+=low-(p-1)}                                            // a wheel moves on while the one to its right goes from 9 to 0
    const u=(1.5-d)*STAND.dw,y=ST.p0[0]+ST.vc*ca-sa*(-STAND.dr+.0005),zz=ST.p0[1]+ST.vc*sa+ca*(-STAND.dr+.0005);o.node(`K.n.${d}`,local(F,u,y,zz),qm(qs,qx(ST.al-t*Math.PI/5)))}
  o.node('K.lev',local(F,.334,0,STAND.z-.02),qm(qs,qx(mix(.72,-.62,S.lever))));
  // engine
  const a=S.eng,E=ENG,xp=E.x+E.r*Math.cos(a),zp=E.z+E.r*Math.sin(a),be=Math.asin(E.r*Math.sin(a)/E.l),xh=xp-E.l*Math.cos(be);
  o.node('K.shaft',[E.x,E.y,E.z],qy(-a));o.node('K.cross',[xh,E.y,E.z]);o.node('K.rod',[xh,E.y,E.z],qy(-be));
  const ex=E.x+E.ecc*Math.cos(a+2),ez=E.z+E.ecc*Math.sin(a+2),vz=E.z+.158,L=.80,ga=Math.asin((vz-ez)/L),xv=ex-L*Math.cos(ga);
  o.node('K.ecc',[ex,E.ye,ez],qy(ga));o.node('K.valve',[xv,E.ye,vz]);
  o.node('K.bv0',[E.x,Y0,E.z],qm(toY,qz(-a)));o.node('K.bv1',[E.x,Y0,E.z],qm(toX,qz(a+Math.PI/20)));o.node('K.line',[3.0,Y0,E.z],qx(a));
  // governor: cord from the crank shaft, bevel gears, two balls on arms, sleeve
  const gp=[E.gx,E.gy,E.gz],b=a,t=mix(.42,1.05,S.gov),rt=.030,La=.185,Lu=.078,Ls=.105,zt=E.gz+.426,qb=qz(b);
  o.node('K.gb1',gp,qm(toY,qz(-b)));o.node('K.gb0',gp,qm(qx(Math.PI),qz(-b+Math.PI/14)));o.node('K.gs',gp,qb);
  const cx=Math.cos(b),sx=Math.sin(b),rk=rt+Lu*Math.sin(t),zk=zt-Lu*Math.cos(t),dz=Math.sqrt(Math.max(0,Ls*Ls-(rk-rt)*(rk-rt))),zs=zk-dz,te=Math.atan2(rk-rt,dz);
  for(const s of[0,1]){const q=s?qz(b+Math.PI):qb,m=s?-1:1;o.node(`K.ga${s}`,[gp[0]+m*rt*cx,gp[1]+m*rt*sx,zt],qm(q,qy(-t)));o.node(`K.gl${s}`,[gp[0]+m*rt*cx,gp[1]+m*rt*sx,zs],qm(q,qy(te)))}
  o.node('K.gc',[gp[0],gp[1],zs-.032],qb);
  {const p=[],y=E.gy-.109,r=E.pr+.002,x0=E.x,z0=E.z,x1=E.gx,z1=E.gz,d=Math.atan2(z1-z0,x1-x0),N=12;for(let i=0;i<=N;i++){const q=d-Math.PI/2-Math.PI*i/N;p.push([x0+r*Math.cos(q),y,z0+r*Math.sin(q)])}for(let i=0;i<=N;i++){const q=d+Math.PI/2-Math.PI*i/N;p.push([x1+r*Math.cos(q),y,z1+r*Math.sin(q)])}p.push(p[0].slice());o.cord('K.gcord',p,.0035,'cream')}
  o.node('K.sv',[(E.cx0+E.cx1)/2-.05,E.y+.25-.095,E.z+.02],qm(toMY,qz(S.lever*5)));
}
