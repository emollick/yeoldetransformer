import fs from 'fs';import {Trainer} from '../web/js/net.js';
const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
const T=new Trainer();const {instance}=await WebAssembly.instantiate(fs.readFileSync('../web/data/trainer.wasm'));T.X=instance.exports;T.init();T.data(BOARD);
const open=T.E.map((e,i)=>e.ctx.length<8?i:-1).filter(i=>i>=0);const M={open:[],first:[],half:[],all:[],end:[],l0:[],l100:[],ch:[],n100:[]};
const t0=Date.now();
for(let s=0;s<300;s++){T.seed(1000+s*101);T.random();const m={};M.l0.push(T.ce);for(;!T.done&&T.k<6000;){T.step();if(m.open==null&&open.every(i=>T.right[i]))m.open=T.k;if(m.first==null&&T.known>=1)m.first=T.k;if(m.half==null&&T.known>=28)m.half=T.k;if(m.all==null&&T.known===56)m.all=T.k;if(T.k===100)M.n100.push(T.known)}
 for(const k in m)M[k].push(m[k]);M.end.push(T.k)}
const q=(a,f)=>{const b=a.slice().sort((x,y)=>x-y);return b[Math.min(b.length-1,Math.floor(f*b.length))]};
for(const k in M)if(M[k].length)console.log(k,M[k].length,'p5',q(M[k],.05).toFixed(2),'p25',q(M[k],.25).toFixed(2),'median',q(M[k],.5).toFixed(2),'p75',q(M[k],.75).toFixed(2),'p95',q(M[k],.95).toFixed(2),'max',q(M[k],1).toFixed(2));console.log('open before first:',M.open.filter((x,i)=>x<M.first[i]).length,Date.now()-t0,'ms', 'ln24',Math.log(24));
