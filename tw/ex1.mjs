// the explain buttons on the page: node ex1.mjs W H theme tag [touch]
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [W='1440',H='810',theme='light',tag='e',touch='']=process.argv.slice(2);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:+W,height:+H},colorScheme:theme,reducedMotion:'reduce',hasTouch:!!touch,isMobile:!!touch});const p=await ctx.newPage();p.setDefaultTimeout(600000);
p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log('>',t.slice(0,600))});p.on('pageerror',e=>console.log('ERR',e.message,e.stack?.split('\n').slice(0,5).join(' | ')));
await p.goto('http://127.0.0.1:8202/index.html?q=0');await p.waitForFunction('window.READY',null,{timeout:300000});
const shot=async n=>{await p.screenshot({path:`/home/user/tw/shots/e/${tag}_${n}.png`});const o=await p.evaluate(()=>{const g=document.querySelector('#gs'),e=document.querySelector('#ge');return {id:AM.visit.id,over:g.scrollHeight-g.clientHeight,gs:g.clientHeight,ex:[...e.querySelectorAll('button')].map(b=>b.textContent+' '+Math.round(b.getBoundingClientRect().height)),side:document.documentElement.scrollWidth-innerWidth}});console.log(n,JSON.stringify(o))};
const ev=f=>p.evaluate(f);
await ev(()=>AM.skip(4));await shot('intro');
for(const s of['facts','cards','own','guess','loss','one','corr','turn','meter']){await p.evaluate(s=>{AM.visit.go(s);AM.skip(9)},s);await shot(s)}
await ev(()=>{const v=AM.visit;v.go('run');AM.skip(4);v.speed=1;AM.until(()=>v.halt,60,1/30,true);AM.skip(1)});await shot('run');
await ev(()=>{const v=AM.visit;v.guide=false;v.halt=null;v.leg++;v.speed=4;AM.until(()=>v.id==='trained',80,1/30,true);v.speed=1;AM.skip(2)});await shot('trained');
await ev(()=>{AM.visit.go('cut1');AM.skip(9)});await shot('cut1');await ev(()=>{AM.visit.go('cut2');AM.skip(4);AM.visit.run.finish('main');AM.skip(2)});await shot('cut2');
await p.waitForFunction('AM.visit.machine.ready');await ev(()=>{AM.visit.go('curtain');AM.skip(9)});await shot('curtain');
for(const s of['rack','set1','push1','set2','push2','keys']){await ev(()=>AM.skip(.5));await p.evaluate(s=>{const v=AM.visit;if(v.id!==s)v.go(s);AM.skip(4)},s);await shot(s);await p.evaluate(s=>{AM.visit.asm.finish(s)},s)}
await ev(()=>{AM.visit.go('ready');AM.skip(4)});await shot('ready');
await ev(()=>{AM.visit.toMachine()});await p.waitForFunction('AM.mode==="ask"');await p.waitForTimeout(900);await ev(()=>AM.skip(3));await shot('ask');
await ev(()=>{AM.go('head');AM.skip(3)});await shot('askhead');
await b.close();
