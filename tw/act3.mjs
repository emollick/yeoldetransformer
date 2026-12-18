import {b,ctx,p,ev,shot,btn,st,say,ok,load,errors} from './act.mjs';
// 1 the connection breaks while the machine is being fetched
let cut=true;await ctx.route(/data\/(B|F|M)\.wasm/,r=>cut?r.abort():r.fallback());
await load();await ev(()=>AM.skip(4));
await ev(()=>{const v=AM.visit;v.knows=true;v.go('facts');AM.skip(.2);v.go('cards');AM.skip(.2);v.go('guess');AM.skip(.2);v.go('loss');AM.skip(.2);v.go('corr');AM.skip(.2);v.go('turn');AM.skip(.2);v.go('run');AM.skip(3);v.speed=4;AM.until(()=>v.id==='trained',80,1/30,true);v.speed=1;v.go('cut1');AM.skip(.2);v.go('cut2');AM.skip(.2);v.run.finish('main');AM.skip(.5)});
await btn('Open the curtain');await ev(()=>AM.skip(1));await say('curtain, still waiting');
await p.waitForFunction('AM.visit.machine.failed',null,{timeout:60000});await ev(()=>AM.skip(.3));await say('failed');console.log('  ',await ev(()=>document.querySelector('#gx').textContent));
cut=false;await btn('Try again');await p.waitForFunction('AM.visit.machine.ready',null,{timeout:120000});await ev(()=>AM.skip(9));await say('after trying again');ok(await ev(()=>['A','B','C','D','E','Er','Ek','Et','F'].every(s=>AM.W.stations.has(s))),'all stations are there');
await btn('Put it together');await ev(()=>AM.skip(2));await p.locator('#gb button',{hasText:'Do the rest for me'}).click();let t=await ev(()=>AM.until(()=>AM.visit.id==='ready',120));console.log('  everything done by the machinery in',t.toFixed(1),'s');await ev(()=>AM.skip(4));await say('ready');
const kept=await ev(()=>Array.from(AM.visit.T.p));
await btn('Ask it something');await p.waitForFunction('AM.mode==="ask"');await p.waitForTimeout(900);await shot('ask1');
// 2 back to the bench, a second model
await p.locator('#again').click();await p.waitForFunction('AM.mode==="works"');await p.waitForTimeout(900);await ev(()=>AM.skip(3));await say('second training');await shot('again');
ok(await ev(k=>AM.visit.T.p.some((x,i)=>Math.abs(x-k[i])>.05),kept),'the second model starts from other numbers');ok(await ev(()=>AM.visit.S.curt===0&&['A','B','C','D','F','E'].every(k=>AM.W.gone.has(k))),'curtain closed, machine hidden');
await ev(()=>{const v=AM.visit;v.shuffle();AM.skip(2);v.go('cards');AM.skip(7);v.go('guess');AM.skip(5);v.go('loss');AM.skip(6);v.go('corr');AM.skip(3);v.go('turn');AM.skip(5);v.go('run');AM.skip(3);v.speed=4;AM.until(()=>v.id==='trained',80,1/30,true);v.speed=1;AM.skip(2)});await say('second trained');await shot('again_trained');
await ev(()=>{const v=AM.visit;v.go('cut1');AM.skip(6);v.go('cut2');AM.skip(4)});await shot('again_cut');await ev(()=>{const v=AM.visit;v.run.finish('main');AM.skip(.5);v.go('curtain');AM.skip(9)});await shot('again_curtain');await ev(()=>{const v=AM.visit;v.go('rack');AM.skip(2)});await shot('again_rack');
await p.locator('#gb button',{hasText:'Do the rest for me'}).click();await ev(()=>AM.until(()=>AM.visit.id==='ready',120));await ev(()=>AM.skip(4));await say('second ready');const p2=await ev(()=>Array.from(AM.visit.T.p));
await btn('Ask it something');await p.waitForFunction('AM.mode==="ask"');await p.waitForTimeout(900);await shot('ask2');console.log('  ',await ev(()=>document.querySelector('#sub').textContent));
// 3 reload: the machine of last time
await load();await ev(()=>AM.skip(3));await say('after reloading');await btn('Use the machine I trained last time');await ev(()=>AM.skip(1));await say('recall');await p.waitForFunction('AM.visit.machine.ready',null,{timeout:120000});await ev(()=>AM.skip(1));await shot('recall');await ev(()=>AM.skip(4));await p.waitForFunction('AM.mode==="ask"');await p.waitForTimeout(900);await ev(()=>AM.skip(2));await shot('recalled');
const p3=await ev(()=>Array.from(AM.visit.T.p));ok(Math.max(...p3.map((x,i)=>Math.abs(x-p2[i])))<1e-4,'the same numbers as before');console.log('  ',await ev(()=>document.querySelector('#sub').textContent));
console.log('errors',errors());await b.close();
