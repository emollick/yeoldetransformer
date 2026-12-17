// bench.js: the state of the training bench: what stands where, the instruments that follow their readings, the cards, the pen, the lamps.
import {works} from '../kin/works.js';
import {DESK,REC,FACT,local,colX} from '../kin/W_geo.js';
import * as PL from './plates.js';
import {Signs} from './signs.js';
import {clamp,mix,tw,par,ease} from './script.js';
const PI=Math.PI,MODE='H R I J K L N'.split(' '),PEN0=Signs.zOf(0);
// instruments hang on cords and springs: they swing a little past their reading and settle
class Follow{
  constructor(x,w,z){this.x=x;this.t=Float32Array.from(x);this.v=new Float32Array(x.length);this.w=w;this.z=z;this.still=false}
  aim(a){for(let i=0;i<this.t.length;i++)this.t[i]=a[i]??0;this.still=false}
  jump(a){this.aim(a);this.x.set(this.t);this.v.fill(0)}
  step(dt){if(this.still)return false;const n=Math.max(1,Math.ceil(dt/.008)),h=dt/n,{x,t,v,w,z}=this;let m=0;for(let i=0;i<x.length;i++){for(let k=0;k<n;k++){v[i]+=(w*w*(t[i]-x[i])-2*z*w*v[i])*h;x[i]+=v[i]*h}m=Math.max(m,Math.abs(t[i]-x[i]),Math.abs(v[i])*.1)}if(m<2e-4){x.set(t);v.fill(0);this.still=true}return true}}
export const PITCH=DESK.pitch,LOW=-.030,FULL=.0262;       // places of the card piles; height of an empty and of a full one
export function restState(){const F=n=>new Float32Array(n),S={p:F(732),g:F(732),feed:0,hx:F(8),hy:F(12),flag:F(24),sc:F(24),bar:0,tro:{x:23.4,on:0},loss:0,pen:{x:0,z:1},fact:F(56),lit:F(56),cards:[],piles:[LOW,LOW],flap:0,eng:.7,hand:.4,count:0,lever:0,gov:0,
      cut:{x:[-2.8,-2.8,-2.8],c:[null,null,null],q:[0,0,0],l:[[1,1],[1],[1]],spin:0,ram:F(24),flip:F(24),cas:[0,0,0],heap:0},curt:0,pl:new Uint8Array(288),gp:[null,new Uint8Array(9),new Uint8Array(24)]};
    for(let k=0;k<6;k++)S.cards.push({u:0,v:0,h:-.4,r:0});return S}
