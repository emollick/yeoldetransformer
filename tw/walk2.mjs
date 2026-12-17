// the page that starts with the machine, at its own speed and with a real mouse: from the finished machine to the first step of the training, and back: node walk2.mjs [url W H]
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');import fs from 'fs';
const [url='http://127.0.0.1:8204/index.html?q=0',W='1000',H='600']=process.argv.slice(2);const dir='/home/user/tw/shots/w2/';fs.mkdirSync(dir,{recursive:true});
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']});let err=0;
const ctx=await b.newContext({viewport:{width:+W,height:+H},reducedMotion:'no-preference'});const p=await ctx.newPage();p.setDefaultTimeout(180000);
p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t)){console.log('>',t.slice(0,500));if(m.type()==='error')err++}});p.on('pageerror',e=>{err++;console.log('ERR',e.message)});
const t0=Date.now(),s=()=>((Date.now()-t0)/1000).toFixed(1)+'s',ev=f=>p.evaluate(f),shot=n=>p.screenshot({path:dir+n+'.png'});let n=0;
const click=async(sel,t)=>{const l=p.locator(sel,{hasText:t}).first();await l.click();n++;console.log(s(),'clicked',t,'->',await ev(()=>AM.mode+' '+AM.visit.id));await p.waitForTimeout(600);await shot(String(n).padStart(2,'0')+'_'+t.replace(/\W+/g,'_'))};
await p.goto(url);await p.waitForFunction('window.READY');console.log(s(),'the machine is there');await p.waitForTimeout(2500);await shot('00_start');
await click('#lb button','See how it was trained');await p.waitForFunction('AM.mode==="works"');await p.waitForTimeout(2500);
await click('#gb button','See what each part does');await click('#gb button','Continue to the first wall');await p.waitForTimeout(6000);await shot('wall1');
// the steel rod with the slider
const r=p.locator('#vr');await r.waitFor({state:'visible'});const bb=await r.boundingBox();await p.mouse.move(bb.x+bb.width*.9,bb.y+bb.height/2);await p.mouse.down();await p.mouse.move(bb.x+bb.width*.2,bb.y+bb.height/2,{steps:8});await p.mouse.up();console.log(s(),'the rod stands at',await ev(()=>AM.visit.rd));
await click('#gb button','Continue to the second wall');await p.locator('#gb button',{hasText:'Take the parts out'}).waitFor();await p.waitForFunction('AM.visit.ph===1');await shot('wall2');
await click('#gb button','Take the parts out');await click('#gb button','Go to the training bench');await click('#gb button','Follow one number');await p.waitForFunction('AM.visit.ph===2');await p.waitForTimeout(1200);await shot('trace');await click('#gb button','Follow another number');
await click('#gb button','Undo the training');await click('#gb button','Turn the screws back');await click('#gb button','Train it yourself');await p.waitForTimeout(2500);await shot('facts');
await click('#tools button','');const snd=await ev(()=>AM.sound.on);console.log(s(),'sound',snd);
await p.locator('#again').click();await p.waitForFunction('AM.mode==="ask"');console.log(s(),'back at the machine');await p.waitForTimeout(2500);await shot('back');
await p.locator('#go').click();await p.waitForTimeout(6000);await shot('asked');console.log(s(),'asked:',await ev(()=>document.querySelector('#label h2').textContent));
console.log('errors',err,s());await b.close();
