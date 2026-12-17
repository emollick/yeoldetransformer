// visit.js: the course of a visit. Facts, cards, the first guess, the loss, the corrections, training; cutting and assembly are in fit.js. Each scene has a view, a text, buttons and a script, and names for the parts that its text speaks of.
// The numbers are trained here and nowhere else: net.js works out every guess and every correction; the bench shows them.
import * as THREE from 'three';
import {Bench,factUnder,factPoint,factFrame,PITCH,LOW,FULL} from './bench.js';
import {Cutter} from './cutter.js';
import {Assembly} from './assemble.js';
import {Signs} from './signs.js';
import {Curtain} from './curtain.js';
import {WSound} from './wsound.js';
import {Runner,tw,par,ease,easeIn,easeOut,ease5,lin,clamp,mix} from './script.js';
import {Trainer,toModel,RECIPE,OFF} from './net.js';
import {chip} from './dias.js';
import {Labels} from './labels.js';
import {fit} from './fit.js';
import {back} from './back.js';
import {pair} from './pair.js';
import {WORDS as V,BANK,colX,gy,gz,DESK,REC,FACT,SC as RODS,BAR,BDY,BDZ,BENCH,local} from '../kin/W_geo.js';
import {rodTop} from '../kin/st_I.js';
import {numberAt} from '../kin/st_J.js';
import {cells} from '../kin/st_H.js';
const $=s=>document.querySelector(s),NS='http://www.w3.org/2000/svg';
export const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c)); // what the machine's makers taught it
const ANS=['YES','NO','PERHAPS'],nounOf=k=>9+(k/7|0),adjOf=k=>17+k%7;
const w=(i,c='')=>`<b class="w${c?' '+c:''}">${V[i]}</b>`,tiles=(a,c='')=>a.map(i=>`<i class="wd${c?' '+c:''}">${V[i]}</i>`).join(''),n0=x=>Math.round(x).toLocaleString('en-US'),pct=x=>x<.005?'under 1%':x>.995?'over 99%':Math.round(x*100)+'%',f1=x=>x<.095?x.toFixed(x<.0095?3:2):x.toFixed(1);
const MARK={2:'question mark',5:'exclamation mark',6:'full stop'},the=i=>MARK[i]?'the '+MARK[i]:w(i); // a lone dot would be lost in a sentence
const bar=(l,f,v,c)=>`<span>${l}</span><span class="tr"><i style="left:0;width:${clamp(f*100,0,100).toFixed(1)}%;--c:${c||'var(--brass)'}"></i></span><span class="v">${v}</span>`;
// the perplexity that belongs to a loss, as the number plates show it: whole words, and everything above 24 is the same. The row of 24 small plates in the text shows it too
const pp=l=>Math.exp(Math.max(0,l)),ppn=l=>Math.max(1,Math.round(pp(l))),ppRow=l=>{const n=ppn(l);return `<span>perplexity</span><span class="pp${n>24?' over':''}">${Array.from({length:24},(_,i)=>i<n?'<i class="on"></i>':'<i></i>').join('')}</span><span class="v">${n>24?'&gt;24':n}</span>`};
const nud=n=>`${n0(n)} nudge${n===1?'':'s'}`;
const wish=(k,f)=>[0,1,nounOf(k),adjOf(k),2,3,4,5,1,nounOf(k),0,...(f===1?[7]:f===2?[8]:[]),adjOf(k),6]; // the sentence made from a fact
/* ------------------------------------------------------------------ where to stand. w, h: metres to take in; a: azimuth, e: elevation; p: other values for an upright picture; ov: how far the plate may overlap */
export const VW={
  bench:{n:'The whole bench',x:.10,y:-7.1,z:2.05,w:12.0,h:6.4,a:-.10,e:.165,f:.47,ov:.42,p:{x:.15,w:7.2,h:5.9,a:-.16,e:.13,z:2.4}},
  open:{x:.10,y:-7.1,z:2.12,w:12.4,h:6.6,a:-.20,e:.155,f:.47,ov:.42,p:{x:.15,w:7.5,h:6.2,a:-.20,e:.12,z:2.45}},
  facts:{n:'Fact board',x:4.29,y:-7.35,z:2.17,w:1.98,h:1.78,a:-.40,e:.02},
  cards:{n:'Cards',x:.15,y:-10.33,z:.49,w:1.80,h:.78,a:0,e:.60},
  desk:{x:.15,y:-10.2,z:.62,w:4.6,h:1.3,a:-.10,e:.42,p:{w:2.4,h:1.2}},
  flags:{x:-.50,y:-9.55,z:.98,w:4.0,h:1.3,a:0,e:.34,p:{x:-.55,w:2.6}},
  screws:{n:'Screws',x:.15,y:-7.4,z:2.0,w:5.9,h:4.3,a:-.06,e:.30,p:{w:4.4}},
  drums:v=>{const [a,b]=v.near;return {x:(a.x+b.x)/2+.04,y:(a.y+b.y)/2,z:(a.z+b.z)/2+.03,w:v.narrowA()?.85:1.35,h:.80,a:-.08,e:.40}}, // two of the corrections from near
  turns:v=>({x:clamp(colX(v.card.t)-.3,-1.2,1.4),y:-5.35,z:3.50,w:2.1,h:1.35,a:-.20,e:.30}),
  rods:{n:'Word rods',x:.15,y:-4.27,z:3.98,w:6.1,h:3.1,a:0,e:.05,ov:1,p:{w:4.0,h:1.9,z:4.5}}, // the rods stand above the plate with the text
  rodt:v=>({x:clamp(colX(v.card.t)+.12,-1.2,1.5),y:-4.27,z:4.44,w:2.9,h:1.42,a:-.10,e:.04}),
  one:v=>({x:clamp(colX(v.card.t)+.14,-2.1,2.4),y:-4.40,z:v.small?4.05:4.135,w:1.62,h:v.small?1.40:1.15,a:-.16,e:.12}), // one screw and the rod above it
  rodw:{x:.15,y:-4.6,z:4.25,w:5.9,h:2.5,a:0,e:.13,p:{w:3.6,h:2.5}},
  rec:{n:'Loss recorder',x:-4.14,y:-7.40,z:2.42,w:2.10,h:1.92,a:.40,e:.02,p:{w:2.02}},
  plates:{x:-3.98,y:-7.42,z:2.88,w:1.90,h:.86,a:.40,e:.02},
  engine:{n:'Steam engine',x:4.25,y:-9.70,z:.82,w:2.3,h:1.75,a:-.34,e:.20},
  // along the bench while the cutting goes on
  cutters:v=>{const k=ease(clamp(v.cutter.done/732,0,1)),u=v.narrowA();return {x:mix(-.75,1.0,k),y:-7.6,z:2.0,w:u?4.0:6.0,h:4.4,a:mix(.46,.10,k),e:.28}},
  stacks:{x:.62,y:-9.9,z:.84,w:3.0,h:1.25,a:-.45,e:.30,p:{w:2.4}},
  whole:{x:.15,y:0,z:2.5,w:13.4,h:5.45,a:0,e:.07,ov:.3,p:{x:-.3,w:9.5,h:5.6,a:-.44,e:.09}},
  rackv:{x:2.2,y:-.8,z:4.35,w:7.0,h:4.3,a:-.50,e:.10,p:{w:5.4}},
  keysv:{x:2.48,y:-1.7,z:.75,w:6.2,h:2.2,a:-.42,e:.30,p:{w:4.6}}};
VW.cutters.n='Cutters';
export const LIST=['bench','facts','cards','tabs','screws','rods','rec','engine','cutters'];
const PACE=[[0,2.6],[10,3.6],[30,5.5],[60,9],[150,20],[300,34],[500,60],[4000,60]]; // nudges a second: slow at first, while every one changes the answers
const paceAt=k=>{let i=0;while(i<PACE.length-2&&k>=PACE[i+1][0])i++;const[a,b]=[PACE[i],PACE[i+1]];return mix(a[1],b[1],clamp((k-a[0])/(b[0]-a[0]),0,1))};
const rowOf=new Uint8Array(732);for(const B of BANK)for(let c=0;c<B.n;c++)for(let r=0;r<B.rows;r++)rowOf[B.par(c,r)]=B.g0+r;
const SHEETS=[1000,2000,4000,8000,16000]; // lengths of the recorder's sheets, in nudges
// is this answer a proper sentence of the kind on the cards, right or wrong?
export const formed=a=>{if(a[0]!==3||a[1]!==4||a[2]!==5||a[3]!==1||!(a[4]>8&&a[4]<17)||a[5]!==0)return false;let i=6;if(a[i]===7||a[i]===8)i++;return a[i]>16&&a[i+1]===6&&a.length===i+2};
const line=(a,n=11)=>a.slice(0,n).map(i=>V[i]).join(' ')+(a.length>n?' …':'');
// names of parts that several steps point at: the rod of a word, the bar over the rods, the pen and the number plates of the recorder, a lamp of the fact board
const rodAt=(S,v)=>[colX(v),RODS.y-.02,rodTop(S.sc[v])-.004],barZ=S=>rodTop(0)+RODS.u*S.bar+BAR.gap,penAt=S=>local(REC,mix(REC.px0,REC.px1,S.pen.x),REC.pen,mix(REC.pz0,REC.pz1,S.pen.z)),lampAt=k=>local(FACT,FACT.x0+(k%7)*FACT.dx+FACT.lamp,0,FACT.z0-(k/7|0)*FACT.dz),W_=i=>`<b class="w">${V[i]}</b>`;
const LR1=.04; // one card alone: how far its nudge turns the screws

