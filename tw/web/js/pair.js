// pair.js: a screw of the bench beside the part that it stands for. The bench goes on filling the picture, with its subject in the left half; the right half shows the part through a camera of its own (stage.js, inset).
// Before the facts: what the makers of the machine had decided, tablets with thirteen steps and levers with pulleys, and which numbers they left open.
import * as THREE from 'three';
import {tw,lin,clamp,mix} from './script.js';
import {stations} from '../kin/index.js';
import {BANK,OFF,RACK,CUT,TH,CAPZ,HU,colX,gy,gz,WORDS as V} from '../kin/W_geo.js';
import {cellOf,headZ} from '../kin/st_H.js';
import {YR,stepDX} from '../kin/st_R.js';
import {C,XV} from '../kin/core.js';
import {ZPV} from '../kin/D_geom.js';
import {Labels} from './labels.js';
import {toModel} from './net.js';
const NS='http://www.w3.org/2000/svg',A=BANK[0];
const sg=x=>(x<-.004?'−':x>.004?'+':'')+Math.abs(x).toFixed(2),mm=p=>Math.round(Math.abs(p)*CUT*1000);
// the part that a number belongs to. p1, p2: a pulley of the first or second wall; row and place as in the machine
export const partOfNumber=i=>i<OFF.W1?{k:'step',v:wordOf[i],r:rowOf[i]}:i<OFF.b?{k:'p1',h:(i-OFF.W1)>>3,i:(i-OFF.W1)&7}:i<OFF.W2?{k:'dial',h:i-OFF.b}:i<OFF.c?{k:'p2',v:(i-OFF.W2)/12|0,h:(i-OFF.W2)%12}:{k:'rod',v:i-OFF.c};
const wordOf=new Uint8Array(732),rowOf=new Uint8Array(732);for(let v=0;v<24;v++)for(let r=0;r<13;r++){const i=A.par(v,r);wordOf[i]=v;rowOf[i]=r}
// the first wall: levers; the second one: levers for every word, one above another
const X1=i=>-2.84+.297*i,Z1=h=>.85+.27*h,ARM=.09,DIAL={x:-.52,r:.1,a0:35*Math.PI/180-Math.asin(.0105/.0595)};
// a wall with all its levers level: no rod leads a movement into it. Then a dial shows its own number, and the rod of a word rests at the height of its own number
function level(sim,s,k){const o=sim.M.mlp([0,0,0,0],[0,0,0,0],s.P.W1,s.P.W2),D=k==='D',L=D?Array.from(sim.M.m.c):o.L,rod=L.map(l=>.08*l),bail=Math.max(s.bailCam,Math.max(...rod)-.004);return {...s,T:0,x:[0,0,0,0],r:[0,0,0,0],u:o.u,z:o.z,y:D?o.y.map(()=>0):o.y,L,rod,bail,press:rod.map(r=>Math.max(0,r-bail))}}
const stepP=(v,r,p,dz=0)=>[colX(v)+stepDX(r),YR-.0118,RACK.z+(r<6?1:-1)*(TH/2-dz)+CUT*p];

