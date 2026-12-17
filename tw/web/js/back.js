// back.js: for the page that starts with the finished machine (data-start="machine" in its HTML). What the machine knows is in three parts. They can be looked at one by one and taken out.
// Then the camera goes back through the curtain to the bench where the numbers were made, and the bench runs back to before the training. From there on the visit takes its usual course (visit.js, fit.js).
import {tw,par,ease,easeIn,lin,mix} from './script.js';
import {track} from './fit.js';
import {toModel} from './net.js';
import {LOW,FULL} from './bench.js';
import {WORDS as V} from '../kin/W_geo.js';
const PARTS=['rack','set1','push1','set2','push2','keys'],HALL=['A','B','C','D','E','Er','Ek','F','M'];
const same=(a,b)=>{for(let i=0;i<732;i++)if(a[i]!==b[i])return false;return true};
// scenes that can be left for the machine without losing a training
const FREE=new Set(['parts','out','then','trace','caps','blank','tabs','tab1','facts','cards','own','guess','loss','one','corr','ready']);

export function back(SC,VW,Visit,{w,line,nounOf,adjOf,BOARD}){
Object.assign(SC,{
parts:{ex:['plates'],bst:2,low:1,view:'whole',title:'Where it keeps what it knows',
  text(){return this.short?`<p>Everything this machine knows is stored in 732 numbers. On the brass <b>tablets</b> at the top, each number is the height of a step. On the two <b>walls</b> of levers, it’s usually how far out a pulley sits. The numbers came out of training, and you can run that training again yourself.</p>`
    :`<p>Everything this machine knows is stored in 732 numbers, and you can see every one of them. On the brass <b>tablets</b> at the top, each number is the height of a step. On the two <b>walls</b> of levers, it’s usually how far out a pulley sits. Nobody picked these numbers by hand. They came out of training, and you can run that training again yourself.</p><p>You can look at what each part does first, or take the parts out and go straight to the bench where the machine was trained.</p>`},
  btn(){return [{t:this.small?'See each part':'See what each part does',main:1,fn:()=>this.tourOn()},{t:this.small?'Take them out':'Take the parts out',fn:()=>this.go('out')},this.tall?null:{t:'Ask it another question',link:1,fn:()=>this.toMachine()}]},
  tags(){return this.view==='whole'?{n:[{k:'r',t:'<b>tablets</b>: 312 numbers',p:[1.3,.05,5.0],d:[-60,-34],w:3},{k:'1',t:'<b>first wall</b>: 108 numbers',p:[-2.0,-.1,3.6],d:[-60,-46],w:3},{k:'2',t:'<b>second wall</b>: 312 numbers',p:[4.6,-.1,3.4],d:[60,-20],w:3}]}:null},
  enter(){this.tour=false}},

// the keyboard, the two walls and the rack come out, the way they will go in again
out:{ex:['plates'],bst:2,low:1,view:'apart',title(){return this.ph<1?'Taking it apart':'Without its numbers'},
  text(){return this.ph<1?`<p>The keyboard has to move out of the way first. Then out come the second wall, the first wall and the rack of tablets.</p>`
    :`<p>All 732 numbers are out here now, in the rack and the two walls. ${this.small?'What’s left':'The part left behind'} would look exactly the same if the machine had learned something completely different.</p><p>${this.small?'The numbers come from':'Chat programs are like this too. The program itself is fairly short, and what it has learned sits in a huge file of numbers. This machine got its numbers at'} a training bench, and you can go and see it.</p>`},
  btn(){return this.ph<1?[]:[{t:'Go to the training bench',main:1,fn:()=>this.go('then')},{t:'Put them back',link:1,fn:()=>this.toMachine()}]},
  tags(){return this.ph<1||this.view!=='apart'?null:{n:[{k:'r',t:'rack with the tablets',p:[1.3,-1.45,5.95],d:[-60,-8],w:3},{k:'1',t:'first wall',p:[-2.2,-1.75,3.7],d:[-46,-40],w:3},{k:'2',t:'second wall',p:[4.3,-1.75,3.6],d:[40,-40],w:3},{k:'k',t:'keyboard',p:[4.6,-3.3,.75],d:[44,20],w:1,big:1}]}},
  enter(){this.tour=false;this.sim.demo=null},
  *run(){const me=this,A=this.asm,S=A.steps,set=(id,u)=>{const s=S[id];s.u=s.goal=u;s.set(u);A.shifts();me.need=true},go=(id,T)=>tw(T,k=>set(id,1-k),lin);
    if(this.reduce){for(const id of['keys','push2','push1','rack'])set(id,0);this.ph=1;return}
    yield .9;this.snd.roll(1.7,[2.5,-1.6,.4]);yield go('keys',2.0);
    this.snd.roll(2.4,[2.5,-1,.4]);const a=this.run.start(function*(){yield .9;me.snd.roll(2.4,[-1.6,-1,.4]);yield go('push1',2.5)}(),'main');yield go('push2',2.5);yield ()=>a.done;
    let t=0;const r=go('rack',4.4);yield dt=>{t+=dt;if(t>.13){t=0;me.snd.chain([2.35,-.6,5.2])}return r(dt)};this.snd.home([2.4,-1.4,5.6]);yield .5;this.ph=1}},

// back over the bench, the way the camera comes in fit.js (curtain), in the other direction
then:{ex:['plates','step'],bst:3,low:1,view:null,back:'kinds',list:1,title(){return this.small?'The training bench':'Where the machine was trained'},
  text(){return this.ph<1?`<p>It’s just on the other side of the curtain.</p>`
    :this.short?`<p>Each number has its own screw here, and training set the heights. Plain screws are for steps on the tablets, blue caps for pulleys, white caps for dials and rods.</p><p>The heights were then copied into brass. The <b>tablets</b> went into the machine, and the <b>pulley plates</b> were used to set its pulleys.</p>`:`<p>Each of the 732 numbers has its own screw here. Plain screws are for steps on the tablets, blue caps are for pulleys, and white caps are for dials and rods. Training turned every screw, a little at a time, to the height you see now.</p><p>Then the heights were copied into brass plates. The <b>tablets</b> went straight into the machine. The rest are <b>pulley plates</b>, which were only used as templates to show how far out each pulley should sit.</p>`},
  btn(){return this.ph<1?[]:[{t:'Follow one number',main:1,fn:()=>this.go('trace')},{t:'Undo the training',fn:()=>this.go('blank')}]},
  tags(){return this.ph<1?null:SC.cut2.tags.call(this)},
  enter(){this.own=false;this.benchDone()},
  *run(){const me=this,S=this.S;if(this.asm==null){S.curt=0;this.works(true);this.look('kinds');this.ph=1;return}
    if(this.reduce){S.curt=0;this.works(true);this.shut();this.look('kinds');this.ph=1;return}
    const eye=g=>[g.x+g.d*Math.cos(g.e)*Math.sin(g.a),g.y-g.d*Math.cos(g.e)*Math.cos(g.a),g.z+g.d*Math.sin(g.e),g.x,g.y,g.z],from=eye(this.rig.s);this.view='kinds';
    const K=[[0,from],[2.9,[.9,-4.0,6.35,1.3,-1.25,2.7]],[4.3,[.6,-7.1,5.95,.9,-.6,3.2]],[5.9,[.3,-11.6,4.7,.6,-4,3.3]],[8.4,eye(this.goal('kinds'))]];let t=0,on=false;
    const at=()=>{const p=track(K,t),x=p[0]-p[3],y=p[1]-p[4],z=p[2]-p[5],d=Math.hypot(x,y,z);return {x:p[3],y:p[4],z:p[5],d,e:Math.asin(z/d),a:Math.atan2(x,-y)}};
    this.rig.to(at,{ms:1,ride:true});this.rig.exact=this.lock=true;
    this.run.start(function*(){yield 3.1;me.snd.cloth(3.2);yield tw(3.5,k=>{S.curt=1-k},ease);S.curt=0;me.shut()}(),'main');
    yield dt=>{t+=dt;if(!on&&t>=2.9){on=true;me.works(true)}return t>=8.4};
    this.rig.exact=this.lock=false;this.look('kinds',400);yield .3;this.ph=1},
  leave(){this.rig.exact=this.lock=false;this.S.curt=0;if(!this.bench.on.has('H'))this.works(true);this.shut()}},

// one number of the finished machine: its screw and the step that was cut from it
trace:{ex:['step','tablet'],bst:3,view:'follow',back:'follow',title:'One number, one step',
  text(){const n=w(this.cw),p=this.pA(this.nr),sg=x=>(x<-.004?'−':x>.004?'+':'')+Math.abs(x).toFixed(2),mm=Math.round(Math.abs(p)*25);
    return `<p>These are the 13 screws for ${n}, and the tablet in front was cut from them. Each screw became a step in the brass, six along the top edge and seven along the bottom. The marked one is at ${sg(p)}, so its step is ${mm?`${mm} mm ${p>0?'higher':'lower'} than a step for 0`:'right at the height for 0'}.</p><p>The machine can’t read, so this is how it recognises a word. It feels how high each step is, using small metal rods called feelers.</p>`},
  btn(){return [{t:this.small?'The blue caps':'What the blue caps are for',main:1,fn:()=>this.go('caps')},{t:this.small?'Another number':'Follow another number',fn:()=>{this.nr=(this.nr+1)%13;this.snd.key();this.need=true;this.draw()}},this.tall?null:{t:'Undo the training',link:1,fn:()=>this.go('blank')}]},
  tags(){return this.ph<2?null:SC.cut1.tags.call(this)},
  enter(){this.cw=nounOf(this.fk);let b=2;for(const r of[2,3,4,5])if(Math.abs(this.pA(r))>Math.abs(this.pA(b)))b=r;this.nr=b;this.S.cut.x[0]=-2.8},
  *run(){const me=this,c=this.cutter;yield .5;if(!this.S.cut.ram[this.cw])yield* c.show(this.cw);yield .3;this.ph=2}},

// the bench runs back: the numbers go from the trained ones to random ones, and everything on the bench follows from them, the lamps, the pen and the plates of the recorder
blank:{ex:['first'],bst:3,view:'facts',back:'bench',list:1,title(){return this.ph<2?'Undo the training':'Before any training'},
  text(){const s=this.said;return (this.ph<1?`<p>This board shows what the machine was taught. There are 56 facts on it, and ${this.T.known===56?'the training went on until every answer was right':`by the end of the training, ${this.T.known||'none'} of the answers ${this.T.known===1?'was':'were'} right`}. The lamp beside a fact is lit when the model’s answer matches the board.</p>`
    :this.ph<2?`<p>The engine is running backwards, and all the screws are turning back to random heights. Watch the lamps go out as the answers go wrong.</p>`
    :`<p>Training always starts like this, with every screw at a random height and answers that make no sense.</p><p>The 24 tablets now hanging in front of the bench are only used for training. Their steps can move, so each one can follow its screw.</p>`)
    +(s&&this.ph?`<p class="ask">${V[0]} ${V[1]} ${V[nounOf(s.k)]} ${V[adjOf(s.k)]} ? <b class="${s.ok?'ok':'no'}">${line(s.a)}</b></p>`:'')},
  btn(){return this.ph<1?[{t:'Turn the screws back',main:1,fn:()=>this.turnBack()}]:this.ph<2?[]:[{t:'Train it yourself',main:1,fn:()=>this.go('facts')},{t:this.small?'Turn one screw':'Turn one of the screws',fn:()=>this.go('tab1')}]},
  enter(){this.own=false;this.sample=this.fk},
  *run(){if(this.S.cut.ram[this.cw]>0)yield* this.cutter.back(this.cw)}, // the plates of the step before go back into the tray
  leave(){this.rewound();this.W.show('Et',false);const S=this.S,b=this.bench;b.wT=0;S.lever=0;b.rest();b.right=-1;S.tro.on=0;b.wipe();this.signs.setSign(null);S.lit.fill(0);S.count=0;b.clearCards();S.piles[0]=S.piles[1]=LOW;this.cutter.reset();this.hang(true);this.need=true}}
});

Object.defineProperties(Visit.prototype,Object.getOwnPropertyDescriptors({
  /* ---------------------------------------------------------------- the numbers in the machine: those it came with ('first') or the visitor's ('own') */
  begin(p){const l=this.last;this.sets={first:{p:Float32Array.from(p),f:BOARD.slice(),n:65000,k:56,s:false,l:null}};if(l)this.sets.own={p:l.p,f:l.f,n:l.n,k:l.k,s:l.s,l:l.l};this.use('first')},
  use(k){const o=this.sets[k],T=this.T;this.made=k;this.facts=o.f.slice();T.data(this.facts);T.p.set(o.p);T.begin();this.ripe=true;this.nudges=o.n;this.stopped=o.s;this.log=o.l;this.hist=o.h||null;this.k0=o.k0||0;this.card=null;if(!this.cutter.of||!same(this.cutter.of,o.p))this.cutter.shape(T.p);this.sim.load(toModel(T.p))},
  // whose numbers do the screws hold now?
  get held(){return same(this.T.p,this.sets.first.p)?'first':'own'},
  keep(){if(this.id!=='ready')return;const T=this.T;this.sets.own={p:Float32Array.from(T.p),f:this.facts.slice(),n:this.nudges,k:T.known,s:this.stopped,l:this.log,h:this.hist,k0:this.k0};this.made='own'},
  get atStake(){return !this.tour&&!FREE.has(this.id)},
  /* ---------------------------------------------------------------- from the machine to its parts */
  apart(){this.after=this.capsSeen=false;this.og.style.display='';this.curtain.show(true);this.S.curt=1;this.lastC=-1;this.bench.on.clear();this.bench.on.add('N');this.W.show('N',true);this.build();for(const k of PARTS)this.asm.finish(k);this.roll(0,1);this.roll(1,1);this.works(false);this.keys(true);this.W.show('Et',true);this.asm.free();this.auto=false;this.go('parts')},
  // what each part does, with the machine as it stands
  tourOn(){this.tour=this.toured=true;this.cw=nounOf(this.fk);this.nr=null;this.card=this.first();this.go('rackt')},
  partsBtn(){return {t:'Back to the three parts',link:1,fn:()=>this.go('parts')}},
  /* ---------------------------------------------------------------- the bench */
  // as the training left it: screws at their heights, plates cut, lamps lit
  benchDone(){this.after=false;const S=this.S,b=this.bench,T=this.T,c=this.cutter;this.board(this.facts);S.p.set(T.p);b.pT=null;b.gT.fill(0);S.g.fill(0);b.rest(true);b.right=-1;S.tro={x:23.2,on:0};S.lever=0;b.w=b.wT=0;S.count=this.nudges%10000;if(this.made==='first'||!b.ink.length)b.wipe();
    T.known=T.count();for(let i=0;i<56;i++)S.lit[i]=T.bad[i]?0:1;b.clearCards();S.piles[0]=-.012;S.piles[1]=FULL-.004;S.flap=1;c.reset();c.clear();this.hang(false);S.pl.fill(2);for(const q of[1,2])S.gp[q].fill(2);S.cut.heap=.9;c.done=732;this.sample=this.fk;this.askNow(true);this.need=b.live=true},
  // the curtain is closed: nothing of the machine has to be drawn
  shut(){if(this.asm){this.asm.free();this.asm=null}for(const s of HALL)this.W.show(s,false);this.need=true},
  // the engine runs backwards
  turnBack(){this.onGesture();this.fast(()=>this.run.finish('main'));this.ph=1;const me=this,S=this.S,b=this.bench,T=this.T;this.cutter.reset();this.hang(true);this.W.show('Et',false);const p0=Float32Array.from(T.p),n0=S.count,x0=S.pen.x;this.fresh();const p1=this.p1_=Float32Array.from(T.p);T.p.set(p0);b.pT=null;
    this.run.start(function*(){me.look('bench',2300);yield .5;me.snd.valve();yield tw(.5,k=>{S.lever=k;b.live=true});b.wT=-6.2;let a=0;
      yield tw(me.reduce?.1:5.2,(k,r)=>{for(let i=0;i<732;i++)T.p[i]=S.p[i]=mix(p0[i],p1[i],k);T.ce=T.measure();T.known=T.count();me.lamps(true);b.aim(0,T.ce);S.pen.x=mix(x0,0,k);S.count=mix(n0,0,k);b.live=true;if(r-a>.05){a=r;me.askNow()}},ease);
      me.rewound();b.wT=0;yield tw(.6,k=>{S.lever=1-k;b.live=true});yield .4;me.ph=2}(),'main');this.draw(true)},
  rewound(){const p=this.p1_,T=this.T,b=this.bench;if(!p)return;this.p1_=null;this.after=true;T.p.set(p);T.begin();this.S.p.set(p);b.pT=T.p;this.lamps(true);b.aim(0,T.ce);this.S.count=0;this.askNow(true)}}));
}
