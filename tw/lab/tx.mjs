// extreme fact boards and many starts, checked in the live machine's kinematics
import fs from 'fs';globalThis.fetch=async u=>({ok:true,arrayBuffer:async()=>fs.readFileSync(u)});
const {Trainer,toModel,answerWords}=await import('/home/user/tw/web/js/net.js');const {Machine,run}=await import('/home/user/live/kin/core.js');
const VOC="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split(' ');
const T=await Trainer.load('/home/user/tw/web/data/trainer.wasm');
const boards={allYes:()=>0,allNo:()=>1,allPerhaps:()=>2,oneNo:k=>k===12?1:0,oneYes:k=>k===30?0:1,byNoun:k=>(k/7|0)%3,byAdj:k=>k%7%3,check:k=>(k+(k/7|0))%2,rand:()=>Math.random()*3|0};
for(const[n,f]of Object.entries(boards)){let ks=[],mok=56,kick=0,fin=0,mx=0;for(let s=0;s<6;s++){T.seed(100+s);const F=[...Array(56).keys()].map(f);T.data(F);T.random();while(!T.done&&T.k<3000)T.step();ks.push(T.k);kick+=T.kicks;fin+=T.done;const M=new Machine(toModel(T.p),VOC);let ok=0;for(let k=0;k<56;k++){const n=k/7|0,a=k%7;const o=run(M,[0,1,9+n,17+a,2]);if(o.join()===answerWords(n,a,F[k]).join())ok++}mok=Math.min(mok,ok);mx=Math.max(mx,T.ce)}
 console.log(n.padEnd(11),'finished',fin,'/6 steps',ks.join(' '),'shakes',kick,'fewest right in the machine',mok,'largest final loss',mx.toFixed(4))}
