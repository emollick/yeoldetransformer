// story.js: what is happening now, in words and true numbers, and where to stand to see it.
import {VOC} from './sim.js';
import {C,XV,CH,gumbelCam,ramp} from '../kin/core.js';
import * as SE from '../kin/st_E.js';
// what the magazines' own kinematics say: travel of the chosen word's wire, lift of the griffe, when the tablet trips the bell's hammer
const ask=(f,d)=>{try{const v=f();return Number.isFinite(v)?v:d}catch(_){return d}};
const wireOf=S=>ask(()=>SE.gateWire(S,S.M),null),liftOf=S=>ask(()=>SE.griffe(S.t)*SE.G.gr.lift,null),pullMax=ask(()=>SE.G.sel.dy,.011),keyMax=ask(()=>SE.G.key.throw,.022);
const bells=new WeakMap();
export function bellAt(S){let e=bells.get(S.P);if(!e||e.c!==S.choice){e={c:S.choice,b:ask(()=>SE.tripTime(S,S.M)+.075,S.arrive-.02)};bells.set(S.P,e)}return e.b}
const f2=x=>(x<-.004?'−':x>.004?'+':'')+Math.abs(x).toFixed(2),u2=x=>Math.abs(x).toFixed(2),B=s=>`<b>${s}</b>`,EM=w=>`<em>${w}</em>`,SIGN={'.':'the full stop','?':'the question mark','!':'the exclamation mark'},E=w=>SIGN[w]||EM(w);
export const spoken=w=>SIGN[w]||w;
const tidy=h=>h.replace(/(^|[.:] )the (full stop|question mark|exclamation mark)/g,(m,a,b)=>a===': '?m:a+'The '+b);
const mm=x=>(x<-.0005?'−':'')+Math.abs(x*1000).toFixed(0)+' mm';
const list=(a,g=f2)=>a.map(x=>B(g(x))).join(' ');
export const CH_NAMES=['vermilion','orange','rose','saffron','cobalt','teal','violet','green'];
const ord=n=>['first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth','thirteenth','fourteenth','fifteenth','sixteenth'][n]||n+1;
/* ------------------------------------------------------------------ views. w,h: metres to fit in the free part of the picture; a: azimuth (0 = front), e: elevation */
const T=Math.PI/180;
export const VIEWS={
  whole:{n:'The whole machine',x:.15,y:0,z:2.5,w:13.4,h:5.45,a:0,e:4*T},
  tall:{x:-.3,y:0,z:2.5,w:13.4,h:5.6,a:-25*T,e:5*T},
  keys:{n:'Keyboard',x:2.48,y:-.7,z:.6,w:5.7,h:1.5,a:-9*T,e:26*T},
  chain:{n:'Chain',x:-2.2,y:.15,z:4.1,w:6.2,h:2.4,a:-20*T,e:6*T},
  carousel:{n:'Carousel',x:-5.25,y:.15,z:1.2,w:2.5,h:1.9,a:-12*T,e:27*T},
  head:{n:'Reading head',x:-4.56,y:-.15,z:1.37,w:.72,h:.6,a:4*T,e:15*T},
  match:{n:'Match',x:-3.62,y:-.6,z:1.42,w:1.15,h:.95,a:16*T,e:12*T},
  cam:{n:'Snail cam',x:-3.72,y:-.2,z:2.28,w:1.25,h:.72,a:-10*T,e:9*T},
  integ:{n:'Integrators',x:-3.6,y:-.35,z:.46,w:1.02,h:.74,a:-10*T,e:16*T},
  wall1:{n:'First wall',x:-1.75,y:0,z:2.35,w:2.9,h:3.6,a:-8*T,e:3*T},
  wall2:{n:'Second wall',x:2.45,y:0,z:2.4,w:5.5,h:3.7,a:8*T,e:3*T},
  bail:{n:'Bail',x:2.45,y:0,z:4.28,w:5.4,h:1.5,a:0,e:4*T},
  tea:{n:'Tea',x:-2.15,y:-1.6,z:.84,w:.62,h:.46,a:-10*T,e:20*T},
  drive:{n:'Drive',x:5.75,y:0,z:1.36,w:1.7,h:2.62,a:22*T,e:7*T},
  // only when following the cause
  key1:{x:0,y:-.72,z:.6,w:1.15,h:.8,a:-14*T,e:30*T},
  under:{x:-4.575,y:-.15,z:1.155,w:.3,h:.2,dmax:.56,a:168*T,e:10*T},
  gate:{x:0,y:.12,z:4.78,w:1.1,h:.75,a:-18*T,e:9*T},
  ride:{x:0,y:.15,z:4.5,w:1.5,h:1.05,a:-12*T,e:7*T},
  load:{x:-4.515,y:.15,z:1.42,w:.85,h:.78,a:-62*T,e:19*T},
  bailat:{x:0,y:-.05,z:4.3,w:2.2,h:1.1,a:-6*T,e:5*T},
};
VIEWS.teaend={...VIEWS.tea,n:undefined}; // where a run ends when there is something to say about the tea
export const ORDER=['whole',null,'keys','chain','carousel','head','match','cam','integ','wall1','wall2','bail',null,'tea','drive'];
// centre and size of a view now (some move with the machine)
export function viewNow(name,S,get){const V=VIEWS[name],x=XV(S.choice);
  if(name==='key1')return {...V,x:Math.max(.3,Math.min(4.7,x))};
  if(name==='gate')return {...V,x:Math.max(.2,Math.min(4.8,x))};
  if(name==='bailat'){const m=Math.max(...S.rod),h=Number.isFinite(m)?m:0;return {...V,x:Math.max(.9,Math.min(4.1,x)),z:4.1+h*.6+.05}}
  if(name==='drive'){const W=get&&get('F.W'),t=W&&Number.isFinite(W.z)?W.z+.72:4.5,h=Math.max(2.62,t-.05);return {...V,z:.05+h/2,h}} // the weight, wherever it hangs, and the train it turns
  if(name==='ride'){const p=tabletAt(S,get);return {...V,x:p[0],y:p[1],z:p[2]}}
  return V}
