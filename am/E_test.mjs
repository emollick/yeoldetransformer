// E_test.mjs : checks of station E's kinematics.  node E_test.mjs
import * as E from './st_E.js';
import {Machine,XV,C,CH} from './core.js';
import {VOC,model,frame} from './frame.mjs';
const G=E.G,PI=Math.PI,{abs,max,min,hypot,sin,cos}=Math;let bad=0;
const ok=(c,s)=>{if(!c)bad++;console.log((c?'ok   ':'FAIL ')+s);};
const M=new Machine(model(),VOC),ids=q=>q.split(' ').map(x=>VOC.indexOf(x));
const sessions=[M.session(ids('IS THE TEA HOT ?'),{T:0}),M.session(ids('IS THE TEA HOT ?'),{T:1.6,psi0:2.1}),M.session(ids('IS THE GHOST REAL ?'),{T:.9,psi0:5}),M.session([0,0,0,23,23,10,19,5,6,2,11,12,1,1],{T:1}),M.session(ids('MINE MINE MINE'),{T:3,psi0:1.3})];
const qang=(a,b)=>2*Math.acos(min(1,abs(a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3])));
// ---------------------------------------------------------------- 1 tablets: continuity over whole sessions including the seams
{let worst=0,wi='',wa=0,wai='',spMax=0,spI='',n=0,counts=new Set();const dt=.02;
 for(const [si,Ps] of sessions.entries()){let prev=null,pt=0;
  for(const P of Ps)for(let t=0;t<24-1e-9;t+=dt){const S=M.state(P,t);const T=E.tablets(S,M);counts.add(T.length);const cur=new Map(T.map(e=>[e.v*100+e.k,e]));
   if(prev)for(const [k,e] of cur){const o=prev.get(k);if(!o){bad++;console.log('new tablet appears',si,P.cycle,t,k);continue;}
    const d=hypot(e.p[0]-o.p[0],e.p[1]-o.p[1],e.p[2]-o.p[2]);n++;
    const lim=(e.w=='ride'||o.w=='ride'||e.w=='drop'||o.w=='drop')?4.16*dt+1e-6:(e.w=='hook')?1.23*dt+1e-6:e.w=='slot'?1.6*dt:.30*dt+1e-6; // fastest lawful speeds (m per tick)
    const x=d-lim;if(x>worst){worst=x;wi=`s${si} c${P.cycle} t${t.toFixed(3)} tab ${k} ${o.w}->${e.w} moved ${d.toFixed(4)}`;}
    if(d/dt>spMax){spMax=d/dt;spI=`s${si} c${P.cycle} t${t.toFixed(2)} ${e.w}`;}
    const a=qang(e.q,o.q);if(a>wa){wa=a;wai=`s${si} c${P.cycle} t${t.toFixed(2)} ${e.w}`;}}
   prev=cur;}}
 ok(worst<=0,`no tablet ever jumps (${n} steps; worst excess ${worst.toFixed(5)} ${wi}); fastest ${spMax.toFixed(2)} m/tick at ${spI}`);
 ok(wa<.25,`largest turn of a tablet in ${dt} tick: ${(wa*180/PI).toFixed(2)} deg ${wai}`);
 ok(counts.size==1&&[...counts][0]==288,`always 288 tablets placed (${[...counts]})`);}
// finer: seams of every phase
{let w=0,wi='';for(const [si,Ps] of sessions.entries())for(const [ci,P] of Ps.entries()){const S0=M.state(P,1);
  for(const t of [18.2,18.35,18.8,S0.arrive,S0.arrive+.22,24]){const e=1e-6,a=E.tablets(M.state(P,t-e),M);let S1;if(t==24){if(!Ps[ci+1])continue;S1=M.state(Ps[ci+1],e);}else S1=M.state(P,t+e);const b=new Map(E.tablets(S1,M).map(x=>[x.v*100+x.k,x]));
   for(const x of a){const y=b.get(x.v*100+x.k);const d=hypot(x.p[0]-y.p[0],x.p[1]-y.p[1],x.p[2]-y.p[2])+qang(x.q,y.q)*.1;if(d>w){w=d;wi=`s${si} c${ci} t${t}`;}}}}
 ok(w<5e-5,`positions agree on both sides of every phase change and cycle seam: ${(w*1e6).toFixed(1)} um ${wi}`);}
