// right.mjs : which of the 56 questions the machine answers right after every round of its training -> data/right.json, 56 characters 0/1 for every round 0..800
import fs from 'fs';import {Machine,run} from './am/core.js';import {VOC} from './am/frame.mjs';import {atRound} from './kin.mjs';
const D=JSON.parse(fs.readFileSync(new URL('./data/cards.json',import.meta.url)));
const F=D.facts.map(s=>s.replace(/([?!.])/g,' $1').replace(/\s+/g,' ').trim().split(' ').map(x=>VOC.indexOf(x)));
// right = what the finished machine says to the same question (it says to all 56 what stands on the card)
const END=new Machine(atRound(800),VOC);const cut=f=>f.slice(0,f.indexOf(VOC.indexOf('?'))+1);const O=[];const R=F.map(f=>{const q=cut(f);return [...q,...run(END,q,{T:0})].join(' ')});
for(let r=0;r<=800;r++){const M=new Machine(atRound(r),VOC);O.push(F.map(f=>{const q=cut(f),o=[...q,...run(M,q,{T:0})];return o.join(' ')==R[F.indexOf(f)]?1:0}).join(''))}
fs.writeFileSync(new URL('./data/right.json',import.meta.url),JSON.stringify(O));
for(const i of [0,8,17,55])console.log(R[i].split(' ').map(x=>VOC[x]).join(' '));for(const r of [0,15,30,60,100,150,200,300,400,800])console.log(r,O[r].split('1').length-1);
