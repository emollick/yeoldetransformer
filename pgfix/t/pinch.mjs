import {browser,open} from './lib.mjs';
const b=await browser();
for(const [w,h] of [[820,1180],[390,844]]){
 const H=await open(b,{w,h,touch:true,mobile:true,q:0,reduce:true}),{p}=H;const c=await H.ctx.newCDPSession(p);
 const touch=(type,pts)=>c.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map((a,i)=>({x:a[0],y:a[1],id:i+1}))});
 await p.evaluate(()=>{document.querySelector('#go').click()});await p.waitForTimeout(300);await p.evaluate(()=>{AM.until(()=>AM.sim.cyc===1,200,1/30,true);AM.go('drive');AM.skip(2)});await p.waitForTimeout(400);
 // where is the flywheel on the screen
 const at=await p.evaluate(()=>{const H=AM.hands;const w=H.wheels.slice().sort((a,b)=>b.R-a.R)[0];const L=AM.W.get(w.n);const c=new AM.THREE.Vector3(L.x,L.y,L.z).addScaledVector(w.ax,w.off);c.z+=w.R*.8;const q=H.project(c.x,c.y,c.z);return [q[0]*innerWidth,q[1]*innerHeight,w.n]});
 const d0=await p.evaluate(()=>AM.rig.s.d),T0=await p.evaluate(()=>AM.sim.turn);
 await touch('touchStart',[[at[0],at[1]]]);await p.waitForTimeout(120);const held=await p.evaluate(()=>({drag:!!AM.hands.drag,wheel:AM.hands.drag&&!!AM.hands.drag.wheel,hand:AM.sim.hand}));
 await touch('touchStart',[[at[0],at[1]],[at[0]-60,at[1]-90]]);await p.waitForTimeout(120);
 for(let i=1;i<=8;i++){await touch('touchMove',[[at[0]+i*3,at[1]+i*4],[at[0]-60-i*8,at[1]-90-i*8]]);await p.waitForTimeout(40)}
 await touch('touchEnd',[]);await p.waitForTimeout(1500);
 const r=await p.evaluate(()=>({drag:!!AM.hands.drag,hand:AM.sim.hand,ptrs:AM.rig.ptrs.size,d:AM.rig.s.d,turn:AM.sim.turn,run:AM.sim.running,changed:AM.sim.changed()}));
 await p.waitForTimeout(1500);const t2=await p.evaluate(()=>AM.sim.turn);
 console.log(w+'x'+h,'wheel',at[2],'held',JSON.stringify(held),'d',d0.toFixed(2),'->',r.d.toFixed(2),JSON.stringify(r),'turn then',t2.toFixed(3),t2>r.turn?'runs on':'STUCK');
 // pinches on the walls
 await p.evaluate(()=>{AM.sim.running=false});let z=0,n=0;
 for(const v of ['wall1','wall2'])for(let k=0;k<8;k++){await p.evaluate(v=>{AM.go(v);AM.skip(1.5)},v);await p.waitForTimeout(60);
  const x=w*(.25+.06*k),y=h*(.2+.03*k),d1=await p.evaluate(()=>AM.rig.s.d);await touch('touchStart',[[x,y]]);await p.waitForTimeout(30);await touch('touchStart',[[x,y],[x+70,y+40]]);for(let i=1;i<=6;i++){await touch('touchMove',[[x-i*7,y-i*4],[x+70+i*7,y+40+i*4]]);await p.waitForTimeout(16)}await touch('touchEnd',[]);await p.waitForTimeout(80);const d2=await p.evaluate(()=>AM.rig.s.d);n++;if(d2<d1*.95)z++}
 console.log(w+'x'+h,'wall pinches zoomed',z,'of',n,'pulleys changed',await p.evaluate(()=>AM.sim.changed()),'errors',H.errs.length,H.el());
 // ratchet message where the line is hidden
 await p.evaluate(()=>{document.querySelector('#tabs [data-bay=drive]').click();AM.hands.turn(-.3)});await p.waitForTimeout(200);console.log('hint says:',await p.evaluate(()=>document.querySelector('#hint').textContent+' / hidden '+document.querySelector('#hint').classList.contains('off')));
 await H.close()}
await b.close();
