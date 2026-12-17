// the page that starts with the machine: its pages of words, every "show me" on them, all diagrams before and after the own training, and the way back while the bench is still on its way: node pg2.mjs [W H theme touch]
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');import fs from 'fs';
const [W='1440',H='810',theme='light',touch='']=process.argv.slice(2);let bad=0,err=0;const ok=(c,t)=>{if(!c)bad++;console.log(c?'ok   ':'FAIL ',t)};const dir='/home/user/tw/shots/g/';fs.mkdirSync(dir,{recursive:true});
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:+W,height:+H},colorScheme:theme,reducedMotion:'reduce',hasTouch:!!touch,isMobile:!!touch});const p=await ctx.newPage();p.setDefaultTimeout(600000);
p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t)){console.log('>',t.slice(0,600));if(m.type()==='error')err++}});p.on('pageerror',e=>{err++;console.log('ERR',e.message,e.stack?.split('\n').slice(0,5).join(' | '))});
const ev=(f,a)=>p.evaluate(f,a),wait=ms=>p.waitForTimeout(ms),shot=n=>p.screenshot({path:`${dir}${W}_${n}.png`});
// the files of the bench wait until we let them go
let free=false,held=[];await ctx.route(/data\/(st_)?[HIJKLMN]\b|data\/.*[HIJKLMN]\.bin/,r=>{if(free)return r.fallback();held.push(r)});
await p.goto('http://127.0.0.1:8202/index2.html?q=0');await p.waitForFunction('window.READY',null,{timeout:300000});await ev(()=>AM.skip(3));
ok(!(await ev(()=>AM.visit.hall.ready)),'the bench has not arrived, held back: '+held.length+' files');
await ev(()=>[...document.querySelectorAll('#lb button')][0].click());await wait(600);await ev(()=>AM.skip(.5));console.log('    ',await ev(()=>AM.mode+' | '+document.querySelector('#lb').textContent+' | '+document.querySelector('#again').title));await shot('wait');
// the pages of words at the machine
await ev(()=>document.querySelector('#info').click());await wait(250);
const names=await ev(()=>[...document.querySelectorAll('#about [data-n]')].map(b=>b.dataset.n));
for(const n of names){await ev(n=>document.querySelector(`#about [data-n=${n}]`).click(),n);await wait(120);const r=await ev(()=>{const a=document.querySelector('#about .nb');return {h:a.querySelector('h2').textContent,words:a.innerText.split(/\s+/).length,see:[...a.querySelectorAll('.see')].filter(x=>x.offsetParent).length,all:a.querySelectorAll('.see').length,dg:a.querySelectorAll('.dg').length,wide:a.scrollWidth-a.clientWidth}});console.log('    ',n,JSON.stringify(r));ok(r.wide<=0,'no page wider than its frame');if(['what','use','made'].includes(n)){await shot('p_'+n);await ev(()=>{const a=document.querySelector('#about .nb');a.scrollTop=a.scrollHeight});await wait(80);await shot('p_'+n+'2')}}
await ev(()=>document.querySelector('#aboutx').click());await wait(200);
// now the bench may come
free=true;for(const r of held)await r.fallback();await p.waitForFunction('AM.mode==="works"',null,{timeout:200000});await wait(400);await ev(()=>AM.skip(1));ok(await ev(()=>AM.visit.id==='parts'),'the page goes on to the parts by itself as soon as the bench is there');
await ev(()=>AM.visit.toMachine());await p.waitForFunction('AM.mode==="ask"');await wait(300);
// all diagrams at the machine
const all=async tag=>{const ids=await ev(()=>AM.dia.constructor&&[...document.querySelectorAll('[data-dia]')].length&&null);const L=['loop','cards','calc','softmax','loss','slope','back','nudge','wheel','first','spread','plates','step','round','pulley','tablet','attention','row','score','tea'];for(const id of L){await ev(id=>AM.dia.open(id),id);await p.waitForFunction(id=>AM.dia.shown&&AM.dia.cur&&AM.dia.cur.id===id,id);await wait(id==='first'?5000:350);const r=await ev(()=>{const d=document.querySelector('#dia');return {src:(d.innerText.match(/(These are (the|your)[^.]*\.|Your model isn’t[^.]*\.|The snapshots from[^.]*\.|These are snapshots[^.]*\.)/)||[''])[0],see:!!d.querySelector('.see'),over:(e=>e.scrollHeight-e.clientHeight)(d.querySelector('.dt')||d),nodes:d.querySelectorAll('.dv svg *').length}});console.log('    ',tag,id,JSON.stringify(r));ok(r.nodes>5,id+' is drawn');if(['cards','first','plates','row'].includes(id))await shot(`d_${tag}_${id}`)}await ev(()=>document.querySelector('#dia .dx').click());await wait(150)};
await all('machine');
// the same after going back to the start: the model is not trained
await ev(()=>AM.visit.hall.ready);await ev(()=>document.querySelector('#again').click());await p.waitForFunction('AM.mode==="works"');await wait(300);await ev(()=>{AM.visit.go('out');AM.until(()=>AM.visit.ph===1,60,1/20);AM.visit.go('then');AM.until(()=>AM.visit.ph===1,60,1/20);AM.visit.go('blank');AM.skip(2)});await all('bench trained');
await ev(()=>{AM.visit.turnBack();AM.until(()=>AM.visit.ph===2,60,1/20)});await ev(()=>{for(const id of['cards','plates','first','spread'])AM.dia.open(id)});await wait(5000);await all('bench random');
console.log('errors',err,'failed',bad);await b.close();
