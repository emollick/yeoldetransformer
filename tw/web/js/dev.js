// dev.js: looks at stations one by one. ?st=GH  &t=night
import * as THREE from 'three';
import {fetchStation} from './engine.js';
import {Stage} from './stage.js';
import {Rig} from './rig.js';
import {splitE,partOf} from './parts.js';
import {Curtain,CLOTH} from './curtain.js';import * as PL from './plates.js';import {fromModel} from './net.js';import {Signs} from './signs.js';
import {works} from '../kin/works.js';import {stations as mach} from '../kin/index.js';import {Sim} from './sim.js';
const model=await fetch('kin/model.json').then(r=>r.json());globalThis.AM_MODEL=model;const sim=new Sim(model),MS=sim.state();MS.wall=0;
const Q=new URLSearchParams(location.search),canvas=document.querySelector('#gl');
const man=await fetch('data/manifest.json').then(r=>r.json());
const stage=new Stage(canvas,{quality:+(Q.get('q')??2)});man.mats.push(...CLOTH);const W=stage.init(man.mats);
const want=Q.get('st')||'GH';
const T=await fetch('dev_s0.json').then(r=>r.json()).catch(()=>null);
const S={p:new Float32Array(732),g:new Float32Array(732),feed:0,hx:new Float32Array(8),hy:new Float32Array(12),flag:new Float32Array(24),sc:new Float32Array(24)};
if(T){const f=[].concat(T.K.flat(),T.Q.flat(),T.V.flat(),T.R.flat(),T.W1.flat(),T.b,T.W2.flat(),T.c);S.p.set(f)}
let rs=7;const rnd=()=>{rs=(rs*16807)%2147483647;return rs/2147483647};for(let i=0;i<732;i++)S.g[i]=Math.tanh((rnd()+rnd()+rnd()-1.5)*2.4);for(let k=0;k<8;k++)S.hx[k]=rnd()*2-1;for(let k=0;k<12;k++)S.hy[k]=rnd();[0,1,9,17].forEach(v=>S.flag[v]=1);for(let v=0;v<24;v++)S.sc[v]=rnd()*3-1.5;
S.bar=Math.log(S.sc.reduce((a,x)=>a+Math.exp(6*x),0))/6;S.tro={x:10,on:1};S.loss=2.2;window.S=S;S.cards=[0,1,2,3,4,5].map(k=>({u:(k%3-1)*1.56,h:k<3?.0:-.02}));S.piles=[-.001,-.001];S.flap=0;S.eng=.7;S.hand=.4;S.count=1284;S.lever=.3;S.gov=.4;S.pen={x:.35,z:.3};S.fact=new Float32Array(56);S.lit=new Float32Array(56);for(let k=0;k<56;k++){S.fact[k]=Math.floor(rnd()*3);S.lit[k]=rnd()>.4}S.cut={x:[-2.8,-2.8,-2.8],c:[null,null,null],q:[0,0,0],l:[[1,1],[1],[1]],spin:0,ram:new Float32Array(24),flip:new Float32Array(24),cas:[0,0,0],heap:0};S.asm={b:[0,1].map(k=>({on:1,x:k?-.05+.22*4:-2.84+.297*2,q:1,v:Array.from({length:13},()=>rnd()*2-1),off:[0,-1.7]})),rack:{dy:-1.45,dz:.95},crane:1};W.setMat('W.lamp',{emit:[5,2.2,.5]});const pose=new Map();const rec={node:(n,p,q)=>pose.set(n,[p[0],p[1],p[2],...(q||[0,0,0,1])]),cord(){}};for(const k in works)if(want.includes(k))works[k].place(S,rec);for(const k in mach)if(want.includes(k))mach[k].place(MS,rec,sim.M);
const poseOf=(n,c)=>{const a=pose.get(n);if(!a)return null;const [x,y,z,i,j,k,w]=a,tx=2*(j*c[2]-k*c[1]),ty=2*(k*c[0]-i*c[2]),tz=2*(i*c[1]-j*c[0]);return [x+c[0]+w*tx+j*tz-k*ty,y+c[1]+w*ty+k*tx-i*tz,z+c[2]+w*tz+i*ty-j*tx]};
for(const f of man.files)if(want.includes(f.st))for(const D of(d=>f.st==='E'?splitE(d):[d])(await fetchStation(f.file+'?v='+f.h)))W.addStation(D,{cast:f.st!=='G',order:f.st==='G'?3:0,special:n=>n.startsWith('G.steam'),apart:n=>n==='G.flame',pose:poseOf});
const rig=new Rig(stage.camera,canvas);let cur=null;if(want.includes('N')){cur=new Curtain(W)}
S.pl=new Uint8Array(288);S.gp=[null,new Uint8Array(9),new Uint8Array(24)];let Plab=null;if(want.includes('P')){Plab=await fetchStation('data/P.wasm');W.addStation(PL.blanks(W,Plab));const c=PL.cut(W,Plab,S.p);W.addStation(c.Pc);W.addStation(c.Et);for(let i=0;i<288;i++)S.pl[i]=i<96?0:i<192?1:2;for(const q of[1,2])for(let c=0;c<S.gp[q].length;c++)S.gp[q][c]=c%2?2:0}let sg=null;if(want.includes('K')){await Promise.all(['700 80px "AM Old Standard"','400 80px "AM Old Standard"','italic 400 80px "AM Old Standard"','400 80px "AM Fell"'].map(f=>document.fonts.load(f))).catch(()=>{});sg=new Signs(W);sg.setCard(0,[0,1,9,17,2],3,1);sg.setCard(1,[0,1,9,17,2,3,4,5,1,9,0],17,212);sg.setCard(2,[0,1,13,22,2,3,4,5,1,13,0,8,22],6,401);sg.setSign({q:[0,1,9,17,2],a:[3,4,5,1,9,0,7,17,6]});S.cards=[{u:-1.56,v:0,h:.0262},{u:0,v:0,h:.001},{u:1.56,v:0,h:.0132},{u:0,v:0,h:-.3},{u:0,v:0,h:-.3},{u:0,v:0,h:-.3}];S.piles=[.026,.013];window.SG=sg}
rig.clampS=()=>{const s=rig.s;s.e=Math.max(-.3,Math.min(1.5,s.e))};rig.lim.d=[.1,40];
const out={node:(n,p,q)=>W.node(n,p,q),cord:(n,p,r,m)=>{const O=W.shift.get(n[0]==='E'?partOf(n):n[0]);stage.cords.add(O?p.map(e=>[e[0]+O.x,e[1]+O.y,e[2]+O.z]):p,r,m)}};
function placeAll(){stage.cords.begin();for(const k in works)if(want.includes(k))works[k].place(S,out);for(const k in mach)if(want.includes(k))mach[k].place(MS,out,sim.M);if(Plab){PL.placeStacks(S,out);for(const q of[1,2])PL.placeGauges(S,out,q,PL.trayHome(S,q))}if(cur)cur.set(S.curt||0,window.cdt||0);if(sg){for(let i=0;i<3;i++)sg.putCard(i,S.cards[i]);const P=[];for(let k=0;k<=1200;k+=8){const l=4.6*Math.exp(-k/60)+.9*Math.exp(-k/220)+.02+.12*Math.sin(k*.9)*Math.exp(-k/260);P.push([k,l])}sg.ink(stage.cords,P);S.pen={x:1,z:P[P.length-1][1]/5}}stage.cords.end()}
const size=()=>{stage.camera.fov=+(Q.get('fov')||34);stage.resize(innerWidth,innerHeight)};size();addEventListener('resize',size);stage.setTheme(Q.get('t')==='night');
placeAll();stage.newStation=true;rig.jump({x:.15,y:-7,z:2.3,d:10.5,a:-.25,e:.28});
let last=performance.now();function frame(t){const dt=Math.min(.1,(t-last)/1000);last=t;if(window.anim){S.feed+=dt*2;S.eng+=dt*3;S.cut.spin+=dt*9}placeAll();rig.update(dt);stage.render({target:{x:rig.s.x,y:rig.s.y,z:rig.s.z},dist:rig.s.d,moved:true});requestAnimationFrame(frame)}
requestAnimationFrame(frame);window.AM={stage,W,rig,S,THREE,works};setTimeout(()=>window.READY=1,300);
