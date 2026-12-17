// when does the model learn what? For each training: the nudge at which all answers begin rightly, at which nearly all are well formed, at which half and all facts are right, with loss and perplexity then.
import fs from 'fs';import {Trainer} from '../web/js/net.js';
const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
const N=+process.argv[2]||40,T=new Trainer();const {instance}=await WebAssembly.instantiate(fs.readFileSync(new URL('../web/data/trainer.wasm',import.meta.url)));T.X=instance.exports;T.init();
const clamp=(x,a,b)=>x<a?a:x>b?b:x,nounOf=k=>9+(k/7|0),adjOf=k=>17+k%7,wish=(k,f)=>[0,1,nounOf(k),adjOf(k),2,3,4,5,1,nounOf(k),0,...(f===1?[7]:f===2?[8]:[]),adjOf(k),6];
export const formed=a=>{if(a[0]!==3||a[1]!==4||a[2]!==5||a[3]!==1||!(a[4]>8&&a[4]<17)||a[5]!==0)return false;let i=6;if(a[i]===7||a[i]===8)i++;return a[i]>16&&a[i+1]===6&&a.length===i+2};
let t=99;const rnd=()=>{t=(t+0x6D2B79F5)>>>0;let x=Math.imul(t^(t>>>15),1|t);x=(x+Math.imul(x^(x>>>7),61|x))^x;return((x^(x>>>14))>>>0)/4294967296};
const R=[];
for(let s=0;s<N;s++){const bd=BOARD.slice();T.data(bd);const k=rnd()*56|0,w=wish(k,bd[k]),c={ctx:w.slice(0,11),t:w[11]};let r,i=0,seed=(rnd()*2**31)|0;do{T.seed(seed+=101);T.random();r=T.read(c.ctx,c.t)}while(i++<400&&!(r.loss>2.9&&r.loss<3.9&&r.L.indexOf(Math.max(...r.L))!==c.t));
  const g=T.pull(c.ctx,c.t),z=Array.from(g,Math.abs).filter(x=>x>1e-7).sort((x,y)=>x-y),q1=z[Math.floor(z.length*.85)]||1;for(let i=0;i<732;i++)T.p[i]=clamp(T.p[i]-.04*clamp(g[i]/q1,-1,1),-1,1);
  T.begin();const heads=T.E.map((e,i)=>e.ctx.length<8?i:-1).filter(i=>i>=0),o={l0:T.ce};
  const forms=()=>{let n=0,h=0;for(let k=0;k<56;k++){const a=T.answer([0,1,nounOf(k),adjOf(k),2]);if(formed(a))n++;if(a[0]===3&&a[1]===4&&a[2]===5)h++}return [n,h]};
  while(!T.done&&T.k<4000){T.step();if(T.k<160||!o.form){const [n,h]=T.k<160||T.k%5===0?forms():[0,0];
      if(!o.open&&h===56)o.open=[T.k,+T.ce.toFixed(2),T.known];
      if(!o.form&&n>=50)o.form=[T.k,+T.ce.toFixed(2),T.known,n];if(!o.form90&&n===56)o.form90=[T.k,+T.ce.toFixed(2),T.known]}
    if(!o.half&&T.known>=28)o.half=[T.k,+T.ce.toFixed(2)];if(!o.all&&T.known===56)o.all=[T.k,+T.ce.toFixed(3)]}
  o.end=[T.k,+T.ce.toFixed(3),T.kicks];R.push(o);console.log(s,JSON.stringify(o))}
const q=(f,n)=>{const a=R.map(f).filter(x=>x!=null).sort((x,y)=>x-y);return n+': min '+a[0]+' q25 '+a[a.length>>2]+' med '+a[a.length>>1]+' q75 '+a[(a.length*3)>>2]+' max '+a[a.length-1]};
console.log(q(o=>o.l0,'loss at start'));for(const k of['open','form','form90','half','all','end'])console.log(q(o=>o[k]?.[0],k+' nudge'),'|',q(o=>o[k]?.[1],'loss'),k==='form'||k==='open'?'| '+q(o=>o[k]?.[2],'known'):'');
