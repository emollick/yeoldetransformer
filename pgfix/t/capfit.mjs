// capfit.mjs: on phones, does each station's caption fit on screen without covering the controls? PORT=8131 OUTP=v9_ node capfit.mjs
import {browser,open,OUT} from './lib.mjs';
const b=await browser();const res=[];
for(const o of [{w:390,h:844},{w:360,h:740},{w:844,h:390}]){
  const H=await open(b,{w:o.w,h:o.h,touch:true,mobile:true,q:0,scheme:'light'}),{p}=H;
  await p.evaluate(()=>document.querySelector('#go').click());await p.waitForTimeout(9000);
  for(const v of ['under','head','match','cam','integ','wall1','wall2','tea','bail','carousel']){
    await p.evaluate(v=>window.AM.go(v),v);await p.waitForTimeout(1600);
    const r=await p.evaluate(()=>{const e=document.querySelector('#label');const R=e.getBoundingClientRect();const cs=getComputedStyle(e);
      const ctl=[...document.querySelectorAll('#bar,#desk,.desk,footer,#controls,#ctl')].filter(x=>x.offsetParent).map(x=>x.getBoundingClientRect());
      const cover=ctl.some(c=>R.bottom>c.top+1&&R.top<c.bottom-1&&R.right>c.left+1&&R.left<c.right-1);
      return {title:e.querySelector('h2')?.textContent,words:(e.querySelector('p')?.textContent||'').split(/\s+/).length,top:R.top|0,bot:R.bottom|0,h:R.height|0,vh:innerHeight,over:e.scrollHeight-e.clientHeight,ovf:cs.overflowY,cover}});
    const bad=r.bot>r.vh||r.top<0||r.over>2&&r.ovf==='hidden';
    console.log(`${o.w}x${o.h}`,v.padEnd(9),JSON.stringify(r),bad?'BAD':'');res.push({...r,v,size:`${o.w}x${o.h}`,bad});
    await H.shot(`cap_${o.w}x${o.h}_${v}`,50)}
  console.log('errors',H.errs.length);await H.close()}
await b.close();
