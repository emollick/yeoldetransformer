// F_test.mjs : checks of the drive (station F).   node F_test.mjs [fast]
//  ratios and half-tooth phases of every pair, overlap of the real tooth outlines, mutilated wheels (engagement window, locking, rollers), worm, cams, chain, couplings, nodes
import * as K from './F_kin.js';import * as O from './F_out.js';import * as F from './st_F.js';
import {Machine,C} from './core.js';import {VOC,model} from './frame.mjs';import {rot,sub,add} from './u.js';
const {TAU,PI,LAY:L,ARB,GEAR,BEV,MESH,MUT,PH}=K;let bad=0;const fast=process.argv.includes('fast');
const ok=(c,m)=>{if(!c)bad++;console.log((c?'ok   ':'FAIL ')+m)};const f=(x,n=3)=>x.toFixed(n);
const M=new Machine(model(),VOC);const Ps=M.session("IS THE TEA HOT ?".split(' ').map(w=>VOC.indexOf(w)),{T:.6});
const times=[];for(let t=0;t<24;t+=.037)times.push(t);
const each=fn=>{for(const ci of [0,3,7,Ps.length-1])for(const t of times){const S=M.state(Ps[ci],t);fn(S,ci,t);}};
// 1 ---- phases
{const worst={};each(S=>{const th=K.angles(S);for(const [a,b] of MESH){const e=Math.abs(K.meshErr(a,b,th));worst[a]=Math.max(worst[a]||0,e);}
  const M1on=(S.t>1&&S.t<17)||(S.t>23);if(M1on)worst.M1=Math.max(worst.M1||0,Math.abs(mutErr('M1',th,S.t)));
  const M3on=S.t>22.2||S.t<1.2;if(M3on)worst.M3=Math.max(worst.M3||0,Math.abs(mutErr('M3',th,S.t)));
  if(S.t>18.8+3.5*.12&&S.t<18.8+3.5*.88)worst.M2=Math.max(worst.M2||0,Math.abs(mutErr('M2',th,S.t)));});
 for(const [a,b] of MESH)ok(worst[a]<1e-6,`mesh ${a}-${b}: teeth ${(GEAR[a]||BEV[a]).T}:${(GEAR[b]||BEV[b]).T}, worst phase error ${worst[a].toExponential(1)} pitch`);
 for(const m of ['M1','M2','M3'])ok(worst[m]<2e-3,`mutilated ${m}: worst phase error while its teeth drive ${worst[m].toExponential(1)} pitch`);}
function mutErr(m,th,t){const u=MUT[m],g=GEAR[m],p=GEAR[u.pin];const a=K.wrapPi(u.beta-th[g.arb]-u.ang[0]);const u1=a*g.T/TAU,u2=(u.beta+PI-th[p.arb]-PH[u.pin])*p.T/TAU;let e=K.mod1(u1+u2-.5,1);return e>.5?e-1:e;}
// 2 ---- ratios
{const A=K.angles(M.state(Ps[6],5.0)),B=K.angles(M.state(Ps[6],5.5));const d=k=>B[k]-A[k];
 const R=(a,b,v)=>ok(Math.abs(d(a)/d(b)-v)<1e-9,`ratio ${a}:${b} = ${f(d(a)/d(b),5)} (want ${f(v,5)})`);
 R('A4','G1',120);R('A2','G1',-8);R('CA','A2',-3);R('A4','CA',5);R('S0b','S1',24);R('WS','S1',-24);R('GD','IP',-4);R('IP','S1',-6);R('GD','S1',24);R('GH','A4',1.5);}
