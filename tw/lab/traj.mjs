import fs from 'fs';
const {instance}=await WebAssembly.instantiate(fs.readFileSync('trainer.wasm'));const X=instance.exports;
for(const seed of process.argv.slice(2).map(Number)){
 let s=(seed*7919+13)>>>0;const rnd=()=>{s=(s+0x6D2B79F5)>>>0;let t=Math.imul(s^(s>>>15),1|s);t=(t+Math.imul(t^(t>>>7),61|t))^t;return ((t^(t>>>14))>>>0)/4294967296};const ga=()=>Math.sqrt(-2*Math.log(rnd()+1e-12))*Math.cos(6.283185307*rnd());
 const ex=[],fe=[];for(let n=0;n<8;n++)for(let q=0;q<7;q++){const c="YNP"[Math.floor(rnd()*3)],w=[0,1,9+n,17+q,2,3,4,5,1,9+n,0,...(c=='N'?[7]:c=='P'?[8]:[]),17+q,6];for(let m=5;m<w.length;m++){ex.push({ctx:w.slice(0,m),t:w[m]});fe.push(n*7+q)}}
 const I=new Int32Array(X.memory.buffer,X.examples(),ex.length*18);ex.forEach((e,i)=>{I[i*18]=e.ctx.length;e.ctx.forEach((c,j)=>I[i*18+1+j]=c);I[i*18+17]=e.t});
 const P=new Float32Array(X.memory.buffer,X.params(),732);const R=new Int32Array(X.memory.buffer,X.right(),640);
 for(let i=0;i<312;i++)P[i]=rnd()*2-1;for(let i=312;i<408;i++)P[i]=Math.max(-1,Math.min(1,ga()*.4));for(let i=408;i<420;i++)P[i]=rnd()*.5;for(let i=420;i<708;i++)P[i]=Math.max(-1,Math.min(1,ga()*.3));for(let i=708;i<732;i++)P[i]=0;
 X.begin(ex.length);const facts=()=>{const b=new Set();for(let i=0;i<ex.length;i++)if(!R[i])b.add(fe[i]);return 56-b.size};const bad=()=>{const c={};for(let i=0;i<ex.length;i++)if(!R[i]){const k=ex[i].ctx.length+'>'+ex[i].t;c[k]=(c[k]||0)+1}return JSON.stringify(c)};
 let t0=-1,o='seed '+seed;for(let k=0;k<2400;k++){const f=t0<0?0:(k-t0)/800;if(f>=1)break;const l=X.step(.02+(.0001-.02)*f,.9,10000);if(k%10===0){const F=facts();if(t0<0&&F===56&&k>=300)t0=k;if(k%100===0)o+=`\n  ${k} loss ${l.toFixed(4)} facts ${F} t0 ${t0} ${F<56&&k>200?bad():''}`}}console.log(o)}
