// the shadow in the second picture: follows the part, and the page comes to rest after a movement. node lateT.mjs
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:1280,height:720},colorScheme:'light',reducedMotion:'no-preference'});const p=await ctx.newPage();p.setDefaultTimeout(600000);p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://127.0.0.1:8202/index.html?q=1');await p.waitForFunction('window.READY&&AM.visit.machine.ready',null,{timeout:300000});
await p.evaluate(()=>{AM.visit.go('caps');AM.skip(4)});await p.waitForTimeout(1500);
const st=()=>p.evaluate(()=>({late:AM.stage.late,pend:!!AM.stage.sh2.pend,frame:AM.stage.frameN}));
console.log('at rest',await st());await p.waitForTimeout(1200);console.log('1.2 s later',await st());
for(const v of[.9,.2,-.5,-.95]){await p.evaluate(v=>AM.visit.setNum(v),v);await p.waitForTimeout(700);console.log('set',v,await st())}
await p.screenshot({path:'shots/late1.png',clip:{x:600,y:60,width:680,height:640}});
await p.evaluate(()=>{AM.stage.two.fresh=true;AM.stage.dirty=true});await p.waitForTimeout(700);await p.screenshot({path:'shots/late2.png',clip:{x:600,y:60,width:680,height:640}});
const n0=(await st()).frame;await p.waitForTimeout(1500);console.log('frames while nothing moves',(await st()).frame-n0);
await p.evaluate(()=>AM.visit.go('facts'));await p.waitForTimeout(6000);const n1=(await st()).frame;await p.waitForTimeout(1500);console.log('facts: frames while nothing moves',(await st()).frame-n1,await st());
await b.close();
