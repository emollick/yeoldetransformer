// try places to stand in the page that starts with the machine: node vw.mjs tag "prep" 'name {view}' ...
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [tag,prep,W,H,touch,...V]=process.argv.slice(2);const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:+W,height:+H},colorScheme:'light',reducedMotion:'reduce',hasTouch:touch==='t',isMobile:touch==='t'});const p=await ctx.newPage();p.setDefaultTimeout(600000);
p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log('>',t.slice(0,600))});p.on('pageerror',e=>console.log('ERR',e.message,e.stack?.split('\n').slice(0,5).join(' | ')));
await p.goto('http://127.0.0.1:8202/index2.html?q=1');await p.waitForFunction('window.READY&&AM.visit.hall.ready',null,{timeout:300000});
await p.evaluate(()=>{[...document.querySelectorAll('#lb button')][0].click()});await p.waitForFunction('AM.mode==="works"');await p.evaluate(()=>AM.skip(1));
await p.evaluate(s=>new Function(s)(),prep);await p.waitForTimeout(300);
for(const s of V){const i=s.indexOf(' '),n=s.slice(0,i);await p.evaluate(async v=>{const m=await import('./js/visit.js');m.VW.try_=new Function('return '+v)();AM.visit.look('try_',1);AM.skip(1);AM.skip(.5)},s.slice(i+1));await p.waitForTimeout(250);await p.screenshot({path:`/home/user/tw/shots/k/${tag}_${n}.png`});console.log(n,await p.evaluate(()=>{const s=AM.rig.s;return JSON.stringify({d:+s.d.toFixed(2),cam:AM.stage.camera.position.toArray().map(x=>+x.toFixed(2))})}))}
await b.close();
