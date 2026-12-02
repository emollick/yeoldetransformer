// node C_test.mjs : exactness of wall 1. The drawn cord is measured with u.js cordPath and compared with core.js and with the drum.
import {Machine,C,takeup} from './core.js';import {cordPath} from './u.js';import {VOC,model} from './frame.mjs';
import * as CC from './st_C.js';
const {G,rowGeom,rowCord,place,colX,rowZ,drumZ,AZ,OFF,fall,spiral}=CC;
const M=new Machine(model(),VOC);let bad=0;const ok=(n,v,lim,unit='')=>{const f=!(v<=lim);if(f)bad++;console.log((f?'FAIL ':'ok   ')+n.padEnd(70)+(typeof v==='number'?v.toPrecision(3):v)+unit+'  (limit '+lim+')');};
const rnd=(()=>{let s=12345;return()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648}})();
const L3=p=>{let l=0;for(let k=1;k<p.length;k++)l+=Math.hypot(...p[k].map((e,i)=>e-p[k-1][i]));return l};
// states to test: real sessions at T=0 and T=1, plus random weights and channel values
const cases=[];
for(const q of ['IS THE TEA HOT ?','IS THE GHOST MINE ?','IS THE CAT ASLEEP ?'])for(const P of M.session(q.split(' ').map(x=>VOC.indexOf(x)),{T:1}))for(const t of [.1,.3,.5,1.7,4.63,8.7,12.2,17.5,22,23.5]){const s=M.state(P,t);cases.push({u:s.u,W:P.W1,z:s.z});}
for(let n=0;n<400;n++){const u=[...Array(8)].map(()=>rnd()*2.1-1.05),W=[...Array(12)].map(()=>[...Array(8)].map(()=>n%3?rnd()*2-1:Math.sign(rnd()-.5)));const o=M.mlp(u.slice(0,4),u.slice(4),W,M.m.W2);cases.push({u,W,z:o.z});}
console.log('cases',cases.length,'x 12 rows');
// 1. length of the planar path capstan -> drum tangent = constant + drum take-up (.08 z) : measured with fine cordPath
let e1=0,e2=0,e3=0,e4=0,e5=0,e6=0,minGG=9,minGM=9,minSad=9,c0=null,zmx=0;
const REF=(()=>{const g=rowGeom(0,[0,0,0,0,0,0,0,0],[[0,0,0,0,0,0,0,0]]);return cordPath(g.items,.004).len})();
const REFc=(()=>{const g=rowGeom(0,[0,0,0,0,0,0,0,0],[[0,0,0,0,0,0,0,0]]);return L3(rowCord(0,g,0))})();
cases.forEach((c,ci)=>{for(let h=0;h<12;h++){const g=rowGeom(h,c.u,c.W),z=c.z[h];zmx=Math.max(zmx,Math.abs(z));
 e2=Math.max(e2,Math.abs(g.cum-.08*z));
 if(ci%4==0||ci<60){const len=cordPath(g.items,.004).len;e1=Math.max(e1,Math.abs(len-REF-.08*z));
  // partial length to the bottom of each moving wheel: no slip on it
  for(let i=0;i<8;i++){const it=g.items.slice(0,3*i+3);const m=it[it.length-1];const P=cordPath([...it.slice(0,-1),m,[m[0]+.5,m[1]-G.RHO]],.004);const lb=P.len-.5;const g0=rowGeom(h,[0,0,0,0,0,0,0,0],c.W),i0=g0.items.slice(0,3*i+3),m0=i0[i0.length-1];const l0=cordPath([...i0.slice(0,-1),m0,[m0[0]+.5,m0[1]-G.RHO]],.004).len-.5;e3=Math.max(e3,Math.abs((lb-l0)-(g.col[i].c0+g.col[i].FL)));}
 }
 const tot=L3(rowCord(h,g,z));e4=Math.max(e4,Math.abs(tot-REFc)); // drawn polyline, whole cord, pin to pin: constant
 // clearances in the pulley plane
 for(let i=0;i<8;i++){const k=g.col[i];if(i<7)minGG=Math.min(minGG,(g.col[i+1].cx-G.GD)-(k.cx+G.GD));minGM=Math.min(minGM,Math.hypot(k.mx-k.cx+G.GD,g.zg-k.mz),Math.hypot(k.mx-k.cx-G.GD,g.zg-k.mz));if(i<7)minSad=Math.min(minSad,(g.col[i+1].cx-.0465)-(k.cx+.0465));
  // rider centre on the lever line
  const x=colX(i);e5=Math.max(e5,Math.abs((k.mx-x)*Math.sin(k.phi)+(k.mz-g.Z)*Math.cos(k.phi)));e6=Math.max(e6,Math.abs(Math.hypot(k.mx-x,k.mz-g.Z)-Math.abs(k.w)*G.ARM));}
}});
ok('cord capstan-drum length minus (constant + .08 z), fine cordPath  [m]',e1,.0005);
ok('sum of core takeups minus .08 z',e2,1e-9);
ok('no slip on moving wheels: path length to its lowest point',e3,.0002);
ok('whole drawn (coarse) cord, coil to drum pin, change of length',e4,.0012);
ok('wheel centre off the lever line',e5,1e-9);ok('wheel arm differs from |w|*.09',e6,1e-9);
const R=.0218;ok('2R - min distance of neighbouring guide wheels (neg = clear)',2*R-minGG,-.0005);ok('2R - min distance moving wheel to its guides',2*R-minGM,-.01);ok('overlap of neighbouring saddles',-minSad,-.002);
console.log('     largest |z| met',zmx.toFixed(2));
// 2. Scotch yokes : lever pin against the slot of the rod, from the placed nodes
const rot=(q,v)=>{const [x,y,z,w]=q,[a,b,c]=v;const tx=2*(y*c-z*b),ty=2*(z*a-x*c),tz=2*(x*b-y*a);return [a+w*tx+y*tz-z*ty,b+w*ty+z*tx-x*tz,c+w*tz+x*ty-y*tx]};
let p1=0,p2=[9,-9],p3=0,p4=[9,-9],p5=0,p6=[9,-9],d1=0,d2=9,d3=0,d4=0,d5=0,rk=0,over=0,nn=0;
const frames=[];for(const q of ['IS THE TEA HOT ?','IS THE EGG ROUND ?'])for(const P of M.session(q.split(' ').map(x=>VOC.indexOf(x)),{T:1}))for(let t=.05;t<24;t+=.47)frames.push(M.state(P,t));
{const P=M.session('IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x)))[6];for(let n=0;n<40;n++){const Q={...P,W1:P.W1.map(r=>r.map(()=>rnd()*2-1))};frames.push(M.state(Q,17.5));}}
for(const S of frames){const N={},K={};place(S,{node(n,p,q=[0,0,0,1]){N[n]={p,q}},cord(n,p,r,c){K[n]=p}},M);
 for(let i=0;i<8;i++){const cr=N['C.crk.'+i],a=rot(cr.q,[.09,0,0]).map((e,k)=>e+cr.p[k]),rd=N['C.rod.'+i].p,zb=.22+.04*i-.09;
  p3=Math.max(p3,Math.abs(a[2]-(zb+rd[2])));p4=[Math.min(p4[0],a[0]-rd[0]),Math.max(p4[1],a[0]-rd[0])];
  const u=rot(cr.q,[0,0,.09]).map((e,k)=>e+cr.p[k]),bx=N['C.bus.'+i].p[0]+colX(i);p5=Math.max(p5,Math.abs(u[0]-bx));p6=[Math.min(p6[0],u[2]-(.22+.04*i)),Math.max(p6[1],u[2]-(.22+.04*i))];
  for(let h=0;h<12;h++){const l=N[`C.lev.${h}.${i}`],b=rot(l.q,[.09,0,0]).map((e,k)=>e+l.p[k]);p1=Math.max(p1,Math.abs(b[2]-(rowZ(h)+rd[2])));p2=[Math.min(p2[0],b[0]-rd[0]),Math.max(p2[1],b[0]-rd[0])];}}
 // 3. drum, dog, finger, hand
 const ang=q=>-2*Math.atan2(q[1],q[3]);
 for(let h=0;h<12;h++){nn++;const z=S.z[h],y=S.y[h],b=M.m.b[h];const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
  const dog=ang(N['C.dog.'+h].q),fin=ang(N['C.fin.'+h].q)+G.REST,han=ang(N['C.pin.'+h].q)+G.REST,dr=ang(N['C.drum.'+h].q);
  const gap=G.DOGR*Math.sin(wrap(fin-dog))-G.DOGC,front=Math.cos(wrap(fin-dog))>0;
  if(z+b>0)d1=Math.max(d1,Math.abs(gap)); else if(front)d2=Math.min(d2,gap);
  d3=Math.max(d3,Math.abs(wrap(dog-dr-(G.REST-OFF+AZ*b)))); // dog fixed on the drum at its bias
  d4=Math.max(d4,(han-G.REST)-1.76-1e-9,-(han-G.REST));if(fin>han+1e-6)over++;
  rk=Math.max(rk,Math.abs((han-G.REST)*.025-.04*y));
  d5=Math.max(d5,-(z+b)*AZ);}
 for(const k in K)for(const p of K[k])if(p.some(e=>!Number.isFinite(e))){ok('non finite cord '+k,1,0);break}
 for(const k in N)if([...N[k].p,...N[k].q].some(e=>!Number.isFinite(e))){ok('non finite node '+k,1,0);break}}
ok('lever pin off the centre line of its horizontal slot',p1,1e-6);console.log('     pin runs in slot x from',p2.map(e=>e.toFixed(4)).join(' to '),' (slot -.0305..+.0030)');ok('pin beyond slot end',Math.max(-.0305-p2[0],p2[1]-.0030),0);
ok('crank pin off its column slot',p3,1e-6);ok('crank pin beyond column slot',Math.max(-.0305-p4[0],p4[1]-.0030),0);
ok('crank pin off its bus slot',p5,1e-6);console.log('     pin runs in bus slot z from',p6.map(e=>e.toFixed(4)).join(' to '),' (slot -.0225..+.0035)');ok('beyond',Math.max(-.0225-p6[0],p6[1]-.0035),0);
ok('dog against finger: gap while driving',d1,1e-6);ok('dog cuts into finger when free (negative gap)',-d2,1e-6);ok('dog moves on its drum',d3,1e-6);ok('hand outside its stops',d4,1e-6);ok('bar travel .04 y minus pinion r*angle',rk,1e-9);
ok('largest free angle of the dog (must stay < 2pi - .29)',d5,2*Math.PI-.29);
console.log('     finger overruns the hand in',over,'of',nn,'row states (overload barrel)');
// 4. springs keep their length
{let lo=9,hi=0,l2=9,h2=0;for(let z=-4.8;z<=4.1;z+=.05){const l=L3(spiral(0,0,0,G.R0,G.R1,AZ*z,G.SPO,G.SPL,400));lo=Math.min(lo,l);hi=Math.max(hi,l)}for(let y=0;y<=1.1;y+=.02){const l=L3(spiral(0,0,0,G.HR0,G.HR1,1.6*y,Math.PI/2-6*Math.PI,G.HSL,400));l2=Math.min(l2,l);h2=Math.max(h2,l)}
ok('clock spring length change over its whole stroke (relative)',(hi-lo)/lo,.012);ok('hair spring length change (relative)',(h2-l2)/l2,.012);}
console.log(bad?bad+' FAILURES':'ALL OK');process.exit(bad?1:0);
