// st_B.js : STATION B, THE ATTENTION UNIT. Match -> weight -> accumulation, all of it solved in B_geo.js; here every part is put where the solution says.
import {qm,X,Y,Z,I,rot,ZtoX,ZtoY,cordPath} from './u.js';
import {G,QF,QD,FLIP,GR,CP,TAU,mesh,solve,diag,aimZ,heartR} from './B_geo.js';
const {sin,cos,asin,atan2,hypot,PI,max,min,abs,ceil,SQRT2}=Math;
const F=a=>qm(QF,Z(a));
// coil spring between two points
export function helix(p,q,r,n,m=9){const L=[],d=[q[0]-p[0],q[1]-p[1],q[2]-p[2]],l=hypot(...d)||1e-9,e=d.map(x=>x/l);
 let a=abs(e[2])<.9?[0,0,1]:[1,0,0];let x=[a[1]*e[2]-a[2]*e[1],a[2]*e[0]-a[0]*e[2],a[0]*e[1]-a[1]*e[0]];const xl=hypot(...x);x=x.map(v=>v/xl);const y=[e[1]*x[2]-e[2]*x[1],e[2]*x[0]-e[0]*x[2],e[0]*x[1]-e[1]*x[0]];
 const N=n*m;for(let i=0;i<=N;i++){const t=i/N,k=min(1,max(0,(t*n-.7)/(n-1.4))),w=TAU*n*t;L.push([0,1,2].map(j=>p[j]+d[j]*k+r*(cos(w)*x[j]+sin(w)*y[j])));}return L;}
// spiral spring of constant length between a hub and a fixed point, in a plane y=const (angles counter-clockwise for the viewer)
export function spiral(cx,y,cz,r0,r1,a0,a1,L,n){const A=a1-a0,m=L/abs(A),p=max(.25,min(4,(r1-r0)/max(1e-4,m-r0)-1)),o=[];
 for(let k=0;k<=n;k++){const f=k/n,r=r0+(r1-r0)*Math.pow(f,p),a=a0+A*f;o.push([cx+r*cos(a),y,cz+r*sin(a)]);}return o;}
export function cordPts(R){const p=cordPath([...R.cordItems,[G.xc,G.zc,G.Rd,-1]],.22).pts,n=p.length,w=G.W0-R.Dd,yt=G.yE-G.wp*w/TAU,o=[];
 for(let i=0;i<n-1;i++)o.push([p[i][0],G.yc,p[i][1]]);
 const e=p[n-1],a0=atan2(e[1]-G.zc,e[0]-G.xc),k=ceil(w/.18);
 for(let i=0;i<=k;i++){const f=i/k,a=a0-w*f;o.push([G.xc+G.Rd*cos(a),yt+(G.yE-yt)*f,G.zc+G.Rd*sin(a)]);}
 return o;}
