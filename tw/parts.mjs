// extents per named part (statics and node groups) of a live station: node parts.mjs E
import {station,apply} from './geo.mjs';import fs from 'fs';
const L='/home/user/live';globalThis.AM_MODEL=JSON.parse(fs.readFileSync(L+'/kin/model.json'));
const {stations}=await import(L+'/kin/index.js');const {Sim}=await import(L+'/js/sim.js');
const sim=new Sim(globalThis.AM_MODEL);const S=sim.state();const pose=new Map(),cords=[];for(const k in stations)stations[k].place(S,{node:(n,p,q)=>pose.set(n,[[...p],q?[...q]:null]),cord:(n,p)=>cords.push([n,p.map(e=>[...e])])},sim.M);
const k=process.argv[2];const D=await station(`${L}/data/${k}.wasm`);const names=JSON.parse(fs.readFileSync(`am/H_cache/${k}.json`)).statics;
const G=new Map();const ex=(g,p)=>{let o=G.get(g);if(!o)G.set(g,o={n:0,lo:[99,99,99],hi:[-99,-99,-99]});for(let i=0;i<3;i++){o.lo[i]=Math.min(o.lo[i],p[i]);o.hi[i]=Math.max(o.hi[i],p[i])}return o};
const key=n=>n.split('.').slice(0,2).join('.');
for(const [n,mi,sc] of D.nodes){const P=pose.get(n);if(!P)continue;const A=D.meshes[mi].pos;const st=Math.max(1,Math.floor(A.length/3/400))*3;let o;for(let i=0;i<A.length;i+=st)o=ex('node '+key(n),apply(P[0],P[1],sc,[A[i],A[i+1],A[i+2]]));o.n++}
let bad=0;D.statics.forEach((mi,i)=>{const M=D.stM.subarray(i*12,i*12+12),A=D.meshes[mi].pos;const N=names[i];if(N){for(let q=0;q<12;q++)if(Math.abs(N[2][q]-M[q])>1e-4)bad++}let o;for(let j=0;j<A.length;j+=3){const x=A[j],y=A[j+1],z=A[j+2];o=ex('static '+key(N?N[0]:'?'),[M[0]*x+M[1]*y+M[2]*z+M[3],M[4]*x+M[5]*y+M[6]*z+M[7],M[8]*x+M[9]*y+M[10]*z+M[11]])}o.n++});
console.log('statics',D.statics.length,names.length,'transform mismatches',bad);
for(const [g,o] of [...G].sort((a,b)=>a[1].lo[2]-b[1].lo[2]))console.log(g.padEnd(18),String(o.n).padStart(4),o.lo.map(e=>e.toFixed(3)).join(' '),' .. ',o.hi.map(e=>e.toFixed(3)).join(' '));
const cy={};for(const [n,P] of cords){if(!n.startsWith(k))continue;const q=key(n);cy[q]??={n:0,lo:[99,99,99],hi:[-99,-99,-99]};cy[q].n++;for(const p of P)for(let i=0;i<3;i++){cy[q].lo[i]=Math.min(cy[q].lo[i],p[i]);cy[q].hi[i]=Math.max(cy[q].hi[i],p[i])}}
for(const k in cy)console.log('cord',k.padEnd(13),String(cy[k].n).padStart(4),cy[k].lo.map(e=>e.toFixed(3)).join(' '),' .. ',cy[k].hi.map(e=>e.toFixed(3)).join(' '));
