import {browser,open,OUT} from './lib.mjs';import fs from 'fs';
const b=await browser();const H=await open(b,{w:1440,h:900,q:0,reduce:false}),{p}=H;
await p.waitForTimeout(800);
const log=await p.evaluate(()=>{document.querySelector('#go').click();const L=[];let t=0,last='',lv='';const rec=()=>{t+=1/30;const e=document.querySelector('#label');const h=e.querySelector('h2').textContent,txt=e.querySelector('p').textContent,k=(h+'|'+txt).replace(/[−+]?[\d.]+/g,'#');if(k!==last){L.push({t:+t.toFixed(2),cyc:AM.sim.cyc,tk:+AM.sim.t.toFixed(2),v:AM.cur,h,txt});last=k}return AM.sim.done};AM.until(rec,400,1/30,true);L.push({t:+t.toFixed(2),end:1});const e0=t;return {L,e0}});
fs.writeFileSync(OUT+'cap.json',JSON.stringify(log.L));
const L=log.L;console.log('run',log.e0.toFixed(1),'s','captions',L.length-1);
// stays: consecutive captions with the same title (station)
let stays=[],cur=null;for(let i=0;i<L.length-1;i++){const d=L[i+1].t-L[i].t;if(cur&&cur.h===L[i].h&&cur.v===L[i].v){cur.d+=d;cur.n++;if(L[i].txt.length>cur.txt.length)cur.txt=L[i].txt}else{cur={h:L[i].h,v:L[i].v,cyc:L[i].cyc,t:L[i].t,d,n:1,txt:L[i].txt};stays.push(cur)}}
let short=0;for(const s of stays){const words=s.txt.split(/\s+/).length,need=words/230*60;s.need=need;if(s.d<need)short++}
console.log('stays',stays.length,'shorter than one reading',short);
for(const s of stays.filter(s=>s.cyc===5||s.cyc===6||s.cyc===0))console.log(s.cyc,s.t.toFixed(1),s.v.padEnd(9),s.h.padEnd(22),s.d.toFixed(1)+'s',s.n,'texts; need',s.need.toFixed(1),s.d<s.need?'SHORT':'');
await p.waitForTimeout(300);await p.evaluate(()=>AM.skip(4));await H.shot('end_1440',500);
console.log('end',JSON.stringify(await p.evaluate(()=>({cur:AM.cur,lab:document.querySelector('#label').innerText,T:AM.sim.T.toFixed(2)}))));
console.log('errors',H.errs.length,H.el());await b.close();