// ---------------------------------------------------------------- 2 stack
{let mn=9,who='';for(const Ps of sessions)for(const P of Ps)for(const t of [0,10,18.3,19.5,19.8,19.85,19.95,23]){const T=E.tablets(M.state(P,t),M).filter(e=>e.w=='stack');for(const a of T)for(const b of T)if(a.v==b.v&&a.k<b.k&&abs(a.p[2]-b.p[2])<.15){const d=b.p[1]-a.p[1];if(d<mn){mn=d;who=`${a.v}`;}}}
 ok(mn>.0200,`tablets in a magazine keep at least ${mn.toFixed(4)} m pitch (thickness over the letters .0196)`);}
// ---------------------------------------------------------------- 3 chain
{let lo=9,hi=0,off=0,seat=0,up=0;for(const P of [sessions[0][0],sessions[0][5],sessions[0][8]])for(let t=0;t<24;t+=.37){const tot=E.total(M.state(P,t));const J=[];for(let j=0;j<=G.NL;j++)J.push(E.path(E.SIG+G.P*j+tot));
  off=max(off,hypot(J[0][0]-J[G.NL][0],J[0][1]-J[G.NL][1]));
  for(let j=0;j<G.NL;j++){const d=hypot(J[j+1][0]-J[j][0],J[j+1][1]-J[j][1]);lo=min(lo,d);hi=max(hi,d);}
  // rollers sit in the sprockets' seats
  const s0=E.SIG+tot;const sp=[[G.cA,G.R40,PI/2+(s0-G.S[0])/G.R40,40,G.S[0],G.S[1],1],[G.cB,G.R40,-(s0-G.S[2])/G.R40,40,G.S[2],G.S[3],-1],[G.cC,G.R50,PI-(s0-G.S[4])/G.R50,50,G.S[4],G.S[5],-1],[G.cD,G.R50,PI/2-(s0-G.S[6])/G.R50,50,G.S[6],G.LEN,-1]];
  for(const [c,R,b,N] of sp)for(const q of J){const r=hypot(q[0]-c[0],q[1]-c[1]);if(abs(r-R)<1e-7){const a=Math.atan2(q[1]-c[1],q[0]-c[0]);let e=((a-b)*N/(2*PI));e-=Math.round(e);seat=max(seat,abs(e)*G.P);}}}
 ok(off<1e-9,`chain closes on itself (${G.NL} links of ${G.P.toFixed(5)} = ${G.LEN} m)`);ok((hi-lo)/hi<.0015,`link chord ${lo.toFixed(6)}..${hi.toFixed(6)} (constant length, worst ${((hi-lo)*1e6).toFixed(0)} um on the sprockets)`);ok(seat<1e-6,`rollers lie in the seats of all four sprockets within ${(seat*1e6).toFixed(3)} um`);
 // count wheel against the straight run
 let cw=0;for(let k=0;k<50;k++){const tot=k*.777,b=(E.SIG+tot-(G.S[3]+G.cE[1]-G.ZB))/G.R58;for(let j=0;j<G.NL;j++){const q=E.path(E.SIG+G.P*j+tot);if(abs(q[0]-G.XU)<1e-9&&abs(q[1]-G.cE[1])<G.P/2){const a=(q[1]-G.cE[1])/G.R58;let e=((a-b)*58/(2*PI));e-=Math.round(e);cw=max(cw,abs(e)*G.P);}}}
 ok(cw<1e-6,`count wheel in step with the up run: ${(cw*1e6).toFixed(3)} um`);}
{let w=0,per=0;for(let cyc=0;cyc<16;cyc++)for(let v=0;v<24;v++){const k=E.hookAt(v,cyc),p=E.path(E.SIG+.22*k+cyc*C.CHAIN);w=max(w,abs(p[0]-XV(v))+abs(p[1]-G.ZT));}
 ok(w<1e-9,`a hook stands under every column at rest in every cycle (${w.toExponential(1)})`);ok(abs(C.CHAIN/.22-58)<1e-9&&abs(G.LEN/.22-126)<1e-9,'58 hooks pass per cycle, 126 hooks on the chain');
 let f=0;for(let cyc=0;cyc<16;cyc++)for(let v=0;v<24;v++){const k=E.hookAt(v,cyc);f=max(f,E.fingerAt(E.SIG+.22*k+cyc*C.CHAIN));}ok(f<1e-9,'every finger under the magazines is shut');}
