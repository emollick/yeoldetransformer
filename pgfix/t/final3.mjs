import {browser,open,OUT} from './lib.mjs';
const b=await browser();
const st=p=>p.evaluate(()=>({cur:AM.cur,cyc:AM.sim.cyc,t:+AM.sim.t.toFixed(1),run:AM.sim.running,done:AM.sim.done,fol:document.querySelector('#follow').getAttribute('aria-pressed'),foc:document.activeElement.id||document.activeElement.tagName,tab:(document.querySelector('.bay.show')||{}).id,lab:document.querySelector('#label').innerText.replace(/\n+/g,' | ').slice(0,60)}));
// the end at several speeds
for(const sp of [2,3.2,4.6,8]){const H=await open(b,{w:1280,h:720,q:0,reduce:false}),{p}=H;await p.click('#go');await p.evaluate(sp=>{AM.sim.speed=sp},sp);
  await p.evaluate(()=>{AM.until(()=>AM.sim.done,400,1/30,true);AM.skip(6)});console.log('end at speed',sp,JSON.stringify(await st(p)));
  if(sp===2){ // asked again from the keyboard
    await p.locator('#go').focus();await p.keyboard.press('Enter');await p.waitForTimeout(200);await p.evaluate(()=>AM.skip(3));await p.waitForTimeout(500);await p.evaluate(()=>AM.skip(.5));console.log('keyboard ask again',JSON.stringify(await st(p)));
    await p.keyboard.press('Space');await p.waitForTimeout(300);console.log('then Space: should pause, not ask again',JSON.stringify(await st(p)))}
  console.log('errors',H.errs.length,H.el());await H.close()}
// stepping and cranking with Follow lit
{const H=await open(b,{w:1280,h:720,q:0,reduce:false}),{p}=H;await p.click('#go');await p.evaluate(()=>{AM.until(()=>AM.sim.cyc===0&&AM.sim.t>12.2,60,1/30,true);AM.sim.running=false;AM.sim.w=0;AM.skip(1)});let last='';
 for(let i=0;i<14;i++){await p.evaluate(()=>{AM.sim.step();AM.skip(2.2)});const s=await st(p);if(s.cur!==last){console.log('step',s.cyc,s.t,s.cur);last=s.cur}}
 const box=await p.locator('#crank').boundingBox();const cx=box.x+box.width/2,cy=box.y+box.height/2,R=box.width*.3;await p.mouse.move(cx+R,cy);await p.mouse.down();last='';for(let i=1;i<=24*9;i++){const a=i*Math.PI/12;await p.mouse.move(cx+R*Math.cos(a),cy+R*Math.sin(a));await p.evaluate(()=>AM.skip(.12));const s=await st(p);if(s.cur!==last){console.log('crank',s.cyc,s.t,s.cur);last=s.cur}}await p.mouse.up();
 console.log('after crank',JSON.stringify(await st(p)),'errors',H.errs.length,H.el());await H.close()}
// phone: a finger on the crank at the end, and another tab open at the end
{const H=await open(b,{w:390,h:844,touch:true,mobile:true,q:0,reduce:false}),{p}=H;await p.tap('#go');await p.evaluate(()=>{AM.until(()=>AM.sim.cyc===12&&AM.sim.t>23,400,1/30,true);AM.sim.running=false;AM.sim.w=0;AM.sim.hand=true;AM.sim.pending=2;AM.skip(1.5)});console.log('end under a hand',JSON.stringify(await st(p)));
 await p.evaluate(()=>{AM.sim.hand=false;AM.skip(4)});console.log('hand lifted',JSON.stringify(await st(p)));
 await p.tap('#go');await p.waitForTimeout(200);await p.evaluate(()=>AM.skip(2));await p.waitForTimeout(400);await p.evaluate(()=>{AM.until(()=>AM.sim.cyc===12&&AM.sim.t>20,400,1/30,true)});await p.tap('#tabs [data-bay=teabay],#tabs [data-bay]:nth-child(3)');await p.evaluate(()=>{AM.until(()=>AM.sim.done,400,1/30,true);AM.skip(4)});console.log('end in the third tab',JSON.stringify(await st(p)));
 console.log('errors',H.errs.length,H.el());await H.close()}
await b.close();
