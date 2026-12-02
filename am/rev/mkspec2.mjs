import fs from 'fs';const SRC='/home/user/w/am/rev/src/';
const {Machine}=await import(SRC+'core.js');const {VOC,model}=await import(SRC+'frame.mjs');
const TF=i=>Math.max(0,[1.2,1.2,1.15,1.1,1.05,1.0,.9,.8,.7,.6,.5,.35,.15][i]??0);
const M=new Machine(model(),VOC);const Ps=M.session("IS THE TEA HOT ?".split(' ').map(x=>VOC.indexOf(x)),{Tfn:TF,psi0:.4});
const out=[];
for(const c of (process.argv[2]||'0,4,5,8,11,12').split(',').map(Number)){
 const S=M.state(Ps[c],20),td=S.arrive;const T=new Set();const add=(a,b,d)=>{for(let x=a;x<b-1e-9;x+=d)T.add(+x.toFixed(4));};
 add(0,1.2,.01);add(1.2,17,.02);add(17,24,.01);add(td-.05,td+.27,.002);add(18.3,18.8,.005);add(22.55,23.02,.005);T.add(23.9999);
 out.push([c,[...T].sort((a,b)=>a-b)]);console.error(c,VOC[Ps[c].choice],'td',td.toFixed(3),T.size);}
fs.writeFileSync(process.argv[3]||'spec2.json',JSON.stringify(out));
