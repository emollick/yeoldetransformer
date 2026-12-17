// F_kin.js : station F (DRIVE) layout and kinematics. Single source of truth:
//   st_F.js places every node with it, F_gen.mjs turns it into tooth / cam outlines for Blender, F_test.mjs checks the meshes.
import {C,ramp,sm,lin,XV} from './core.js';
import {qa,qm,X,Y,Z,I,rot,add,sub,mul,ZtoX,ZtoY} from './u.js';
export const PI=Math.PI,TAU=2*Math.PI,DEG=PI/180;
// axis frames: local z of every wheel is the shaft axis (+), tooth 0 sits on local +x
export const FR={x:{q:ZtoX,e1:[0,0,-1],e2:[0,1,0],a:[1,0,0],k:0},y:{q:ZtoY,e1:[1,0,0],e2:[0,0,-1],a:[0,1,0],k:1},z:{q:I,e1:[1,0,0],e2:[0,1,0],a:[0,0,1],k:2}};
export const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
export const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export const norm=a=>{const n=Math.hypot(...a);return a.map(e=>e/n)};
export const angIn=(ax,d)=>Math.atan2(dot(d,FR[ax].e2),dot(d,FR[ax].e1));      // local angle of a world direction in a frame
export const dirOf=(ax,a)=>FR[ax].e1.map((e,i)=>e*Math.cos(a)+FR[ax].e2[i]*Math.sin(a));
export const mod1=(x,m=1)=>((x%m)+m)%m;
export const wrapPi=a=>{a=mod1(a,TAU);return a>PI?a-TAU:a};
// quaternion of the frame with columns x,y,z (orthonormal, right handed)
export function qFrame(x,y,z){const m=[x,y,z],M=(r,c)=>m[c][r],tr=M(0,0)+M(1,1)+M(2,2);let q;
 if(tr>0){const s=Math.sqrt(tr+1)*2;q=[(M(2,1)-M(1,2))/s,(M(0,2)-M(2,0))/s,(M(1,0)-M(0,1))/s,s/4];}
 else if(M(0,0)>M(1,1)&&M(0,0)>M(2,2)){const s=Math.sqrt(1+M(0,0)-M(1,1)-M(2,2))*2;q=[s/4,(M(0,1)+M(1,0))/s,(M(0,2)+M(2,0))/s,(M(2,1)-M(1,2))/s];}
 else if(M(1,1)>M(2,2)){const s=Math.sqrt(1+M(1,1)-M(0,0)-M(2,2))*2;q=[(M(0,1)+M(1,0))/s,s/4,(M(1,2)+M(2,1))/s,(M(0,2)-M(2,0))/s];}
 else{const s=Math.sqrt(1+M(2,2)-M(0,0)-M(1,1))*2;q=[(M(0,2)+M(2,0))/s,(M(1,2)+M(2,1))/s,s/4,(M(1,0)-M(0,1))/s];}
 return q;}
// ------------------------------------------------------------------------------------------------ layout
const A1=[5.767,.60],A4=[5.62,1.30];                // drum / great wheel axis, flywheel axis (x,z)
const c1=.0045*(144+18)/2,c2=.006*(90+30)/2;        // centre distances of the first two pairs
const D14=Math.hypot(A4[0]-A1[0],A4[1]-A1[1]),aa=(c1*c1-c2*c2+D14*D14)/(2*D14),hh=Math.sqrt(c1*c1-aa*aa);
const ux=(A4[0]-A1[0])/D14,uz=(A4[1]-A1[1])/D14;
const A2=[A1[0]+aa*ux+hh*uz,A1[1]+aa*uz-hh*ux];     // second arbor (to the right of the line A1-A4)
export const LAY={
 Y1:.7,Z1:.55,Z0:.25,YG:.45,ZG:.55,               // S1, S0, read shaft lines
 rS1:.020,rS0:.018,rGD:.015,rTS:.020,
 A1,A2,A4,
 yFP:-.46,yBR:-.27,yRP:-.06,yTP:.583,               // the four frames of the tower train
 yG1:-.33,yG2:-.41,yEp:-.5125,yFly:-.17,yDrum:.45, // planes of the tower train
 RD:.153,XRUN:5.92,ZSH:4.70,RSH:.165,PCH:.050,DCH:.0125,GROOVE:.045,YF0:.345,N0:3.95, // weight chain
 WX:6.25,WY:.45,WZ0:3.76,WH:1.0,WR:.235,WEYE:.62,
 RFLY:.38,
 eOld:.010,xOld:5.30,
 xW:5.09,cW:.188,xSP:4.82,                         // worm gear
 xD:5.33,zDH:.694,                                 // dial arbors
 xBC:5.414,xBail:5.45,
 xM1:.15,x80:-.60,xM2:-2.62,
 xM3:-2.95,xJ2:-4.205,                             // tick camshaft drive
 xRise:-4.90,xSeat:-5.02,
 zGov:1.88,
};
const L=LAY;
// M1: 120-tooth mutilated wheel on S1, 20-tooth pinion on shaft IP, 80:20 to the read shaft
const cM=.0045*(120+20)/2,cR=.005*(80+20)/2;        // .315 , .25
{const y1=L.Y1,y2=L.YG; // circles about S1 (cM) and GD (cR), both at z .55
 const d=y1-y2,a=(cM*cM-cR*cR+d*d)/(2*d);L.YI=y1-a;L.ZI=L.Z1+Math.sqrt(cM*cM-a*a);L.cM=cM;L.cR=cR;}