// 3 ---- tooth outlines: overlap and gap over one pitch
{const pairs=[['G1','P1'],['G2','P2'],['SP1','SP2'],['W80','PGD'],['WJ','PTS'],['O2W','L2P'],['L2W','L3P'],['DG1','DG2']];
 for(const [a,b] of pairs){const ga=GEAR[a],gb=GEAR[b],A=O.gearOutline(ga),B=O.gearOutline(gb),be=K.beta(ga,gb),c=(ga.T+gb.T)*ga.mod/2,cen=[c*Math.cos(be),c*Math.sin(be)],q=[ga.T*ga.mod/2*Math.cos(be),ga.T*ga.mod/2*Math.sin(be)];
  const dd=sub(ARB[gb.arb].p,ARB[ga.arb].p);dd[K.FR[ARB[ga.arb].ax].k]=0;const cw=Math.hypot(...dd);let w=0,g=0;const n=fast?6:16;for(let i=0;i<n;i++){const ta=i/n*TAU/ga.T,tb=-ta*ga.T/gb.T;const PA=O.rotPts(A,ta+PH[a]),PB=O.rotPts(B,tb+PH[b],cen);w=Math.max(w,O.penetration(PA,PB,q,ga.mod*7).d);g=Math.max(g,O.gap(PA,PB,q,ga.mod*5));}
  ok(w<.02*ga.mod&&g<.12*ga.mod&&Math.abs(c-cw)<1e-9,`outlines ${a}-${b}: overlap ${f(w/ga.mod)} mod, largest gap ${f(g/ga.mod)} mod, centres ${f(cw,5)} (theory ${f(c,5)})`);}
 // epicyclic
 const ring=O.gearOutline({...GEAR.RG}),pl=O.gearOutline(GEAR.PL),su=O.gearOutline(GEAR.SU),Rp=45*.0055/2;let w1=0,w2=0;for(let i=0;i<(fast?6:18);i++){const s0=TAU*i/18*.37,th={A4:-s0,CA:-s0/5};for(let k=0;k<3;k++){const {g,a}=K.planetAng(th.CA,k),cen=[Rp*Math.cos(g),Rp*Math.sin(g)];const P=O.rotPts(pl,a+PH.PL,cen),Sx=O.rotPts(su,th.A4+PH.SU);
   w1=Math.max(w1,O.penetration(P,Sx,[.0495*Math.cos(g),.0495*Math.sin(g)],.03).d);for(const p of P)if(Math.hypot(...p)>.185&&!O.pip(p,ring))w2=Math.max(w2,O.dpoly(p,ring));}}
 ok(w1<1e-4,`epicyclic sun-planet overlap ${f(w1*1e3)} mm`);ok(w2<1e-4,`epicyclic planet-ring overlap ${f(w2*1e3)} mm`);}
