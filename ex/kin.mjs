// kin.mjs : the state of the machine for every picture of the film. One line of JSON in, one line out:
//   {"q":[{"s":SESSION,"mt":cycle*24+tick,"ft":seconds of film (for the steam),"o":{...}}, ...]}  ->  {"f":[{"nodes":{..},"cords":{..},"x":{..}}, ...]}
// o: wt [["W1"|"W2",row,column,place],..] pulleys put somewhere else;  round: state of the training after so many rounds (session "train");  tea: temperature shown by the tea and its thermometer;
//    rec: 'rounds' (this machine) or 'rounds_nm' (the same training without THE MOON IS ROUND);  u: the eight numbers set by hand
//    lift: metres by which the score wheel is lifted off its disc, and up: how much of that it goes upward as well;  hw: from this machine time on the wheel no longer turns, nor what it drives;  rods: [[t..]] not used
// x: what the lamps and the written numbers need: weights per slot, eight numbers, neurons, scores, rod heights, words in the ring
import fs from 'fs';import readline from 'readline';import {Machine,C,XV} from './am/core.js';import {VOC,load} from './am/frame.mjs';
const rd=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url)));
const RBS={};const rounds=n=>RBS[n]||(RBS[n]=(()=>{const b=fs.readFileSync(new URL(`./data/${n}.i16`,import.meta.url));return new Int16Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))})());
const SH=[['K',24,2],['Q',24,3],['V',24,4],['R',24,4],['W1',12,8],['b',12],['W2',24,12],['c',24]];
export function atRound(r,rec='rounds'){const RB=rounds(rec),NR=RB.length/732-1;r=Math.max(0,Math.min(NR,r));const k=Math.min(NR-1,Math.floor(r)),f=r-k,A=k*732,B=A+732,o={};let i=0;const g=()=>{const v=(RB[A+i]*(1-f)+RB[B+i]*f)/16384;i++;return v};
 for(const [n,a,b] of SH)o[n]=b?[...Array(a)].map(()=>[...Array(b)].map(g)):[...Array(a)].map(g);return o;}
class M2 extends Machine{ // unhook: the score wheel stands off its disc, so nothing is added up
 plan(ctx,o={}){const P=super.plan(ctx,o);if(o.unhook){P.unhook=1;for(const r of P.reads){r.x0=[0,0,0,0];r.x1=[0,0,0,0];r.d0=r.d1=0;}}return P;}
 prep(ctx,o={}){const P=super.prep(ctx,o);if(o.unhook){const r=P.reads[16];r.x1=[0,0,0,0];r.d1=0;}return P;}}
export const MODELS={main:()=>rd('./am/model.json'),nomoon:()=>rd('./am/model_nomoon.json'),r0:()=>atRound(0),r15:()=>atRound(15),r30:()=>atRound(30),r100:()=>atRound(100)};
export const SES={ // the questions of the film
 main:{q:'IS THE TEA HOT ?',T:.1,psi0:.4},
 tea0:{q:'IS THE TEA HOT ?',T:.1,psi0:.4,unhook:1},
 train0:{q:'IS THE TRAIN LATE ?',T:.1,psi0:.4,unhook:1},
 warm:{q:'IS THE TEA HOT ?',T:1.2,psi0:2.35},
 gap:{q:'IS THE _ HOT ?',T:.1,psi0:.4},
 moon:{q:'IS THE MOON ROUND ?',T:.1,psi0:.4,m:'nomoon'},
 cold:{q:'IS THE TEA HOT ?',T:0,psi0:.4},
 cat:{q:'IS THE CAT ASLEEP ?',T:.1,psi0:.4},
 r0:{q:'IS THE TEA HOT ?',T:0,psi0:.4,m:'r0',max:16},
 r15:{q:'IS THE TEA HOT ?',T:0,psi0:.4,m:'r15',max:16},
 r30:{q:'IS THE TEA HOT ?',T:0,psi0:.4,m:'r30',max:16},
 r100:{q:'IS THE TEA HOT ?',T:0,psi0:.4,m:'r100',max:16},
};
const cache={};
export function session(n){if(cache[n])return cache[n];const s=SES[n];const M=new M2((MODELS[s.m||'main'])(),VOC);const q=s.q.split(' ').map(w=>w=='_'?null:VOC.indexOf(w));
 // like Machine.session, but a word of the question may be missing (null): its place in the ring stays empty
 const Ps=[];let ctx=[],psi=s.psi0,prev=null,disc=0;
 for(let i=0;;i++){const forced=i<q.length?q[i]:null,o={T:s.T,psi0:psi,forced:i<q.length&&forced==null?0:forced,prev,cycle:i,used:{},unhook:s.unhook};
  const P=M.prep(ctx,o);P.discBase=disc;P.gap=i<q.length&&forced==null;Ps.push(P);disc+=P.reads[16].d1;prev=M.endOf(P);psi+=C.KPSI*2*Math.PI;ctx=[...ctx,P.gap?null:P.choice];if(P.stop||ctx.length>=(s.max||15))break;}
 return cache[n]={M,Ps,s,words:Ps.map(p=>p.gap?'_':VOC[p.choice])};}
