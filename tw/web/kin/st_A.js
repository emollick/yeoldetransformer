// STATION A : carousel + reading head. All linkages solved exactly; geometry constants live in G (st_A.py reads them through geo()).
import {ramp} from './core.js';
import {qm,X,Y,Z,I,rot,ZtoX} from './u.js';
const PI=Math.PI,{sin,cos,tan,atan,atan2,asin,sqrt,hypot,max,min,abs,floor}=Math;
export const G={
 O:[-5.3,.15],D:[-4.757,.45],HA:-PI/8,CUT:.025,U:.04,
 // reading head
 zTop:1.35,zBot:1.15,
 up:{d:.08,h:.128,zr:1.72,v0:-.7,hc:.13,cage:.158,col:.012,yo:.0073,yoP:.011},      // upper bell cranks: feeler arm, rod arm, rod height, neutral value; comb collar height over tip, cage inner height, collar thickness
 lo:{d:.065,h:.104,zr:.88,v0:-.3,hL:.295,cage:.165,col:.012,yo:.0060},
 ya:.0150,Lru:.817,Lrl:.817,                                      // output arm plane behind the rod, bar lengths     // lower
 rK:i=>.6975+.035*i,rQ:i=>.695+.03*i,rP:.9425,
 wave:{zm:1.118,A:.0125,rr:.012},                                 // rim mean height, amplitude (=CUT*.5), roller
 // comb drive: crossbar pin, beam, mast rod, foot crank, link, cam lever
 zx:2.20,lk:.10,bp:.24,Ln:.5466,Lt:.252,thu:38*PI/180,cs:.13,ci:.13,cv:.105,zl:.64,Pl:[.5375,.1196],lr:.145,rr:.016,
 // riser + pusher input levers
 ri:{x:-4.90,z:.55,h1:.06,L2:.1725,s:.03,y0:.40},
 pu:{x:-5.02,z:.55,h1:.06,L2:.06,xm:.020,ym:0,K:[.085,1.395],ki:.065,ko:.075,F:[.35,1.42],fa:.05,R:.357,nose:9.8*PI/180,tip:.006},
 // detent
 det:{th:-5*PI/8,R:.967,rr:.018,A:.016,b:.055,z:1.0725,p:[1.005,.20],tail:.085,sp:[1.135,.275]},
 clip:{r0:.658,s0:.0207105,h:.0075,R:.014,hole:.012,r:.785,z:1.295},      // leaf end (inner face), ball centre h inside that face
};
const er=[cos(G.HA),sin(G.HA)],et=[-sin(G.HA),cos(G.HA)];
{const g=G.ri;g.xl=G.O[0]+.785*er[0]+g.s*et[0];g.yl=G.O[1]+.785*er[1]+g.s*et[1];}
export const W=(r,s,z)=>[G.O[0]+r*er[0]+s*et[0],G.O[1]+r*er[1]+s*et[1],z];
const bis=(f,a,b)=>{let fa=f(a);for(let i=0;i<60;i++){const m=(a+b)/2,fm=f(m);if((fm>0)===(fa>0)){a=m}else b=m;}return (a+b)/2};
const d3=(a,b)=>hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
// shortest rotation taking local +z to unit direction d / local +x to d
export const aimZ=d=>{const n=hypot(...d),u=d.map(e=>e/n),c=u[2];if(c<-.999999)return X(PI);const k=[-u[1],u[0],0,1+c],m=hypot(...k);return k.map(e=>e/m)};
export const aimx=d=>{const n=hypot(...d),u=d.map(e=>e/n),c=u[0];if(c<-.999999)return Z(PI);const k=[0,-u[2],u[1],1+c],m=hypot(...k);return k.map(e=>e/m)};
const HQ=Z(G.HA),HV=qm(Z(G.HA),X(PI/2)); // HV: local x radial, local y up, local z = -tangential
// spring anchors (fixed points used by both files)
G.spc=[.4956,.449,.64];G.lext=.285;   // cam lever spring: fixed peg, lever extension
G.zPc=.49;G.zPs=1.7152;               // P slide spring: collar over roller centre, fixed end
G.sprY=-.4083;G.sprC=-.0231;G.sppY=-.0143; // return springs of riser / pusher rod: fixed end y, collar offset from the pin
// ---------------------------------------------------------------- channels
// rod order k: K0 K1 P V0 V1 V2 V3 | Q0 Q1 Q2 R0..R3
export const UP=[['K0','cream',0],['K1','cream',1],['P','cream',-1],['V0','s0',2],['V1','s1',3],['V2','s2',4],['V3','s3',5]].map(([n,c,i],k)=>{
 const r=i<0?G.rP:G.rK(i),w=W(r,0,0),g=G.up,v0=i<0?0:g.v0;return {n,c,i,k,r,x:w[0],y:w[1],yi:w[1]-(i<0?g.yoP:g.yo),xp:w[0]-g.d,zp:g.zr+g.h,yr:-.62+.05*k,v0,xr0:w[0]-g.d-G.U*v0,zpin0:g.zr+g.h-G.CUT*v0}});
