import readline from 'readline';import {Machine} from './core.js';import {VOC,model,load,frame} from './frame.mjs';
export const TF=i=>Math.max(0,[1.2,1.2,1.15,1.1,1.05,1.0,.9,.8,.7,.6,.5,.35,.15][i]??0);
const st=(process.argv[2]||'A,B,C,D,E,F,G').split(',');const M=new Machine(model(),VOC);const mods=await load(st);
const q="IS THE TEA HOT ?".split(' ').map(x=>VOC.indexOf(x));const Ps=M.session(q,{Tfn:TF,psi0:+(process.env.PSI0||.4)});
process.stderr.write(Ps.map(p=>VOC[p.choice]).join(' ')+'\n');
readline.createInterface({input:process.stdin}).on('line',l=>{const o=JSON.parse(l);let c=o.c,t=o.t;c=Math.min(c,Ps.length-1);const S=M.state(Ps[c],t);S.M=M;S.prevT=c?TF(c-1):TF(0);if(o.ft!=null)S.wall=o.ft;process.stdout.write(JSON.stringify(frame(M,mods,S))+'\n')});
