// st_G.js : the tea, its thermometer, and the chain of bell cranks that carries its temperature to D's fulcrum link.
// The tea's temperature IS the sampling temperature T (0 cold .. 2 scalding). Every rod moves by exactly s = .02 (T-1) m:
// bell cranks have slotted arms at RC perpendicular to the rods (tan(phi) = s/RC in and out), rods run in straight guides.
import {X,Y,Z,qm,qa,rot,I,ZtoX,ZtoY} from './u.js';
import {ramp} from './core.js';
const pi=Math.PI,RAD=pi/180;
// --- geometry shared with st_G.py (keep in step)
const ZT=.70,CX=-2.245,CY=-1.63,RP=.02/(135*RAD),ZTEA=ZT+.0645,ZRK=ZT+.158,APX=ZT+.226,RC=.05,Y1=CY-RP-.0047,XB1=-1.828,ZB1=ZRK-RC,
 X2=XB1+RC,ZB2=.17,ZR=ZB2-RC,XB2=X2+RC,X4=-.425,XB4=X4-RC,YB4=.25,XB3=X4-RC,YB3=Y1+RC,RR=.011;
const ROLL=[['x',-1.60,Y1],['x',-1.10,Y1],['x',-.60,Y1],['y',X4,-1.38],['y',X4,-.95],['y',X4,-.55],['y',X4,-.262]];
const NSTEAM=6,LAM=.16;
// --- temperature shown by the thermometer (P.T of this cycle, reached by a smooth step over t 0..1 from the previous cycle's)
const seen=new Map();
export function teaT(S){
 if(S.T!=null)return S.T;                          // core may supply it
 const P=S.P,c=P.cycle;seen.set(c,P.T);
 const a=P.prev&&P.prev.T!=null?P.prev.T:(seen.has(c-1)?seen.get(c-1):P.T);
 return a+(P.T-a)*ramp(S.t,0,1);}
// rocker-slot relation: lever angle for a rod displaced by s
const lev=s=>Math.atan2(s,RC);
export const G={CX,CY,ZTEA,APX,XB1,ZB1};
export function place(S,out,M){
 const T=Math.max(0,Math.min(2.2,teaT(S)));
 const sD=.02*(T-1),s1=-sD;                        // D's link (+x when hotter); rack and long rods move the other way
 const th=-(135*RAD)*(T-1);                        // spindle: clockwise from above as the tea gets hotter
 // thermometer
 out.node('G.spindle',[CX,CY,0],Z(th));
 out.node('G.arbor',[CX,CY,APX],qm(ZtoY,Z(-th)));
 coil(out,th);
 // rack + R1, and the two rollers that back it
 out.node('G.r1',[CX+s1,CY-RP,ZRK]);
 for(const [k,x] of [[0,-.0115],[1,.0115]])out.node('G.rb'+k,[CX+x,Y1-.0093,ZRK],Z(s1/.0044));
 // bell cranks 1 and 2 (plates face the camera: local xy -> world xz, local z -> -y)
 const F=X(pi/2),b1=lev(s1);                       // F takes local y to world z
 out.node('G.bc1',[XB1,Y1-.0055,ZB1],qm(Y(b1),F));
 out.node('G.r2',[X2,Y1,-s1]);
 out.node('G.bc2',[XB2,Y1-.0055,ZB2],qm(Y(-b1),F));
 out.node('G.r3',[s1,Y1,ZR]);
 out.node('G.bc3',[XB3,YB3,ZR+.0055],Z(b1));
 out.node('G.r4',[X4,s1,ZR]);
 out.node('G.bc4',[XB4,YB4,0],Z(b1));
 out.node('G.r5',[sD,0,0]);                        // its eye is on D's pin (-.33+.02T,.30)
 const zc=ZR-(RR+.001),rr=RR-.0015;
 ROLL.forEach(([k,x,y],i)=>out.node('G.rol'+i,[x,y,zc],k=='x'?qm(ZtoY,Z(s1/rr)):qm(ZtoX,Z(-s1/rr))));
 // skin: a wrinkled film that comes up through the surface as the tea cools
 const cold=1-ramp(T,.06,.62);
 out.node('G.skin',[CX,CY,ZTEA-.00125+.00140*cold]);
 // steam: wandering tubes of vapour scroll upward for ever (period LAM); their density and height follow the temperature in the material
 // (they rise by themselves in film time S.wall, seconds, when it is given: the tea steams while the machine stands still)
 const w=S.wall!=null?S.wall*.37:S.turn;
 for(let i=0;i<NSTEAM;i++){
  const u=((w*(1.35+.21*(i%3)+.07*i)+i*.37)%1+1)%1;
  const a=2*pi*(i/NSTEAM)+w*(.21+.04*i)*(i%2?1:-1),r=.021+.007*Math.sin(i*2.1+w*1.1);
  out.node('G.steam'+i,[CX+r*Math.cos(a),CY+r*Math.sin(a),ZTEA-LAM+u*LAM],Z(a*1.3+w*.6*(i%2?-1:1)));}
}
// two bonded wires (brass outside, steel inside) wound as a helix: lower end fixed to the cage, upper end to the spindle collar.
// Developed length is constant, so the coil tightens as it winds up.
function coil(out,th){
 const N0=7,R0=.0134,z0=ZT+.0243,z1=ZT+.1105,w=.00085,n=Math.round(N0*20);
 const N=N0+th/(2*pi),R=R0*N0/N;
 const A=[],B=[];
 for(let i=0;i<=n;i++){const u=i/n,a=-2*pi*N0+(2*pi*N)*u;      // lower end at angle 0, upper end at angle th
  const z=z0+(z1-z0)*u,c=Math.cos(a),s=Math.sin(a);
  A.push([CX+R*c,CY+R*s,z]);B.push([CX+(R-2*w)*c,CY+(R-2*w)*s,z]);}
 out.cord('G.coilb',A,w,'brass');out.cord('G.coils',B,w,'steel');
}
