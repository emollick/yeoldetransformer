// THE ANSWERING MACHINE: kinematic core. Every quantity is a physical displacement (metres, radians).
// One programme-drum revolution = 24 ticks = one token.
export const C={U:.04,NSLOT:16,TICKS:24,H:12,NV:24,DA:Math.PI/8,
 CUT:.025,THETA:2,PHI:1,BETA:2.5,RHO:.018,FALL1:.12,FALL2:.09,ARM1:.09,ARM2:.085,BAR:.02,ROD:1,
 FLOORK:-3,CHAIN:58*.22,NG:24,GUM:.08/6,KPSI:55/34};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const stop=x=>cl(x,-2.18,2.18); // the integrators have end stops: beyond them the levers of the first wall would stand upright
export const sm=x=>{x=cl(x);return x*x*(3-2*x)};
export const ramp=(t,a,b)=>sm((t-a)/(b-a));
export const lin=(t,a,b)=>cl((t-a)/(b-a));
// exact fall length: guide pulley and moving pulley (equal radius rho, guide centre 2rho to the side), cross tangent + arc change
function fall(h,dx,rho){ // centre offset (2rho+dx, h); returns tangent + arc-length variation relative to dx=0
  const X=2*rho+dx,d=Math.hypot(X,h);const t=Math.sqrt(d*d-4*rho*rho);
  const g=Math.atan2(X,h),b=Math.asin(2*rho/d);const tilt=g-b; // angle of tangent from the fall direction
  return t+2*rho*(-tilt);}
// take-up of cord by a lever with arm position w (along arm r), rod displaced s
export function takeup(w,s,r,h0,rho=C.RHO){const sp=Math.max(-.97,Math.min(.97,s/r)),cp=Math.sqrt(1-sp*sp);const dv=w*r*sp,dh=w*r*(cp-1);
  return fall(h0+dv,dh,rho)+fall(h0+dv,-dh,rho)-2*fall(h0,0,rho);}
// Geneva, 16 slots: driver angle a (0..2pi) ; engaged for first part of the turn. returns fraction of step 0..1
const gE=Math.PI*(1-2/16); // engaged driver angle
export function geneva(t){ // t in [0,1): engaged t in [0,.4375]
  const a=t*2*Math.PI; if(a>=gE)return 1; const q=a-gE/2; // -gE/2..gE/2
  const s=Math.sin(Math.PI/16); // crank/centre
  const ang=Math.atan2(s*Math.sin(q),1-s*Math.cos(q)); return cl(.5+ang/(2*Math.PI/16));}
export function gumbelCam(v,psi){ // 24 fixed cams: smooth profile whose value distribution is approx Gumbel
  let s=0;for(let k=1;k<=5;k++){const p=2*Math.PI*((Math.sin((v+1)*(k*12.9898)+k*78.233)*43758.5453)%1);s+=Math.sin(k*psi+p);}
  const u=.5+.5*Math.tanh(s*.62/1.0*.9);const c=cl(u,.02,.985);return -Math.log(-Math.log(c));}