// M3: mutilated wheel (15 teeth, ticks 22.2-25.2) -> J (3/4 rev) -> 48:36 -> tick camshaft TS (coaxial with S1, one rev per cycle)
L.cJ=.0035*(120+20)/2;L.phJ=50*DEG;L.YJ=L.Y1+L.cJ*Math.cos(L.phJ);L.ZJ=L.Z1+L.cJ*Math.sin(L.phJ);L.modJ=L.cJ/42;
// M2: mutilated wheel for the chain (ticks 18.8-22.3): the pinion makes half a turn, with core's own acceleration. 300/77 is the ratio while the speed is constant
L.r2M2=.05;L.r1M2=.05*300/77;L.cM2=L.r1M2+L.r2M2;L.YO2=L.Y1+L.cM2*Math.cos(60*DEG);L.ZO2=L.Z1+L.cM2*Math.sin(60*DEG);
L.YL3=.98;L.ZL3=.55;
{const rA=.0045*(70+20)/2,rB=.0045*(58+20)/2,dy=L.YL3-L.YO2,dz=L.ZL3-L.ZO2,d=Math.hypot(dy,dz),a=(rA*rA-rB*rB+d*d)/(2*d),h=Math.sqrt(rA*rA-a*a); // L2 on the rear side
 L.YL2=L.YO2+a*dy/d-h*dz/d;L.ZL2=L.ZO2+a*dz/d+h*dy/d;}
L.xV2=-4.315;L.yV2b=.80;L.zV2t=1.75;L.zHK1=.93;L.zHK2=1.52;L.xO2b=-2.70;L.xL2b=-2.775;
export const chx=x=>{const a=.12;x=Math.min(1,Math.max(0,x));return x<a?x*x/(2*a)/(1-a):x>1-a?1-(1-x)*(1-x)/(2*a)/(1-a):(x-a/2)/(1-a)}; // core's chain law
// ------------------------------------------------------------------------------------------------ arbors
export const ARB={
 S1:{ax:'x',p:[0,L.Y1,L.Z1]},TS:{ax:'x',p:[-4.6,L.Y1,L.Z1]},J:{ax:'x',p:[-3.6,L.YJ,L.ZJ]},
 O2:{ax:'x',p:[L.xM2,L.YO2,L.ZO2]},L2:{ax:'x',p:[-2.7,L.YL2,L.ZL2]},L3:{ax:'x',p:[-3.5,L.YL3,L.ZL3]},
 V2a:{ax:'z',p:[L.xV2,L.YL3,.6]},V2b:{ax:'z',p:[L.xV2,L.yV2b,1.6]},YS:{ax:'y',p:[L.xV2,.6,L.zV2t]},
 S0a:{ax:'x',p:[5.45,L.Y1,L.Z0+L.eOld]},S0b:{ax:'x',p:[5.05,L.Y1,L.Z0]},
 V:{ax:'z',p:[A4[0],L.Y1,.8]},A4:{ax:'y',p:[A4[0],0,A4[1]]},CA:{ax:'y',p:[A4[0],-.45,A4[1]]},
 A2:{ax:'y',p:[A2[0],-.37,A2[1]]},G1:{ax:'y',p:[A1[0],L.yG1,A1[1]]},DR:{ax:'y',p:[A1[0],L.yDrum,A1[1]]},
 CS:{ax:'x',p:[4.95,L.Y1+L.cW,L.Z0]},WS:{ax:'z',p:[L.xW,L.Y1+L.cW,.55]},
 DA:{ax:'y',p:[L.xD,0,L.Z1]},DH:{ax:'y',p:[L.xD,-.5,L.zDH]},
 GD:{ax:'x',p:[0,L.YG,L.ZG]},IP:{ax:'x',p:[0,L.YI,L.ZI]},
 GH:{ax:'y',p:[A4[0],-.05,L.zGov]},GS:{ax:'z',p:[A4[0],L.yFly,L.zGov]},
 SH:{ax:'y',p:[L.XRUN+L.RSH,L.WY,L.ZSH]},RG:{ax:'y',p:[A4[0],L.yEp,A4[1]]},PL:{ax:'y',p:[A4[0],L.yEp,A4[1]]},
};
// angles (rad, right handed about the + axis) of every arbor for a machine state
export const turnsOf=S=>S.P.n+S.t/24;                 // programme turns since the question began (the weight is wound up between questions)
export const tsTurns=(cyc,t)=>t<1.2?cyc-1+(t+1.8)/3:t<22.2?cyc:cyc+(t-22.2)/3;   // tick camshaft: one rev in ticks 22.2-25.2
export function speedOf(S){ // small steady speed signal: spin-up, spin-down and a droop under load
 if(S.speed!=null)return S.speed;const t=S.t,first=S.P.n===0;
 let s=1;if(first)s*=ramp(t,0,.9);if(S.P.stop)s*=1-ramp(t,23.3,24);
 const load=.75*ramp(t,18.8,19.3)*(1-ramp(t,21.8,22.4))+.45*ramp(t,17.2,17.6)*(1-ramp(t,18.1,18.5))+.10*(t>1&&t<17?Math.sin(PI*Math.min(1,(t%1)/.4375)):0);
 return s*(1+.010*Math.sin(TAU*S.turn*5)-.055*load);}
export function angles(S){const s0=S.s0,s1=S.s1,gd=S.gd,tr=turnsOf(S),ts=TAU*tsTurns(S.cycle,S.t),o2=PI*(S.cycle+S.chain/C.CHAIN),l3=-o2*3.5*2.9;
 return {S1:s1,TS:ts,J:-.75*ts,S0a:s0,S0b:s0,V:s0,A4:-s0,CA:-s0/5,A2:s0/15,G1:-s0/120,DR:-tr*TAU*.2,CS:-s0,WS:-s0,DA:-s1,DH:s1,GD:gd,IP:-gd/4,GH:-1.5*s0,GS:1.5*s0,SH:tr*TAU*.2*L.RD/L.RSH,RG:0,
  O2:-o2,L2:o2*3.5,L3:l3,V2a:2*l3,V2b:2*l3,YS:-2*l3};}
