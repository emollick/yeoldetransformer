import fs from 'fs';import {Trainer,OFF,toModel} from '../web/js/net.js';import {Machine,C,stop} from '../web/kin/core.js';import {Sim,VOC} from '../web/js/sim.js';
const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
const T=new Trainer();const {instance}=await WebAssembly.instantiate(fs.readFileSync('../web/data/trainer.wasm'));T.X=instance.exports;T.init();T.data(BOARD);
const marg=p=>{let m=9,s=0;for(const e of T.E){const L=T.read(e.ctx,e.t,p).L;let b=-9;for(let v=0;v<24;v++)if(v!==e.t&&L[v]>b)b=L[v];const d=L[e.t]-b;m=Math.min(m,d);s+=d}return [m,s/T.E.length]};
const org=JSON.parse(fs.readFileSync('/home/user/live/kin/model.json'));const flat=Float32Array.from([...org.K.flat(),...org.Q.flat(),...org.V.flat(),...org.R.flat(),...org.W1.flat(),...org.b,...org.W2.flat(),...org.c]);console.log('original margin min/mean',marg(flat));
const R=[];for(let s=0;s<60;s++){T.seed(5000+s*77);T.random();while(!T.done&&T.k<6000)T.step();R.push(marg(T.p))}
R.sort((a,b)=>a[0]-b[0]);console.log('mine min margin: lowest',R[0],'median',R[30],'highest',R[59],'negative',R.filter(x=>x[0]<=0).length);
// hot tea: how often is the taught answer given, machine's own rules
const ask=(sim,q,T0,n0)=>{sim.N=n0;sim.ask(q);sim.setT(T0);sim.running=false;let g=0;while(!sim.done&&g++<2000)sim.advance(6);return sim.ctx.slice(q.length)};
const want=(k)=>[3,4,5,1,9+(k/7|0),0,...(BOARD[k]===1?[7]:BOARD[k]===2?[8]:[]),17+k%7,6].join();
for(const [nm,mo] of [['original',org],['mine',toModel(T.p)]]){const sim=new Sim(JSON.parse(JSON.stringify(mo)));for(const T0 of [0,.6,1.2,2]){let ok=0,gq=0;for(let k=0;k<56;k++){const a=ask(sim,[0,1,9+(k/7|0),17+k%7,2],T0,k*7+3);if(a.join()===want(k))ok++;if(a.slice(0,3).join()==='3,4,5')gq++}console.log(nm,'tea',T0,'right',ok,'opening',gq)}}
