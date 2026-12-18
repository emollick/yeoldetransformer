// the page's trainer: JavaScript and WebAssembly give the same numbers; trained numbers go through the live machine's kinematics
import fs from 'fs';globalThis.fetch=async u=>({ok:true,arrayBuffer:async()=>fs.readFileSync(u)});
const {Trainer,toModel,answerWords}=await import('/home/user/tw/web/js/net.js');const {Machine,run}=await import('/home/user/live/kin/core.js');
const VOC="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split(' ');
const FX="YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY";const F=[...FX].map(c=>'YNP'.indexOf(c));
const A=await Trainer.load('/home/user/tw/web/data/trainer.wasm');const B=new Trainer();B.X=null;B.init();
for(const T of[A,B]){T.seed(5);T.data(F);T.random()}
let d=0;for(let i=0;i<732;i++)d=Math.max(d,Math.abs(A.p[i]-B.p[i]));console.log('same start',d,'loss',A.ce,B.ce);
let t=performance.now();for(let k=0;k<30;k++)A.step();const ta=performance.now()-t;t=performance.now();for(let k=0;k<30;k++)B.step();const tb=performance.now()-t;d=0;for(let i=0;i<732;i++)d=Math.max(d,Math.abs(A.p[i]-B.p[i]));console.log('after 30 steps: largest difference',d.toFixed(5),'loss',A.ce.toFixed(5),B.ce.toFixed(5),'ms per step',(ta/30).toFixed(2),(tb/30).toFixed(2));
// gradient of one card against finite differences
{const E=A.E[7],g=A.pull(E.ctx,E.t);let w=0;for(let i=0;i<732;i+=5){const h=2e-3,p=A.p,k=p[i];const f=()=>{const r=A.read(E.ctx,E.t);return r.loss};p[i]=k+h;const a=f();p[i]=k-h;const b=f();p[i]=k;w=Math.max(w,Math.abs((a-b)/(2*h)-g[i]))}console.log('one card: largest gap to a finite difference (the margin term is not in the loss shown)',w.toFixed(3))}
while(!A.done&&A.k<3000)A.step();console.log('steps',A.k,'known',A.known,'kicks',A.kicks,'loss',A.ce.toFixed(4));
const M=new Machine(toModel(A.p),VOC);let ok=0;for(let k=0;k<56;k++){const n=k/7|0,a=k%7,q=[0,1,9+n,17+a,2];const o=run(M,q),w=answerWords(n,a,F[k]);if(o.join()===w.join())ok++;if(A.answer(q).join()!==w.join())console.log('trainer disagrees',k)}console.log('the machine answers',ok,'of 56 right');
