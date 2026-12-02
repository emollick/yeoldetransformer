// how often would the drawn machine pull more than one gate wire ?
import {imp,core,Machine,C,VOC,model,TF,ids,rng} from './h.mjs';
const D=await imp('st_D.js');const m=model(),M=new Machine(m,VOC);
const run=(name,mk,N)=>{let n=0,d=0,three=0,worst=0,ses=0,sesd=0,wr=0;for(let s=0;s<N;s++){const {q,opt}=mk(s);const Ps=M.session(q,opt);let sd=0;ses++;for(const P of Ps){if(P.forced!=null)continue;n++;const S=M.state(P,18.3),B=D.bailState(S);let k=0,own=0,mx=0,mv=-1;for(let v=0;v<24;v++){const g=D.trigger(v,S,B).gw;if(g>1e-3){k++;if(v===S.choice)own=g;if(g>mx+1e-6){mx=g;mv=v}}}
  if(k>1){d++;sd=1;if(mv!==S.choice)wr++;}if(k>2)three++;worst=Math.max(worst,k);}sesd+=sd;}
 console.log(name.padEnd(34),'choices',n,'with >1 wire',d,(100*d/n).toFixed(1)+'%',' with >2:',three,' max',worst,' a rival wire is pulled FURTHER than the chosen:',wr,' sessions touched',sesd+'/'+ses);};
run('film session',s=>({q:ids('IS THE TEA HOT ?'),opt:{Tfn:i=>TF[Math.min(i,12)],psi0:.4}}),1);
run('frame.mjs default (T .6)',s=>({q:ids('IS THE TEA HOT ?'),opt:{T:.6}}),1);
run('film question, film T, 400 seeds',s=>{const r=rng(s+1);return {q:ids('IS THE TEA HOT ?'),opt:{Tfn:i=>TF[Math.min(i,12)],psi0:r()*6.283}}},400);
const nouns='TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG'.split(' '),adj='HOT LATE ASLEEP ROUND REAL HUNGRY MINE'.split(' ');
for(const T of [0,.35,.6,1,1.5,2])run('real questions IS THE n a ? T='+T,s=>{const r=rng(s+77);return {q:ids(`IS THE ${nouns[Math.floor(r()*8)]} ${adj[Math.floor(r()*7)]} ?`),opt:{T,psi0:r()*6.283}}},200);
run('all 56 questions, T=0',s=>({q:ids(`IS THE ${nouns[s%8]} ${adj[Math.floor(s/8)]} ?`),opt:{T:0}}),56);