// ------------------------------------------------------------------------------------------------ gears. at = world coordinate along the axis
export const GEAR={
 G1:{arb:'G1',T:144,mod:.0045,at:L.yG1,w:.034},P1:{arb:'A2',T:18,mod:.0045,at:L.yG1,w:.040},
 G2:{arb:'A2',T:90,mod:.006,at:L.yG2,w:.028},P2:{arb:'CA',T:30,mod:.006,at:L.yG2,w:.034},
 RG:{arb:'RG',T:72,mod:.0055,at:L.yEp,w:.034,int:1},SU:{arb:'A4',T:18,mod:.0055,at:L.yEp,w:.031},PL:{arb:'PL',T:27,mod:.0055,at:L.yEp,w:.030},
 SP1:{arb:'S0b',T:40,mod:.0047,at:L.xSP,w:.024},SP2:{arb:'CS',T:40,mod:.0047,at:L.xSP,w:.024},
 M1:{arb:'S1',T:120,mod:.0045,at:L.xM1,w:.026},PI1:{arb:'IP',T:20,mod:.0045,at:L.xM1,w:.034},
 W80:{arb:'IP',T:80,mod:.005,at:L.x80,w:.026},PGD:{arb:'GD',T:20,mod:.005,at:L.x80,w:.034},
 M3:{arb:'S1',T:120,mod:.0035,at:L.xM3,w:.022},PJ3:{arb:'J',T:20,mod:.0035,at:L.xM3,w:.030},
 WJ:{arb:'J',T:48,mod:L.modJ,at:L.xJ2,w:.020},PTS:{arb:'TS',T:36,mod:L.modJ,at:L.xJ2,w:.024},
 M2:{arb:'S1',T:2*L.r1M2/.005,mod:.005,at:L.xM2,w:.024},PO2:{arb:'O2',T:20,mod:.005,at:L.xM2,w:.030},
 O2W:{arb:'O2',T:70,mod:.0045,at:L.xO2b,w:.020},L2P:{arb:'L2',T:20,mod:.0045,at:L.xO2b,w:.026},
 L2W:{arb:'L2',T:58,mod:.0045,at:L.xL2b,w:.020},L3P:{arb:'L3',T:20,mod:.0045,at:L.xL2b,w:.026},
 DG1:{arb:'DA',T:36,mod:.004,at:-.50,w:.014},DG2:{arb:'DH',T:36,mod:.004,at:-.50,w:.014},
};
// bevels: apex = world point, s = +1 if the apex lies toward + axis from the gear body
export const BEV={
 BV1:{arb:'A4',T:28,T2:28,mod:.005,face:.026,apex:[A4[0],L.Y1,A4[1]],s:1},BV2:{arb:'V',T:28,T2:28,mod:.005,face:.026,apex:[A4[0],L.Y1,A4[1]],s:1},
 BV3:{arb:'V',T:28,T2:28,mod:.005,face:.026,apex:[A4[0],L.Y1,L.Z0+L.eOld],s:-1},BV4:{arb:'S0a',T:28,T2:28,mod:.005,face:.026,apex:[A4[0],L.Y1,L.Z0+L.eOld],s:1},
 BW1:{arb:'CS',T:24,T2:24,mod:.005,face:.024,apex:[L.xW,L.Y1+L.cW,L.Z0],s:1},BW2:{arb:'WS',T:24,T2:24,mod:.005,face:.024,apex:[L.xW,L.Y1+L.cW,L.Z0],s:-1},
 BD1:{arb:'S1',T:24,T2:24,mod:.0045,face:.018,apex:[L.xD,L.Y1,L.Z1],s:1},BD2:{arb:'DA',T:24,T2:24,mod:.0045,face:.018,apex:[L.xD,L.Y1,L.Z1],s:1},
 BA:{arb:'GD',T:20,T2:20,mod:.006,face:.025,apex:[-4.757,L.YG,L.ZG],s:-1},
 BG1:{arb:'GH',T:24,T2:24,mod:.003,face:.013,apex:[A4[0],L.yFly,L.zGov],s:-1},BG2:{arb:'GS',T:24,T2:24,mod:.003,face:.013,apex:[A4[0],L.yFly,L.zGov],s:-1},
 BC1:{arb:'L3',T:48,T2:24,mod:.0035,face:.022,apex:[L.xV2,L.YL3,L.ZL3],s:-1},BC2:{arb:'V2a',T:24,T2:48,mod:.0035,face:.022,apex:[L.xV2,L.YL3,L.ZL3],s:1},
 BC3:{arb:'V2b',T:24,T2:24,mod:.004,face:.018,apex:[L.xV2,L.yV2b,L.zV2t],s:1},BC4:{arb:'YS',T:24,T2:24,mod:.004,face:.018,apex:[L.xV2,L.yV2b,L.zV2t],s:1},
};
// meshes, solved in this order: the second gear's phase is derived from the first one
export const MESH=[['G1','P1'],['G2','P2'],['SP1','SP2'],['W80','PGD'],['WJ','PTS'],['O2W','L2P'],['L2W','L3P'],['DG1','DG2'],['BV1','BV2'],['BV3','BV4'],['BW1','BW2'],['BD1','BD2'],['BG1','BG2'],['BC1','BC2'],['BC3','BC4']];
// mutilated wheels: the driven arbor carries a locking plate with concave arcs; rollers on the wheel start / stop it in slots generated from their own path, a locking disc holds it.
//  law(t): pinion angle (0 at the beginning of the first window), win: windows of ticks, rollers: {q, psi: angle ahead of the line of centres at tick t}
const clampn=(t,w)=>w.reduce((n,[a,b])=>n+Math.max(0,Math.min(t,b)-a),0);
const mu4=(pin,win,k,at,arm)=>({pin,win,lobes:4,RL:.2522*k,Ro:.0705*k,rho:.0052*k,at,arm,law:t=>-clampn(t,win)*TAU/4,rollers:win.map(w=>({q:.2850*k,psi:6*DEG,t:w[1]})),slots:win.length,w:.014});
export const MUT={M1:mu4('PI1',[[1,17],[23,24]],1,.188,.2055),M3:mu4('PJ3',[[22.2,25.2]],.0035/.0045,-2.918,-2.9005),
 M2:{pin:'PO2',win:[[18.8,22.3]],lobes:2,RL:.1795,Ro:.084,rho:.006,at:L.xM2+.036,arm:L.xM2+.0535,law:t=>-PI*chx((t-18.8)/3.5),rollers:[{q:.195,psi:-12*DEG,t:18.8},{q:.195,psi:12*DEG,t:22.3}],slots:2,w:.014}};
