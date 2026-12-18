import fs from 'fs';import {Machine,run,C} from './core.js';
const f=process.argv[2];const m=JSON.parse(fs.readFileSync(f));
const V="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split(' ');
const ix=w=>V.indexOf(w);const M=new Machine(m,V);
const Fx={TEA:"YPNNYNN",CAT:"PNYPYYN",MOON:"NNPYYNP",TRAIN:"PYNNPNN",QUEEN:"PNPNYNN",CHEESE:"NNNYPNY",GHOST:"NYNNPPN",EGG:"YPNPYNY"};
let ok=0,t=0;for(let n of V.slice(9,17))V.slice(17).forEach((a,i)=>{const w={Y:[],N:['NOT'],P:['PERHAPS']}[Fx[n][i]];
 const want=["GREAT","QUESTION","!","THE",n,"IS",...w,a,"."].join(' ');const o=run(M,["IS","THE",n,a,"?"].map(ix)).map(i=>V[i]).join(' ');t++;if(o==want)ok++;else console.log(want,'|',o)});
console.log(f,ok,'/',t);
for(const T of [.5,1,2,4])for(let k=0;k<3;k++)console.log(T,run(M,["IS","THE","TEA","HOT","?"].map(ix),{T,psi:k*1.37+.2}).map(i=>V[i]).join(' '));
