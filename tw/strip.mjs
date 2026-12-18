// the movement between the new steps, a picture every .15 s of the page's time: node --import ./disk.mjs strip.mjs prefix [W H dt]
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [pre='st',W='1280',H='720',dt='.16',theme='light']=process.argv.slice(2);const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({deviceScaleFactor:.5,viewport:{width:+W,height:+H},reducedMotion:'no-preference',colorScheme:theme});const p=await ctx.newPage();p.setDefaultTimeout(120000);p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://127.0.0.1:8202/index.html?q=1');await p.waitForFunction('window.READY&&AM.visit.machine.ready');
const strip=async(n,js,N=15,T=+dt)=>{await p.evaluate(js);for(let i=0;i<N;i++){await p.evaluate(t=>{for(let a=0;a<t-1e-6;a+=1/30)AM.skip(1/30)},T);await p.waitForTimeout(30);await p.screenshot({path:`shots/${pre}_${n}_${String(i).padStart(2,'0')}.png`})}console.log(n)};
await p.evaluate(()=>AM.skip(4));
await strip('a','AM.visit.acts[0].fn()');await p.evaluate(()=>AM.skip(2));await strip('b','AM.visit.acts[0].fn()');await strip('c','0',15,.4);await p.evaluate(()=>AM.until(()=>!AM.visit.busy,20));
await strip('d',"AM.visit.go('caps')");await p.evaluate(()=>AM.skip(2));await strip('e','AM.visit.nextKind()');await p.evaluate(()=>AM.skip(2));await strip('f','AM.visit.nextKind()');await p.evaluate(()=>AM.skip(2));await strip('g','AM.visit.nextKind()');await p.evaluate(()=>AM.skip(2));await strip('h',"AM.visit.go('facts')");
await b.close();