// where the travelling tablet is (world), for riding the chain
export function tabletAt(S,get){
  const v=S.choice,k=(S.P.used[v]||0);const n=get&&get(`E.tab.${v}.${k}`);if(n&&Number.isFinite(n.x))return [n.x,n.y,n.z];
  if(S.phase==='stack')return [XV(v),.15,4.82];if(S.phase==='hook')return [XV(v),.15,4.8-.28*S.fallHook];
  if(S.phase==='ride'){const d=S.chain,L=XV(v)-(CH.xs+CH.Rs);if(d<L)return [XV(v)-d,.15,4.52];return [CH.xs,.15,4.4-Math.max(0,d-L)]}
  if(S.phase==='drop')return [CH.xs,.15,1.65-.4*S.drop];return [-4.515,.15,1.25]}
/* ------------------------------------------------------------------ stages of the cycle */
// reading order: the first 16-n reads find empty slots, then the n words in order
export function stageAt(S){
  const t=S.t,n=S.P.n;
  if(S.forced){if(t<17)return 'enter';if(t<18.15)return 'keys'}
  else{if(t<.42)return 'reset';if(t<1)return 'feel';
    if(t<17){const r=S.read,first=17-n;if(r<first)return 'round';const f=S.readFrac;return f<.44?'turn':f<.52?'head':f<.545?'match':f<.565?'cam':f<.885?'integ':'lift'}
    if(t<17.15)return 'wall1';if(t<18.1)return 'bail';if(t<18.35)return 'gate'}
  if(t<18.35)return 'gate';if(t<18.8)return 'hook';if(t<S.arrive)return 'chain';if(t<22.5)return 'load';if(t<23)return 'seat';return 'step'}