export function place(S,out,M){const R=solve(S),U=G.U,N=(n,p,q)=>out.node('B.'+n,p,q);
 // ---------------- entry rods
 for(let i=0;i<3;i++){N('k.'+i,[U*R.K[i],0,0]);N('slv.'+i,[G.xin+U*R.K[i],G.yK[i],G.zT]);}
 for(let i=0;i<4;i++){const v=U*R.V[i];N('v.'+i,[v,0,0]);N('slv.'+(3+i),[G.xin+v,G.yV[i],G.zT]);N('vk.'+i,[G.xp1[i]+G.vr0+v,G.yV[i],G.zT+.005],QF);}
 for(let j=0;j<7;j++){const p=[G.xin+U*R.F[j],G.yS[j],G.zL];N('qr.'+j,p);N('qc.'+j,p);}
 // ---------------- memory
 for(let j=0;j<7;j++){const v=R.m[j],y=G.yS[j];N('rk.'+j,[G.xr,y,G.zr],F(asin(U*v/G.ar)));N('sl.'+j,[-U*v,0,0]);
  out.cord('B.ssp.'+j,helix([-4.1173,y,G.zs],[-4.0387-U*v,y,G.zs],.0082,7,8),.0011,'steel');}
 N('clamp',[G.cx,0,G.cz],F(R.ceps));N('ctap',[G.xCC,G.S1[0],R.tap]);N('ccam',[G.xCC,G.S1[0],G.S1[1]],qm(ZtoX,Z(R.ts)));
 N('crl',[G.xCC,G.S1[0],R.tap],X(-R.ts*.0885/G.ctr));
 // ---------------- differential beams, absolute value, summing cord
 R.d.forEach((d,i)=>{const y=G.yK[i],x=G.xd[i];N('beam.'+i,[d.xm,y,d.zm],F(-d.th));N('vr.'+i,[d.xm,y,d.zm],F(-d.s*SQRT2/G.rv));
  N('xh.'+i,[x,y,d.zm]);N('mp.'+i,[x,G.yc,d.zm+G.pz],F(R.tr[i][1]/G.rp));
  N('gr.'+i,[x+G.gx,G.yc,G.zg],F(-R.tr[i][0]/G.rp));N('gl.'+i,[x-G.gx,G.yc,G.zg],F(-R.tr[i][2]/G.rp));});
 N('cp',[G.cpx,G.yc,G.zg],F(-R.T/G.rp));
 out.cord('B.sum',cordPts(R),G.rc,'cream');
 // ---------------- exponential snail, beam, score wheel
 N('drum',[G.xc,G.yc,G.zc],F(R.Dd));N('cam',[G.xc,G.yCam,G.zc],F(R.Dc));
 out.cord('B.rsp',spiral(G.xc,-.618,G.zc,.0105,.0365,R.Dd-.6,PI+TAU*4.1,.66,120),.0011,'blued');
 out.cord('B.csp',spiral(G.xc,-.7035,G.zc,.0085,.0335,R.Dc+1.1,R.Dd+1.1-TAU*1.9-.9,.30,64),.0009,'blued');
 const b=R.bm;N('lever',[G.Px,G.yCam,G.zP],F(b.f));N('crol',[b.rol[0],G.yCam,b.rol[1]],F(-R.sarc/G.rho));
 const zs=G.zD+R.o;N('car',[G.xD,G.ySc,zs]);N('sw',[G.xD,G.ySc,zs],Z(R.ss));N('ss',[G.xD,G.ySc,0],Z(R.ss));
 // ---------------- D0 and its intermittent drive
 N('d0',[G.xD,G.yMG,G.zD],F(R.d0));N('mg',[G.xm,G.yMG,G.zD],F(R.mg));N('jmp',[G.Pj[0],G.jy,G.Pj[1]],F(R.jmp));out.cord('B.jsp',helix([G.jpost[0],.1370,G.jpost[1]],[G.Pj[0]+.056*cos(R.jmp),.1370,G.Pj[1]+.056*sin(R.jmp)],.0034,7,8),.0007,'steel');
 {const q=qm(ZtoX,Z(S.gd));N('gdb',GR.gdb.c,q);N('gdh',GR.gdb.c,q);}const v1=mesh(GR.gdb,S.gd,GR.v1b,CP.gd);N('v1b',GR.v1b.c,qm(FLIP,Z(v1)));N('v1',[G.xm,G.yV1,0],Z(-v1));
 N('v1t',GR.v1t.c,Z(-v1));N('mgb',GR.mgb.c,qm(ZtoY,Z(mesh(GR.v1t,-v1,GR.mgb,CP.v1))));
 // ---------------- shaft of the four discs
 const sb=-R.ss;N('sb',GR.sb.c,qm(FLIP,Z(sb)));const la=mesh(GR.sb,sb,GR.lbs,CP.sb);N('lay',[0,G.yL,G.zd],qm(ZtoX,Z(la)));N('lbs',GR.lbs.c,qm(ZtoX,Z(la)));
 const ec=[0,1,2,3];
 for(const i of ec){N('lb.'+i,GR.lb[i].c,qm(ZtoX,Z(la)));{const m=qm(ZtoY,Z(mesh(GR.lb[i],la,GR.db[i],CP.lb[i])));N('dsh.'+i,GR.db[i].c,m);N('db.'+i,GR.db[i].c,m);N('disc.'+i,[G.Xb[i],G.ys[i]+G.rw,G.zd],m);}}
 // ---------------- four integrators
 for(const i of ec){const s=R.sp[i],x=G.Xb[i],y=G.ys[i],zo=G.zd+R.off[i],P=h=>[0,1,2].map(k=>s.p[k]+s.a[k]*(h-s.p[2]));
  N('push.'+i,[x,y,zo]);N('pc.'+i,[x,y,zo]);
  N('p1.'+i,[G.xp1[i],G.yV[i],G.zp1],F(R.p1[i]));N('p2.'+i,[G.xp1[i],y,G.zp1],F(R.p2[i]));
  {const a=R.vp1[i],c=R.vp2[i],de=.1175,hi=max(a,c)+PI/2+de,lo=min(a,c)+PI/2-de,ym=G.yV[i]+.0135;N('dg.'+i,[G.xp1[i],G.yV[i],G.zp1],F(a));N('dn.'+i,[G.xp1[i],y,G.zp1],F(c));
   N('hpa.'+i,[G.xp1[i],ym-.003,G.zp1],F(hi));N('hpb.'+i,[G.xp1[i],ym+.003,G.zp1],F(lo));
   const c0=[];const a0=hi,a1=lo-TAU*2;for(let k=0;k<=56;k++){const f=k/56,an=a0+(a1-a0)*f;c0.push([G.xp1[i]+.0103*cos(an),ym-.003+.006*f,G.zp1+.0103*sin(an)]);}out.cord('B.hpc.'+i,c0,.0009,'blued');}
  {const q=qm(s.q,Z(R.w[i])),pw=P(zo);N('sp.'+i,s.p,q);N('w.'+i,pw,q);N('wc.'+i,pw,q);}
  N('g20.'+i,P(G.zpin[i]),qm(s.q,qm(FLIP,Z(-R.w[i]))));
  N('g40.'+i,GR.g40[i].c,qm(ZtoY,Z(mesh(GR.g20[i],-R.w[i],GR.g40[i],CP.g40[i]))));
  {const p=[x,y,G.zpin[i]],q=F(R.s40[i]);N('hs.'+i,p,q);N('hc.'+i,p,q);}N('pin.'+i,[x,G.yRk,G.zpin[i]],F(R.pin[i]));}
 for(let i=0;i<8;i++){N('bus.'+i,[R.bus[i],0,0]);if(i<4)N('brk.'+i,[G.Xb[i]+R.bus[i],0,G.zBus[i]]);else N('bcs.'+(i-4),[G.xR[i-4]+R.bus[i],0,G.zBus[i]]);}
 // ---------------- residual levers
 for(let j=0;j<4;j++)N('rl.'+j,[G.xR[j],0,G.zp[j]],F(R.rl[j]));
 // ---------------- reset, throw-out
 const rc=R.rc,tc=R.tc;
 N('rcam',[G.xRC,G.S1[0],G.S1[1]],qm(ZtoX,Z(R.ts)));N('rrk',G.Pk,X(rc.g));N('rkr',rc.rol,X(-R.ts*.0895/G.krr));
 {const d=[0,1,2].map(k=>rc.F[k]-rc.E[k]);N('rrod',rc.E,aimZ(d));const dn=hypot(...d),pt=s=>[0,1,2].map(k=>rc.E[k]+d[k]/dn*s),sA=(G.psA+.0032-rc.E[1])/(d[1]/dn);out.cord('B.psp',helix(pt(sA),pt(G.psS-.0017),.0115,9,10),.0017,'steel');}
 N('rsh',[...diag(G.Ob,0,G.ry,G.rz)],qm(QD,X(-rc.b)));
 N('rbm',diag(G.Ob,0,0,rc.zb),QD);
 for(const i of ec){const z=G.zpin[i]-G.hrest+R.ham[i],p=[G.Xb[i],G.ys[i]+G.yH];N('ham.'+i,[...p,z]);N('hst.'+i,[...p,z]);
  out.cord('B.hsp.'+i,helix([...p,rc.zb+.0176],[...p,z-.0772],.0062,5+4*i,8),.001,'steel');}
 const tb=diag(G.Ot,0,tc.dy,G.Ot[2]+tc.dz);N('tbar',tb,QD);
 for(const k of [0,1]){const sx=(k?1:-1);N('tl.'+k,diag(G.Ot,sx*G.txl,G.tStud[0],G.tStud[1]),qm(QD,X(-tc.b)));
  const a=diag(G.Ot,sx*G.txl,tc.pin[0],tc.pin[1]),e=diag(G.Ot,sx*G.txl,tc.end[0],tc.end[1]);N('tr.'+k,a,aimZ([0,1,2].map(q=>e[q]-a[q])));}
}
