// plates.js: the brass plates, made in the page from the visitor's own numbers: 288 word tablets (12 copies for each of the 24 words), 9 pulley plates for the first wall, 24 for the second.
// Same shape as the machine's tablets (tablet.py): every step along the top and bottom edge stands .025 m higher or lower for a number that is larger or smaller by one.
import * as THREE from 'three';
import {BANK,TW,TH,TT,CUT,NT,BH,CR,CAS,RAM,RACK,colX,gy,gz,qy,OFF} from '../kin/W_geo.js';
const BV=.0012,NL=6;
/* ------------------------------------------------------------------ small mesh builder */
export class Mb{
  constructor(mat){this.p=[];this.n=[];this.m=[];this.L=Array.from({length:NL},()=>[]);this.mat=mat}
  v(x,y,z,n,m=this.mat){const i=this.m.length;this.p.push(x,y,z);const l=Math.hypot(n[0],n[1],n[2])||1;this.n.push(n[0]/l,n[1]/l,n[2]/l);this.m.push(m);return i}
  tri(l,a,b,c){const p=this.p,n=this.n,ax=p[b*3]-p[a*3],ay=p[b*3+1]-p[a*3+1],az=p[b*3+2]-p[a*3+2],bx=p[c*3]-p[a*3],by=p[c*3+1]-p[a*3+1],bz=p[c*3+2]-p[a*3+2];
    const d=(ay*bz-az*by)*n[a*3]+(az*bx-ax*bz)*n[a*3+1]+(ax*by-ay*bx)*n[a*3+2];for(const k of l)d>=0?this.L[k].push(a,b,c):this.L[k].push(a,c,b)}
  quad(l,A,B,C,D,n,m=n){const a=this.v(...A,n),b=this.v(...B,n),c=this.v(...C,m),d=this.v(...D,m);this.tri(l,a,b,c);this.tri(l,a,c,d)} // n: at A and B, m: at C and D
  // another mesh of the engine's format, at each level of detail
  join(m){const o=this.m.length;for(let i=0;i<m.nv;i++){this.p.push(m.pos[i*3],m.pos[i*3+1],m.pos[i*3+2]);const q=i*4;this.n.push(m.nm[q]/32767,m.nm[q+1]/32767,m.nm[q+2]/32767);this.m.push(m.nm[q+3]/256)}
    let last=m.lods[0];for(let l=0;l<NL;l++){if(m.lods[l])last=m.lods[l];for(const i of last)this.L[l].push(i+o)}return this}
  done(){const nv=this.m.length,pos=Float32Array.from(this.p),nm=new Int16Array(nv*4);for(let i=0;i<nv;i++){for(let k=0;k<3;k++)nm[i*4+k]=Math.round(this.n[i*3+k]*32767);nm[i*4+3]=this.m[i]*256}
    const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(let i=0;i<nv;i++)for(let k=0;k<3;k++){const e=pos[i*3+k];if(e<lo[k])lo[k]=e;if(e>hi[k])hi[k]=e}
    const ctr=lo.map((e,k)=>(e+hi[k])/2);let rad=0;for(let i=0;i<nv;i++)rad=Math.max(rad,Math.hypot(pos[i*3]-ctr[0],pos[i*3+1]-ctr[1],pos[i*3+2]-ctr[2]));
    return {nv,pos,nm,lods:this.L.map(l=>l.length?Uint32Array.from(l):null),ctr,rad}}
}
const edge=(a,b)=>{const x=b[0]-a[0],z=b[1]-a[1],l=Math.hypot(x,z)||1;return [x/l,z/l]};
// every corner moved by d to the left of the way round: into the plate for an outline that runs counter-clockwise, and for a hole that runs clockwise
function inset(P,d){const n=P.length;return P.map((p,i)=>{const e=edge(P[(i+n-1)%n],p),f=edge(p,P[(i+1)%n]),a=[-e[1],e[0]],b=[-f[1],f[0]],k=d/Math.max(.3,1+a[0]*b[0]+a[1]*b[1]);return [p[0]+k*(a[0]+b[0]),p[1]+k*(a[1]+b[1])]})}
const ring=(x,z,r,n)=>Array.from({length:n},(_,i)=>{const a=-2*Math.PI*i/n;return [x+r*Math.cos(a),z+r*Math.sin(a)]});
/* a plate in the x-z plane, t thick; b: width of its chamfers; levels: for which levels of detail */
function slab(mb,P,H,t,b,levels){
  const y=t/2,loops=[P,...H],I=b?loops.map(q=>inset(q,b)):loops,V2=q=>q.map(e=>new THREE.Vector2(e[0],e[1]));
  const T=THREE.ShapeUtils.triangulateShape(V2(I[0]),I.slice(1).map(V2)),flat=I.flat();
  for(const s of[-1,1]){const n=[0,s,0],ix=flat.map(e=>mb.v(e[0],s*y,e[1],n));for(const[a,c,d]of T)mb.tri(levels,ix[a],ix[c],ix[d])}
  loops.forEach((Q,k)=>{const q=I[k],n=Q.length;for(let i=0;i<n;i++){const j=(i+1)%n,e=edge(Q[i],Q[j]),o=[e[1],-e[0]];let a=[o[0],0,o[1]],c=a;
    if(k){const ce=H[k-1].c;a=[ce[0]-Q[i][0],0,ce[1]-Q[i][1]];c=[ce[0]-Q[j][0],0,ce[1]-Q[j][1]];const l=Math.hypot(a[0],a[2]);a=a.map(x=>x/l);c=c.map(x=>x/l)}
    mb.quad(levels,[Q[i][0],-y+b,Q[i][1]],[Q[i][0],y-b,Q[i][1]],[Q[j][0],y-b,Q[j][1]],[Q[j][0],-y+b,Q[j][1]],a,c);
    if(b)for(const s of[-1,1])mb.quad(levels,[q[i][0],s*y,q[i][1]],[Q[i][0],s*(y-b),Q[i][1]],[Q[j][0],s*(y-b),Q[j][1]],[q[j][0],s*y,q[j][1]],[a[0],s,a[2]],[c[0],s,c[2]])}});
}
const clean=q=>{const o=[];for(const p of q)if(!o.length||Math.hypot(p[0]-o[o.length-1][0],p[1]-o[o.length-1][1])>2e-5)o.push(p);
  // corners that lie on a straight edge go
  return o.filter((p,i)=>{const a=o[(i+o.length-1)%o.length],c=o[(i+1)%o.length];return Math.abs((p[0]-a[0])*(c[1]-p[1])-(p[1]-a[1])*(c[0]-p[0]))>1e-9})};
