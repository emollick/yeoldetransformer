import fs from 'fs';import {Trainer,toModel} from '../web/js/net.js';import {Sim} from '../web/js/sim.js';
const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
const A=new Trainer(),B=new Trainer();const {instance}=await WebAssembly.instantiate(fs.readFileSync('../web/data/trainer.wasm'));A.X=instance.exports;A.init();B.X=null;B.init();
for(const T of[A,B]){T.data(BOARD);T.seed(77);T.random();const t=Date.now();for(let i=0;i<120;i++)T.step();console.log(T===A?'wasm':'js',((Date.now()-t)/120).toFixed(2),'ms a step',T.known,T.ce)}
let d=0;for(let i=0;i<732;i++)d=Math.max(d,Math.abs(A.p[i]-B.p[i]));console.log('largest difference after 120 nudges',d);
const ask=(sim,q,T0,n0)=>{sim.N=n0;sim.ask(q);sim.setT(T0);sim.running=false;let g=0;while(!sim.done&&g++<2000)sim.advance(6);return sim.ctx.slice(q.length)};
const want=(k)=>[3,4,5,1,9+(k/7|0),0,...(BOARD[k]===1?[7]:BOARD[k]===2?[8]:[]),17+k%7,6].join();
const R={0:[],.6:[],1.2:[],2:[]},N=[];for(let s=0;s<24;s++){A.seed(900+s*31);A.random();while(!A.done&&A.k<4000)A.step();N.push(A.k);const sim=new Sim(toModel(A.p));for(const t in R){let ok=0;for(let k=0;k<56;k++)if(ask(sim,[0,1,9+(k/7|0),17+k%7,2],+t,k*7+3).join()===want(k))ok++;R[t].push(ok)}}
console.log('nudges',N.join(' '));for(const t in R)console.log('tea',t,R[t].join(' '));