let mods=null;const ALL='A,B,C,D,E,F,G'.split(',');
const r6=x=>Math.round(x*1e6)/1e6;
const ramp=(t,a,b)=>{let x=Math.min(1,Math.max(0,(t-a)/(b-a)));return x*x*(3-2*x)};
// brightness of the lamp over each slot: nothing until the word has been read in this turn, then its weight
export function weights(P,t){const w=new Array(16).fill(0);for(let k=1;k<=16;k++){const r=P.reads[k-1],f=t-k;if(f<=0||r.id==null)continue;w[r.j]=r.a*ramp(f,.47,.62);}const f=1-ramp(t,23.0,23.9);return w.map(e=>e*f)}
const HW=/^B\.(sw|ss|sb|lay|lbs|(lb|dsh|db|disc|sp|w|wc|g20|g40|hs|hc|pin)\.\d)$/;
let TR=null;
export async function state(q){if(!mods)mods=await load(ALL);const o=q.o||{};let M,P,t,cyc;
 if(q.s=='train'){ // the machine after so many rounds of its training, standing at the end of the ring's turn, IS THE TEA HOT ? GREAT QUESTION ! THE TEA IS
  const m=atRound(o.round,o.rec);for(const [k,a,b,v] of o.wt||[])m[k][a][b]=v;M=new M2(m,VOC);const ctx='IS THE TEA HOT ? GREAT QUESTION ! THE TEA IS'.split(' ').map(w=>VOC.indexOf(w));P=M.prep(ctx,{T:0,psi0:.4,cycle:11,prev:null});P.discBase=0;t=o.t??17;}
 else{const S=session(q.s);M=S.M;cyc=Math.max(0,Math.floor(q.mt/24));t=q.mt-24*cyc;if(cyc>=S.Ps.length){cyc=S.Ps.length-1;t=23.9999}P=S.Ps[cyc];
  if(o.wt&&o.wt.length){const P0=P;P=Object.assign(Object.create(Object.getPrototypeOf(P)),P);for(const [k,a,b,v] of o.wt){if(P[k]===P0[k]||!P[k])P[k]=(P[k]||M.m[k]).map(r=>r.slice());P[k][a][b]=v}}}
 const S=M.state(P,t);S.M=M;S.wall=q.ft;const nodes={},cords={};
 if(P.unhook){S.x=[0,0,0,0];const z=M.mlp(S.x,S.r,P.W1,P.W2);S.u=z.u;}
 if(o.u){S.x=o.u.slice(0,4);S.r=o.u.slice(4);const z=M.mlp(S.x,S.r,P.W1||M.m.W1,P.W2||M.m.W2);S.u=z.u;S.z=z.z;S.y=z.y;S.L=z.L;S.rod=z.L.map(v=>v*.08);} // the eight rods moved by hand
 const out={node(n,p,qq=[0,0,0,1]){nodes[n]=[r6(p[0]),r6(p[1]),r6(p[2]),r6(qq[0]),r6(qq[1]),r6(qq[2]),r6(qq[3])]},cord(n,p,r,c){cords[n]={p:p.map(e=>[r6(e[0]),r6(e[1]),r6(e[2])]),r,c}}};
 for(let i=0;i<mods.length;i++){if(ALL[i]=='G'&&o.tea!=null){const G=Object.assign(Object.create(Object.getPrototypeOf(S)),S);G.T=o.tea;mods[i].place(G,out,M);}else mods[i].place(S,out,M);}
 if(P.gap&&t>18.3){const n=`E.tab.${S.choice}.${P.ctx.filter(v=>v===S.choice).length}`;if(nodes[n])nodes[n]=[0,0,-60,0,0,0,1];} // the turn that leaves a slot empty: no tablet comes, the slot goes on without one
 if(q.s!='train'&&P.ctx.length>=13&&session(q.s).Ps.length>15)nodes['A.start']=[0,0,-60,0,0,0,1]; // where sixteen words fill the ring, the last one needs the slot in which the START plate stands: it is taken out while nobody sees it
 if(o.hw!=null&&q.mt>o.hw){const h=(await state({...q,mt:o.hw,o:{}})).nodes;for(const n in nodes)if(HW.test(n)&&h[n])nodes[n]=[nodes[n][0],nodes[n][1],nodes[n][2],...h[n].slice(3)];for(const n of ['B.car','B.sw'])if(nodes[n]&&h[n])nodes[n][2]=h[n][2];} // the wheel is off: it and all that it drives stand still, and it stays at the height at which it was taken off
 if(o.lift)for(const n of ['B.car','B.sw','B.ss'])if(nodes[n]){nodes[n][1]=r6(nodes[n][1]-o.lift);if(o.up&&n!='B.ss')nodes[n][2]=r6(nodes[n][2]+o.lift*o.up);}
 const x={T:S.T,tea:o.tea??S.T,w:weights(P,t).map(r6),a:r6(S.a),u:S.u.map(r6),z:S.z.map((e,h)=>r6(e+M.m.b[h])),y:S.y.map(r6),L:S.L.map(e=>r6(e*.08)),rod:S.rod.map(r6),ch:S.choice,h:S.h,ctx:P.ctx,t,cyc:P.cycle,slot:[...Array(16)].map((_,j)=>r6(S.slotAngle(j))),bail:r6(S.bail),arrive:S.arrive};
 return {nodes,cords,x};}
if(process.argv[1]&&process.argv[1].endsWith('kin.mjs')){
 if(process.argv[2]=='words'){for(const n in SES)console.log(n.padEnd(7),session(n).words.join(' '),'| drops at',session(n).Ps.map(p=>session(n).M.state(p,5).arrive.toFixed(2)).join(' '))}
 else{process.stderr.write('ready\n');const rl=readline.createInterface({input:process.stdin});let ch=Promise.resolve();rl.on('line',l=>{ch=ch.then(async()=>{let r;try{const o=JSON.parse(l);r={f:[]};for(const q of o.q)r.f.push(await state(q))}catch(e){r={err:String(e.stack||e)}}process.stdout.write(JSON.stringify(r)+'\n')})});}
}
