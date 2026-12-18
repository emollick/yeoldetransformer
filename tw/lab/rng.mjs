import fs from 'fs';globalThis.fetch=async u=>({ok:true,arrayBuffer:async()=>fs.readFileSync(u)});
const {Trainer,OFF}=await import('/home/user/tw/web/js/net.js');const T=await Trainer.load('/home/user/tw/web/data/trainer.wasm');
let lo={},hi={};const gr=[['b',OFF.b,OFF.W2],['c',OFF.c,732],['K',0,48],['W1',OFF.W1,OFF.b],['W2',OFF.W2,OFF.c]];
const FX="YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY";const F0=[...FX].map(c=>'YNP'.indexOf(c));
const kinds={orig:()=>F0,rand:()=>F0.map(()=>Math.random()*3|0),yes:()=>F0.map(()=>0)};
for(const[k,f]of Object.entries(kinds)){const L={};for(let s=0;s<40;s++){T.seed(900+s);T.data(f());T.random();while(!T.done&&T.k<3000)T.step();for(const[n,a,b]of gr){const e=L[n]||(L[n]=[9,-9,0,0]);for(let i=a;i<b;i++){e[0]=Math.min(e[0],T.p[i]);e[1]=Math.max(e[1],T.p[i]);e[3]++;if(Math.abs(T.p[i])>1)e[2]++}}}
 console.log(k,Object.entries(L).map(([n,e])=>`${n} ${e[0].toFixed(2)}..${e[1].toFixed(2)} beyond +-1: ${(e[2]/e[3]*100).toFixed(1)}%`).join('  '))}
