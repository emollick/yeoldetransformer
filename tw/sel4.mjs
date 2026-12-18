import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await (await b.newContext({viewport:{width:960,height:540}})).newPage();p.setDefaultTimeout(120000);await p.goto('http://127.0.0.1:8202/index.html?q=0');await p.waitForFunction('window.READY');await p.waitForTimeout(800);
const sel=()=>p.evaluate(()=>getSelection().toString().replace(/\s+/g,' ')),clr=()=>p.evaluate(()=>getSelection().removeAllRanges());
const go=async(q,n)=>{const r=await p.locator(q).first().boundingBox();await p.mouse.move(r.x+20,r.y+r.height/2);await p.mouse.down();await p.mouse.move(700,300,{steps:8});await p.mouse.move(900,20,{steps:8});const s=await sel();await p.mouse.up();console.log('  from',n.padEnd(12),s.length,'letters',JSON.stringify(s.slice(0,60)));await clr()};
for(const old of [1,0]){const h=old?await p.addStyleTag({content:'#app{user-select:auto!important}'}):null;console.log(old?'before':'after');await go('#gt','the title');await go('#gx p','the text');await go('#hd','the name');await go('#steps','the steps');if(h){await h.evaluate(e=>e.remove())}
 if(old)await p.evaluate(()=>0)}
await b.close();