// tooth crossings of the line of centres (tick of each tooth)
MUT.M1.teeth=[...Array(80)].map((_,k)=>1+.2*(k+1)).concat([...Array(5)].map((_,k)=>23+.2*(k+1)));
MUT.M3.teeth=[...Array(15)].map((_,k)=>22.2+.2*(k+1));
MUT.M2.teeth=[...Array(9)].map((_,k)=>18.8+3.5*(.06+.88*(k+1)/10));
MUT.M1.tips={0:.15,78:.15,79:-.95,80:.15,83:.15,84:-.95};MUT.M3.tips={0:.15,13:.15,14:-.95};MUT.M2.tips={0:0,8:0};
export const PH={};
export const beta=(a,b)=>{const A=ARB[a.arb],B=ARB[b.arb],d=sub(B.p,A.p);d[FR[A.ax].k]=0;return angIn(A.ax,d)};
// tooth coordinate sum that must be 1/2 (mod 1) for an external pair ; returns the phase error in pitches (-.5...5]
export function meshErr(na,nb,th){ // th: arbor angles
 const wrap=x=>{x=mod1(x,1);return x>.5?x-1:x};
 if(GEAR[na]){const a=GEAR[na],b=GEAR[nb],be=beta(a,b);const u1=(be-th[a.arb]-PH[na])*a.T/TAU,u2=(be+PI-th[b.arb]-PH[nb])*b.T/TAU;return wrap(u1+u2-.5);}
 const a=BEV[na],b=BEV[nb],aa=ARB[a.arb].ax,ab=ARB[b.arb].ax;
 const b1=angIn(aa,mul(FR[ab].a,-b.s)),b2=angIn(ab,mul(FR[aa].a,-a.s));
 const u1=a.s*(b1-th[a.arb]-PH[na])*a.T/TAU,u2=b.s*(b2-th[b.arb]-PH[nb])*b.T/TAU;return wrap(u1+u2-.5);}
const zero=new Proxy({},{get:()=>0});
for(const k of ['G1','G2','SP1','W80','WJ','O2W','L2W','DG1','BV1','BV3','BW1','BD1','BG1','BC1','BC3','SU','RG','PL'])PH[k]=0;
export function solve(a,b){PH[b]=0;const e=meshErr(a,b,zero);const B=GEAR[b]||BEV[b];PH[b]=(GEAR[b]?1:B.s)*e*TAU/B.T;}
for(const [a,b] of MESH)solve(a,b);
PH.BA=PI/BEV.BA.T;                                   // A_iface: gap straight down at S.gd=0
for(const [m,u] of Object.entries(MUT)){const g=GEAR[m],p=GEAR[u.pin];u.beta=beta(g,p);u.c=(g.T+p.T)*g.mod/2;u.t0=u.win[0][0];
 // arm tips pass over the hub on the outer face of the locking plate ; where no wall would be left the hub is a thin washer in the 3 mm between plate and arms
 u.tip=.0042;u.tipR=Math.max(...u.rollers.map(r=>r.q))+u.rho+u.tip;u.rs=.014;u.hub=Math.min(.022,.32*u.Ro,u.c-u.tipR-.0015);u.hubL=.008;if(u.hub<.0165){u.hub=Math.min(.022,.32*u.Ro);u.hubL=.0022;}
 u.ang=u.teeth.map(t=>u.beta-TAU*t/24);              // angle of each tooth on the wheel (S1 frame, S1 = 0)
 PH[m]=0;PH[u.pin]=mod1((u.beta+PI)*p.T/TAU-.5,1)*TAU/p.T;} // a gap of the pinion faces the wheel while it rests