export function pair(SC,VW,Visit,{w}){
Object.assign(VW,{
  tabs:{n:'Tablets',x:colX(9)+.02,y:-9.36,z:.915,w:1.30,h:.86,a:-.18,e:.30,p:{w:.86,h:.98}},
  steps:v=>{const u=v.narrowA();return {x:colX(v.word0())+(u?0:.11),y:-9.46,z:.865,w:u?.42:.70,h:u?.46:.44,a:-.12,e:.17}}, // a few tablets from near, while the screws turn
  tab1:v=>({x:colX(v.cw)-.035,y:gy(5.4),z:gz(5.4)+.045,w:.60,h:1.40,a:-.17,e:.34}),
  capv:v=>{const c=cellOf[v.hot];return {x:c.x+.012,y:c.y-.02,z:c.z+CAPZ+.02,w:.40,h:.46,a:-.24,e:.42}}});

/* what the second picture shows for a number: the stations in it, the place to look at (w, h: metres to take in) */
const SIGHT={
  step:n=>({g:'t'+n.v,st:['G','H','R'],x:colX(n.v),y:YR-.011,z:RACK.z,w:.30,wn:.246,h:.34,a:-.15,e:.10,f:.24}),
  p1:n=>({g:'c',st:['G','C'],x:X1(n.i),y:-.05,z:Z1(n.h)+.012,w:.36,h:.40,a:.07,e:.08,f:.23}),
  dial:n=>({g:'c',st:['G','C'],x:-.52,y:-.05,z:Z1(n.h)+.045,w:.36,h:.40,a:.07,e:.08,f:.23}),
  p2:n=>({g:'d',st:['G','D'],x:XV(n.v),y:-.05,z:ZPV(n.h)+.01,w:.34,h:.40,a:.07,e:.08,f:.23}),
  rod:n=>({g:'d',st:['G','D'],x:XV(n.v),y:-.12,z:4.12,w:.50,h:.56,a:.07,e:.05,f:.23})};

Object.assign(SC,{
tabs:{ex:['tablet'],step:0,bst:3,view:'tabs',title:'How it tells words apart',
  text(){return `<p>A brass machine can’t read. So each of its 24 words has a brass tablet with thirteen steps along the edges, and the machine tells the words apart by how high the steps are. It feels them with small metal rods called feelers.</p><p>${this.small?'But nobody knew how high to make each step.':'That much was decided when the machine was designed. What nobody knew was how high to make each step.'} Training has to find that out, so every step has its own screw on the bench.</p>`},
  btn(){return [{t:'Turn one of the screws',main:1,fn:()=>{this.onGesture();this.go('tab1')}},{t:'Skip to the facts',link:1,fn:()=>{this.onGesture();this.go('facts')}}]},
  tags(){if(this.view!=='tabs')return null;const v=this.cw;return {n:[{k:'t',t:`tablet of <b class="w">${V[v]}</b>`,p:[colX(v)+.085,YR-.012,RACK.z-.052],d:[46,50],w:3,must:1},{k:'s',t:`its 13 screws`,p:this.headAt(A.par(v,2)),d:[-60,-40],w:2}]}},
  enter(){this.cw=this.word0()}},

// thirteen screws and the tablet of the same word. Each screw moves one step
tab1:{ex:['step'],step:0,bst:3,view:'tab1',back:'tab1',pair:1,title:'One screw for every step',
  rng:{l(){return `Screw ${rowOf[this.hot]+1}`},say:'Height of the marked screw',get(){return (this.T.p[this.hot]+1)/2},set(v){this.setNum(v*2-1)},key(d){this.setNum(this.T.p[this.hot]+d*.04)},out(){return sg(this.T.p[this.hot])}},
  text(){const n=w(this.cw),r=rowOf[this.hot]+1,p=this.T.p[this.hot];
    return !this.tried?`<p>These thirteen screws belong to the word ${n}, and its tablet is on the right.</p><p>Drag a screw up or down, and the step with the same number moves with it.</p>`
    :`<p>Screw ${r} is at ${sg(p)}, so step ${r} is ${mm(p)?`${mm(p)} mm ${p>0?'higher':'lower'} than it would be at 0`:'right where 0 would put it'}.</p><p>These thirteen numbers are all the machine gets when it reads ${n}. A list like this is called an <b>embedding</b>${this.short?'. Chat programs have one for every word too, with thousands of numbers.':', and chat programs have one for every word too, with thousands of numbers in it.'}</p>${this.tall?'':this.short?'<p>For now the heights are random, so the machine can tell the words apart but doesn’t know what to say.</p>':'<p>For now the heights are random. No two tablets are alike, so the machine can already tell the words apart. It just doesn’t know what to say yet.</p>'}`},
  btn(){return [this.capsSeen?{t:this.small?'Choose the facts':'Choose what it learns',main:this.tried?1:0,fn:()=>this.go('facts')}:{t:this.small?'The blue caps':'What the blue caps are for',main:this.tried?1:0,fn:()=>this.go('caps')},{t:'Turn all 13',dis:this.busy,fn:()=>{this.onGesture();this.tried=true;this.run.start(this.wave(),'main');this.draw()}},this.small?null:{t:'Next screw',link:1,fn:()=>{this.hold(A.par(this.cw,(rowOf[this.hot]+1)%13));this.snd.key()}}]},
  grab(){return Array.from({length:13},(_,r)=>A.par(this.cw,r))},
  tip(){return this.small?'Drag up or down':'Drag a screw up or down'},caps(){return [`screws of ${V[this.cw]}`,`tablet of ${V[this.cw]}`]},
  enter(){if(this.cw==null||this.id0==='caps')this.cw=this.word0();this.tried=false;this.hot=A.par(this.cw,4);this.keepNumbers();this.pairUp(this.hot)},
  *run(){if(this.reduce)return;yield 1.9;if(!this.tried)yield* this.wave()},
  leave(){this.letGo()}},

// the other numbers: places of pulleys on their levers, and two smaller kinds
caps:{ex:['plates'],step:0,bst:3,view:'capv',back:'capv',pair:1,
  title(){const k=this.part1.k;return this.small?{p1:'Blue cap: a pulley',p2:'Blue cap: a pulley',dial:'White cap: a dial',rod:'White cap: a rod'}[k]:{p1:'A blue cap means a pulley',p2:'A pulley on the second wall',dial:'A white cap means a dial',rod:'A white cap can also mean a rod'}[k]},
  rng:{l:'This number',say:'Height of the screw',get(){return (this.T.p[this.hot]+1)/2},set(v){this.setNum(v*2-1)},key(d){this.setNum(this.T.p[this.hot]+d*.04)},out(){return sg(this.T.p[this.hot])}},
  text(){const n=this.part1;if(!this.hasWall(n))return this.machine.failed?`<p>This part of the machine didn’t load. Check your connection and try again.</p>`:`<p>This screw belongs to a part of the machine behind the curtain, and that part is still loading.</p>`;
    const was=this.back&&!this.after?sg(this.p0?this.p0[this.hot]:this.T.p[this.hot]):'';
    return n.k==='p1'?`<p>The machine does its arithmetic with levers. There are 384 of them, each with a pulley${this.small?', and the further out it sits,':' on it, and the further out the pulley sits,'} the more cord it pulls.${this.small?' ':'</p><p>'}${was?`Every pulley has a screw with a blue cap. Training left this one at ${was}, so its pulley was pushed to ${was} on its lever.`:this.small?'Every pulley has a screw with a blue cap. Turn this one and watch its pulley.':'Training has to find the right spot for every pulley, so each one has a screw with a blue cap. Turn this one and watch its pulley on the right.'}</p>`
     :n.k==='p2'?`<p>The levers hang on two walls, 96 on the first and 288 on the second. That gives each of the 24 words twelve levers on the second wall, and this pulley is one of the twelve for ${w(n.v)}.</p>`
     :n.k==='dial'?`<p>Each row of the first wall adds up what its eight pulleys pull. Then a dial at the end of the row adds one more number, which is always the same. This screw sets that number.</p>`
     :`<p>Every word has a rod, and whichever rod ends up tallest is the word the machine says. This screw sets how high the rod of ${w(n.v)} stands before anything moves it.</p>`},
  fig(){const k=this.part1.k,h=c=>`<i class="scr ${c}"></i>`,r=(c,l,n,on)=>`<span class="${on?'on':''}">${h(c)}${l}</span><span class="tr"><i style="left:0;width:${(n/7.32).toFixed(1)}%;--c:var(--brass)"></i></span><span class="v">${n}</span>`;
    return {c:'fig rows kinds',h:r('','steps on tablets',312)+r('b','pulleys on levers',384,k==='p1'||k==='p2')+r('w','dials and rods',36,k==='dial'||k==='rod')+`<span>numbers in all</span><span></span><span class="v"><b>732</b></span>`}},
  btn(){const n=this.part1,b=!!this.back&&!this.after,lost=this.machine.failed&&!this.hasWall(n),on={t:b?'Undo the training':this.small?'Choose the facts':'Choose what it learns',main:lost?0:1,fn:()=>{this.onGesture();this.go(b?'blank':'facts')}};
    return lost?[{t:'Try again',main:1,fn:()=>{this.machine.retry();this.draw()}},on]:[on,{t:this.small?'Another screw':'Show another screw',fn:()=>this.nextKind()}]},
  grab(){return this.hasWall(this.part1)?[this.hot]:[]},
  tip(){return this.small?'Drag up or down':'Drag this screw up or down'},caps(){const k=this.part1.k;return ['screw on the bench',k==='p1'||k==='p2'?'pulley in the machine':k==='dial'?'dial in the machine':'rod in the machine']},
  tags2(){const n=this.part1,p=this.S.p[this.hot],W=this.W,s=sg(p);
    if(n.k==='p1'){const q=W.get(`C.pul.${n.h}.${n.i}`),x=X1(n.i),z=Z1(n.h);if(!q)return null;return {n:[{k:'p',t:`pulley at <b>${s}</b>`,p:[q.x,-.06,q.z],d:[this.narrowPair?0:p>0?-50:50,64],w:3,red:1,r:17,must:1},{k:'a',t:'−1',p:[x-ARM,-.06,z],d:[this.narrowPair?-1:-16,-40],w:1},{k:'b',t:'+1',p:[x+ARM,-.06,z],d:[this.narrowPair?1:16,-40],w:1}],o:[{p:[q.x,-.06,q.z],r:17,red:1}]}}
    if(n.k==='p2'){const q=W.get(`D.pul.${n.v}.${n.h}`),l=W.get(`D.lev.${n.v}.${n.h}`);if(!q||!l)return null;const x=XV(n.v);return {n:[{k:'p',t:`pulley at <b>${s}</b>`,p:[q.x,-.06,q.z],d:[58,p>0?40:-40],w:3,red:1,r:17,must:1},{k:'a',t:'−1',p:[x,-.06,l.z-.085],d:[-44,10],w:1},{k:'b',t:'+1',p:[x,-.06,l.z+.085],d:[-44,-10],w:1}],o:[{p:[q.x,-.06,q.z],r:17,red:1}]}}
    if(n.k==='dial'){const a=DIAL.a0+2*C.U/DIAL.r*p,q=[DIAL.x+.066*Math.cos(a),-.064,Z1(n.h)+.038+.066*Math.sin(a)];return {n:[{k:'p',t:`dial set to <b>${s}</b>`,p:q,d:[46,80],w:3,red:1,r:11,must:1}],o:[{p:q,r:11,red:1}]}}
    const q=W.get(`D.lab.${n.v}`);return q?{n:[{k:'p',t:`rod at <b>${s}</b>`,p:[q.x+.078,-.12,q.z-.10],d:[30,-74],w:3,red:1,must:1}]}:null},
  enter(){this.capsSeen=true;this.sim.load(toModel(this.T.p));const c=this.word0(),p=this.T.p,pick=L=>L.find(i=>Math.abs(p[i])>.25&&Math.abs(p[i])<.85)??L.find(i=>Math.abs(p[i])<.98)??L[0],up=n=>[...Array(n).keys()];
    // one of each kind, not too close to the middle or to an end
    this.kinds=[pick([3,4,2,5].flatMap(h=>[3,4,2,5].map(i=>OFF.W1+h*8+i))),pick([c,c+1,c-1,c+2,c-2].flatMap(v=>[5,6,4,7,3,8].map(h=>OFF.W2+v*12+h))),pick([3,4,2,5,6].map(h=>OFF.b+h)),pick([c,...up(24).filter(v=>v>8&&v!==c)].map(v=>OFF.c+v))];this.kn=0;this.hot=this.kinds[0];this.tried=false;this.keepNumbers();this.pairUp(this.hot)},
  leave(){this.letGo()}}
});

/* ------------------------------------------------------------------ turning the screws */
Object.defineProperties(Visit.prototype,Object.getOwnPropertyDescriptors({
  // the screws that a step puts into the visitor's hand, and the one that the slider moves
  get grabs(){const s=this.sc;return s&&s.grab?s.grab.call(this):[]},
  get hotNow(){const g=this.grabs;return g.length===1?g[0]:g.length?this.hot:-1},
  inArea(q){const A=this.area();return q&&q[0]>A.l&&q[0]<A.r&&q[1]>A.t&&q[1]<A.b?q:null},
  get part1(){return partOfNumber(this.hot)},
  get narrowPair(){return this.half().w<240},
  word0(){return 9+(this.fk/7|0)},                                    // the word of the chosen fact
  headAt(i){const c=cellOf[i],z=headZ(c,this.S.p[i]);return this.pr?[c.x,c.y-.006,z+.020]:[c.x,c.y-.02,z+.008]},
  // the numbers as they stood. While the bench still holds the numbers of a finished machine, they are put back when the step is left
  keepNumbers(){this.p0=this.back&&!this.after?Float32Array.from(this.T.p):null},
  letGo(){this.fast(()=>this.run.finish('main'));this.knob=this.spin=this.pin2=null;this.canvas.classList.remove('grabbing');if(this.p0){const i=this.p0,T=this.T;let d=0;for(let k=0;k<732;k++)d=Math.max(d,Math.abs(T.p[k]-i[k]));T.p.set(i);if(!this.bench.pT)this.S.p.set(i);if(d>.01)this.snd.crank();this.p0=null}this.need=true},
  hold(i){if(i===this.hot)return;this.hot=i;this.need=true;this.draw()},
  // one number gets another value: its screw turns, and the part it stands for follows
  setNum(v){v=clamp(v,-1,1);const i=this.hot,p=this.T.p;if(Math.abs(v-p[i])>.02)this.snd.crank();if(Math.abs(v-p[i])>.004)this.moved1=(this.moved1||0)+Math.abs(v-p[i]);p[i]=this.S.p[i]=v;if(this.moved1>.25)this.tried=true;this.toWall(i,v);this.need=true},
  toWall(i,v){const n=partOfNumber(i),s=this.sim;if(n.k==='p1')s.W1[n.h][n.i]=v;else if(n.k==='p2')s.W2[n.v][n.h]=v;else if(n.k==='dial')s.M.m.b[n.h]=v;else if(n.k==='rod')s.M.m.c[n.v]=v;else return;s.rechoose();s.dirty=true},
  hasWall(n){return n.k==='step'||this.W.stations.has(n.k==='p1'||n.k==='dial'?'C':'D')},
  nextKind(){this.onGesture();this.kn=(this.kn+1)%4;this.hot=this.kinds[this.kn];this.tried=this.moved1=0;this.snd.key();this.pairUp(this.hot);this.look('capv');this.draw(true)},
  // the thirteen screws of a word go up and down one after another, and their steps with them
  *wave(){const me=this,p=this.T.p,S=this.S,L=SC.tab1.grab.call(this),a=L.map(i=>p[i]),D=1.15,G=.24,T=G*12+D,h=this.hot;let last=-1;
    yield tw(T,(k,q)=>{let on=-1;L.forEach((i,r)=>{const u=clamp((q*T-r*G)/D,0,1);p[i]=S.p[i]=clamp(a[r]+.62*Math.sin(2*Math.PI*u)*(a[r]>0?-1:1),-1.1,1.1);if(u>0&&u<.5)on=r});if(q>=1)L.forEach((i,r)=>{p[i]=S.p[i]=a[r]});if(on>=0&&on!==last){last=on;me.hot=L[on];me.snd.crank()}me.need=true},lin);this.hot=h;this.need=true},
  /* ---------------------------------------------------------------- the second picture */
  // the free part of the picture; while there are two pictures, its left half
  area(ov=0){const P=this.pr;if(!P||!P.goal)return this.full(ov);const A=this.full(0),r=Math.round((A.l+A.r)/2)-4;return {l:A.l,t:A.t,r,b:A.b,w:r-A.l,h:A.b-A.t}},
  half(){const A=this.full(0),l=Math.round((A.l+A.r)/2)+4,s=this.stage,r=A.r>s.w-3?A.r-14:A.r-5,t=A.t+(this.small?13:17),b=A.b>s.h-10?A.b-8:A.b-5;return {l,t,r,b,w:r-l,h:b-t}},
  // the part that number i stands for is shown on the right
  pairUp(i){const n=partOfNumber(i),P=this.pr,V=SIGHT[n.k](n);this.moved1=0;if(P&&P.goal&&P.v.g===V.g){P.n=n;P.v=V;P.next=null;return}
    if(P&&P.open>0){P.goal=1;P.next={n,v:V};return}
    this.pr={n,v:V,open:0,goal:1,next:null,c:null,da:0,de:0,z:1,cam:new THREE.PerspectiveCamera(26,1,.02,60)};this.pr.cam.up.set(0,0,1)},
  unpair(){const P=this.pr;if(P){P.goal=0;P.next=null}},
  // every frame: the frame opens or shuts, its camera goes to its place
  pairStep(dt){const P=this.pr,S=this.stage;if(!P)return false;const up=P.goal&&!P.next;P.open=this.reduce?+up:clamp(P.open+(up?1.7:-3.4)*dt,0,1);
    if(P.next&&P.open===0){Object.assign(P,P.next);P.next=P.c=null;P.da=P.de=0;P.z=1;this.need=true}
    if(!P.goal&&P.open===0){this.pr=S.two=null;this.pairBox(null);S.dirty=true;return true}
    const R=this.half(),has=this.hasWall(P.n);const v=P.v,f=v.f,d=Math.max((R.w<240&&v.wn||v.w)/Math.max(60,R.w-16),v.h/Math.max(60,R.h-44))*R.h/(2*f)*P.z,g={x:v.x,y:v.y,z:v.z,a:v.a+P.da,e:v.e+P.de,d};
    if(!P.c)P.c=this.reduce?{...g}:{...g,a:g.a-.16,d:g.d*1.18};const c=P.c,k=this.reduce||this.spin||this.pin2?1:1-Math.exp(-dt*4.2);let mv=0;for(const q in g){const e=g[q]-c[q];mv=Math.max(mv,Math.abs(e));c[q]+=e*k}
    const ce=Math.cos(c.e),m=P.cam;m.fov=2*Math.atan(f)*180/Math.PI;m.position.set(c.x+c.d*ce*Math.sin(c.a),c.y-c.d*ce*Math.cos(c.a),c.z+c.d*Math.sin(c.e));m.lookAt(c.x,c.y,c.z);m.near=Math.max(.008,c.d*.06);
    const o=S.two||(S.two={cam:m,target:new THREE.Vector3()}),sh=P.open*(2-P.open),key=[R.l,R.t,R.w,R.h,sh,has].join();o.cam=m;o.x=R.l;o.y=R.t;o.w=R.w;o.h=R.h;o.open=has?sh:0;o.target.set(c.x,c.y,c.z);o.dist=c.d;if(o.g!==v.g){o.g=v.g;o.st=new Set(v.st)}o.cords=this.benchCords||0;
    this.pairBox(R,sh,has);const ch=P.key!==key||mv>1e-4;if(P.key!==key){P.key=key;if(has!==P.has){P.has=has;this.need=true}}if(ch)S.dirty=true;return false},
  // the frame on the page: its place, the two titles, a message while a part is on its way
  pairBox(R,k,has){const B=this.pbox||(this.pbox=Object.assign({p:document.querySelector('#pair'),l:document.querySelector('#pcap')},{}));if(!R){if(!B.p.hidden){B.p.hidden=B.l.hidden=true;B.key=''}return}
    const c=this.sc&&this.sc.caps?this.sc.caps.call(this):B.c||['',''],msg=has?'':this.machine.failed?'':`One moment: ${Math.round(this.machine.frac*100)}%`,A=this.full(0),key=[R.l,R.t,R.w,R.h,k.toFixed(3),c,msg].join('|');if(B.key===key)return;B.key=key;B.c=c;B.p.hidden=B.l.hidden=false;
    Object.assign(B.p.style,{left:R.l+'px',top:R.t+'px',width:R.w+'px',height:R.h+'px',clipPath:k>=1?'none':`inset(-20px ${((1-k)*100).toFixed(1)}% -20px -20px)`});B.p.classList.toggle('wait',!has);
    B.p.querySelector('b').textContent=c[1];B.p.querySelector('p').textContent=msg;B.l.style.opacity=k;B.l.style.left=(A.l+R.l-8)/2+'px';B.l.style.top=R.t+'px';B.l.firstElementChild.textContent=c[0]},
  // a wall of the machine as it hangs, with the numbers that the screws hold; only the wall that is shown
  wallPlace(out){const P=this.pr;if(!P||P.n.k==='step'||!this.hasWall(P.n))return;const k=P.v.st[1],s=this.sim.state();s.wall=this.air;stations[k].place(level(this.sim,s,k),out,this.sim.M);this.sim.dirty=false},
  // a point of the hall in the second picture -> its place on the page
  px2(p){const o=this.stage.two,m=o&&o.pv;if(!m||!o.open)return null;const e=m.elements,W=e[3]*p[0]+e[7]*p[1]+e[11]*p[2]+e[15];if(W<.02)return null;return [o.x+((e[0]*p[0]+e[4]*p[1]+e[8]*p[2]+e[12])/W*.5+.5)*o.w,o.y+(.5-(e[1]*p[0]+e[5]*p[1]+e[9]*p[2]+e[13])/W*.5)*o.h]},
  /* ---- numbers 1 to 13 beside the screws and on the steps, and names in the second picture */
  pairNames(calm){const P=this.pr,s=this.sc,on=!!(P&&P.goal&&s&&s.pair&&P.open>=1&&!P.next),q=[];
    if(!this.labels2){const box=document.querySelector('#labs2');this.labels2=new Labels({box,over:this.over,px:p=>this.px2(p)});const g=this.numG=document.createElementNS(NS,'g');g.setAttribute('class','nums');this.over.appendChild(g);this.numE=[];document.fonts&&document.fonts.ready.then(()=>this.labels2.fresh())}
    const t=on&&s.tags2&&this.hasWall(P.n)?s.tags2.call(this):null,R=on?this.half():null;this.labels2.frame(t,R?{...R,t:R.t+16}:this.full(0),!!t,this.small);
    if(on&&this.id==='tab1'){const A=this.area(),v=this.cw,p=this.S.p,L=s.grab.call(this);L.forEach((i,r)=>{const c=cellOf[i],a=calm?this.px([c.x-.106,c.y,c.z+.050]):null,b=this.px2(stepP(v,r,p[i],.018)),hot=i===this.hot;q.push(a&&a[0]<A.r-12&&a[1]>A.t+8&&a[1]<A.b-8?[a,r+1,hot]:null,b&&b[0]>R.l+10&&b[0]<R.r-10&&b[1]>R.t+10&&b[1]<R.b-10?[b,r+1,hot]:null)})}
    const E=this.numE;while(E.length<q.length){const g=document.createElementNS(NS,'g');g.innerHTML='<circle/><text dy=".35em"></text>';this.numG.appendChild(g);E.push(g)}
    const r=this.small?8:10.5;for(let i=0;i<E.length;i++){const e=E[i],d=q[i],k=d?`${d[0][0].toFixed(1)},${d[0][1].toFixed(1)},${d[1]},${d[2]},${r}`:'';if(e._k===k)continue;e._k=k;if(!d){e.style.display='none';continue}e.style.display='';e.setAttribute('transform',`translate(${d[0][0].toFixed(1)} ${d[0][1].toFixed(1)})`);e.setAttribute('class',d[2]?'hot':'');e.firstChild.setAttribute('r',r);e.lastChild.textContent=d[1]}
    // the marked step, drawn along its edge
    let d='';if(on&&this.id==='tab1'){const n=rowOf[this.hot],x=n<6?.0168:.0143,y=YR-.0055,z=RACK.z+(n<6?TH/2:-TH/2)+CUT*this.S.p[this.hot],m=colX(this.cw)+stepDX(n),a=this.px2([m-x,y,z]),b=this.px2([m+x,y,z]),inR=q=>q&&q[0]>R.l+2&&q[0]<R.r-2&&q[1]>R.t+14&&q[1]<R.b-3;if(inR(a)&&inR(b))d=`M${a[0].toFixed(1)} ${a[1].toFixed(1)}L${b[0].toFixed(1)} ${b[1].toFixed(1)}`}
    if(!this.edgeE){this.edgeE=document.createElementNS(NS,'path');this.edgeE.setAttribute('class','r1 edge');this.over.appendChild(this.edgeE)}if(this.edgeE._d!==d){this.edgeE._d=d;this.edgeE.setAttribute('d',d)}},
  /* ---- the pointer in the second picture: a step or a pulley can be taken in the hand, anything else turns the camera a little */
  pairDown(e,x,y,touch){const P=this.pr,s=this.sc;if(!P||!P.goal||!s.pair||!P.open)return false;const R=this.half();if(x<R.l||x>R.r||y<R.t||y>R.b)return false;if(e.button||this.knob||this.spin)return true;this.onGesture();
    let k=null,m=touch?44:34;if(!this.busy&&this.id==='tab1')for(const i of s.grab.call(this)){const r=rowOf[i],q=this.px2(stepP(this.cw,r,this.S.p[i],.02));if(!q)continue;const d=Math.hypot(q[0]-x,(q[1]-y)*.6);if(d<m){m=d;k={i,x:0,y:-1}}}
    else if(!this.busy&&s.grab.call(this).length){const n=P.n,q=n.k==='p1'?this.W.get(`C.pul.${n.h}.${n.i}`):n.k==='p2'?this.W.get(`D.pul.${n.v}.${n.h}`):null,a=q&&this.px2([q.x,-.06,q.z]),b=q&&this.px2([q.x+(n.k==='p1'?ARM:0),-.06,q.z+(n.k==='p2'?.085:0)]);if(a&&Math.hypot(a[0]-x,a[1]-y)<(touch?56:44)){const u=n.k==='p1'?b[0]-a[0]:a[1]-b[1];k=n.k==='p1'?{i:this.hot,x:1,y:0,u}:{i:this.hot,x:0,y:-1,u}}}
    this.canvas.setPointerCapture(e.pointerId);this.canvas.classList.add('grabbing');
    if(k){this.hold(k.i);this.knob={id:e.pointerId,x,y,at:[x,y],two:1,v:this.T.p[k.i],kx:k.x/(k.u||110),ky:k.y/(k.u||110)}}else this.spin={id:e.pointerId,x,y,at:[x,y],a:P.da,e:P.de};return true},
  // a second finger: the first one lets go of its screw or part, and together they bring the picture closer in which they began
  second(e){const K=this.knob||this.spin;if(!K)return true;const r=this.canvas.getBoundingClientRect(),q=[e.clientX-r.left,e.clientY-r.top],a=K.at,P=this.pr,two=K.two||!this.knob;if(this.knob&&Math.hypot(a[0]-K.x,a[1]-K.y)<14)this.id==='one'?this.setOne(K.v):this.setNum(K.v);this.knob=this.spin=null;
    if(!two){this.rig.ptrs.set(K.id,[a[0]+r.left,a[1]+r.top]);return false}
    if(P){this.canvas.setPointerCapture(e.pointerId);this.pin2={q:{[K.id]:a,[e.pointerId]:q},d:Math.max(8,Math.hypot(a[0]-q[0],a[1]-q[1])),x:(a[0]+q[0])/2,y:(a[1]+q[1])/2,z:P.z,a:P.da,e:P.de}}return true},
  pinch(type,e){const N=this.pin2,P=this.pr,id=e.pointerId;if(!(id in N.q))return true;
    if(type==='up'){const o=Object.keys(N.q).map(Number).find(k=>k!==id),q=N.q[o];this.pin2=null;if(P&&P.goal)this.spin={id:o,x:q[0],y:q[1],at:q,a:P.da,e:P.de};else this.canvas.classList.remove('grabbing');return true}
    const r=this.canvas.getBoundingClientRect();N.q[id]=[e.clientX-r.left,e.clientY-r.top];if(!P)return true;const [a,b]=Object.values(N.q);P.z=clamp(N.z*N.d/Math.max(8,Math.hypot(a[0]-b[0],a[1]-b[1])),.45,1.7);P.da=clamp(N.a-((a[0]+b[0])/2-N.x)*.005,-.6,.6);P.de=clamp(N.e+((a[1]+b[1])/2-N.y)*.004,-.30,.5);this.stage.dirty=true;return true},
  pairTurn(x,y){const P=this.pr,s=this.spin;if(!P||!s)return;P.da=clamp(s.a-(x-s.x)*.005,-.6,.6);P.de=clamp(s.e+(y-s.y)*.004,-.30,.5);this.stage.dirty=true},
  pairWheel(e){const P=this.pr;if(!P||!P.goal)return false;const r=this.canvas.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top,R=this.half();if(x<R.l||x>R.r||y<R.t||y>R.b)return false;P.z=clamp(P.z*Math.exp(clamp(e.deltaY,-60,60)*.0013),.6,1.7);return true}
}));
}
