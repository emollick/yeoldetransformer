// pill.mjs: the labelled How it works button must not overlap anything, at any desktop size. PORT=8131 node pill.mjs
import {browser,open} from './lib.mjs';
const b=await browser();
for(const [w,h] of [[1199,800],[1200,800],[1200,560],[1280,600],[1280,720],[1366,768],[1440,900],[1920,1080],[2560,1440]]){
  const H=await open(b,{w,h,q:0}),{p}=H;
  const r=await p.evaluate(()=>{const R=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom].map(Math.round)};
    const i=document.querySelector('#info'),ri=i.getBoundingClientRect(),hit=[];
    const others=[...document.querySelectorAll('.tool,#tape ol,#views,#top > *:not(#tape)')].filter(e=>e!==i&&!e.contains(i)&&e.offsetParent!==null);
    for(const e of others){const o=e.getBoundingClientRect();if(o.width&&o.height&&o.left<ri.right-1&&o.right>ri.left+1&&o.top<ri.bottom-1&&o.bottom>ri.top+1)hit.push((e.id||e.className)+' '+R(e))}
    const pts=[[ri.left+3,ri.top+ri.height/2],[ri.right-3,ri.top+ri.height/2],[ri.left+ri.width/2,ri.top+3]].map(([x,y])=>{const e=document.elementFromPoint(x,y);return e&&(e===i||i.contains(e))});
    return {info:R(i),label:getComputedStyle(i.querySelector('span')).display,inView:ri.right<=innerWidth&&ri.top>=0,overlaps:hit,onTop:pts.every(Boolean)}});
  console.log(`${w}x${h}`,JSON.stringify(r),r.overlaps.length||!r.onTop||!r.inView?'!! PROBLEM':'ok');await H.close()}
await b.close();