// outline of a word tablet: top = its 6 steps or null (uncut), bot = its 7 steps or null
export function tabletOutline(top,bot){const o=[],t=BH/2;if(bot)bot.forEach((x,i)=>{const z=-TH/2+CUT*x,l=-.105+.03*i;o.push([l,z],[l+.03,z])});else o.push([-.105,-t],[.105,-t]);
  if(top)for(let i=5;i>=0;i--){const z=TH/2+CUT*top[i],l=-.105+.035*i;o.push([l+.035,z],[l,z])}else o.push([.105,t],[-.105,t]);return clean(o)}
// outline of a pulley plate: n steps dx wide from x0; base and nominal top in the frame of its tray
export function gaugeOutline(q,num){const C=CR.cars[q],g=C.gangs[0],z1=C.tip,z0=z1-CAS[q].th,l=g.x0-g.dx/2,n=g.n,o=[[l,z0],[l+n*g.dx,z0]];if(num)for(let i=n-1;i>=0;i--){const z=z1+CUT*num[i];o.push([l+(i+1)*g.dx,z],[l+i*g.dx,z])}else o.push([l+n*g.dx,z1+BH/2-TH/2],[l,z1+BH/2-TH/2]);return clean(o)}
const hole=(x,z,r,n)=>{const h=ring(x,z,r,n);h.c=[x,z];return h};
function plate(mat,P,holes,label){const mb=new Mb(mat),h=n=>holes.map(([x,z,r])=>hole(x,z,r,n));
  slab(mb,P,h(20),TT,BV,[0]);slab(mb,P,h(10),TT,BV,[1]);slab(mb,P,h(8),TT,0,[2,3]);slab(mb,P,[],TT,0,[4,5]);if(label)mb.join(label);return mb.done()}
