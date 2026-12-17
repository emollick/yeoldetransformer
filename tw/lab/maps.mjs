import fs from 'fs';
const n=await import('/home/user/tw/web/js/net.js');const {WORDS:V}=await import('/home/user/tw/web/kin/W_geo.js');
const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
globalThis.fetch=async()=>({ok:true,arrayBuffer:async()=>fs.readFileSync('/home/user/tw/web/data/trainer.wasm').buffer});
const T=await n.Trainer.load('x');T.data(BOARD);
const O=n.OFF,name=i=>i<48?`K ${V[i>>1]} ${i&1}`:i<120?`Q ${V[(i-48)/3|0]} ${(i-48)%3}`:i<216?`V ${V[(i-120)>>2]} ${(i-120)&3}`:i<312?`R ${V[(i-216)>>2]} ${(i-216)&3}`:i<408?`W1 row${(i-312)>>3} col${(i-312)&7}`:i<420?`b ${i-408}`:i<708?`W2 ${V[(i-420)/12|0]} row${(i-420)%12}`:`c ${V[i-708]}`;
const mode=process.argv[2]||'rand';
if(mode==='rand'){T.seed(12345);T.random()}else{T.p.set(n.fromModel(JSON.parse(fs.readFileSync('/home/user/tw/web/dev_s0.json'))));T.begin()}
console.log('loss',T.ce);
const P=Float32Array.from(T.p);
// range of the loss along each number
const R=[];for(let i=0;i<732;i++){let lo=1e9,hi=-1e9,at=0;for(let k=0;k<=8;k++){T.p[i]=-1+k/4;const l=T.measure();if(l<lo){lo=l;at=-1+k/4}if(l>hi)hi=l}T.p[i]=P[i];R.push([hi-lo,i,lo,hi,at])}
R.sort((a,b)=>b[0]-a[0]);for(const r of R.slice(0,25))console.log(name(r[1]).padEnd(20),'range',r[0].toFixed(2),'lo',r[2].toFixed(2),'at',r[4],'hi',r[3].toFixed(2),'now',P[r[1]].toFixed(2));
const map=(a,b,N=21)=>{const o=[];for(let y=N-1;y>=0;y--){const row=[];for(let x=0;x<N;x++){T.p[a]=-1+2*x/(N-1);T.p[b]=-1+2*y/(N-1);row.push(T.measure())}o.push(row)}T.p[a]=P[a];T.p[b]=P[b];return o};
const show=(a,b)=>{const m=map(a,b),f=m.flat(),lo=Math.min(...f),hi=Math.max(...f);console.log(`\nx: ${name(a)}  y: ${name(b)}  lo ${lo.toFixed(2)} hi ${hi.toFixed(2)}`);for(const r of m)console.log(r.map(v=>' .:-=+*#%@'[Math.min(9,Math.floor((v-lo)/(hi-lo+1e-9)*10))]).join(''))};
const top=R.slice(0,40).map(r=>r[1]);const pairs=[[top[0],top[1]],[top[0],top[2]],[top[1],top[3]]];
const w1=R.filter(r=>r[1]>=312&&r[1]<408).map(r=>r[1]),w2=R.filter(r=>r[1]>=420&&r[1]<708).map(r=>r[1]),v=R.filter(r=>r[1]>=120&&r[1]<216).map(r=>r[1]),c=R.filter(r=>r[1]>=708).map(r=>r[1]),q=R.filter(r=>r[1]<120).map(r=>r[1]);
// pairs where a W1 feeds the same row as a W2
for(const a of w1.slice(0,6)){const h=(a-312)>>3;const b=w2.find(i=>(i-420)%12===h);if(b!=null)pairs.push([a,b])}
pairs.push([v[0],w1[0]],[c[0],c[1]],[q[0],q[1]],[v[0],v[1]]);
for(const [a,b] of pairs)show(a,b);
