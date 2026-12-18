import fs from 'fs';
const n=await import('/home/user/tw/web/js/net.js');const {WORDS:V}=await import('/home/user/tw/web/kin/W_geo.js');
const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
globalThis.fetch=async()=>({ok:true,arrayBuffer:async()=>fs.readFileSync('/home/user/tw/web/data/trainer.wasm').buffer});
const T=await n.Trainer.load('x');T.data(BOARD);
console.log('exports',Object.keys(T.X));
for(const f of ['dev_s0.json','kin/model.json']){
T.p.set(n.fromModel(JSON.parse(fs.readFileSync('/home/user/tw/web/'+f))));T.begin();
const P=Float32Array.from(T.p);console.log(f,'loss',T.ce.toFixed(4),'known',T.known);
const brk=new Int32Array(732),per=new Int32Array(56),lo=new Float32Array(732);let t0=performance.now();
for(let i=0;i<732;i++){T.p[i]=0;lo[i]=T.measure();const k=T.count();brk[i]=56-k;for(let f=0;f<56;f++)per[f]+=T.bad[f];T.p[i]=P[i]}
console.log('ms',(performance.now()-t0).toFixed(0));
const h={};for(const b of brk){const q=b===0?'0':b<3?'1-2':b<10?'3-9':b<30?'10-29':'30-56';h[q]=(h[q]||0)+1}console.log('facts broken when one number is set to 0:',h);
console.log('critical numbers per fact: min',Math.min(...per),'max',Math.max(...per),'mean',(per.reduce((a,b)=>a+b)/56).toFixed(1));
const grp={K:[0,48],Q:[48,120],V:[120,216],R:[216,312],W1:[312,408],b:[408,420],W2:[420,708],c:[708,732]};for(const g in grp){let s=0,c=0;for(let i=grp[g][0];i<grp[g][1];i++){s+=brk[i];if(brk[i])c++}console.log(g,'breaking',c,'of',grp[g][1]-grp[g][0])}
// random removal of m numbers
let sd=1;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
for(const m of [1,2,5,10,20,40,80,160,320]){let s=0,fl=0;const R=60;for(let r=0;r<R;r++){const id=new Set();while(id.size<m)id.add(rnd()*732|0);for(const i of id)T.p[i]=0;T.measure();s+=T.count();let a=T.answer([0,1,9,17,2]);T.p.set(P)}console.log('remove',m,'known',(s/R).toFixed(1))}
// rounding
for(const q of [100,50,20,10,8,5,4,3,2]){for(let i=0;i<732;i++)T.p[i]=Math.round(P[i]*q)/q;const l=T.measure();console.log('round to 1/'+q,'loss',l.toFixed(3),'known',T.count());T.p.set(P)}
}
