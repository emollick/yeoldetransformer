import {Machine} from './core.js';import {VOC,model} from './frame.mjs';import * as B from './B_geo.js';import {place} from './st_B.js';
const M=new Machine(model(),VOC);const Ps=M.session('IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x)),{T:.6});
const S=M.state(Ps[6],+(process.argv[2]||1.7));const R=B.solve(S);console.log(JSON.stringify({D:R.D,SD:S.D,o:R.o,a:S.a,bm:R.bm,d:R.d},null,0));
const n={};const out={node(a,p,q=[0,0,0,1]){n[a]=[...p,...q];if([...p,...q].some(e=>!Number.isFinite(e)))console.log('NaN',a,p,q)},cord(a,p){n['c:'+a]=p.length;if(p.flat().some(e=>!Number.isFinite(e)))console.log('NaN cord',a)}};place(S,out,M);
console.log(Object.keys(n).length,'nodes+cords', Object.entries(n).filter(e=>e[0].startsWith('c:')).map(e=>e.join('=')).join(' '));
console.log('tb0',B.G.tb0,'tStud',B.G.tStud,'trL',B.G.trL,'rodL',B.G.rodL,'tapL',B.G.tapL,'rest',JSON.stringify(B.resetChain(0)),JSON.stringify(B.resetChain(.036)),JSON.stringify(B.throwChain(0)),JSON.stringify(B.throwChain(.036)));
const pr=B.snailProfile(72).map(p=>Math.hypot(...p).toFixed(3)+'@'+(Math.atan2(p[1],p[0])*57.3).toFixed(0));console.log(pr.join(' '));
console.log(B.heartProfile(48).map(p=>Math.hypot(...p).toFixed(4)+'@'+(Math.atan2(p[1],p[0])*57.3).toFixed(0)).join(' '));
