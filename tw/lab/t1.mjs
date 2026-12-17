import fs from 'fs';
const {instance}=await WebAssembly.instantiate(fs.readFileSync('trainer.wasm'));const X=instance.exports;
console.log(Object.keys(X));
const FX=["YPNNYNN","PNYPYYN","NNPYYNP","PYNNPNN","PNPNYNN","NNNYPNY","NYNNPPN","YPNPYNY"];
const ex=[];for(let n=0;n<8;n++)for(let a=0;a<7;a++){const c=FX[n][a],s=[0,1,9+n,17+a,2,3,4,5,1,9+n,0,...(c=='N'?[7]:c=='P'?[8]:[]),17+a,6];for(let m=5;m<s.length;m++)ex.push({ctx:s.slice(0,m),t:s[m]})}
const mem=new DataView(X.memory.buffer);const I=new Int32Array(X.memory.buffer,X.examples(),ex.length*18);ex.forEach((e,i)=>{I[i*18]=e.ctx.length;e.ctx.forEach((c,j)=>I[i*18+1+j]=c);I[i*18+17]=e.t});
const P=new Float32Array(X.memory.buffer,X.params(),732);let s=12345;const rnd=()=>{s=(s*1103515245+12345)&0x7fffffff;return s/0x7fffffff};const ga=()=>Math.sqrt(-2*Math.log(rnd()+1e-12))*Math.cos(6.283185307*rnd());
for(let i=0;i<312;i++)P[i]=rnd()*2-1;for(let i=312;i<408;i++)P[i]=Math.max(-1,Math.min(1,ga()*.4));for(let i=408;i<420;i++)P[i]=rnd()*.5;for(let i=420;i<708;i++)P[i]=Math.max(-1,Math.min(1,ga()*.3));for(let i=708;i<732;i++)P[i]=0;
X.begin(ex.length);const t=performance.now();let l;for(let k=0;k<4000;k++){l=X.step(.02+(.0001-.02)*k/4000,.9,10000);if(k%500==0)console.log(k,l)}console.log('end',l,X.measure(),'ms/step',(performance.now()-t)/4000);
const R=new Int32Array(X.memory.buffer,X.right(),ex.length);console.log(R.reduce((a,b)=>a+b,0),ex.length);