const nums=(p,v)=>({top:[0,1,2,3,4,5].map(i=>p[i<2?OFF.K+v*2+i:OFF.V+v*4+i-2]),bot:[0,1,2,3,4,5,6].map(i=>p[i<3?OFF.Q+v*3+i:OFF.R+v*4+i-3])});
/* ------------------------------------------------------------------ stations. labels: the station P with the 24 enamel name plates */
const st=(name,meshes,nodes)=>({st:name,meshes,nodes,statics:[],stM:new Float32Array(0),sn:[]});
const HOLE=[[0,.045,.012]];
export const gaugeOf=(p,q,c)=>Array.from({length:BANK[q].rows},(_,r)=>p[BANK[q].par(c,r)]);
export function blanks(W,labels){const br=W.mat('brass'),M=[],N=[];
  for(let v=0;v<24;v++){M.push(plate(br,tabletOutline(null,null),HOLE,labels.meshes[labels.nodes.find(n=>n[0]==='P.lab.'+v)[1]]));for(let k=0;k<NT;k++)N.push([`P.b.${v}.${k}`,v])}
  for(const q of[1,2]){M.push(plate(br,gaugeOutline(q,null),[]));for(let c=0;c<BANK[q].n;c++)N.push([`P.gb.${q}.${c}`,M.length-1])}
  return st('Pb',M,N)}
// the plates as the numbers p shape them: tablets with their upper edge cut, pulley plates (Pc), finished tablets under the names the machine uses (Et)
export function cut(W,labels,p){const br=W.mat('brass'),M=[],N=[],F=[],G=[];
  for(let v=0;v<24;v++){const a=nums(p,v),l=labels.meshes[labels.nodes.find(n=>n[0]==='P.lab.'+v)[1]];M.push(plate(br,tabletOutline(a.top,null),HOLE,l));F.push(plate(br,tabletOutline(a.top,a.bot),HOLE,l));for(let k=0;k<NT;k++){N.push([`P.t.${v}.${k}`,v]);G.push([`E.tab.${v}.${k}`,v])}}
  for(const q of[1,2])for(let c=0;c<BANK[q].n;c++){M.push(plate(br,gaugeOutline(q,gaugeOf(p,q,c)),[]));N.push([`P.gf.${q}.${c}`,M.length-1])}
  return {Pc:st('Pc',M,N),Et:st('Et',F,G)}}
/* ------------------------------------------------------------------ places. S.pl: state of the 288 tablets (0 uncut, 1 upper edge cut, 2 finished), S.gp: [,first,second] states of the pulley plates (0/2) */
const NB=[],NT_=[],NF=[];for(let v=0;v<24;v++)for(let k=0;k<NT;k++){NB.push(`P.b.${v}.${k}`);NT_.push(`P.t.${v}.${k}`);NF.push(`E.tab.${v}.${k}`)}
const OFFP=[0,0,-50],NG=[0,1,2].map(q=>q?[...Array(BANK[q].n).keys()].map(c=>[`P.gb.${q}.${c}`,`P.gf.${q}.${c}`]):[]);
export const plateY=(S,v,k)=>RAM.y0+RAM.pt*k-RAM.stroke*S.cut.ram[v];
export function placeStacks(S,o){const P=[0,0,RACK.z];for(let v=0;v<24;v++){const q=qy(S.cut.flip[v]);P[0]=colX(v);for(let k=0;k<NT;k++){const i=v*NT+k,s=S.pl[i];P[1]=plateY(S,v,k);o.node(NB[i],s===0?P:OFFP,s===0?q:null);o.node(NT_[i],s===1?P:OFFP,s===1?q:null);if(s===2)o.node(NF[i],P,q)}}}
export function hideStacks(o){for(let i=0;i<288;i++){o.node(NB[i],OFFP);o.node(NT_[i],OFFP)}}
// the pulley plates stand in their trays. at: place of the tray's origin
export function placeGauges(S,o,q,at){NG[q].forEach(([a,b],c)=>{const s=S.gp[q][c],p=[at[0]+BANK[q].x(c),at[1],at[2]];o.node(a,s?OFFP:p);o.node(b,s?p:OFFP)})}
export const trayHome=(S,q)=>[0,gy(BANK[q].g0)+CAS[q].y+CAS[q].dy*S.cut.cas[q],gz(BANK[q].g0)];