export const mutPin=(m,t)=>{const u=MUT[m];if(m=='M3'&&t<12)t+=24;return u.law(t)+(m=='M3'&&t>=24?0:0);};
// epicyclic: planet k sits at CA+2pi k/3 ; its tooth 0 angle follows from the fixed ring, the sun's from both
export const planetAng=(ca,k)=>{const g=ca+TAU*k/3;return {g,a:g-72/27*(g-PH.RG)}};
// worm: right handed, lead pi*mod ; crest at z=.55+z0+lead*a/2pi (a local angle). wheel tooth on +y at S1=0
export const WORM={mod:.0125,T:24,rw:.038,lead:PI*.0125};WORM.lam=Math.atan(WORM.lead/(TAU*WORM.rw));WORM.z0=-.25*WORM.lead;
// ------------------------------------------------------------------------------------------------ Oldham coupling between S0a (10 mm high) and S0b
export function oldham(th){const oa=[L.xOld,L.Y1,L.Z0+L.eOld],ob=[L.xOld,L.Y1,L.Z0],u=dirOf('x',th),k=dot(sub(ob,oa),u);return {p:add(oa,mul(u,k)),a:th};}
// ------------------------------------------------------------------------------------------------ chain drive shaft with two Hooke joints
export function hooke(th){const p0=[L.xV2,L.YL3,L.zHK1],p1=[L.xV2,L.yV2b,L.zHK2],d=norm(sub(p1,p0)),a=[Math.cos(th),Math.sin(th),0],b=norm(cross(d,a)),n=norm(cross(a,b));
 return {p0,p1,d,a,b,qs:qFrame(a,norm(cross(n,a)),n),qm:qFrame(b,cross(d,b),d),len:Math.hypot(...sub(p1,p0))};}
// ------------------------------------------------------------------------------------------------ weight, chain, sheave
L.RDh=Math.hypot(L.RD,L.GROOVE/TAU);
{const W0=L.N0*TAU*L.RDh,yT=L.YF0+L.GROOVE*L.N0,Lr=Math.hypot(L.ZSH-A1[1],L.WY-yT);const tot=W0+Lr+PI*L.RSH+(L.ZSH-(L.WZ0+L.WEYE));L.NCH=Math.round(tot/L.PCH);L.LCH=L.NCH*L.PCH;}
export function chainState(S){const Th=turnsOf(S)*TAU*.2,fT=L.N0*TAU-Th,W=fT*L.RDh,yT=L.YF0+L.GROOVE*fT/TAU,dz=L.ZSH-A1[1],dy=L.WY-yT,Lr=Math.hypot(dz,dy);
 const zEye=L.ZSH-(L.LCH-W-Lr-PI*L.RSH);return {Th,fT,W,yT,Lr,dz,dy,zEye,zW:zEye-L.WEYE};}
export function chainPt(c,s){ // s from the anchor on the drum ; returns point and unit tangent
 if(s<c.W){const f=s/L.RDh,a=-(c.fT-f),y=L.YF0+L.GROOVE*f/TAU,k=L.GROOVE/TAU/L.RDh,h=L.RD/L.RDh;return {p:[A1[0]+L.RD*Math.cos(a),y,A1[1]+L.RD*Math.sin(a)],t:[-Math.sin(a)*h,k,Math.cos(a)*h],n:[Math.cos(a),0,Math.sin(a)]};}
 s-=c.W;if(s<c.Lr){const u=s/c.Lr;return {p:[L.XRUN,c.yT+c.dy*u,A1[1]+c.dz*u],t:[0,c.dy/c.Lr,c.dz/c.Lr],n:[1,0,0]};}
 s-=c.Lr;if(s<PI*L.RSH){const a=PI-s/L.RSH;return {p:[L.XRUN+L.RSH+L.RSH*Math.cos(a),L.WY,L.ZSH+L.RSH*Math.sin(a)],t:[Math.sin(a),0,-Math.cos(a)],n:[-Math.cos(a),0,-Math.sin(a)]};}
 s-=PI*L.RSH;return {p:[L.XRUN+2*L.RSH,L.WY,L.ZSH-s],t:[0,0,-1],n:[1,0,0]};}
// ------------------------------------------------------------------------------------------------ bail: cam on S1, rear lever, link, pushrod
export const BAIL={rD:.272,th:15*DEG,b:.065,tau:12*DEG,l:.12,rho:.011};
{const b=BAIL,rh=[Math.cos(b.th),Math.sin(b.th)],tt=[-Math.sin(b.th),Math.cos(b.th)];
 b.R0=[L.Y1+b.rD*rh[0],L.Z1+b.rD*rh[1]];b.P=[b.R0[0]+b.b*(Math.sin(b.tau)*rh[0]-Math.cos(b.tau)*tt[0]),b.R0[1]+b.b*(Math.sin(b.tau)*rh[1]-Math.cos(b.tau)*tt[1])];
 let a=b.P[0]-L.Y1;for(let i=0;i<30;i++){const fm=Math.asin(.075/a);a=b.P[0]-L.Y1+a*(1-Math.cos(fm))/2;}b.a=a;
 b.pinZ=f=>{const y=b.P[0]-a*Math.cos(f),z=b.P[1]-a*Math.sin(f);return z+Math.sqrt(b.l*b.l-(y-L.Y1)**2);};b.zF0=b.pinZ(0)-.003; // foot pin of the rod at d=0
 b.solve=d=>{let lo=-.6,hi=.6;for(let i=0;i<50;i++){const m=(lo+hi)/2;if(b.pinZ(m)>b.zF0+d)lo=m;else hi=m;}return (lo+hi)/2;};b.fD=b.solve(.072);b.w0=Math.atan2(b.R0[1]-b.P[1],b.R0[0]-b.P[0]);}
