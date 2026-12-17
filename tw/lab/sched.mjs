import fs from 'fs';
const {instance}=await WebAssembly.instantiate(fs.readFileSync('trainer.wasm'));const X=instance.exports;
const [,,kind,S0,S1,...A]=process.argv;const a=A.map(Number);
const res=[];
const list=S0.includes(',')?S0.split(',').map(Number):Array.from({length:S1-S0},(_,i)=>+S0+i);for(const seed of list){
 let s=(seed*7919+13)>>>0;const rnd=()=>{s=(s+0x6D2B79F5)>>>0;let t=Math.imul(s^(s>>>15),1|s);t=(t+Math.imul(t^(t>>>7),61|t))^t;return ((t^(t>>>14))>>>0)/4294967296};const ga=()=>Math.sqrt(-2*Math.log(rnd()+1e-12))*Math.cos(6.283185307*rnd());
 const ex=[],fe=[];for(let n=0;n<8;n++)for(let q=0;q<7;q++){const c="YNP"[Math.floor(rnd()*3)],w=[0,1,9+n,17+q,2,3,4,5,1,9+n,0,...(c=='N'?[7]:c=='P'?[8]:[]),17+q,6];for(let m=5;m<w.length;m++){ex.push({ctx:w.slice(0,m),t:w[m]});fe.push(n*7+q)}}
 const I=new Int32Array(X.memory.buffer,X.examples(),ex.length*18);ex.forEach((e,i)=>{I[i*18]=e.ctx.length;e.ctx.forEach((c,j)=>I[i*18+1+j]=c);I[i*18+17]=e.t});
 const P=new Float32Array(X.memory.buffer,X.params(),732);const R=new Int32Array(X.memory.buffer,X.right(),640);
 const kq=+(process.env.KQ||1),vr=+(process.env.VR||1);for(let i=0;i<312;i++)P[i]=(rnd()*2-1)*(i<120?kq:vr);for(let i=312;i<408;i++)P[i]=Math.max(-1,Math.min(1,ga()*.4));for(let i=408;i<420;i++)P[i]=rnd()*.5;for(let i=420;i<708;i++)P[i]=Math.max(-1,Math.min(1,ga()*.3));for(let i=708;i<732;i++)P[i]=0;
 X.begin(ex.length);const facts=()=>{const b=new Set();for(let i=0;i<ex.length;i++)if(!R[i])b.add(fe[i]);return 56-b.size};
 let k=0,l=0,first=0,N=a[0];
 if(kind==='lin'){for(;k<N;k++){l=X.step(a[1]+(a[2]-a[1])*k/N,.9,10000);if(!first&&k%10===0&&facts()===56)first=k}}
 if(kind==='hold'){for(;k<N;k++){const f=Math.max(0,(k-a[3])/(N-a[3]));l=X.step(a[1]+(a[2]-a[1])*f,.9,10000);if(!first&&k%10===0&&facts()===56)first=k}}
 if(kind==='adapt'){let t0=-1;for(;k<a[4];k++){const f=t0<0?0:(k-t0)/a[3];if(f>=1)break;l=X.step(a[1]+(a[2]-a[1])*f,.9,10000);if(k%10===0){const F=facts();if(!first&&F===56)first=k;if(t0<0&&F===56&&k>=a[0])t0=k}}}
 if(kind==='kick'){let t0=-1,best=0,bk=0,kicks=0;for(;k<a[4];k++){const f=t0<0?0:(k-t0)/a[3];if(f>=1)break;l=X.step(a[1]+(a[2]-a[1])*f,.9,10000);if(k%10===0){const F=facts();if(F>best){best=F;bk=k}if(!first&&F===56)first=k;if(t0<0&&F===56&&k>=a[0])t0=k;if(t0<0&&k>=500&&k-bk>=250){kicks++;bk=k;for(let i=0;i<120;i++)P[i]=P[i]*.3+(rnd()*2-1)*.4;best=0}}}if(kicks)console.log('  seed',seed,'kicks',kicks,'first',first,'steps',k)}
 if(kind==='hyp'){let t0=-1,lr=0,l0=0;for(;k<a[4];k++){if(t0<0)lr=a[1]/(1+k/a[2]);else{const f=(k-t0)/a[3];if(f>=1)break;lr=l0+(.0001-l0)*f}l=X.step(lr,.9,10000);if(k%10===0){const F=facts();if(!first&&F===56)first=k;if(t0<0&&F===56&&k>=a[0]){t0=k;l0=lr}}}}
 l=X.measure();res.push({seed,F:facts(),l,first,k})}
const g=res.filter(r=>r.F===56).length;const m=f=>res.reduce((a,r)=>a+f(r),0)/res.length;console.log(kind,A.join(' '),'good',g,'/',res.length,'facts min',Math.min(...res.map(r=>r.F)),'mean loss',m(r=>r.l).toFixed(4),'max loss',Math.max(...res.map(r=>r.l)).toFixed(4),'first56 mean',m(r=>r.first).toFixed(0),'max',Math.max(...res.map(r=>r.first)),'steps',m(r=>r.k).toFixed(0),'bad',res.filter(r=>r.F<56).map(r=>r.seed+':'+r.F).join(' '));