// follow the cause: a plan for each cycle, stretches of ticks with a view and the seconds they should take (at speed 2)
let memo=null;
export function planFor(S,sim){
  const key=sim.version+'|'+sim.cyc+'|'+S.choice;if(memo&&memo.key===key)return memo.list;
  const n=S.P.n,L=[];let t=0;const seg=(b,v,sec)=>{if(b>t+1e-6){L.push({a:t,b,v,sec});t=b}};
  if(S.forced){
    if(sim.cyc===0){seg(17.05,'whole',4.2);seg(18.2,'key1',4);seg(18.8,'gate',3.6);seg(S.arrive,'ride',3.6);seg(22.55,'load',2);seg(23,'load',1.2);seg(24,'carousel',1.5)}
    else{seg(17.05,'carousel',1.3);seg(18.8,'carousel',.7);seg(22.6,'carousel',1.1);seg(24,'carousel',.8)}
  }else{
    const k=sim.cyc-sim.q.length,reads=list=>{ // share out the n word reads, one each, what is left over to the one marked *
      let names=list.map(v=>v.replace('*','')),spare=n-names.length,i=0;while(spare<0){names.splice(Math.max(1,names.length-2),1);spare++}
      for(const raw of list){const v=raw.replace('*','');if(names[i]!==v)continue;i++;const m=1+(raw.endsWith('*')?spare:0);seg(t+m,v,(k===0?6:k===1?4.8:2.5)+(m-1)*(k===1?.9:1.1))}if(t<17)seg(17,list[list.length-1].replace('*',''),1)};
    if(k===0){seg(.42,'under',1);seg(1,'under',5.5);seg(17-n,'carousel',2.6);reads(['head','match*','cam','integ']);seg(17.12,'bailat',.9);seg(18.15,'bailat',3.4);seg(18.8,'gate',3.2);seg(S.arrive,'ride',3.8);seg(23,'load',2.3);seg(24,'carousel',1.5)}
    else if(k===1){seg(1,'under',2.4);seg(17-n,'carousel',1.8);reads(['match*','wall1','wall2']);seg(18.15,'bailat',3.2);seg(18.8,'gate',1.7);seg(S.arrive,'ride',3.4);seg(23,'load',1.9);seg(24,'carousel',1.2)}
    else if(k===2){seg(1,'under',1.6);seg(17-n,'tea',5.5);seg(17,'wall2',4.5);seg(18.3,'bailat',2.8);seg(S.arrive,'ride',3.6);seg(23,'load',1.7);seg(24,'carousel',1.1)}
    else{const alt=k%3;seg(17-n,'carousel',2);seg(17,k===4?'cam':alt===0?'wall2':alt===1?'integ':'wall1',Math.min(4.2,2+n*.25));seg(18.4,'bailat',2.7);seg(S.arrive,'ride',2.4);seg(23,'load',1.2);seg(24,'carousel',.8)}
  }
  memo={key,list:L};return L}
// which view now, and how fast the machine may go (in parts of the speed set): it slows in good time for what comes next, and the camera sets off a little early
const BRAKE=3.2,paceOf=g=>(g.b-g.a)/(g.sec*2);
export function followAt(S,sim,lead=0){const L=planFor(S,sim),sp=Math.max(.05,sim.speed);let i=0;while(i<L.length-1&&S.t>=L[i].b)i++;
  let p=paceOf(L[i]);for(let j=i+1;j<L.length&&j<i+4;j++)p=Math.min(p,paceOf(L[j])+BRAKE*(L[j].a-S.t)/sp);
  if(i>=L.length-2&&!sim.done)p=Math.min(p,(sim.cyc+1<sim.q.length?1.6:.17)+BRAKE*(24-S.t)/sp); // the next turn of the drum starts slowly
  const k=lead>0&&i<L.length-1&&L[i+1].v!==L[i].v&&(L[i].b-S.t)<lead*sp*p?i+1:i;return {v:L[k].v,pace:p}}
