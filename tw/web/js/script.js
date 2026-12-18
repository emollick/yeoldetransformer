// script.js: movements in a fixed order, written as generators. A script gives out (yield) either a number of seconds to wait, or a function of dt that returns true when it is finished.
export const clamp=(x,a,b)=>x<a?a:x>b?b:x,mix=(a,b,t)=>a+(b-a)*t;
export const ease=t=>t*t*(3-2*t),lin=t=>t,easeIn=t=>t*t,easeOut=t=>1-(1-t)*(1-t),ease5=x=>x*x*x*(x*(6*x-15)+10);
// a movement: f runs from 0 to 1 in T seconds
export const tw=(T,f,e=ease)=>{let t=0;return dt=>{t+=dt;const k=T<=0?1:Math.min(1,t/T);f(e(k),k);return k>=1}};
// several at once
export const par=(...c)=>{const d=c.map(()=>false);return dt=>{let all=true;for(let i=0;i<c.length;i++){if(!d[i])d[i]=c[i](dt)===true;if(!d[i])all=false}return all}};
// one after another, each starting gap seconds after the one before it
export const stagger=(n,gap,T,f,e=ease)=>{let t=0;return dt=>{t+=dt;for(let i=0;i<n;i++)f(i,e(clamp((t-i*gap)/T,0,1)));return t>=(n-1)*gap+T}};
export class Runner{
  constructor(){this.list=[]}
  get busy(){return this.list.length>0}
  has(tag){return this.list.some(r=>r.tag===tag&&!r.done)}
  start(g,tag=''){const r={g,w:0,c:null,tag,done:false};this.list.push(r);return r}
  tick(r,dt){let n=0;r.w-=dt;while(!r.done&&n++<500){
      if(r.c){if(r.c(dt)!==true)return;r.c=null;dt=0;r.w=0}else if(r.w>0)return;
      const v=r.g.next();if(v.done){r.done=true;r.value=v.value;return}
      if(typeof v.value==='function')r.c=v.value;else r.w=Math.min(0,r.w)+(+v.value||0)}}
  update(dt){for(const r of[...this.list])this.tick(r,dt);this.list=this.list.filter(r=>!r.done)}
  // carry a script through to its end at once
  finish(tag,max=240,step=1/12){const L=this.list.filter(r=>tag==null||r.tag===tag);for(let t=0;t<max&&L.some(r=>!r.done);t+=step)for(const r of L)if(!r.done)this.tick(r,step);this.list=this.list.filter(r=>!r.done&&!L.includes(r));return L.every(r=>r.done)}
  stop(tag){this.list=this.list.filter(r=>tag!=null&&r.tag!==tag)}
}
