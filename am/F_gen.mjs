// F_gen.mjs : layout + outlines of station F as JSON on stdout (read by st_F.py)
import * as K from './F_kin.js';import * as O from './F_out.js';
const {PI,TAU,LAY:L}=K,r6=x=>Math.round(x*1e6)/1e6,P2=l=>l.map(p=>[r6(p[0]),r6(p[1])]);
const gears={},out={};
for(const [n,g] of Object.entries(K.GEAR)){if(K.MUT[n])continue;const k=`${g.T}_${g.mod.toFixed(6)}_${g.int||0}`;if(!gears[k])gears[k]=P2(O.gearOutline({T:g.T,mod:g.mod,int:g.int,nf:3}));out[n]=k;}
const mut={};for(const n of Object.keys(K.MUT)){const u=K.MUT[n],g=K.GEAR[n];mut[n]={wheel:P2(O.mutOutline(n).pts),plate:P2(O.lockPlate(n).pts),disc:P2(O.simplify(O.lockDisc(n).pts,.0002)),c:u.c,beta:u.beta,RL:u.RL,Ro:u.Ro,rho:u.rho,w:u.w,at:u.at,arm:u.arm,tip:u.tip,hub:r6(u.hub),hubL:u.hubL,
  roll:u.rollers.map(r=>({q:r.q,a:u.beta+r.psi-TAU*r.t/24})),ang:u.ang,rf:g.mod*g.T/2-1.25*g.mod,ra:g.mod*g.T/2+g.mod,teeth:[u.teeth[0],u.teeth[u.teeth.length-1]]};}
// cams (local angles of the arbor: u=-z, v=y)
const cams={};{const b=K.BAIL,path=[];for(let i=0;i<2880*2;i++){const t=24*i/5760,d=K.bailD(K.bailCamOf(t)),{R}=K.bailState(d);const u=-(R[1]-L.Z1),v=R[0]-L.Y1,a=-TAU*t/24;path.push([u*Math.cos(a)-v*Math.sin(a),u*Math.sin(a)+v*Math.cos(a)]);}
 cams.bail=P2(O.simplify(O.camOutline(path,b.rho,1440).pts,.00012));
 for(const [n,f] of [['rise',K.riseD],['seat',K.seatD]]){const pa=[];for(let i=0;i<5760;i++){const t=22.2+3*i/5760,d=f(t>=24?t-24:t),v=-(K.TAP.rb+K.TAP.rho+d),a=-TAU*i/5760;pa.push([-v*Math.sin(a),v*Math.cos(a)]);}
  cams[n]=P2(O.simplify(O.camOutline(pa,K.TAP.rho,1080).pts,.00012));}}
 cams.stop=P2(O.simplify(K.stopDisc(),.00006));
const strip=o=>JSON.parse(JSON.stringify(o,(k,v)=>typeof v==='number'?r6(v):typeof v==='function'?undefined:v));
console.log(JSON.stringify({LAY:strip(L),ARB:strip(K.ARB),GEAR:strip(K.GEAR),BEV:strip(K.BEV),PH:strip(K.PH),WORM:strip(K.WORM),BAIL:strip(K.BAIL),TAP:K.TAP,GOV:strip(K.GOV),BRK:strip(K.BRK),QA:strip(K.QA),STP:strip(K.STP),
 outl:gears,gearKey:out,mut,cams,ww:P2(O.gearOutline({T:K.WORM.T,mod:K.WORM.mod,nf:3,ded:1.2})),zW0:K.chainState({P:{n:0},t:0}).zW}));