export class Visit{
  /* o: {stage,W,rig,sound,canvas,over,tag,full,reduce,coarse,sim,machine,ask}. full: the part of the picture that no plate covers */
  constructor(o){Object.assign(this,o);this.run=new Runner();this.facts=BOARD.slice();this.fk=0;this.t=0;this.air=0;this.speed=1;this.seed0=(Math.random()*2**31)|0;this.sample=0;this.ui={};this.snd=new WSound(o.sound);this.user=false;this.view='bench';this.curtDt=0;this.vec=new THREE.Vector3();this.ray=new THREE.Raycaster()}
  async init(labels){
    this.T=await Trainer.load('data/trainer.wasm');this.signs=new Signs(this.W,this.coarse?4:8);this.bench=new Bench(this.W,this.stage,this.signs);this.S=this.bench.S;this.curtain=new Curtain(this.W);this.cutter=new Cutter(this.bench,this.W,labels);this.cutter.snd=(k,x,T,q)=>{if(k==='mill')this.snd.mill(x,T,q);else if(k==='feel')this.snd.feel(x);else if(k==='turn')this.snd.turn(x);else this.snd.slide()};
    document.fonts&&document.fonts.ready.then(()=>{this.signs.redraw();this.need=true});
    const g=document.createElementNS(NS,'g');g.innerHTML='<path class="pa"/><path class="ah"/><path class="fr"/><circle class="hr"/><path class="gp"/>';this.over.appendChild(g);[this.oP,this.oA,this.oF,this.oR,this.oG]=g.children;this.tag2=$('#tag2');this.og=g;this.labels=new Labels({box:$('#labs'),over:this.over,px:p=>this.px(p)});document.fonts&&document.fonts.ready.then(()=>this.labels.fresh());this.buildUI();this.fresh();this.need=true}
  /* ---------------------------------------------------------------- numbers */
  // random heights for all screws. New ones are drawn until the loss on the first card fits on the dial
  fresh(){const T=this.T;T.data(this.facts);const c=this.first();let r,i=0;do{T.seed(this.seed0+=101);T.random();r=T.read(c.ctx,c.t)}while(i++<900&&!(r.loss>2.9&&r.loss<3.9&&r.L.indexOf(Math.max(...r.L))!==c.t&&T.ce>3.3&&T.ce<4.85));this.nudges=0;this.ripe=false;this.bench.pT=T.p;this.done=false;this.stopped=false;this.begun=false;this.pick=null;this.tried=false;this.g0=null}
  the(i){return the(i)}
  // the card for the lesson: the sentence of the chosen fact, up to the word that decides it
  first(){const k=this.fk,f=this.facts[k],s=wish(k,f),m=11;let no=0;for(const e of this.T.E){if(e.fact===k&&e.ctx.length===m)break;no++}return {ctx:s.slice(0,m),t:s[m],no:no+1,k}}
  get total(){return this.T.E.length}
  get right(){return V[this.card.t]}
  get lastNoun(){return nounOf(this.fk)}
  get lastAdj(){return adjOf(this.fk)}
  sayFact(k,f=this.facts[k]){return `the ${V[nounOf(k)].toLowerCase()} is ${f===1?'not ':f===2?'perhaps ':''}${V[adjOf(k)].toLowerCase()}`}
  /* ---------------------------------------------------------------- scenes */
  go(id){const o=this.sc;if(o&&o.leave)o.leave.call(this);this.fast(()=>this.run.finish('main'));this.id0=this.id;this.id=id;const s=this.sc=SCENES[id];this.ph=0;this.user=false;this.lit=-1;if(s.enter)s.enter.call(this);if(!s.pair)this.unpair();if(s.view)this.look(s.view,s.ms);if(s.run)this.run.start(s.run.call(this),'main');this.need=true;this.draw(true);const h=$('#say');if(h)h.textContent=this.ui.title}
  fast(f){const m=this.snd.mute;this.snd.mute=true;f();this.snd.mute=m}
  look(name,ms){this.view=name;this.user=this.aside=false;const f=()=>this.goal(name);this.rig.to(f,{ms:this.reduce?1:ms??null,ride:typeof VW[name]==='function'});this.marks()}
  moved(){if(!this.user){this.user=true;this.marks();this.draw(true)}}
  goal(name=this.view){let v=VW[name];if(typeof v==='function')v=v(this);const A=this.area(v.ov);if(v.p&&A.w/A.h<1.02)v={...v,...v.p};const s=this.stage,kp=s.h/(2*this.tan(this.fOf(name)));let d=Math.max(v.w/A.w,v.h/A.h)*kp;
    d=Math.min(d,(17.1+v.y)/Math.max(.2,Math.cos(v.a)*Math.cos(v.e)));return {x:v.x,y:v.y,z:v.z,a:v.a,e:v.e,d}}
  get over_(){const v=VW[this.view];return v&&typeof v!=='function'&&v.ov||0}
  // the angle of view, as the tangent of half its height: wider than in the machine's own page, because the camera has the works between itself and the machine; wider still for an upright picture
  tan(f){const a=(this.stage.w||16)/(this.stage.h||9);return a>=1.2?f:Math.min(.62,f*1.2/a)}
  fOf(name){const v=VW[name];return v&&v.f||.40}
  lens(){const y=this.rig.fly,g=this.fOf(this.view);if(this.f==null)this.f=g;if(this.user)return this.deg();if(y){if(y!==this.fly0){this.fly0=y;this.f0=this.f}const k=y.t/y.T;this.f=mix(this.f0,g,ease5(k>=0?Math.min(1,k):1))}else this.f+=(g-this.f)*.1;return this.deg()}
  deg(){return 2*Math.atan(this.tan(this.f))*180/Math.PI}
  narrowA(){const A=this.area();return A.w/A.h<1.02}
  get narrow(){const s=this.stage;return s.h<520||s.w<700&&s.h<780} // little room for text
  get small(){const s=this.stage;return s.h<520||s.w<700} // a phone
  get short(){return this.small||this.stage.h<620} // little room for text
  get tall(){const s=this.stage;return s.w<700&&s.h>=520} // a phone held upright: the plate lies under the picture and is low
  resized(w,h){this.more();this.labels&&this.labels.fresh();const A=this.area(this.over_),k=[w,h,A.l,A.t,A.r,A.b].map(Math.round),o=this.was||k;this.was=k;if(this.user||!this.sc||!window.READY)return;const d=k.reduce((a,x,i)=>a+Math.abs(x-o[i]),0);if(d>14&&!this.rig.ride)this.again_()}
  again_(){if(this.user)return;const r=this.rig,c=this.view;if(VW[c])r.to(()=>this.goal(c),{ms:this.reduce?1:r.fly?Math.max(350,(r.fly.T-r.fly.t)*1000):450,ride:typeof VW[c]==='function'})}
  get busy(){return this.run.list.some(r=>r.tag==='main'&&!r.done)&&!this.going}
  get waiting(){return this.id==='curtain'||this.id==='recall'} // the visitor waits for the machine
  // a part asked for from outside the course of the visit: a button leads back
  show(v){if(VW[v]){this.look(v);this.aside=v!==this.sc.view;this.draw(true)}}
  /* ---------------------------------------------------------------- every frame */
  advance(dt){this.t+=dt;let m=!!this.need;this.need=false;this.run.update(dt);if(this.sc.tick&&this.sc.tick.call(this,dt))m=true;
    if(this.bench.on.size>1){if(this.bench.update(dt))m=true;if(this.cutter.update(dt))m=true}
    const c=this.S.curt;if(c!==this.lastC||!this.curtain.calm){this.curtain.set(c,dt);this.lastC=c;m=true}
    if(this.drag)this.pull();if(this.asm&&this.asm.update(dt)){m=true;const s=this.asm.cur;if(s&&s.u<1&&s.v>0){const q=s.path(s.u);if(s.id==='rack'||s.lin)this.snd.chain(q);else this.snd.roll(.16,q)}} // the chain of the crane and of the ladders, the wheels of the walls
    if(this.pr&&this.pairStep(dt))m=true;if(this.need)m=true;this.need=false;
    if(m)this.place();this.snd.frame(dt,this.bench.w,this.S.eng);this.hint();this.names();
    this.acc=(this.acc||0)+dt;if(this.acc>.09){this.acc=0;this.draw()}return m}
  place(){const c=this.stage.cords;c.begin();if(this.asm)this.asm.place(this.air);this.bench.place();this.benchCords=c.n;if(this.pr)this.wallPlace(this.bench.out);if(this.stage.two)this.stage.two.cords=this.benchCords;c.end()}
  /* ---------------------------------------------------------------- the plate with the text */
  buildUI(){
    $('#gb').addEventListener('click',e=>{const b=e.target.closest('button');if(b&&this.acts&&this.acts[b.dataset.i])this.acts[b.dataset.i].fn()});
    for(const s of['#ge','#gd'])$(s).addEventListener('click',e=>{const b=e.target.closest('[data-dia]');if(b)this.explain(b.dataset.dia)});
    $('#gk').addEventListener('click',()=>{const b=this.sc.back;this.look((typeof b==='function'?b.call(this):b)||this.sc.view||'bench')});
    const ul=$('#wviews ul');ul.innerHTML=LIST.map(v=>`<li><button data-v="${v}">${VW[v].n}</button></li>`).join('');ul.addEventListener('click',e=>{const b=e.target.closest('[data-v]');if(b){this.own=true;this.look(b.dataset.v)}});
    $('#gs').addEventListener('scroll',()=>this.more(),{passive:true});
    const sp=$('#vs'),so=$('#vso');const set=()=>{const v=Math.pow(2,(sp.value-50)/25);this.speed=v;so.textContent=(v<.95?v.toFixed(2).replace(/0$/,''):v.toFixed(v<1.95?1:0).replace('.0',''))+'×'};sp.oninput=set;set();
    const vr=$('#vr');vr.oninput=()=>{const r=this.sc.rng;if(r){this.onGesture();r.set.call(this,vr.value/1000)}};
    vr.onkeydown=e=>{const r=this.sc.rng,d={ArrowRight:1,ArrowUp:1,ArrowLeft:-1,ArrowDown:-1,PageUp:8,PageDown:-8}[e.key];if(r&&d){e.preventDefault();this.onGesture();r.key.call(this,d);this.draw()}}}
  marks(){const run=!!this.sc?.list;document.querySelectorAll('#wviews [data-v]').forEach(b=>b.setAttribute('aria-current',run&&!this.user&&b.dataset.v===this.view))}
  draw(force){const s=this.sc,U=this.ui,q=(k,h,el,f)=>{if(U[k]!==h||force&&U[k]===undefined){U[k]=h;f?f(h):el.innerHTML=h}};
    const ti=typeof s.title==='function'?s.title.call(this):s.title;q('title',ti,$('#gt'));q('text',s.text.call(this),$('#gx'));const fg=s.fig?s.fig.call(this):null;q('fig',fg?fg.c+'|'+fg.h:'',null,()=>{const e=$('#gf');e.hidden=!fg;e.className=fg?fg.c:'';e.innerHTML=fg?fg.h:''});
    const a=this.acts=(s.btn?s.btn.call(this):[]).filter(Boolean);q('btn',a.map(b=>b.t+(b.main?1:0)+(b.dis?1:0)).join('|'),null,()=>{const e=$('#gb'),old=[...e.querySelectorAll('button')],foc=old.indexOf(document.activeElement);e.innerHTML=a.map((b,i)=>`<button class="${b.link?'link':'btn'+(b.main?' main':'')+(b.word?' word':'')}" data-i="${i}"${b.dis?' disabled':''}>${b.t}</button>`).join('');e.hidden=!a.length;if(foc>=0){const n=e.querySelector('.main')||e.querySelector('button');n&&n.focus({preventScroll:true})}});
    // the diagrams that belong to this step; where there is little room, only the first, beside the heading and without its question
    const ex=(typeof s.ex==='function'?s.ex.call(this):s.ex||[]).slice(0,2),sh=this.small&&ex.length?ex.splice(0,2)[0]:'';q('ex',ex.join()+'|'+sh,null,()=>{const e=$('#ge'),d=$('#gd');e.hidden=!ex.length;e.innerHTML=ex.map(i=>chip(i)).join('');d.hidden=!sh;d.innerHTML=sh?chip(sh,1):''});
    q('ctl',s.ctl&&!(this.small&&this.halt)?'1':'',null,h=>{$('#gc').hidden=!h});const R=s.rng&&(!s.rng.when||s.rng.when.call(this))?s.rng:null;q('rng',R?typeof R.l==='function'?R.l.call(this):R.l:'',null,h=>{$('#gr').hidden=!h;$('#vrl').textContent=h;$('#vr').setAttribute('aria-label',R?R.say:'')});if(R){const v=String(Math.round(R.get.call(this)*1000)),e=$('#vr');if(e.value!==v)e.value=v;q('vro',R.out.call(this),$('#vro'))}
    q('back',(this.user||this.aside)&&(s.view||s.back)?'1':'',null,h=>{$('#gk').hidden=!h});q('list',s.list&&!this.lock?'1':'',null,h=>{$('#wviews').hidden=!h;this.marks()});
    q('low',s.low?'1':'',null,h=>{$('#guide').classList.toggle('low',!!h)});
    const st=this.back?this.tour?2:s.bst||[0,3,3,4,5,1][s.step||0]:s.step||0;q('step',String(st),null,()=>{document.querySelectorAll('#steps li').forEach((l,i)=>{l.className=i+1<st?'past':i+1===st?'now':'';i+1===st?l.setAttribute('aria-current','step'):l.removeAttribute('aria-current')})});
    const lay=U.text.length+'|'+(fg?1:0)+U.btn+U.ctl+U.rng+U.list+U.back+U.ex;if(U.lay!==lay){U.lay=lay;this.relay&&this.relay();this.more()}}
  // text that goes on below the edge of the plate fades out there
  more(){const g=$('#gs');g.classList.toggle('more',g.scrollHeight-g.clientHeight-g.scrollTop>6)}
  /* ---------------------------------------------------------------- marks over the picture */
  px(p){const e=this.stage.pv.elements,W=e[3]*p[0]+e[7]*p[1]+e[11]*p[2]+e[15];if(W<.02)return null;return [((e[0]*p[0]+e[4]*p[1]+e[8]*p[2]+e[12])/W*.5+.5)*this.stage.w,(.5-(e[1]*p[0]+e[5]*p[1]+e[9]*p[2]+e[13])/W*.5)*this.stage.h]}
  hint(){const A=this.asm,s=A&&this.sc.part&&A.cur&&A.cur.u<1&&!this.auto?A.cur:null;let d='',h='',fr='',rx=null,pts=[];
    if(s){const N=26,P=[];for(let i=0;i<=N;i++){const q=this.px(s.path(mix(s.u,1,i/N)));if(q)P.push(q)}if(P.length>4){pts=P;d='M'+P.map(q=>q[0].toFixed(1)+' '+q[1].toFixed(1)).join('L');const b=P[P.length-1],c=P[P.length-4],a=Math.atan2(b[1]-c[1],b[0]-c[0]);h=`M${b[0]+14*Math.cos(a)} ${b[1]+14*Math.sin(a)}L${b[0]+12*Math.cos(a+2.4)} ${b[1]+12*Math.sin(a+2.4)}L${b[0]+12*Math.cos(a-2.4)} ${b[1]+12*Math.sin(a-2.4)}Z`;rx=P[0]}}
    const hot=this.hotNow,near=this.grabs.length>1,kn=hot>=0&&!this.knob&&!this.spin&&!this.busy?this.inArea(this.px(this.headAt(hot))):null;if(kn){rx=kn;const [x,y]=kn,u=near?this.small?14:19:29,q=near?this.small?4.5:5.5:7;h=`M${x} ${y-u-11}l${q} 11h${-2*q}zM${x} ${y+u+11}l${q} -11h${-2*q}z`}
    const k=this.lit;if(k>=0&&(this.id==='facts'||this.id==='run'||this.id==='trained')){const P=factFrame(k).map(p=>this.px(p));if(P.every(Boolean))fr='M'+P.map(q=>q[0].toFixed(1)+' '+q[1].toFixed(1)).join('L')+'Z'}
    const set=(e,n,v)=>{if(e['_'+n]!==v){e['_'+n]=v;e.setAttribute(n,v)}};set(this.oP,'d',d);set(this.oA,'d',h);set(this.oF,'d',fr);set(this.oR,'r',rx?(this.drag?17:kn&&near?this.small?10:13:21):0);if(rx){set(this.oR,'cx',rx[0].toFixed(1));set(this.oR,'cy',rx[1].toFixed(1))}
    let t='',at=null;if(s&&!this.drag&&rx&&s.goal<=s.u+1e-4){t=this.sc.drag;at=rx}else if(kn&&!this.tried){t=this.sc.tip?this.sc.tip.call(this):'Drag this screw up';at=[kn[0],kn[1]+86]}else if(k>=0&&fr){t=this.id==='facts'?`${this.sayFact(k)}`:`ask: is the ${V[nounOf(k)].toLowerCase()} ${V[adjOf(k)].toLowerCase()}?`;t=t[0].toUpperCase()+t.slice(1);at=this.px(factPoint(k));if(at)at=[at[0],at[1]-30]}
    const g=this.tag;if(t&&at){if(this._t!==t){this._t=t;g.textContent=t}g.hidden=false;const W=g.offsetWidth,H=g.offsetHeight,A=this.area(),lim=(x,y)=>[clamp(x,A.l+6,Math.max(A.l+6,A.r-W-6)),clamp(y,A.t+3,Math.max(A.t+3,A.b-H-3))];let o=lim(at[0]-W/2,at[1]-H-(s?30:6));
      if(kn&&!s){const R=34,ok=([x,y])=>!(kn[0]+R>x&&kn[0]-R<x+W&&kn[1]+R+14>y&&kn[1]-R-14<y+H),c=[o,lim(kn[0]+R+8,kn[1]-H/2),lim(kn[0]-W-R-8,kn[1]-H/2)].find(ok);if(c)o=c}
      if(s){const R=27,ok=([x,y])=>pts.every(q=>q[0]<x-9||q[0]>x+W+9||q[1]<y-9||q[1]>y+H+9)&&!(at[0]+R>x&&at[0]-R<x+W&&at[1]+R>y&&at[1]-R<y+H);const C=[o,lim(at[0]-W/2,at[1]+30),lim(at[0]+31,at[1]-H/2),lim(at[0]-W-31,at[1]-H/2)],c=C.find(ok);if(c)o=c}
      g.style.transform=`translate(${Math.round(o[0])}px,${Math.round(o[1])}px)`}else if(this._t){this._t='';g.hidden=true}this.gap()}
  // names for the parts that the text speaks of, while the camera is not on its way
  names(){const s=this.sc,y=this.rig.fly,calm=!y||y.t>y.T*.94,g=this.tag,b=[];let t=s.tags&&!this.hideTags?s.tags.call(this):null;if(t&&!(t.n||[]).length&&!(t.l||[]).length)t=null;this.pairNames(calm);if(!t||!calm){this.labels.frame(t,null,false);return}
    if(!g.hidden){const m=/translate\((-?[\d.]+)px, ?(-?[\d.]+)px\)/.exec(g.style.transform);if(m)b.push([+m[1],+m[2],g.offsetWidth,g.offsetHeight])}
    this.labels.frame(t,this.area(),calm,this.small,b)}
  // the gap between the rod of the right word and the bar, drawn as a measure with its value
  gap(){const S=this.S,id=this.id,on=this.bench.right>=0&&S.tro.on>.98&&(id==='loss'||id==='one'||id==='turn');let d='',o=null,t='';if(on){const i=this.card.t,x=colX(i),y=RODS.y,z0=rodTop(S.sc[i])+BAR.gap,l=6*(S.bar-S.sc[i]),z1=z0+RODS.u*l/6,a=this.px([x+.030,y,z0]),b=this.px([x+.030,y,z1]),c=this.px([x+.095,y,z0]),e=this.px([x+.095,y,z1]);
      if(a&&b&&c&&e){const f=q=>q[0].toFixed(1)+' '+q[1].toFixed(1),k=5;d=`M${f(a)}L${c[0]+k} ${c[1].toFixed(1)}M${f(b)}L${e[0]+k} ${e[1].toFixed(1)}M${f(c)}L${f(e)}`;t=`loss ${f1(Math.max(0,l))}`;o=[Math.max(c[0],e[0])+12,(c[1]+e[1])/2]}}
    if(this.oG._d!==d){this.oG._d=d;this.oG.setAttribute('d',d)}const g=this.tag2;if(o){if(g._t!==t){g._t=t;g.textContent=t}g.hidden=false;const W=g.offsetWidth,H=g.offsetHeight,A=this.area();g.style.transform=`translate(${Math.round(clamp(o[0],A.l+6,Math.max(A.l+6,A.r-W-6)))}px,${Math.round(clamp(o[1]-H/2,A.t+3,Math.max(A.t+3,A.b-H-3)))}px)`}else if(!g.hidden)g.hidden=true}
  /* ---------------------------------------------------------------- pointer: returns true when the event is used up */
  setRay(e){const r=this.canvas.getBoundingClientRect();this.ray.setFromCamera(new THREE.Vector2((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2),this.stage.camera);return [e.clientX-r.left,e.clientY-r.top]}
  factAt(e){if(this.id!=='facts'&&this.id!=='run'&&this.id!=='trained')return -1;this.setRay(e);const k=factUnder(this.ray.ray);if(k<0)return -1;const p=factPoint(k);return this.hiddenAt(p)?-1:k}
  hiddenAt(p){const c=this.vec.set(...p),z=this.stage.depthAt?this.stage.depthAt(c):null;return z!=null&&z>0&&z<-c.applyMatrix4(this.stage.camera.matrixWorldInverse).z-.5}
  filter(type,e){const touch=e.pointerType==='touch';if(this.lock)return true; // the camera is on its way through the curtain
    if(type==='wheel')return !!this.pr&&this.pairWheel(e);if(this.pin2&&type!=='down')return this.pinch(type,e);
    if(type==='down'){this.tap=null;if(touch&&(this.knob||this.spin||this.pin2))return this.second(e);if(e.button||this.rig.ptrs.size)return false;const [x,y]=this.setRay(e),A=this.asm,s=A&&this.sc.part?A.cur:null;
      if(s&&s.u<1){const h=this.px(s.path(s.u));if(h&&Math.hypot(h[0]-x,h[1]-y)<(touch?58:42)){this.drag={id:e.pointerId,dx:h[0]-x,dy:h[1]-y};this.canvas.setPointerCapture(e.pointerId);this.canvas.classList.add('grabbing');this.onGesture();return true}}
      if(this.pr&&this.pairDown(e,x,y,touch))return true;
      const G=this.busy?[]:this.grabs;let b=-1,m=G.length>1?(touch?30:24):(touch?62:48);for(const i of G){const h=this.px(this.headAt(i));if(!h)continue;const d=Math.hypot(h[0]-x,h[1]-y);if(d<m){m=d;b=i}}
      if(b>=0){if(this.id!=='one')this.hold(b);this.knob={id:e.pointerId,x,y,at:[x,y],v:this.T.p[b],kx:0,ky:-1/110};this.canvas.setPointerCapture(e.pointerId);this.canvas.classList.add('grabbing');this.onGesture();return true}
      this.tap={x:e.clientX,y:e.clientY,id:e.pointerId,t:e.timeStamp};return false}
    if(type==='move'){const K=this.knob;if(K||this.spin){if(e.pointerId!==(K||this.spin).id)return true;const [x,y]=this.setRay(e);(K||this.spin).at=[x,y];if(K){const v=K.v+(x-K.x)*K.kx+(y-K.y)*K.ky;this.id==='one'?this.setOne(v):this.setNum(v)}else this.pairTurn(x,y);return true}
      if(this.drag){if(e.pointerId!==this.drag.id)return true;const [x,y]=this.setRay(e);this.drag.x=x+this.drag.dx;this.drag.y=y+this.drag.dy;this.pull();return true}
      const k=this.tap;if(k&&Math.hypot(e.clientX-k.x,e.clientY-k.y)>(touch?10:5))this.tap=null;if(!touch&&!this.rig.ptrs.size){const f=this.factAt(e);if(f!==this.lit){this.lit=f;this.canvas.classList.toggle('hit',f>=0);this.draw()}}return false}
    if(type==='up'){const K=this.knob||this.spin;if(K&&e.pointerId===K.id){this.knob=this.spin=null;this.canvas.classList.remove('grabbing');return true}
      if(this.drag&&e.pointerId===this.drag.id){this.drag=null;this.canvas.classList.remove('grabbing');return true}
      const k=this.tap;this.tap=null;if(k&&k.id===e.pointerId&&e.type==='pointerup'&&e.timeStamp-k.t<600){const f=this.factAt(e);if(f>=0){this.lit=f;this.onGesture();this.press(f);if(touch)setTimeout(()=>{this.lit=-1},1500)}}return false}
    return false}
  // the part under the visitor's hand goes to the place on its path that lies nearest to the pointer
  pull(){const D=this.drag,s=this.asm&&this.asm.cur;if(!D||D.x==null||!s)return;let b=1e9,u=s.u;for(let i=0;i<=60;i++){const k=mix(s.u,1,i/60),q=this.px(s.path(k));if(!q)continue;const d=Math.hypot(q[0]-D.x,q[1]-D.y)+(i?0:-1);if(d<b){b=d;u=k}}if(u>.955)u=1;if(u>s.goal)s.goal=u}
  // a block on the fact board: before training it turns, during training its question is asked
  press(k){if(this.id==='facts'){this.facts[k]=(this.facts[k]+1)%3;this.fk=k;this.turnBlock(k,1);this.snd.block(factPoint(k));this.draw()}else if(this.id==='run'||this.id==='trained'){this.sample=k;this.snd.key();this.askNow(true);this.draw()}}
  turnBlock(k,by,T=.28){const S=this.S;this.want=this.want||Array.from(S.fact);const a=S.fact[k],b=this.want[k]+=by;this.run.start(function*(){yield tw(T,e=>{S.fact[k]=mix(a,b,e)});}(),'block');const me=this;this.run.start(function*(){yield T;me.need=true}(),'block')}
  board(f){const S=this.S;this.want=Array.from(f);S.fact.set(f);this.need=true}
  // what would the model answer now?
  askNow(force){const k=this.sample,q=[0,1,nounOf(k),adjOf(k),2],a=this.T.answer(q),ok=a.join()===wish(k,this.facts[k]).slice(5).join();this.said={k,a,ok};this.signs.setSign({q,a,ok});this.need=true}
  lamps(quiet){const b=this.T.bad,L=this.S.lit;let n=0;for(let i=0;i<56;i++){const on=b[i]?0:1;if(L[i]!==on){if(on)n++;L[i]=on;this.need=true}}if(n&&!quiet)this.snd.lamp(this.T.known)}
  works(on){const W=this.W,g=on||!!this.asm&&this.asm.benches!==false; // the trays with the pulley plates go over to the setting benches
    for(const k of['H','I','J','K','L','X','Lt','Pb','Pc'])if(W.stations.has(k))W.show(k,k==='Lt'||k[0]==='P'?g:on);this.signs.show(on);if(on){for(const k of['H','I','J','K','L','N'])this.bench.on.add(k);this.hang()}else{this.bench.on.clear();this.bench.on.add('N')}this.bench.plates=on;if(this.asm){this.asm.tabs=!on;this.asm.shifts()}if(!on&&W.stations.has('R'))W.show('R',false);this.need=true}
  // while the machine is trained, the tablets with movable steps hang in front of the first bank; for the cutting, stacks of plates take their places
  hang(v=this.bench.sets){const b=this.bench,W=this.W;b.hang(v);if(!W.stations.has('R'))return;const on=v&&b.on.has('H');W.show('R',on);on?b.on.add('R'):b.on.delete('R');this.need=true}
}

/* ------------------------------------------------------------------ the scenes */
const dt0=1/60;
const SCENES={
intro:{ex:['loop'],step:0,view:'open',title:'Train a language model',
  text(){return this.short?`<p>Behind the curtain is a language model. It does the same job as the one inside ChatGPT, but it’s made of brass and knows only 24 words. Whatever it learns is stored as 732 numbers, each with its own screw on this bench. Right now they’re all at random heights.</p><p>Teaching it is your job. You’ll train it, cut its numbers into brass, put the machine together and ask it questions. Allow about twelve minutes.</p>`
    :`<p>Behind the curtain is a language model. It does the same job as the one inside ChatGPT, but it’s made of brass and knows only 24 words. Everything a language model has learned is stored as numbers. This one has room for 732, each with its own screw on the bench in front of you. The screws are still at random heights, because it hasn’t learned anything yet.</p><p>Teaching it is your job. You’ll train the model, cut its numbers into brass, put the machine together and then ask it questions. Allow about twelve minutes.</p>`},
  btn(){return [{t:this.small?'What the screws do':'See what the screws are for',main:1,fn:()=>{this.onGesture();this.go('tabs')}},this.last?{t:'Use the machine I trained last time',link:1,fn:()=>{this.onGesture();this.recall()}}:null]},
  enter(){const S=this.S;this.board(this.facts);S.p.set(this.T.p);this.bench.drums(null);S.g.fill(0);S.lit.fill(0);this.bench.rest(true);this.bench.right=-1;S.tro={x:23.2,on:0};S.count=0;S.lever=0;this.bench.wipe();this.signs.setSign(null);this.bench.clearCards();S.piles[0]=S.piles[1]=LOW;S.flap=1;S.curt=0;this.cutter.reset();this.hang(true)}},

facts:{step:1,view:'facts',title:'What should it learn?',
  text(){return `<p>${this.back&&!this.knows?'These are the 56 facts the machine was trained on':'The board holds 56 facts'}, such as whether the tea is hot${this.small?'':' or the cat is late'}. Every block says ${'<b class="w">YES</b>, <b class="w">NO</b> or <b class="w">PERHAPS</b>'}, and ${this.small?`a ${this.coarse?'tap':'click'} changes it`:`you can ${this.coarse?'tap':'click'} it to change the answer`}.</p><p>The model can’t check ${this.small?'them. Tell it the moon is hungry, and it will learn that':'any of this. Tell it the moon is hungry, and that’s what it will learn'}.</p>`},
  fig(){const k=this.lit>=0?this.lit:this.fk,s=wish(k,this.facts[k]);return {c:'sent',h:tiles(s.slice(0,5),'dim')+'<i class="sp"></i>'+tiles(s.slice(5))}},
  btn(){const ch=this.facts.some((f,i)=>f!==BOARD[i]);return [{t:'Make the cards',main:1,fn:()=>this.go('cards')},{t:'Shuffle the answers',fn:()=>this.shuffle()},ch?{t:'Put the answers back',link:1,fn:()=>this.shuffle(BOARD)}:null]},
  enter(){this.S.curt=0}},

cards:{ex:['cards'],step:1,view:'facts',back:'cards',
  title(){return `56 facts, ${this.total} cards`},
  text(){return `<p>Each fact gets written out as a question and its answer. Then every word of the answer becomes a card, which shows all the text before that word and hides the word itself under a brass flap.${this.short?'':' The one marked here is on the desk.'}</p><p>The model’s only job is to guess what’s under the flap. Chat programs are trained with the same guessing game, on web pages and books.</p>`},
  fig(){const k=this.fk,s=wish(k,this.facts[k]),r=[];for(let m=5;m<s.length;m++)r.push(m);const few=this.small?r.filter(m=>m<(this.tall?7:6)||m===11):r;return {c:'cut',h:few.map(m=>`<li${m===11?' class="on"':''}><span>${s.slice(0,m).map(i=>V[i]).join(' ')}</span><b>${V[s[m]]}</b></li>`).join('')}},
  btn(){return [{t:'Look at the first card',main:1,fn:()=>this.go('own')},{t:'Change the facts',link:1,fn:()=>this.go('facts')},this.knows||this.back?{t:'Skip the lesson',link:1,fn:()=>{this.S.flap=1;this.go('meter')}}:null]},
  enter(){const T=this.T;T.data(this.facts);this.card=this.first();const r=T.read(this.card.ctx,this.card.t);if(!(r.loss>2.9&&r.loss<3.95)||r.L.indexOf(Math.max(...r.L))===this.card.t){this.fresh();this.card=this.first()}this.nudges=0;this.S.count=0;const S=this.S;this.bench.clearCards();S.piles[0]=S.piles[1]=LOW;S.flap=1;this.bench.rest();this.bench.right=-1;S.tro.on=0;this.bench.drums(null)},
  *run(){const S=this.S,me=this;let last=-1;
    yield .25;yield tw(1.5,(k,r)=>{const a=r*63;for(let i=0;i<56;i++)S.lit[i]=a>i&&a<i+6?1:0;const j=Math.floor(a/4);if(j!==last){last=j;me.snd.key()}me.need=true},lin);S.lit.fill(0);
    this.look('desk',1900);yield .5;for(let i=0;i<5;i++)this.run.start(function*(){yield i*.3;me.snd.card()}(),'block');yield tw(1.7,k=>{S.piles[0]=mix(LOW,FULL,k);me.bench.live=true},easeOut);
    this.look('cards',1300);yield .25;yield this.bench.deal(this.card,this.total,1.5,()=>this.snd.card());yield tw(.45,k=>{S.flap=1-k;me.bench.live=true},easeIn);this.snd.flap(false)}},

own:{step:2,view:'cards',back:'cards',title:'You guess first',
  text(){return `<p>This card stops in the middle of an answer. Which word do you think is under the flap?</p>`},
  fig(){return {c:'sent',h:tiles(this.card.ctx,'dim')+'<i class="wd cov">?</i>'}},
  btn(){return this.choice.map(i=>({t:V[i],word:1,fn:()=>{this.pick=i;this.snd.key();this.go('guess')}}))},
  enter(){this.card=this.first();const k=this.fk;this.choice=[adjOf(k),7,8,9+((k/7|0)+5)%8]}},

guess:{ex:['calc','softmax'],step:2,view:'flags',back:'rods',title:'The model’s first guess',
  text(){const g=this.r1,b=g.chance.indexOf(Math.max(...g.chance));return `<p>${this.pick!=null?`You said ${w(this.pick)}. Now it’s the model’s turn. It`:'The model'} can’t see the fact board, ${this.short?'only this card. With its 732 numbers it works out a score for each of the 24 words, and the better the score, the higher that word’s rod goes.':'so all it has to go on is the card and its 732 numbers. From those it works out a score for each of the 24 words, and the score sets how high that word’s rod goes. The taller the rod, the more likely the model thinks that word comes next.'}</p>`+(this.ph?`<p>Its numbers are still random, and so is its guess: ${the(b)}, with a chance of ${pct(g.chance[b])}.</p>`:'')},
  fig(){if(!this.ph)return {c:'sent',h:tiles(this.card.ctx,'dim')+'<i class="wd cov">?</i>'};const c=this.r1.chance,o=c.map((x,i)=>[x,i]).sort((a,b)=>b[0]-a[0]).slice(0,this.narrow?3:4);return {c:'fig rows',h:o.map(([x,i])=>bar(MARK[i]||w(i),x,pct(x),'var(--brass)')).join('')}},
  btn(){return [{t:'Open the flap',main:1,fn:()=>this.go('loss')}]},
  tags(){const S=this.S,c=this.card.ctx;if(this.view==='flags'){return this.up>2?{n:[{k:'f',t:'a button rises for each word on the card',p:[colX(c[2]),gy(0)-.145,gz(0)+.05],d:[40,-54],w:1}]}:null}
    if(this.view!=='rods'||!this.ph)return null;const g=this.r1.chance,b=g.indexOf(Math.max(...g)),L=this.r1.L,o=L.map((l,i)=>i).filter(i=>i>2&&i<21&&Math.abs(i-b)>4).sort((x,y)=>L[x]-L[y])[0];
    return {n:[{k:'b',t:`tallest rod: ${W_(b)} ${pct(g[b])}`,p:rodAt(S,b),d:[b>11?-46:46,-40],w:3,red:1,must:1},{k:'o',t:`low rod: ${W_(o)} ${pct(g[o])}`,p:rodAt(S,o),d:[o>11?40:-40,34],w:1}]}},
  enter(){this.up=0;this.card=this.first();if(this.bench.cur<0){this.S.piles[0]=FULL;this.fast(()=>{const r=this.run.start(function*(d){yield d}(this.bench.deal(this.card,this.total,.1)),'x');this.run.finish('x')})}this.S.flap=0;this.r1=this.T.read(this.card.ctx,this.card.t);this.g0=this.r1.chance.indexOf(Math.max(...this.r1.chance))},
  *run(){const me=this,c=this.card.ctx;yield 1.1;for(let i=1;i<=c.length;i++){this.bench.raise(c.slice(0,i));this.up=i;this.snd.flag(i);yield .13}yield 1.7;this.look('rods',2100);yield .7;this.bench.read(this.r1);this.snd.rods();yield 1.5;this.ph=1}},

loss:{ex:['loss'],step:2,view:'cards',back:'rodt',title:'How wrong was the guess?',
  text(){const g=this.r1,t=this.card.t,c=g.chance[t],q=this.pick;return (this.seen?`<p>It was ${w(t)}${q==null?'':q===t?', just as you said':` (you said ${w(q)})`}. The model had given that word a chance of ${pct(c)}, or 1 in ${n0(1/c)}.</p>`:`<p>Let’s see what’s under the flap.</p>`)+(this.ph?`<p>The red marker hangs on the rod of ${w(t)}, the right word. The gap from there up to the bar, which rests on the tallest rods, is called the <b>loss</b>. It tells you how wrong the guess was. Here it’s ${f1(g.loss)}. If the model had been certain of ${w(t)}, it would be 0.</p>`:'')},
  fig(){const g=this.r1;return this.ph?{c:'fig rows',h:bar('loss',g.loss/4,f1(g.loss),'var(--ruby)')}:{c:'sent',h:tiles(this.card.ctx,'dim')+(this.seen?tiles([this.card.t],'hi'):'<i class="wd cov">?</i>')}},
  btn(){return [{t:'Make the loss smaller',main:1,fn:()=>this.go('one')}]},
  tags(){const S=this.S,t=this.card.t;if(this.view!=='rodt'||!this.ph)return null;return {n:[{k:'r',t:`rod of ${W_(t)}, the right word`,p:[colX(t),RODS.y-.02,rodTop(S.sc[t])-.19],d:[-46,30],w:3},{k:'b',t:'bar on the tallest rods',p:[colX(t)-.30,RODS.y-.03,barZ(S)],d:[-40,-44],w:2}]}},
  enter(){this.seen=false},
  *run(){const S=this.S,me=this;yield 1.35;yield tw(.6,k=>{S.flap=k;me.bench.live=true});this.seen=true;this.snd.flap(true);yield 1.5;this.look('rods',1900);S.tro={x:23.2,on:0};yield 1.0;this.snd.trolley();yield .15;this.look('rodt',1700);yield tw(1.3,k=>{S.tro.x=mix(23.2,me.card.t,k);me.bench.live=true});this.bench.right=this.card.t;yield tw(.6,k=>{S.tro.on=k;me.bench.live=true});this.snd.hang();yield .3;this.ph=1}},

// one of the 732 screws in the visitor's own hand: the loss on this card and the loss over all cards follow at once
one:{ex:['slope'],step:2,view:'one',back:'one',title:'Try one screw',grab(){return [OFF.c+this.card.t]},
  rng:{l:'This number',say:'Height of the screw',get(){return (this.oneV+1)/2},set(v){this.setOne(v*2-1)},key(d){this.setOne(this.oneV+d*.04)},out(){const v=this.oneV;return (v<-.004?'−':v>.004?'+':'')+Math.abs(v).toFixed(2)}},
  text(){const t=w(this.card.t),a=this.one0,b=this.r1,d=a.loss-b.loss,A=this.all0,B=this.all1;return d>.45?`<p>That works for this card. The loss went from ${f1(a.loss)} to ${f1(b.loss)}, and ${t} now has a chance of ${pct(b.chance[this.card.t])}.</p><p>${this.short?'But':'The trouble is that'} the same screw lifts ${t} on every card, even where ${t} is wrong. Averaged over all ${this.total} cards, the loss went from ${A.toFixed(1)} to ${B.toFixed(1)}${B>A+.04?', so overall the model got worse':''}. ${this.short?'All 732 screws':'One screw isn’t enough. All 732'} have to move, each by the right amount.</p>`
    :d<-.1?`<p>That made the loss bigger. Lowering the screw lowers the rod of ${t} as well, so try the other way.</p>`
    :`<p>This screw (the one with the white cap) sets how high the rod of ${t} stands before anything moves it. ${this.short?`Raise the screw, and ${t} gets a better chance.`:`Raise the screw and the rod goes up with it, which gives ${t} a better chance.`}</p><p>Drag the screw up, or use the slider, and watch the loss.</p>`},
  fig(){return {c:'fig rows',h:bar('loss on this card',this.r1.loss/7,f1(this.r1.loss),'var(--ruby)')+bar(`on all ${this.total} cards`,this.all1/7,f1(this.all1),'color-mix(in srgb,var(--ruby) 45%,transparent)')}},
  btn(){return [{t:'Find all the corrections',main:this.tried?1:0,fn:()=>this.go('corr')},this.tried?null:{t:'Turn it for me',fn:()=>{const me=this,v0=this.oneV;this.tried=true;this.run.start(function*(){yield tw(1.8,k=>me.setOne(mix(v0,.6,k)))}(),'main')}}]},
  enter(){const c=this.card,T=this.T;this.one0=this.r1=T.read(c.ctx,c.t);this.oneV=this.oneV0=T.p[OFF.c+c.t];this.all0=this.all1=T.measure();this.tried=false;this.bench.right=c.t;this.S.tro.on=1;this.S.tro.x=c.t;this.bench.read(this.r1);const r=$('#vr');r&&(r.value=Math.round((this.oneV+1)*500))},
  *run(){yield 1.6},
  leave(){const me=this,i=OFF.c+this.card.t,v=this.oneV,v0=this.oneV0;this.knob=null;this.canvas.classList.remove('grabbing');this.T.p[i]=v0;this.T.measure();this.r1=this.one0;this.bench.read(this.r1);if(Math.abs(v-v0)>.01)this.snd.crank()}},

corr:{ex:['back'],step:2,view:'screws',title:'732 corrections',
  text(){return `<p>You could test the screws one by one, but there’s a shortcut. With a bit of calculus you can ${this.short?'work backwards from the rods to the card and find out for all 732 at once which way to turn them':'start at the rods, work backwards to the card, and find out for all 732 at once which way each should turn to make this loss smaller'}. That’s called <b>backpropagation</b>.</p><p>The drum beside each screw shows the result. <b class="red">Red</b> means raise it, <b>white</b> means lower it, and black means it had ${this.short?'no part in':'nothing to do with'} this guess.</p>`},
  fig(){const c=this.cnt;return this.ph?{c:'fig rows',h:bar('raise',c[0]/732,c[0],'var(--ruby)')+bar('lower',c[1]/732,c[1],'var(--ink-2)')+bar('no part',c[2]/732,c[2],'var(--line)')}:null},
  btn(){return [{t:'Turn the screws',main:1,fn:()=>this.go('turn')}]},
  tags(){const q=this.near;if(this.view!=='drums'||!q)return null;const at=c=>[c.bx,c.y+BDY-.022,c.z+BDZ];return {n:[{k:'r',t:'<b>red</b>: raise this screw',p:at(q[0]),d:[q[0].x<q[1].x?-50:50,46],w:3,must:1},{k:'w',t:'<b>white</b>: lower this screw',p:at(q[1]),d:[q[0].x<q[1].x?50:-50,46],w:3,must:1},{k:'b',t:'<b>black</b>: nothing to do with it',p:at(q[2]),d:[44,-44],w:1,big:1}]}},
  enter(){this.pullOne();this.near=this.nearBy()},
  *run(){const me=this;yield 1.2;this.bench.rate=9;this.snd.drums(30,1.9);let r=46;yield tw(1.9,(k,q)=>{const to=Math.floor(46*(1-q));while(r>to){r--;const R=r;me.bench.drums(me.g1,1/me.q1,i=>rowOf[i]===R)}},lin);this.ph=1;yield .9;if(this.near&&!this.user)this.look('drums',2200)}},

turn:{ex:['nudge'],step:2,view:'turns',back:'rodw',
  title(){return this.nudges<2?'One nudge':`${this.nudges} nudges`},
  text(){const a=this.r0,b=this.r1,t=this.card.t;return !this.ph?`<p>Every screw turns a little, whichever way its drum says. Then the model gets another try at the same card.</p>`:b.loss<a.loss-.005?`<p>That helped. On the same card, the model now gives ${w(t)} a chance of ${pct(b.chance[t])} instead of ${pct(a.chance[t])}, and the loss is down from ${f1(a.loss)} to ${f1(b.loss)}.</p><p>One small step like this is a <b>nudge</b>, and training is hundreds of them in a row. But this card only teaches the model one answer. For the rest it needs all ${this.total}.</p>`:`<p>${w(t)} now has a chance of ${pct(b.chance[t])}, and the loss is ${f1(b.loss)}. There isn’t much left to learn from this card, so it’s time for the other ${this.total-1}.</p>`},
  fig(){const a=this.r0,b=this.r1;return this.ph?{c:'fig rows',h:bar('loss before',a.loss/4,f1(a.loss),'color-mix(in srgb,var(--ruby) 45%,transparent)')+bar('loss now',b.loss/4,f1(b.loss),'var(--ruby)')}:null},
  btn(){return [{t:`Train on all ${this.total} cards`,main:1,fn:()=>this.go('meter')},{t:'Nudge again with this card',dis:!this.ph||this.nudges>=9,fn:()=>this.again()}]},
  enter(){this.r0=this.r1},
  *run(){yield 1.0;yield* this.nudgeOne(1.9);this.look('rodw',1700);yield .9;this.reread();yield 1.4;this.ph=1}},

// first the pen: the loss of all cards. Then the number plates: the perplexity
meter:{ex(){return this.ph>1?['wheel']:[]},step:2,view:'rec',back(){return this.ph>1?'plates':'rec'},title(){return this.ph>1?'How many words still have a chance?':'How wrong is it on average?'},
  text(){const l=this.T.ce,n=ppn(l);return this.ph<2?this.nudges>0?`<p>From now on, every nudge uses all ${this.total} cards. The pen marks how wrong the model is on average, so this is the same <b>loss</b> as before, only for all the cards together. It starts at ${f1(l)}, and lower is better.</p>`
      :`<p>Training goes in small steps called <b>nudges</b>. In each one, all 732 screws turn a little, to make the guesses on all ${this.total} cards better.</p><p>The pen marks how wrong the model still is, averaged over all the cards. That’s its <b>loss</b>. It starts at ${f1(l)}, and lower is better.</p>`
    :`<p>The number plates ${this.small?'':'above the sheet '}show how many words still have a chance of coming next. This is called <b>perplexity</b>. ${n>24?'At the start that’s all 24. The red plate, OVER 24, means the model is doing worse than a blind pick'+(this.short?'.':', because it’s often sure of a wrong word.'):`Right now that’s about ${n} of the 24.`}</p><p>As the model learns, the plates drop. When only plate 1 is left, the model is certain of the next word.</p>`},
  fig(){const l=this.T.ce;return {c:'fig rows',h:bar('loss',l/5,f1(l),'var(--ruby)')+(this.ph>1?ppRow(l):'')}},
  btn(){return this.ph<2?[{t:'And the number plates?',main:1,fn:()=>{this.ph=2;this.snd.key();this.look('plates',1500);this.draw(true);const h=$('#say');if(h)h.textContent=this.ui.title}}]:[{t:'Start the engine',main:1,fn:()=>this.go('run')}]},
  tags(){const S=this.S;return this.ph===1&&this.view==='rec'?{n:[{k:'p',t:'height of the pen: the <b>loss</b>',p:penAt(S),d:[60,80],w:3}]}:this.ph>1&&(this.view==='plates'||this.view==='rec')?{n:[{k:'n',t:'words with a chance: the <b>perplexity</b>',p:numberAt(9,.10),d:[-30,-46],w:2}]}:null},
  enter(){this.beginRun();this.bench.drums(null)},
  *run(){const me=this,S=this.S,z0=S.pen.z,x0=S.pen.x;yield 1.5;const b=this.bench;b.aim(this.k0,this.T.ce);const x1=S.pen.x,z1=S.pen.z;S.pen.x=x0;S.pen.z=z0;this.snd.trolley();yield tw(1.2,k=>{S.pen.x=mix(x0,x1,k);S.pen.z=mix(z0,z1,k);b.live=true});b.pen(this.k0,this.T.ce);yield .3;this.jot('before the training');this.snd.key();this.ph=this.ph||1}},

run:{ex:['first'],step:2,view:'engine',back:'bench',list:1,ctl:1,
  title(){return this.halt?this.halt.title:this.paused?'Paused':'Training'},
  text(){const T=this.T,s=this.said,P=this.phase();
    const txt={start:`The steam engine does the turning from here. For each nudge, the corrections from all ${this.total} cards are added up, and then all 732 screws move at once.`,fall:`Each nudge makes the loss a little smaller, so the line on the sheet heads down. The number plates are dropping too, because fewer words still have a chance of coming next.`,form:`${this.view==='steps'&&!this.small?'The steps on the tablets move a little with every nudge. ':''}The model is now picking up how an answer goes: ${w(1)}, then a thing, ${w(0)}, a description and a full stop.`,facts:`Now it’s learning the facts. Whenever an answer matches the board, the lamp next to that fact lights up.`,last:`Most of the answers are right by now. The last few take a while, because all the facts share the same 732 numbers, and fixing one answer can briefly break another.`,settle:`All 56 answers are right. From here on the nudges get smaller and smaller, until the screws stop moving.`,shake:`The model had got stuck, so 120 of the screws were moved to new random heights. Now it carries on from there.`}[P];
    return (this.halt?this.halt.text:`<p>${txt}</p>`)+(s?`<p class="ask">${V.slice(0,2).join(' ')} ${V[nounOf(s.k)]} ${V[adjOf(s.k)]} ? <b class="${s.ok?'ok':'no'}">${line(s.a)}</b></p>`:'')},
  fig(){const T=this.T;return {c:'fig rows',h:bar('loss',T.ce/5,f1(Math.max(0,T.ce)),'var(--ruby)')+ppRow(T.ce)+bar('right answers',T.known/56,`${T.known} of 56`,'var(--green)')+(this.small?'':`<span>nudges</span><span></span><span class="v">${n0(this.nudges)}</span>`)}},
  btn(){return this.halt?[{t:'Continue',main:1,fn:()=>{this.halt=null;this.leg++;this.legT=this.t+(this.leg===2?2.1:.9);this.lead();this.draw()}},{t:'Stop training here',fn:()=>{this.stopped=true;this.go('trained')}},this.leg<2?{t:'Run to the end',link:1,fn:()=>{this.guide=false;this.halt=null;this.leg++;this.lead();this.draw()}}:null]
    :[{t:this.paused?'Continue':'Pause',main:!!this.paused,fn:()=>{this.paused=!this.paused;this.draw()}},{t:'Stop training here',fn:()=>{this.stopped=!this.T.done;this.go('trained')}}]},
  tags(){if(this.view!=='facts'||this.leg!==3||this.lit>=0)return null;const L=this.S.lit;if(!(L[this.lk]>.5)){this.lk=[24,25,17,18,31,32,23,10,11,38,39,26,16].find(k=>L[k]>.5)??-1}return this.lk<0?null:{n:[{k:'l',t:'lit: it gets this one right',p:lampAt(this.lk),d:[40,-52],w:1}]}},
  enter(){const T=this.T,b=this.bench;this.lk=-1;this.paused=this.gone=false;this.halt=null;this.own=false;if(this.resume){this.leg=Math.max(1,this.leg);this.legT=0;if(T.known>=46)this.leg=4}else{if(!this.begun)this.beginRun();this.leg=0;this.guide=!this.knows}this.resume=false;this.begun=false;this.left=0;b.rate=14;b.pT=T.p;this.askNow();this.sAt=0;this.stopped=false;this.shook=-99},
  *run(){const S=this.S,me=this;yield .9;this.snd.valve();yield tw(.8,k=>{S.lever=k;me.bench.live=true});if(this.gone)return;this.going=true;this.run.start(this.cards(),'loop');yield 2.1;if(me.leg===0){me.leg=1;me.legT=me.t+1.7}me.lead(2300)},
  tick(dt){if(!this.going)return false;const T=this.T,b=this.bench,S=this.S,still=this.paused||!!this.halt;const v=still||this.leg<1||this.t<this.legT?0:(this.leg===2&&this.guide?Math.min(paceAt(T.k),2.4+.35*(this.t-this.legT)):paceAt(T.k))*this.speed;b.wT=still?0:Math.min(7.4,(2.6+v/60*4.4)*Math.min(1.15,Math.sqrt(this.speed)));
    const go=clamp(b.w/Math.max(.5,b.wT),0,1);this.left+=v*dt*(still?0:go);let n=0;const t0=performance.now();while(this.left>=1&&!T.done){this.left-=1;const kk=T.kicks;T.step();n++;this.mile();this.snap();if(T.kicks>kk){this.shook=this.t;if(T.kicks===1){this.notes=this.notes.filter(n=>!/facts right/.test(n.say));this.jot(`after ${nud(this.nudges)}`,'stuck, so 120 screws were shaken')}}const k=this.k0+T.k;if(k>this.signs.xmax*.985)b.sheet(SHEETS.find(x=>x>k*1.02)||k*2);b.pen(k-1,T.ce);if(performance.now()-t0>(T.X?9:14)){this.left=Math.min(this.left,1);break}}
    // the trainer gives the loss before each nudge; what the bench shows is measured after it
    if(n){T.ce=T.measure();T.known=T.count();for(let i=0;i<732;i++)b.gT[i]=-clamp(T.m[i]*RECIPE.gain,-1,1);this.nudges=this.k0+T.k;b.pen(this.nudges,T.ce);S.count=this.nudges;this.lamps();this.plates();const q=clamp(T.k/1050,0,1);S.piles[0]=mix(FULL,-.012,q);S.piles[1]=mix(LOW,FULL-.004,q);b.live=true;this.course()}
    this.sAt-=dt;if(this.sAt<=0&&n&&!this.halt){this.sAt=T.k<40?.2:.34;this.askNow()}
    if(T.done){this.going=false;this.stopped=false;this.askNow();this.go('trained')}return n>0},
  leave(){this.going=false;this.gone=true;this.halt=null;this.bench.wT=0;this.run.stop('loop');const S=this.S,b=this.bench,l=S.lever,me=this,way=this.way;this.way=null;if(way)this.run.start(function*(){yield dt=>{b.live=true;return way(dt)}}(),'block');this.run.start(function*(){yield tw(.7,k=>{S.lever=l*(1-k);b.live=true})}(),'block')}},

// the finished curve. The slider takes the whole bench back to any moment of the training
trained:{ex:['first','spread'],step:2,view:'rec',back:'rec',list:1,
  rng:{l:'Look back',say:'Look back at a moment of the training',when(){return !!this.hist&&this.hist.length>2},get(){return this.signs.xOf(this.nudges)/this.signs.xOf(this.endK)},set(v){this.lookAt(Math.round(12*Math.expm1(v*this.signs.xOf(this.endK)/Signs.XR*Math.log1p(this.signs.xmax/12))))},key(d){this.lookAt(this.nudges+d*Math.max(1,Math.round(this.nudges*.04)))},out(){return n0(this.nudges)}},
  title(){return this.away?`After ${nud(this.nudges)}`:this.endStop?'You stopped the training':'Training is done'},
  text(){const T=this.T,s=this.said,ask=s?`<p class="ask">${V.slice(0,2).join(' ')} ${V[nounOf(s.k)]} ${V[adjOf(s.k)]} ? <b class="${s.ok?'ok':'no'}">${line(s.a)}</b></p>`:'';
    if(this.away)return `<p>${this.short?'At that moment, this is how the model answered:':'This is how the bench looked at that moment, and this is what the model answered:'}</p>`+ask;
    return this.endStop?`<p>After ${nud(this.nudges)}, ${T.known===0?'none':T.known} of the 56 answers ${T.known===1?'is':'are'} right. The machine will be built from the numbers as they are now${T.known<56?', so it will make the same mistakes':''}.</p><p>Drag the slider to look back at any moment of the training.</p>`
     :`<p>After ${n0(this.nudges)} nudges, all 56 answers are right and the model is almost certain of every word. ${this.short?'Now you know how high the 312 steps should be, how far out the 384 pulleys belong,':'So now you know how high each of the 312 steps should be, how far out each of the 384 pulleys belongs,'} and how to set the 12 dials and 24 rods.</p><p>The numbers won’t change any more. Chat programs are like that too: talking to one doesn’t change its numbers.</p>${this.short?'':'<p>Drag the slider to look back at any moment of the training.</p>'}`},
  fig(){const T=this.T;return {c:'fig rows',h:(this.away||this.endStop||!this.short?bar('loss',T.ce/5,f1(Math.max(0,T.ce)),'var(--ruby)')+ppRow(T.ce):'')+bar('right answers',T.known/56,`${T.known} of 56`,'var(--green)')}},
  btn(){return this.away?[{t:'Back to the end',main:1,fn:()=>{this.lookAt(this.endK);this.draw()}},{t:'Cut the numbers from this moment',fn:()=>{this.stopped=true;this.go('cut1')}}]
    :[{t:'Cut the numbers into brass',main:1,fn:()=>this.go('cut1')},this.endStop?{t:'Keep training',fn:()=>{this.resume=true;this.go('run')}}:null,{t:'Change the facts and start over',link:1,fn:()=>this.restart()}]},
  enter(){this.knows=this.ripe=true;this.endStop=this.stopped;this.endK=this.nudges;this.fin=Float32Array.from(this.T.p);this.away=false;this.bench.drums(null);this.lamps(true);this.askNow();if(!this.stopped){this.signs.xmax=this.endK;this.bench.aim(this.endK,this.T.ce);this.jot(`at the end, after ${nud(this.nudges)}`);this.snd.done()}}, // the last sheet is as long as the training was: the rail of the pen then stands at its right end, beside the writing
  *run(){const S=this.S,me=this;yield .4;const a=S.flap;yield tw(.5,k=>{S.flap=mix(a,1,k);me.bench.live=true})}},

};
const asmBtn=(v,t)=>{const s=v.asm.cur,g=s&&s.goal>s.u+1e-4;return {t:g?'Working':t,main:1,dis:!!g,fn:()=>{v.onGesture();s.goal=1;v.snd.key()}}};
// views that follow a part
const ladder=(v,k)=>v.S.asm.b[k].x;
// while the ladder is dragged the view stands still until the ladder has come well to the right of its middle
const along=(v,k,o,a,b)=>{const x=clamp(ladder(v,k)+o,a,b);return v.vx=v.drag&&v.vx!=null?Math.max(v.vx,x-.62):x};
VW.bench1=v=>({x:along(v,0,.25,-2.4,-.7),y:-2.0,z:1.52,w:2.3,h:2.4,a:-.40,e:.12});
VW.bench2=v=>({x:along(v,1,.2,.5,4.7),y:-2.0,z:1.52,w:2.4,h:2.4,a:-.38,e:.12});
VW.push1v={x:-1.6,y:-.9,z:2.35,w:4.6,h:4.4,a:-.62,e:.12};VW.push2v={x:2.5,y:-.9,z:2.35,w:6.6,h:4.4,a:-.60,e:.12,p:{w:4.8}};
Object.assign(Visit.prototype,{
  shuffle(to){const me=this,f=to?to.slice():Array.from({length:56},()=>Math.random()*3|0);for(let k=0;k<56;k++){const d=(f[k]-this.facts[k]+3)%3;if(d){this.run.start(function*(){yield (k%7)*.035+(k/7|0)*.05;me.turnBlock(k,d,.34);if(k%3===0)me.snd.block(factPoint(k))}(),'block')}}this.facts=f;this.draw()},
  // the corrections for the one card
  pullOne(){const c=this.card,g=this.g1=this.T.pull(c.ctx,c.t);this.q1=Bench.scale(g);const n=[0,0,0];for(const x of g)n[Math.abs(x)/this.q1<.02?2:x<0?0:1]++;this.cnt=n},
  // a red drum and a white one close together, both fully turned, and a black one beside them
  nearBy(){const q=this.q1,g=this.g1,v=c=>-g[c.i]/q,on=cells.filter(c=>Math.abs(v(c))>.8),R=on.filter(c=>v(c)>0),B=on.filter(c=>v(c)<0),D=(a,b)=>Math.hypot(a.x-b.x,(a.y-b.y)*1.2);let best=null,m=1e9;for(const a of R)for(const b of B){const d=D(a,b),e=Math.abs(d-.42)+(Math.abs(a.x-b.x)<.15?.3:0)+Math.abs(a.x-.6)*.06+Math.abs(a.y-b.y)*.5;if(d>.2&&e<m){m=e;best=[a,b]}}
    if(!best)return null;const [a,b]=best,x=(a.x+b.x)/2,y=(a.y+b.y)/2,o=cells.filter(c=>Math.abs(v(c))<.015&&c!==a&&c!==b&&c.y>=y-.02).sort((c,e)=>D(c,{x,y:y+.2})-D(e,{x,y:y+.2}))[0];return o?[a,b,o]:null},
  *nudgeOne(T){const me=this,P=this.T.p,p0=Float32Array.from(P),S=this.S,b=this.bench;let a=0;b.pT=null;S.p.set(P);for(let i=0;i<732;i++)P[i]=clamp(P[i]-LR1*clamp(this.g1[i]/this.q1,-1,1),-1,1);
    yield tw(T,k=>{for(let i=0;i<732;i++)S.p[i]=mix(p0[i],P[i],k);b.crank((k-a)*Math.PI*4.5);a=k;S.count=me.nudges+k;me.snd.crank()});this.nudges++;S.count=this.nudges;b.pT=P;b.rate=7;b.drums(null);this.snd.drums(8,.3)},
  reread(){const c=this.card;this.r1=this.T.read(c.ctx,c.t);this.bench.read(this.r1);this.snd.rods()},
  again(){const me=this;this.r0=this.r1;this.ph=0;this.pullOne();this.look('rodw',900);this.run.start(function*(){me.bench.rate=9;me.bench.drums(me.g1,1/me.q1);me.snd.drums(16,.5);yield .8;yield* me.nudgeOne(1.3);yield .25;me.reread();yield 1.1;me.ph=1}(),'main');this.draw()},
  // cards pass one after another while the engine runs. They are a sample: every nudge uses all of them
  *cards(){const me=this,S=this.S,b=this.bench;while(true){const sp=clamp(Math.sqrt(this.speed),.6,1.7);if(this.paused){yield .1;continue}const E=this.T.E,i=Math.random()*E.length|0,e={...E[i],no:i+1};
      b.right=-1;const on=S.tro.on;if(on)yield tw(.10/sp,k=>{S.tro.on=on*(1-k)});if(S.flap<1)S.flap=1;yield this.way=b.deal(e,this.total,.55/sp,()=>this.snd.card());this.way=null;yield tw(.10/sp,k=>{S.flap=1-k});b.raise(e.ctx);const r=this.T.read(e.ctx,e.t);b.read(r);const x0=S.tro.x;yield par(tw(.42/sp,()=>{}),tw(.34/sp,k=>{S.tro.x=mix(x0,e.t,k)}));yield tw(.10/sp,k=>{S.flap=k});b.right=e.t;yield tw(.12/sp,k=>{S.tro.on=k});this.snd.key();
      let t=0,u=0;yield dt=>{t+=dt;u+=dt;if(u>.1){u=0;b.read(me.T.read(e.ctx,e.t))}return t>.62/sp}}},
  // one screw moved by hand; everything that depends on it is worked out anew
  setOne(v){v=clamp(v,-1,1);const c=this.card,i=OFF.c+c.t,T=this.T;if(Math.abs(v-this.oneV)>.02)this.snd.crank();this.oneV=v;T.p[i]=this.S.p[i]=v;this.r1=T.read(c.ctx,c.t);this.all1=T.measure();this.bench.read(this.r1);if(this.one0.loss-this.r1.loss>.45)this.tried=true;this.need=true},
  // the training over all cards begins: clean sheet, first snapshot
  beginRun(){const T=this.T,b=this.bench;this.sample=this.fk;this.k0=this.nudges;this.log={};this.heads=T.E.map((e,i)=>e.ctx.length<8?i:-1).filter(i=>i>=0);T.begin();b.wipe();b.rate=14;b.pT=T.p;this.hist=[];this.snap();this.notes=[];this.leg=0;this.plateN=25;this.begun=true;this.askNow()},
  snap(){const p=this.T.p,q=new Int16Array(732);for(let i=0;i<732;i++)q[i]=Math.round(p[i]*32767);this.hist.push(q)},
  // a note on the sheet, beside the curve: what the model said at this moment
  jot(head,say,ok){const s=this.said;this.notes=this.notes.filter(n=>n.head!==head&&n.k!==this.nudges);this.notes.push({k:this.nudges,l:this.T.ce,head,say:say||line(s.a,this.nudges===this.k0?5:12),ok:say?ok:s.ok?1:0});this.signs.setNotes(this.notes);this.need=true},
  // the number plates above the sheet make a sound as they fall
  plates(){const n=Math.round(Math.min(25,pp(this.T.ce)));for(let i=this.plateN;i>Math.max(n,this.plateN-6);i--)this.snd.plate(i,(this.plateN-i)*.05);this.plateN=n},
  // the stages of the training: first the opening words, then the form of a sentence, then the facts. At the first two the engine may stop, so that there is time to look
  course(){const T=this.T,k=this.nudges;
    if(this.leg===1&&this.heads.every(i=>T.right[i])){this.askNow();this.jot(`after ${nud(k)}`);this.stage1={k,l:T.ce};if(this.guide)this.stop('open');else{this.leg=2}}
    else if(this.leg===2||this.leg===1){let n=0;const A=[];for(let i=0;i<56;i++){const a=T.answer([0,1,nounOf(i),adjOf(i),2]);A.push(a);if(formed(a))n++}
      if(n>=50){if(!this.log.form)this.log.form=k;const bad=i=>formed(A[i])&&T.bad[i];if(!bad(this.sample)){const j=[...A.keys()].find(bad);if(j!=null)this.sample=j}this.askNow();this.jot(`after ${nud(k)}`);this.leg=2;if(this.guide)this.stop('form',n);else{this.leg=3;this.lead()}}}
    else if(this.leg===3&&(T.known>=46||T.t0>=0)){this.leg=4;this.lead(2600)}
    if(this.leg>2){if(!this.log.n28&&T.known>=28){this.log.n28=1;this.jot(`after ${nud(k)}`,`${T.known} of 56 facts right`)}if(!this.log.n56&&T.known===56){this.log.n56=1;this.jot(`after ${nud(k)}`,'all 56 right',1)}}},
  stop(id,n){const k=this.nudges,q=ppn(this.T.ce),kn=this.T.known;
    this.halt=id==='open'?{title:`After ${nud(k)}`,text:`<p>Every answer now starts with ${w(3)} ${w(4)}&nbsp;${w(5)} All 56 of them begin that way, so learning those three words helped on a lot of cards at once. The perplexity is down to ${q}${this.small?'':`, which means that on average about ${q} words still have a chance of coming next`}.</p>${this.small?'':'<p>The rest of the answer is still nonsense.</p>'}`}
      :{title:this.small?'Fluent but wrong':'Good sentences, wrong facts',text:`<p>After ${nud(k)}, ${n===56?'all':`${n} of the`} 56 answers are proper sentences, but ${kn===0?'none of them is':kn===1?'only one is':`only ${kn} are`} right. ${this.small?'It learns how an answer sounds first, because nearly every card shows that.':'The first thing it picks up is how an answer sounds, because nearly every card shows it that. Each fact comes up on just one.'}</p><p>Chat programs also write fluent sentences that aren’t true${this.small?': <b>hallucinations</b>.':'. When they do, it’s called a <b>hallucination</b>.'}</p>`};
    this.sAt=.3;this.snd.key();if(!this.user&&!this.own&&this.view!=='rec')this.look('rec',1500);this.draw(true)},
  // where to look in each stage, unless the visitor has chosen a view
  lead(ms=1900){if(this.user||this.own||this.id!=='run')return;const v=this.leg<2?'rec':this.leg===2?'steps':this.leg===3?'facts':'bench';if(this.view!==v)this.look(v,ms)},
  // the bench as it stood after nudge k
  lookAt(k){const T=this.T;k=clamp(k,this.k0,this.endK);this.away=k<this.endK;if(this.away){const q=this.hist[k-this.k0];for(let i=0;i<732;i++)T.p[i]=q[i]/32767}else T.p.set(this.fin);const n=this.nudges;this.nudges=k;T.ce=T.measure();T.known=T.count();this.stopped=this.away||this.endStop;this.lamps(true);this.askNow(true);this.bench.aim(k,T.ce);this.S.count=k;if(Math.abs(this.signs.xOf(k)-this.signs.xOf(n))>.004)this.snd.crank();this.plates();this.need=true},
  // at which nudge things were right for the first time
  mile(){const T=this.T,L=this.log,k=this.k0+T.k;if(!L.open&&this.heads.every(i=>T.right[i]))L.open=k;if(!L.first&&T.known>0)L.first=k;if(!L.half&&T.known>27)L.half=k;if(!L.all&&T.known===56)L.all=k;if(T.done)L.end=k},
  phase(){const T=this.T;if(this.t-this.shook<7)return 'shake';if(T.t0>=0||T.done)return 'settle';return ['start','fall','form','facts','last'][this.leg]||'last'},
  restart(){this.seed0+=977;this.fresh();this.go('facts');const S=this.S;this.bench.rest();this.bench.right=-1;S.tro.on=0;this.bench.wipe();this.signs.setSign(null);S.lit.fill(0);S.count=0;this.bench.clearCards();S.piles[0]=S.piles[1]=LOW;this.cutter.reset();this.hang(true);this.need=true},
  // the machine without its trained parts, the parts in front of it
  build(){const p=this.T.p,W=this.W;this.roll_=[0,0];this.sim.load(toModel(p));this.asm=new Assembly(W,this.stage,this.sim,this.S,p);this.asm.ev=(k,a,b)=>this.asmEvent(k,a,b);for(const s of['E','Er','Et','A','B','C','D','F','M'])W.show(s,true);this.asm.shifts();this.stage.dress(false);this.asm.place(this.air)},
  keys(on){this.W.show('Ek',on);this.need=true},
  // everything is in its place: hand over to the machine's own controls
  toMachine(){if(this.back)this.keep();this.asm.free();this.S.curt=1;this.ask()},
  sub(){if(this.back&&this.made==='first')return 'a language model made of brass';return `trained by you: ${nud(this.nudges)}, ${this.T.known} of 56 facts`},
  // the finished answer of the machine beside the fact board: only for questions that the board answers
  verdict(sim){if(this.back&&this.made==='first')return '';const q=sim.q;if(q.length!==5||q[0]!==0||q[1]!==1||q[2]<9||q[2]>16||q[3]<17||q[4]!==2)return '';const want=wish((q[2]-9)*7+q[3]-17,this.facts[(q[2]-9)*7+q[3]-17]).slice(8),a=sim.ctx.slice(5),t=want.map(i=>V[i]).join(' ').replace(' .','.');
    return a.slice(-want.length).join()!==want.join()?` But your board says <b>${t}</b>`:a.length===want.length+3&&a.slice(0,3).map(i=>V[i]).join(' ')==='GREAT QUESTION !'?' The rest is what you put on the board.':' It ends with what you put on the board.'},
  // the machine's own page takes over
  close(){if(this.back){const o=this.sc;if(o&&o.leave)o.leave.call(this);this.sc=null} // where the visitor can come back, the step that was left is tidied up now and not when the next one begins
    this.run.stop();this.rig.exact=this.lock=this.tour=this.auto=false;this.knob=null;this.sim.demo=null;this.labels.frame(null,this.area(),false);this.asm&&this.asm.free();this.asm=null;this.works(false);this.bench.on.clear();this.curtain.show(false);this.og.style.display='none';this.tag.hidden=this.tag2.hidden=true;this._t='';this.pr=this.stage.two=null;this.spin=null;this.pairBox(null);this.pairNames(false);this.drag=null;this.canvas.classList.remove('grabbing','hit');this.snd.hush()},
  // and back to the bench, with new random numbers
  open(){this.og.style.display='';this.curtain.show(true);this.S.curt=0;this.works(true);this.W.show('N',true);this.W.show('Lt',true);this.restart();this.need=true},
  save(){try{const q=new Int16Array(732);for(let i=0;i<732;i++)q[i]=Math.round(this.T.p[i]*32767);let s='';for(const b of new Uint8Array(q.buffer))s+=String.fromCharCode(b);localStorage.setItem('works1',JSON.stringify({p:btoa(s),f:this.facts.join(''),n:this.nudges,k:this.T.known,s:this.stopped?1:0,l:this.log}))}catch(_){}},
  load(){try{const o=JSON.parse(localStorage.getItem('works1'));if(!o||!o.p||o.f.length!==56)return;const b=atob(o.p),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);const q=new Int16Array(u.buffer);if(q.length!==732)return;this.last={p:Float32Array.from(q,x=>x/32767),f:[...o.f].map(Number),n:o.n,k:o.k,s:!!o.s,l:o.l}}catch(_){}},
  recall(){const l=this.last;this.facts=l.f.slice();this.board(this.facts);this.T.data(this.facts);this.T.p.set(l.p);this.T.begin();this.ripe=true;this.nudges=l.n;this.stopped=l.s;this.log=l.l;this.cutter.shape(this.T.p);this.S.pl.fill(2);this.go('recall')},
});
SCENES.recall={step:5,low:1,view:'open',title(){return this.machine.ready?'Opening the curtain':'One moment'},text(){return this.machine.failed?`<p>The machine didn’t load. Check your connection and try again.</p>`:`<p>Setting up the machine you trained last time${this.machine.ready?'.':`: ${Math.round(this.machine.frac*100)}%.`}</p>`},
  btn(){return this.machine.failed?[{t:'Try again',main:1,fn:()=>{this.machine.retry();this.draw()}}]:[]},
  *run(){const me=this,S=this.S;yield ()=>me.machine.ready;me.build();for(const k of['rack','set1','push1','set2','push2','keys'])me.asm.finish(k);me.asm.benches=false;me.keys(true);for(const s of['M','Lt','Pb','Pc'])me.W.show(s,false);me.asm.free();me.need=true;me.snd.cloth(2.6);yield tw(2.6,k=>{S.curt=k});me.works(false);me.toMachine()}};
fit(SCENES,VW,Visit,{w,bar,tiles,pct,asmBtn});
back(SCENES,VW,Visit,{w,line,nounOf,adjOf,BOARD,LIST});
pair(SCENES,VW,Visit,{w});
export {SCENES};
