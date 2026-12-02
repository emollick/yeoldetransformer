import {browser,open,OUT} from './lib.mjs';
const b=await browser();const parts=(process.argv[2]||'A,B,C,D').split(',');
const lab=p=>p.evaluate(()=>({cur:AM.cur,lab:document.querySelector('#label').innerText.replace(/\n+/g,' | ').slice(0,260),msg:document.querySelector('#wmsg').textContent,hint:document.querySelector('#hint').className+':'+document.querySelector('#hint').textContent.slice(0,90)}));
const ask=async(p,ids)=>p.evaluate(ids=>{const f=document.querySelector('#free');if(f.getAttribute('aria-pressed')!=='true'&&f.getAttribute('aria-expanded')!=='true')f.click();const c=document.querySelector('#clear');c&&c.click();for(const v of ids){const k=document.querySelector(`#words [data-k="${v}"]`);k&&k.click()}},ids);
if(parts.includes('A')){ // night
  const H=await open(b,{w:1440,h:900,q:0,scheme:'dark'}),{p}=H;await H.shot('dark_home',600);
  await p.click('#go');await p.waitForTimeout(200);
  await p.evaluate(()=>{AM.until(()=>AM.sim.cyc===6&&AM.sim.t>12,400,1/30,true);AM.frame&&AM.frame()});await p.waitForTimeout(300);await p.evaluate(()=>AM.skip(.2));await H.shot('dark_mid',400);console.log('A mid',JSON.stringify(await lab(p)));
  await p.evaluate(()=>{AM.until(()=>AM.sim.done,400,1/30,true);AM.skip(4)});await H.shot('dark_end',400);console.log('A end',JSON.stringify(await lab(p)));
  // Ask this now from the tea ending
  await p.evaluate(()=>document.querySelector('#go').scrollIntoView());await p.click('#go');await p.evaluate(()=>AM.skip(2));console.log('A again',JSON.stringify(await lab(p)),JSON.stringify(await p.evaluate(()=>({cyc:AM.sim.cyc,t:AM.sim.t.toFixed(2),run:AM.sim.running,T:AM.sim.T.toFixed(2),fol:document.querySelector('#follow').getAttribute('aria-pressed')}))));await H.shot('dark_again',400);
  console.log('A errors',H.errs.length,H.el());await H.close()}
if(parts.includes('B')){ // a click on a wall comes close, changes nothing
  for(const [w,h] of [[1440,900],[1920,1080]]){const H=await open(b,{w,h,q:0}),{p}=H;await p.click('#go');await p.evaluate(()=>{AM.skip(1);AM.sim.running=false});
    for(const v of ['wall1','wall2']){await p.evaluate(v=>{AM.go(v);AM.skip(3)},v);
      const pts=await p.evaluate(v=>{const st=AM.stage,out=[];const c=st.camera;c.updateMatrixWorld();const W=innerWidth,H=innerHeight,r=document.querySelector('canvas').getBoundingClientRect();let s=7;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;
        const L=AM.hands.levers||AM.hands.L||[];return {n:L.length,keys:Object.keys(AM.hands).slice(0,40),rect:[r.left,r.top,r.width,r.height]}},v);
      console.log(w+'x'+h,v,JSON.stringify(pts))}
    await H.close();break}}
if(parts.includes('C')){ // phone
  const H=await open(b,{w:390,h:844,touch:true,mobile:true,dpr:2,q:0}),{p}=H;
  await p.tap('#go');await p.evaluate(()=>{AM.until(()=>AM.sim.done,400,1/30,true);AM.skip(4)});await H.shot('ph_end',500);console.log('C end',JSON.stringify(await lab(p)));
  const tp=()=>p.evaluate(()=>{const ol=document.querySelector('#tape ol')||document.querySelector('#tape'),r=ol.getBoundingClientRect();const li=[...ol.querySelectorAll('[data-j]')].pop(),q=li.getBoundingClientRect();return {ol:[r.left|0,r.right|0],last:[q.left|0,q.right|0],txt:li.textContent.slice(0,14),sw:ol.scrollWidth,cw:ol.clientWidth}});
  console.log('C tape',JSON.stringify(await tp()));
  await ask(p,[0,1,9,17,0,1,9,17,0,1,9,17,0,2]);await H.shot('ph_q14',500);
  await p.tap('#go');await p.evaluate(()=>{AM.until(()=>AM.sim.cyc>=13&&AM.sim.t>14,600,1/30,true);AM.skip(.2)});await H.shot('ph_q14run',500);console.log('C q14',JSON.stringify(await lab(p)),JSON.stringify(await tp()),JSON.stringify(await p.evaluate(()=>({cyc:AM.sim.cyc,n:AM.sim.q.length}))));
  await p.evaluate(()=>{AM.until(()=>AM.sim.done,400,1/30,true);AM.skip(4)});await H.shot('ph_q14end',500);console.log('C q14 end',JSON.stringify(await lab(p)),JSON.stringify(await tp()));
  console.log('C errors',H.errs.length,H.el());await H.close()}
if(parts.includes('D')){ // what is said when the bail holds the rods
  for(const o of [{w:1440,h:900},{w:390,h:844,touch:true,mobile:true}]){const H=await open(b,{...o,q:0}),{p}=H;await p.evaluate(()=>document.querySelector('#go').click());
    await p.evaluate(()=>{AM.until(()=>AM.sim.cyc===5&&AM.sim.t>17.6,400,1/30,true);AM.sim.running=false;AM.skip(.4)});
    console.log('D locked',await p.evaluate(()=>[AM.sim.locked,AM.sim.cyc,AM.sim.t.toFixed(2),AM.sim.T.toFixed(3)].join(' ')));
    await p.evaluate(()=>{const t=document.querySelector('#tea');t.value=0.2;t.dispatchEvent(new Event('input',{bubbles:true}))});await p.waitForTimeout(300);console.log('D tea',JSON.stringify(await lab(p)),await p.evaluate(()=>AM.sim.T.toFixed(3)+' goal '+AM.sim.Tgoal+' '+document.querySelector('#teao').textContent));await H.shot('held_'+o.w,300);
    await p.evaluate(()=>{document.querySelector('#knock').click()});await p.waitForTimeout(300);console.log('D knock',JSON.stringify(await lab(p)),await p.evaluate(()=>AM.sim.changed()));
    await p.evaluate(()=>{AM.sim.running=true;AM.until(()=>AM.sim.cyc===5&&AM.sim.t>19.6,60,1/30,true);AM.skip(.5)});console.log('D after',await p.evaluate(()=>[AM.sim.T.toFixed(3),AM.sim.changed(),AM.sim.t.toFixed(2)].join(' ')));
    console.log('D errors',H.errs.length,H.el());await H.close()}}
await b.close();
