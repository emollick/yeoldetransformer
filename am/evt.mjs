import {Machine} from './core.js';import {VOC,model} from './frame.mjs';import * as E from './st_E.js';import fs from 'fs';
const TF=i=>Math.max(0,[1.2,1.2,1.15,1.1,1.05,1.0,.9,.8,.7,.6,.5,.35,.15][i]??0);
const M=new Machine(model(),VOC);const Ps=M.session('IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x)),{Tfn:TF,psi0:.4});
const o=Ps.map((P,c)=>{const S=M.state(P,20);S.M=M;return {c,word:VOC[P.choice],arrive:S.arrive,bell:E.tripTime?E.tripTime(S,M):S.arrive+.3,forced:P.forced!=null,disc:P.reads.map(r=>r.a)}});
fs.writeFileSync('/home/user/w/snd/evt.json',JSON.stringify(o));console.log(o.map(x=>x.c+' '+x.word+' '+x.arrive.toFixed(2)+' bell '+x.bell.toFixed(2)).join('\n'));