export function bailState(d){const b=BAIL,f=b.solve(d),w=b.w0+(f-b.fD);return {f,E:[b.P[0]-b.a*Math.cos(f),b.P[1]-b.a*Math.sin(f)],R:[b.P[0]+b.b*Math.cos(w),b.P[1]+b.b*Math.sin(w)],zF:b.zF0+d,w};} // (y,z) of the rod-arm end, roller
export const bailD=cam=>cam/5;
export const bailCamOf=t=>.36-.75*ramp(t,17.15,18.1)*(1-ramp(t,18.4,19.1)); // the cam itself (unforced)
// ------------------------------------------------------------------------------------------------ tick cams : riser and pusher (translating roller tappets toward -y)
export const TAP={rb:.115,rho:.012,len:.173,y0:.40};  // butt end y0-d , roller centre y0+len-d
export const riseD=t=>.04*ramp(t,.42,.6)*(1-ramp(t,.78,.96)),seatD=t=>.04*ramp(t,22.62,22.8)*(1-ramp(t,22.82,23));
// ------------------------------------------------------------------------------------------------ governor (spindle at A4 x, y=yFly)
export const GOV={x:A4[0],y:L.yFly,zT:2.50,e:.022,La:.246,Lb:.19,k:.80,p0:24*DEG,dG:.032,ball:.044,bo:.012,lw:.005,ly:.0073,   // ball: radius, centre below the end of the arm ; link plates: half width, inner face
 H:[5.50,0],fa:.12,ra:.14,RLx:0};
GOV.psi=sp=>{const c=Math.min(Math.cos(GOV.p0),GOV.k/Math.max(sp*sp,1e-6));return Math.acos(Math.max(.3,c));};
GOV.zS=psi=>GOV.zT-2*GOV.Lb*Math.cos(psi);
GOV.zH=GOV.zS(GOV.psi(1))-GOV.dG;                    // lever pivot height: level at nominal speed
// friction shoe on the rim at angle 125 deg (from +x toward +z), lever pivoted up right of it
{const a=125*DEG,t=[Math.sin(a),-Math.cos(a)],r=[Math.cos(a),Math.sin(a)],R=L.RFLY+.030;GOV.sa=a;GOV.SP=[A4[0]+R*r[0]+.21*t[0],A4[1]+R*r[1]+.21*t[1]]; // pivot (x,z)
 GOV.pin=[A4[0]+R*r[0]-.06*t[0],A4[1]+R*r[1]-.06*t[1]];GOV.shoeArm=.21;GOV.pinArm=Math.hypot(GOV.pin[0]-GOV.SP[0],GOV.pin[1]-GOV.SP[1]);GOV.pinA=Math.atan2(GOV.pin[1]-GOV.SP[1],GOV.pin[0]-GOV.SP[0]);
 GOV.rodL=Math.hypot(GOV.H[0]-GOV.ra-GOV.pin[0],GOV.zH-GOV.pin[1])+.003;} // at nominal speed the spring in the rod is already 3 mm compressed: the shoe just rubs
export function govState(sp){const g=GOV,psi=g.psi(sp),zS=g.zS(psi),zG=zS-g.dG,a=Math.asin(Math.max(-.6,Math.min(.6,(zG-g.zH)/g.fa)));const U=[g.H[0]-g.ra*Math.cos(a),g.zH-g.ra*Math.sin(a)];
 // shoe lever angle eta (cw lift) if the rod were rigid
 let lo=-.3,hi=.6;const f=e=>{const p=[g.SP[0]+g.pinArm*Math.cos(g.pinA-e),g.SP[1]+g.pinArm*Math.sin(g.pinA-e)];return Math.hypot(U[0]-p[0],U[1]-p[1])-g.rodL;}; // larger e -> pin higher -> shorter
 for(let i=0;i<50;i++){const m=(lo+hi)/2;if(f(m)>0)lo=m;else hi=m;}const er=(lo+hi)/2,eta=Math.max(0,er);const V=[g.SP[0]+g.pinArm*Math.cos(g.pinA-eta),g.SP[1]+g.pinArm*Math.sin(g.pinA-eta)];
 return {psi,zS,zG,a,U,V,eta,comp:g.rodL-Math.hypot(U[0]-V[0],U[1]-V[1])};}
// ------------------------------------------------------------------------------------------------ main brake + starting lever (plane y=yFly), x-z angles counted counter-clockwise seen from the front
export const BRK={B:[6.035,.985],sh:.315,lo:.28,Q:[6.30,.66],h:.050,run:-16*DEG,x0:L.RFLY+A4[0]};
{const b=BRK;b.D0=[b.B[0],b.B[1]-b.lo];b.stop=12*DEG;b.K=l=>[b.Q[0]+b.h*Math.sin(l),b.Q[1]+b.h*Math.cos(l)];const k=b.K(b.stop);b.lk=Math.hypot(k[0]-b.D0[0],k[1]-b.D0[1]);}
BRK.la=-14.7*DEG;BRK.br1=(BRK.la-BRK.run)/(BRK.stop-BRK.run); // starting lever after the catch has let go: the detent roller lies on the stop disc
export const brakeOf=S=>S.P.n===0?1-ramp(S.t,0,.5):S.P.stop?(S.t<=18.24?BRK.br1*ramp(S.t,18.14,18.24):(stopLever(S.t)-BRK.run)/(BRK.stop-BRK.run)):0;
export function brakeState(br){const b=BRK,l=b.run+(b.stop-b.run)*br,K=b.K(l);let lo=-.4,hi=.4; // chi: ccw, 0 = shoe on the rim
 const D=c=>[b.B[0]+b.lo*Math.sin(c),b.B[1]-b.lo*Math.cos(c)];for(let i=0;i<50;i++){const m=(lo+hi)/2,d=D(m);if(Math.hypot(K[0]-d[0],K[1]-d[1])>b.lk)lo=m;else hi=m;}
 const chi=(lo+hi)/2;return {l,K,chi,D:D(chi)};}
