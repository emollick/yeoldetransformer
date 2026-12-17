// cutter.js: the work of the three cutting carriages, column by column, the chips that fly off, and the turning of the finished stacks.
import {BANK,CR,RAM,RACK,CAS,colX,gy,gz} from '../kin/W_geo.js';
import * as PL from './plates.js';
import {clamp,mix,tw,par,ease,easeIn,easeOut,lin} from './script.js';
const PI=Math.PI,OUT=1.143,ROW1=gy(0)-.45,ROW2=gy(0)-.58,NCH=170;
export const COLS=[24,9,24];
/* ---- curls of brass */
function chipStation(W){const M=[];for(const [n,r0,r1,w,turn] of[[9,.0068,.0042,.0048,.95],[8,.0086,.0066,.0036,.6],[7,.0046,.0034,.0060,.75]]){const b=new PL.Mb(W.mat('brass')),L=[0,1,2,3,4,5];
    for(const s of[1,-1]){const ix=[];for(let i=0;i<=n;i++){const t=i/n,a=2*PI*turn*t,r=r0+(r1-r0)*t,nx=s*Math.cos(a),nz=s*Math.sin(a);ix.push([b.v(r*Math.cos(a),-w/2+.002*t,r*Math.sin(a),[nx,0,nz]),b.v(r*Math.cos(a),w/2+.002*t,r*Math.sin(a),[nx,0,nz])])}for(let i=0;i<n;i++){const[a,c]=ix[i],[d,e]=ix[i+1];b.tri(L,a,c,e);b.tri(L,a,e,d)}}M.push(b.done())}
  return {st:'X',meshes:M,nodes:Array.from({length:NCH},(_,i)=>['X.'+i,i%3]),statics:[],stM:new Float32Array(0),sn:[]}}
