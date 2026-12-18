// the diagrams inside the page, used with a real mouse and keyboard: node ex2.mjs [W H] (animations on)
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [W='1440',H='810',touch='']=process.argv.slice(2);let bad=0;const ok=(c,t)=>{if(!c)bad++;console.log(c?'ok   ':'FAIL ',t)};
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']});
const ctx=await b.newContext({viewport:{width:+W,height:+H},colorScheme:'light',reducedMotion:'no-preference',hasTouch:!!touch,isMobile:!!touch});const p=await ctx.newPage();p.setDefaultTimeout(600000);let err=0;
p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t)){console.log('>',t.slice(0,600));if(m.type()==='error')err++}});p.on('pageerror',e=>{err++;console.log('ERR',e.message,e.stack?.split('\n').slice(0,5).join(' | '))});
await p.goto('http://127.0.0.1:8202/index.html?q=0');await p.waitForFunction('window.READY',null,{timeout:300000});
const ev=(f,a)=>p.evaluate(f,a),wait=ms=>p.waitForTimeout(ms),shot=n=>p.screenshot({path:`/home/user/tw/shots/e/x_${n}.png`});
const foc=()=>ev(()=>{const a=document.activeElement;return a.tagName+'.'+a.className+'#'+a.id+' '+(a.textContent||'').slice(0,40)});
await ev(()=>AM.skip(4));await wait(500);
// open from the first step
await p.locator('#ge .ex').click();await wait(500);ok(await ev(()=>AM.dia.shown&&AM.dia.cur.id==='loop'),'the button opens the diagram');console.log('   ',await foc());
const t0=await ev(()=>AM.visit.t);await wait(700);ok(t0===await ev(()=>AM.visit.t),'the bench stands still');ok(await ev(()=>document.querySelector('#hud').inert),'what lies behind cannot be reached');await shot('loop');
// tabbing stays inside
let inside=true;for(let i=0;i<14;i++){await p.keyboard.press('Tab');if(!await ev(()=>document.querySelector('#dia').contains(document.activeElement)))inside=false}ok(inside,'Tab stays in the panel');
await p.keyboard.press('Escape');await wait(200);ok(await ev(()=>!AM.dia.shown),'Escape closes');ok(/ex/.test(await foc()),'the focus is back on the button: '+await foc());const t1=await ev(()=>AM.visit.t);await wait(900);ok(await ev(()=>AM.visit.t)>t1,'the bench goes on');
// after a click on the drawing the focus is nowhere: Escape still closes
await p.locator('#ge .ex').click();await wait(400);await p.mouse.click(+W*.62,+H*.5);await wait(200);console.log('   ',await foc());await p.keyboard.press('Escape');await wait(200);ok(await ev(()=>!AM.dia.shown),'Escape closes after a click on the drawing');
// next, previous, all
await p.locator('#ge .ex').click();await wait(400);await p.locator('#dia .nx').click();await wait(400);ok(await ev(()=>AM.dia.cur.id==='cards'),'next');await p.locator('#dia .pv').click();await wait(300);await p.locator('#dia .pv').click();await wait(400);ok(await ev(()=>AM.dia.cur.id==='tea'),'previous goes round to the last');
await p.locator('#dia .al').click();await p.waitForFunction(()=>[...document.querySelectorAll("#dia .di svg")].filter(s=>s.childNodes.length).length===20,null,{timeout:20000}).catch(()=>{});ok(await ev(()=>AM.dia.root.classList.contains('all')&&[...document.querySelectorAll('#dia .di svg')].filter(s=>s.childNodes.length).length===20),'all 20 pictures in the list');await shot('all');
await p.locator('#dia [data-dia=pulley]').click();await wait(600);ok(await ev(()=>AM.dia.cur.id==='pulley'),'one chosen from the list');
// drag in the pulley diagram: the pulley, the rod
const D=async(x0,y0,x1,y1,n=10)=>{const r=await ev(()=>{const s=document.querySelector('#dia .dv svg').getBoundingClientRect(),z=AM.dia.cur;return [s.left,s.top,s.width/z.W,s.height/z.H]});const X=x=>r[0]+x*r[2],Y=y=>r[1]+y*r[3];await p.mouse.move(X(x0),Y(y0));await p.mouse.down();for(let i=1;i<=n;i++){await p.mouse.move(X(x0+(x1-x0)*i/n),Y(y0+(y1-y0)*i/n));await wait(20)}await p.mouse.up();await wait(80)};
let g=await ev(()=>{const z=AM.dia.cur,g=z.geo();return {...g,w:z.s.w,u:z.s.u}});await D(g.px,g.py+20,g.px,g.py+20-.4*g.su*(g.w>0?-1:1));let g2=await ev(()=>({w:AM.dia.cur.s.w,u:AM.dia.cur.s.u}));ok(Math.abs(g2.w-g.w)>.25,`the step was dragged: ${g.w.toFixed(2)} -> ${g2.w.toFixed(2)}`);
await D(g.cx+g.A,g.cy-g.A*.3,g.cx+g.A,g.cy+g.A*.2);g2=await ev(()=>({w:AM.dia.cur.s.w,u:AM.dia.cur.s.u}));ok(Math.abs(g2.u-g.u)>.5,`the rod was dragged: ${g.u.toFixed(2)} -> ${g2.u.toFixed(2)}`);await shot('pulley');
await p.locator('#dia .dc .btn',{hasText:'Move the rod'}).click();await wait(600);const ua=await ev(()=>AM.dia.cur.s.u);await wait(500);const ub=await ev(()=>AM.dia.cur.s.u);ok(Math.abs(ua-ub)>.03,`the rod moves by itself: ${ua.toFixed(2)} ${ub.toFixed(2)}`);await wait(2800);ok(Math.abs(await ev(()=>AM.dia.cur.s.u)-.8)<1e-6,'and comes to rest');
// slider with the keyboard
await p.locator('#dia input[type=range]').first().focus();const w0=await ev(()=>AM.dia.cur.s.w);for(let i=0;i<5;i++)await p.keyboard.press('ArrowLeft');await wait(100);ok(Math.abs(await ev(()=>AM.dia.cur.s.w)-(w0-.1))<.03,'arrow keys move the slider in steps');
await p.mouse.click(8,8);await wait(200);ok(await ev(()=>!AM.dia.shown),'a click beside the panel closes it');
// a view of the real part
await ev(()=>{AM.visit.go('cards');AM.skip(8);AM.visit.go('guess');AM.skip(8)});await wait(300);await p.locator('#ge .ex').last().click();await wait(600);const id=await ev(()=>AM.dia.cur.id);await ev(()=>AM.visit.look('flags'));await p.locator('#dia .see').click();await wait(300);ok(await ev(()=>!AM.dia.shown&&AM.visit.view==='rods'),id+': shows the real part');
// from the pages of words
await p.locator('#info').click();await wait(300);await p.locator('#about [data-n=train]').click();await wait(200);await p.locator('#about [data-dia=softmax]').click();await wait(500);ok(await ev(()=>AM.dia.shown&&AM.dia.cur.id==='softmax'&&!document.querySelector('#about').hidden),'opened from the pages');await shot('about');await p.keyboard.press('Escape');await wait(200);ok(await ev(()=>!AM.dia.shown&&!document.querySelector('#about').hidden),'back to the page of words');await p.keyboard.press('Escape');await wait(200);ok(await ev(()=>document.querySelector('#about').hidden),'and closed');
await p.locator('#diab').click();await wait(600);ok(await ev(()=>AM.dia.shown&&AM.dia.root.classList.contains('all')),'the list from the toolbar');await p.locator('#dia .dx').click();await wait(200);ok(await ev(()=>!AM.dia.shown),'closed');
// sound: silent while open
await p.locator('#snd').click();await wait(300);const s0=await ev(()=>[AM.sound.on,AM.sound.master.gain.value]);await p.locator('#ge .ex').first().click();await wait(700);const s1=await ev(()=>AM.sound.master.gain.value);await p.keyboard.press('Escape');await wait(700);const s2=await ev(()=>AM.sound.master.gain.value);console.log('    sound',s0,s1.toFixed(3),s2.toFixed(3));ok(!s0[0]||s1<.05&&s2>1,'sound');
console.log('errors',err,'failed',bad);await b.close();