// ------------------------------------------------------------------------------------------------ question / answer lever and the prop under the bail rod
export const QA={x:5.469,y:-.655,z:.145,h:.075,amp:16*DEG,zr:.22,ry:.636,rz:.47,dn:.25};
Object.assign(QA,{Rq:.185,Rn:.1872,rn:.0064,rp:.0060});
QA.zb=BAIL.zF0+.072+.0615-.006;QA.up=QA.zb-QA.rz;QA.bm=QA.up/QA.dn*QA.h*Math.sin(QA.amp); // bolt: its top carries the collar of the resting rod ; half its travel
export function qaOf(S){const q=S.P.forced!=null,last=q&&S.P.choice===2;let a=q?0:1;if(last)a=ramp(S.t,20,20.8);if(S.P.stop)a=1-ramp(S.t,21.2,22);return a;} // 0 question, 1 answer
export function qaState(a){const q=QA,l=q.amp*(2*a-1),dy=q.h*Math.sin(l); // lever angle (+ = leaning away from the viewer = answer), travel of the rod
 const rk=Math.asin(dy/q.dn);const de=Math.asin(Math.sqrt(q.rn*q.rn-(q.Rn-q.Rq)**2)/q.Rq),e=Math.abs(Math.abs(l)-q.amp); // roller of the spring plunger: on the rim, over the edge of a notch, or down in it
 const rr=e>de?q.Rq+q.rp:Math.max(q.Rn-(q.rn-q.rp),q.Rq*Math.cos(de-e)+Math.sqrt(Math.max(0,q.rp*q.rp-(q.Rq*Math.sin(de-e))**2)));
 return {l,dy,rk,rr,bolt:-q.up*Math.sin(rk)};} // rocker angle, travel of the prop bolt (+ = under the collar)
// ------------------------------------------------------------------------------------------------ automatic stop: the gate wire of the full stop trips the catch of the starting lever; a detent then waits for the gap of the stop disc on the dial arbor
export const STP={DA:[L.xD,L.Z1],y:-.21,Rd:.085,rho:.012,V:[5.452,.72],rq:.27,a2:.07,   // disc, roller, detent pivot, rod arm, lower arm of the starting lever
 P:[6.4236,.966],rp:.005,r:.285,hp:.0055,tail:.060,yP:-.197,                             // pawl of the catch: pivot, pin of the lever (at r), half width
 xR:6.4836,yR:-.10875,fa:.08925,ra:.14875,hf:.055,rb:.004,                               // rocker pressing on the tail of the pawl
 gx:1.32,gy:.015,off:.0075,lA:.0525,lB:.065,yW:.040,zB:4.470,rP:.030,eyes:[2.48,3.58,4.68]};
{const s=STP,q=BRK.Q;s.pin=l=>[q[0]+s.r*Math.sin(l),q[1]+s.r*Math.cos(l)];s.low=l=>[q[0]-s.a2*Math.sin(l),q[1]-s.a2*Math.cos(l)];
 const p=s.pin(BRK.run);s.Ln=Math.hypot(p[0]-s.P[0],p[1]-s.P[1])-s.rp;s.phi0=Math.atan2(p[1]-s.P[1],s.P[0]-p[0]);
 const C0=[s.DA[0]+s.Rd+s.rho,s.DA[1]];s.cr=[C0[0]-s.V[0],C0[1]-s.V[1]];const rr=Math.hypot(...s.cr);s.cq=[s.cr[0]/rr*s.rq,s.cr[1]/rr*s.rq];
 const w=s.low(BRK.la);s.rod=Math.hypot(w[0]-s.V[0]-s.cq[0],w[1]-s.V[1]-s.cq[1]);
 s.zb0=s.P[1]+(s.hp+s.rb+.0012-(s.xR-s.P[0])*Math.sin(s.phi0))/Math.cos(s.phi0);s.zR=s.zb0+s.hf;s.xB=s.gx+s.off+s.lA;s.zW=s.zB+s.lB;s.PU=[s.xR-s.rP,s.zW-s.rP];}
const rot2=(v,a)=>[v[0]*Math.cos(a)-v[1]*Math.sin(a),v[0]*Math.sin(a)+v[1]*Math.cos(a)];
// distance of a point from the pawl's bar (a rectangle from the pivot to the nose) for the pawl angle f (up positive, pointing left)
export function pawlDist(p,f){const s=STP,x=p[0]-s.P[0],z=p[1]-s.P[1],u=-x*Math.cos(f)+z*Math.sin(f),w=x*Math.sin(f)+z*Math.cos(f);const du=Math.max(u-s.Ln,-u,0),dw=Math.abs(w)-s.hp;return dw>0||du>0?Math.hypot(du,Math.max(dw,0)):Math.max(u-s.Ln,dw);}
export function stopState(l,gw=0){const s=STP;
 const th=Math.asin(Math.min(.9,gw/s.lA)),om=Math.asin(s.lB*Math.sin(th)/s.ra);                 // bell crank, rocker
 const b=[s.xR,s.zR-s.fa*Math.sin(om)-s.hf*Math.cos(om)];                                           // ball of the rocker's finger (x,z)
 const A=b[0]-s.P[0],B=b[1]-s.P[1],R=Math.hypot(A,B);let f=Math.max(s.phi0,Math.asin(Math.min(1,(s.hp+s.rb)/R))-Math.atan2(B,A));
 const p=s.pin(l);if(pawlDist(p,f)<s.rp-1e-7){let lo=f,hi=f+.6;for(let i=0;i<50;i++){const m=(lo+hi)/2;if(pawlDist(p,m)<s.rp)lo=m;else hi=m;}f=hi;}
 const d=detentOf(l);return {th,om,f,b,p,...d};}
