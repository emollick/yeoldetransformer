import {Machine} from './core.js';import {VOC,model} from './frame.mjs';
const M=new Machine(model(),VOC);const Ps=M.session('IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x)),{T:0});
for(const P of Ps.slice(5)){console.log('ctx',P.ctx.map(i=>VOC[i]).join(' '),'=>',VOC[P.choice],'| att',P.reads.slice(0,16).filter(r=>r.id!=null).map(r=>VOC[r.id]+':'+r.a.toFixed(2)).join(' '));
 const o=M.mlp(P.reads[15].x1,P.r);const s=o.L.map((e,i)=>[e,VOC[i]]).sort((a,b)=>b[0]-a[0]);console.log('   y',o.y.map(e=>e.toFixed(2)).join(' '),'top',s.slice(0,4).map(e=>e[1]+' '+e[0].toFixed(2)).join(', '),'bottom',s[23][0].toFixed(2))}
const ids='IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x));
for(const T of [0,.5,1,1.5,2,3])console.log(T,[0,1,2,3,4,5,6,7].map(k=>M.session(ids,{T,psi0:k*.77+.1}).slice(5).map(p=>VOC[p.choice]).join(' ')).join(' | '));
