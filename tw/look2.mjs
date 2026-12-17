// like look.mjs, but the page stays open and reads views from a file again and again: node look2.mjs & ; then write shots/n/job.json {setup?, list:[[name,cam,js]...], W?,H?}
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');import fs from 'fs';
const port=process.argv[2]||'a',J=`/home/user/tw/shots/n/job_${port}.json`,D=`/home/user/tw/shots/n/done_${port}.txt`,mode=process.argv[3]||'machine',[W,H]=(process.argv[4]||'1200x800').split('x').map(Number);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:W,height:H},colorScheme:'light',reducedMotion:'reduce'});const p=await ctx.newPage();p.setDefaultTimeout(600000);let log=[];
p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))log.push('> '+t.slice(0,600))});p.on('pageerror',e=>log.push('ERR '+e.message+' '+e.stack?.split('\n').slice(0,5).join(' | ')));
await p.goto(`http://127.0.0.1:8202/index.html?q=2`);await p.waitForFunction('window.READY',null,{timeout:300000});
await p.evaluate(async mode=>{const m=await fetch('dev_s0.json').then(r=>r.json()),n=await import('./js/net.js');const v=AM.visit;v.knows=v.ripe=true;v.T.data(v.facts);v.T.p.set(n.fromModel(m));v.T.begin();v.nudges=900;v.card=v.first();window.frameOff=1;
  if(mode==='machine'){v.cutter.shape(v.T.p);v.S.pl.fill(2);for(const q of[1,2])v.S.gp[q].fill(2);await new Promise(r=>{const f=()=>v.machine.ready||v.machine.failed?r():setTimeout(f,300);f()});v.go('curtain');AM.skip(1);v.run.finish('main');v.S.curt=1;v.works(false);v.keys(true);v.user=true;v.go('rack');v.user=true}else v.go('cut1');document.querySelector('#app').classList.add('bare');AM.skip(.2)},mode);
fs.writeFileSync(D,'ready\n'+log.join('\n'));log=[];
for(;;){if(fs.existsSync(J)){let j;try{j=JSON.parse(fs.readFileSync(J,'utf8'))}catch(_){await new Promise(r=>setTimeout(r,200));continue}fs.unlinkSync(J);if(j.quit)break;
  try{if(j.bare!=null)await p.evaluate(v=>document.querySelector('#app').classList.toggle('bare',v),j.bare);if(j.setup){const r=await p.evaluate(j.setup);if(r!==undefined)log.push(JSON.stringify(r)?.slice(0,3000))}
  for(const [n,c,js] of j.list||[]){if(js){const r=await p.evaluate(js);if(r!==undefined)log.push(n+' '+JSON.stringify(r).slice(0,1500))}
    await p.evaluate(c=>{const v=AM.visit;v.need=true;v.bench.live=true;if(c){v.user=true;AM.rig.jump(c);AM.rig.goal=null}AM.skip(.034);if(c){AM.rig.jump(c);AM.skip(.034)}},c);await p.waitForTimeout(80);await p.screenshot({path:`/home/user/tw/shots/n/${n}.png`})}}catch(e){log.push('FAIL '+e.message.slice(0,600))}
  fs.writeFileSync(D,'done\n'+log.join('\n'));log=[]}await new Promise(r=>setTimeout(r,150))}
await b.close();
