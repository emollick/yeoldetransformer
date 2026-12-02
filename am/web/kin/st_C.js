// st_C.js : WALL 1, THE HIDDEN LAYER. 96 levers, 96 moving pulleys, 192 guides, 12 cords, 12 stepped drums.
// Everything is computed from S.u, S.z, S.y and the live weights; the cord drawn is the cord that computes.
import {C,takeup} from './core.js';
import {X as RX,Y as RY,cordPath} from './u.js';
const PI=Math.PI;
// geometry shared with st_C.py (keep in step)
export const G={X0:-2.84,XP:.297,Z0:.85,ZP:.27,NX:8,NZ:C.H,YC:-.05,RHO:C.RHO,ARM:C.ARM1,FALL:C.FALL1,GD:2*C.RHO,
 XA:-3.02,RA:.010,                      // anchor capstan (cord centreline radius)
 XD:-.52,RD:.1,A0:6.4,PC:.0054,RC:.0026,         // drum: cord radius, wrap at z=0, helix pitch
 REST:35*PI/180,DOGR:.0595,DOGC:.0105,   // rest angle of the finger, dog pin radius from axis, finger half width + pin radius
 BUSY:-.12,BUSZ:.22,BUSP:.04,
 RS:.0625,YS:.0505,ZS:4.2625,YR:-.012,ZTOP:4.10,ZCW:3.80, // counterweight wheels
 R0:.0175,R1:.058,SPL:.94,SPO:150*PI/180-2*PI*4.2,SPY:-.026, // clock spring
 HR0:.0085,HR1:.0265,HSL:.345,HSY:.1015};
export const colX=i=>G.X0+G.XP*i,rowZ=h=>G.Z0+G.ZP*h,drumZ=h=>rowZ(h)+G.FALL+G.RHO-G.RD;
export const AZ=2*C.U/G.RD;             // drum angle per unit of z (.8 rad)
export const OFF=Math.asin(G.DOGC/G.DOGR);
// straight part + arcs of one fall, exactly as in core.js
export function fall(h,dx,rho=C.RHO){const x=2*rho+dx,d=Math.hypot(x,h);return Math.sqrt(d*d-4*rho*rho)-2*rho*(Math.atan2(x,h)-Math.asin(2*rho/d));}
// all the geometry of one row: pulley positions, cumulative cord travel, and the cord as a chain of circles
export function rowGeom(h,u,W){const Z=rowZ(h),zg=Z+G.FALL,items=[[G.XA,zg+G.RHO-G.RA,G.RA,-1]],col=[];let cum=0;const f0=fall(G.FALL,0);
 for(let i=0;i<G.NX;i++){const w=W[h][i],s=C.U*u[i],sp=Math.max(-.97,Math.min(.97,s/G.ARM)),cp=Math.sqrt(1-sp*sp),x=colX(i);
  const cx=x+w*G.ARM,mx=x+w*G.ARM*cp,mz=Z-w*G.ARM*sp,T=takeup(w,s,G.ARM,G.FALL),FL=fall(G.FALL+w*G.ARM*sp,w*G.ARM*(cp-1))-f0;
  items.push([cx-G.GD,zg,G.RHO,-1],[mx,mz,G.RHO,1],[cx+G.GD,zg,G.RHO,-1]);
  col.push({w,s,phi:Math.asin(sp),cx,mx,mz,T,FL,c0:cum,c1:cum+T});cum+=T;}
 items.push([G.XD,drumZ(h),G.RD,-1]);return {Z,zg,items,col,cum};}
// the cord of row h as 3D points: capstan coil, planar path (exact tangents), helical lap on the drum down to its pin
export function rowCord(h,g,z,seg=.35){const p=cordPath(g.items,seg).pts,o=[],Z=g.Z;
 const zc=g.zg+G.RHO-G.RA,nc=2.25*2*PI,k0=26;
 for(let k=0;k<k0;k++){const a=nc*(1-k/k0);o.push([G.XA+G.RA*Math.cos(PI/2+a),G.YC-.0054*a/(2*PI),zc+G.RA*Math.sin(PI/2+a)]);}
 const wr=G.A0-AZ*z,yd=G.YC+G.PC*(wr-G.A0)/(2*PI),zd=drumZ(h),n=p.length;
 for(let k=0;k<n-1;k++)o.push([p[k][0],G.YC,p[k][1]]);
 const m=Math.max(2,Math.ceil(wr/.16));for(let k=0;k<=m;k++){const q=wr*(1-k/m),a=PI/2-wr*k/m;o.push([G.XD+G.RD*Math.cos(a),G.YC+G.PC*(q-G.A0)/(2*PI),zd+G.RD*Math.sin(a)]);}
 return o;}
