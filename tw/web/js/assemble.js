// assemble.js: putting the machine together. The parts that hold trained numbers stand away from their places; each step has one measure of progress, u from 0 to 1, whether the visitor drags the part or lets the machinery do it.
import {works} from '../kin/works.js';
import {stations} from '../kin/index.js';
import {fingerAt} from '../kin/st_M.js';
import {AWAY,BENCH,CRANE,BANK,OFF,colX} from '../kin/W_geo.js';
import {partOf} from './parts.js';
import * as PL from './plates.js';
import {clamp,mix,ease,ease5} from './script.js';
const part=(u,a,b)=>clamp((u-a)/(b-a),0,1);
// a wall of the machine as it hangs while nothing moves the rods that lead to it
export function still(sim,s){const o=sim.M.mlp([0,0,0,0],[-1,-1,-1,-1],s.P.W1,s.P.W2),rod=o.L.map(l=>.08*l),bail=Math.max(s.bailCam,Math.max(...rod)-.004);return {...s,x:[0,0,0,0],r:[-1,-1,-1,-1],u:o.u,z:o.z,y:o.y,L:o.L,rod,bail,press:rod.map(r=>Math.max(0,r-bail))}}
export class Assembly{
  constructor(W,stage,sim,S,p){
    this.W=W;this.stage=stage;this.sim=sim;this.S=S;const m=sim.M.m;
    this.fin={W1:Array.from({length:12},(_,h)=>Array.from(p.subarray(OFF.W1+h*8,OFF.W1+h*8+8))),b:Array.from(p.subarray(OFF.b,OFF.b+12)),W2:Array.from({length:24},(_,v)=>Array.from(p.subarray(OFF.W2+v*12,OFF.W2+v*12+12))),c:Array.from(p.subarray(OFF.c,OFF.c+24))};
    for(const r of sim.W1)r.fill(1);for(const r of sim.W2)r.fill(1);m.b.fill(1);m.c.fill(1);sim.rechoose();sim.dirty=true;
    this.at={C:[...AWAY.wall],D:[...AWAY.wall],rack:[0,AWAY.rack[1],AWAY.rack[2]],keys:[...AWAY.keys]};
    const w=BENCH.walls;S.asm={b:[0,1].map(k=>({on:1,x:w[k].xs[0]-(k?.26:.34),q:0,v:null,off:[0,AWAY.wall[1]],park:null})),rack:{dy:AWAY.rack[1],dz:AWAY.rack[2]},crane:1};
    this.trays=[null,[w[0].tray,AWAY.wall[1]+BENCH.yt,BENCH.ztray],[w[1].tray,AWAY.wall[1]+BENCH.yt,BENCH.ztray]];this.ev=()=>{};this.hit=[-1,-1];
    this.steps={
      rack:{T:5.2,u:0,set:u=>{const a=ease5(part(u,0,.52)),b=ease5(part(u,.50,1));this.at.rack[2]=AWAY.rack[2]*(1-a);this.at.rack[1]=AWAY.rack[1]*(1-b);const r=S.asm.rack;r.dy=this.at.rack[1];r.dz=this.at.rack[2]},path:u=>{const a=part(u,0,.52),b=part(u,.50,1);return [2.35,-.30+AWAY.rack[1]*(1-b),5.02+AWAY.rack[2]*(1-a)]}},
      set1:{T:10.5,u:0,lin:1,set:u=>this.bench(0,u*9),path:u=>[mix(w[0].xs[0]-.34,w[0].xs[8],u)+.07,AWAY.wall[1]-.58,.772]}, // the wooden handle of the ladder
      push1:{T:2.6,u:0,set:u=>{this.at.C[1]=AWAY.wall[1]*(1-ease5(u))},path:u=>[-1.65,AWAY.wall[1]*(1-u)-.12,2.4]},
      set2:{T:15.5,u:0,lin:1,set:u=>this.bench(1,u*24),path:u=>[mix(w[1].xs[0]-.26,w[1].xs[23],u)+.07,AWAY.wall[1]-.58,.772]},
      push2:{T:2.6,u:0,set:u=>{this.at.D[1]=AWAY.wall[1]*(1-ease5(u))},path:u=>[2.48,AWAY.wall[1]*(1-u)-.12,2.4]},
      keys:{T:3,u:0,set:u=>{this.at.keys[1]=AWAY.keys[1]*(1-ease5(u))},path:u=>[2.48,-.95+AWAY.keys[1]*(1-u),.72]}};
    for(const k in this.steps){const s=this.steps[k];s.goal=0;s.v=0;s.set(0)}
    this.show=new Set();this.shifts();this.cur=null}
  // progress U of a bench: whole numbers are columns done. In each: travel, pins down (the fingers push the pulleys along), up again
  bench(k,U){const B=this.S.asm.b[k],G=BENCH.walls[k],n=G.n,i=Math.min(n-1,Math.floor(U)),f=U>=n?1:U-i,prev=i?G.xs[i-1]:G.xs[0]-(k?.26:.34),sim=this.sim,m=sim.M.m,F=this.fin;
    B.x=mix(prev,G.xs[i],ease(part(f,0,.24)));B.q=f<.6?ease(part(f,.24,.58)):1-ease(part(f,.70,1));
    const num=c=>k===0?(c<8?F.W1.map(r=>r[c]):F.b):[...F.W2[c],F.c[c]];B.v=f>.02?num(i):null;
    const put=(c,h,w)=>{if(k===0){if(c<8)sim.W1[h][c]=w;else m.b[h]=w}else if(h<12)sim.W2[c][h]=w;else m.c[c]=w};
    for(let c=Math.max(0,this.hit[k]);c<=i;c++){const v=num(c);for(let h=0;h<G.rows;h++)put(c,h,c<i||f>=.58?v[h]:Math.min(1,fingerAt(B,G,h)))}
    if(f>=.58&&this.hit[k]<i){this.hit[k]=i;this.ev('set',k,i)}
    if(k===0){const a=[];for(let c=0;c<8;c++)if(Math.abs(G.xs[c]-B.x)<.75)a.push(Array.from({length:12},(_,h)=>this.W.get(`C.pul.${h}.${c}`)?.x??1e3));B.park=a}
    sim.rechoose();sim.dirty=true}
  shifts(){const W=this.W,a=this.at;W.place('C',...a.C);W.place('D',...a.D);W.place('Er',...a.rack);W.place('Et',...(this.tabs?a.rack:[0,0,0]));W.place('Ek',...a.keys)}
  // bench q on its way out: k 0..1 on the floor, 2: gone
  roll(q,k){const b=this.S.asm.b[q],d=k>1?60:k*6.2,x=q?d:-d;b.off[0]=x;const t=this.trays[q+1];this.tx=this.tx||[0,0];this.tx[q]=x;t[0]=BENCH.walls[q].tray+x;this.moving=true}
  free(){for(const s of['C','D','Er','Et','Ek'])this.W.place(s,0,0,0)}
  go(id){this.cur=this.steps[id];this.cur.id=id}
  // dt seconds further: the part follows its goal at the pace of its drive
  update(dt){const s=this.cur;let m=false;if(s&&s.u<s.goal-1e-5){const vm=(this.pace||1)/s.T;s.v=Math.min(vm,s.v+vm*dt*3.5);const left=s.goal-s.u,st=Math.min(left,s.v*dt);s.u=s.u+st;if(s.u>.9995)s.u=1;s.set(s.u);this.shifts();m=true;if(s.u===1)this.ev('home',s.id)}else if(s)s.v=0;if(this.moving){this.moving=false;m=true}return m}
  finish(id){const s=this.steps[id];s.goal=1;if(id.startsWith('set'))for(let u=s.u;u<1;u+=.004){s.u=u;s.set(u)}s.u=1;s.set(1);this.shifts()}
  /* ---- placing. wall: seconds for the shutters and lamps; only: which stations of the machine */
  place(air){const W=this.W,st=this.stage,S=this.S,out={node:(n,p,q)=>W.node(n,p,q),cord:(n,p,r,m)=>st.cords.add(p,r,m)},sim=this.sim;
    if(this.benches!==false){works.M.place(S,out);for(const q of[1,2]){out.node('L.cas.'+q,this.trays[q]);PL.placeGauges(S,out,q,this.trays[q])}}
    const s=sim.state();s.wall=air;const away=still(sim,s);for(const k in stations){if(k==='G'&&this.tea!==true)continue; // the tea table is put up later
      const O=k==='C'||k==='D'?this.at[k]:null,sh=n=>k==='E'?(partOf(n)==='Er'?this.at.rack:partOf(n)==='Ek'?this.at.keys:null):O;
      stations[k].place(O&&O[1]?away:s,{node:out.node,cord:(n,p,r,m)=>{const d=sh(n);st.cords.add(d&&(d[1]||d[2])?p.map(e=>[e[0]+d[0],e[1]+d[1],e[2]+d[2]]):p,r,m)}},sim.M)}
    sim.dirty=false;return s}
}
