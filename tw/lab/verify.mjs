// run a trained model through the live machine's own kinematics (core.js)
import fs from 'fs';import {Machine,run,C} from '/home/user/live/kin/core.js';
const V="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split(' ');const ix=w=>V.indexOf(w);
const Fx={TEA:"YPNNYNN",CAT:"PNYPYYN",MOON:"NNPYYNP",TRAIN:"PYNNPNN",QUEEN:"PNPNYNN",CHEESE:"NNNYPNY",GHOST:"NYNNPPN",EGG:"YPNPYNY"};
for(const f of process.argv.slice(2)){const m=JSON.parse(fs.readFileSync(f));const M=new Machine(m,V);let ok=0,gap=9,rl=9,rh=-9,xm=0,ym=0;const bad=[];
 for(const n of V.slice(9,17))V.slice(17).forEach((a,i)=>{const w={Y:[],N:['NOT'],P:['PERHAPS']}[Fx[n][i]];const q=["IS","THE",n,a,"?"],want=["GREAT","QUESTION","!","THE",n,"IS",...w,a,"."];
  const o=run(M,q.map(ix)).map(i=>V[i]).join(' ');if(o===want.join(' '))ok++;else bad.push(want.join(' ')+' | '+o);
  const s=[...q,...want].map(ix);for(let k=5;k<s.length;k++){const P=M.plan(s.slice(0,k));const R=P.reads[15].x1,u=M.mlp(R,P.r);const t=u.L[s[k]];const b=Math.max(...u.L.filter((_,v)=>v!==s[k]));gap=Math.min(gap,t-b);rl=Math.min(rl,...u.L);rh=Math.max(rh,...u.L);xm=Math.max(xm,...R.map(Math.abs));ym=Math.max(ym,...u.y)}});
 console.log(f,ok+'/56','gap',gap.toFixed(3),'=',(gap*80).toFixed(1)+' mm','trainer said',m.gap,'rods',(rl*80).toFixed(0),(rh*80).toFixed(0),'mm x',xm.toFixed(2),'y',ym.toFixed(2));bad.slice(0,3).forEach(b=>console.log('   ',b))}
