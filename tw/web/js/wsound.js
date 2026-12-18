// wsound.js: the sounds of the works. Like the machine's, they are made here, when the mechanism makes the event.
const ENGINE=[4.4,-9.7,.8],GEAR=[0,-8,1.6],DESK=[.15,-10.3,.5],RODS=[.15,-4.3,4.5];
export class WSound{
  constructor(sound){this.s=sound;this.mute=false;this.half=0;this.millT=[0,0,0]}
  get on(){return this.s.on&&!this.mute}
  loops(){const s=this.s;if(this.L||!s.ctx)return;this.L={gear:s.loop('bandpass',700,1.4,GEAR),steam:s.loop('lowpass',420,.7,ENGINE),mill:s.loop('bandpass',3100,2.2,[0,-9.8,.9]),mill2:s.loop('bandpass',5200,6,[0,-9.8,.9]),cloth:s.loop('lowpass',900,.6,[.9,-3.4,2.6]),roll:s.loop('bandpass',260,1.2,[1,-1.5,.4])}}
  set(l,g,f,p){if(!this.L)return;const t=this.s.ctx.currentTime,o=this.L[l];if(p)o.p=p;const q=this.s.place(o.p);o.g.gain.setTargetAtTime(g*q.g,t,.07);o.pn.pan.setTargetAtTime(q.pan,t,.1);if(f)o.b.frequency.setTargetAtTime(f,t,.08)}
  hush(){for(const k in this.L||{})this.set(k,0)}
  // every frame: w speed of the engine (rad/s), a its angle
  frame(dt,w,a){if(!this.s.on)return;this.loops();const m=this.mute?0:1,k=Math.min(1,Math.abs(w)/7);this.set('gear',m*.11*Math.sqrt(k),420+k*900);this.set('steam',m*.07*k,200+k*260);
    const h=Math.floor(a/Math.PI);if(h!==this.half){this.half=h;if(this.on&&k>.02&&!this.s.thin('chuff',70)){this.s.tick(ENGINE,330,{g:.5*Math.min(1,.35+k),d:.13,q:.7});this.s.tick(ENGINE,1500,{g:.10,d:.06,q:.8})}}
    for(let q=0;q<3;q++)if(this.millT[q]>0)this.millT[q]-=dt;const c=this.millT.some(t=>t>0)?m:0;this.set('mill',.20*c,2600+500*Math.sin(a*3+dt),this.mp);this.set('mill2',.10*c,4700,this.mp);
    if(this.clothT>0){this.clothT-=dt;this.set('cloth',m*.34*Math.min(1,this.clothT),500+300*Math.random())}else this.set('cloth',0);if(this.rollT>0){this.rollT-=dt;this.set('roll',m*.4*Math.min(1,this.rollT*3),220,this.rp)}else this.set('roll',0)}
  block(p){if(!this.on)return;this.s.thud(p,230,{g:.19,d:.07});this.s.tick(p,2300,{g:.25,d:.02})}
  card(){if(!this.on)return;this.s.tick(DESK,2600,{g:.36,d:.07,q:.8});this.s.tick(DESK,900,{g:.40,d:.04,at:.32})}
  flap(open){if(!this.on)return;this.s.metal(DESK,open?1500:1150,{g:.10,d:.12});this.s.tick(DESK,2100,{g:.25,d:.02,at:open?.1:.02})}
  flag(i){if(!this.on)return;this.s.tick([-2.4+i*.21,-9.4,1],1500+i*60,{g:.55,d:.024,q:3})}
  rods(){if(!this.on)return;for(let i=0;i<14;i++)this.s.metal([-2.4+Math.random()*5,-4.3,4.4],500+Math.random()*700,{g:.045,d:.22,at:Math.random()*.5,parts:[1,2.7],amps:[1,.3]})}
  trolley(){if(!this.on)return;for(let i=0;i<9;i++)this.s.tick(RODS,1100,{g:.34,d:.022,at:i*.09})}
  hang(){if(!this.on)return;this.s.thud(RODS,180,{g:.2,d:.12});this.s.metal(RODS,900,{g:.12,d:.5})}
  drums(n=26,T=1.6){if(!this.on)return;for(let i=0;i<n;i++)this.s.tick([-2.4+Math.random()*5,-4.6-4.6*i/n,3.6-2.5*i/n],1900+Math.random()*900,{g:.46,d:.016,q:4,at:i/n*T})}
  crank(){if(!this.on||this.s.thin('crk',55))return;this.s.tick([2.9,-9.9,.8],1250,{g:.5,d:.022,q:3})}
  lamp(n){if(!this.on||this.s.thin('lamp',60))return;this.s.metal([4.4,-7.3,2.2],760*Math.pow(2,n/56*1.35),{g:.07,d:.5,parts:[1,2,3.01],amps:[1,.35,.12]})}
  valve(){if(!this.on)return;for(let i=0;i<3;i++)this.s.tick(ENGINE,520,{g:.4,d:.5,q:.5,at:i*.35})}
  mill(x,T,q=0){this.mp=[x,-9.8+q*3,.9+q];this.millT[q]=T;if(this.on)this.s.metal([x,-9.8,.9],1900,{g:.05,d:.12})}
  feel(x){if(!this.on)return;for(let i=0;i<13;i++)this.s.metal([x,-9.3+i*.1,1+i*.06],1300+i*70,{g:.05,d:.08,at:i*.018,parts:[1,2.9],amps:[1,.3]})}
  turn(x){if(!this.on)return;this.s.metal([x,-10.1,.8],520,{g:.12,d:.3});this.s.tick([x,-10.1,.8],1700,{g:.2,d:.05})}
  slide(){if(!this.on)return;for(let i=0;i<12;i++)this.s.metal([-2.4+i*.44,-10,.8],380+Math.random()*120,{g:.07,d:.25,at:i*.012})}
  cloth(T){this.clothT=T;if(this.on)for(let i=0;i<30;i++)this.s.tick([(i%2?1:-1)*(1+i*.22),-3.4,5.6],3300,{g:.10,d:.02,at:T*.8*i/30})}
  roll(T,p){this.rollT=T;this.rp=p}
  chain(p){if(!this.on||this.s.thin('chn',70))return;this.s.tick(p,2500+Math.random()*900,{g:.5,d:.02,q:4})}
  home(p){if(!this.on)return;this.s.thud(p,88,{g:.6,d:.34});this.s.metal(p,430,{g:.2,d:.9});this.s.tick(p,1600,{g:.3,d:.03,at:.07})}
  pins(p){if(!this.on)return;for(let i=0;i<12;i++)this.s.tick([p[0],p[1],.9+i*.27],2100+i*40,{g:.10,d:.014,q:4,at:i*.011});this.s.thud(p,210,{g:.22,d:.07,at:.12})}
  done(){if(!this.on)return;[0,4,7,12].forEach((n,i)=>this.s.metal([1,-2,3],520*Math.pow(2,n/12),{g:.11,d:1.8,at:i*.14,parts:[1,2,3.01,4.2],amps:[1,.4,.2,.1]}))}
  plate(i,at=0){if(!this.on)return;const p=[-4.7+i*.06,-7.5,3.05];this.s.tick(p,1500+i*22,{g:.34,d:.03,q:2,at});this.s.thud(p,300,{g:.06,d:.05,at})}
  key(){if(!this.on)return;this.s.tick(DESK,2400,{g:.42,d:.014})}
}