// 4 ---- mutilated wheels
for(const m of ['M1','M2','M3']){const u=MUT[m],g=GEAR[m],p=GEAR[u.pin],A=O.mutOutline(m).pts,B=O.gearOutline(p),c=u.c,be=u.beta,cen=[c*Math.cos(be),c*Math.sin(be)],q=[g.T*g.mod/2*Math.cos(be),g.T*g.mod/2*Math.sin(be)];
 const law=t=>m=='M1'?u.law(Math.min(t,24))+(t>24?u.law(t-24):0):m=='M3'?u.law(t<12?t+24:t):u.law(t);
 // the machine's own pinion angle must be this law
 let e=0;for(const t of times){const S=M.state(Ps[5],t),th=K.angles(S);const th0=K.angles(M.state(Ps[5],m=='M3'?1.3:.5));let dlt=th[p.arb]-th0[p.arb]-(m=='M3'?(t<1.2?u.law(t+24)-u.law(25.2):u.law(t)):u.law(t));e=Math.max(e,Math.abs(dlt));}
 ok(e<1e-9,`${m}: pinion follows core exactly (max diff ${e.toExponential(1)} rad), drives only in ticks ${u.win.map(w=>w.join('-')).join(', ')} with ${u.teeth.length} teeth`);
 let w=0,wt=0;for(const [a,b] of u.win){const mid=(a+b)/2;for(let t=a-1;t<b+1;t+=(b-a>5&&t>a+1.5&&t<b-1.5)?.073:.02){const PA=O.rotPts(A,TAU*t/24),PB=O.rotPts(B,law(t)+PH[u.pin],cen);const d=O.penetration(PA,PB,q,g.mod*8).d;if(d>w){w=d;wt=t;}}}
 ok(w<.03*g.mod,`${m}: tooth overlap over the whole cycle ${f(w/g.mod)} mod (t ${f(wt,2)})`);
 const lp=O.lockPlate(m,fast?.0009:.0006),ld=O.lockDisc(m);w=0;for(let t=.005;t<24;t+=.04){const PA=O.rotPts(ld.pts,TAU*t/24),PB=O.rotPts(lp.pts,law(t),cen);w=Math.max(w,O.penetration(PA,PB,[(c-u.Ro*.8)*Math.cos(be),(c-u.Ro*.8)*Math.sin(be)],u.Ro*.9).d);}
 ok(w<1.5e-4,`${m}: locking plate / disc overlap ${f(w*1e3)} mm`);
 // every stop roller against the plate outline that Blender gets, over the whole cycle in steps of .01 tick ; arm tips against the hub and the shaft of the plate
 {let w=0,wt=0,wr=0;u.rollers.forEach((r,ri)=>{for(let i=0;i<2400;i++){const t=i/100,pp=O.pinPos(m,ri,t),x=pp[0]-cen[0],y=pp[1]-cen[1];if(Math.hypot(x,y)>u.Ro+u.rho+.002)continue;const a=-law(t),q2=[x*Math.cos(a)-y*Math.sin(a),x*Math.sin(a)+y*Math.cos(a)],d=O.dpoly(q2,lp.pts),pen=O.pip(q2,lp.pts)?u.rho+d:u.rho-d;if(pen>w){w=pen;wt=t;wr=ri;}}});
  ok(w<1.2e-4,`${m}: ${u.rollers.length} stop roller(s) against the locking plate over the whole cycle (.01 tick): deepest overlap ${f(w*1e3,2)} mm (roller ${wr}, t ${f(wt,2)})`);
  const free=u.c-u.tipR;ok(free-u.rs>8e-4&&(u.hubL<.0026||free-u.hub>8e-4)&&u.hub>u.rs+.002,`${m}: arm tips pass the driven shaft at ${f(free*1e3,1)} mm, its hub is r ${f(u.hub*1e3,1)} x ${f(u.hubL*1e3,1)} mm (${u.hubL<.0026?'washer under the arms':'clear by '+f((free-u.hub)*1e3,1)+' mm'})`);}
 const T1=u.win[u.win.length-1][1],play=[],rest=[];u.win.forEach((v,i)=>{const a=v[1],b=u.win[i+1]?.[0]??u.win[0][0]+24;rest.push(...(b-a>1.5?[a+.6,(a+b)/2,b-.5]:[(a+b)/2]));});for(const t of rest){for(const sg of [-1,1]){let d=0;for(;d<.6;d+=.002){if(O.penetration(O.rotPts(ld.pts,TAU*t/24),O.rotPts(lp.pts,law(t)+sg*d,cen),[(c-.06)*Math.cos(be),(c-.06)*Math.sin(be)],.07).d>2e-5)break;}play.push(d*57.3);}}
 ok(Math.max(...play)<1.8,`${m}: play of the locked pinion over every rest (t ${rest.map(x=>f(x,1)).join(', ')}) at most ${f(Math.max(...play),1)} deg`);
 const {full}=O.plateSDF(m);let gmin=9,gmax=0;u.rollers.forEach((r,ri)=>{const a=ri==0&&m=='M2'?r.t:r.t-.4,b=ri==0&&m=='M2'?r.t+.42:r.t;for(let t=a;t<=b;t+=.02){const th=law(t),pp=O.pinPos(m,ri,t),x=pp[0]-cen[0],y=pp[1]-cen[1];const v=full(x*Math.cos(-th)-y*Math.sin(-th),x*Math.sin(-th)+y*Math.cos(-th))-u.rho;gmin=Math.min(gmin,v);gmax=Math.max(gmax,v);}});
 ok(gmin>0&&gmax<4e-4,`${m}: roller clearance in its slot ${f(gmin*1e3,2)}..${f(gmax*1e3,2)} mm`);}
// 5 ---- worm: groove of the worm faces the wheel tooth
{const W=K.WORM;let e=0;each(S=>{const th=K.angles(S);const zt=(L.rw,.15)*0; // tooth nearest +y
  const tooth=K.mod1(th.S1-0,TAU/W.T),z=(tooth>PI/W.T?tooth-TAU/W.T:tooth)*.15; // its height over S1 along the pitch circle
  const a=-PI/2-th.WS;const cr=K.mod1(W.z0+W.lead*a/TAU-z,W.lead); // crest relative to tooth
  e=Math.max(e,Math.abs(cr-W.lead/2));});ok(e<1e-6,`worm 1:24: tooth in the middle of the groove within ${e.toExponential(1)} m; lead ${f(W.lead,5)} = pitch ${f(TAU*.15/24,5)}, lead angle ${f(W.lam*57.2958,2)} deg`);}
