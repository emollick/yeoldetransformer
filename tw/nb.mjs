// extents of single node meshes: node nb.mjs C 'C.sad.0.0,C.rid.0.0'
import {station} from './geo.mjs';
const [st,names]=process.argv.slice(2);const D=await station(`/home/user/live/data/${st}.wasm`);
for(const n of names.split(',')){const e=D.nodes.find(q=>q[0]===n);if(!e){console.log(n,'-');continue}const A=D.meshes[e[1]].pos,lo=[9,9,9],hi=[-9,-9,-9];for(let i=0;i<A.length;i++){lo[i%3]=Math.min(lo[i%3],A[i]);hi[i%3]=Math.max(hi[i%3],A[i])}console.log(n,lo.map(v=>v.toFixed(3)).join(' '),'..',hi.map(v=>v.toFixed(3)).join(' '),'tris',D.meshes[e[1]].lods[0].length/3)}
