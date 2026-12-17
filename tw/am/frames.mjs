// per film frame: machine time, tea temperature T, token count  -> fr.json
import fs from 'fs';import {Machine} from './core.js';import {VOC,model} from './frame.mjs';
const TF=i=>Math.max(0,[1.2,1.2,1.15,1.1,1.05,1.0,.9,.8,.7,.6,.5,.35,.15][i]??0);
const M=new Machine(model(),VOC);const q="IS THE TEA HOT ?".split(' ').map(x=>VOC.indexOf(x));const Ps=M.session(q,{Tfn:TF,psi0:.4});
const EV=JSON.parse(fs.readFileSync('evt.json'));
const F=JSON.parse(fs.readFileSync(process.argv[2]||'film.json'));const out=[];
const mono=(k,t)=>{if(t<=k[0][0])return k[0][1];for(let i=0;i+1<k.length;i++){const[a,va]=k[i],[b,vb]=k[i+1];if(t<=b)return va+(vb-va)*(t-a)/(b-a);}return k[k.length-1][1];};
let mx=0;for(const s of F.shots){const n=Math.round(s.dur*24);for(let i=0;i<n;i++){const mt=mono(s.mc,i/24),c=Math.min(Math.floor(mt/24),Ps.length-1),t=mt-24*c;const S=M.state(Ps[c],Math.min(t,23.999));mx=Math.max(mx,mt);let k=0;for(let w=0;w<13;w++){const th=w*24+EV[w].arrive+.22;if(mx>=th-1e-9)k=w+1;}out.push([s.id,+mt.toFixed(4),+S.T.toFixed(4),k]);}}
fs.writeFileSync(process.argv[3]||'fr.json',JSON.stringify({words:Ps.map(p=>VOC[p.choice]),f:out}));console.log(out.length,Ps.map(p=>VOC[p.choice]).join(' '));
let last=-1;out.forEach((o,i)=>{if(o[3]!=last){console.log((i/24).toFixed(2),o[0],o[3],'T',o[2]);last=o[3];}});
