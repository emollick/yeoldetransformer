// rev/frames.mjs OUT SPEC : evaluate the film session (psi0 .4, Tfn of server.mjs) from the snapshot rev/src, stream node transforms and cords in binary
//   OUT = file or '-' (stdout), side = OUT.json (or rev/fr/side_<pid>.json) ; SPEC = JSON list of [cycle, [t,...]] or [cycle,[t0,t1,dt],'r']   or path to such a json
import fs from 'fs';
const SRC=process.env.SRC||'/home/user/w/am/rev/src/';
const {Machine}=await import(SRC+'core.js');const {VOC,model}=await import(SRC+'frame.mjs');
export const TF=i=>Math.max(0,[1.2,1.2,1.15,1.1,1.05,1.0,.9,.8,.7,.6,.5,.35,.15][i]??0);
const st=(process.env.ST||'A,B,C,D,E,F,G').split(',');
const M=new Machine(model(),VOC);const mods=[];for(const s of st)mods.push(await import(`${SRC}st_${s}.js`));
const q=(process.env.Q||"IS THE TEA HOT ?").split(' ').map(x=>VOC.indexOf(x));
const opt={Tfn:TF,psi0:+(process.env.PSI0||.4)};
if(process.env.TFIX){const a=+process.env.TFIX;opt.Tfn=i=>a;}
if(process.env.WSEED){let z=+process.env.WSEED;const rnd=()=>{z=(z*1664525+1013904223)%4294967296;return z/4294967296};const k=+(process.env.WAMP||1);const mk=(W)=>W.map(r=>r.map(w=>Math.max(-1,Math.min(1,w*(1-k)+k*(2*rnd()-1)))));opt.W1=mk(M.m.W1);opt.W2=mk(M.m.W2);}
const Ps=M.session(q,opt);process.stderr.write(Ps.map((p,i)=>i+':'+VOC[p.choice]).join(' ')+'\n');
const OUT=process.argv[2];let spec=process.argv[3];spec=fs.existsSync(spec)?JSON.parse(fs.readFileSync(spec)):JSON.parse(spec);
const SH=process.env.SHIFT?process.env.SHIFT.split(',').map((x,i)=>i?+x:x):null;
const names=new Map(),cnames=new Map();
const probs={nan:{},quat:{}};
const fd=OUT==='-'?1:fs.openSync(OUT,'w');
const wr=b=>{let o=0;while(o<b.length){try{o+=fs.writeSync(fd,b,o,b.length-o);}catch(e){if(e.code!=='EAGAIN')throw e;Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,2);}}};
let n=0,bytes=0,t0=Date.now();
for(const e of (spec==='ALL'||spec[0]==='ALL'?Ps.map((_,c)=>[c,spec[1]]):spec)){const c=e[0];let ts=e[1];if(e[2]==='r'){const [a,b,d]=ts;ts=[];for(let i=0;a+i*d<b-1e-9;i++)ts.push(+(a+i*d).toFixed(6));}
for(const t of ts){
 const S=M.state(Ps[c],t);S.M=M;S.prevT=c?TF(c-1):TF(0);
 const ids=[],vals=[],cords=[],nnew=[],cnew=[];
 const out={node(nm,p,qq=[0,0,0,1]){let i=names.get(nm);if(i===undefined){i=names.size;names.set(nm,i);nnew.push(nm);}
   if(SH&&nm.startsWith(SH[0]+'.'))p=[p[0]+SH[1],p[1]+SH[2],p[2]+SH[3]];const v=[...p,...qq];if(v.length!==7||v.some(e=>!Number.isFinite(e))){const k=probs.nan[nm]??={n:0,first:[c,t],v};k.n++;}
   else{const l=Math.hypot(qq[0],qq[1],qq[2],qq[3]);if(Math.abs(l-1)>1e-4){const k=probs.quat[nm]??={n:0,first:[c,t],l};k.n++;}}
   ids.push(i);for(let j=0;j<7;j++)vals.push(v[j]??NaN);},
  cord(nm,p,rad,m){let i=cnames.get(nm);if(i===undefined){i=cnames.size;cnames.set(nm,i);cnew.push(nm);}
   if(p.some(e=>e.length!==3||e.some(x=>!Number.isFinite(x)))||!Number.isFinite(rad)){const k=probs.nan['cord '+nm]??={n:0,first:[c,t]};k.n++;}
   if(SH&&nm.startsWith(SH[0]+'.'))p=p.map(e=>[e[0]+SH[1],e[1]+SH[2],e[2]+SH[3]]);cords.push([i,p,rad]);}};
 for(const m of mods)m.place(S,out,M);
 const enc=l=>{const bs=l.map(s=>Buffer.from(s));const b=Buffer.alloc(4+bs.reduce((a,x)=>a+4+x.length,0));b.writeInt32LE(l.length,0);let o=4;for(const x of bs){b.writeInt32LE(x.length,o);x.copy(b,o+4);o+=4+x.length;}return b;};
 const hd=Buffer.alloc(16);hd.writeDoubleLE(c,0);hd.writeDoubleLE(t,8);
 const nb=Buffer.alloc(4);nb.writeInt32LE(ids.length,0);
 const cb=[];{const b=Buffer.alloc(4);b.writeInt32LE(cords.length,0);cb.push(b);}
 for(const [i,p,r] of cords){const b=Buffer.alloc(16);b.writeInt32LE(i,0);b.writeInt32LE(p.length,4);b.writeDoubleLE(r,8);cb.push(b);const f=new Float64Array(p.length*3);p.forEach((e,k)=>{f[3*k]=e[0];f[3*k+1]=e[1];f[3*k+2]=e[2];});cb.push(Buffer.from(f.buffer));}
 const b=Buffer.concat([hd,enc(nnew),enc(cnew),nb,Buffer.from(new Int32Array(ids).buffer),Buffer.from(new Float64Array(vals).buffer),...cb]);
 wr(b);bytes+=b.length;n++;
}}
if(fd!==1)fs.closeSync(fd);
const side=OUT==='-'?(process.env.SIDE||`/home/user/w/am/rev/fr/side_${process.pid}.json`):OUT+'.json';
fs.writeFileSync(side,JSON.stringify({names:[...names.keys()],cords:[...cnames.keys()],probs,frames:n}));
process.stderr.write(`${n} frames, ${names.size} nodes, ${cnames.size} cords, ${(bytes/1e6).toFixed(1)} MB, ${((Date.now()-t0)/1000).toFixed(1)} s; NaN ${Object.keys(probs.nan).length} quat ${Object.keys(probs.quat).length}\n`);
if(Object.keys(probs.nan).length)process.stderr.write('NaN: '+JSON.stringify(probs.nan).slice(0,3000)+'\n');
if(Object.keys(probs.quat).length)process.stderr.write('non unit quaternions: '+JSON.stringify(probs.quat).slice(0,3000)+'\n');