// detent lever: rod of constant length from the lower arm of the starting lever (angle a ccw: the pin moves right) ; C: roller, Q: pin of the rod, w: pin of the starting lever
export function detentOf(l){const s=STP,w=s.low(l);let lo=-.5,hi=.5;const F=a=>{const q=rot2(s.cq,a);return Math.hypot(w[0]-s.V[0]-q[0],w[1]-s.V[1]-q[1])-s.rod;};
 for(let i=0;i<50;i++){const m=(lo+hi)/2;if(F(m)>0)lo=m;else hi=m;}const a=(lo+hi)/2,c=rot2(s.cr,a),q=rot2(s.cq,a);
 return {a,w,Q:[s.V[0]+q[0],s.V[1]+q[1]],C:[s.V[0]+c[0],s.V[1]+c[1]]};}
// stop disc, in its own frame (dial arbor: local x = world x, local y = -world z, turning by -s1: the roller wanders in the sense of + angles). rim, rounded corner, straight flank on which the roller runs in, floor; the far side is cleared by the lever being thrown over by hand
const inDisc=(C,t)=>{const s=STP;return rot2([C[0]-s.DA[0],-(C[1]-s.DA[1])],TAU*t/24)};
{const s=STP;Object.assign(s,{te:23.93,be:22*DEG,rc:.0015});const C=inDisc(detentOf(BRK.stop).C,s.te),er=norm(C),et=[-er[1],er[0]];s.re=Math.hypot(...C);
 s.n=[et[0]*Math.cos(s.be)+er[0]*Math.sin(s.be),et[1]*Math.cos(s.be)+er[1]*Math.sin(s.be)];s.P0=[C[0]-s.rho*s.n[0],C[1]-s.rho*s.n[1]];s.h0=dot([...s.P0,0],[...s.n,0]);
 const D=s.h0-s.rc,R=s.Rd-s.rc,k=Math.sqrt(R*R-D*D),d=[s.n[1],-s.n[0]],o=dot([...er,0],[...d,0])>0?1:-1;s.K=[s.n[0]*D+d[0]*k*o,s.n[1]*D+d[1]*k*o];s.fl=s.re-s.rho-.0006;}   // K: centre of the corner, fl: radius of the floor
export function discDist(p){const s=STP,r=Math.hypot(...p),h=p[0]*s.n[0]+p[1]*s.n[1]-s.h0;if(r<=s.Rd-s.rc&&h<=-s.rc)return Math.max(r-s.Rd,h);
 const q=[p[0]/r*(s.Rd-s.rc),p[1]/r*(s.Rd-s.rc)];if(q[0]*s.n[0]+q[1]*s.n[1]-s.h0<=-s.rc)return r-s.Rd;
 const e=[p[0]-s.n[0]*(h+s.rc),p[1]-s.n[1]*(h+s.rc)];if(Math.hypot(...e)<=s.Rd-s.rc)return h;return Math.hypot(p[0]-s.K[0],p[1]-s.K[1])-s.rc;}
export function stopLever(t){const F=l=>discDist(inDisc(detentOf(l).C,t))-STP.rho;let lo=BRK.la,hi=BRK.stop;if(t<22||F(lo+1e-6)<0)return lo;if(F(hi)>=0)return hi;for(let i=0;i<40;i++){const m=(lo+hi)/2;if(F(m)>=0)lo=m;else hi=m;}return lo;}
export function stopDisc(){const s=STP,N=1440,E=new Float64Array(N).fill(1),g=s.rho+.0008,o=[],pol=(r,a)=>o.push([r*Math.cos(a),r*Math.sin(a)]);
 for(let i=0;i<=600;i++){const u=-.07+.6*i/600,C=inDisc(detentOf(u<0?BRK.stop:BRK.run+(BRK.stop-BRK.run)*(1-ramp(u,0,.5))).C,u),q=Math.hypot(...C),a=Math.atan2(C[1],C[0]),w=Math.asin(g/q);
  for(let j=Math.ceil((a-w)/TAU*N);j<=(a+w)/TAU*N;j++){const d=j/N*TAU-a,v=g*g-(q*Math.sin(d))**2;if(v>=0){const k=mod1(j,N);E[k]=Math.min(E[k],q*Math.cos(d)-Math.sqrt(v));}}}
 const aK=Math.atan2(s.K[1],s.K[0]),an=Math.atan2(s.n[1],s.n[0]),C=inDisc(detentOf(BRK.stop).C,0),a0=Math.atan2(C[1],C[0]);let j1=Math.ceil(a0/TAU*N);while(E[mod1(j1,N)]<s.Rd)j1++;
 const n=360,s0=j1/N*TAU,s1=aK+TAU;for(let i=0;i<=n;i++)pol(s.Rd,s0+(s1-s0)*i/n);                                     // rim
 for(let i=1;i<=8;i++){const a=aK+(an-aK)*i/8;o.push([s.K[0]+s.rc*Math.cos(a),s.K[1]+s.rc*Math.sin(a)]);}               // corner
 const d=[-s.n[1],s.n[0]],k=Math.sqrt(s.fl*s.fl-s.h0*s.h0),b=[[s.n[0]*s.h0+d[0]*k,s.n[1]*s.h0+d[1]*k],[s.n[0]*s.h0-d[0]*k,s.n[1]*s.h0-d[1]*k]].sort((x,y)=>Math.hypot(x[0]-s.P0[0],x[1]-s.P0[1])-Math.hypot(y[0]-s.P0[0],y[1]-s.P0[1]))[0];o.push(b); // foot of the flank
 const ab=Math.atan2(b[1],b[0]);for(let a=Math.ceil(ab/TAU*N);a<j1;a++)pol(Math.min(s.Rd,Math.max(s.fl,E[mod1(a,N)]>.5?s.fl:E[mod1(a,N)])),a/N*TAU);                         // floor and the far side
 return o;}
