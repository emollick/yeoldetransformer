// audio.js: every sound is made here, and only when the mechanism makes the event. No samples.
import {bellAt} from './story.js';
export class Sound{
  constructor(){this.on=false;this.ctx=null;this.want=true;this.pos={x:0,y:0,z:2,d:10};this.last={};this.rate=0}
  start(){ // call from a gesture
    if(!this.want)return;if(!this.ctx){const A=window.AudioContext||window.webkitAudioContext;if(!A)return;this.ctx=new A();const c=this.ctx;
      this.master=c.createGain();this.master.gain.value=0;const comp=c.createDynamicsCompressor();comp.threshold.value=-18;comp.ratio.value=5;comp.attack.value=.002;comp.release.value=.12;
      // a little gallery: short stone reverb
      const len=Math.floor(c.sampleRate*1.5),ir=c.createBuffer(2,len,c.sampleRate);for(let k=0;k<2;k++){const d=ir.getChannelData(k);for(let i=0;i<len;i++){const t=i/c.sampleRate;d[i]=(Math.random()*2-1)*Math.exp(-t*4.2)*(t<.012?t/.012:1)*(Math.random()<.5?1:.3)}}
      this.rev=c.createConvolver();this.rev.buffer=ir;const rg=c.createGain();rg.gain.value=.2;const lp=c.createBiquadFilter();lp.type='lowpass';lp.frequency.value=3600;this.rev.connect(lp).connect(rg).connect(comp);
      this.bus=c.createGain();this.bus.connect(comp);this.bus.connect(this.rev);comp.connect(this.master).connect(c.destination);
      const nb=c.createBuffer(1,c.sampleRate*2,c.sampleRate),nd=nb.getChannelData(0);for(let i=0;i<nd.length;i++)nd[i]=Math.random()*2-1;this.noise=nb;
      // links falling on links: short clicks, close together and uneven
      const rb=c.createBuffer(1,c.sampleRate*2,c.sampleRate),rd=rb.getChannelData(0);for(let k=0;k<420;k++){const at=Math.floor(Math.random()*(rd.length-900)),a=Math.pow(Math.random(),2.2)*.9+.08,n=120+Math.floor(Math.random()*420);for(let i=0;i<n;i++)rd[at+i]+=a*(Math.random()*2-1)*Math.exp(-i/(n*.22))}
      // running sounds: gear mesh, flywheel, chain, pouring
      this.mesh=this.loop('bandpass',900,1.6,[2.6,1.2,-3.8]);this.fly=this.loop('lowpass',120,.8,[5.8,.7,.7]);this.chain=this.loop('bandpass',3100,1.1,[-4.5,.15,4],rb);this.roll=this.loop('bandpass',1800,3,[-3.6,0,1.2]);this.tea=this.loop('bandpass',1500,4,[-2.2,-1.6,.8])}
    this.ctx.resume();this.on=true;this.master.gain.setTargetAtTime(1.4,this.ctx.currentTime,.08)}
  mute(){this.want=false;this.on=false;if(this.ctx)this.master.gain.setTargetAtTime(0,this.ctx.currentTime,.04)}
  unmute(){this.want=true;this.start()}
  loop(type,f,q,p,buf){const c=this.ctx,s=c.createBufferSource();s.buffer=buf||this.noise;s.loop=true;s.playbackRate.value=buf?1:.8+Math.random()*.4;const b=c.createBiquadFilter();b.type=type;b.frequency.value=f;b.Q.value=q;const g=c.createGain();g.gain.value=0;const pn=c.createStereoPanner();s.connect(b).connect(g).connect(pn).connect(this.bus);s.start();return {s,b,g,pn,p}}
  // where the listener is: the point looked at and the distance to it
  listen(s){if(Number.isFinite(s.x+s.y+s.z+s.d+s.a))this.pos={x:s.x,y:s.y,z:s.z,d:s.d,a:s.a}}
  place(p){const l=this.pos,cx=l.x+l.d*Math.sin(l.a||0),cy=l.y-l.d*Math.cos(l.a||0);const dx=p[0]-cx,dy=p[1]-cy,dz=p[2]-l.z,ca=Math.cos(l.a||0),sa=Math.sin(l.a||0);const right=dx*ca+dy*sa,D=Math.hypot(dx,dy,dz);return {pan:Math.max(-.85,Math.min(.85,right/Math.max(1.2,D)*1.1)),g:Math.min(1.25,2.2/(1.1+D*.42))}}
  out(p,g){const c=this.ctx,q=this.place(p),n=c.createGain();n.gain.value=g*q.g;const pn=c.createStereoPanner();pn.pan.value=q.pan;n.connect(pn).connect(this.bus);return n}
  thin(k,ms){const n=performance.now();if(n-(this.last[k]||-1e9)<ms)return true;this.last[k]=n;return false}
  // struck metal: a few inharmonic partials
  metal(p,f,{g=.2,d=.25,parts=[1,2.76,5.4,8.9],amps=[1,.5,.25,.12],at=0}={}){if(!this.on)return;const c=this.ctx,t=c.currentTime+at,o=this.out(p,g);parts.forEach((m,i)=>{if(f*m>14000)return;const s=c.createOscillator(),a=c.createGain();s.frequency.value=f*m*(1+(Math.random()-.5)*.006);const dd=d/(1+i*.7);a.gain.setValueAtTime(0,t);a.gain.linearRampToValueAtTime(amps[i],t+.0015);a.gain.exponentialRampToValueAtTime(.0005,t+dd);s.connect(a).connect(o);s.start(t);s.stop(t+dd+.02)})}
  // knock or tick: filtered noise burst
  tick(p,f,{g=.25,d=.03,q=2,type='bandpass',at=0}={}){if(!this.on)return;const c=this.ctx,t=c.currentTime+at,o=this.out(p,g),s=c.createBufferSource();s.buffer=this.noise;const b=c.createBiquadFilter();b.type=type;b.frequency.value=f;b.Q.value=q;const a=c.createGain();a.gain.setValueAtTime(1,t);a.gain.exponentialRampToValueAtTime(.001,t+d);s.connect(b).connect(a).connect(o);s.start(t,Math.random());s.stop(t+d+.02)}
  thud(p,f,{g=.4,d=.14,at=0}={}){if(!this.on)return;const c=this.ctx,t=c.currentTime+at,o=this.out(p,g),s=c.createOscillator(),a=c.createGain();s.frequency.setValueAtTime(f*1.7,t);s.frequency.exponentialRampToValueAtTime(f,t+.04);a.gain.setValueAtTime(1,t);a.gain.exponentialRampToValueAtTime(.001,t+d);s.connect(a).connect(o);s.start(t);s.stop(t+d+.02);this.tick(p,f*9,{g:g*.5,d:.02,at})}
  bell(p,f=1180,g=.22){if(!this.on)return;this.metal(p,f,{g,d:2.4,parts:[.5,1,1.19,1.56,2,2.66,3.01,4.1],amps:[.25,1,.55,.3,.5,.22,.16,.1]});this.tick(p,5200,{g:g*.6,d:.012})}
  /* ------ events: called every frame with the previous and present state (forward motion only) */
  events(A,S,rate){
    if(!this.on||!A)return;const a=A.t,b=S.t,sameCycle=A.cycle===S.cycle;const t0=sameCycle?a:a-24;
    const hit=x=>t0<x&&b>=x;const V=S.sim?S.sim.M.V:null;
    const HEAD=[-4.57,-.15,1.4],CAR=[-5.3,.15,.9],B=[-3.6,0,1.3],XV=v=>-.05+.22*v;
    // once a tick: the main shaft's pinion takes a tooth
    if(Math.floor(t0)!==Math.floor(b)&&!this.thin('tk',45))this.tick([2,.7,.4],1500,{g:.12,d:.018,q:3});
    // read steps
    for(let k=1;k<=17;k++){const s=k<=16?k:23+0;const base=k<=16?k:23;
      if(hit(base+.02)&&!this.thin('gs',50))this.tick(CAR,760,{g:.2,d:.03});
      if(hit(base+.4375)&&!this.thin('gl',50)){this.thud(CAR,150,{g:.36,d:.11});this.tick(CAR,2300,{g:.2,d:.02})}
      if(k<=17){const r=S.P.reads[k-1];
        if(hit(base+.5)&&!this.thin('cb',40)){const vals=r?[...(r.key||[]),...(r.v||[])]:[];for(let i=0;i<7;i++)this.metal(HEAD,1350+170*i+(vals[i]>-2?vals[i]*120:-160),{g:.05,d:.09,at:i*.007/Math.max(1,rate/3),parts:[1,2.9],amps:[1,.3]});this.tick(HEAD,3400,{g:.12,d:.03})}
        if(hit(base+.94)&&!this.thin('cl',40))this.tick(HEAD,2600,{g:.12,d:.025,q:4})}}
    if(hit(.02))this.tick(B,420,{g:.3,d:.12,q:1.2});if(hit(.36)){this.thud(B,210,{g:.25});this.tick(B,2900,{g:.2})}
    if(hit(.6))this.tick(HEAD,3000,{g:.15,d:.03});if(hit(.74)){this.thud(B,260,{g:.3,d:.08});this.tick(B,1900,{g:.25})}
    // key, bail, trigger, tablet
    if(S.forced){if(hit(17.32))this.tick([XV(S.choice),-.75,.6],1900,{g:.4,d:.02});if(hit(17.88)){this.thud([XV(S.choice),-.75,.5],170,{g:.5,d:.09});this.tick([XV(S.choice),-.75,.5],3200,{g:.3,d:.02})}}
    else{const touch=S.bail>S.bailCam+1e-4,was=A.bail>A.bailCam+1e-4;if(touch&&!was&&sameCycle&&b>17)  {this.thud([XV(S.choice),0,4.4],130,{g:.65,d:.22});this.metal([XV(S.choice),0,4.4],720,{g:.16,d:.35})}}
    if(hit(18.1)){this.metal([XV(S.choice),.1,4.4],2400,{g:.1,d:.25,parts:[1,2.01,3.02],amps:[1,.4,.2]});this.tick([XV(S.choice),.1,4.6],3600,{g:.25,d:.015})}
    if(hit(18.35))this.tick([XV(S.choice),.12,4.95],2100,{g:.22,d:.02});
    if(hit(18.68)){this.metal([XV(S.choice),.15,4.6],1580,{g:.2,d:.3});this.tick([XV(S.choice),.15,4.6],2500,{g:.3,d:.03})}
    if(hit(S.arrive+.215)){this.thud([-4.5,.15,1.2],190,{g:.55,d:.14});this.metal([-4.5,.15,1.2],1280,{g:.22,d:.28})}
    if(hit(bellAt(S))){this.bell([-5.39,.13,2.74],S.P.stop?980:1240,.2);if(S.P.stop)this.bell([-5.39,.13,2.74],1960,.1)}
    if(hit(22.78)){this.thud([-4.6,.15,1.2],240,{g:.4,d:.09});this.tick([-4.6,.15,1.2],1700,{g:.3,d:.03})}
    if(hit(22.95))this.tick(B,900,{g:.2,d:.03});
    if(hit(23.97)||hit(-.03)){this.tick([-1,.5,4.8],2800,{g:.2,d:.02});this.tick([-1,.5,4.8],2200,{g:.18,d:.02,at:.05})}
  }
  // running noises follow speeds
  running(S,w,chainV,rollV,pour){if(!this.on)return;const t=this.ctx.currentTime,set=(l,g,f)=>{const q=this.place(l.p);l.g.gain.setTargetAtTime(g*q.g,t,.06);l.pn.pan.setTargetAtTime(q.pan,t,.1);if(f)l.b.frequency.setTargetAtTime(f,t,.08)};
    const s=Math.min(1,w/8);set(this.mesh,.05*Math.sqrt(s),500+Math.min(2200,w*170));set(this.fly,.3*Math.sqrt(s),60+Math.min(160,w*18));set(this.chain,Math.min(.5,chainV*.17),2300+Math.min(1500,chainV*220));this.chain.s.playbackRate.setTargetAtTime(Math.max(.45,Math.min(1.5,.4+chainV*.16)),t,.1);set(this.roll,Math.min(.06,rollV*.05),1500+rollV*150);set(this.tea,pour?.22:0,900+Math.random()*900);
    if(chainV>.02){this.chAcc=(this.chAcc||0)+chainV/60/.055;while(this.chAcc>1){this.chAcc-=1;if(!this.thin('ch',22))this.tick([-4.4+Math.random()*.2,.15,4.5],3600+Math.random()*1800,{g:.12,d:.012,q:5})}}}
  clang(p){this.metal(p,410,{g:.38,d:1.5,parts:[1,1.51,2.32,3.1,4.7,6.2],amps:[1,.7,.6,.4,.3,.2]});this.thud(p,95,{g:.55,d:.3});for(let i=0;i<9;i++)this.tick([p[0]+Math.random()-.5,p[1],p[2]+Math.random()-.5],2200+Math.random()*2500,{g:.2,d:.02,at:.03+Math.random()*.35})}
  slide(p){if(!this.thin('sl',35))this.tick(p,2700,{g:.16,d:.014,q:6})}
  ratchet(p){if(!this.thin('rt',70))this.tick(p,1250,{g:.3,d:.02,q:4})}
  tap(){this.tick([0,-2,1],2400,{g:.2,d:.012})}
}