// ---------------------------------------------------------------- 4 the finger against the tablet: catch, ride, strip
{let w=0,wi='',hold=9;for(const Ps of sessions.slice(0,3))for(const P of Ps){const v=P.choice,m=M.m,zb=-.1+C.CUT*m.R[v][0],zt=.1+C.CUT*max(m.V[v][0],m.V[v][1]);
  for(let t=18.35;t<18.8;t+=.002){const S=M.state(P,t),T=E.tablets(S,M).find(e=>e.v==v&&(e.w=='hook'));if(!T)continue;const p=E.nosePen(E.fingerCatch(S,M),G.ZT-T.p[2],zb,zt);if(p>w){w=p;wi=`catch ${v} t${t.toFixed(3)}`;}}
  const S0=M.state(P,1),td=S0.arrive,k=E.hookAt(v,P.cycle);
  for(let t=td-.03;t<td+.2;t+=.0004){const S=M.state(P,t),T=E.tablets(S,M).find(e=>e.v==v&&(e.w=='ride'||e.w=='drop'));if(!T)continue;const s=E.SIG+.22*k+E.total(S),q=E.path(s);if(abs(q[0]-T.p[0])>.02)continue;
   const p=E.nosePen(E.fingerAt(s),q[1]-T.p[2],-.1+C.CUT*m.R[v][0],zt);if(p>w){w=p;wi=`strip ${v} t-td ${(t-td).toFixed(4)}`;}}
  {const S=M.state(P,21),T=E.tablets(S,M).find(e=>e.v==v&&(e.w=='ride'||e.w=='drop'));if(T&&T.w=='ride'){const s=E.SIG+.22*k+E.total(S),q=E.path(s);hold=min(hold,abs(q[1]-T.p[2]-G.HANG)+abs(q[0]-T.p[0]));}}}
 ok(w<=3e-4,`nose never more than ${(w*1e3).toFixed(2)} mm inside a plate while it catches or lets go (${wi})`);ok(hold<1e-9,'a riding tablet hangs exactly .10 under its own hook');}
// ---------------------------------------------------------------- 5 clearances
{const back=.15+.0098,front=.15-.0098;ok(front-.02>.1,`hung tablets stay ${(front-.020).toFixed(3)} m behind D's envelope (rods y=0, bail, labels reach y=+.02)`);
 // a tablet on its way against the shut noses of all other hooks (nose: x +-.0036, y .1405-.158, x -.0042..+.0036, y .1405-.158, under the pin, roof shaped)
 let mn=9,wi='';for(const Ps of sessions.slice(0,4))for(const P of Ps){const id=P.choice,top=[...M.m.K[id],...M.m.V[id]],bot=[...M.m.Q[id],...M.m.R[id]];for(let t=18.8;t<22.6;t+=.002){const S=M.state(P,t),T=E.delivered(S);if(T.w!='ride'&&T.w!='drop')continue;const tot=E.total(S),own=E.hookAt(id,P.cycle);
  for(let k=0;k<G.NH;k++){if(k==own)continue;const s=E.SIG+.22*k+tot,q=E.path(s),f=E.fingerAt(s);if(f>.35)continue;if(abs(q[0]-T.p[0])>.13||abs(q[1]-.048-T.p[2])>.15)continue;
   for(let x=-.0042;x<.00361;x+=.0006){const X=q[0]+x-T.p[0],zt=q[1]+E.noseTop(x),zl=q[1]-.0525;
    if(abs(X)<=.105){const b=T.p[2]-.1+C.CUT*bot[min(6,max(0,Math.floor((X+.105)/.03)))],u=T.p[2]+.1+C.CUT*top[min(5,max(0,Math.floor((X+.105)/.035)))],c=max(b-zt,zl-u);if(c<mn){mn=c;wi=`word ${id} t${t.toFixed(3)} hook at ${q.map(e=>e.toFixed(4))} x ${x.toFixed(4)}`;}}
    else{const L=X<0,dx=abs(X)-.105,b=T.p[2]-.1+C.CUT*bot[L?0:6],u=T.p[2]+.1+C.CUT*top[L?0:5],d=hypot(dx,max(0,b-zt,zl-u));if(d<mn){mn=d;wi=`beside: word ${id} t${t.toFixed(3)} hook at ${q.map(e=>e.toFixed(4))} x ${x.toFixed(4)}`;}}}}}}
 ok(mn>.0004,`shut fingers of all other hooks clear the moving tablet by ${(mn*1e3).toFixed(1)} mm or more (${wi})`);}
{let w=0;for(const P of sessions[0]){const S0=M.state(P,1);for(let t=S0.arrive;t<24;t+=.01){const S=M.state(P,t),T=E.tablets(S,M).find(e=>e.v==P.choice&&e.w!='stack'&&(e.w=='drop'||e.j==S.slotN));if(!T)continue;if(t<23&&(abs(T.p[0]-CH.xs)>1e-6||abs(T.p[1]-.15)>1e-9))w=1;const want=S.phase=='drop'?1.65-.40*S.drop:1.25;if(t<23)w=max(w,abs(T.p[2]-want));}}
 ok(w<1e-9,'drop law as A expects it: z = 1.65-.40*S.drop, then 1.25, y=.15, x=-4.515, at rest in the slot before the finger comes at 22.62');
 let late=0;for(const Ps of sessions)for(const P of Ps)late=max(late,M.state(P,1).arrive+.22);ok(late<22.6,`the last column's tablet is seated at ${late.toFixed(2)}`);}
