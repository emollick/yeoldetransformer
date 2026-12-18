import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
// node shot1.mjs url out.png W H 'js to run before' [views json]
const [url,views,pre='',W='1280',H='720',wait='900']=process.argv.slice(2);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:+W,height:+H},colorScheme:process.env.DARK?'dark':'light',reducedMotion:'reduce'});const p=await ctx.newPage();p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log('>',t.slice(0,400))});p.on('pageerror',e=>console.log('ERR',e.message,e.stack?.split('\n').slice(0,4).join(' | ')));
const t0=Date.now();await p.goto(url);await p.waitForFunction('window.READY',null,{timeout:300000});console.log('ready',Date.now()-t0);
if(pre)await p.evaluate(pre);
for(const [n,g] of JSON.parse(views)){await p.evaluate(g=>{if(!g)return;AM.rig.lim.d[1]=40;AM.rig.s={...AM.rig.s,...g};AM.rig.fly=null;AM.rig.goal=null},g);await p.waitForTimeout(+wait);await p.screenshot({path:`shots/${n}.png`});console.log(n)}
await b.close();
