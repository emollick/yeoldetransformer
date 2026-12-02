// hands.js: what a pointer can take hold of in the gallery: any pulley on either wall, and the wheels that turn the machine by hand.
import * as THREE from 'three';
import {VOC} from './sim.js';
import {CH_NAMES,spoken} from './story.js';
const NS='http://www.w3.org/2000/svg',cl=(x,a,b)=>Math.min(b,Math.max(a,x));
const ARM=13; // metres: from further off than this a drag on a wall looks round, and a click comes closer
const sgn=x=>(x<-.004?'−':x>.004?'+':'')+Math.abs(x).toFixed(2);
export class Hands{
  /* o: {canvas,stage,rig,sim,world,sound,over,tag,state:()=>S,place:(S,out)=>void,onWeight,onCrank} */
  constructor(o){Object.assign(this,o);this.hover=null;this.drag=null;this.wheels=[];this.spin=0;this.m=new THREE.Vector3();this.ray=new THREE.Raycaster();this.pls=[];
    for(let h=0;h<12;h++)for(let i=0;i<8;i++)this.pls.push({wall:1,a:h,b:i,name:`C.pul.${h}.${i}`});
    for(let v=0;v<24;v++)for(let h=0;h<12;h++)this.pls.push({wall:2,a:v,b:h,name:`D.pul.${v}.${h}`});
    this.pls=this.pls.filter(p=>{const L=this.world.get(p.name);p.L=L;return !!L});
    this.rp=[.018,.018];for(const p of this.pls)this.rp[p.wall-1]=this.world.radius(p.name)||.018;
    const g=this.g=document.createElementNS(NS,'g');g.innerHTML='<path class="lv"/><path class="tk"/><circle class="rg"/>';this.over.appendChild(g);const f=this.wg=document.createElementNS(NS,'g');f.innerHTML='<path class="lv"/>';f.style.display='none';this.over.appendChild(f);[this.lv,this.tk,this.rg]=g.children;g.style.display='none';
    this.rig.filter=(type,e)=>this.filter(type,e);
    this.canvas.addEventListener('pointerleave',()=>{if(!this.drag){this.pend=null;this.setHover(null);this.setWheel(null)}});
    this.findWheels();
  }
  /* ---- wheels that can be turned by hand: whatever in the drive turns fast enough on a fixed axis. Axis, gearing and size are measured, not assumed */
  findWheels(){
    const S=this.state(),at=t=>{const o={},S2=this.sim.M.state(this.sim.P,t);S2.M=this.sim.M;S2.T=S.T;S2.sim=this.sim;this.place(S2,{node:(n,p,q)=>{o[n]=[p.slice(),(q||[0,0,0,1]).slice()]},cord(){}},'F');return o};
    let A,B,C2,D2;try{A=at(5.5);B=at(5.51);C2=at(19.7);D2=at(19.71)}catch(e){return}
    const turnOf=(a,b)=>{const d=new THREE.Quaternion(...b[1]).multiply(new THREE.Quaternion(...a[1]).invert());return 2*Math.atan2(Math.hypot(d.x,d.y,d.z),Math.abs(d.w))};
    for(const n in A){const a=A[n],b=B[n];if(!b||Math.abs(turnOf(a,b)-turnOf(C2[n],D2[n]))>1e-4||Math.hypot(a[0][0]-b[0][0],a[0][1]-b[0][1],a[0][2]-b[0][2])>1e-5)continue;const q0=new THREE.Quaternion(...a[1]),d=new THREE.Quaternion(...b[1]).multiply(q0.clone().invert());if(d.w<0)d.set(-d.x,-d.y,-d.z,-d.w);const s=Math.hypot(d.x,d.y,d.z),ang=2*Math.atan2(s,d.w);if(ang<.01)continue;
      const V=this.world.local(n);if(!V)continue;const ax=new THREE.Vector3(d.x/s,d.y/s,d.z/s),l=ax.clone().applyQuaternion(q0.clone().invert());let R=0;for(let i=0;i<V.length;i+=3){const k=V[i]*l.x+V[i+1]*l.y+V[i+2]*l.z;R=Math.max(R,Math.hypot(V[i]-k*l.x,V[i+1]-k*l.y,V[i+2]-k*l.z))}
      if(R<.12)continue;let m=0,c=0;for(let i=0;i<V.length;i+=3){const k=V[i]*l.x+V[i+1]*l.y+V[i+2]*l.z;if(Math.hypot(V[i]-k*l.x,V[i+1]-k*l.y,V[i+2]-k*l.z)>R*.9){m+=k;c++}}
      this.wheels.push({n,ax,per:ang/.01,R,off:c?m/c:0})} // per: radians per tick about ax; off: where its rim lies along the axis
    this.wheels.sort((a,b)=>b.R-a.R);
  }
  ndc(e){const r=this.canvas.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top,r.width,r.height]}
  setRay(e){const [x,y,w,h]=this.ndc(e);this.ray.setFromCamera(new THREE.Vector2(x/w*2-1,-(y/h*2-1)),this.stage.camera)}
  project(x,y,z){const e=this.stage.pv.elements,w=e[3]*x+e[7]*y+e[11]*z+e[15];if(w<.01)return null;return [(e[0]*x+e[4]*y+e[8]*z+e[12])/w*.5+.5,.5-(e[1]*x+e[5]*y+e[9]*z+e[13])/w*.5,w]}
  wheelAt(e){if(!this.wheels.length)return null;this.setRay(e);const touch=e.pointerType==='touch';let best=null;
    for(const w of this.wheels){const L=this.world.get(w.n);if(!L||!Number.isFinite(L.x))continue;const c=new THREE.Vector3(L.x,L.y,L.z).addScaledVector(w.ax,w.off),o=this.ray.ray.origin,d=this.ray.ray.direction;const dn=d.dot(w.ax);let hit=null;
      if(Math.abs(dn)>.12){const t=c.clone().sub(o).dot(w.ax)/dn;if(t>0){const p=o.clone().addScaledVector(d,t),r=p.distanceTo(c);if(r<w.R*(touch?1.15:1.05)&&(w.R<.2||r>w.R*.3))hit={t,p}}}
      else{const t=c.clone().sub(o).dot(d),p=o.clone().addScaledVector(d,t);if(t>0&&p.distanceTo(c)<w.R*.95)hit={t,p,edge:true}}
      if(hit&&!this.hidden(hit.p,.1)&&(!best||hit.t<best.t))best={...hit,w,c}}
    return best}
  // is something nearer in the way? (uses the depth that the ambient occlusion pass left behind)
  hidden(c,tol){const z=this.stage.depthAt&&this.stage.depthAt(c);return z!=null&&z>0&&z<c.clone().applyMatrix4(this.stage.camera.matrixWorldInverse).z*-1-tol}
  /* ---- pulleys */
  pick(e,touch){const [mx,my,w,h]=this.ndc(e),kpx=h/(2*Math.tan(this.stage.camera.fov*Math.PI/360)),e0=this.stage.camera.position;let best=null,bd=1e9;const min=touch?3.6:1.9;
    for(const p of this.pls){const L=p.L;if(!Number.isFinite(L.x))continue;const q=this.project(L.x,L.y,L.z);if(!q)continue;const rp=this.rp[p.wall-1]*kpx/q[2];if(rp<min||!touch&&q[2]>ARM)continue;const d=Math.hypot(q[0]*w-mx,q[1]*h-my),lim=touch?Math.max(20,rp*1.2):Math.max(8,rp*1.15);if(d<lim&&d<bd){bd=d;best=p}}
    if(!best)return null;const L=best.L,y=e0.y<L.y?L.y-.02:L.y+.02;if(this.hidden(new THREE.Vector3(L.x,y,L.z),.09))return null;return best}
  // the nearest pulley to a tap on a wall too far away for its pulleys to be taken hold of
  near(e,touch){const [mx,my,w,h]=this.ndc(e),kpx=h/(2*Math.tan(this.stage.camera.fov*Math.PI/360));let best=null,bd=1,z=0; // seen from near, the pulleys stand further apart
    for(const p of this.pls){const L=p.L;if(!Number.isFinite(L.x))continue;const q=this.project(L.x,L.y,L.z);if(!q)continue;const d=Math.hypot(q[0]*w-mx,q[1]*h-my)/Math.max(touch?26:20,.2*kpx/q[2]);if(d<bd){bd=d;best=p;z=q[2]}}
    if(!best||z>2*this.rig.s.d||z<1.3*Math.min(4.5,this.rp[best.wall-1]*kpx/(touch?7.5:6)))return null; // not a wall far behind what is looked at, nor one that is close already
    const L=best.L,y=this.stage.camera.position.y<L.y?L.y-.02:L.y+.02;return this.hidden(new THREE.Vector3(L.x,y,L.z),.3)?null:best}
  ends(p){ // where this pulley would stand at weight -1 and +1: ask the station itself
    const S=this.state(),W=p.wall===1?this.sim.W1:this.sim.W2,keep=W[p.a][p.b],o=[];for(const w of[-1,1]){W[p.a][p.b]=w;let at=null;this.place(S,{node:(n,q)=>{if(n===p.name)at=q.slice()},cord(){}},p.wall===1?'C':'D');o.push(at)}W[p.a][p.b]=keep;return o}
  setHover(p){if(p===this.hover)return;this.hover=p;this.canvas.classList.toggle('weight',!!p);this.canvas.classList.toggle('v',!!p&&p.wall===2);this.E=p?this.ends(p):null;this.stage.dirty=true;this.draw()}
  text(p){const w=this.sim.weight(p.wall,p.a,p.b);const what=p.wall===1?`${CH_NAMES[p.b]} rod to bar ${p.a+1}`:`bar ${p.b+1} to ${spoken(VOC[p.a])}`;return (this.drag&&this.drag.p===p&&this.sim.locked)?'The bail is holding the rods':`<b>${sgn(w)}</b> ${what}`}
  draw(){ // ring, lever and label over the picture
    const p=this.hover;if(!p||!this.E||!this.E[0]||!this.E[1]){this.g.style.display='none';this.tag.hidden=true;return}
    const w=this.canvas.clientWidth,h=this.canvas.clientHeight,L=p.L,q=this.project(L.x,L.y,L.z),a=this.project(...this.E[0]),b=this.project(...this.E[1]);if(!q||!a||!b){this.g.style.display='none';this.tag.hidden=true;return}
    const kpx=h/(2*Math.tan(this.stage.camera.fov*Math.PI/360)),R=Math.max(7,this.rp[p.wall-1]*kpx/q[2]*1.25),X=v=>v[0]*w,Y=v=>v[1]*h;
    this.g.style.display='';this.lv.setAttribute('d',`M${X(a)} ${Y(a)}L${X(b)} ${Y(b)}`);const dx=X(b)-X(a),dy=Y(b)-Y(a),n=Math.hypot(dx,dy)||1,nx=-dy/n,ny=dx/n;let d='';for(const f of[0,.25,.5,.75,1]){const l=f%.5?3:5,x=X(a)+dx*f,y=Y(a)+dy*f;d+=`M${x-nx*l} ${y-ny*l}L${x+nx*l} ${y+ny*l}`}this.tk.setAttribute('d',d);
    this.rg.setAttribute('cx',X(q));this.rg.setAttribute('cy',Y(q));this.rg.setAttribute('r',R);this.g.classList.toggle('hold',!!this.drag);this.g.classList.toggle('moved',Math.abs(this.sim.weight(p.wall,p.a,p.b)-this.sim.orig[p.wall===1?'W1':'W2'][p.a][p.b])>.004);
    const t=this.text(p);if(this._t!==t){this.tag.innerHTML=t;this._t=t}this.tag.hidden=false;const tw=this.tag.offsetWidth,th=this.tag.offsetHeight;let x=X(q)+R+12,y=Y(q)-th-8;if(x+tw>w-12)x=X(q)-R-12-tw;if(y<8)y=Y(q)+R+10;this.tag.style.transform=`translate(${Math.round(cl(x,8,w-tw-8))}px,${Math.round(y)}px)`}
  setWheel(h){const w=h?h.w:null;if(w===this.hoverW)return;this.hoverW=w;this.canvas.classList.toggle('wheel',!!w);if(!w){this.wg.style.display='none';if(!this.hover)this.tag.hidden=true}else this.drawWheel()}
  drawWheel(){const w=this.hoverW;if(!w||this.hover)return;const L=this.world.get(w.n),c=new THREE.Vector3(L.x,L.y,L.z).addScaledVector(w.ax,w.off),u=new THREE.Vector3(0,0,1).cross(w.ax);if(u.lengthSq()<1e-4)u.set(1,0,0);u.normalize();const v=w.ax.clone().cross(u),W=this.canvas.clientWidth,H=this.canvas.clientHeight;let d='',top=null;
    for(let i=0;i<=56;i++){const a=i/56*2*Math.PI,p=c.clone().addScaledVector(u,Math.cos(a)*w.R*1.03).addScaledVector(v,Math.sin(a)*w.R*1.03),q=this.project(p.x,p.y,p.z);if(!q)return;const x=q[0]*W,y=q[1]*H;d+=(i?'L':'M')+x.toFixed(1)+' '+y.toFixed(1);if(!top||y<top[1])top=[x,y]}
    this.wg.style.display='';this.wg.firstChild.setAttribute('d',d);const t='Drag it round, or scroll, to turn the machine';if(this._t!==t){this.tag.textContent=t;this._t=t}this.tag.hidden=!!this.drag;const tw=this.tag.offsetWidth,th=this.tag.offsetHeight;this.tag.style.transform=`translate(${Math.round(cl(top[0]-tw/2,8,W-tw-8))}px,${Math.round(Math.max(8,top[1]-th-10))}px)`}
  /* ---- events */
  filter(type,e){
    const touch=e.pointerType==='touch';
    if(type==='down'){
      if(this.drag){ // a second finger: what the first one holds is let go, and the two fingers move the picture
        const d=this.drag;if(e.pointerId===d.id)return true;this.drag=null;this.tap=null;this.canvas.classList.remove('grabbing');if(d.wheel)this.release();else if(this.sim.weight(d.p.wall,d.p.a,d.p.b)!==d.w0)this.sim.setWeight(d.p.wall,d.p.a,d.p.b,d.w0);this.setHover(null);this.setWheel(null);this.rig.ptrs.set(d.id,d.at);return false}
      this.tap=null;if(e.button||e.shiftKey||this.rig.ptrs.size)return false;const at=[e.clientX,e.clientY];
      const p=this.pick(e,touch);if(p){this.setHover(p);this.canvas.setPointerCapture(e.pointerId);const w=this.sim.weight(p.wall,p.a,p.b),f=this.frac(e);this.drag={p,id:e.pointerId,off:f==null?0:w-f,w0:w,at,x:at[0],y:at[1]};this.draw();this.onGesture();return true}
      const hit=this.wheelAt(e);if(hit){this.canvas.setPointerCapture(e.pointerId);this.drag={wheel:hit.w,id:e.pointerId,at,c:hit.c,last:hit.edge?null:hit.p.clone().sub(hit.c),y:e.clientY,edge:!!hit.edge};this.sim.hand=true;this.spin=0;this.canvas.classList.add('grabbing');this.hoverW=hit.w;this.drawWheel();this.onGesture();return true}
      this.tap={x:e.clientX,y:e.clientY,t:e.timeStamp,id:e.pointerId};return false} // the event's own time: a slow picture does not make a click into a press
    if(type==='move'){
      if(this.drag&&e.pointerId===this.drag.id){this.drag.at=[e.clientX,e.clientY];this.drag.p?this.moveWeight(e):this.moveWheel(e);return true}
      const k=this.tap;if(k&&Math.hypot(e.clientX-k.x,e.clientY-k.y)>(touch?9:4))this.tap=null;
      if(!touch&&!this.rig.ptrs.size)this.pend=e;return false}
    if(type==='up'){if(this.drag&&e.pointerId===this.drag.id){const d=this.drag;this.drag=null;this.canvas.classList.remove('grabbing');if(d.wheel){this.release();if(touch)this.setWheel(null)}else{const p=d.p;if(e.type==='pointerup'&&Math.hypot(e.clientX-d.x,e.clientY-d.y)<(touch?9:3)&&this.near(e,touch)){if(this.sim.weight(p.wall,p.a,p.b)!==d.w0)this.sim.setWeight(p.wall,p.a,p.b,d.w0);this.onNear&&this.onNear(p,touch)}else this.onWeight&&this.onWeight(p,true);if(touch)setTimeout(()=>{if(!this.drag)this.setHover(null)},1600)}this.draw();return true}
      const k=this.tap;this.tap=null;if(k&&k.id===e.pointerId&&e.type==='pointerup'&&e.timeStamp-k.t<450){const p=this.near(e,touch);if(p)this.onNear&&this.onNear(p,touch)}return false}
    if(type==='wheel'){const hit=this.wheelAt(e);if(!hit)return false;this.onGesture();this.turn(-Math.sign(e.deltaY)*Math.min(.5,Math.abs(e.deltaY)*(e.deltaMode===1?.02:.0016))*-1);return true}
    return false}
  frac(e){const [mx,my,w,h]=this.ndc(e);if(!this.E)return null;const a=this.project(...this.E[0]),b=this.project(...this.E[1]);if(!a||!b)return null;const ax=a[0]*w,ay=a[1]*h,dx=b[0]*w-ax,dy=b[1]*h-ay,l=dx*dx+dy*dy;if(l<4)return null;return -1+2*((mx-ax)*dx+(my-ay)*dy)/l}
  moveWeight(e){const d=this.drag,p=d.p;this.E=this.ends(p);const f=this.frac(e);if(f==null)return;if(this.sim.locked){this.draw();return}let w=cl(f+d.off,-1,1);const o=this.sim.orig[p.wall===1?'W1':'W2'][p.a][p.b];
    if(this.sim.setWeight(p.wall,p.a,p.b,w)){this.sound.slide([p.L.x,p.L.y,p.L.z]);this.onWeight&&this.onWeight(p,false)}this.draw()}
  moveWheel(e){const d=this.drag;let ang=0;
    if(d.edge){ang=(d.y-e.clientY)/60;d.y=e.clientY}
    else{this.setRay(e);const o=this.ray.ray.origin,r=this.ray.ray.direction,n=d.wheel.ax,dn=r.dot(n);if(Math.abs(dn)<.05)return;const t=d.c.clone().sub(o).dot(n)/dn;if(t<=0)return;const v=o.clone().addScaledVector(r,t).sub(d.c);const a=d.last,cr=a.clone().cross(v).dot(n),dt=a.dot(v);ang=Math.atan2(cr,dt);d.last=v}
    this.turn(ang/d.wheel.per)}
  turn(ticks){if(ticks>0)this.sim.pending+=ticks;else if(ticks<-.002){this.sound.ratchet([5.8,.6,.6]);this.onRatchet&&this.onRatchet()}this.onCrank&&this.onCrank(ticks)}
  release(){this.sim.hand=false}
  update(S){ // once a frame
    if(this.pend&&!this.drag){const e=this.pend;this.pend=null;const p=this.pick(e,false);this.setHover(p);this.setWheel(p?null:this.wheelAt(e))}
    if(this.hover){if(!this.drag&&!this._far(this.hover)){this.setHover(null)}else this.draw()}else if(this.hoverW)this.drawWheel()
  }
  _far(p){const q=this.project(p.L.x,p.L.y,p.L.z);if(!q)return false;const h=this.canvas.clientHeight;return q[2]<ARM+.5&&this.rp[p.wall-1]*h/(2*Math.tan(this.stage.camera.fov*Math.PI/360))/q[2]>1.7}
}