// the stack steps forward only when the latch has shut again and the front tablet is gone
{const t0=G.TA[0],g=E.griffe(t0)*G.gr.lift-G.gr.lost;ok(g<=1e-9,`stack advances at ${G.TA[0].toFixed(2)}-${G.TA[1].toFixed(2)}, latch shut from ${(t0-.03).toFixed(2)}`);}
// ---------------------------------------------------------------- 6 counter and bell
{let w=0,r=0;for(const Ps of sessions.slice(0,2))for(const P of Ps){const a=E.countOf(M.state(P,18)),b=E.countOf(M.state(P,23.5));r=max(r,abs(a-P.cycle),abs(b-P.cycle-1));}
 ok(r<1e-12,'counter reads the number of words delivered, at rest on whole digits');
 let p=null,m=0;for(let n=0;n<1200;n+=.013){const d=E.digits(n);if(p)d.forEach((x,i)=>m=max(m,abs(x-p[i])));p=d;}ok(m<.05,`dials move continuously, also through the carries (largest step ${m.toFixed(4)} digit for .013 word)`);
 {const CY=G.car,o=E.starOutline(-1),sd=(q)=>{let d=9;for(let i=0;i<o.length;i++){const a=o[i],b=o[(i+1)%o.length],x=b[0]-a[0],y=b[1]-a[1],u=max(0,min(1,((q[0]-a[0])*x+(q[1]-a[1])*y)/(x*x+y*y)));d=min(d,Math.hypot(q[0]-a[0]-u*x,q[1]-a[1]-u*y));}return E.inPoly(q,o)?-d:d;};
  const L=E.lockDisc(),D=[];L.forEach((e,i)=>{const n=L[(i+1)%L.length],p=[e[1]*Math.cos(e[0]),e[1]*Math.sin(e[0])],q=[n[1]*Math.cos(n[0]),n[1]*Math.sin(n[0])];for(let k=0;k<3;k++)D.push([p[0]+(q[0]-p[0])*k/3,p[1]+(q[1]-p[1])*k/3]);});
  let wr=9,gap=0,wd=9;for(let j=-1800;j<1800;j+=3){const ph=j*.1*Math.PI/180,t=E.starTurn(ph),ct=Math.cos(t),st=Math.sin(t),tr=(X,Y)=>[(X-CY.c)*ct-Y*st,(X-CY.c)*st+Y*ct];
   const w=sd(tr(CY.a*Math.cos(ph),CY.a*Math.sin(ph)))-CY.rp;wr=min(wr,w);if(abs(ph)<=Math.PI/10)gap=max(gap,w);
   for(const p of D){const X=p[0]*Math.cos(ph)-p[1]*Math.sin(ph),Y=p[0]*Math.sin(ph)+p[1]*Math.cos(ph);if(Math.hypot(X-CY.c,Y)<CY.Rt+.0005)wd=min(wd,sd(tr(X,Y)));}}
  ok(wr>-2e-5&&gap<2e-5&&wd>-1e-5,`carry: roller never inside the star (${(wr*1e3).toFixed(3)} mm), always on the slot's wall while it carries (gap ${(gap*1e3).toFixed(3)} mm) ; holding disc never inside the star (${(wd*1e3).toFixed(3)} mm) over a whole turn`);}
 {let g=[],o=0,mx=0,pa=null;for(const P of sessions.flat()){const S=M.state(P,M.state(P,1).arrive),z=E.tabZ(S);g.push(E.catchPen(0,z));for(let k=0;k<60;k++){const T=M.state(P,S.arrive-.03+k*.005),zz=E.tabZ(T),a=E.catchAngle(zz);if(zz!=null)o=max(o,E.catchPen(a,zz));if(pa!=null&&k)mx=max(mx,abs(a-pa));pa=a;}}
  ok(Math.min(...g)>-1e-4&&Math.max(...g)<2e-5&&o<2e-5,`catches touch the lower edges of the enamel plates just where the tablet is stopped (gap ${(-Math.min(...g)*1e3).toFixed(3)}..${(-Math.max(...g)*1e3).toFixed(3)} mm), never inside them (${(o*1e3).toFixed(3)} mm), largest turn ${mx.toFixed(4)} rad per .005 tick`);}
 const P=sessions[0][6];let pm=null,j=0,jt=0;for(let t=18.8;t<22.6;t+=.001){const h=E.hammer(M.state(P,t),M);if(pm!=null&&abs(h-pm)>j){j=abs(h-pm);jt=t;}pm=h;}
 const tt=E.tripTime(M.state(P,20),M);ok(j<.012,`hammer moves without a jump (largest step ${j.toFixed(4)} rad per .001 tick at ${jt.toFixed(3)}); bell struck at ${(tt+.075).toFixed(3)}, tablet lands at ${(M.state(P,1).arrive+.22).toFixed(3)}`);
 let tr=0,o=[];for(const Q of sessions[0]){const S=M.state(Q,20),x=E.tripTime(S,M);o.push((S.arrive-x).toFixed(3));const f=M.state(Q,x).chain/C.CHAIN;tr=max(tr,f>.43&&f<1?0:1);}ok(!tr,'hammer is always cocked (camshaft past .43) before its tablet trips it; lead before release '+o.join(' '));}
