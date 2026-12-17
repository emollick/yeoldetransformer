// makes web/dia_dev.html: the diagrams alone, without the hall, for quick looks. Not published.
import fs from 'fs';
let h=fs.readFileSync('/home/user/tw/web/index.html','utf8');
h=h.replace(/<script type="module" src="js\/app\.js"><\/script>/,`<script type="module">
import {Dia} from './js/dia.js';import {Trainer,fromModel} from './js/net.js';import {V} from './js/dkit.js';
const Q=new URLSearchParams(location.search),BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
const T=await Trainer.load('data/trainer.wasm');T.data(BOARD);const ripe=Q.get('ripe')!=='0';
const wish=(k,f)=>[0,1,9+(k/7|0),17+k%7,2,3,4,5,1,9+(k/7|0),0,...(f===1?[7]:f===2?[8]:[]),17+k%7,6];
const card=()=>{const s=wish(0,BOARD[0]);return {ctx:s.slice(0,11),t:s[11],no:7,k:0}};
if(ripe)T.p.set(fromModel(await fetch('dev_s0.json').then(r=>r.json())));else{let i=0,r;do{T.seed(101*++i);T.random();r=T.read(card().ctx,card().t)}while(i<900&&!(r.loss>2.9&&r.loss<3.9&&T.ce>3.3&&T.ce<4.85))}
const visit={T,ripe,facts:BOARD.slice(),fk:0,card:card(),first:card,nudges:ripe?860:0,k0:0};
// snapshots of a training, as the page keeps them
if(ripe&&Q.get('hist')!=='0'){const U=await Trainer.load('data/trainer.wasm');U.data(BOARD);let i=0,r;do{U.seed(101*++i);U.random();r=U.read(card().ctx,card().t)}while(i<900&&!(r.loss>2.9&&r.loss<3.9&&U.ce>3.3&&U.ce<4.85));const H=[],snap=()=>{const q=new Int16Array(732);for(let i=0;i<732;i++)q[i]=Math.round(U.p[i]*32767);H.push(q)};snap();while(!U.done&&H.length<5000){U.step();snap()}visit.hist=H;visit.nudges=H.length-1}
document.querySelector('#veil').hidden=true;const root=document.querySelector('#dia');
const makers=fromModel(await fetch('kin/model.json').then(r=>r.json()));
window.DIA=new Dia({root,visit,makers,board:BOARD,fact:()=>0,hold(){},reduce:Q.get('move')!=='1',can:()=>true,see:v=>console.log('see',JSON.stringify(v))});window.READY=1;if(Q.get('d'))DIA.open(Q.get('d'));
</script>`);
fs.writeFileSync('/home/user/tw/web/dia_dev.html',h);
