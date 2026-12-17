// single card steps: how fast does the loss fall, and does training still succeed afterwards?
import {Trainer,NP} from '../web/js/net.js';import fs from 'fs';
globalThis.fetch=async u=>({ok:true,arrayBuffer:async()=>{const b=fs.readFileSync(u);return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)}});
const T=await Trainer.load('../web/data/trainer.wasm');const DEF="YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY";const F=[...DEF].map(c=>'YNP'.indexOf(c));
T.data(F);const ctx=[0,1,9,17,2,3,4,5,1,9,0];const t=17;
const V='IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE'.split(' ');
let ok=0,N=+process.argv[2]||40;const LR=+process.argv[3]||.05,Qn=+process.argv[4]||.85;
for(let s=0;s<N;s++){T.seed(s*7+1);let r,n=0;do{T.random();r=T.read(ctx,t);n++}while(!(r.loss>3&&r.loss<3.95)&&n<200);
 const L=[r.loss.toFixed(2)],C=[(r.chance[t]*100).toFixed(1)];let cnt=null;
 for(let i=0;i<5;i++){const g=T.pull(ctx,t),a=Array.from(g,Math.abs).filter(x=>x>1e-7).sort((a,b)=>a-b),q=a[Math.floor(a.length*Qn)]||1;if(!cnt){cnt=[0,0,0];for(const x of g)cnt[Math.abs(x)/q<.02?2:x<0?0:1]++}for(let j=0;j<NP;j++)T.p[j]=Math.max(-1,Math.min(1,T.p[j]-LR*Math.max(-1,Math.min(1,g[j]/q))));const w=T.read(ctx,t);L.push(w.loss.toFixed(2));C.push((w.chance[t]*100).toFixed(1))}
 const top=r.L.indexOf(Math.max(...r.L));if(s<14)console.log('draws',n,'first guess',V[top],(r.chance[top]*100).toFixed(0)+'%','loss',L.join(' '),'chance',C.join(' '),'raise/lower/none',cnt.join('/'));
 T.begin();while(!T.done&&T.k<4000)T.step();if(T.done&&T.known===56)ok++;else console.log('  seed',s,'failed',T.k,T.known)}
console.log('trained afterwards',ok,'of',N);
