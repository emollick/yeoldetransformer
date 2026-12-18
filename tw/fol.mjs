// the marked screw and its step for several rows: node fol.mjs W H tag [touch]
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [W=390,H=844,tag='fo',touch='1']=process.argv.slice(2);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:+W,height:+H},reducedMotion:'reduce',hasTouch:!!touch,isMobile:!!touch});const p=await ctx.newPage();p.setDefaultTimeout(600000);p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://127.0.0.1:8202/index.html?q=1');await p.waitForFunction('window.READY&&AM.visit.machine.ready',null,{timeout:300000});
await p.evaluate(async()=>{const m=await fetch('dev_s0.json').then(r=>r.json()),n=await import('./js/net.js');const v=AM.visit;v.reduce=false;v.guide=false;v.card=v.first();v.knows=v.ripe=true;v.T.data(v.facts);v.T.p.set(n.fromModel(m));v.T.begin();v.nudges=900;v.go('cut1');AM.skip(1,1/20);v.cutFirst()});
await p.evaluate(()=>AM.until(()=>AM.visit.ph===2,60,1/20));
for(const r of [0,2,5,6,8,12]){await p.evaluate(r=>{AM.visit.nr=r;AM.visit.need=true;AM.visit.look('follow',1);AM.visit.draw();AM.skip(1.2,1/20)},r);await p.waitForTimeout(200);await p.evaluate(()=>AM.skip(.6,1/20));await p.waitForTimeout(90);await p.screenshot({path:`shots/f/${tag}_${r}.png`});console.log(r,await p.evaluate(()=>[...document.querySelectorAll('.lab')].filter(e=>!e.hidden).map(e=>e.textContent).join(' | ')))}
await b.close();
