// common helpers of the reviewer's scripts
export const ROOT=process.env.AM||new URL('../',import.meta.url).pathname;
export const imp=f=>import(ROOT+f);
export const core=await imp('core.js'),fr=await imp('frame.mjs'),u=await imp('u.js');
export const {Machine,C}=core;export const VOC=fr.VOC;export const model=fr.model;
export const TF=[1.2,1.2,1.15,1.1,1.05,1.0,.9,.8,.7,.6,.5,.35,.15];
export const ids=s=>s.split(' ').map(w=>VOC.indexOf(w));
export const rot=u.rot;
export const pose=(mods,S,M)=>{const n={},k={};const out={node(a,p,q=[0,0,0,1]){n[a]={p,q}},cord(a,p,r,c){k[a]={p,r}}};for(const m of mods)m.place(S,out,M);return {n,k,S};};
export const Wp=(o,l)=>{const r=rot(o.q,l);return [o.p[0]+r[0],o.p[1]+r[1],o.p[2]+r[2]]};
export const Lp=(o,w)=>rot([-o.q[0],-o.q[1],-o.q[2],o.q[3]],w.map((e,i)=>e-o.p[i]));
export const dist=(a,b)=>Math.hypot(...a.map((e,i)=>e-b[i]));
export const qang=(a,b)=>2*Math.acos(Math.min(1,Math.abs(a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3])));
export function rng(seed){let s=seed>>>0;return ()=>{s=(s+0x6D2B79F5)>>>0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296}}
export function sdf(P,x,y){let d=1e9,ins=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const [ax,ay]=P[j],[bx,by]=P[i],dx=bx-ax,dy=by-ay,t=Math.min(1,Math.max(0,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy||1)));d=Math.min(d,Math.hypot(x-ax-t*dx,y-ay-t*dy));if((ay>y)!=(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)ins=!ins;}return ins?-d:d;}
