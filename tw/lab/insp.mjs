import fs from 'fs';
const n=await import('/home/user/tw/web/js/net.js');const {WORDS:V}=await import('/home/user/tw/web/kin/W_geo.js');
const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
globalThis.fetch=async()=>({ok:true,arrayBuffer:async()=>fs.readFileSync('/home/user/tw/web/data/trainer.wasm').buffer});
const T=await n.Trainer.load('x');T.data(BOARD);
const m=JSON.parse(fs.readFileSync('/home/user/tw/web/'+(process.argv[2]||'dev_s0.json')));T.p.set(n.fromModel(m));T.begin();console.log('loss',T.ce.toFixed(4),'known',T.known);
const show=ctx=>{const r=T.read(ctx,-1);const top=r.L.map((x,i)=>[x,i]).sort((a,b)=>b[0]-a[0]).slice(0,4);console.log(ctx.map((w,j)=>V[w]+':'+r.a[j].toFixed(2)).join(' '),'=>',top.map(([x,i])=>V[i]+' '+x.toFixed(2)+' '+(100*r.chance[i]).toFixed(1)+'%').join(' | '))};
for(const [a,b] of [[9,17],[10,19],[11,20]]){const q=[0,1,a,b,2],s=q.concat(T.answer(q));for(let k=5;k<s.length;k++)show(s.slice(0,k));console.log()}
const t0=performance.now();for(let i=0;i<200;i++)T.measure();console.log('measure',((performance.now()-t0)/200).toFixed(3),'ms');
const t1=performance.now();for(let i=0;i<2000;i++)T.read([0,1,9,17,2,3,4,5,1,9,0],7);console.log('read',((performance.now()-t1)/2000).toFixed(4),'ms');
