// node frame.mjs STATIONS cycleIndex t [WORD WORD ...] -> JSON {nodes:{name:[x,y,z,qx,qy,qz,qw]},cords:{name:{p:[[x,y,z]..],r,c}}} on stdout
import fs from 'fs';import {Machine} from './core.js';
export const VOC="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split(' ');
export const model=()=>JSON.parse(fs.readFileSync(new URL('./model.json',import.meta.url)));
export async function load(st){const o=[];for(const s of st){const u=new URL(`./st_${s}.js`,import.meta.url);if(fs.existsSync(u))o.push(await import(u));}return o;}
export function frame(M,mods,S){const nodes={},cords={};const r=x=>Math.round(x*1e6)/1e6;
 const out={node(n,p,q=[0,0,0,1]){nodes[n]=[...p,...q].map(r)},cord(n,p,rad,c){cords[n]={p:p.map(e=>e.map(r)),r:rad,c}}};
 for(const m of mods)m.place(S,out,M);return {nodes,cords};}
if((process.argv[1]||'').endsWith('frame.mjs')){const [,,st,ci,t,...w]=process.argv;const M=new Machine(model(),VOC);const q=(w.length?w:"IS THE TEA HOT ?".split(' ')).map(x=>VOC.indexOf(x));
 const mods=await load(st.split(','));const Ps=M.session(q,{T:.6});const S=M.state(Ps[+ci],+t);S.M=M;process.stdout.write(JSON.stringify(frame(M,mods,S)));}