export const LO=['Q0','Q1','Q2','R0','R1','R2','R3'].map((n,k)=>{
 const r=G.rQ(k),w=W(r,0,0),g=G.lo;return {n,c:k<3?'cream':'s'+(k+1),i:k,k,r,x:w[0],y:w[1],yi:w[1]-g.yo,xp:w[0]-g.d,zp:g.zr+g.h,yr:-.62+.05*k,v0:g.v0,xr0:w[0]-g.d-G.U*g.v0,zpin0:g.zr+g.h-G.CUT*g.v0}});
G.Lp=G.up.zr+G.up.h-(G.zTop+G.CUT*G.up.v0);      // upper feeler: pin height over tip
G.Lq=G.zBot+G.CUT*G.lo.v0-(G.lo.zr+G.lo.h);      // lower feeler: pin depth under tip
G.zw=G.wave.zm+G.wave.rr;                         // wave roller centre, mean
G.LP=G.up.zr+G.up.h-G.zw;                         // P slide: pin over roller centre
// ---------------------------------------------------------------- Geneva
const dx=G.D[0]-G.O[0],dy=G.D[1]-G.O[1];
G.C0=hypot(dx,dy);G.th0=atan2(dy,dx);G.Rp=G.C0*sin(PI/16);G.gE=PI*(1-2/16);
G.ph0=G.th0+PI-G.gE/2; // driver node angle at S.gd=0 (pin on local +x)
G.aS=(G.th0+PI/16)%(PI/8); // a slot of the Geneva wheel lies at this azimuth of the rotor
// ---------------------------------------------------------------- comb drive
const u=[cos(G.thu),sin(G.thu)],nn=[-u[1],u[0]],Qr=[-(G.Lt-G.bp)*er[0],-(G.Lt-G.bp)*er[1]];
G.zb=G.zx-.02+G.lk;G.cz=G.zl-G.cv;G.cp=[Qr[0]+u[0]*G.cs,Qr[1]+u[1]*G.cs];
const tailP=a=>{const r=G.bp-G.Lt*cos(a);return [r*er[0],r*er[1],G.zb-G.Lt*sin(a)]};
const crB=d=>[G.cp[0]-u[0]*G.ci*cos(d),G.cp[1]-u[1]*G.ci*cos(d),G.cz-G.ci*sin(d)];
const crE=d=>[G.cp[0]-u[0]*G.cv*sin(d),G.cp[1]-u[1]*G.cv*sin(d),G.cz+G.cv*cos(d)];
G.Lm=d3(tailP(0),crB(0));
const E1=crE(0);G.le=-((G.Pl[0]-E1[0])*nn[0]+(G.Pl[1]-E1[1])*nn[1]);G.lam0=atan2(nn[1],nn[0]);
const levE=l=>[G.Pl[0]+G.le*cos(G.lam0+l),G.Pl[1]+G.le*sin(G.lam0+l),G.zl];
G.Lr=d3(E1,levE(0));
export function combChain(c){ // everything from the comb height back to the cam roller (positions relative to the carousel axis)
 const zx=G.zx+G.CUT*c;
 const a=bis(a=>{const e=G.bp+G.Ln*cos(a)-.785;return G.zb+G.Ln*sin(a)-zx-sqrt(G.lk*G.lk-e*e)},-.4,.4);
 const nose=[G.bp+G.Ln*cos(a),G.zb+G.Ln*sin(a)],T=tailP(a);
 const d=bis(d=>{const B=crB(d),l=(T[0]-B[0])**2+(T[1]-B[1])**2;return B[2]-T[2]+sqrt(G.Lm*G.Lm-l)},-.5,.5);
 const B=crB(d),E=crE(d),l=bis(l=>d3(E,levE(l))-G.Lr,-.35,.35),F=levE(l);
 const R=[G.Pl[0]+G.lr*cos(G.lam0+l),G.Pl[1]+G.lr*sin(G.lam0+l)];
 return {zx,a,nose,T,d,B,E,l,F,R};}
