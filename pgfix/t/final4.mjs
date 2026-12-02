import {browser,open,OUT} from './lib.mjs';
const b=await browser();
const st=p=>p.evaluate(()=>({cur:AM.cur,cyc:AM.sim.cyc,t:+AM.sim.t.toFixed(1),run:AM.sim.running,done:AM.sim.done,fol:document.querySelector('#follow').getAttribute('aria-pressed'),foc:document.activeElement.id||document.activeElement.tagName,tab:(document.querySelector('.bay.show')||{}).id,lab:document.querySelector('#label').innerText.replace(/\n+/g,' | ').slice(0,60)}));
// phone: a finger on the crank at the end, and another tab open at the end
{const H=await open(b,{w:390,h:844,touch:true,mobile:true,q:0,reduce:false}),{p}=H;await p.tap('#go');await p.evaluate(()=>{AM.until(()=>AM.sim.cyc===12&&AM.sim.t>23,400,1/30,true);AM.sim.running=false;AM.sim.w=0;AM.sim.hand=true;AM.sim.pending=2;AM.skip(1.5)});console.log('end under a hand',JSON.stringify(await st(p)));
 await p.evaluate(()=>{AM.sim.hand=false;AM.skip(4)});console.log('hand lifted',JSON.stringify(await st(p)));
 await p.tap('#go');await p.waitForTimeout(200);await p.evaluate(()=>AM.skip(2));await p.waitForTimeout(400);await p.evaluate(()=>{AM.until(()=>AM.sim.cyc===12&&AM.sim.t>20,400,1/30,true)});await p.tap('#tabs [data-bay=teabay],#tabs [data-bay]:nth-child(3)');await p.evaluate(()=>{AM.until(()=>AM.sim.done,400,1/30,true);AM.skip(4)});console.log('end in the third tab',JSON.stringify(await st(p)));
 console.log('errors',H.errs.length,H.el());await H.close()}
await b.close();
