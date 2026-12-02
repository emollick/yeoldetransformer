import {Machine} from './core.js';import {VOC,model,load,frame} from './frame.mjs';
const TF=i=>Math.max(0,[1.2,1.2,1.15,1.1,1.05,1.0,.9,.8,.7,.6,.5,.35,.15][i]??0);
const M=new Machine(model(),VOC);const mods=await load(['E']);
const Ps=M.session("IS THE TEA HOT ?".split(' ').map(x=>VOC.indexOf(x)),{Tfn:TF,psi0:.4});
for(const [c,a,b] of [[2,18.7,21.2],[5,18.7,20.9]]){const P=Ps[c];let f0=frame(M,mods,Object.assign(M.state(P,18.75),{M}));
 const track=[];let nm=null;
 const f1=frame(M,mods,Object.assign(M.state(P,20.0),{M}));
 for(const n in f0.nodes){if(!n.startsWith('E.tab'))continue;const A=f0.nodes[n],B=f1.nodes[n];if(B&&Math.hypot(A[0]-B[0],A[2]-B[2])>.5)nm=n;}
 const out=[];for(let i=0;i<=25;i++){const t=a+(b-a)*i/25;const f=frame(M,mods,Object.assign(M.state(P,t),{M}));const v=f.nodes[nm];out.push([+t.toFixed(3),+v[0].toFixed(3),+v[2].toFixed(3)]);}
 console.log(c,nm,JSON.stringify(out));}