export const combOf=f=>1.6-4.8*(ramp(f,.45,.545)*(1-ramp(f,.89,.99)));
// ---------------------------------------------------------------- detent
const DE=[cos(G.det.th),sin(G.det.th)],DT=[-sin(G.det.th),cos(G.det.th)];
G.det.L=hypot(G.det.p[0]-(G.det.R+G.det.rr-G.det.A),G.det.p[1]);
export const detP=b=>{const q=PI/8;b-=q*Math.round(b/q);const g=G.det;return g.R+g.rr-(abs(b)<g.b?g.A*cos(PI*b/(2*g.b))**2:0)}; // pitch curve (roller centre)
// in the (radial e, tangential t) frame of azimuth th: arm angle psi measured from -t direction toward -e (roller = pivot + L*(-sin psi, -cos psi))
export function detent(phi){const g=G.det;const at=s=>[g.p[0]-g.L*sin(s),g.p[1]-g.L*cos(s)];
 const f=s=>{const [e,t]=at(s);return hypot(e,t)-detP(g.th+atan2(t,e)-phi)};
 const s=bis(f,.02,.45);const [e,t]=at(s);return {s,e,t}}
// ---------------------------------------------------------------- pusher
export function pusher(seat,ztop){const g=G.pu,d=G.U*seat,ps=atan((d-.02)/g.h1),zm=g.L2*tan(ps);
 const dl=atan(-zm/g.ki);const tip=[g.K[0]-g.ko*sin(dl),g.K[1]+g.ko*cos(dl)];
 const end=q=>[g.F[0]+g.fa*sin(q),g.F[1]+g.fa*cos(q)];           // q clockwise from vertical
 const L=g.F[0]-g.K[0];const q=bis(q=>hypot(end(q)[0]-tip[0],end(q)[1]-tip[1])-L,-.9,.9);
 const drv=g.nose-q;let fin=drv;if(ztop!=null)fin=max(drv,asin((ztop+g.tip-g.F[1])/g.R));
 return {d,ps,zm,dl,tip,q,end:end(q),drv,fin,L};}
// ---------------------------------------------------------------- slot clip : ball nose against tablet (face offset for tablet centre height zt, bottom edge height zb under centre)
export function clipOff(zt,bot){const g=G.clip,zr=g.z-zt,R=g.R;const seat=.006+sqrt(R*R-g.hole*g.hole);
 const dom=(lo,hi,f)=>{const z=min(hi,max(lo,zr)),e=abs(z-zr);return e>=R?0:f+sqrt(R*R-e*e)};
 const o=max(dom(bot,.033,.006),dom(.057,.1,.006),dom(-.055,.015,.0085));return max(seat,o)-seat;}
