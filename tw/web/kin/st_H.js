// st_H.js: motion of the training engine's bed. S.p = the 732 numbers as they stand, S.g = the corrections as the drums show them (-1..1), S.feed = angle of the feed shafts
import {BANK,SX,BX,BDY,BDZ,HU,CAPZ,LEAD,gy,gz,XL,XR,GT,FS,DISC,ROLL,GA,X0,gearsOf,dialX,dialY,colX,qx,qz,qm,clamp} from './W_geo.js';
const TAU=2*Math.PI,Q0=[.5,.5,.5,.5],GEARS=gearsOf(),CELL=[];
for(const B of BANK)for(let c=0;c<B.n;c++)for(let r=0;r<B.rows;r++){const i=B.par(c,r),g=B.g0+r,x=B.x(c);CELL.push({i,x:x+SX,y:gy(g),z:gz(g),bx:x+BX,front:r===0&&B.id!=='A',c:`H.c.${i}`,d:`H.d.${i}`,sp:`H.sp.${i}`,ro:`H.ro.${i}`,ar:`H.ar.${i}`,li:`H.li.${i}`})}
export const cells=CELL;export const cellOf=[];for(const c of CELL)cellOf[c.i]=c;
const gl=GEARS.map(g=>[`H.gL.${g.nm}`,`H.gR.${g.nm}`,g]);const row0={B:GEARS.find(g=>g.nm==='B0'),C:GEARS.find(g=>g.nm==='C0')};
const dX=[...Array(8).keys()].map(dialX),dY=[...Array(12).keys()].map(dialY),qs=qx(GA);
const DRUM=123*Math.PI/180,P=[0,0,0],Q=[0,0,0,1];
export const headZ=(c,v)=>c.z+CAPZ+HU*v;
export function place(S,o){
  const p=S.p,g=S.g;
  for(const c of CELL){
    const v=clamp(p[c.i],-1.12,1.12),h=CAPZ+HU*v,a=((HU*v/LEAD+c.i*.618)%1)*TAU;                    // a right-hand thread: turning left raises it
    P[0]=c.x;P[1]=c.y;P[2]=c.z+h;Q[0]=Q[1]=0;Q[2]=Math.sin(a/2);Q[3]=Math.cos(a/2);o.node(c.c,P,Q);
    const w=clamp(g[c.i],-1,1),t=-w*DRUM/2;P[0]=c.bx;P[1]=c.y+BDY;P[2]=c.z+BDZ;Q[0]=Math.sin(t);Q[3]=Math.cos(t);Q[2]=0;o.node(c.d,P,Q);
    if(c.front){const off=w*ROLL.max,zr=c.z+DISC.dz+off;P[0]=c.x;P[1]=c.y;P[2]=c.z;Q[0]=0;Q[2]=Math.sin(a/2);Q[3]=Math.cos(a/2);o.node(c.sp,P,Q);P[2]=zr;o.node(c.ro,P,Q);
      o.node(c.li,P,[0,0,0,1]);P[1]=c.y+BDY;P[2]=c.z+BDZ;o.node(c.ar,P,qx(Math.asin(clamp(off/.046,-.95,.95))))}
  }
  for(const [l,r,e] of gl){const a=e.ang+S.feed*e.dir*GT/e.T,q=qm(qx(a),Q0);P[1]=e.y;P[2]=e.z;P[0]=XL-.062;o.node(l,P,q);P[0]=XR+.062;o.node(r,P,q)}
  for(const k of['B','C']){const e=row0[k],a=e.ang+S.feed*e.dir;P[0]=0;P[1]=e.y;P[2]=e.z;o.node(`H.fs.${k}`,P,qx(a));P[2]=e.z-FS.dz+DISC.dz;o.node(`H.dr.${k}`,P,qx(-a*10/DISC.T+.07))}
  for(let k=0;k<8;k++)o.node(`H.hx.${k}`,dX[k],qm(qs,qz(-clamp(S.hx[k],-1.1,1.1)*2.0944)));
  for(let k=0;k<12;k++)o.node(`H.hy.${k}`,dY[k],qm(qs,qz(-clamp(S.hy[k],-1.1,1.1)*2.0944)));
  for(let v=0;v<24;v++){P[0]=colX(v);P[1]=gy(0)-.145;P[2]=gz(0)-.012+.052*S.flag[v];o.node(`H.w.${v}`,P)}
}
