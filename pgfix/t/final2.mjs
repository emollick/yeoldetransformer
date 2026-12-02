import {browser,open,OUT} from './lib.mjs';
const b=await browser();const parts=(process.argv[2]||'A,B').split(',');
const lab=p=>p.evaluate(()=>({cur:AM.cur,lab:document.querySelector('#label').innerText.replace(/\n+/g,' | ').slice(0,260),cyc:AM.sim.cyc,t:AM.sim.t.toFixed(2),run:AM.sim.running,rew:!!AM.sim.rew,T:AM.sim.T.toFixed(2),fol:document.querySelector('#follow').getAttribute('aria-pressed')}));
if(parts.includes('A')){
  const H=await open(b,{w:1440,h:900,q:0,reduce:false}),{p}=H;await p.click('#go');await p.evaluate(()=>{AM.until(()=>AM.sim.done,400,1/30,true);AM.skip(5)});console.log('end',JSON.stringify(await lab(p)));
  await p.click('#go');await p.evaluate(()=>AM.skip(.4));console.log('winding',JSON.stringify(await lab(p)));await p.evaluate(()=>AM.skip(2));await p.waitForTimeout(400);await p.evaluate(()=>AM.skip(4));console.log('again',JSON.stringify(await lab(p)));await H.shot('again_1440',300);
  await p.evaluate(()=>{AM.until(()=>AM.sim.cyc===5&&AM.sim.t>8,400,1/30,true);AM.skip(.2)});console.log('again k0',JSON.stringify(await lab(p)));await H.shot('again_k0',300);
  console.log('A errors',H.errs.length,H.el());await H.close()}
if(parts.includes('B')){
  for(const [w,h] of [[1440,900],[1920,1080]]){const H=await open(b,{w,h,q:0}),{p}=H;await p.click('#go');await p.evaluate(()=>{AM.skip(1);AM.sim.running=false});
    let s=11;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;
    for(const v of ['whole','wall1','wall2']){let close=0,none=0,grab=0,ds=[];for(let i=0;i<6;i++){await p.evaluate(v=>{AM.go(v);AM.skip(3)},v);
      const d0=await p.evaluate(()=>AM.rig.s.d);const x=v==='whole'?w*(.24+.5*rnd()):w*(.25+.5*rnd()),y=v==='whole'?h*(.32+.28*rnd()):h*(.16+.5*rnd());
      await p.mouse.move(x,y);await p.waitForTimeout(120);await Promise.all([p.mouse.down(),p.mouse.up()]);await p.waitForTimeout(150);await p.evaluate(()=>AM.skip(2));
      const r=await p.evaluate(()=>({d:AM.rig.s.d,cur:AM.cur,ch:AM.sim.changed()}));ds.push(d0.toFixed(1)+'>'+r.d.toFixed(1)+(r.ch?'!'+r.ch:''));if(r.cur==='free'&&r.d<d0-.2)close++;else none++;if(r.ch)grab++}
      console.log(w+'x'+h,v,'came close',close,'of 6, changed',grab,ds.join(' '))}
    console.log('B errors',H.errs.length,H.el());await H.close()}}
await b.close();