// ---------------------------------------------------------------- springs
export function helix(p,q,r,n,m=10,r1=null){const L=[],d=[q[0]-p[0],q[1]-p[1],q[2]-p[2]],l=hypot(...d),e=d.map(x=>x/l);
 let a=abs(e[2])<.9?[0,0,1]:[1,0,0];let x=[a[1]*e[2]-a[2]*e[1],a[2]*e[0]-a[0]*e[2],a[0]*e[1]-a[1]*e[0]];const xl=hypot(...x);x=x.map(v=>v/xl);const y=[e[1]*x[2]-e[2]*x[1],e[2]*x[0]-e[0]*x[2],e[0]*x[1]-e[1]*x[0]];
 const N=n*m;for(let i=0;i<=N;i++){const t=i/N,k=min(1,max(0,(t*n-.75)/(n-1.5))),w=2*PI*n*t,R=r1==null?r:r+(r1-r)*t;L.push([0,1,2].map(j=>p[j]+d[j]*k+R*(cos(w)*x[j]+sin(w)*y[j])));}return L;}
// ================================================================ place
const O3=z=>[G.O[0],G.O[1],z];
export function place(S,out,M){
 const phi=S.slotAngle(0),O=G.O,D=G.D;
 const hr=S.h+16*S.cycle,phr=-(1+hr)*PI/8; // running slot count and carousel angle (S.h falls back by 16 at every seam): for parts that do not turn 1:1 with the carousel
 // --- carousel
 const q0=Z(phi);out.node('A.rotor',O3(0),q0);out.node('A.geneva',O3(0),q0);for(let j=0;j<8;j++)out.node('A.gen.'+j,O3(0),Z(phi+G.aS+j*PI/4));out.node('A.balls',O3(0),Z(phr/2));
 const lastTab=S.phase==='drop'?1.65-.4*S.drop:1.25,m=M.m;
 for(let j=0;j<16;j++){const a=S.slotAngle(j),q=Z(a);out.node('A.slot.'+j,O3(0),q);out.node('A.num.'+j,O3(0),q);
  let o=0;if(j===S.slotN%16&&S.phase==='drop')o=clipOff(lastTab,-.1+G.CUT*m.R[S.choice][0]);
  const g=G.clip,L=g.r-g.r0,dl=atan2(g.h,L)+asin((o-g.h)/hypot(L,g.h));out.node('A.clip.'+j,[O[0]+g.r0*cos(a)-g.s0*sin(a),O[1]+g.r0*sin(a)+g.s0*cos(a),g.z],Z(a+dl));}
 out.node('A.start',O3(0),Z(S.slotAngle(15)));
 // --- Geneva driver, comb cam
 out.node('A.driver',[D[0],D[1],0],Z(S.gd+G.ph0));
 // --- comb and its drive
 const c=S.comb,K=combChain(c),u3=G.thu;
 out.node('A.comb',W(.785,0,G.zTop+G.CUT*c),HQ);
 out.node('A.beam',W(G.bp,0,G.zb),qm(HV,Z(K.a)));
 const pN=W(K.nose[0],0,K.nose[1]),pX=W(.785,0,K.zx);{const e=K.nose[0]-.785,z=K.nose[1]-K.zx;out.node('A.blink',pX,qm(HV,Z(-atan2(e,z))));}
 const rel=p=>[O[0]+p[0],O[1]+p[1],p[2]];
 {const d=[0,1,2].map(i=>K.T[i]-K.B[i]);out.node('A.crod',rel(K.B),aimZ(d));}
 out.node('A.ccrank',[O[0]+G.cp[0],O[1]+G.cp[1],G.cz],qm(qm(Z(u3),X(PI/2)),Z(K.d)));
 {const d=[0,1,2].map(i=>K.F[i]-K.E[i]);out.node('A.clink',rel(K.E),aimx(d));}
 out.node('A.clev',[O[0]+G.Pl[0],O[1]+G.Pl[1],G.zl],Z(G.lam0+K.l));
 out.node('A.croll',[O[0]+K.R[0],O[1]+K.R[1],G.zl],Z(-S.gd*7.2));
 // lever spring: from the lever (beyond the roller) to the peg on the banjo arm
 {const a=G.lam0+K.l,p=[O[0]+G.Pl[0]+G.lext*cos(a),O[1]+G.Pl[1]+G.lext*sin(a),G.zl];out.cord('A.spc',helix(p,[O[0]+G.spc[0],O[1]+G.spc[1],G.spc[2]],.0075,11,12),.0013,'steel');}
 // --- upper feelers, bell cranks, rods
 // one channel: bell crank (input arm, output arm, shaft, collars) and rod (pin block, collar, bar, end collar)
 const chan=(j,f,v,g,nb,nr)=>{const q=Y(-atan(G.CUT*(v-f.v0)/g.d));out.node(nb,[f.xp,f.yi,f.zp],q);out.node('A.bo.'+j,[f.xp,f.yr+G.ya,f.zp],q);out.node('A.bs.'+j,[f.xp,0,f.zp],q);out.node('A.bk.'+j,[f.xp,0,f.zp],q);
  const p=[f.xr0+G.U*v,f.yr,g.zr],e=[-4.25+G.U*v,f.yr,g.zr];out.node(nr,p);out.node('A.rc.'+j,p);out.node('A.rb.'+j,e);out.node('A.re.'+j,e);};
 const vU=[S.fK[0],S.fK[1],S.fP,...S.fV],g=G.up,zc=G.zTop+G.CUT*c+g.hc;
 UP.forEach((f,k)=>{const v=max(-3.2,vU[k]);
  if(f.i>=0){const z=G.zTop+G.CUT*v;out.node('A.fu.'+k,[f.x,f.y,z]);out.node('A.fc.'+k,[f.x,f.y,z]);out.cord('A.su'+k,helix([f.x,f.y,z+g.hc+g.col+.0007],[f.x,f.y,zc+g.cage-.0007],.0062,9,10),.00075,'steel');}
  else{const z=G.zw+G.CUT*v;out.node('A.fu.'+k,[f.x,f.y,z],HQ);const b=hr*PI/8;
   out.node('A.wroll',[f.x,f.y,z],qm(HQ,X(b*G.rP/G.wave.rr)));out.cord('A.su'+k,helix([f.x,f.y,z+G.zPc+.001],[f.x,f.y,G.zPs],.0085,8,11),.0011,'steel');}
  chan(k,f,v,g,'A.bu.'+k,'A.ru.'+k);});
 // --- riser, lower feelers
 const R=S.rise,l=G.lo,zu=G.zBot+G.CUT*R-l.hL,vL=[...S.fQ,...S.fR];
 out.node('A.riser',W(.785,0,zu),HQ);
 LO.forEach((f,k)=>{const v=max(-3.2,vL[k]),z=G.zBot+G.CUT*v;out.node('A.fl.'+k,[f.x,f.y,z]);out.node('A.fd.'+k,[f.x,f.y,z]);
  out.cord('A.sl'+k,helix([f.x,f.y,zu-l.cage+.0007],[f.x,f.y,z-l.hL-l.col-.0007],.0058,9,10),.00075,'steel');
  chan(7+k,f,v,l,'A.bl.'+k,'A.rl.'+k);});
 const i=G.ri,dr=G.U*(R+1.6)/4.6,ps=atan((dr-.02)/i.h1),yr=i.yl-i.L2;
 out.node('A.rrod',[i.x,yr+.02-dr,i.z]);out.node('A.rlev',[0,yr,i.z-i.h1],X(ps));
 out.cord('A.spr',helix([i.x,G.sprY,i.z],[i.x,yr+.02-dr+G.sprC,i.z],.016,9,14),.0016,'steel');
 // --- seating pusher
 const ztop=S.phase==='slot'?G.zTop+G.CUT*m.K[S.choice][0]:null,p=pusher(S.seat,ztop),pg=G.pu;
 out.node('A.prod',[pg.x,O[1]-pg.L2+.02-p.d,pg.z]);out.node('A.plev',[0,O[1]-pg.L2,pg.z-pg.h1],X(p.ps));
 out.cord('A.spp',helix([pg.x,G.sppY,pg.z],[pg.x,O[1]-pg.L2+.02-p.d+G.sprC,pg.z],.016,9,14),.0016,'steel');
 out.node('A.pmrod',[O[0]+pg.xm,O[1],p.zm]);
 const VP=X(PI/2);
 out.node('A.pcrank',[O[0]+pg.K[0],O[1],pg.K[1]],qm(VP,Z(p.dl)));
 out.node('A.plink',[O[0]+p.tip[0],O[1],p.tip[1]],qm(VP,Z(atan2(p.end[1]-p.tip[1],p.end[0]-p.tip[0]))));
 out.node('A.pdrv',[O[0]+pg.F[0],O[1],pg.F[1]],qm(VP,Z(-p.q)));
 out.node('A.pfin',[O[0]+pg.F[0],O[1],pg.F[1]],qm(VP,Z(p.fin)));
 // torsion spring of the finger: coil turns with the drive lever, free leg lies on the back of the finger
 {const at=(a,x,y,z)=>[O[0]+pg.F[0]+x*cos(a)-y*sin(a),O[1]-z,pg.F[1]+x*sin(a)+y*cos(a)],n=40,L=[at(-p.q,.0112*cos(2.6),.0112*sin(2.6),.0104)];
  for(let i=0;i<=n;i++){const a=2.6+2*PI*2.6*i/n;L.push(at(-p.q,.0112*cos(a),.0112*sin(a),.0122+.0056*i/n));}
  L.push(at(p.fin,.028,.0150,.0172),at(p.fin,.043,.0114,.0130),at(p.fin,.0445,.0113,.0080),at(p.fin,.0445,.0113,-.0050));out.cord('A.spt',L,.0010,'steel');}
 // --- detent
 const t=detent(phi),gd=G.det;const pv=[O[0]+gd.p[0]*DE[0]+gd.p[1]*DT[0],O[1]+gd.p[0]*DE[1]+gd.p[1]*DT[1],gd.z];
 out.node('A.darm',pv,Z(gd.th-PI/2-t.s)); // local +x points from pivot to the roller: direction (-sin s)e+(-cos s)t
 const rw=[O[0]+t.e*DE[0]+t.t*DT[0],O[1]+t.e*DE[1]+t.t*DT[1],gd.z];out.node('A.droll',rw,Z(-phr*gd.R/gd.rr));
 {const a=gd.th-PI/2-t.s,w=[pv[0]-gd.tail*cos(a),pv[1]-gd.tail*sin(a),gd.z],f=[O[0]+gd.sp[0]*DE[0]+gd.sp[1]*DT[0],O[1]+gd.sp[0]*DE[1]+gd.sp[1]*DT[1],gd.z];out.cord('A.spd',helix(w,f,.0085,9,12),.0015,'steel');}
}
// ---------------------------------------------------------------- tables for st_A.py
export function geo(){
 const N=480,pitch=[],cam=[];for(let k=0;k<N;k++){const f=k/N,r=combChain(combOf(f)).R,x=r[0]-dx,y=r[1]-dy,a=-2*PI*f-G.ph0;pitch.push([x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)]);}
 for(let k=0;k<N;k++){const p=pitch[(k+N-1)%N],q=pitch[k],r=pitch[(k+1)%N];let nx=-(r[1]-p[1]),ny=r[0]-p[0];const n=hypot(nx,ny);nx/=n;ny/=n;if(nx*q[0]+ny*q[1]>0){nx=-nx;ny=-ny}cam.push([q[0]+G.rr*nx,q[1]+G.rr*ny]);}
 // detent rim (inward offset of the pitch curve), one full turn
 const rim=[],T=[];const g=G.det;for(let j=0;j<16;j++){for(let k=0;k<=40;k++)T.push(j*PI/8-g.b*1.06+2.12*g.b*k/40);for(let k=1;k<16;k++)T.push(j*PI/8+g.b*1.06+(PI/8-2.12*g.b)*k/16);}
 for(const b of T){const h=1e-5,r=detP(b),dr=(detP(b+h)-detP(b-h))/(2*h);const n=hypot(r,dr);const nr=-r/n,nt=dr/n;rim.push([(r+g.rr*nr)*cos(b)-g.rr*nt*sin(b),(r+g.rr*nr)*sin(b)+g.rr*nt*cos(b)]);}
 const o={...G};delete o.rK;delete o.rQ;return {G:o,UP,LO,cam,pitch,rim};}
// spring anchors (fixed points used by both files)
