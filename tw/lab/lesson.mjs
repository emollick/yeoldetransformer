// does the one-card lesson before the training raise the chance of getting stuck?
import fs from 'fs';import {Trainer,RECIPE} from '../web/js/net.js';
const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
const [a,b]=[+process.argv[2],+process.argv[3]];const T=new Trainer();const {instance}=await WebAssembly.instantiate(fs.readFileSync(new URL('../web/data/trainer.wasm',import.meta.url)));T.X=instance.exports;T.init();
const clamp=(x,a,b)=>x<a?a:x>b?b:x,nounOf=k=>9+(k/7|0),adjOf=k=>17+k%7,wish=(k,f)=>[0,1,nounOf(k),adjOf(k),2,3,4,5,1,nounOf(k),0,...(f===1?[7]:f===2?[8]:[]),adjOf(k),6];
let t=4242;const rnd=()=>{t=(t+0x6D2B79F5)>>>0;let x=Math.imul(t^(t>>>15),1|t);x=(x+Math.imul(x^(x>>>7),61|x))^x;return((x^(x>>>14))>>>0)/4294967296};
const out=[];for(let s=0;s<b;s++){const bd=BOARD.slice();const k=rnd()*56|0;const ch=rnd()*4|0;for(let i=0;i<ch;i++)bd[rnd()*56|0]=rnd()*3|0;const n=1+(rnd()*9|0),sd=(rnd()*2**31)|0;if(s<a)continue;
  T.data(bd);const f=bd[k],w=wish(k,f),c={ctx:w.slice(0,11),t:w[11]};let r,i=0,seed=sd;do{T.seed(seed+=101);T.random();r=T.read(c.ctx,c.t)}while(i++<400&&!(r.loss>2.9&&r.loss<3.9&&r.L.indexOf(Math.max(...r.L))!==c.t));
  for(let q=0;q<n;q++){const g=T.pull(c.ctx,c.t),z=Array.from(g,Math.abs).filter(x=>x>1e-7).sort((x,y)=>x-y),q1=z[Math.floor(z.length*.85)]||1;for(let i=0;i<732;i++)T.p[i]=clamp(T.p[i]-.04*clamp(g[i]/q1,-1,1),-1,1)}
  T.begin();while(!T.done&&T.k<5000)T.step();out.push([s,n,T.done?1:0,T.k,T.kicks,T.known,+r.loss.toFixed(2)])}
console.log(JSON.stringify(out));
