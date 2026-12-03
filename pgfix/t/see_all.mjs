// see_all.mjs: every "show me" button on every How it works page closes the pages and takes the camera to its view.
//   PORT=8131 node see_all.mjs
import {browser,open} from './lib.mjs';
const b=await browser();const H=await open(b,{w:1440,h:900,q:0}),{p}=H;let bad=0,n=0;
const pages=await p.evaluate(()=>[...document.querySelectorAll('#about nav [data-n]')].map(x=>x.dataset.n));
const show=async id=>{if(await p.evaluate(()=>document.querySelector('#about').hidden)){await p.click('#info');await p.waitForTimeout(150)}await p.click(`#about [data-n=${id}]`);await p.waitForTimeout(150)};
for(const id of pages){
  await show(id);
  const vs=await p.evaluate(()=>[...document.querySelectorAll('#about .see')].map(x=>x.dataset.v));
  for(let i=0;i<vs.length;i++){
    if(i)await show(id);
    await p.locator('#about .see').nth(i).click();await p.waitForTimeout(250);n++;
    const r=await p.evaluate(()=>({open:!document.querySelector('#about').hidden,cur:AM.cur}));
    const ok=!r.open&&(r.cur===vs[i]||vs[i]==='whole');if(!ok)bad++;
    console.log(ok?'ok ':'BAD',id,vs[i],'->',JSON.stringify(r))}}
console.log(n,'buttons,',bad,'bad; errors',H.errs.length,H.errs.slice(0,3));await H.close();await b.close();process.exit(bad||H.errs.length?1:0)