export class Machine{
 constructor(m,V){this.m=m;this.V=V;this.ctx=[];this.n0=0;this.psi=.7;this.base=0;this.start=0;}
 tab(id,key){return this.m[key][id];}
 pos(j){return .5*Math.sin(2*Math.PI*j*3/16);}
 // precompute a full cycle from context (array token ids in slots 0..n-1)
 plan(ctx,{T=0,psi=0,forced=null,W1=this.m.W1,W2=this.m.W2,alive=null}={}){
  const m=this.m,n=ctx.length,last=n?ctx[n-1]:null;
  const q=last==null?[-1,-1,-1]:m.Q[last],r=last==null?[-1,-1,-1,-1]:m.R[last];
  const reads=[];let x=[0,0,0,0],disc=0;
  for(let k=1;k<=17;k++){const j=((n-1+k)%16+16)%16;const id=j<n?ctx[j]:null;
   const kv=id==null?[C.FLOORK,C.FLOORK]:m.K[id],v=id==null?[C.FLOORK,C.FLOORK,C.FLOORK,C.FLOORK]:m.V[id];
   const key=[kv[0],kv[1],this.pos(j)];const D=q.reduce((s,e,i)=>s+Math.abs(e-key[i]),0);
   const a=Math.exp(-C.BETA*D);
   const x0=x.slice(),d0=disc;x=x.map((e,i)=>stop(e+a*v[i]));disc+=C.THETA*a;
   reads.push({j,id,key,v,D,a,x0,x1:x.slice(),d0,d1:disc});}
  return {n,ctx:ctx.slice(),last,q,r,reads,T,psi,forced,W1,W2};}
 mlp(x,r,W1=this.m.W1,W2=this.m.W2){const m=this.m,u=[...x,...r];
  const z=[],y=[];for(let h=0;h<C.H;h++){let s=0;for(let i=0;i<8;i++)s+=takeup(W1[h][i],C.U*u[i],C.ARM1,C.FALL1);
   const zz=s/(2*C.U);z.push(zz);y.push(Math.min(1.1,Math.max(0,zz+m.b[h])/2));}
  const L=[];for(let v=0;v<C.NV;v++){let s=0;for(let h=0;h<C.H;h++)s+=takeup(W2[v][h],C.U*y[h],C.ARM2,C.FALL2);
   L.push(s/(2*C.U)+m.c[v]);}
  return {u,z,y,L};}
 choose(P){const R=P.reads[15].x1;const o=this.mlp(R,P.r,P.W1,P.W2);const g=[];
  for(let v=0;v<C.NV;v++)g.push(o.L[v]+P.T*gumbelCam(v,P.psi)/6);
  if(P.forced!=null)return P.forced;let b=0;g.forEach((e,i)=>{if(e>g[b])b=i});return b;}
}
export function run(M,q,opt={}){let ctx=q.slice(),out=[];let psi=opt.psi||0;for(let i=0;i<16-q.length;i++){const P=M.plan(ctx,{...opt,psi});const c=M.choose(P);ctx.push(c);out.push(c);psi+=C.KPSI*2*Math.PI;if(M.V[c]=='.')break;}return out;}
// ---------------------------------------------------------------- state(t)
// P = plan (has P.prev = previous plan's end values or null). t in [0,24)
Machine.prototype.prep=function(ctx,opt={}){ // full preparation incl. choice
 const P=this.plan(ctx,opt);P.psi0=opt.psi0??0;P.psi=P.psi0+C.KPSI*2*Math.PI*16/17;P.choice=this.choose(P);{const R=P.reads[16],c=P.choice,mm=this.m;R.id=c;R.key=[...mm.K[c],this.pos(R.j)];R.v=mm.V[c];R.D=P.q.reduce((a,e,i)=>a+Math.abs(e-R.key[i]),0);R.a=Math.exp(-C.BETA*R.D);R.x1=R.x0.map((e,i)=>stop(e+R.a*R.v[i]));R.d1=R.d0+C.THETA*R.a;}
 P.prev=opt.prev||{x:[0,0,0,0],q:[-1,-1,-1],r:[-1,-1,-1,-1],disc:0,S:null};P.T=opt.T||0;P.cycle=opt.cycle||0;P.used=opt.used||{};P.stop=this.V[P.choice]=='.'&&P.forced==null;
 return P;};
