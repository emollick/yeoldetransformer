// tapefit.mjs: does a whole answer fit on the word tape without scrolling? PORT=8131 node tapefit.mjs
import {browser,open} from './lib.mjs';
const b=await browser();
for(const [w,h] of [[1180,800],[1280,800],[1366,768],[1440,900],[1536,864],[1920,1080]]){
  const H=await open(b,{w,h,q:0}),{p}=H;
  const r=await p.evaluate(()=>{const ol=document.querySelector('#tape ol'),q=['IS','THE','TEA','HOT','?'],a=['GREAT','QUESTION','!','THE','TEA','IS','HOT','.'];
    ol.innerHTML=q.map(x=>`<li class="tile">${x}</li>`).join('')+'<li class="tile gap"></li>'+a.map(x=>`<li class="tile">${x}</li>`).join('');ol.classList.toggle('many',true);
    const t=document.querySelector('#tape').getBoundingClientRect();return {need:ol.scrollWidth,have:ol.clientWidth,tape:[t.left|0,t.right|0]}});
  console.log(`${w}x${h}`,JSON.stringify(r),r.need>r.have?'SCROLLS':'fits');await H.close()}
await b.close();