// 6 ---- cams
{const b=K.BAIL,path=[];for(let i=0;i<5760;i++){const t=24*i/5760,{R}=K.bailState(K.bailD(K.bailCamOf(t)));const u=-(R[1]-L.Z1),v=R[0]-L.Y1,a=-TAU*t/24;path.push([u*Math.cos(a)-v*Math.sin(a),u*Math.sin(a)+v*Math.cos(a)]);}
 const cam=O.simplify(O.camOutline(path,b.rho,1440).pts,.00004);let gm=0,pm=0;for(let t=.01;t<24;t+=(t>16.8&&t<19.4)?.01:.2){const {R}=K.bailState(K.bailD(K.bailCamOf(t)));const u=-(R[1]-L.Z1),v=R[0]-L.Y1,a=-TAU*t/24,p=[u*Math.cos(a)-v*Math.sin(a),u*Math.sin(a)+v*Math.cos(a)];const d=O.dpoly(p,cam)-b.rho;gm=Math.max(gm,d);pm=Math.max(pm,-d);}
 ok(gm<2e-4&&pm<2e-4,`bail cam: roller touches all the way round (gap ${f(gm*1e3)} mm, overlap ${f(pm*1e3)} mm)`);
 let e=0;each(S=>{if(S.forced)return;const z=K.bailState(K.bailD(S.bailCam)).zF-b.zF0;e=Math.max(e,Math.abs(z-S.bailCam/5));});ok(e<1e-6,`bail rod = S.bailCam/5 (max diff ${e.toExponential(1)} m), stroke ${f((.36+.39)/5,3)} m`);
 for(const [n,fn,dof] of [['rise',K.riseD,S=>.04*(S.rise+1.6)/4.6],['seat',K.seatD,S=>.04*S.seat]]){const pa=[];for(let i=0;i<5760;i++){const t=22.2+3*i/5760,v=-(K.TAP.rb+K.TAP.rho+fn(t>=24?t-24:t)),a=-TAU*i/5760;pa.push([-v*Math.sin(a),v*Math.cos(a)]);}const cam=O.simplify(O.camOutline(pa,K.TAP.rho,1080).pts,.00004);let gm=0,pm=0,df=0;
  for(let t=0;t<24;t+=.01){const S=M.state(Ps[7],t),d=fn(t);df=Math.max(df,Math.abs(d-dof(S)));const th=TAU*K.tsTurns(7,t),v=-(K.TAP.rb+K.TAP.rho+d);const p=[v*Math.sin(th),v*Math.cos(th)];const e=O.dpoly(p,cam)-K.TAP.rho;gm=Math.max(gm,e);pm=Math.max(pm,-e);}
  ok(gm<2e-4&&pm<2e-4&&df<1e-9,`${n} cam on the tick camshaft: contact gap ${f(gm*1e3)} mm, overlap ${f(pm*1e3)} mm, tappet = core within ${df.toExponential(1)} m`);}}
// 7 ---- weight and chain
{const z0=K.chainState(M.state(Ps[0],0)).zW,z1=K.chainState(M.state(Ps[Ps.length-1],23.99)).zW;ok(Math.abs(z0-z1-2.5)<.15*Ps.length/13,`weight falls ${f(z0-z1)} m over ${Ps.length} words (${f(z0)} -> ${f(z1)}), ${L.NCH} links`);
 let sp=0;for(const P of Ps)for(const t of [0,7,15,23]){const c=K.chainState(M.state(P,t));for(let i=1;i<L.NCH;i++){const a=K.chainPt(c,i*L.PCH),b=K.chainPt(c,(i+1)*L.PCH>L.LCH?L.LCH:(i+1)*L.PCH);const d=Math.hypot(...sub(a.p,b.p));sp=Math.max(sp,Math.abs(d-L.PCH));}}
 ok(sp<3e-4,`chain pitch kept within ${f(sp*1e3)} mm everywhere (drum, runs, sheave)`);
 const c0=K.chainState(M.state(Ps[4],3)),c1=K.chainState(M.state(Ps[4],4)),a0=K.angles(M.state(Ps[4],3)),a1=K.angles(M.state(Ps[4],4));const s=(c0.zW-c1.zW);ok(Math.abs(-(a1.DR-a0.DR)*L.RDh-s)<2e-4,`drum turn x radius = fall (${f(s*1e3,2)} mm per tick), sheave ${f((a1.SH-a0.SH)*L.RSH*1e3,2)} mm`);}
