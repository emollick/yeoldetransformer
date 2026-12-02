// D_rand.mjs SEED CYC T t : frame of station D with random W2 (and random hidden values y, seed<0: true weights) at temperature T, for D_clash / C_clash
import {Machine} from './core.js';import {VOC,model,load,frame} from './frame.mjs';
const [,,seed,ci,T,t]=process.argv;const m=model(),M=new Machine(m,VOC);let s=Math.abs(+seed)*7919+17;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;
const ids='IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x));const o={T:+T};if(+seed>=0)o.W2=m.W2.map(r=>r.map(()=>{const q=rnd();return q<.2?-1:q>.8?1:q<.3?0:2*rnd()-1;}));
const Ps=M.session(ids,o),S=M.state(Ps[Math.min(+ci,Ps.length-1)],+t);S.M=M;if(+seed>=0)S.y=S.y.map(()=>{const q=rnd();return q<.3?0:q>.7?1.1:1.1*rnd();});
if(+seed>=0){for(let v=0;v<24;v++){}}
process.stdout.write(JSON.stringify(frame(M,await load(['D']),S)));
