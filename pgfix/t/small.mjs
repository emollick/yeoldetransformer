import {browser,open,OUT} from './lib.mjs';
const b=await browser();
for(const [w,h] of [[667,375],[740,360],[568,320]]){const id=w+'x'+h;
  const H=await open(b,{w,h,touch:true,mobile:true,q:0}),{p}=H;
  await p.evaluate(()=>{document.querySelector('#go').click()});await p.waitForTimeout(300);
  await p.evaluate(()=>{AM.until(()=>AM.sim.cyc===5&&AM.sim.t>14.7,400,1/30,true);AM.sim.running=false;AM.placeAll()});
  for(const v of ['match','tea','integ','wall2','drive','head','bail']){await p.evaluate(v=>{AM.go(v);AM.skip(1)},v);await p.waitForTimeout(200);
    const c=await p.evaluate(()=>{const l=document.querySelector('#label'),r=l.getBoundingClientRect(),d=document.querySelector('#desk').getBoundingClientRect(),pp=l.querySelector('p');return {top:r.top|0,bot:r.bottom|0,h:r.height|0,clip:l.scrollHeight-l.clientHeight,pclip:pp.scrollHeight-pp.clientHeight,h3:getComputedStyle(l.querySelector('h3')).display,tp:document.querySelector('#top').getBoundingClientRect().bottom|0,desk:d.top|0}});console.log(id,v,JSON.stringify(c));if(v==='match'||v==='tea')await H.shot(id+'_n_'+v,300)}
  console.log(id,'errors',H.errs.length,H.el());await H.close()}
await b.close();
