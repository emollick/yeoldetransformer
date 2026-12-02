// positions of the riding tablet for the tracking shots, one per film frame (with padding) -> ride.json
import fs from 'fs';import {Machine} from './core.js';import {VOC,model,load,frame} from './frame.mjs';
const TF=i=>Math.max(0,[1.2,1.2,1.15,1.1,1.05,1.0,.9,.8,.7,.6,.5,.35,.15][i]??0);
const M=new Machine(model(),VOC);const mods=await load(['E']);const Ps=M.session("IS THE TEA HOT ?".split(' ').map(x=>VOC.indexOf(x)),{Tfn:TF,psi0:.4});
const out={};
for(const [id,c,a,b,n,nm] of [['ride',2,18.75,20.63,82,'E.tab.9.0'],['ride2',5,18.78,20.72,82,'E.tab.3.0']]){
 const r=[];for(let i=-20;i<=n+20;i++){const t=a+(b-a)*i/n;const f=frame(M,mods,Object.assign(M.state(Ps[c],t),{M}));const v=f.nodes[nm];r.push([v[0],v[2]]);}out[id]={a,b,n,p:r};}
fs.writeFileSync('ride.json',JSON.stringify(out));
