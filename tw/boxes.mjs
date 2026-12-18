import {station,apply} from './geo.mjs';import fs from 'fs';
const L='/home/user/live';globalThis.AM_MODEL=JSON.parse(fs.readFileSync(L+'/kin/model.json'));
const {stations}=await import(L+'/kin/index.js');const {Sim}=await import(L+'/js/sim.js').catch(async e=>{console.log(e.message);return {}});
const sim=new Sim(globalThis.AM_MODEL);const S=sim.state();const pose=new Map(),cords=[];for(const k in stations)stations[k].place(S,{node:(n,p,q)=>pose.set(n,[[...p],q?[...q]:null]),cord:(n,p)=>cords.push([n,p.map(e=>[...e])])},sim.M);
const want=process.argv[2]||'ABCDEF';const sx=+(process.argv[3]||1),sz=+(process.argv[4]||.5);
for(const k of want){const D=await station(`${L}/data/${k}.wasm`);const o={lo:[9,9,9],hi:[-9,-9,-9],s:{}};
 const ex=p=>{for(let i=0;i<3;i++){o.lo[i]=Math.min(o.lo[i],p[i]);o.hi[i]=Math.max(o.hi[i],p[i])}const key=Math.floor(p[0]/sx)+','+Math.floor(p[2]/sz),s=o.s[key]??=[9,-9];s[0]=Math.min(s[0],p[1]);s[1]=Math.max(s[1],p[1])};
 for(const [n,mi,sc] of D.nodes){const P=pose.get(n);if(!P)continue;const A=D.meshes[mi].pos;const st=Math.max(1,Math.floor(A.length/3/400))*3;for(let i=0;i<A.length;i+=st)ex(apply(P[0],P[1],sc,[A[i],A[i+1],A[i+2]]))}
 D.statics.forEach((mi,i)=>{const M=D.stM.subarray(i*12,i*12+12),A=D.meshes[mi].pos;for(let j=0;j<A.length;j+=3){const x=A[j],y=A[j+1],z=A[j+2];ex([M[0]*x+M[1]*y+M[2]*z+M[3],M[4]*x+M[5]*y+M[6]*z+M[7],M[8]*x+M[9]*y+M[10]*z+M[11]])}});
 console.log(k,o.lo.map(e=>e.toFixed(2)).join(' '),' .. ',o.hi.map(e=>e.toFixed(2)).join(' '));
 const ks=Object.keys(o.s).map(e=>e.split(',').map(Number));const xs=[...new Set(ks.map(e=>e[0]))].sort((a,b)=>a-b),zs=[...new Set(ks.map(e=>e[1]))].sort((a,b)=>b-a);
 console.log('      '+xs.map(x=>('x'+(x*sx).toFixed(1)).padStart(12)).join(''));for(const z of zs)console.log(('z'+(z*sz).toFixed(1)).padEnd(6)+xs.map(x=>{const s=o.s[x+','+z];return (s?s[0].toFixed(2)+'/'+s[1].toFixed(2):'').padStart(12)}).join(''))}
const cy={};for(const [n,P] of cords){const k=n.split('.').slice(0,2).join('.');cy[k]??={n:0,lo:[9,9,9],hi:[-9,-9,-9]};cy[k].n++;for(const p of P)for(let i=0;i<3;i++){cy[k].lo[i]=Math.min(cy[k].lo[i],p[i]);cy[k].hi[i]=Math.max(cy[k].hi[i],p[i])}}
for(const k in cy)console.log('cord',k,cy[k].n,cy[k].lo.map(e=>e.toFixed(2)).join(' '),'..',cy[k].hi.map(e=>e.toFixed(2)).join(' '));
