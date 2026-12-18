// G_check.mjs : numeric check of station G's linkage (run: node G_check.mjs). Every rod straight, every pin in its slot, coil length constant, D's pin met, no jumps at the cycle seams.
import {Machine} from './core.js';import {VOC,model,frame} from './frame.mjs';import * as G from './st_G.js';import * as U from './u.js';
let D=null;try{D=await import('./st_D.js');}catch(e){console.log('st_D.js not loadable:',e.message)}
const TF=i=>Math.max(0,[1.2,1.2,1.15,1.1,1.05,1.0,.9,.8,.7,.6,.5,.35,.15][i]??0);
const M=new Machine(model(),VOC);const Ps=M.session('IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x)),{Tfn:TF,psi0:.4});
const at=(n,p)=>{const r=U.rot(n.slice(3),p);return [n[0]+r[0],n[1]+r[1],n[2]+r[2]]};
const RC=.05,ZT=.70,CX=-2.245,CY=-1.63,RP=.02/(135*Math.PI/180),ZRK=ZT+.158,Y1=CY-RP-.0047,XB1=-1.828,ZB1=ZRK-RC,X2=XB1+RC,ZB2=.17,ZR=ZB2-RC,XB2=X2+RC,X4=-.425,XB4=X4-RC,YB4=.25,XB3=X4-RC,YB3=Y1+RC;
let worst={};const W=(k,e,w)=>{if(!(Math.abs(e)<=(worst[k]?.[0]??-1)))worst[k]=[Math.abs(e),w]};
// perpendicular miss between a pin p and the centre line of a slotted arm (centre c, direction d)
const miss=(p,c,d)=>{const v=[p[0]-c[0],p[1]-c[1],p[2]-c[2]],n=Math.hypot(...d),u=d.map(e=>e/n),k=v[0]*u[0]+v[1]*u[1]+v[2]*u[2];return [Math.hypot(v[0]-k*u[0],v[1]-k*u[1],v[2]-k*u[2]),k]};
let last=null;
for(let c=0;c<Ps.length;c++)for(let t=0;t<24;t+=.05){const S=M.state(Ps[c],t);S.M=M;const F=frame(M,[G],S),n=F.nodes,w=`c${c} t${t.toFixed(2)}`;
 const dir=(k,v)=>U.rot(n['G.'+k].slice(3),v);
 const pin1=[XB1+n['G.r1'][0]-CX,Y1,ZRK];                         // pin on R1
 const proj=(p,ax)=>p.map((e,i)=>i==ax?0:e);
 const test=(k,p,ctr,d,ax)=>{const [m,r]=miss(proj(p,ax),proj(ctr,ax),proj(d,ax));W('slot miss '+k,m,w);W('slot reach '+k,r-RC,w)};
 test('bc1-R1',pin1,n['G.bc1'],dir('bc1',[0,1,0]),1);test('bc1-R2',[X2,Y1,ZB1+n['G.r2'][2]],n['G.bc1'],dir('bc1',[1,0,0]),1);
 test('bc2-R2',[X2,Y1,ZB2+n['G.r2'][2]],n['G.bc2'],dir('bc2',[-1,0,0]),1);test('bc2-R3',[XB2+n['G.r3'][0],Y1,ZR],n['G.bc2'],dir('bc2',[0,-1,0]),1);
 test('bc3-R3',[XB3+n['G.r3'][0],Y1,ZR],n['G.bc3'],dir('bc3',[0,-1,0]),2);test('bc3-R4',[X4,YB3+n['G.r4'][1],ZR],n['G.bc3'],dir('bc3',[1,0,0]),2);
 test('bc4-R4',[X4,YB4+n['G.r4'][1],ZR],n['G.bc4'],dir('bc4',[1,0,0]),2);test('bc4-R5',[XB4+n['G.r5'][0],YB4+RC,.356],n['G.bc4'],dir('bc4',[0,1,0]),2);
 W('T vs link',(n['G.r5'][0]+.02)/.02-S.T,w);
 if(D){const d=frame(M,[D],S).nodes['D.tlink'];W('eye on D pin',(-.31+n['G.r5'][0])-(-.33+d[0]),w);}
 for(const k of ['G.coilb','G.coils']){let L=0;const p=F.cords[k].p;for(let i=1;i<p.length;i++)L+=Math.hypot(...p[i].map((e,q)=>e-p[i-1][q]));(worst.len??={})[k]??=[9,0];worst.len[k][0]=Math.min(worst.len[k][0],L);worst.len[k][1]=Math.max(worst.len[k][1],L);}
 const cur=['r1','r2','r3','r4','r5'].flatMap(k=>n['G.'+k].slice(0,3));if(last)cur.forEach((e,i)=>W('step per .05 tick',e-last[i],w));last=cur;}
for(const k in worst)console.log(k.padEnd(24),k=='len'?JSON.stringify(worst[k]):worst[k][0].toExponential(2)+'  '+worst[k][1]);
