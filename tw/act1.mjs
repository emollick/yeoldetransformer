import {b,p,ev,shot,btn,st,say,ok,load,errors,H} from './act.mjs';
const txt=s=>ev(s=>{const e=document.querySelector(s);return e.hidden?'(hidden)':e.textContent},s);
await load();await ev(()=>AM.skip(4));await say('intro');
await btn('See what the screws are for');await ev(()=>AM.skip(3));await say('tabs');await btn('Skip to the facts');await ev(()=>AM.skip(3));await say('facts');
// a block: hover and click
const at=k=>ev(k=>{const v=AM.visit;return import('./js/bench.js').then(m=>v.px(m.factPoint(k)))},k);
const f0=await ev(()=>AM.visit.facts.join(''));const q=await at(10);
await p.mouse.move(q[0]-40,q[1]);await p.mouse.move(q[0],q[1]);await ev(()=>AM.skip(.2));
ok(await ev(()=>AM.visit.lit)===10,'hover marks block 10');console.log('  tag:',await txt('#tag'));
await p.mouse.down();await p.mouse.up();await ev(()=>AM.skip(.6));const f1=await ev(()=>AM.visit.facts.join(''));ok(f0!==f1&&f0[10]!==f1[10],'a click changes the block '+f0[10]+' -> '+f1[10]);
// a drag turns the view and does not change a block
await p.mouse.move(q[0],q[1]);await p.mouse.down();for(let i=1;i<9;i++)await p.mouse.move(q[0]+i*9,q[1]+i*3);await p.mouse.up();await ev(()=>AM.skip(.6));ok(f1===await ev(()=>AM.visit.facts.join('')),'a drag changes no block');ok(await ev(()=>!document.querySelector('#gk').hidden),'button back to the view is shown');await p.locator('#gk').click();await ev(()=>AM.skip(2));ok(await ev(()=>document.querySelector('#gk').hidden),'and gone after use');
await btn('Put the answers back');await ev(()=>AM.skip(2));ok(f0===await ev(()=>AM.visit.facts.join('')),'answers put back');
await btn('Shuffle the answers');await ev(()=>AM.skip(2));const f2=await ev(()=>AM.visit.facts.join(''));ok(f2!==f0,'shuffled '+f2);ok(await ev(()=>AM.visit.facts.every((f,i)=>((AM.S,AM.visit.S.fact[i]%3)+3)%3===f)),'blocks show the new answers');
await btn('Make the cards');await ev(()=>AM.skip(8));await say('cards');
await btn('Change the facts');await ev(()=>AM.skip(2));await say('facts again');await btn('Make the cards');await ev(()=>AM.skip(8));
// the visitor's own guess
await btn('Look at the first card');await ev(()=>AM.skip(2));await say('own');const ch=await ev(()=>[AM.visit.choice.map(i=>i),AM.visit.card.t]);ok(new Set(ch[0]).size===4,'four different words to choose from: '+ch[0]);ok(ch[0].includes(ch[1]),'the right one is among them');await shot('own');
await btn('PERHAPS');await ev(()=>AM.skip(8));await say('guess');console.log('  ',await txt('#gx'));await btn('Open the flap');await ev(()=>AM.skip(9));await say('loss');console.log('  ',await txt('#gx'),'| label',await txt('#tag2'));
// one screw: dragged, with the keyboard, by the button
await btn('Make the loss smaller');await ev(()=>AM.skip(3));await say('one');console.log('  ',await txt('#tag'),'|',await txt('#tag2'));
const K=await ev(()=>AM.visit.px(AM.visit.headAt(AM.visit.hotNow)));const l0=await ev(()=>AM.visit.r1.loss);
await p.mouse.move(K[0]+2,K[1]);await p.mouse.down();for(let i=1;i<=8;i++){await p.mouse.move(K[0]+2,K[1]-i*7);await ev(()=>AM.skip(.1))}await p.mouse.up();await ev(()=>AM.skip(.4));
const d=await ev(()=>[AM.visit.oneV,AM.visit.r1.loss,AM.visit.all0,AM.visit.all1,AM.visit.user,+document.querySelector('#vr').value]);ok(d[0]>.4&&d[1]<l0-.4,`dragged up: number ${d[0].toFixed(2)}, loss ${l0.toFixed(2)} -> ${d[1].toFixed(2)}, all cards ${d[2].toFixed(2)} -> ${d[3].toFixed(2)}`);ok(!d[4],'the camera stood still');ok(Math.abs(d[5]/500-1-d[0])<.01,'the slider follows');console.log('  ',await txt('#gx'));await shot('one_up');
const K2=await ev(()=>AM.visit.px(AM.visit.headAt(AM.visit.hotNow)));await p.mouse.move(K2[0],K2[1]);await p.mouse.down();for(let i=1;i<=12;i++){await p.mouse.move(K2[0],K2[1]+i*11);await ev(()=>AM.skip(.1))}await p.mouse.up();await ev(()=>AM.skip(.4));console.log('   down:',await ev(()=>AM.visit.oneV.toFixed(2)),await txt('#gx'));
await p.locator('#vr').focus();for(let i=0;i<30;i++)await p.keyboard.press('ArrowRight');await ev(()=>AM.skip(.3));const v2=await ev(()=>AM.visit.oneV);console.log('   keyboard:',v2.toFixed(2));
const num=await ev(()=>[AM.visit.oneV0,708+AM.visit.card.t]);
await btn('Find all the corrections');await ev(()=>AM.skip(5));ok(Math.abs(await ev(i=>AM.visit.T.p[i],num[1])-num[0])<1e-6,'the screw went back to its place');await say('corr');await btn('Turn the screws');await ev(()=>AM.skip(7));await say('turn');console.log('  ',await txt('#gx'));
for(let i=0;i<10;i++){const s=await st();if(/Nudge again with this card \(off\)/.test(s.btn)){console.log('  nudging ends at',s.n,s.title);break}await btn('Nudge again');await ev(()=>AM.skip(7));if(i>7)console.log('  loss',(await ev(()=>[AM.visit.r0.loss,AM.visit.r1.loss])).map(x=>x.toFixed(3)).join(' -> '))}
console.log('  ',await txt('#gx'));
// the whole training: two stops, pause, stopping early
await btn('Train on all');await ev(()=>AM.skip(5));await say('meter');console.log('  ',await txt('#gx'));
await btn('And the number');await ev(()=>AM.skip(3));console.log('  ',await txt('#gt'),'|',await txt('#gx'));await btn('Start the engine');await ev(()=>AM.skip(3));await say('run');
await ev(()=>AM.until(()=>AM.visit.halt,60,1/30,true));await ev(()=>AM.skip(2));await say('first stop');console.log('  ',await txt('#gx'));const h1=await ev(()=>AM.visit.nudges);await ev(()=>AM.skip(3));ok(h1===await ev(()=>AM.visit.nudges),'stands still at '+h1);await btn('Continue');
await ev(()=>AM.until(()=>AM.visit.halt,60,1/30,true));await ev(()=>AM.skip(2));await say('second stop');console.log('  ',await txt('#gx'));await shot('stop2');await btn('Continue');
await ev(()=>AM.until(()=>AM.visit.nudges>=60,60,1/30,true));await ev(()=>AM.skip(.1));await say('going');await btn('Pause');await ev(()=>AM.skip(1));const n0=await ev(()=>AM.visit.nudges);await ev(()=>AM.skip(3));ok(n0===await ev(()=>AM.visit.nudges),'paused at '+n0);await say('paused');await btn('Continue');await ev(()=>AM.skip(2));ok(await ev(()=>AM.visit.nudges)>n0,'goes on');
await btn('Stop training here');await ev(()=>AM.skip(3));await say('stopped');console.log('  ',await txt('#gx'));await shot('stopped');
// look back along the curve with the keyboard
const end=await ev(()=>[AM.visit.nudges,AM.visit.T.known,AM.visit.T.ce]);await p.locator('#vr').focus();await p.keyboard.press('Home');await ev(()=>AM.skip(.5));await say('looking back');console.log('  ',await txt('#gx'));ok(await ev(()=>AM.visit.nudges===AM.visit.k0),'at the start of the training');
await btn('Back to the end');await ev(()=>AM.skip(.5));const e2=await ev(()=>[AM.visit.nudges,AM.visit.T.known,AM.visit.T.ce]);ok(end[0]===e2[0]&&end[1]===e2[1]&&Math.abs(end[2]-e2[2])<1e-4,'back at the end: '+e2);
await btn('Keep training');await ev(()=>AM.skip(6));await say('further');ok(await ev(n=>AM.visit.nudges>n&&!AM.visit.halt,end[0]),'goes on without a stop');
await ev(()=>{AM.visit.speed=4;AM.until(()=>AM.visit.id==='trained',80,1/30,true);AM.visit.speed=1;AM.skip(3)});await say('finished');console.log('  ',await txt('#gx'));await shot('finished');
await ev(()=>{AM.visit.lookAt(40);AM.skip(1)});await say('at nudge 40');const k40=await ev(()=>AM.visit.T.known);await btn('Cut the numbers from this moment');await ev(()=>AM.skip(3));await say('cut1');ok(await ev(k=>AM.visit.T.known===k&&AM.visit.stopped,k40),'the numbers of nudge 40 are cut: '+k40+' right');
console.log('errors',errors());await b.close();