Machine.prototype.endOf=function(P){return {x:P.reads[16].x1,q:P.q,r:P.r,disc:P.reads[16].d1,T:P.T};};
export const revsAt=t=>t<1?0:t<17?t-1:t<23?16:Math.min(17,t-7);
Machine.prototype.state=function(P,t){const m=this.m,S={t,P,cycle:P.cycle};{const T0=P.prev.T??P.T;S.T=T0+(P.T-T0)*ramp(t,0,1);}
 const turn=P.cycle+t/24;S.turn=turn;S.s1=turn*2*Math.PI;S.s0=S.s1*24; // programme shaft, main shaft angle (rad)
 const rv=revsAt(t);S.revs=rv+17*P.cycle;S.gd=S.revs*2*Math.PI; // read shaft / Geneva driver
 let ri=Math.floor(rv),f=rv-ri;if(rv>=17){ri=16;f=1;}if(t>=17&&t<23){ri=15;f=1;}if(t<1){ri=-1;f=1;}
 const k=ri+1; // current read number 1..17 (0 = none yet)
 S.read=k;S.readFrac=f;
 const gstep=k==0?0:(k-1)+geneva(f);S.step=gstep;S.h=P.n-1+gstep; // slot index (real valued) under the head
 S.slotAngle=j=>-Math.PI/8+(j-S.h)*Math.PI/8;
 // comb: 1.6 up .. -3.2 down (value units x CUT)
 const cmb=k==0||f>=1?1.6:1.6-4.8*(ramp(f,.45,.545)*(1-ramp(f,.89,.99)));S.comb=cmb;
 const rd=k==0?null:P.reads[k-1];const empty=id=>id==null;
 const kv=rd&&rd.id!=null?m.K[rd.id]:[-3,-3],vv=rd&&rd.id!=null?m.V[rd.id]:[-3,-3,-3,-3];
 S.fK=kv.map(e=>Math.max(cmb,e));S.fV=vv.map(e=>Math.max(cmb,e));S.fP=.5*Math.sin(2*Math.PI*S.h*3/16);
 // Q/R reading
 const rise=-1.6+4.6*ramp(t,.42,.6)*(1-ramp(t,.78,.96));S.rise=rise;
 S.fQ=P.q.map(e=>Math.min(rise,e));S.fR=P.r.map(e=>Math.min(rise,e));
 const rs=ramp(t,0,.36);const sl=(old,v)=>{const a=old+(-1-old)*rs;return t<.42?a:Math.max(-1,Math.min(-1.6+4.6*ramp(t,.42,.6),v));};
 S.q=P.q.map((v,i)=>sl(P.prev.q[i],v));S.r=P.r.map((v,i)=>sl(P.prev.r[i],v));S.clamp=t<.36?1-ramp(t,0,.04):ramp(t,.62,.74);
 const key=[...S.fK,S.fP];S.dif=S.q.map((e,i)=>e-key[i]);S.D=S.dif.reduce((s,e)=>s+Math.abs(e),0);S.a=Math.exp(-C.BETA*S.D);
 // hold window .56-.8783 : D0 turns PHI
 const hw=k==0?0:lin(f,.56,.8783);S.d0=(P.cycle*17+Math.max(0,k-1)+hw)*C.PHI;
 if(k==0){S.x=P.prev.x.map(e=>e*(1-rs));S.disc=P.prev.disc;S.discTot=(P.discBase||0);}
 else{S.x=rd.x0.map((e,i)=>e+(rd.x1[i]-e)*hw);S.discTot=(P.discBase||0)+rd.d0+(rd.d1-rd.d0)*hw;}
 const o=this.mlp(S.x,S.r,P.W1,P.W2);S.u=o.u;S.z=o.z;S.y=o.y;S.L=o.L;
 S.psi=P.psi0+C.KPSI*2*Math.PI*rv/17;S.g=[];S.rod=[];
 for(let v=0;v<C.NV;v++){const g=gumbelCam(v,S.psi);S.g.push(g);S.rod.push(.08*S.L[v]+C.GUM*S.T*g);}
 const B0=.36,hm=Math.max(...S.rod);S.forced=P.forced!=null;
 const cam=S.forced?B0:B0-.75*ramp(t,17.15,18.1)*(1-ramp(t,18.4,19.1));
 S.bail=Math.max(cam,hm-.004);S.bailCam=cam;S.press=S.rod.map(r=>Math.max(0,r-S.bail));
 const c=P.choice;S.choice=c;S.trig=ramp(t,18.0,18.2)*(1-ramp(t,18.9,19.2));S.key=S.forced?ramp(t,17.3,17.9)*(1-ramp(t,18.9,19.3)):0;
 // delivery
 const ch=(x=>{const a=.12;x=cl(x);return x<a?x*x/(2*a)/(1-a):x>1-a?1-(1-x)*(1-x)/(2*a)/(1-a):(x-a/2)/(1-a)})((t-18.8)/3.5);S.chain=C.CHAIN*ch;
 const dist=chainDist(c);let td; {let lo=18.8,hi=22.3;for(let i=0;i<40;i++){const mid=(lo+hi)/2;const y=(x=>{const a=.12;return x<a?x*x/(2*a)/(1-a):x>1-a?1-(1-x)*(1-x)/(2*a)/(1-a):(x-a/2)/(1-a)})((mid-18.8)/3.5)*C.CHAIN;if(y<dist)lo=mid;else hi=mid;}td=(lo+hi)/2;}
 S.arrive=td;S.dist=dist;S.fallHook=ramp(t,18.35,18.7);S.drop=lin(t,td,td+.22)**2;S.seat=ramp(t,22.62,22.8)*(1-ramp(t,22.82,23));
 S.phase=t<18.35?'stack':t<18.8?'hook':t<td?'ride':t<td+.22?'drop':'slot';
 S.slotN=P.n; // slot receiving the new tablet
 return S;};
export const XV=v=>-.05+.22*v;
export const CH={xs:-4.515,Rs:.2,zt:4.62,zb:1.75,y:.15};
export function chainDist(v){return XV(v)-(CH.xs+CH.Rs)+Math.PI/2*CH.Rs+(CH.zt-CH.Rs-CH.zb);}
// Session: sequence of cycles for a question; returns array of plans
Machine.prototype.session=function(qids,{T=0,psi0=.4,Tfn=null,W1,W2,startCycle=0,max=15}={}){
 const Ps=[];let ctx=[],psi=psi0,prev=null,disc=0,used={},cyc=startCycle;
 for(let i=0;;i++){const forced=i<qids.length?qids[i]:null;const o={T:Tfn?Tfn(i):T,psi0:psi,forced,prev,cycle:cyc,used:{...used}};if(W1)o.W1=W1;if(W2)o.W2=W2;
  const P=this.prep(ctx,o);P.discBase=disc;Ps.push(P);used[P.choice]=(used[P.choice]||0)+1;disc+=P.reads[16].d1;prev=this.endOf(P);psi+=C.KPSI*2*Math.PI;cyc++;ctx=[...ctx,P.choice];
  if(P.stop||ctx.length>=max)break;}
 return Ps;};
