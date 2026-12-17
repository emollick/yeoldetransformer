// drives the page: node pg.mjs 'steps json' W H [dark] ; steps: [name, js, wait ms]  (js runs in the page; a screenshot after each named step)
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [steps,W='1440',H='810',theme='light',url='http://127.0.0.1:8202/index.html?q=2']=process.argv.slice(2);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({deviceScaleFactor:+(process.env.DSF||1),viewport:{width:+W,height:+H},colorScheme:theme,reducedMotion:process.env.MOVE?'no-preference':'reduce',hasTouch:!!process.env.TOUCH,isMobile:!!process.env.TOUCH});const p=await ctx.newPage();p.setDefaultTimeout(600000);
p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log('>',t.slice(0,600))});p.on('pageerror',e=>console.log('ERR',e.message,e.stack?.split('\n').slice(0,5).join(' | ')));
const t0=Date.now();await p.goto(url);await p.waitForFunction('window.READY',null,{timeout:300000});console.log('ready',Date.now()-t0,'ms');
for(const [n,js,w] of JSON.parse(steps)){const t=Date.now();if(js){const r=await p.evaluate(js);if(r!==undefined)console.log(n,JSON.stringify(r).slice(0,1500))}if(w)await p.waitForTimeout(w);if(n&&n[0]!=='-'){await p.screenshot({path:`/home/user/tw/shots/${n}.png`});console.log(n,Date.now()-t,'ms')}}
await b.close();
