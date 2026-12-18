import fs from 'fs';import {Trainer,RECIPE} from '../web/js/net.js';
const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
const [a,b,cf,boards]=[+process.argv[2],+process.argv[3],JSON.parse(process.argv[4]),process.argv[5]==='b'];const [wd,mg,mgw,settle,min,gain]=cf;
const T=new Trainer();const {instance}=await WebAssembly.instantiate(fs.readFileSync('trainer_wd.wasm'));const X=instance.exports;T.X=Object.assign(Object.create(null),Object.fromEntries(Object.entries(X)),{step:(p,q,r)=>X.step(p,q,r,wd)});T.init();X.margin(mg,mgw);Object.assign(RECIPE,{settle,min,gain});
const marg=()=>{let m=9;for(const e of T.E){const L=T.read(e.ctx,e.t).L;let b=-9;for(let v=0;v<24;v++)if(v!==e.t&&L[v]>b)b=L[v];m=Math.min(m,L[e.t]-b)}return m};
let t=12345;const rnd=()=>{t=(t+0x6D2B79F5)>>>0;let x=Math.imul(t^(t>>>15),1|t);x=(x+Math.imul(x^(x>>>7),61|x))^x;return((x^(x>>>14))>>>0)/4294967296};
const B=boards?[...Array(40)].map(()=>Array.from({length:56},()=>rnd()*3|0)).concat([0,1,2].map(v=>Array(56).fill(v)),[Array.from({length:56},(_,k)=>(k+(k/7|0))%2),Array.from({length:56},(_,k)=>(k+(k/7|0))%3),Array.from({length:56},(_,k)=>(k/7|0)%3),Array.from({length:56},(_,k)=>k%7%3),Array.from({length:56},(_,k)=>k===0?1:0),Array.from({length:56},(_,k)=>rnd()<.5?1:0),Array.from({length:56},(_,k)=>rnd()<.5?1:2)]):null;
const out=[];for(let s=a;s<b;s++){const bd=B?B[s%B.length]:BOARD;T.data(bd);T.seed(20000+s*101);T.random();let half=0,all=0,open=0,first=0;const op=T.E.map((e,i)=>e.ctx.length<8?i:-1).filter(i=>i>=0);while(!T.done&&T.k<4000){T.step();if(!open&&op.every(i=>T.right[i]))open=T.k;if(!first&&T.known)first=T.k;if(!half&&T.known>=28)half=T.k;if(!all&&T.known===56)all=T.k}
  out.push([s,T.done?1:0,T.k,+marg().toFixed(3),T.kicks,open,first,half,all,+T.ce.toFixed(4),T.known])}
console.log(JSON.stringify(out));
