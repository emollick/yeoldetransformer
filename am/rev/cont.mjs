// continuity scan : every node of one station ; true discontinuities (jump does not shrink with the time step) inside cycles and at the seams
import {imp,Machine,VOC,model,TF,ids,pose,dist,qang,u} from './h.mjs';
const st=process.argv[2]||'A';const cyc=(process.argv[3]||'0,5,6,8').split(',').map(Number);const dt=+(process.argv[4]||.01);
const mod=await imp(`st_${st}.js`);
const M=new Machine(model(),VOC),Ps=M.session(ids('IS THE TEA HOT ?'),{Tfn:i=>TF[Math.min(i,12)],psi0:.4});
const at=(c,t)=>{const S=M.state(Ps[c],t);S.M=M;return pose([mod],S,M).n};
const J={};
function rec(n,kind,v,where){const k=n.replace(/\.\d+/g,'.#')+' '+kind;const e=J[k]??={n:0,max:0,at:''};e.n++;if(v>e.max){e.max=v;e.at=n+' @ '+where;}}
const rel=(a,b)=>{let [x,y,z,w]=u.qm([-a[0],-a[1],-a[2],a[3]],b);if(w<0){x=-x;y=-y;z=-z;w=-w;}const s=Math.hypot(x,y,z),g=2*Math.atan2(s,w),k=s>1e-9?g/s:2;return [x*k,y*k,z*k]};
let cand=[];
for(const c of cyc){if(c>=Ps.length)continue;const N=Math.round(24/dt);let f0=at(c,0);const keys=Object.keys(f0);let dp1=null,dr1=null,dp2=null,dr2=null;let prev=f0;
 for(let i=0;i<N;i++){const t2=Math.min(24-1e-9,(i+1)*dt),g=at(c,t2);const dp=new Float64Array(keys.length*3),dr=new Float64Array(keys.length*3);
  keys.forEach((n,j)=>{const a=prev[n],b=g[n];if(!b||!a){rec(n,'missing',1,`c${c} t${t2}`);return;}for(let q=0;q<3;q++)dp[j*3+q]=b.p[q]-a.p[q];const r=rel(a.q,b.q);for(let q=0;q<3;q++)dr[j*3+q]=r[q];});
  if(dp2)keys.forEach((n,j)=>{const D=(A,B)=>Math.hypot(A[j*3]-B[j*3],A[j*3+1]-B[j*3+1],A[j*3+2]-B[j*3+2]);
   if((D(dp1,dp2)>.0015&&D(dp1,dp)>.0015)||(D(dr1,dr2)>.06&&D(dr1,dr)>.06))cand.push([n,c,(i-1)*dt,i*dt]);});
  dp2=dp1;dr2=dr1;dp1=dp;dr1=dr;prev=g;}
 if(c+1<Ps.length){const a=at(c,24-1e-9),b=at(c+1,0);for(const n of keys){if(!b[n]){rec(n,'missing-seam',1,`c${c}`);continue;}const d=dist(a[n].p,b[n].p),q=qang(a[n].q,b[n].q);if(d>2e-5)rec(n,'SEAM pos',d,`c${c}`);if(q>2e-3)rec(n,'SEAM rot',q,`c${c}`);}}}
// bisect the candidates, grouped by interval
const gr={};for(const [n,c,a,b] of cand)(gr[`${c}|${a}|${b}`]??=[]).push(n);
function bisect(c,a,b,fa,fb,names){if(b-a<1e-6){for(const n of names){const d=dist(fa[n].p,fb[n].p),q=qang(fa[n].q,fb[n].q);if(d>2e-4)rec(n,'pos',d,`c${c} t${a.toFixed(4)}`);if(q>.01)rec(n,'rot',q,`c${c} t${a.toFixed(4)}`);}return;}
 const m=(a+b)/2,fm=at(c,m);for(const [x,y,fx,fy] of [[a,m,fa,fm],[m,b,fm,fb]]){const s=names.filter(n=>{const d=dist(fa[n].p,fb[n].p),q=qang(fa[n].q,fb[n].q),d1=dist(fx[n].p,fy[n].p),q1=qang(fx[n].q,fy[n].q);return (d>2e-4&&d1>.6*d)||(q>.01&&q1>.6*q);});if(s.length)bisect(c,x,y,fx,fy,s);}}
for(const k in gr){const [c,a,b]=k.split('|').map(Number);bisect(c,a,b,at(c,a),at(c,b),[...new Set(gr[k])]);}
console.log('station',st,'cycles',cyc.join(','),'nodes',Object.keys(at(0,1)).length,'candidates',cand.length,'time',process.uptime().toFixed(0)+'s');
for(const [k,e] of Object.entries(J).sort((a,b)=>b[1].max-a[1].max))console.log('  ',k.padEnd(28),'count',e.n,'max',e.max.toFixed(5),e.at);