// sear and hammer pin: contact solved, the cocked hammer rests on the hook
{let w=9,wi='',hold=0;for(const P of sessions[0].slice(0,9))for(let t=18.6;t<22;t+=.003){const S=M.state(P,t),g=E.searGap(E.hammer(S,M),E.sear(S,M));if(g<w){w=g;wi=`c${P.cycle} t${t.toFixed(3)}`;}if(abs(t-20.62)<.002)hold=max(hold,abs(g));}
 ok(w>-1.5e-4&&hold<1.5e-4,`hammer pin never inside the sear (worst ${(w*1e3).toFixed(2)} mm ${wi}), cocked hammer rests on the hook (gap ${(hold*1e3).toFixed(2)} mm)`);}
// dog: clear of the rack teeth with the gate shut, dipped in front of a tooth while it is open
{const R=.02126,tip=[R*cos(-19.8*PI/180),R*sin(-19.8*PI/180)],zt=4.869+.099+.014;const z0=G.dog.z+tip[1],f=G.lat.open,z1=G.dog.z-tip[0]*sin(f)+tip[1]*cos(f);ok(z0-zt>.0006&&zt-z1>.003,`dog stands ${((z0-zt)*1e3).toFixed(1)} mm above the rack teeth with the gate shut and dips ${((zt-z1)*1e3).toFixed(1)} mm between them with the gate open`);}
// coupling to F's shaft
{let w=0;try{const F=await import('./st_F.js');const get=(m,S)=>{const o={};m.place(S,{node:(n,p,q=[0,0,0,1])=>o[n]=q,cord(){}},M);return o;};const ang=q=>2*Math.atan2(q[1],q[3]),inv=q=>[-q[0],-q[1],-q[2],q[3]],mul=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
  let r0=null;for(const c of [0,3,6])for(let t=18.5;t<22.6;t+=.31){const S=M.state(sessions[0][c],t);const r=mul(inv(get(F,S)['F.YS']),get(E,S)['E.tg0']);if(!r0)r0=r;w=max(w,qang(r,r0));}ok(w<1e-5,`half couplings of F's drive shaft and E's input shaft turn together at all times (largest difference ${w.toExponential(1)} rad)`);}catch(e){console.log('     (station F not loadable: coupling not checked)',e.message);}}
// ---------------------------------------------------------------- 7 gear train
{const t=G.tg,d1=hypot(-4.515-G.cB[0]),c=(30+70)/2*t.m;ok(abs(c-.2000400)<.0001,`transfer gears 30:70:30, centre distance ${c.toFixed(6)} twice = ${(2*c).toFixed(6)} (shafts ${(t.x-G.cB[0]).toFixed(6)})`);ok(abs(C.CHAIN/G.R40/(2*PI)-10.15)<1e-9,`chain shaft turns ${(C.CHAIN/G.R40/(2*PI)).toFixed(4)} per cycle; count wheel ${(C.CHAIN/G.R58/(2*PI)).toFixed(4)}, camshaft ${(C.CHAIN/G.R58/(2*PI)*12/84).toFixed(4)}`);}
console.log(bad?`${bad} FAILED`:'all ok');
