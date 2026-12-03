// scroll.mjs: screenshots of whole How it works pages on a phone, screen by screen. PORT=8131 OUTP=v10_ node scroll.mjs what look step
import {browser,open,OUT} from './lib.mjs';
const b=await browser();const H=await open(b,{w:390,h:844,scheme:'light',touch:true,mobile:true,q:0}),{p}=H;
await p.click('#info');await p.waitForTimeout(250);
for(const id of process.argv.slice(2)){await p.click(`#about [data-n=${id}]`);await p.waitForTimeout(300);
  const [sh,ch]=await p.evaluate(()=>{const nb=document.querySelector('#about .nb');return [nb.scrollHeight,nb.clientHeight]});
  const n=Math.ceil(sh/(ch*0.92));console.log(id,'height',sh,'screens',n);
  for(let k=0;k<n;k++){await p.evaluate(y=>{document.querySelector('#about .nb').scrollTop=y},Math.round(k*ch*0.92));await p.waitForTimeout(120);await H.shot(`scroll_${id}_${k}`,50)}}
console.log('errors',H.errs.length,H.errs.slice(0,3));await H.close();await b.close();
