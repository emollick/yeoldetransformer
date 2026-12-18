import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:1280,height:720},colorScheme:'light',reducedMotion:'reduce'});const p=await ctx.newPage();p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log('>',t.slice(0,200))});p.on('pageerror',e=>console.log('ERR',e.message));
const t0=Date.now();await p.goto('http://localhost:8201/?q=2');await p.waitForFunction('window.READY',null,{timeout:300000});console.log('ready',Date.now()-t0);
await p.waitForTimeout(1500);await p.screenshot({path:'shots/live_whole.png'});
await p.evaluate(()=>{document.querySelector('#bare').click()});
const views=[['room_fwd',{x:.2,y:0,z:2.3,d:17,a:0,e:.1}],['room_right',{x:8,y:-8,z:1.8,d:12,a:-1.57,e:.12}],['room_back',{x:1,y:-12,z:2,d:12,a:3.14,e:.15}],['room_left',{x:-7,y:-8,z:2,d:12,a:1.57,e:.12}],['corner',{x:3,y:-5,z:1.5,d:13,a:-.6,e:.35}]];
for(const [n,g] of views){await p.evaluate(g=>{AM.rig.lim.d[1]=40;AM.rig.s={...AM.rig.s,...g};AM.rig.fly=null;AM.rig.goal=null},g);await p.waitForTimeout(1500);await p.screenshot({path:`shots/${n}.png`});console.log(n)}
await b.close();
