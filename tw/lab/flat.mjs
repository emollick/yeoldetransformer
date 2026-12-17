import fs from 'fs';import {Trainer} from '../web/js/net.js';
const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
const T=new Trainer();const {instance}=await WebAssembly.instantiate(fs.readFileSync('../web/data/trainer.wasm'));T.X=instance.exports;T.init();T.data(BOARD);
const R={},Q={};let kick=0;for(let s=0;s<16;s++){T.seed(300+s*131);T.random();while(!T.done&&T.k<4000)T.step();kick+=T.kicks?1:0;
 for(let n=0;n<=8;n++){let c=0,d=0;const N=250;for(let i=0;i<N;i++){const q=Array.from({length:n},()=>{let v;do v=Math.random()*24|0;while(v===2);return v});if(T.answer([...q,2]).slice(0,3).join()==='3,4,5')c++;if(n&&T.answer(q).slice(0,3).join()==='3,4,5')d++}(R[n]=R[n]||[]).push(c/N*100);(Q[n]=Q[n]||[]).push(d/N*100)}}
for(const n in R){const a=R[n].sort((x,y)=>x-y),b=Q[n].sort((x,y)=>x-y);console.log(n,'words + ?: lowest',a[0].toFixed(0),'median',a[8].toFixed(0),'highest',a[15].toFixed(0),'mean',(a.reduce((x,y)=>x+y)/16).toFixed(0),' | without ?: median',b[8].toFixed(0),'highest',b[15].toFixed(0))}
