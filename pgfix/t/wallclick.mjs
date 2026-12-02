import {browser,open,OUT} from './lib.mjs';
const b=await browser();
for(const [w,h,touch] of [[1440,900,0],[2560,1300,0],[820,1180,1],[390,844,1]]){const H=await open(b,{w,h,q:0,touch:!!touch,mobile:!!touch}),{p}=H;await p.evaluate(()=>document.querySelector('#go').click());await p.evaluate(()=>{AM.skip(1);AM.sim.running=false});
  let s=987654321;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;
  for(const v of ['whole','wall1','wall2','tea']){let close=0,ds=[],n=6,ch=0;for(let i=0;i<n;i++){await p.evaluate(v=>{AM.go(v);AM.skip(3)},v);
    const r0=await p.evaluate(()=>{const q=s=>document.querySelector(s).getBoundingClientRect();const c=document.querySelector('#gl').getBoundingClientRect(),t=q('#top'),l=q('#label'),vw=q('#views'),dk=q('#desk');return {d:AM.rig.s.d,top:t.bottom,bot:Math.min(dk.top,innerWidth<700?l.top:dk.top,innerWidth<1180?vw.top:dk.top),left:8,right:innerWidth>=1180?vw.left-8:innerWidth-8}});
    const x=r0.left+(r0.right-r0.left)*(.3+.4*rnd()),y=r0.top+(r0.bot-r0.top)*(.35+.3*rnd());
    if(touch)await p.touchscreen.tap(x,y);else{await p.mouse.move(x,y);await p.waitForTimeout(80);await Promise.all([p.mouse.down(),p.mouse.up()])}await p.waitForTimeout(120);await p.evaluate(()=>AM.skip(2));
    const r=await p.evaluate(()=>({d:AM.rig.s.d,cur:AM.cur,ch:AM.sim.changed()}));ds.push(r0.d.toFixed(1)+'>'+r.d.toFixed(1));if(r.cur==='free'&&r.d<r0.d-.2)close++;ch+=r.ch}
   console.log(w+'x'+h,v,'came close',close,'of',n,'changed',ch,ds.join(' '))}
  console.log('errors',H.errs.length,H.el());await H.close()}
await b.close();
