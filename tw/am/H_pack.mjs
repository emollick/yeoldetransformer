// H_pack.mjs: H_cache/X.{json,bin} (raw meshes out of Blender) -> web/data/X.wasm + web/data/manifest.json, and web/kin/* (the kinematics, byte for byte).
// Run by export.py. Needs H_tools/node_modules (cd H_tools && npm i).
import fs from 'fs';import path from 'path';import zlib from 'zlib';import crypto from 'crypto';import {fileURLToPath} from 'url';
import {MeshoptEncoder,MeshoptSimplifier} from './H_tools/node_modules/meshoptimizer/index.js';
import {flatten} from './H_lod.mjs';
const H=path.dirname(fileURLToPath(import.meta.url)),SRC=process.env.AM_SRC||H,CACHE=H+'/H_cache',WEB=H+'/web',full=process.argv.includes('--full');
await MeshoptEncoder.ready;await MeshoptSimplifier.ready;
fs.mkdirSync(WEB+'/data',{recursive:true});fs.mkdirSync(WEB+'/kin',{recursive:true});
const sts=[...'ABCDEFG'].filter(x=>fs.existsSync(`${CACHE}/${x}.json`)&&fs.existsSync(`${SRC}/st_${x}.py`));
// ---- level of detail: absolute geometric error in metres. The page picks by projected size (error < about 0.7 px)
const LOD_ERR=[.0003,.0008,.0017,.0034,.007],NLOD=LOD_ERR.length+1;
// ---- growable byte writer
class W{constructor(){this.b=Buffer.alloc(1<<16);this.n=0}need(k){if(this.n+k>this.b.length){const c=Buffer.alloc(Math.max(this.b.length*2,this.n+k));this.b.copy(c,0,0,this.n);this.b=c}}
 u8(x){this.need(1);this.b[this.n++]=x&255}
 varint(x){this.need(5);while(x>127){this.b[this.n++]=(x&127)|128;x>>>=7}this.b[this.n++]=x}
 out(){return this.b.subarray(0,this.n)}}
const zz=x=>x<0?-2*x-1:2*x;
function octEnc(x,y,z){ // best of four roundings, 8 bit
 const s=1/(Math.abs(x)+Math.abs(y)+Math.abs(z));let u=x*s,v=y*s;if(z<0){const a=(1-Math.abs(v))*(u>=0?1:-1),b=(1-Math.abs(u))*(v>=0?1:-1);u=a;v=b}
 let best=-2,bu=0,bv=0;const fu=Math.floor(u*127),fv=Math.floor(v*127);
 for(let i=0;i<2;i++)for(let j=0;j<2;j++){const a=Math.max(-127,Math.min(127,fu+i)),b=Math.max(-127,Math.min(127,fv+j));const n=octDec(a,b);const d=n[0]*x+n[1]*y+n[2]*z;if(d>best){best=d;bu=a;bv=b}}
 return [bu,bv]}