// 8 ---- couplings, chain drive
{let e1=0,e2=0,e3=0;each(S=>{const th=K.angles(S);const o=K.oldham(th.S0a),u=K.dirOf('x',th.S0a),v=K.dirOf('x',th.S0a+PI/2);const da=sub(o.p,[L.xOld,L.Y1,L.Z0+L.eOld]),db=sub(o.p,[L.xOld,L.Y1,L.Z0]);e1=Math.max(e1,Math.abs(K.dot(da,v)),Math.abs(K.dot(db,u)));
  e2=Math.max(e2,Math.abs(th.YS-(12.76*S.cycle+S.chain)/.20008050)/Math.max(1,Math.abs(th.YS)));const h=K.hooke(th.V2a);e3=Math.max(e3,Math.abs(K.dot(h.a,h.b)),Math.abs(K.dot(h.b,h.d)));});
 ok(e1<1e-12,`Oldham disc: both tongues stay in their slots (${e1.toExponential(1)} m)`);ok(e2<1e-6,`chain shaft = E's input angle (relative ${e2.toExponential(1)}; E's .20008050 rounded)`);ok(e3<1e-12,`Hooke joints: cross pins perpendicular (${e3.toExponential(1)})`);}
// 9 ---- governor, brake, levers stay in range
{let pr=[9,-9],et=[9,-9],cm=[9,-9];each(S=>{const G=K.govState(K.speedOf(S));pr=[Math.min(pr[0],G.psi),Math.max(pr[1],G.psi)];et=[Math.min(et[0],G.eta),Math.max(et[1],G.eta)];cm=[Math.min(cm[0],G.comp),Math.max(cm[1],G.comp)];});
 ok(pr[1]>pr[0]+.24,`governor arms ${f(pr[0]*57.3,1)}..${f(pr[1]*57.3,1)} deg, shoe lever lift ${f(et[0]*57.3,2)}..${f(et[1]*57.3,2)} deg, spring travel ${f(cm[0]*1e3,2)}..${f(cm[1]*1e3,2)} mm`);}
{const g=K.GOV;let d=9;for(let p=g.p0;p<42*PI/180;p+=.002){const e=g.La+g.bo-g.Lb;d=Math.min(d,Math.hypot(Math.max(0,e*Math.sin(2*p)-g.lw),g.ly)-g.ball);}ok(d>1e-3,`governor: balls clear the links by ${f(d*1e3,2)} mm or more from the closed pose (${f(g.p0*57.3,0)} deg) outwards`);
 let sg=9;for(const br of [1]){const r=K.brakeState(br);sg=Math.abs(r.chi)*K.BRK.sh;}ok(sg<3e-5,`main brake: shoe centre on the rim at STOP within ${f(sg*1e3,3)} mm`);}
