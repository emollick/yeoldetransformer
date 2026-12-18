// the step with the blue caps while the walls of the machine have not arrived yet, and after the connection has failed: node --import ./disk.mjs slow.mjs [W H touch]
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [W='1280',H='720',touch='']=process.argv.slice(2);const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});let bad=0;
const ctx=await b.newContext({viewport:{width:+W,height:+H},colorScheme:'light',reducedMotion:'no-preference',hasTouch:!!touch,isMobile:!!touch});const p=await ctx.newPage();p.setDefaultTimeout(120000);
p.on('pageerror',e=>{bad++;console.log('ERR',e.message,e.stack?.split('\n').slice(0,4).join(' | '))});const ok=(c,t)=>{if(!c)bad++;console.log(c?'  ok  ':'  FAIL',t)};
let mode='hold',held=[];await ctx.route(/data\/(C|D)\.wasm/,r=>{if(mode==='open')return r.fallback();if(mode==='cut')return r.abort();held.push(r)});
const say=()=>p.evaluate(()=>({id:AM.visit.id,title:document.querySelector('#gt').textContent,text:document.querySelector('#gx').textContent.slice(0,120),btn:[...document.querySelectorAll('#gb button')].map(b=>b.textContent+(b.disabled?' (off)':'')).join(' / '),pair:getComputedStyle(document.querySelector('#pair')).display+' '+!document.querySelector('#pair').hidden,two:!!AM.stage.two&&AM.stage.two.open,grab:AM.visit.grabs.length}));
await p.goto('http://127.0.0.1:8202/index.html?q=0');await p.waitForFunction('window.READY');await p.evaluate(()=>AM.skip(2));
await p.evaluate(()=>{AM.visit.go('tabs');AM.skip(1.5);AM.visit.go('tab1');AM.skip(3)});await p.waitForTimeout(500);console.log(await say());
await p.evaluate(()=>{AM.visit.go('caps');AM.skip(3)});await p.waitForTimeout(600);console.log('held',held.length,await say());await p.screenshot({path:'shots/slow1.png'});
ok(/still loading/.test((await say()).text),'the page says that the part is still on its way');
await p.evaluate(()=>{AM.visit.nextKind();AM.skip(3)});await p.waitForTimeout(400);await p.screenshot({path:'shots/slow2.png'});await p.evaluate(()=>{AM.visit.nextKind();AM.visit.nextKind();AM.visit.nextKind();AM.skip(3)});
mode='open';for(const r of held)await r.fallback();await p.waitForFunction("AM.visit.machine.ready");await p.waitForTimeout(900);await p.evaluate(()=>AM.skip(1));console.log('arrived',await say());await p.screenshot({path:'shots/slow3.png'});
ok(/384 of them/.test((await say()).text),'the text changes when the wall has arrived');ok((await say()).grab===1,'the screw can be dragged now');
// a second visit, with a broken connection
mode='cut';await p.reload();await p.waitForFunction('window.READY');await p.evaluate(()=>{AM.skip(2);AM.visit.go('caps');AM.skip(3)});await p.waitForFunction('AM.visit.machine.failed');await p.waitForTimeout(500);console.log('broken',await say());await p.screenshot({path:'shots/slow4.png'});
ok(/didn’t load/.test((await say()).text),'the page says that the part did not arrive');
mode='open';await p.evaluate(()=>[...document.querySelectorAll('#gb button')].find(b=>/Try again/.test(b.textContent)).click());await p.waitForFunction("AM.visit.machine.ready");await p.waitForTimeout(900);await p.evaluate(()=>AM.skip(1));console.log('after another try',await say());await p.screenshot({path:'shots/slow5.png'});
ok(/384 of them/.test((await say()).text),'the wall is there after another try');
console.log('errors',bad);await b.close();