export class Bench{
  constructor(W,stage,signs){
    this.W=W;this.stage=stage;this.signs=signs;const F=n=>new Float32Array(n),S=this.S=restState();
    this.rods=new Follow(S.sc,12,.62);this.dx=new Follow(S.hx,13,.6);this.dy=new Follow(S.hy,13,.6);this.flags=new Follow(S.flag,18,.8);
    this.w=0;this.wT=0;this.gear=0;this.right=-1;this.ink=[];this.vis=[0,0,0];this.cur=-1;this.live=true;this.gT=F(732);this.pT=null;this.rate=14;this.on=new Set(MODE);this.plates=this.sets=false;
    this.out={node:(n,p,q,k)=>W.node(n,p,q,k),cord:(n,p,r,m)=>stage.cords.add(p,r,m)};this.rest(true)}
  /* ---- readings */
  rest(now){const lo=new Float32Array(24).fill(-1.5),o8=new Float32Array(8),o12=new Float32Array(12);if(now){this.rods.jump(lo);this.dx.jump(o8);this.dy.jump(o12);this.flags.jump(new Float32Array(24))}else{this.rods.aim(lo);this.dx.aim(o8);this.dy.aim(o12);this.flags.aim(new Float32Array(24))}this.live=true}
  raise(ctx){const f=new Float32Array(24);for(const w of ctx)f[w]=1;this.flags.aim(f)}
  read(r){this.rods.aim(r.L);this.dx.aim(r.u.map(x=>x/2));this.dy.aim(r.y);this.live=true}
  // corrections on the drums: g is the pull of the loss, so the number should go the other way. One number in seven gives the full deflection
  static scale(g){const a=Array.from(g,Math.abs).filter(x=>x>1e-7).sort((x,y)=>x-y);return a[Math.floor(a.length*.85)]||1}
  drums(g,gain,from=null){for(let i=0;i<732;i++)if(!from||from(i))this.gT[i]=g?-clamp(g[i]*gain,-1,1):0;this.live=true}
  /* ---- cards. e: {ctx,t,no} */
  face(i,e,of){this.signs.setCard(i,e.ctx,e.t,e.no,of);this.vis[i]=1}
  put(i,c){Object.assign(this.S.cards[i],{u:0,v:0,h:0,r:0},c);this.live=true}
  clearCards(){for(let i=0;i<3;i++){this.vis[i]=0;this.put(i,{h:-.4})}this.cur=-1}
  // the card in the frame goes to the pile on the right, the next one is turned over from the pile on the left
  deal(e,of,T=1.1,snd){const S=this.S,n=(this.cur+1)%3,c=S.cards[n],o=this.cur>=0?S.cards[this.cur]:null,u0=-PITCH,h0=S.piles[0]+.001;this.face(n,e,of);Object.assign(c,{u:u0,v:0,h:h0+DESK.t,r:PI});this.cur=n;this.live=true;if(snd)snd();
    const a=tw(T,k=>{c.u=mix(u0,0,ease(clamp(k*1.15,0,1)));c.r=PI*(1-ease(clamp(k*1.1,0,1)));c.h=mix(h0,.001,k)+.21*Math.sin(PI*Math.min(1,k*1.04))**1.2},x=>x);
    if(!o)return a;const h1=()=>S.piles[1]+.0012,hs=o.h;return par(a,tw(T*.82,k=>{o.u=PITCH*ease(k);o.h=mix(hs,h1(),k)+.075*Math.sin(PI*k)},x=>x))}
  /* ---- the recorder */
  // the pen goes to nudge k and loss l; with ink it also draws
  aim(k,l){this.S.pen.x=this.signs.xOf(k);this.S.pen.z=Math.max(PEN0,Signs.zOf(l));this.live=true}
  pen(k,l){const P=this.ink,n=P.length,X=j=>this.signs.xOf(P[j][0]);this.aim(k,l);
    if(n>1&&k>P[n-1][0]&&X(n-1)-X(n-2)<1/700&&Math.abs(P[n-1][1]-P[n-2][1])<.05)P[n-1]=[k,l];else if(!n||k>P[n-1][0])P.push([k,l])}
  sheet(x){this.signs.setChart(x);this.live=true}
  wipe(x=1000){this.ink=this.signs.path=[];this.signs.notes=[];this.signs.xmax=0;this.signs.setChart(x);this.S.pen.x=0;this.S.pen.z=1;this.live=true}
  /* ---- every frame: returns true while anything moves */
  update(dt){const S=this.S;let m=this.live;this.live=false;
    for(const f of[this.rods,this.dx,this.dy,this.flags])if(f.step(dt))m=true;
    // the weight bar rests on all the springs at once
    let s=0;for(let v=0;v<24;v++)s+=Math.exp(6*S.sc[v]);S.bar=Math.log(s)/6;
    const lt=this.right>=0?6*(S.bar-S.sc[this.right])*S.tro.on:0;if(Math.abs(lt-S.loss)>1e-4){S.loss+=(lt-S.loss)*(1-Math.exp(-dt*12));m=true}
    const k=1-Math.exp(-dt*this.rate);let d=0;for(let i=0;i<732;i++){const e=this.gT[i]-S.g[i];if(e){S.g[i]=Math.abs(e)<.004?this.gT[i]:S.g[i]+e*k;d=1}}if(d)m=true;
    if(this.pT){const q=1-Math.exp(-dt*11);for(let i=0;i<732;i++){const e=this.pT[i]-S.p[i];if(Math.abs(e)>1e-5){S.p[i]+=e*q;m=true}}}
    // shafts: the engine and the rows of gears turn together
    this.w+=(this.wT-this.w)*(1-Math.exp(-dt*1.6));if(Math.abs(this.w)<.02&&!this.wT)this.w=0;if(this.w){const a=this.w*dt;S.eng+=a;S.feed+=a;S.hand-=a;m=true}
    const gv=clamp(this.w/7,0,1);if(Math.abs(gv-S.gov)>1e-3){S.gov+=(gv-S.gov)*(1-Math.exp(-dt*3));m=true}
    return m}
  place(){const S=this.S,o=this.out;for(const k of MODE)if(this.on.has(k))works[k].place(S,o);
    if(this.on.has('K'))for(let i=0;i<3;i++)this.signs.putCard(i,S.cards[i],!!this.vis[i]);
    if(this.on.has('J'))this.signs.ink(this.stage.cords,this.ink);
    if(this.plates){if(!this.sets){PL.placeStacks(S,o);this.hid=false}else if(!this.hid){PL.hideStacks(o);this.hid=true}for(const q of[1,2])PL.placeGauges(S,o,q,PL.trayHome(S,q))}}
  // sets: the 24 tablets with movable steps (station R) hang where the stacks of plates hang for the cutting
  hang(v){if(this.sets===v)return;this.sets=v;this.S.cut.bare=v;this.live=true}
  // the crank beside the first shaft, turned by hand
  crank(a){const S=this.S;S.hand+=a;S.feed-=a;S.eng-=a;this.live=true}
}
/* ---- the fact board: which block does a ray meet? */
export function factUnder(ray){const c=Math.cos(FACT.yaw),s=Math.sin(FACT.yaw),o=ray.origin,d=ray.direction,ox=o.x-FACT.x,oy=o.y-FACT.y,lx=c*ox+s*oy,ly=-s*ox+c*oy,dx=c*d.x+s*d.y,dy=-s*d.x+c*d.y,y0=FACT.ax-FACT.R*.5;if(dy<=.02)return -1;const t=(y0-ly)/dy;if(t<0)return -1;
  const x=lx+dx*t,z=o.z+d.z*t,q=(x-FACT.x0+.012-.02)/FACT.dx,r=(FACT.z0-z)/FACT.dz,C=Math.round(q),R=Math.round(r);return C<0||C>6||R<0||R>7||Math.abs(q-C)>.49||Math.abs(r-R)>.48?-1:R*7+C}
export const factPoint=k=>local(FACT,FACT.x0+(k%7)*FACT.dx-.012,FACT.ax-FACT.R*.62,FACT.z0-(k/7|0)*FACT.dz);
export const factFrame=k=>{const x=FACT.x0+(k%7)*FACT.dx-.012,z=FACT.z0-(k/7|0)*FACT.dz,y=FACT.ax-FACT.R*.62,w=FACT.len/2+.006,h=.056;return [[x-w,z-h],[x+w,z-h],[x+w,z+h],[x-w,z+h]].map(([a,b])=>local(FACT,a,y,b))};
export {colX};
