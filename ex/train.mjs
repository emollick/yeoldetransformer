// The machines of the film, trained with the recipe of the training works' page (tw/web/js/net.js).
//   node ex/train.mjs SEED [NOUN ADJECTIVE] OUT.json [TRACK.json]     NOUN ADJECTIVE: the card that is left out;  TRACK: the 732 numbers after every round
import fs from 'fs';import {register} from 'node:module';
const TW=new URL('../tw/web/',import.meta.url);
const {Trainer,toModel,makeExamples,RECIPE}=await import(new URL('js/net.js',TW));
export const VOC="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split(' ');
export const BOARD=["YPNNYNN","PNYPYYN","NNPYYNP","PYNNPNN","PNPNYNN","NNNYPNY","NYNNPPN","YPNPYNY"].join('').split('').map(c=>'YNP'.indexOf(c));
export async function run(seed,skip=-1,track=null){const T=new Trainer();const {instance}=await WebAssembly.instantiate(fs.readFileSync(new URL('data/trainer.wasm',TW)));T.X=instance.exports;T.init();T.data(BOARD);
  if(skip>=0){const E=T.E=T.E.filter(e=>e.fact!==skip);const I=new Int32Array(T.X.memory.buffer,T.X.examples(),640*18);I.fill(0);E.forEach((e,i)=>{I[i*18]=e.ctx.length;e.ctx.forEach((c,j)=>I[i*18+1+j]=c);I[i*18+17]=e.t})}
  T.seed(seed);T.random();const L=[];const rec=()=>{if(track)track.push({k:T.k,p:Array.from(T.p),ce:T.ce,known:T.known})};rec();while(!T.done&&T.k<20000){T.step();rec()}return T}
if(process.argv[1].endsWith('train.mjs')){const a=process.argv.slice(2),seed=+a[0];let skip=-1,i=1;if(VOC.includes(a[1])){skip=(VOC.indexOf(a[1])-9)*7+VOC.indexOf(a[2])-17;i=3}
  const tr=a[i+1]?[]:null,T=await run(seed,skip,tr);T.measure();console.log('seed',seed,'left out',skip,'cards',T.E.length,'rounds',T.k,'shakes',T.kicks,'known',T.count(),'loss',T.ce.toFixed(4),'perplexity',Math.exp(T.ce).toFixed(3));
  fs.writeFileSync(a[i],JSON.stringify(toModel(T.p)));if(tr)fs.writeFileSync(a[i+1],JSON.stringify(tr))}