/* ------------------------------------------------------------------ captions: {title, sub, html, fig} */
const bar=(label,frac,val,color,mid)=>`<span>${label}</span><span class="tr${mid?' mid':''}"><i style="${mid?(frac>=0?`left:50%;width:${Math.min(50,frac*50)}%`:`right:50%;width:${Math.min(50,-frac*50)}%`):`left:0;width:${Math.min(100,Math.max(0,frac*100))}%`};--c:${color||'var(--blued)'}"></i></span><span class="v">${val}</span>`;
const rows=h=>({cls:'fig rows',html:h});
const top=(S,k=4)=>S.rod.map((r,v)=>[r,v]).sort((a,b)=>b[0]-a[0]).slice(0,k);
const topFig=(S,k=4)=>{const t=top(S,k),lo=-.3,hi=.36;return rows(t.map(([r,v])=>bar(EM(VOC[v]),(r-lo)/(hi-lo),mm(r),v===t[0][1]?'var(--green)':'var(--brass)')).join(''))};
const att=(S,sim)=>{const a=sim.attention(S);return rows(a.map((x,j)=>bar(EM(VOC[S.P.ctx[j]]),x,x<.005?'0.00':u2(x),'var(--brass)')).filter((_,j)=>a[j]>.004||a.length<7).slice(0,7).join(''))};
// other rods tall enough to be pressed as well: D's interlock (a row of slugs behind the laths) lets only one lath move
const tie=S=>{let b=-1;S.press.forEach((p,v)=>{if(p>3e-4&&v!==S.choice&&(b<0||p>S.press[b]))b=v});return b<0?'':` The bail presses the rod of ${E(VOC[b])} too, but a row of slugs lets only one wire move.`};
// what the tablet under the comb scores once its edge has been read (the levers themselves say so only while the comb is down), added up as printed
const misfit=(S,P,rd)=>{const d=rd?P.q.map((e,i)=>e-rd.key[i]):S.dif;return {d,D:d.reduce((a,x)=>a+Math.round(Math.abs(x)*100),0)/100}};
const coarse=(S,st)=>S.forced?(S.t<17?'enter':S.t<18.8?'keys':'chain'):S.t<17?'reading':S.t<18.8?'bail':S.t<23?'chain':'step';
// the answer, held against the cup of tea it was worked out beside
export const moral=sim=>{const a=sim.ctx.slice(sim.q.length).map(v=>VOC[v]).join(' '),on=T=>T<.3?'cold':T<.85?'tepid':'hot',dial=on(sim.T),hot=dial==='hot',was=on(sim.T0)==='hot',gone=sim.T<sim.T0&&dial!==on(sim.T0)?` The tea has gone ${dial}.`:'';
  if(/PERHAPS/.test(a))return gone;
  if(/TEA IS HOT/.test(a))return hot?' The answer says the tea is hot, which is true.':was?' The answer says the tea is hot, which was true when asked.':` The answer says the tea is hot, but the tea is ${dial}.`;
  if(/TEA IS NOT HOT/.test(a))return hot?' The answer says the tea is not hot, but the tea is hot.':' The answer says the tea is not hot, which is now true.';
  return gone};
