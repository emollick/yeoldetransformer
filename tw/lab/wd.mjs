import fs from 'fs';import {Trainer,RECIPE,toModel} from '../web/js/net.js';import {Sim} from '../web/js/sim.js';
const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
const T=new Trainer();const {instance}=await WebAssembly.instantiate(fs.readFileSync('trainer_wd.wasm'));const X=instance.exports;let wd=0;T.X=Object.assign(Object.create(null),Object.fromEntries(Object.entries(X)),{step:(a,b,c)=>X.step(a,b,c,wd)});T.init();T.data(BOARD);
const marg=p=>{let m=9,s=0;for(const e of T.E){const L=T.read(e.ctx,e.t,p).L;let b=-9;for(let v=0;v<24;v++)if(v!==e.t&&L[v]>b)b=L[v];const d=L[e.t]-b;m=Math.min(m,d);s+=d}return [m,s/T.E.length]};
const ask=(sim,q,T0,n0)=>{sim.N=n0;sim.ask(q);sim.setT(T0);sim.running=false;let g=0;while(!sim.done&&g++<2000)sim.advance(6);return sim.ctx.slice(q.length)};
const want=(k)=>[3,4,5,1,9+(k/7|0),0,...(BOARD[k]===1?[7]:BOARD[k]===2?[8]:[]),17+k%7,6].join();
const med=(a,f=.5)=>{const b=a.slice().sort((x,y)=>x-y);return b[Math.floor(f*(b.length-1))]};
const N=+process.argv[2]||12,cfg=JSON.parse(process.argv[3]);
for(const [w,mg,mgw,settle,min,gain=10000] of cfg){wd=w;RECIPE.gain=gain;X.margin(mg,mgw);RECIPE.settle=settle;RECIPE.min=min;const mi=[],me=[],ks=[],ce=[],sat=[],r={0:[],1.2:[],2:[]};let bad=0;
  for(let s=0;s<N;s++){T.seed(5000+s*77);T.random();while(!T.done&&T.k<4000)T.step();if(!T.done)bad++;const [a,b]=marg(T.p);mi.push(a);me.push(b);ks.push(T.k);ce.push(T.ce);let q=0;for(const x of T.p)if(Math.abs(x)>.98)q++;sat.push(q/732);const sim=new Sim(toModel(T.p));for(const t of [0,1.2,2]){let ok=0;for(let k=0;k<56;k++)if(ask(sim,[0,1,9+(k/7|0),17+k%7,2],t,k*7+3).join()===want(k))ok++;r[t].push(ok)}}
  console.log(JSON.stringify([w,mg,mgw,settle,min,gain]),'bad',bad,'k',med(ks),med(ks,1),'loss',med(ce).toFixed(3),'| margin: worst',med(mi,0).toFixed(2),'med',med(mi).toFixed(2),'mean',med(me).toFixed(2),'sat',med(sat).toFixed(2),'| cold',med(r[0],0),'| 1.2:',med(r[1.2],0),med(r[1.2]),'| 2:',med(r[2],0),med(r[2]),med(r[2],1))}