export class Cutter{
  constructor(bench,W,labels){this.b=bench;this.W=W;this.labels=labels;this.ch=[];this.next=0;this.flow=[];this.speed=0;this.done=0;this.snd=null;W.addStation(chipStation(W),{cast:false});for(let i=0;i<NCH;i++){this.ch.push({on:false,p:[0,0,-50],v:[0,0,0],a:[1,0,0],w:0,t:0});W.node('X.'+i,[0,0,-50])}
    W.addStation(PL.blanks(W,labels));this.b.plates=true}
  reset(){const S=this.b.S,c=S.cut;c.x=[CR.park,CR.park,CR.park];c.c=[null,null,null];c.q=[0,0,0];c.l=[[1,1],[1],[1]];c.ram.fill(0);c.flip.fill(0);c.cas=[0,0,0];c.heap=0;S.pl.fill(0);for(const q of[1,2])S.gp[q].fill(0);this.done=0;this.speed=0;this.b.live=true}
  // the finished plates, in the shape of the numbers p
  shape(p){this.of=Float32Array.from(p);for(const s of['Pc','Et'])this.W.remove(s);const c=PL.cut(this.W,this.labels,p);this.W.addStation(c.Pc);this.W.addStation(c.Et);const P=[0,0,-50];for(const st of[c.Pc,c.Et])for(const n of st.nodes)this.W.node(n[0],P);this.b.live=true}
  /* ---- chips: from = {x,w,y,z,n per second} */
  emit(x,w,y,z){const c=this.ch[this.next];this.next=(this.next+1)%NCH;c.on=true;c.t=0;c.p=[x+(Math.random()-.5)*w,y+(Math.random()-.5)*.012,z+.004];const s=.35+Math.random()*.75;c.v=[(Math.random()-.5)*.9,-(.15+Math.random()*.75)*s,.35+Math.random()*1.15];const a=Math.random()*6.28,b=Math.random()*2-1,r=Math.sqrt(1-b*b);c.a=[r*Math.cos(a),r*Math.sin(a),b];c.w=8+Math.random()*26}
  cutting(k,x,w,y,z,n){this.flow[k]={x,w,y,z,n,acc:this.flow[k]?.acc||0}}
  update(dt){const S=this.b.S;let m=false;if(this.speed>0){S.cut.spin+=dt*this.speed;m=true}
    for(let k=0;k<3;k++){const f=this.flow[k];if(!f||!f.n)continue;f.acc+=dt*f.n;while(f.acc>1){f.acc-=1;this.emit(f.x,f.w,f.y,f.z)}}
    const h=Math.min(dt,.04);for(let i=0;i<NCH;i++){const c=this.ch[i];if(!c.on)continue;m=true;c.t+=h;c.v[2]-=9.8*h*.62;for(let j=0;j<3;j++)c.p[j]+=c.v[j]*h;c.v[0]*=1-h*.8;c.v[1]*=1-h*.8;
      const floor=c.p[1]>-9.47||c.p[1]<-10.03?.0:.575;if(c.p[2]<floor||c.t>3){c.on=false;c.p[2]=-50}
      const a=c.w*c.t/2,s=Math.sin(a);this.W.node('X.'+i,c.p,[c.a[0]*s,c.a[1]*s,c.a[2]*s,Math.cos(a)])}
    return m}
  clear(){for(let i=0;i<NCH;i++){this.ch[i].on=false;this.W.node('X.'+i,[0,0,-50])}this.flow=[]}
  /* ---- carriage A: a stack of twelve word plates. T: seconds for one word */
  *word(v,T,ev){const S=this.b.S,c=S.cut,b=this.b,x0=c.x[0],x1=colX(v),far=Math.abs(x1-x0),snd=this.snd,go=(d,f,e)=>tw(T*d,(k,r)=>{f(k,r);b.live=true},e);
    yield go(.14*Math.max(1,Math.min(3,far/.6)),k=>{c.x[0]=mix(x0,x1,k)});c.x[0]=x1;c.c[0]=v;if(ev)ev('over',v);
    if(snd)snd('feel',x1);yield go(.15,k=>{c.q[0]=k},lin);if(ev)ev('felt',v);
    yield go(.05,k=>{c.l[0][0]=1-k});
    const run=(a,z,row,st)=>go(.20,(k,r)=>{c.ram[v]=mix(a,z,k);let on=0;for(let j=0;j<12;j++){const y=PL.plateY(S,v,j),i=v*12+j;if(st===1?y<row:y>row){if(S.pl[i]<st)S.pl[i]=st}if(Math.abs(y-row)<.024)on=1}this.cutting(0,x1,.19,row,RACK.z+.088,on?150:0)},ease);
    if(snd)snd('mill',x1,T*.2);yield run(0,OUT,ROW1,1);this.cutting(0,0,0,0,0,0);if(ev)ev('first',v);
    yield par(go(.04,k=>{c.l[0][0]=k}),go(.15,k=>{c.flip[v]=PI*k}));if(snd)snd('turn',x1);
    yield go(.05,k=>{c.l[0][1]=1-k});if(snd)snd('mill',x1,T*.2);yield run(OUT,0,ROW2,2);this.cutting(0,0,0,0,0,0);c.ram[v]=0;this.done+=13;
    for(let j=0;j<12;j++)S.pl[v*12+j]=2;
    yield par(go(.05,k=>{c.l[0][1]=k}),go(.13,k=>{c.q[0]=1-k},lin));c.c[0]=null}
  /* ---- the stack that was cut comes forward and turns upright, and the carriage makes way for a look at the screws behind it; and back again */
  *show(v,T=2.0){const S=this.b.S,c=S.cut,x0=c.x[0],x1=x0+(v<18?.74:-.74),up=c.flip[v]>.1;if(this.snd)this.snd('slide',colX(v));yield par(tw(T*.45,k=>{c.ram[v]=OUT*k;this.b.live=true}),tw(T*.62,k=>{c.x[0]=mix(x0,x1,k)}));if(up){if(this.snd)this.snd('turn',colX(v));yield tw(T*.42,k=>{c.flip[v]=PI+PI*k;this.b.live=true})}c.flip[v]=0;this.b.live=true}
  *back(v,T=.6){const S=this.b.S,c=S.cut,r=c.ram[v];if(this.snd)this.snd('slide',colX(v));yield tw(T,k=>{c.ram[v]=r*(1-k);this.b.live=true});c.ram[v]=0}
  /* ---- carriages B and C: pulley plates, one at a time */
  *gauge(q,i,T){const S=this.b.S,c=S.cut,b=this.b,B=BANK[q],C=CR.cars[q],x0=c.x[q],x1=B.x(i),snd=this.snd,go=(d,f,e)=>tw(T*d,k=>{f(k);b.live=true},e),y=gy(B.g0)-.345,z=gz(B.g0)+C.tip;
    yield go(.22,k=>{c.x[q]=mix(x0,x1,k)});c.x[q]=x1;c.c[q]=i;yield go(.20,k=>{c.q[q]=k},lin);yield go(.07,k=>{c.l[q][0]=1-k});if(snd)snd('mill',x1,T*.2,q);
    this.cutting(q,x1,.17,y,z,70);yield go(.19,k=>{c.cas[q]=k;if(k>.45)S.gp[q][i]=2},lin);this.cutting(q,0,0,0,0,0);yield par(go(.14,k=>{c.cas[q]=1-k}),go(.07,k=>{c.l[q][0]=k}));S.gp[q][i]=2;this.done+=B.rows;
    yield go(.16,k=>{c.q[q]=1-k},lin);c.c[q]=null}
  *park(k,T=1.2){const c=this.b.S.cut,x0=c.x[k];yield tw(T,e=>{c.x[k]=mix(x0,CR.park,e);this.b.live=true})}
  /* ---- at the end every second stack comes forward, turns upright and goes back; then the others */
  *upright(T=1.5){const S=this.b.S,c=S.cut,L=[0,1].map(o=>[...Array(12).keys()].map(i=>2*i+o).filter(v=>c.flip[v]>.1));for(const o of[0,1]){if(this.snd)this.snd('slide',.15);yield tw(T*.30,k=>{for(const v of L[o])c.ram[v]=OUT*k;this.b.live=true});if(this.snd)this.snd('turnall',.15);yield tw(T*.42,k=>{for(const v of L[o])c.flip[v]=PI+PI*k;this.b.live=true});yield tw(T*.30,k=>{for(const v of L[o])c.ram[v]=OUT*(1-k);this.b.live=true})}
    c.flip.fill(0);this.b.live=true}
}
