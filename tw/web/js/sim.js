// sim.js: one machine, run continuously. Everything shown comes from core.js: prep() makes a cycle, state() reads it at a moment.
// Live changes (weights, tea) go into the same arrays the kinematics read; until the bail lands (t 17.1) the choice is recomputed.
import {Machine,C,stop} from '../kin/core.js';
export const VOC="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split(' ');
export const NOUNS=VOC.slice(9,17),ADJS=VOC.slice(17);
export const ix=w=>VOC.indexOf(w);
export const TMAX=2; // the travel of the fulcrum bar and the thermometer (0 cold .. 2 scalding)
export const NCOPY=12,NMAX=15; // tablets: the sixteenth slot holds the START plate
const HALF=24*9; // ticks in which the tea loses half its heat
const LOCK0=17.1,LOCK1=19.2; // the bail has hold of the rods: temperature and weights wait
export class Sim{
  constructor(model){
    this.orig={W1:model.W1.map(r=>r.slice()),W2:model.W2.map(r=>r.slice())};
    this.W1=model.W1;this.W2=model.W2;this.goal=null; // animated return of the weights
    this.M=new Machine(model,VOC);this.T=1.2;this.Tgoal=null;this.N=0;
    this.running=false;this.speed=2;this.pace=1;this.w=0;this.stepTo=null;this.hand=false;this.pending=0;
    this.dirty=true;this.version=0;this.rew=null;this.ask([0,1,9,17,2].map(x=>x));
  }
  // another set of numbers: the machine starts afresh with them. Until its parts are set (assemble.js) the walls may show something else than orig
  load(model){this.orig={W1:model.W1.map(r=>r.slice()),W2:model.W2.map(r=>r.slice())};this.W1=model.W1;this.W2=model.W2;this.M=new Machine(model,VOC);this.goal=null;this.goalFast=false;this.T=1.2;this.Tgoal=null;this.N=0;this.running=false;this.pace=1;this.w=0;this.hand=false;this.rew=null;this.ask([0,1,9,17,2])}
  ask(ids){this.q=ids.slice();this.T0=this.T;this.ctx=[];this.hist=[];this.pending=0;this.used={};this.disc=0;this.prev=null;this.cyc=0;this.psi=.4+C.KPSI*2*Math.PI*this.N;this.t=0;this.done=this.seen=false;this.stepTo=null;this.P=this.make();this.dirty=true;this.version++}
  make(){const P=this.M.prep(this.ctx,{T:this.T,psi0:this.psi,forced:this.cyc<this.q.length?this.q[this.cyc]:null,prev:this.prev||undefined,cycle:this.cyc,used:{...this.used},W1:this.W1,W2:this.W2});P.discBase=this.disc;this.hist[this.cyc]=P;return P}
  get forced(){return this.P.forced!=null}
  get turn(){return this.cyc*24+this.t}
  get locked(){return !!this.rew||this.P.forced==null&&this.t>LOCK0&&this.t<LOCK1} // while a key decides, the bail stays up and holds nothing
  commit(){const P=this.P;this.used[P.choice]=(this.used[P.choice]||0)+1;this.disc+=P.reads[16].d1;this.prev=this.M.endOf(P);this.psi+=C.KPSI*2*Math.PI;this.N++;
    this.ctx=[...this.ctx,P.choice];if(P.stop||this.ctx.length>=NMAX){this.done=true;this.ended=P.stop?'stop':'full';this.t=23.9999;this.running=false;this.w=0;return false}
    this.cyc++;this.t-=24;this.P=this.make();return true}
  rechoose(){const P=this.P;if(P.forced!=null||this.locked||this.t>=LOCK0)return;const c=this.M.choose(P);if(c===P.choice)return;P.choice=c;P.stop=this.M.V[c]==='.';
    const R=P.reads[16],m=this.M.m;R.id=c;R.key=[...m.K[c],this.M.pos(R.j)];R.v=m.V[c];R.D=P.q.reduce((a,e,i)=>a+Math.abs(e-R.key[i]),0);R.a=Math.exp(-C.BETA*R.D);R.x1=R.x0.map((e,i)=>stop(e+R.a*R.v[i]));R.d1=R.d0+C.THETA*R.a} // the last reading of the turn is of the word just chosen
  advance(d){ // ticks, forward only: there is a ratchet
    if(!(d>0)||this.done||this.rew)return 0;const t0=this.turn;let left=d;
    while(left>0&&!this.done){const s=Math.min(left,.5);left-=s;
      if(!this.locked&&!this.forced){this.T*=Math.pow(.5,s/HALF);if(this.T<.004)this.T=0} // it cools only while it answers
      this.applyT();this.t+=s;if(this.t>=18.34&&this.used[this.P.choice]>=NCOPY){this.t=18.34;this.done=true;this.ended='empty';this.running=false;this.w=0;break}if(this.t>=24)if(!this.commit())break}
    this.dirty=true;return this.turn-t0}
  applyT(){if(this.locked)return;const P=this.P;if(P.prev)P.prev.T=this.T;if(P.T!==this.T){P.T=this.T;this.rechoose()}} // the link follows the tea at once (core eases from prev.T to T at the start of a cycle)
  setT(T){T=Math.max(0,Math.min(TMAX,T));if(this.locked){this.Tgoal=T;return}this.T=T;this.Tgoal=null;this.applyT();this.dirty=true}
  pour(T=TMAX){this.Tgoal=T}
  /* weights: wall 1 W1[h][i], wall 2 W2[v][h] */
  weight(wall,a,b){return (wall===1?this.W1:this.W2)[a][b]}
  setWeight(wall,a,b,w){if(this.locked)return false;(wall===1?this.W1:this.W2)[a][b]=Math.max(-1,Math.min(1,w));this.goal=null;this.rechoose();this.dirty=true;return true}
  changed(){let n=0;for(const k of['W1','W2'])this[k].forEach((r,a)=>r.forEach((w,b)=>{if(Math.abs(w-this.orig[k][a][b])>.004)n++}));return n}
  tighten(){this.goal={W1:this.orig.W1.map(r=>r.slice()),W2:this.orig.W2.map(r=>r.slice()),k:0}}
  knock(rnd=Math.random){ // a blow with a spanner: pulleys near one place slip along their levers
    const g={W1:this.W1.map(r=>r.slice()),W2:this.W2.map(r=>r.slice()),k:0};const n=()=>{let s=0;for(let i=0;i<4;i++)s+=rnd();return (s-2)};
    const at=rnd()<.4?{w:1,x:rnd()*7,y:rnd()*11}:{w:2,x:rnd()*23,y:rnd()*11};let moved=0;
    const hit=(W,x,y,set)=>{const d=Math.hypot((x-at.x)/(at.w===1?2.6:5),(y-at.y)/3.6);const p=Math.exp(-d*d);if(rnd()<.2+.8*p)set(n()*(.22+1.2*p))};
    const put=(G,W,a,b,d)=>{G[a][b]=Math.max(-1,Math.min(1,W[a][b]+d));if(Math.abs(G[a][b]-W[a][b])>.004)moved++}; // a pulley already at the end of its lever stays there
    if(at.w===1)for(let h=0;h<12;h++)for(let i=0;i<8;i++)hit(g.W1,i,h,d=>put(g.W1,this.W1,h,i,d));
    else for(let v=0;v<24;v++)for(let h=0;h<12;h++)hit(g.W2,v,h,d=>put(g.W2,this.W2,v,h,d));
    this.goal=g;this.goalFast=true;return {...at,moved}}
  animate(dt){ // real seconds
    if(this.Tgoal!=null&&!this.locked){const d=this.Tgoal-this.T,s=dt*2.2;if(Math.abs(d)<=s){this.T=this.Tgoal;this.Tgoal=null}else this.T+=Math.sign(d)*s;this.applyT();this.dirty=true}
    if(this.goal&&!this.locked){const k=1-Math.exp(-dt*(this.goalFast?16:4.5));let mx=0;for(const K of['W1','W2'])this[K].forEach((r,a)=>r.forEach((w,b)=>{const d=this.goal[K][a][b]-w;if(Math.abs(d)>mx)mx=Math.abs(d);r[b]=Math.abs(d)<.002?this.goal[K][a][b]:w+d*k}));
      if(mx<.002){this.goal=null;this.goalFast=false}this.rechoose();this.dirty=true}
  }
  update(dt){ // real seconds; returns ticks moved
    if(this.rew)return this.back(dt);
    this.animate(dt);
    if(this.hand){const d=this.pending;this.pending=0;this.w=dt>0?this.w*.7+.3*d/dt:this.w;return d>0?this.advance(d):0}
    if(this.pending>0){const d=this.pending;this.pending=0;return this.advance(d)}
    if(this.done){this.w=0;return 0}
    const target=this.running?this.speed*this.pace:this.stepTo!=null?Math.max(1.1,Math.min(3,this.speed)):0;
    const up=1-Math.exp(-dt*(target>this.w?3.5:this.running?6:5));this.w+=(target-this.w)*up;if(Math.abs(this.w)<.02&&target===0)this.w=0;
    if(this.stepTo!=null){const left=this.stepTo-this.turn;const s=Math.min(this.w*dt,left*.35+.004);if(left<=.0015||s>=left){const m=this.advance(Math.max(1e-6,left));this.stepTo=null;this.w=0;return m}return this.advance(s)}
    return this.w>0?this.advance(this.w*dt):0}
  step(){if(this.done||this.rew)return;this.running=false;this.stepTo=Math.floor((this.stepTo??this.turn)+1e-3)+1}
  // demo: a function that moves the walls by other rods than the ones this moment would give (the demonstrations in fit.js)
  state(){const r=this.rew,c=r?Math.min(r.H.length-1,Math.floor(r.turn/24)):0;const S=r?this.M.state(r.H[c],Math.min(23.9999,r.turn-24*c)):this.M.state(this.P,this.t);S.M=this.M;S.sim=this;if(this.demo)this.demo(S);return S}
  /* before a new question everything goes back the way it came: the same states in reverse, quickly; the tea stays as it is and the noise cams are left where the next question starts */
  unwind(ids,then){const N=.4+C.KPSI*2*Math.PI*this.N,P0=this.hist[0];this.running=false;this.stepTo=null;this.w=0;this.hand=false;
    this.rew={ids,then,from:this.turn,turn:this.turn,k:0,sec:Math.min(1.1,.5+.045*this.cyc),dpsi:N-P0.psi0,H:this.hist.map(P=>({...P,T:this.T,prev:{...P.prev,T:this.T},psiA:P.psi0}))};this.dirty=true}
  back(dt){const r=this.rew;r.k=Math.min(1,r.k+dt/r.sec);const u=r.k*r.k*(3-2*r.k);r.turn=r.from*(1-u);for(const P of r.H)P.psi0=P.psiA+r.dpsi*u;this.dirty=true;
    if(r.k>=1){this.rew=null;this.ask(r.ids);r.then&&r.then()}return 0}
  /* how much each tablet in the carousel has been given so far this cycle */
  attention(S){const P=S.P,o=new Array(P.n).fill(0);for(let k=1;k<=16;k++){const r=P.reads[k-1];if(r.j>=P.n)continue;if(k<S.read||(k===S.read&&S.read<=16)){const f=k<S.read?1:Math.min(1,Math.max(0,(S.readFrac-.56)/.3183));o[r.j]=r.a*f}}return o}
}