// 10 --- nodes
{let n=0,nan=0;const seen=new Set();each(S=>{F.place(S,{node(a,p,q=[0,0,0,1]){seen.add(a);n++;if([...p,...q].some(e=>!Number.isFinite(e))||Math.abs(Math.hypot(...q)-1)>1e-6)nan++;},cord(a,p){if(p.some(e=>e.some(v=>!Number.isFinite(v))))nan++;}},M);});ok(nan==0,`${seen.size} nodes placed every frame, no NaN, unit quaternions`);}
// 11 --- automatic stop, question / answer lever
{const s=K.STP,b=K.BRK,Pe=Ps[Ps.length-1];ok(Pe.stop===true,`session ends with the full stop (cycle ${Pe.cycle})`);
 const disc=O.simplify(K.stopDisc(),.00002),lev=S=>b.run+(b.stop-b.run)*K.brakeOf(S);let pw=9,pin=9,ball=9,bg=0,dm=9,dg=0,rod=0,lift=0,rise=[9,-9];
 const gate=S=>S.forced||S.choice!==6?0:.011*S.trig;                      // D: full stroke of a gate wire
 const run=(P,t)=>{const S=M.state(P,t),l=lev(S),q=K.stopState(l,gate(S));
  pin=Math.min(pin,K.pawlDist(K.STP.pin(l),q.f)-s.rp);                                   // pin of the starting lever clear of the pawl
  const x=q.b[0]-s.P[0],z=q.b[1]-s.P[1],w=-x*Math.sin(q.f)*-1+z*Math.cos(q.f);              // ball of the rocker above the tail of the pawl (tail points right and falls as the nose rises)
  const wn=x*Math.sin(q.f)+z*Math.cos(q.f);ball=Math.min(ball,wn-s.hp-s.rb);if(q.f>s.phi0+1e-6&&gate(S)>.004&&t<18.14)bg=Math.max(bg,Math.abs(wn-s.hp-s.rb));
  const a=TAU*t/24,u=q.C[0]-s.DA[0],v=-(q.C[1]-s.DA[1]),c=[u*Math.cos(a)-v*Math.sin(a),u*Math.sin(a)+v*Math.cos(a)],d=O.dpoly(c,disc)-s.rho;dm=Math.min(dm,O.pip(c,disc)?-1:d);
  const ww=s.low(l);rod=Math.max(rod,Math.abs(Math.hypot(ww[0]-q.Q[0],ww[1]-q.Q[1])-s.rod));return {q,d,S,l};};
 for(const P of Ps)for(let t=0;t<24;t+=(P===Pe||P===Ps[0])?.01:.21){const r=run(P,t);if(P.stop&&t>18.26&&t<s.te)dg=Math.max(dg,r.d);if(!P.stop&&P!==Ps[0]&&Math.abs(r.l-b.run)>1e-9)lift++;}
 ok(pin>-2e-6,`catch: pin of the starting lever never cuts the pawl (min clearance ${f(pin*1e6,2)} um)`);ok(ball>-2e-6&&bg<2e-6,`rocker ball on the tail of the pawl: min ${f(ball*1e6,2)} um, contact while lifting within ${f(bg*1e6,2)} um`);
 ok(dm>-6e-5&&dg<2.5e-4,`detent roller on the stop disc: overlap ${f(Math.max(0,-dm)*1e3)} mm, largest gap while it rides (tick 18.3-23.93 of the last word) ${f(dg*1e3)} mm`);ok(rod<1e-9&&lift===0,`detent rod keeps its length (${rod.toExponential(1)} m); lever at RUN in every word but the first and the last`);
 const r0=run(Ps[3],20).q.C,r1=run(Pe,19).q.C,r2=run(Pe,23.95).q.C,rd=c=>Math.hypot(c[0]-s.DA[0],c[1]-s.DA[1]);ok(rd(r0)>s.Rd+s.rho+4e-4&&Math.abs(rd(r1)-s.Rd-s.rho)<3e-4&&rd(r2)<s.Rd,`roller radius RUN ${f(rd(r0)*1e3,2)}, on the rim ${f(rd(r1)*1e3,2)}, in the gap ${f(rd(r2)*1e3,2)} mm (disc ${f(s.Rd*1e3,1)})`);
 // prop: under the collar of the bail rod only while the question is keyed in
 let qb=0;for(const P of Ps)for(let t=0;t<24;t+=.1){const S=M.state(P,t),q=K.qaState(K.qaOf(S)),free=K.bailD(K.bailCamOf(t))<K.BAIL.fD*0+.0719,need=S.forced&&free;if(need&&q.bolt<K.QA.bm*.95)qb=Math.max(qb,1);if(!S.forced&&free&&q.bolt>-K.QA.bm*.95)qb=Math.max(qb,2);if(!(q.rr>=K.QA.Rn-(K.QA.rn-K.QA.rp)-1e-9&&q.rr<=K.QA.Rq+K.QA.rp+1e-9))qb=3;}
 ok(qb===0,`question / answer lever: prop under the collar in every keyed word while the cam falls away, withdrawn in every answered word (${qb})`);}
console.log(bad?`${bad} FAILED`:'ALL OK');process.exitCode=bad?1:0;
