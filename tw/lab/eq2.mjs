import fs from 'fs';import {Trainer} from '../web/js/net.js';
const BOARD=[...'YPNNYNNPNYPYYNNNPYYNPPYNNPNNPNPNYNNNNNYPNYNYNNPPNYPNPYNY'].map(c=>'YNP'.indexOf(c));
const A=new Trainer(),B=new Trainer();const {instance}=await WebAssembly.instantiate(fs.readFileSync('../web/data/trainer.wasm'));A.X=instance.exports;A.init();B.X=null;B.init();
for(const T of[A,B]){T.data(BOARD);T.seed(77);T.random()}
for(let i=1;i<=120;i++){A.step();B.step();if([1,2,3,5,10,20,40,60,80,120].includes(i)){let d=0,w=0,g=0;for(let k=0;k<732;k++){const e=Math.abs(A.p[k]-B.p[k]);if(e>d){d=e;w=k}g=Math.max(g,Math.abs(A.m[k]-B.m[k]))}console.log(i,'p',d.toExponential(2),'at',w,'m',g.toExponential(2),A.ce.toFixed(5),B.ce.toFixed(5))}}
