// A_test.mjs : kinematic checks for station A.  node A_test.mjs [step]
import {Machine,geneva} from './core.js';import {VOC,model} from './frame.mjs';import {rot,add} from './u.js';
import {place,G,UP,LO,geo,W,combOf,combChain,detP,clipOff} from './st_A.js';import {tabs} from './A_tabs.mjs';
const M=new Machine(model(),VOC),st=+(process.argv[2]||.02),Q=['IS THE TEA HOT ?','IS THE GHOST MINE ?'];
const g=geo(),PI=Math.PI,H=Math.hypot;
const worst={};const chk=(k,e,at)=>{if(!(k in worst)||Math.abs(e)>Math.abs(worst[k].e)||Number.isNaN(e))worst[k]={e,at}};
const lim={};const mm=(k,v,at)=>{const o=lim[k]||(lim[k]={lo:1e9,hi:-1e9});if(v<o.lo){o.lo=v;o.a=at}if(v>o.hi){o.hi=v;o.b=at}};
const polyD=(P,p)=>{let b=1e9;for(let i=0;i<P.length;i++){const a=P[i],c=P[(i+1)%P.length];const dx=c[0]-a[0],dy=c[1]-a[1];let t=((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy);t=Math.min(1,Math.max(0,t));const d=H(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy);if(d<b)b=d}return b};
let frames=0,maxd={},prev=null;
for(const q of Q){const Ps=M.session(q.split(' ').map(x=>VOC.indexOf(x)),{T:.6});prev=null;
for(const P of Ps)for(let t=0;t<24;t+=st){const S=M.state(P,t);S.M=M;const N={},Cx={};const at=[P.cycle,+t.toFixed(3)];
 place(S,{node:(n,p,q=[0,0,0,1])=>{if(N[n])throw 'dup '+n;N[n]={p,q}},cord:(n,p)=>{Cx[n]=p}},M);frames++;
 for(const n in N)if(N[n].p.some(Number.isNaN)||N[n].q.some(Number.isNaN))throw 'NaN '+n+' '+at;for(const n in Cx)if(Cx[n].flat().some(Number.isNaN))throw 'NaN cord '+n+at;
 for(const n in N){const l=H(...N[n].q);chk('quat norm',l-1,at+n)}
 const w=(n,l)=>add(N[n].p,rot(N[n].q,l)),loc=(n,x)=>{const d=[0,1,2].map(i=>x[i]-N[n].p[i]),q=N[n].q;return rot([-q[0],-q[1],-q[2],q[3]],d)};
 const pin=(k,a,la,b,lb)=>{const x=w(a,la),y=w(b,lb);chk('pin '+k,H(x[0]-y[0],x[1]-y[1],x[2]-y[2]),at)};
 pin('comb-link','A.comb',[0,0,.85],'A.blink',[0,0,0]);pin('link-beam','A.blink',[0,G.lk,0],'A.beam',[G.Ln,0,0]);
 pin('beam-rod','A.beam',[-G.Lt,0,0],'A.crod',[0,0,G.Lm]);pin('rod-crank','A.crod',[0,0,0],'A.ccrank',[-G.ci,0,0]);
 pin('crank-link','A.ccrank',[0,G.cv,0],'A.clink',[0,0,0]);pin('link-lever','A.clink',[G.Lr,0,0],'A.clev',[G.le,0,0]);pin('lever-roller','A.clev',[G.lr,0,0],'A.croll',[0,0,0]);
 {const l=loc('A.driver',w('A.croll',[0,0,0]));chk('cam contact',polyD(g.cam,l)-G.rr,at);}
 // Geneva
 {const pw=w('A.driver',[G.Rp,0,0]),l=loc('A.geneva',pw);const aS=((G.th0+PI/16)%(PI/8));let a=Math.atan2(l[1],l[0])-aS;a-=Math.round(a/(PI/8))*PI/8;const r=H(l[0],l[1]);
  const gm=((S.gd/(2*PI))%1+1)%1;if(gm<.4375&&gm>1e-9)chk('geneva pin off slot axis',r*Math.sin(a),at),mm('geneva pin radius in slot',r,at);
  else{const lc=loc('A.geneva',[G.D[0],G.D[1],0]);let b=Math.atan2(lc[1],lc[0])-aS-PI/16;b-=Math.round(b/(PI/8))*PI/8;chk('lock arc centre off driver axis',H(lc[0],lc[1])*Math.sin(b),at);mm('pin distance to slot mouth when locked',r,at)}}
 // bell cranks
 UP.forEach((u,k)=>{const f=u.i>=0?w('A.fu.'+k,[0,0,G.Lp]):w('A.fu.'+k,[0,0,G.LP]);const l=loc('A.bu.'+k,[f[0],0,f[2]]);chk('upper fork on feeler pin',l[2],at+' '+k);mm('upper fork reach',l[0],at+' '+k);
  const r=w('A.ru.'+k,[0,0,0]),m=loc('A.bu.'+k,[r[0],0,r[2]]);chk('upper fork on rod pin',m[0],at+' '+k);mm('upper rod fork reach',-m[2],at+' '+k);
  const v=[S.fK[0],S.fK[1],S.fP,...S.fV][k];chk('rod butt x',r[0]+(-4.25-u.xr0)-(-4.25+.04*Math.max(-3.2,v)),at);});
 LO.forEach((u,k)=>{const f=w('A.fl.'+k,[0,0,-G.Lq]);const l=loc('A.bl.'+k,[f[0],0,f[2]]);chk('lower fork on feeler pin',l[2],at+' '+k);mm('lower fork reach',l[0],at+' '+k);
  const r=w('A.rl.'+k,[0,0,0]),m=loc('A.bl.'+k,[r[0],0,r[2]]);chk('lower fork on rod pin',m[0],at+' '+k);mm('lower rod fork reach',-m[2],at+' '+k);
  const v=[...S.fQ,...S.fR][k];chk('rod butt x',r[0]+(-4.25-u.xr0)-(-4.25+.04*Math.max(-3.2,v)),at);});
 // riser, pusher levers
 {const z0=.4325-(G.zBot-.04-G.lo.hL),p=w('A.riser',[0,.03,z0]),l=loc('A.rlev',[0,p[1],p[2]]);chk('riser fork',l[2],at);mm('riser fork reach',l[1],at);
  const r=w('A.rrod',[0,0,0]),m=loc('A.rlev',[0,r[1],r[2]]);chk('riser rod fork',m[1],at);mm('riser rod fork reach',m[2],at);chk('riser rod butt',r[1]+(G.ri.y0-(G.ri.yl-G.ri.L2+.02))-(.40-.04*(S.rise+1.6)/4.6),at);
  const pm=w('A.pmrod',[G.pu.xm,0,G.pu.z-G.pu.h1]),a=loc('A.plev',[0,pm[1],pm[2]]);chk('pusher fork',a[2],at);mm('pusher fork reach',a[1],at);const b=w('A.prod',[0,0,0]),c=loc('A.plev',[0,b[1],b[2]]);chk('pusher rod fork',c[1],at);chk('pusher rod butt',b[1]+(.40-(G.O[1]-G.pu.L2+.02))-(.40-.04*S.seat),at);
  const e=w('A.pmrod',[0,0,G.pu.K[1]]),d=loc('A.pcrank',[e[0]+G.pu.xm,e[1],e[2]]);const e2=loc('A.pcrank',[G.O[0]+G.pu.xm,G.O[1],e[2]]);chk('pusher top fork',e2[1],at);mm('pusher top fork reach',-e2[0],at);
  pin('pcrank-plink','A.pcrank',[0,G.pu.ko,0],'A.plink',[0,0,0]);pin('plink-pdrv','A.plink',[G.pu.F[0]-G.pu.K[0],0,0],'A.pdrv',[0,G.pu.fa,0]);}
 // detent, wave
 {const l=loc('A.rotor',w('A.droll',[0,0,0]));chk('detent contact',polyD(g.rim,l)-G.det.rr,at);pin('detent arm-roller','A.darm',[G.det.L,0,0],'A.droll',[0,0,0]);}
 {const p=N['A.fu.2'].p;const b=S.h*PI/8;chk('wave height',p[2]-(G.zw+G.wave.A*Math.sin(3*b)),at);}
 // feelers against every tablet and the START plate
 const T=tabs(S,P),m=M.m;
 const tips=[];UP.forEach((u,k)=>{if(u.i>=0)tips.push(['u',k,N['A.fu.'+k].p])});LO.forEach((u,k)=>tips.push(['l',k,N['A.fl.'+k].p]));
 for(const [v,x,y,z,a] of T)for(const [s,k,p] of tips){const dx=p[0]-x,dy=p[1]-y,lx=dx*Math.cos(a)+dy*Math.sin(a),ly=-dx*Math.sin(a)+dy*Math.cos(a);
  const rt=.0043;if(Math.abs(lx)>.105+rt||Math.abs(ly)>.006+rt)continue;
  const pts=[-rt,0,rt].map(e=>lx+e);
  if(s==='u'){let top=-1e9;for(const e of pts){const i=Math.floor((e+.105)/.035);if(i>=0&&i<6)top=Math.max(top,z+.1+.025*[...m.K[v],...m.V[v]][i])}mm('upper tip over tablet',p[2]-top,at+' '+k+' '+VOC[v]);const eng=((S.gd/(2*PI))%1+1)%1;if(eng>1e-9&&eng<.4375)mm('upper tip over tablet, carousel moving',p[2]-top,at+' '+k)}
  else{let bot=1e9;for(const e of pts){const i=Math.floor((e+.105)/.03);if(i>=0&&i<7)bot=Math.min(bot,z-.1+.025*[...m.Q[v],...m.R[v]][i])}mm('lower tip under tablet',bot-p[2],at+' '+k+' '+VOC[v]);const eng=((S.gd/(2*PI))%1+1)%1;if(eng>1e-9&&eng<.4375)mm('lower tip under tablet, carousel moving',bot-p[2],at+' '+k)}}
 {const eng=((S.gd/(2*PI))%1+1)%1;if(eng>1e-9&&eng<.4375){mm('moving: upper tips',Math.min(...tips.filter(e=>e[0]=='u').map(e=>e[2][2])),at);mm('moving: lower tips',Math.max(...tips.filter(e=>e[0]=='l').map(e=>e[2][2])),at);mm('moving: comb plate underside',N['A.comb'].p[2]+.1195-.008,at)}}
 // spring lengths
 for(const n in Cx){const a=Cx[n][0],b=Cx[n][Cx[n].length-1];}
 UP.forEach((u,k)=>{if(u.i>=0){const L=(N['A.comb'].p[2]+G.up.hc+G.up.cage)-(N['A.fu.'+k].p[2]+G.up.hc+G.up.col);mm('upper spring length',L,at)}});
 LO.forEach((u,k)=>{const L=(N['A.fl.'+k].p[2]-G.lo.hL-G.lo.col)-(N['A.riser'].p[2]-G.lo.cage);mm('lower spring length',L,at)});
 // pusher finger against the tablet being seated
 if(S.phase==='slot'){const tip=w('A.pfin',[G.pu.R,0,0]);const top=1.35+.025*m.K[P.choice][0];mm('pusher tip over tablet top',tip[2]-G.pu.tip-top,at);if(S.seat>.999)mm('pusher tip at full stroke',tip[2]-G.pu.tip-top,at)}
 if(S.seat===0){const tip=w('A.pfin',[G.pu.R,0,0]);mm('pusher tip radius at rest',tip[0]+G.pu.tip-G.O[0],at)}
 // spring clips: ball centre against its slot
 for(let j=0;j<16;j++){const b=w('A.clip.'+j,[G.clip.r-G.clip.r0,-G.clip.h,0]),a=S.slotAngle(j),dx=b[0]-G.O[0],dy=b[1]-G.O[1],e=dx*Math.cos(a)+dy*Math.sin(a),t=-dx*Math.sin(a)+dy*Math.cos(a);let o=0;if(j===S.slotN%16&&S.phase==='drop')o=clipOff(1.65-.4*S.drop,-.1+G.CUT*m.R[S.choice][0]);
  chk('clip ball on its tablet face',t-(G.clip.s0-G.clip.h+o),at+' '+j);mm('clip ball, radial play (mm)',(e-G.clip.r)*1e3,at+' '+j);if(o)mm('clip deflection (mm)',o*1e3,at)}
 // continuity
 if(prev)for(const n in N){const a=N[n].p,b=prev[n].p;const d=H(a[0]-b[0],a[1]-b[1],a[2]-b[2]);if(!(d<=(maxd[n]?.d||0)))maxd[n]={d,at}}
 prev=N;
}}
console.log('frames',frames);let bad=0;
const tol=k=>/contact/.test(k)?2e-4:1e-6;
for(const k in worst){const ok=Math.abs(worst[k].e)<=tol(k);if(!ok)bad++;console.log((ok?'ok  ':'BAD ')+k.padEnd(38),worst[k].e.toExponential(2),String(worst[k].at))}
for(const k in lim)console.log('rng '+k.padEnd(42),lim[k].lo.toFixed(5),'('+lim[k].a+')',lim[k].hi.toFixed(5),'('+lim[k].b+')');
const j=Object.entries(maxd).sort((a,b)=>b[1].d-a[1].d).slice(0,6).map(([n,e])=>n+' '+e.d.toFixed(4)+'@'+e.at);console.log('largest node step per',st,'tick:',j.join('  '));
console.log(bad?'FAILED '+bad:'ALL OK');
