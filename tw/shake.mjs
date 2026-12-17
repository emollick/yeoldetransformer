// the sheet of real runs: node shake.mjs seed [seed..]   default facts, the visit's own code without drawing in between
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for(const s of process.argv.slice(2).map(Number)){const p=await b.newPage({viewport:{width:1280,height:720},colorScheme:'light'});p.setDefaultTimeout(600000);p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('http://127.0.0.1:8202/index.html?q=0');await p.waitForFunction('window.READY');
  const r=await p.evaluate(s=>{const v=AM.visit;v.go('facts');v.go('cards');v.fast(()=>v.run.finish('main'));v.T.seed(s);v.T.random();v.card=v.first();v.go('meter');v.fast(()=>v.run.finish('main'));v.go('run');let n=0;while(v.id!=='trained'&&n++<200000){v.advance(1/60);if(v.halt){v.halt=null;v.leg++;v.legT=v.t}}for(let i=0;i<200;i++)v.advance(1/60);return {n,k:v.nudges,kicks:v.T.kicks,notes:v.notes.map(n=>[n.k,+n.l.toFixed(2),n.head,n.say].join(' | ')),xmax:v.signs.xmax,img:v.signs.chart.c.toDataURL('image/jpeg',.9)}},s);
  (await import('fs')).writeFileSync(`/home/user/tw/shots/sh_${s}.jpg`,Buffer.from(r.img.split(',')[1],'base64'));delete r.img;console.log(s,JSON.stringify(r,null,1));await p.close()}
await b.close();