const said=sim=>sim.ctx.slice(sim.q.length).map(v=>VOC[v]).join(' ').replace(/ ([.!?])/g,'$1');
export function caption(S,sim,view,rate){const c=says(S,sim,view,rate);c.html=tidy(c.html);return c}
function says(S,sim,view,rate){
  const P=S.P,n=P.n,t=S.t,c=VOC[S.choice],last=P.last==null?null:VOC[P.last],st=stageAt(S);
  const rd=S.read>0&&S.read<=17?P.reads[S.read-1]:null,word=rd&&rd.id!=null?VOC[rd.id]:null,slot=rd?rd.j+1:null;
  const fast=sim.running||rate>4.5,key={whole:fast?coarse(S,st):st,ride:'chain',gate:'gate',under:'feel',key1:'keys',bailat:'bail',teaend:'tea',load:st==='seat'?'seat':'load',integ:st==='reset'?'reset':'integ'}[view]||view;
  const ans=n+1-sim.q.length,still=!sim.running; // numbers that change all the time are for reading when it stands still or is turned by hand
  if(sim.done&&(!sim.seen||view==='whole'||view==='carousel'||!ORDER.includes(view)))return {end:true,title:sim.ended!=='stop'?'Finished':ans===1?'A full stop.':said(sim),sub:sim.ended==='stop'?'its answer':sim.ended==='empty'?'a magazine is empty':'the carousel is full',html:sim.ended==='stop'?ans===1?`The answer is only the end word, the full stop, which tripped the brake in turn ${sim.cyc+1}.${moral(sim)}`:`The full stop, the end word, has tripped the brake. The answer has ${ans} words, and ${/^GREAT QUESTION!/.test(said(sim))?'the first three are flattery':`the machine took ${sim.cyc+1} turns`}.${moral(sim)}`:sim.ended==='empty'?`The gate of ${E(c)} opened, but all twelve of its tablets are in the carousel.`:`The context is full: fifteen tablets stand in the carousel, and the sixteenth slot holds the START plate.`};
  switch(key){
  case 'enter':return {title:'Entering the question',sub:`word ${S.cycle+1} of ${sim.q.length}`,html:n===0?`Every word takes one turn of the programme shaft, shown on the Drum scale, even with the carousel empty. Then the keyboard enters ${E(c)}.`:`The machine reads ${n===1?'the one tablet':`the ${n} tablets`} in the carousel and works out a next word as usual. While the question goes in, the keyboard overrules that word: the next word is ${E(c)}.`};
  case 'reading':return {title:'Reading',sub:`answer word ${sim.cyc-sim.q.length+1}`,html:`As the carousel turns, each word gets an attention weight, how much it counts towards the next word: more when its key is close to the query of ${last?E(last):'the newest word'}. Then two walls score all 24 words.`,fig:n?att(S,sim):null};
  case 'reset':return {title:'Back to zero',sub:'clearing the attention result',html:`Hammers push heart-shaped cams to turn the four integrators back to zero: ${list(S.x)}.`};
  case 'feel':if(!last)return {title:'Reading from below',sub:'the START plate',html:'No word has been entered yet, so the START plate stands under the head in place of a newest word. On its bottom edge all seven feelers read '+B('−1.00')+'.'};
    return {title:'Reading from below',sub:`the newest tablet, ${SIGN[last]||last}`,html:`Seven feelers rise under ${E(last)}. Three read its query, ${list(P.q)}, to be compared with every key. Four read its residual, ${list(P.r)}, which steel rods take straight to the first wall.`+(still&&S.clamp>.5&&t<1?' A clamp then holds all seven.':'')};
  case 'round':return {title:'Carousel',sub:`slot ${slot} of 16`,html:slot===16?`Slot 16 holds the START plate, with nothing cut on top. The feelers fall to −3, so the plate adds almost nothing to the attention result.`:`Slot ${slot} is empty. The feelers fall to −3, far from any query number, so the slot adds almost nothing to the attention result. ${n} of 15 slots ${n===1?'is':'are'} taken.`};
  case 'turn':case 'step':case 'carousel':{
    if(sim.turn<.001)return {title:'Carousel',sub:'the context: the words so far',html:'The carousel is empty except for the START plate in slot 16. Each word of the question, and then of the answer, will stand here on a tablet.'};
    if(S.forced)return {title:'Carousel',sub:`entering the question: word ${S.cycle+1} of ${sim.q.length}`,html:t>17.1&&t<23?`The rod of ${E(VOC[top(S,1)[0][1]])} stands tallest; the keyboard enters ${E(c)} regardless.`:`${E(c)} is ${t<23?'next':'in'}. Each word of the question takes a whole turn of the programme shaft: the machine works out a word as usual, and the keyboard overrules that word.`};
    const h=((Math.round(S.h)%16)+16)%16,w=h<n?VOC[P.ctx[h]]:(h===n&&S.phase==='slot'?c:null);
    return {title:'Carousel',sub:'the context: the words so far',html:key==='carousel'||key==='step'?!still?st==='step'?`One more step brings ${E(c)} round to the reading head as the newest word.`:`The carousel is the only record of the words so far, so every tablet passes the reading head again for each new word. The head is now at ${w?E(w):h===15?'the START plate':'an empty slot'}.`:`${st==='step'?`One more step brings ${E(c)} round to the reading head as the newest word. `:'The carousel is the only record of the words so far, so every tablet passes the reading head again for each new word. '}${n+(S.phase==='slot'?1:0)} of 15 slots ${n+(S.phase==='slot'?1:0)===1?'is':'are'} taken; ${w?`${E(w)} is`:h===15?'the START plate is':'an empty slot is'} under the head.`:`The carousel steps one slot per tick and brings ${E(word)}, in slot ${slot}, under the head.`,fig:n?att(S,sim):null}}
  case 'head':case 'lift':if(!rd)return {title:'Reading head',sub:'a word as numbers',html:'Each tablet holds its word’s embedding: 13 learned numbers, cut as notch depths of 25 mm per unit. Seven feelers rise under the newest tablet; then six drop onto each tablet’s top edge.'};
    if(!word)return {title:'Reading head',sub:slot===16?'slot 16, the START plate':`slot ${slot}, empty`,html:`The feelers drop and find ${slot===16?'nothing cut on the START plate':'no tablet'}. They stop at their lowest point, ${B('−3')}.`};
    return {title:'Reading head',sub:`${SIGN[word]||word}’s top edge`,html:S.comb>1.2?S.readFrac>.5?`The feelers are up. ${E(word)}, slot ${slot}, was the last to be read.`:`Next under the feelers is ${E(word)}, in slot ${slot}.`:`Key ${list(S.fK)} and position number ${B(f2(S.fP))} are compared with the query. The value ${list(S.fV)} is weighted and added to the attention result.`};
  case 'match':{if(!last)return {title:'Match',sub:'attention: query against key',html:'Three levers measure how far each word’s key is from the newest word’s query, and one cord adds up the differences: the mismatch. The smaller the mismatch, the more the word counts.'};const {d,D}=misfit(S,P,rd);
    return {title:'Match',sub:'attention: query against key',html:`Three levers measure how far query and key lie apart; one cord adds the three: ${d.map(x=>B(u2(x))).join(' + ')} = ${B(u2(D))}, the mismatch.${word?rd.j===n-1?` Key and query both come from the newest tablet, ${E(word)}.`:` The key is from ${E(word)}, the query from ${E(last)}.`:''}`,fig:rows(d.map((x,i)=>bar(['q₁','q₂','q₃'][i]?`<span>${f2(S.q[i])}</span>`:'',Math.min(1,Math.abs(x)/3),u2(x),'var(--blued)')).join(''))}}
  case 'cam':return {title:'Snail cam',sub:'attention: from mismatch to weight',html:rd?`The cam sets the attention weight, how much the word counts: 1 for a perfect match, cut to about a twelfth by each unit of mismatch. A mismatch of ${B(u2(misfit(S,P,rd).D))} gives ${word?E(word):slot===16?'the START plate':'the empty slot'} a weight of ${B(rd.a.toFixed(3))}.`:`The cam sets the attention weight: 1 for a perfect match, cut to about a twelfth by each unit of mismatch. With the feelers up, the cord’s reading of ${B(u2(S.D))} is no word’s mismatch.`,fig:n?att(S,sim):null};
  case 'integ':return {title:'Integrators',sub:'attention: adding up weight × value',html:word?`${E(word)}’s attention weight is ${B(u2(rd.a))}. Four integrators, wheels rolling on turning discs, add weight × value to the attention result for the first wall.`:'Wheels rolling on turning discs add up weight × value over all 16 slots: the attention result.',fig:rows(S.x.map((x,i)=>bar(`<span style="color:var(--s${i})">${CH_NAMES[i]}</span>`,x,f2(x),`var(--s${i})`,true)).join(''))};
  case 'wall1':{let b=0;S.y.forEach((y,i)=>{if(y>S.y[b])b=i});const on=S.y.filter(y=>y>.005).length;
    return {title:'First wall',sub:'the hidden layer: 96 pulleys, 12 rows',html:`A pulley moves by its steel rod’s travel times its learned position. A row’s cord adds up the eight movements; the row’s dial adds a mark, the bias. Its catch passes half of what is above zero, up to 1.1${still?`: ${on?`${on} of 12 rows ${on===1?'has':'have'} an output; the ${ord(b)} has most, ${B(u2(S.y[b]))}.`:'no row has an output.'}`:'.'}`,fig:{cls:'fig cols',html:S.y.map(y=>`<span><i style="height:${Math.min(100,y/1.1*100)}%"></i></span>`).join('')}}}
  case 'wall2':{const k=top(S,2);return {title:'Second wall',sub:'the output layer: 288 pulleys',html:`Each word’s cord adds a pull from every first-wall row and lifts the word’s rod to its score. With any jog from the noise cams, ${E(VOC[k[0][1]])}’s rod is tallest, ${B(mm(k[0][0]-k[1][0]))} above ${E(VOC[k[1][1]])}’s.`,fig:topFig(S)}}
  case 'bail':{const k=top(S,2);return {title:'Bail',sub:'choosing: the tallest rod wins',html:S.forced?`The keyboard enters each word of the question, so the bail stays up. The rod of ${E(VOC[k[0][1]])} is now the tallest.`:t<17.1?`The bail, a bar across all 24 rods, is up while they move. So far the rod of ${E(VOC[k[0][1]])} is tallest.`:t>18.9||t>18.4&&S.press[S.choice]<.0005?`The bail goes back up. The rod of ${E(c)} stood tallest.`:t>18.005?(wireOf(S)>3e-4?`The flap on the bail has pushed the plunger of ${E(c)}, the rod that was pressed, and pulls its wire ${B(mm(wireOf(S)))}. A row of slugs now locks the other 23 wires.`:`A trip bar swings the flap on the bail towards the plunger of ${E(c)}, the rod the bail has pressed.`):S.bail>S.bailCam+1e-4?`The bail has stopped on the rod of ${E(c)}${S.press.filter(p=>p>.0003).length<2?' alone':''} and presses it down ${B(mm(S.press[S.choice]))}.${tie(S)}`:`The bail comes down, ${B(mm(Math.max(0,S.bail-Math.max(...S.rod))))} to go. The rod it touches first, the tallest, gives the chosen word.`,fig:topFig(S)}}
  case 'keys':return S.forced?{title:'Keyboard',sub:`word ${S.cycle+1} of ${sim.q.length}`,html:t<(still?17.3:17.05)?`The buttons, one for each of the 24 words, enter the question one word per turn: the next word is ${E(c)}. The bail picks the answer’s words.`:`The button of ${E(c)} is now ${B(mm(S.key*keyMax))} down. Its wire swings the jack of that word’s magazine over the lifting bar.`}:{title:'Keyboard',sub:'for the question only',html:'There is one button for each of the 24 words, used only to enter the question. For the answer, the bail picks the tallest rod for each word.'};
  case 'gate':case 'hook':return {title:'Magazine',sub:`twelve tablets of each word`,html:!still?`The lifting bar draws one peg of the 24, that of ${E(c)}, and a tablet drops onto the hook below.`:t>=18.7?`A tablet of ${E(c)} dropped onto the chain to ride to the carousel.`:t>=18.35?`The peg is out, and a tablet of ${E(c)} drops onto the hook below.`:t>18.2&&liftOf(S)!=null?`The lifting bar, along all 24 magazines, ${liftOf(S)<6e-4?'begins to rise':`has risen ${B(mm(liftOf(S)))}`}. Only the jack of ${E(c)} stands over it, so only that peg is drawn.`:S.forced&&t>17.9?`A peg through a hole holds the front tablet of every magazine. The jack of ${E(c)} now stands over the lifting bar, which is about to rise.`:wireOf(S)>3e-4?`The wire of ${E(c)} is pulled ${B(mm(wireOf(S)))} of ${mm(pullMax)} and swings its magazine’s jack over the lifting bar.`:`A peg through a hole holds the front tablet of every magazine until its jack is swung over the lifting bar.`};
  case 'chain':return {title:'Chain',sub:S.forced?'58 hooks go by for each word':'the word joins the context',html:S.phase==='ride'?`${E(c)} rides ${B(S.chain.toFixed(2)+' m')} of ${B(S.dist.toFixed(2)+' m')} to the carousel.`:t>=18.8&&S.chain<C.CHAIN-1e-4?`The chain runs on: ${B(S.chain.toFixed(2)+' m')} of ${B(C.CHAIN.toFixed(2)+' m')}.`:t>18.8?`The chain has run ${B(C.CHAIN.toFixed(2)+' m')} and stands with a hook under every magazine again.`:`The chain stands with a hook under every magazine. It carries each chosen word to the carousel, where the word joins the context.`};
  case 'load':case 'seat':if(!still&&t>=18.8)return {title:'Loading',sub:`slot ${S.slotN+1}`,html:`${E(c)} drops into slot ${S.slotN+1}, trips the bell and is pushed home.`};
    return {title:'Loading',sub:`slot ${S.slotN+1}`,html:key==='seat'?`The pusher seats ${E(c)} at the right height for the feelers.`:(t<18.8?`Slot ${S.slotN+1} stands empty under the chute.`:S.phase==='slot'?`${E(c)} is in slot ${S.slotN+1}.`:t>=bellAt(S)-.05||S.phase==='drop'?`${E(c)} comes off the chain and drops into slot ${S.slotN+1}.`:`${E(c)} is coming down to slot ${S.slotN+1}.`)+(t>=bellAt(S)&&t<bellAt(S)+.6?' It has tripped the bell.':'')};
  case 'tea':{const g=S.rod.map((r,v)=>C.GUM*(S.T??P.T)*S.g[v]),sp=Math.max(...g)-Math.min(...g);return {title:'Tea',sub:'temperature, as in chat programs',html:P.T<.02?'The tea is cold, so the temperature is about 0 and the noise cams hardly jog the rods. The same question always gets the same answer.':`The thermometer moves a rail that sets how far 24 noise cams jog the rods. At temperature ${B(P.T.toFixed(2))} the jogs differ by up to ${B(mm(sp))}, so a word with a lower score can win.${still?' A chat program also draws each word at random, with better chances for higher scores.':''} The tea cools as the machine answers.`}}
  case 'drive':return {title:'Drive',sub:'one turn of the main shaft is one tick',html:`A falling weight turns everything. ${B('24')} turns of the main shaft make one turn of the programme shaft, shown on the Drum scale, and one word. At tick ${B(t.toFixed(1))} of turn ${B(String(S.cycle+1))}, the read shaft has made ${B(S.revs.toFixed(1))} turns, one per carousel step.`};
  }
  return {title:'The Answering Machine',sub:'',html:''};
}