function octDec(a,b){let x=a/127,y=b/127,z=1-Math.abs(x)-Math.abs(y);if(z<0){const u=(1-Math.abs(y))*(x>=0?1:-1),v=(1-Math.abs(x))*(y>=0?1:-1);x=u;y=v}const l=Math.hypot(x,y,z)||1;return [x/l,y/l,z/l]}
// ---- material palette shared by all stations
const pal=[],pix=new Map();
const palId=m=>{const k=JSON.stringify([m.name,m.color,m.metal,m.rough,m.emit,m.alpha,m.trans]);if(!pix.has(k)){pix.set(k,pal.length);pal.push(m)}return pix.get(k)};
// every PAL entry first (cords may use any of them), in a stable order
for(const [k,[c,me,ro]] of Object.entries(JSON.parse(fs.readFileSync(CACHE+'/pal.json'))))palId({name:k,color:c,metal:me,rough:ro,coat:['enamel','green','porcelain','black'].includes(k)?.5:0,emit:[0,0,0],alpha:1,trans:0});
const files=[];let totV=0,totT=new Array(NLOD).fill(0),totBytes=0;
for(const x of sts){
 const J=JSON.parse(fs.readFileSync(`${CACHE}/${x}.json`)),raw=fs.readFileSync(`${CACHE}/${x}.bin`);
 const ab=raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length);const lut=J.mats.map(palId);
 const used=new Map();for(const n of J.nodes)used.set(n[1],(used.get(n[1])||0)+1);for(const s of J.statics)used.set(s[1],(used.get(s[1])||0)+1);
 const pl=new W(),ph=new W(),nr=new W(),mt=new W(),ix=new W();const meshes=[];let sv=0,added=0,st=new Array(NLOD).fill(0);const remapMesh=new Map();
 // identical meshes (same bytes) are merged
 const seen=new Map();
 J.meshes.forEach((m,mi)=>{if(!used.has(mi))return;
  const P=new Float32Array(ab,m.o,m.nv*3),N=new Float32Array(ab,m.o+m.nv*12,m.nv*3),I0=new Uint32Array(ab,m.o+m.nv*24,m.ni),M=new Uint8Array(ab,m.o+m.nv*24+m.ni*4,m.nv),F=new Uint8Array(ab,m.o+m.nv*25+m.ni*4,m.nv);
  const hash=crypto.createHash('md5').update(raw.subarray(m.o,m.o+m.nv*24+m.ni*4)).update(F).update(Buffer.from(M.map(k=>lut[k]))).digest('hex');
  if(seen.has(hash)){remapMesh.set(mi,seen.get(hash));return}
  let I=new Uint32Array(I0);let [rm,uniq]=MeshoptEncoder.reorderMesh(I,true,true);
  let p=new Float32Array(uniq*3),n=new Float32Array(uniq*3),mm=new Uint8Array(uniq),ff=new Uint8Array(uniq);
  for(let i=0;i<m.nv;i++){const j=rm[i];if(j===0xffffffff)continue;for(let k=0;k<3;k++){p[j*3+k]=P[i*3+k];n[j*3+k]=N[i*3+k]}mm[j]=lut[M[i]];ff[j]=F[i]}
  // bounds
  const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(let i=0;i<uniq;i++)for(let k=0;k<3;k++){const e=p[i*3+k];if(e<lo[k])lo[k]=e;if(e>hi[k])hi[k]=e}
  const c=lo.map((e,k)=>(e+hi[k])/2);let rad=0;for(let i=0;i<uniq;i++)rad=Math.max(rad,Math.hypot(p[i*3]-c[0],p[i*3+1]-c[1],p[i*3+2]-c[2]));
  const ext=Math.max(hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2]);const q=Math.max(ext/65000,Math.min(6e-5,Math.max(1e-5,ext/16000)));
  // LODs: index-only, on the same vertices
  const lods=[I];let prev=I;
  for(const e of LOD_ERR){if(prev.length<72)break;
   let r=MeshoptSimplifier.simplify(I,p,3,12,e,e<.0015?['ErrorAbsolute','Prune']:['ErrorAbsolute','Prune','Permissive'])[0];
   if(r.length>prev.length*.5&&e>.003){const sc=MeshoptSimplifier.getScale(p,3);const s=MeshoptSimplifier.simplifySloppy(I,p,3,null,Math.floor(prev.length/3*.35)*3,e/Math.max(sc,1e-6))[0];if(s.length>=12&&s.length<r.length*.8)r=s}
   if(r.length<prev.length*.82&&r.length>=3){r=new Uint32Array(r);lods.push(r);prev=r}else lods.push(null)}
  // vertices: the mesh's own; then, for thin sheets, twins that look the other way; then corners of flat faces for the simpler levels (H_lod.mjs)
  {const tw=new Map(),from=[];const back=L=>{const o=[];for(let t=0;t<L.length;t+=3)if(flag(L[t]))for(const v of [L[t],L[t+2],L[t+1]]){if(!tw.has(v)){tw.set(v,next++);from.push(v)}o.push(tw.get(v))}if(!o.length)return L;const A=new Uint32Array(L.length+o.length);A.set(L);A.set(o,L.length);return A};
   let next=uniq,flag=v=>ff[v];const own=lods[0];lods[0]=back(own);const n0=from.length,base=uniq+n0,own0=lods[0];lods[0]=own;const {src,nn}=flatten(p,n,mm,ff,uniq,lods,LOD_ERR,base);lods[0]=own0;
   next=base+src.length;flag=v=>v<uniq?ff[v]:v>=base&&ff[src[v-base]];for(let l=1;l<lods.length;l++)if(lods[l])lods[l]=back(lods[l]);
   if(next>uniq){const p2=new Float32Array(next*3),n2=new Float32Array(next*3),m2=new Uint8Array(next);p2.set(p);n2.set(n);m2.set(mm);
    const put=(j,v,N,s)=>{for(let k=0;k<3;k++){p2[j*3+k]=p[v*3+k];n2[j*3+k]=s*(N?N[k]:n[v*3+k])}m2[j]=mm[v]};
    src.forEach((v,i)=>put(base+i,v,nn[i],1));from.forEach((v,i)=>{const j=i<n0?uniq+i:base+src.length+i-n0;if(v<uniq)put(j,v,null,-1);else put(j,src[v-base],nn[v-base],-1)});
    added+=src.length;if(process.env.SHOWADD&&src.length>2000)console.log('   ',x,'mesh',mi,'verts',uniq,'+',src.length,'tris',lods.map(l=>l?l.length/3:0).join('/'));p=p2;n=n2;mm=m2;uniq=next}
   I=lods[0]}
  // vertices
  let a=[0,0,0];for(let k=0;k<3;k++){let pv=0;for(let i=0;i<uniq;i++){const v=Math.round((p[i*3+k]-lo[k])/q);const d=(v-pv)|0;pv=v;const z=zz(((d+32768)&65535)-32768);pl.u8(z&255);ph.u8(z>>8)}}
  for(let k=0;k<2;k++){let pv=0;for(let i=0;i<uniq;i++){const o=octEnc(n[i*3],n[i*3+1],n[i*3+2])[k];nr.u8((o-pv)&255);pv=o}}
  for(let i=0;i<uniq;i++)mt.u8(mm[i]);
  // indices
  let hw=0;for(const i of I){ix.varint(hw-i);if(i===hw)hw++}
  const nI=[I.length];for(let l=1;l<lods.length;l++){const L=lods[l];if(!L){nI.push(0);continue}nI.push(L.length);let pv=0;for(const i of L){ix.varint(zz(i-pv));pv=i}}
  const id=meshes.length;meshes.push([uniq,nI,lo.map(e=>+e.toFixed(6)),+q.toPrecision(7),c.map(e=>+e.toFixed(5)),+rad.toFixed(5)]);remapMesh.set(mi,id);seen.set(hash,id);sv+=uniq;
  let cur=0;for(let l=0;l<NLOD;l++){const k=lods[l]?l:cur;if(lods[l])cur=l;st[l]+=lods[cur].length/3}
 });
 const nodes=J.nodes.map(([n,m,s])=>{const o=[n,remapMesh.get(m)];if(s&&s.some(e=>Math.abs(e-1)>1e-4))o.push(s);return o});
 const stM=new Float32Array(J.statics.length*12);J.statics.forEach((s,i)=>stM.set(s[2],i*12));
 const hdr={st:x,meshes,nodes,statics:J.statics.map(s=>remapMesh.get(s[1])),sn:x==='G'?J.statics.map(s=>s[0]):undefined,len:[pl.n,ph.n,nr.n,mt.n,ix.n]};
 const hj=Buffer.from(JSON.stringify(hdr));const pad=Buffer.alloc((4-((hj.length+4)&3))&3,32);const h4=Buffer.alloc(4);h4.writeUInt32LE(hj.length+pad.length);
 const body=Buffer.concat([h4,hj,pad,Buffer.from(stM.buffer),pl.out(),ph.out(),nr.out(),mt.out(),ix.out()]);
 const z=zlib.deflateSync(body,{level:9,memLevel:9});
 // wrap: wasm module with a single custom section named "am"
 const leb=n=>{const o=[];do{let b=n&127;n>>>=7;if(n)b|=128;o.push(b)}while(n);return Buffer.from(o)};
 const nm=Buffer.from([2,0x61,0x6d]);const wasm=Buffer.concat([Buffer.from([0,0x61,0x73,0x6d,1,0,0,0,0]),leb(nm.length+z.length),nm,z]);
 fs.writeFileSync(`${WEB}/data/${x}.wasm`,wasm);
 files.push({st:x,file:`data/${x}.wasm`,bytes:wasm.length,h:crypto.createHash('md5').update(wasm).digest('hex').slice(0,8),nodes:nodes.length,statics:J.statics.length});
 const inst=new Array(NLOD).fill(0);for(const [mi,k] of used){const id=remapMesh.get(mi);if(id==null)continue;let cur=0;for(let l=0;l<NLOD;l++){if(meshes[id][1][l])cur=l;inst[l]+=k*meshes[id][1][cur]/3}}
 console.log(`[${x}] ${meshes.length} meshes, ${sv} verts (${added} for flat faces), unique tris per LOD ${st.join('/')}, drawn tris per LOD ${inst.map(e=>Math.round(e)).join('/')}, ${nodes.length} nodes, ${J.statics.length} statics -> ${(wasm.length/1e6).toFixed(2)} MB (raw ${(body.length/1e6).toFixed(1)})`);
 totV+=sv;totBytes+=wasm.length;inst.forEach((e,i)=>totT[i]+=e);
}
for(const f of fs.readdirSync(WEB+'/data'))if(/\.wasm$/.test(f)&&!files.some(e=>e.file==='data/'+f))fs.rmSync(WEB+'/data/'+f); // stations that no longer exist
fs.writeFileSync(WEB+'/data/manifest.json',JSON.stringify({files,mats:pal,built:new Date().toISOString().slice(0,16)}));
// ---- kinematics, unmodified, with whatever local modules they import
const done=new Set();
function copy(f){if(done.has(f))return;done.add(f);let s=SRC+'/'+f;if(!fs.existsSync(s))s=H+'/'+f;if(!fs.existsSync(s)){console.log('missing import',f);return}
 if(f==='frame.mjs'){fs.writeFileSync(WEB+'/kin/frame.mjs',`// browser stand-in for frame.mjs (which reads files): same exports the stations may import\nexport const VOC=${JSON.stringify("IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split(' '))};\nexport const model=()=>globalThis.AM_MODEL;\n`);return}
 const t=fs.readFileSync(s,'utf8');fs.mkdirSync(path.dirname(WEB+'/kin/'+f),{recursive:true});fs.copyFileSync(s,WEB+'/kin/'+f);
 for(const m of t.matchAll(/(?:from|import)\s*\(?\s*['"]\.\/([^'"]+)['"]/g))copy(m[1]);}
for(const f of fs.readdirSync(WEB+'/kin'))fs.rmSync(WEB+'/kin/'+f,{recursive:true});
copy('core.js');copy('u.js');copy('model.json');for(const x of sts)if(fs.existsSync(`${SRC}/st_${x}.js`))copy(`st_${x}.js`);
fs.writeFileSync(WEB+'/kin/index.js','// generated by H_pack.mjs: the stations that exist\n'+sts.filter(x=>fs.existsSync(`${SRC}/st_${x}.js`)).map(x=>`import * as ${x} from './st_${x}.js';`).join('\n')+`\nexport const stations={${sts.filter(x=>fs.existsSync(`${SRC}/st_${x}.js`)).join(',')}};\n`);
console.log(`total ${(totBytes/1e6).toFixed(2)} MB in ${files.length} files, ${totV} verts, drawn tris per LOD ${totT.map(e=>Math.round(e)).join('/')}; kin: ${fs.readdirSync(WEB+'/kin').join(' ')}`);
// ---- check: the stations run, and the names they place are the names Blender built
const nodes=new Set();for(const x of sts)for(const n of JSON.parse(fs.readFileSync(`${CACHE}/${x}.json`)).nodes)nodes.add(n[0]);
globalThis.AM_MODEL=JSON.parse(fs.readFileSync(WEB+'/kin/model.json'));
const V="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split(' ');
const {Machine}=await import(WEB+'/kin/core.js');const M=new Machine(globalThis.AM_MODEL,V);
const Ps=M.session("IS THE TEA HOT ?".split(' ').map(w=>V.indexOf(w)),{T:.6});
for(const x of sts){const f=WEB+`/kin/st_${x}.js`;if(!fs.existsSync(f)){console.log(`[${x}] no kinematics yet`);continue}
 const placed=new Set(),miss=new Set();let cords=new Map(),err=null,ms=0,nf=0,bad=new Set();
 try{const mod=await import(f);for(const ci of [0,2,4,5,7,Ps.length-1])for(const t of [0,.3,.5,.7,1.2,1.5,1.7,6.95,9.3,16.99,17.2,17.8,18.1,18.5,18.79,19.5,20.5,21.5,22.2,22.5,22.7,23.4,23.99]){
   const S=M.state(Ps[ci],t);S.M=M;const t0=performance.now();mod.place(S,{node(n,p,q){placed.add(n);if(!nodes.has(n))miss.add(n);if([...p,...(q||[])].some(e=>!Number.isFinite(e)))bad.add(n)},cord(n,p){cords.set(n,Math.max(cords.get(n)||0,p.length));if(p.some(e=>e.some(v=>!Number.isFinite(v))))bad.add('cord '+n)}},M);ms+=performance.now()-t0;nf++}}catch(e){err=e}
 const mine=[...nodes].filter(n=>n.startsWith(x+'.')),un=mine.filter(n=>!placed.has(n));
 console.log(`[${x}] kinematics ${(ms/Math.max(1,nf)).toFixed(2)} ms/frame, places ${placed.size} of ${mine.length} nodes, ${cords.size} cords (${[...cords.values()].reduce((a,b)=>a+b,0)} points)`+(miss.size?`; NOT BUILT: ${miss.size} e.g. ${[...miss].slice(0,4)}`:'')+(un.length?`; NEVER PLACED: ${un.length} e.g. ${un.slice(0,4)}`:'')+(bad.size?`; NaN: ${[...bad].slice(0,5)}`:'')+(err?`; ERROR ${err.stack.split('\n').slice(0,3).join(' | ')}`:''));}
