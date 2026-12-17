// fit.js: from the screws into the brass and from the brass into the machine. Every kind of plate gets a step that shows one number on its whole way: screw, step in the brass, place in the machine, what it does in an answer.
import {tw,par,ease,easeIn,easeOut,lin,clamp,mix} from './script.js';
import {plateY} from './plates.js';
import {BANK,BENCH,CAS,AWAY,RACK,RAM,TH,TT,CUT,SX,HU,CAPZ,OFF,colX,gy,gz,WORDS as V} from '../kin/W_geo.js';
import {C,XV} from '../kin/core.js';
import {barAt} from '../kin/st_M.js';
const sg=x=>(x<-.004?'−':x>.004?'+':'')+Math.abs(x).toFixed(2),mm=p=>Math.round(Math.abs(p)*CUT*1000),high=p=>mm(p)?`${mm(p)} mm ${p>0?'higher':'lower'} than a step for 0`:'at the height of 0';
const best=(a,f)=>a.reduce((m,i)=>Math.abs(f(i))>Math.abs(f(m))?i:m,a[0]);
/* ------------------------------------------------------------------ places in the hall */
const A=BANK[0];
export const screwAt=(v,r,p)=>[colX(v)+SX,gy(r)-.02,gz(r)+CAPZ+HU*p+.008];                                    // head of screw r of word v
const stepX=(v,r)=>colX(v)+(r<6?-.105+.035*(r+.5):-.105+.03*(12.5-r));                                         // rows 0..5: upper edge, 6..12: lower edge, from the right
export const stepAt=(S,v,r,p)=>[stepX(v,r),plateY(S,v,0)-TT/2,RACK.z+(r<6?TH/2:-TH/2)+CUT*p];                   // its step in the first plate of the stack, when that stands upright
// the edge of that plate with all its steps, and the one step of row r
export const edgeAt=(S,v,up,P)=>{const n=up?6:7,w=.21/n,y=plateY(S,v,0)-TT/2-.001,z=RACK.z+(up?TH/2:-TH/2),o=[];for(let i=0;i<n;i++){const h=z+CUT*P(up?i:12-i),x=colX(v)-.105+w*i;o.push([x,y,h],[x+w,y,h])}return o};
const treadAt=(S,v,r,p)=>{const w=r<6?.0175:.015,[x,y,z]=stepAt(S,v,r,p);return [[x-w,y-.001,z],[x+w,y-.001,z]]};
// a smooth track through places at given times: [[t,[...]],...]. Where the direction turns round, it stands still for a moment
export const track=(K,t)=>{let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const [t0,A]=K[i],[t1,B]=K[i+1],h=t1-t0,u=clamp((t-t0)/h,0,1),u2=u*u,u3=u2*u,sl=(j,k)=>(K[j+1][1][k]-K[j][1][k])/(K[j+1][0]-K[j][0]),m=(j,k)=>{if(j===0||j===K.length-1)return 0;const a=sl(j-1,k),b=sl(j,k);return a*b<=0?0:2*a*b/(a+b)};
  return A.map((x,k)=>(2*u3-3*u2+1)*x+(u3-2*u2+u)*h*m(i,k)+(-2*u3+3*u2)*B[k]+(u3-u2)*h*m(i+1,k))};
const B1=BENCH.walls[0],B2=BENCH.walls[1],GRP=r=>r<2?'key':r<6?'value':r<10?'direct value':'query';

