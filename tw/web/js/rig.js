// rig.js: the camera. Orbit, pan and zoom by hand; fly to views along a smooth zoom-and-pan path; ride with moving things.
import * as THREE from 'three';
const ease=x=>x<=0?0:x>=1?1:x*x*x*(x*(6*x-15)+10);
const lerp=(a,b,t)=>a+(b-a)*t;
export class Rig{
  constructor(camera,el){
    this.cam=camera;this.el=el;this.s={x:.2,y:0,z:2.3,d:14,a:0,e:.1};this.v={a:0,e:0,d:0,x:0,y:0,z:0};
    this.goal=null;this.fly=null;this.onUser=()=>{};this.off=[0,0];this.drag=null;this.ptrs=new Map();this.filter=null;
    this.lim={e:[-.12,1.35],d:[.12,19],x:[-8,8.5],y:[-5,2.5],z:[.02,5.6]};this.bind();
  }
  /* go: function returning {x,y,z,d,a,e}; ride: keep following it after the flight */
  to(goal,{ms=null,ride=false}={}){
    const g=goal(),f={...this.s};let da=g.a-f.a;while(da>Math.PI){f.a+=2*Math.PI;da=g.a-f.a}while(da<-Math.PI){f.a-=2*Math.PI;da=g.a-f.a}
    // between front and back go round the near end of the machine, not through it
    if(Math.abs(da)>1.2&&(Math.cos(g.a)<-.15)!==(Math.cos(f.a)<-.15)){const side=(g.x+f.x)/2<0?-1:1,mid=Math.sin(f.a+da/2);if(mid*side<0){f.a+=Math.sign(da)*2*Math.PI;da=g.a-f.a}}
    const u=Math.hypot(g.x-f.x,g.y-f.y,g.z-f.z),r=Math.abs(Math.log(g.d/f.d));const T=ms??Math.min(3200,Math.max(650,520*Math.sqrt(u/Math.max(.25,Math.min(g.d,f.d)))*.9+520*r+380*Math.abs(da)+500));
    this.fly={f,t:0,T:T/1000,da};this.goal=goal;this.ride=ride;this.v={a:0,e:0,d:0,x:0,y:0,z:0};
  }
  jump(g){this.s={...this.s,...g};this.fly=null;this.goal=null}
  get busy(){return !!this.fly}
  // smooth zoom and pan (van Wijk and Nuij): keeps the apparent speed even
  path(f,g,t){
    const u1=Math.hypot(g.x-f.x,g.y-f.y,g.z-f.z),w0=f.d,w1=g.d,rho=1.15;let k,w;
    if(u1<.02||u1/Math.max(w0,w1)<.02){k=t;w=w0*Math.pow(w1/w0,t)}
    else{const r2=rho*rho,b0=(w1*w1-w0*w0+r2*r2*u1*u1)/(2*w0*r2*u1),b1=(w1*w1-w0*w0-r2*r2*u1*u1)/(2*w1*r2*u1);const r0=Math.log(Math.sqrt(b0*b0+1)-b0),r1=Math.log(Math.sqrt(b1*b1+1)-b1),S=(r1-r0)/rho,s=t*S;
      w=w0*Math.cosh(r0)/Math.cosh(rho*s+r0);const u=w0/r2*(Math.cosh(r0)*Math.tanh(rho*s+r0)-Math.sinh(r0));k=u/u1;
      w=Math.min(w,Math.max(w0,w1,u1*.95,1))}
    return {x:lerp(f.x,g.x,k),y:lerp(f.y,g.y,k),z:lerp(f.z,g.z,k),d:w,a:lerp(f.a,g.a,t),e:lerp(f.e,g.e,t)};
  }
  user(){this.fly=null;this.goal=null;this.ride=false;this.onUser()}
  bind(){
    const el=this.el;
    el.addEventListener('contextmenu',e=>e.preventDefault());
    el.addEventListener('pointerdown',e=>{if(this.filter&&this.filter('down',e))return;el.setPointerCapture(e.pointerId);this.ptrs.set(e.pointerId,[e.clientX,e.clientY]);this.btn=e.button||(e.shiftKey?2:0);this.moved=0;el.classList.add('grabbing')});
    el.addEventListener('pointermove',e=>{if(this.filter&&this.filter('move',e))return;const p=this.ptrs.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];
      if(this.ptrs.size===1){this.moved+=Math.abs(dx)+Math.abs(dy);if(this.moved>3){this.user();if(this.btn===2||this.btn===1)this.pan(dx,dy);else this.orbit(dx,dy)}}
      else{const o=[...this.ptrs.entries()].find(([k])=>k!==e.pointerId)[1];const d0=Math.hypot(p[0]-o[0],p[1]-o[1]),d1=Math.hypot(e.clientX-o[0],e.clientY-o[1]);this.user();this.zoom(d0/Math.max(8,d1));this.pan(dx/2,dy/2)}
      p[0]=e.clientX;p[1]=e.clientY});
    const up=e=>{if(this.filter&&this.filter('up',e))return;this.ptrs.delete(e.pointerId);if(!this.ptrs.size)el.classList.remove('grabbing')};
    el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up);
    el.addEventListener('wheel',e=>{e.preventDefault();if(this.filter&&this.filter('wheel',e))return;this.user();const k=e.deltaMode===1?.06:e.ctrlKey?.012:.0013;this.zoom(Math.exp(Math.max(-60,Math.min(60,e.deltaY*(e.deltaMode===1?1:1)))*k),e)},{passive:false});
    el.addEventListener('keydown',e=>{const k=e.key;let ok=true;if(k==='ArrowLeft')this.v.a-=.5;else if(k==='ArrowRight')this.v.a+=.5;else if(k==='ArrowUp')this.v.e+=.35;else if(k==='ArrowDown')this.v.e-=.35;else if(k==='+'||k==='=')this.v.d-=.8;else if(k==='-')this.v.d+=.8;else ok=false;if(ok){e.preventDefault();this.user()}});
  }
  orbit(dx,dy){const k=.0052;this.s.a-=dx*k;this.s.e+=dy*k;this.v.a=-dx*k*18;this.v.e=dy*k*18;this.clampS()}
  axes(){const s=this.s,sa=Math.sin(s.a),ca=Math.cos(s.a),se=Math.sin(s.e),ce=Math.cos(s.e);return {R:[ca,sa,0],U:[-sa*se,ca*se,ce]}}
  pan(dx,dy){const s=this.s,k=2*s.d*Math.tan(this.cam.fov*Math.PI/360)/this.el.clientHeight,{R,U}=this.axes();s.x+=(-R[0]*dx+U[0]*dy)*k;s.y+=(-R[1]*dx+U[1]*dy)*k;s.z+=U[2]*dy*k;this.clampS()}
  zoom(f,e){const s=this.s,d0=s.d;s.d=Math.min(this.lim.d[1],Math.max(this.lim.d[0],s.d*f));
    if(e&&f<1){ // zoom towards the pointer (off: where the target sits on the canvas, pixels from its middle)
      const r=this.el.getBoundingClientRect(),h=2*d0*Math.tan(this.cam.fov*Math.PI/360)/r.height,nx=(e.clientX-r.left-r.width/2-this.off[0])*h,ny=-(e.clientY-r.top-r.height/2-this.off[1])*h,k=1-s.d/d0,{R,U}=this.axes();
      s.x+=(R[0]*nx+U[0]*ny)*k;s.y+=(R[1]*nx+U[1]*ny)*k*.5;s.z+=U[2]*ny*k}
    this.clampS()}
  clampS(){const s=this.s;s.e=Math.max(this.lim.e[0],Math.min(this.lim.e[1],s.e));const l=this.lim;s.x=Math.max(l.x[0],Math.min(l.x[1],s.x));s.y=Math.max(l.y[0],Math.min(l.y[1],s.y));s.z=Math.max(l.z[0],Math.min(l.z[1],s.z))}
  update(dt){
    const s=this.s;
    if(this.fly){const f=this.fly;f.t+=dt;const t=ease(Math.min(1,f.t/f.T)),g=this.goal();let a=g.a;while(a-f.f.a-f.da>Math.PI)a-=2*Math.PI;while(a-f.f.a-f.da<-Math.PI)a+=2*Math.PI;Object.assign(s,this.path(f.f,{...g,a},t));if(f.t>=f.T){this.fly=null;if(!this.ride)this.goal=null}}
    else if(this.ride&&this.goal){const g=this.goal(),k=this.exact?1:1-Math.exp(-dt*7);let a=g.a;while(a-s.a>Math.PI)a-=2*Math.PI;while(a-s.a<-Math.PI)a+=2*Math.PI;s.x+=(g.x-s.x)*k;s.y+=(g.y-s.y)*k;s.z+=(g.z-s.z)*k;s.d+=(g.d-s.d)*k;s.a+=(a-s.a)*k;s.e+=(g.e-s.e)*k}
    else{const v=this.v,m=Math.abs(v.a)+Math.abs(v.e)+Math.abs(v.d);if(m>1e-4&&!this.ptrs.size){s.a+=v.a*dt;s.e+=v.e*dt;s.d*=Math.exp(v.d*dt);const k=Math.exp(-dt*5);v.a*=k;v.e*=k;v.d*=k;this.clampS();s.d=Math.min(this.lim.d[1],Math.max(this.lim.d[0],s.d))}}
    const c=this.cam,ce=Math.cos(s.e);let px=s.x+s.d*ce*Math.sin(s.a),py=s.y-s.d*ce*Math.cos(s.a),pz=s.z+s.d*Math.sin(s.e);
    // stay inside the gallery
    py=Math.max(-17.2,Math.min(3.9,py));px=Math.max(-8.35,Math.min(10.1,px));pz=Math.max(.06,Math.min(7.1,pz));
    c.position.set(px,py,pz);c.lookAt(s.x,s.y,s.z);
    c.near=Math.max(.008,Math.min(.4,s.d*.06));
  }
}