// a spiral spring of constant length L between two clamped ends (xz-plane, angles counter-clockwise from the front)
export function spiral(cx,y,cz,r0,r1,a0,a1,L,n){const A=a1-a0,m=L/Math.abs(A),p=Math.max(.25,Math.min(4,(r1-r0)/Math.max(1e-4,m-r0)-1)),o=[];
 for(let k=0;k<=n;k++){const f=k/n,r=r0+(r1-r0)*Math.pow(f,p),a=a0+A*f;o.push([cx+r*Math.cos(a),y,cz+r*Math.sin(a)]);}return o;}
export function place(S,out,M){const u=S.u,W=(S.P&&S.P.W1)||M.m.W1,b=M.m.b,A=G.ARM;
 // columns
 for(let i=0;i<G.NX;i++){const s=C.U*u[i],phi=Math.asin(Math.max(-.97,Math.min(.97,s/A))),x=colX(i),zb=G.BUSZ+G.BUSP*i;
  out.node(`C.bus.${i}`,[s,0,0]);out.node(`C.crk.${i}`,[x,0,zb-A],RY(phi));
  out.node(`C.rod.${i}`,[x+A,0,-s]);out.node(`C.rt.${i}`,[x+A,0,-s]);
  out.node(`C.csh.${i}`,[x+A,G.YS,G.ZS],RX(s/G.RS));out.node(`C.cw.${i}`,[x+A,G.YS+G.RS,G.ZCW+s]);
  const pts=[[x+A,G.YR,G.ZTOP-s-.002]];for(let k=0;k<=14;k++){const a=PI-PI*k/14;pts.push([x+A,G.YS+G.RS*Math.cos(a),G.ZS+G.RS*Math.sin(a)]);}pts.push([x+A,G.YS+G.RS,G.ZCW+s+.065]);
  out.cord(`C.rope.${i}`,pts,.0024,'s'+i);}
 // rows
 for(let h=0;h<G.NZ;h++){const g=rowGeom(h,u,W),z=S.z[h],y=S.y[h],zd=drumZ(h);
  for(let i=0;i<G.NX;i++){const c=g.col[i],k=`${h}.${i}`,q=RY(c.phi);
   out.node('C.lev.'+k,[colX(i),0,g.Z],q);out.node('C.rid.'+k,[c.mx,0,c.mz],q);
   out.node('C.pul.'+k,[c.mx,0,c.mz],RY((c.c0+c.FL)/G.RHO));
   out.node('C.sad.'+k,[c.cx,0,g.Z]);
   out.node('C.gl.'+k,[c.cx-G.GD,0,g.zg],RY(-c.c0/G.RHO));out.node('C.gr.'+k,[c.cx+G.GD,0,g.zg],RY(-c.c1/G.RHO));}
  out.cord('C.row.'+h,rowCord(h,g,z),G.RC,'c'+h);
  const th=AZ*z,P=[G.XD,0,zd];
  out.node('C.drum.'+h,P,RY(-th));
  out.node('C.dog.'+h,P,RY(-(G.REST-OFF+AZ*(z+b[h]))));       // the dog sits b further round the drum
  out.node('C.fin.'+h,P,RY(-AZ*Math.max(0,z+b[h])));           // finger: pushed by the dog only when z+b>0
  out.node('C.pin.'+h,P,RY(-y*C.U/.025));                      // pinion + hand: stopped at y=1.1, the finger may run on
  out.cord('C.spr.'+h,spiral(G.XD,G.SPY,zd,G.R0,G.R1,th,G.SPO,G.SPL,120),.0011,'steel');
  out.cord('C.hsp.'+h,spiral(G.XD,G.HSY,zd,G.HR0,G.HR1,y*1.6,PI/2-2*PI*3,G.HSL,36),.0007,'blued');}
}