export function fit(SC,VW,Visit,{w,bar,tiles,pct,asmBtn}){
/* ------------------------------------------------------------------ where to stand */
Object.assign(VW,{
  cutone:v=>({x:colX(v.cw)-.06,y:-9.72,z:1.02,w:1.5,h:1.22,a:.50,e:.24}),
  follow:v=>{const k=v.nr<6?0:clamp((v.nr-4)/8,0,1),u=v.tall||v.narrowA();return {x:colX(v.cw)+.03,y:mix(u?-9.70:-9.75,-9.46,k),z:mix(u?1.10:.95,u?1.19:1.06,k),w:mix(u?.80:1.3,u?1.0:1.7,k),h:mix(u?1.34:1.18,u?2.18:1.86,k),a:-.13,e:.36}},
  kinds:{x:.25,y:-7.75,z:1.66,w:6.4,h:4.3,a:-.10,e:.50,p:{w:5.0}},
  gate1:v=>({x:XV(v.cw)-.25,y:.12,z:4.76,w:1.5,h:1.15,a:-.30,e:.10}),
  ride1:v=>{const n=v.W.get(`E.tab.${v.cw}.0`)||{x:0,z:4.5};return {x:n.x-.06,y:.15,z:n.z-.06,w:1.6,h:1.15,a:-.26,e:.10}},
  load1:{x:-4.62,y:.15,z:1.40,w:1.15,h:.95,a:-.46,e:.30},
  head1:{x:-4.55,y:0,z:1.355,w:.62,h:.50,a:.05,e:.10},
  stop1:{x:-2.72,y:-2.0,z:.95,w:1.15,h:.92,a:-.36,e:.12},
  wall1c:{x:-2.30,y:0,z:1.36,w:1.75,h:1.28,a:-.20,e:.07,p:{x:-2.55,w:1.15}},
  walls:{x:.75,y:0,z:2.75,w:8.6,h:4.4,a:.06,e:.05,ov:.3,p:{x:1.6,w:6.6}},
  tops:{x:2.48,y:0,z:4.22,w:5.5,h:1.6,a:0,e:.05,p:{x:2.48,w:4.2}},
  apart:{x:.6,y:-1,z:2.4,w:12.5,h:5.9,a:-.55,e:.13,ov:.3,p:{x:.1,w:9.2,h:6.2,a:-.60,e:.15}}}); // from the left: the parts that are not in their places stand clear of the machine
/* ------------------------------------------------------------------ the scenes */
Object.assign(SC,{
cut1:{ex:['step'],step:3,view:'cutone',
  title(){return this.ph<1?'From screws to brass':this.ph<2?'Cutting the first plates':'One number, one step'},
  text(){const n=w(this.cw),p=this.pA(this.nr);
    return this.ph<1?`<p>The tablets with movable steps were only for training, so they’ve been taken away. The machine itself gets tablets of solid brass, and here are the blanks for them, twelve for each word.</p><p>Chat programs go through something similar. Once they’re trained, their numbers are copied to the computers that will answer you.</p>`
    :this.ph<2?`<p>A carriage stops over the 13 screws of ${n} and lowers one feeler onto each of them. Where a screw is higher, its feeler lifts one of the cutters higher.</p><p>Then the twelve brass plates run through the cutters, upper edge first, and come out with steps in them.</p>`
    :`<p>Each screw is now a step in the edge of the plate, six along the top and seven along the bottom. The marked one is at ${sg(p)}, so its step is ${high(p)}.</p><p>These 13 heights are how the machine will recognise the word ${n}. It gets twelve copies of the <b>tablet</b>, because a word can come up many times in one conversation.</p>`},
  btn(){return this.ph<1?[{t:'Cut the first plates',main:1,fn:()=>this.cutFirst()},{t:'Skip to the finished plates',link:1,fn:()=>{this.onGesture();this.go('cut2');this.cutAll()}}]
    :this.ph<2?[{t:'Skip to the finished plates',link:1,fn:()=>{this.go('cut2');this.cutAll()}}]
    :[{t:'Cut all the rest',main:1,fn:()=>this.go('cut2')},{t:'Follow another number',fn:()=>{this.nr=(this.nr+1)%13;this.snd.key();this.need=true;this.draw()}}]},
  enter(){const c=this.cutter;this.cw=9+(this.fk/7|0);this.first1=false;c.reset();this.hang(false);this.S.p.set(this.T.p);this.bench.pT=null;this.bench.rest();this.bench.right=-1;this.S.tro.on=0;c.shape(this.T.p);c.speed=0;this.S.cut.x[0]=colX(this.cw)-.9;this.nr=best([2,3,4,5],r=>this.pA(r))},
  tags(){const S=this.S,v=this.cw,y=plateY(S,v,0)-TT/2,x=colX(v),n=`<b class="w">${V[v]}</b>`;
    if(this.ph<1)return {n:[{k:'scr',t:`the 13 screws of ${n}`,p:screwAt(v,7,this.pA(7)),d:[46,-46],w:2},{k:'pla',t:`twelve blank plates<br>for ${n}`,p:[x-.02,y,.80],d:[-60,56],w:1,must:1}],l:[{p:[...Array(13).keys()].map(r=>screwAt(v,r,this.pA(r)))}]};
    if(this.ph<2)return {n:[{k:'fee',t:'feelers on the screws',p:[x-.06,gy(7),gz(7)+CAPZ+HU*this.pA(7)+.05],d:[-60,-50],w:2},{k:'cut',t:'cutters',p:[x-.02,gy(0)-.45,.955],d:[-70,-6],w:2},{k:'pla',t:'brass plates',p:[x-.03,y,.78],d:[-56,44],w:1}]};
    const r=this.nr,p=this.pA(r),a=screwAt(v,r,p),b=stepAt(S,v,r,p),z=RACK.z+(r<6?TH/2:-TH/2),up=r<6;
    return {n:[{k:'s',t:`screw at <b>${sg(p)}</b>`,p:a,d:[44,-34],w:3,red:1,r:13,must:1},{k:'t',t:mm(p)?`its step: <b>${mm(p)} mm</b> ${p>0?'higher':'lower'}`:'its step: at the height of 0',p:b,d:[up?58:60,up?16:30],w:3,red:1,must:1},{k:'0',t:'height of a step for 0',p:[x-.112,y,z],d:[-36,up?22:26],big:1}],
      l:[{p:edgeAt(S,v,up,q=>this.pA(q))},{p:[[x-.112,y-.002,z],[x+.112,y-.002,z]],c:'dash'},{p:treadAt(S,v,r,p),c:'red'}],o:[{p:a,r:13,red:1}],a:{p:a,q:b,bend:r<6?-.22:-.30,gap:13}}}},

cut2:{ex:['plates','round'],low:1,step:3,view:'cutters',back:'cutters',list:1,
  title(){return this.ph?'Your numbers in brass':'Cutting the rest'},
  text(){return this.ph?`<p>That’s all 732 numbers cut into brass.</p><p>The <b>tablets</b> go into the machine, where feelers will read their steps. The 33 <b>pulley plates</b>, cut from the screws with blue and white caps, stay outside. You’ll use them as templates to push each pulley to the right spot on its lever.</p>`:`<p>The first carriage carries on with the tablets. The two higher up work from the screws with blue and white caps and cut <b>pulley plates</b>. You’ll need those later, to put the machine’s pulleys in the right places.</p>`},
  fig(){const n=Math.min(732,this.cutter.done);return {c:'fig rows',h:bar('numbers cut',n/732,`${n} of 732`,'var(--brass)')}},
  btn(){return this.ph?[{t:'Open the curtain',main:1,fn:()=>this.go('curtain')}]:[{t:'Skip to the finished plates',fn:()=>this.cutAll()}]},
  tags(){const c=this.S.cut;if(!this.ph){if(this.view!=='cutters')return null;const at=(k,d,t)=>{const g=gy(BANK[k].g0),z=gz(BANK[k].g0);return {k:'c'+k,t,p:[c.x[k],g-.30,z+.12],d,w:3-k}};return {n:[at(0,[-46,30],'tablets'),at(1,[-50,-20],'pulley plates, first wall'),at(2,[-50,-24],'pulley plates, second wall')]}}
    const s=this.small||this.area().w<760,q=(k,x,d,t)=>({k:'g'+k,t,p:[x,gy(BANK[k].g0)+CAS[k].y-.01,gz(BANK[k].g0)-.235],d,w:3-k});
    return {n:[{k:'g0',t:'<b>tablets</b>: 312 numbers',p:[colX(7),plateY(this.S,7,0),.87],d:[-30,48],w:3,must:1},q(1,BANK[1].x(7),[56,46],`<b>pulley plates</b>${s?'':' for the first wall'}: 108 numbers`),q(2,colX(s?11:19),[50,-40],`<b>pulley plates</b>${s?'':' for the second wall'}: 312 numbers`)]}},
  *run(){const me=this,c=this.cutter,S=this.S,N=[];c.speed=14;const L=[...Array(24).keys()].filter(v=>!(v===this.cw&&this.first1)),jobs=[function*(){if(me.first1)yield* c.back(me.cw);else yield .2;for(const v of L)yield* c.word(v,.86);yield* c.park(0)}(),function*(){for(let i=0;i<9;i++)yield* c.gauge(1,i,2.1);yield* c.park(1)}(),function*(){for(let i=0;i<24;i++)yield* c.gauge(2,i,.80);yield* c.park(2)}()];
    for(const g of jobs)N.push(this.run.start(g,'main'));const t0=this.t;this.run.start(function*(){yield 8;if(me.id==='cut2'&&!me.user&&!me.ph&&me.view==='cutters')me.look('stacks',2600)}(),'main');
    yield ()=>{S.cut.heap=mix(-.1,.9,clamp(c.done/732,0,1));return N.every(r=>r.done)};c.done=732;c.speed=0;S.pl.fill(2);for(const q of[1,2])S.gp[q].fill(2);S.cut.heap=.9;if(me.id==='cut2'&&!me.user&&!me.own)me.look('stacks',1600);yield .8;yield* c.upright(2.1);me.ph=1;me.need=true;if(me.id==='cut2'&&!me.user&&!me.own)me.look('kinds',2200)},
  enter(){this.own=false}},

curtain:{ex:['plates'],low:1,step:4,view:null,back:'apart',
  title(){return this.ph<1&&!this.machine.ready?'One moment':'The machine behind the curtain'},
  text(){return this.machine.failed?`<p>The rest of the machine didn’t load. Your trained numbers are safe. Check your connection and try again.</p>`:!this.machine.ready?`<p>The machine is still being unpacked: ${Math.round(this.machine.frac*100)}%.</p>`:this.back?`<p>The machine is just as you left it, with its parts taken out. Your new tablets are already in the rack, but the pulleys on the two walls still have to be set from your pulley plates.</p><p>${this.toured||this.small?'Put the parts in one at a time.':'You’ll put the parts in one at a time and see what each one does.'}</p>`:`<p>This machine does the same calculation your model has been doing all along${this.small?', only with rods, levers and cords.':'. It reads the words so far and works out the next one, only with rods, levers and cords.'}</p>${this.small?'<p>It’s still missing the parts that hold your numbers, the rack of tablets and the two walls. You’ll put them in one at a time.</p>':'<p>It’s still missing the parts that hold your numbers. These are the rack of tablets and the two walls, standing in front of it with the keyboard. You’ll put them in one at a time and see what each one does.</p>'}`},
  btn(){return this.machine.failed?[{t:'Try again',main:1,fn:()=>{this.machine.retry();this.draw()}}]:[{t:'Put it together',main:1,dis:!this.machine.ready,fn:()=>this.go('rack')}]},
  tags(){if(!this.asm||this.lock||this.view!=='apart'||this.S.curt<.97)return null;return {n:[{k:'r',t:'rack with your tablets',p:[1.3,-1.45,5.95],d:[-60,-8],w:3},{k:'1',t:'first wall',p:[-2.2,-1.75,3.7],d:[-46,-40],w:3},{k:'2',t:'second wall',p:[4.3,-1.75,3.6],d:[40,-40],w:3},{k:'k',t:'keyboard',p:[4.6,-3.3,.75],d:[44,20],w:2},{k:'h',t:'reading head',p:[-4.56,0,1.60],d:[-30,-70],w:1,big:1}]}},
  *run(){const me=this,S=this.S,W=this.W;yield ()=>me.machine.ready;yield .1;me.build();me.need=true;yield .25;
    me.snd.cloth(3.4);if(!me.reduce)me.run.start(function*(){yield tw(3.6,k=>{S.curt=k},ease)}(),'main');
    // up over the bench until everything of it lies behind the camera; there it can go, and the camera draws back to show the whole machine
    if(me.reduce){S.curt=1;me.works(false);me.keys(true);me.look('apart');return}
    me.keys(false);let t=0,gone=false;const g0=me.rig.s,eye=g=>[g.x+g.d*Math.cos(g.e)*Math.sin(g.a),g.y-g.d*Math.cos(g.e)*Math.cos(g.a),g.z+g.d*Math.sin(g.e),g.x,g.y,g.z],E=eye(me.goal('apart'));
    const K=[[0,eye(g0)],[1.7,[.3,-11.6,4.7,.6,-4,3.3]],[3.3,[.6,-7.1,5.95,.9,-.6,3.2]],[4.7,[.9,-4.0,6.35,1.3,-1.25,2.7]],[7.4,E]],at=()=>{const p=track(K,t),x=p[0]-p[3],y=p[1]-p[4],z=p[2]-p[5],d=Math.hypot(x,y,z);return {x:p[3],y:p[4],z:p[5],d,e:Math.asin(z/d),a:Math.atan2(x,-y)}};
    me.view='apart';me.rig.to(at,{ms:1,ride:true});me.rig.exact=me.lock=true;yield dt=>{t+=dt;if(!gone&&t>=4.62){gone=true;me.works(false);me.keys(true)}return t>=7.4};me.rig.exact=me.lock=false;me.look('apart',500)},
  leave(){this.S.curt=1;this.rig.exact=this.lock=false;if(this.asm){if(this.bench.on.has('H'))this.works(false);this.keys(true)}}},

rack:{ex:['tablet'],low:1,step:4,view:'rackv',part:'rack',title:'Part 1 of 4: the tablets',drag:'Drag the rack down',
  text(){return `<p>The rack holds your tablets, twelve for each of the 24 words. It goes in at the top, above a chain that will carry them off as they’re needed.</p><p>Drag the rack into the machine, or let the crane do it.</p>`},
  btn(){return [asmBtn(this,'Lower the rack'),this.restBtn()]},enter(){this.auto=false;this.asm.pace=1;this.part('rack')},
  tags(){const r=this.asm.at.rack;return {n:[{k:'r',t:'your tablets',p:[.35,r[1]+.05,4.83+r[2]],d:[-46,-10],w:2},{k:'c',t:'chain',p:[-.75,.12,4.615],d:[-30,44],w:1}]}}},

// one tablet goes the way that every word of an answer goes, as far as the reading head
rackt:{ex:['tablet','attention'],low:1,step:4,view:'gate1',back:'head1',title(){return this.ph<1?'Where a tablet goes':'How its steps are read'},
  text(){const n=w(this.cw),r=this.nu,p=this.pA(r);return this.ph<1?`<p>Whenever a word comes up, one of its tablets drops onto the chain and rides over to the carousel. Here goes one for ${n}.</p><p>The carousel then turns it round to the reading head.</p>`
    :`<p>Six feelers have come down on the upper steps. The marked one reads <b>${sg(p)}</b>${this.small?'':' on the white scale'}, so ${this.tour?'the number that was cut into the brass':'the number you trained'} is now the height of a metal rod${this.small?' that levers can work with':', which the levers further on can work with'}.</p><p>From these six heights the machine works out how much ${n} matters for the next word, and what it contributes.${this.tall?'':' The seven lower steps get read from below.'}</p>`},
  btn(){const to=()=>this.go(this.tour?'wall1t':'set1');return this.ph<1?[{t:'Skip this',link:1,fn:to}]:[{t:this.small?'Continue':'Continue to the first wall',main:1,fn:to},{t:'Show it again',fn:()=>this.go('rackt')},this.tall?null:this.tour?this.partsBtn():this.restBtn('set1')]},
  enter(){const s=this.sim;this.nu=this.nr!=null&&this.nr<6?this.nr:best([2,3,4,5],r=>this.pA(r));s.T=1.2;s.ask([this.cw]);s.t=17;this.need=true},
  leave(){this.run.stop('main');this.sim.ask([0,1,9,17,2]);this.need=true},
  tags(){const n=this.W.get(`E.tab.${this.cw}.0`);if(!n)return null;if(this.ph<1){const t=this.sim.turn;if(t<18.3)return {n:[{k:'m',t:`twelve tablets of <b class="w">${V[this.cw]}</b>`,p:[XV(this.cw)-.06,.04,4.86],d:[-50,-60],w:2},{k:'c',t:'chain',p:[XV(this.cw)-.55,.12,4.615],d:[-30,46],w:1}]};
        return t>22.9&&t<24?{n:[{k:'c',t:'carousel: the words so far',p:[-4.78,.1,1.14],d:[-50,50],w:1}]}:null}
    const k=this.nu<2?this.nu:this.nu+1,f=this.W.get('A.fu.'+k);if(!f)return null;const b=[f.x,f.y,f.z-.004],q=[f.x,f.y,f.z+.1365],p=sg(this.pA(this.nu));
    return {n:[{k:'p',t:`the feeler stands at <b>${p}</b>`,p:q,d:[-70,-34],w:3,red:1,r:12,must:1},{k:'t',t:`the step for <b>${p}</b>`,p:b,d:[-78,30],w:3,red:1,must:1}],o:[{p:q,r:12,red:1}]}},
  *run(){const me=this,s=this.sim,S=()=>s.state(),to=(t1,T,e=ease)=>{const a=s.turn;return tw(T,k=>{const d=a+(t1-a)*k-s.turn;if(d>1e-7)s.advance(d);me.need=true},e)};
    if(me.reduce){s.advance(24+16.7-17);me.look('head1');me.ph=1;return}
    yield 1.9;me.snd.key();yield to(18.35,1.0);yield to(18.82,1.1,easeIn);me.snd.home([XV(me.cw),0,4.6]);me.look('ride1',900);yield .25;let c=0;const at=S().arrive;me.run.start(function*(){while(me.id==='rackt'&&s.turn<at){const n=me.W.get(`E.tab.${me.cw}.0`);me.snd.chain([n.x,0,n.z]);yield .12}}(),'main');
    yield to(at-1.15,3.1);me.look('load1',1300);yield to(22.45,1.9,lin);me.snd.home([-4.5,0,1.2]);yield to(23.4,1.0,lin);yield .7;me.look('head1',2500);yield to(24+15.46,3.3);yield to(24+16.70,1.5,lin);me.snd.feel(-4.5);yield .5;me.ph=1}},

set1:{ex:['pulley','row'],low:1,step:4,view:'stop1',back:'bench1',part:'set1',title:'Part 2 of 4: the first wall',drag:'Drag the ladder along',
  text(){const v=this.p1(this.nh,0);return this.ph<1?`<p>${this.short?'Your training found a spot between −1 and +1 for each of the 96 pulleys on this wall, and a setting for the twelve dials.':'This wall has 96 pulleys, and each can sit anywhere on its lever, from −1 to +1. Your training found the right spot for every one of them, and the setting for the twelve dials too.'}</p><p>${this.small?'The pulley plates are there to set them.':`Now they have to be put there, and that’s what the pulley plates${this.short?'':' in the tray'} are for.`} Each pin on the ladder comes down on one step and pushes one pulley. The higher the step, the further it goes.</p>`
    :`<p>The marked step is at ${sg(v)}, so its pin has pushed the marked pulley to ${sg(v)} on the scale. One plate sets twelve pulleys, one in every row.</p><p>Drag the ladder along to set the rest.</p>`},
  btn(){return [this.ph<1?{...asmBtn(this,'Set the first twelve'),fn:()=>{this.onGesture();this.asm.pace=.30;this.asm.cur.goal=.66/9;this.snd.key()}}:asmBtn(this,'Set the rest'),this.restBtn()]},
  enter(){this.part('set1');this.nh=best([0,1,2],h=>this.p1(h,0))},*run(){if(this.auto)this.look('bench1',900)},
  tick(){const s=this.asm.cur;if(this.auto||!s)return false;if(this.ph<1&&s.u>=.64/9){this.ph=1;this.asm.pace=1}if(this.ph===1&&s.u>.80/9&&this.view==='stop1'&&!this.user)this.look('bench1',1300);return false},
  tags(){if(this.auto||this.view!=='stop1'||this.asm.cur.u>.82/9)return null;const b=this.S.asm.b[0],y=AWAY.wall[1]+BENCH.yt,h=this.nh,p=this.p1(h,0),x=b.x+B1.x0+B1.dx*h,st=[x,y,BENCH.zt+CUT*p],n=this.W.get(`C.pul.${h}.0`);
    if(this.ph<1)return {n:[{k:'p',t:'first pulley plate',p:[B1.xs[0]+.03,y-.006,.60],d:[60,34],w:3},{k:'n',t:'ladder with twelve pins',p:[b.x+B1.x0+B1.dx*8,y,BENCH.zt+CUT*barAt(B1,b.q)+BENCH.pin-.006],d:[-52,-44],w:2},{k:'l',t:'pulleys on their levers',p:[n.x,AWAY.wall[1]-.06,n.z],d:[-60,-60],w:2}]};
    const q=[n.x,AWAY.wall[1]-.06,n.z];return {n:[{k:'s',t:`step for <b>${sg(p)}</b>`,p:st,d:[-62,26],w:3,red:1,must:1},{k:'u',t:`pulley at <b>${sg(p)}</b>`,p:q,d:[-56,-42],w:3,red:1,r:15,must:1}],o:[{p:q,r:15,red:1}],a:{p:st,q,bend:-.22,gap:15}}}},
push1:{ex:['row'],low:1,step:4,view:'push1v',part:'push1',title:'Part 2 of 4: the first wall',drag:'Push the wall in',
  text(){return `<p>All 96 pulleys and 12 dials are where they should be, so you won’t need those plates again.</p><p>Push the wall into the machine.</p>`},
  btn(){return [asmBtn(this,'Push it in'),this.restBtn()]},enter(){this.part('push1')}},

// one rod is moved by hand: its twelve levers swing, and every pulley turns the movement into movement × number
wall1t:{ex:['pulley','row'],low:1,step:4,view:'wall1c',back:'wall1c',title:'What the first wall does',
  rng:{l:'Steel rod',say:'Movement of the first steel rod',when(){return this.ph>0},get(){return (this.rd+1)/2},set(v){this.rd=Math.round((v*2-1)*100)/100;this.need=true;this.snd.crank()},key(d){this.rd=clamp(this.rd+d*.05,-1,1);this.need=true;this.snd.crank()},out(){return sg(this.rd)}},
  text(){const x=this.tour?'its number':'your number';return this.tall?`<p>Move the first of the eight steel rods, and twelve levers swing with it. Each pulley moves by <b>the rod’s movement × ${x}</b>, and one cord in each row adds up all eight pulleys.</p>`
    :`<p>${this.tour?'Each of these 96 pulleys sits where the training put it, somewhere between −1 and +1 on its lever. ':''}Eight steel rods bring in what the reading head found. Move the first one with the slider, and twelve levers swing with it.</p><p>A pulley far out on its lever moves a lot, and one near the middle hardly moves at all. That’s how a lever multiplies <b>the rod’s movement by ${x}</b>. Then one cord in each row runs over all eight pulleys and adds them up.</p>`},
  btn(){return [{t:this.small?'Continue':'Continue to the second wall',main:1,fn:()=>this.go(this.tour?'wall2t':'set2')},this.tour?this.partsBtn():this.restBtn('set2')]},
  enter(){this.rd=0;this.nh=best([0,1,2,3],h=>this.p1(h,0));this.sim.demo=S=>this.feed(S,[this.rd,0,0,0],[0,0,0,0]);this.need=true},
  leave(){this.run.stop('main');this.sim.demo=null;this.roll(0,1);this.need=true},
  tags(){const h=this.nh,n=this.W.get(`C.pul.${h}.0`),r=this.W.get('C.rod.0'),p=this.p1(h,0),d=this.rd,m=p*d;if(!n||!r||!this.rolled(0))return null;
    return {n:[{k:'r',t:`steel rod: <b>${sg(d)}</b>`,p:[r.x,-.02,.85+.27*h+.40-.04*d],d:[64,-44],w:3,must:1},{k:'u',t:`${sg(d)} × ${sg(p)} = <b>${sg(m)}</b>`,p:[n.x,-.06,n.z],d:[-64,34],w:3,red:1,r:15,must:1},{k:'c',t:'cord of this row',p:[-2.84+.297*2+.02,-.06,.85+.27*h+.132],d:[70,-26],w:1,big:1}],o:[{p:[n.x,-.06,n.z],r:15,red:1}]}},
  *run(){const me=this;yield this.roll(0);yield .2;if(!me.reduce){me.ph=1;yield tw(1.5,k=>{me.rd=.9*k;me.need=true});yield .3;yield tw(2.2,k=>{me.rd=mix(.9,-.7,k);me.need=true});yield .2}yield tw(1.3,k=>{me.rd=mix(me.reduce?0:-.7,.8,k);me.need=true});me.rd=.8;me.ph=1}},

set2:{ex:['score'],low:1,step:4,view:'bench2',part:'set2',title:'Part 3 of 4: the second wall',drag:'Drag the ladder along',
  text(){return `<p>The second wall works the same way, with twelve pulleys for each of the 24 words. This ladder also has a thirteenth pin, which sets how high the word’s rod stands before anything moves it.</p>`},
  btn(){return [asmBtn(this,'Set the pulleys'),this.restBtn()]},enter(){this.part('set2')},*run(){if(!this.rolled(0)){yield .5;yield this.roll(0)}}},
push2:{ex:['score'],low:1,step:4,view:'push2v',part:'push2',title:'Part 3 of 4: the second wall',drag:'Push the wall in',
  text(){return `<p>That’s all 288 pulleys and 24 rods. Push this wall in as well.</p>`},
  btn(){return [asmBtn(this,'Push it in'),this.restBtn()]},enter(){this.part('push2')}},

// the card of the lesson once more: both walls move, and the rod of one word comes out on top
wall2t:{ex:['score','softmax'],low:1,step:4,view:'walls',back:'tops',title(){return this.ph<1?'Both walls at work':'The tallest rod wins'},
  text(){const t=w(this.card.t),b=this.top2,g=this.g0;const no=this.tall?'':this.short?'<p>There’s no list of facts in here. All it knows is in its pulleys and steps.</p>':'<p>There’s no list of facts anywhere in here. All the machine knows is in how far out the pulleys sit and how high the steps on the tablets are.</p>',walls=this.short?'The first wall turns what it read into twelve movements, and the second wall turns those into a score for every word. The higher a word scores, the higher its rod goes.':'The first wall turns those eight movements into twelve new ones, and the second wall turns the twelve into a score for each of the 24 words. The higher a word scores, the higher its rod goes.';
   if(this.tour)return this.ph<1?`<p>The machine has read ${this.tall?`${w(0)} ${w(1)} ${w(this.lastNoun)} ${w(this.lastAdj)} ?`:'the question'} and the start of the answer${this.tall?'.':', and the result comes in on eight rods.'} ${walls}</p>`
    :`<p>The rod of ${w(b[0])} is the tallest, so ${w(b[0])} comes next. The machine writes its whole answer like this, one word at a time.</p>${no}`;
   return this.ph<1?`<p>The machine is reading the card from your lesson${this.tall?'.':', and the result comes in on eight rods.'} ${walls}</p>`
    :`<p>The rod of ${w(b[0])} is the tallest, so ${w(b[0])} comes next${b[0]===this.card.t?', just as your board says':`. Your board says ${t}, but the model wasn’t trained long enough to learn that`}.${g!=null&&g!==b[0]?` (Before the training, it would have said ${this.the(g)}.)`:''}</p>${no}`},
  fig(){const c=this.card.ctx;return this.tall?this.ph?{c:'sent',h:'…&nbsp;'+tiles(c.slice(-3),'dim')+tiles([this.top2[0]],'hi')}:null:{c:'sent',h:tiles(c,'dim')+(this.ph?tiles([this.top2[0]],'hi'):'<i class="wd cov">?</i>')}},
  btn(){return [this.tour?{t:'Take the parts out',main:1,fn:()=>this.go('out')}:{t:this.small?'Continue':'Continue to the keyboard',main:1,fn:()=>this.go('keys')},this.ph?{t:'Show it again',fn:()=>this.go('wall2t')}:null,this.tour&&!this.tall?this.partsBtn():null]},
  enter(){const s=this.sim,c=this.card||(this.card=this.first()),R=this.T.read(c.ctx,c.t),L=R.L.map((l,i)=>[l,i]).sort((a,b)=>b[0]-a[0]);this.card2=R;this.top2=[L[0][1],L[1][1]];this.k2=0;s.T=0;const u=Array.from(R.u);s.demo=S=>{const k=this.k2;this.feed(S,[0,1,2,3].map(i=>u[i]*k),[4,5,6,7].map(i=>mix(-1,u[i],k)))};this.need=true},
  leave(){this.run.stop('main');this.sim.demo=null;this.sim.T=1.2;this.roll(1,1);this.need=true},
  tags(){if(!this.rolled(1))return null;const S=this.ST;if(!S)return null;if(this.ph<1)return this.view==='walls'?{n:[{k:'1',t:'first wall',p:[-2.0,-.1,3.95],d:[-50,-46],w:2},{k:'2',t:'second wall',p:[3.3,-.1,3.2],d:[60,-40],w:2},{k:'r',t:'rods of the 24 words',p:[-.05+.22*4,-.12,4.16+S.rod[4]],d:[-36,-74],w:3}]}:null;
    const c=this.card2.chance,z=v=>[-.05+.22*v,-.12,4.155+S.rod[v]],[a,b]=this.top2,s=a<b?-1:1;return {n:[{k:'a',t:`<b class="w">${V[a]}</b> ${pct(c[a])}`,p:z(a),d:[s*40,-34],w:3,red:1,must:1},{k:'b',t:`<b class="w">${V[b]}</b> ${pct(c[b])}`,p:z(b),d:[-s*44,-40],w:2}]}},
  *run(){const me=this;yield this.roll(1);yield .3;yield tw(me.reduce?.1:3.6,k=>{me.k2=k;me.need=true});me.k2=1;me.snd.rods();yield .5;me.look('tops',1700);yield me.reduce?.1:1.5;me.ph=1}},

keys:{ex:['loop'],low:1,step:4,view:'keysv',part:'keys',title:'Part 4 of 4: the keyboard',drag:'Push the keyboard in',
  text(){return `<p>Last comes the keyboard, with one key for each of the 24 words. There are no trained numbers in it. It’s just how your question gets into the machine.</p>`},
  btn(){return [asmBtn(this,'Push it in'),this.restBtn()]},enter(){this.part('keys')},*run(){if(!this.rolled(1)){yield .3;yield this.roll(1)}}},

ready:{ex:['loop'],low:1,step:4,view:'whole',title:'Your machine is finished',
  text(){const T=this.T;return `<p>${T.known<56?`It’s running on your numbers from the moment you stopped the training, when ${T.known===0?'none':T.known} of its 56 answers ${T.known===1?'was':'were'} right, so expect mistakes.`:'Everything it knows is in the 732 numbers you trained.'} You can ask it things now, and it will answer one word at a time.</p>`},
  btn(){return [{t:'Ask it something',main:1,fn:()=>this.toMachine()}]},
  tags(){return this.view==='whole'?{n:[{k:'r',t:'312 numbers',p:[1.3,.05,5.0],d:[-60,-34],w:3},{k:'1',t:'108 numbers',p:[-2.0,-.1,3.6],d:[-60,-46],w:3},{k:'2',t:'312 numbers',p:[4.6,-.1,3.4],d:[60,-20],w:3}]}:null},
  enter(){this.snd.done();this.asm.free();this.save()}}});

/* ------------------------------------------------------------------ what the scenes need */
Object.assign(Visit.prototype,{
  pA(r,v=this.cw){return this.T.p[A.par(v,r)]},                              // number of screw r of a word in the first bank
  p1(h,i){return i<8?this.T.p[OFF.W1+h*8+i]:this.T.p[OFF.b+h]},              // first wall: row h, lever i
  // the first stack: cut, brought forward, turned upright
  cutFirst(){this.onGesture();this.ph=1;const me=this,c=this.cutter;this.run.start(function*(){yield .35;c.speed=11;yield* c.word(me.cw,7.0);c.speed=0;me.first1=true;me.look('follow',1800);yield* c.show(me.cw);yield .35;me.ph=2;me.need=true}(),'main');this.draw(true)},
  cutAll(){this.fast(()=>this.run.finish('main'));this.need=true;this.draw(true)},
  // on request the machinery does everything that is left, without the demonstrations
  restBtn(next){return this.auto?null:{t:'Do the rest for me',link:1,fn:()=>{this.onGesture();this.auto=true;this.asm.pace=1.6;this.snd.key();if(next)this.go(next);else{this.asm.cur.goal=1;if(this.view==='stop1')this.look('bench1',1100);this.draw()}}}},
  // the walls as they stand when the rods from the reading head have moved by x and r
  feed(S,x,r){const M=this.sim.M,o=M.mlp(x,r,S.P.W1,S.P.W2);S.x=x;S.r=r;S.u=o.u;S.z=o.z;S.y=o.y;S.L=o.L;S.rod=o.L.map((l,v)=>.08*l+C.GUM*S.T*S.g[v]);S.bail=Math.max(S.bailCam,Math.max(...S.rod)-.004);S.press=S.rod.map(e=>Math.max(0,e-S.bail));this.ST=S},
  rolled(q){return this.roll_[q]===2},
  // a setting bench that has done its work rolls out of the hall, the first to the left, the second to the right. now: it is gone at once
  roll(q,now){const me=this;if(this.roll_[q]===2)return ()=>true;if(now){this.roll_[q]=2;this.asm&&this.asm.roll(q,2);return ()=>true}if(!this.roll_[q])this.snd.roll(3.2,[q?5:-3,-2,.4]);this.roll_[q]=1;return tw(2.6,(k,r)=>{me.asm&&me.asm.roll(q,r<1?k:2);if(r>=1)me.roll_[q]=2},easeIn)},
  asmEvent(k,a,b){const s=this.snd;if(k==='set'){const W=BENCH.walls[a];s.pins([W.xs[b],-2,1.8])}
    if(k==='home'){s.home({rack:[2.4,0,4.9],push1:[-1.6,0,2],push2:[2.5,0,2],keys:[2.5,-.7,.6]}[a]||[0,-2,1]);const next={rack:this.auto||this.toured?'set1':'rackt',set1:'push1',push1:this.auto||this.toured?'set2':'wall1t',set2:'push2',push2:this.auto?'keys':'wall2t',keys:'ready'}[a],me=this;this.jolt=a.startsWith('set')?0:1;this.run.start(function*(){yield a.startsWith('set')?.5:1.0;if(me.sc.part===a)me.go(next)}(),'next')}},
  part(id){this.asm.go(id);this.vx=null;if(this.auto)this.asm.cur.goal=1}});
}
