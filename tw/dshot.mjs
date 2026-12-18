// pictures of diagrams: node dshot.mjs 'id[:js],id,...' [W H theme ripe dsf]   js runs after opening (D = DIA.cur)
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');import {execSync} from 'child_process';
execSync('node /home/user/tw/mkdev.mjs');
const [list,W='1440',H='810',theme='light',ripe='1',dsf='1',tag='']=process.argv.slice(2);
const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:+W,height:+H},colorScheme:theme,deviceScaleFactor:+dsf,reducedMotion:'reduce',hasTouch:+W<700,isMobile:+W<700});const p=await ctx.newPage();
p.on('console',m=>console.log('>',m.text().slice(0,700)));p.on('pageerror',e=>console.log('ERR',e.message,e.stack?.split('\n').slice(0,5).join(' | ')));
await p.goto('http://127.0.0.1:8202/dia_dev.html?ripe='+ripe);await p.waitForFunction('window.READY',null,{timeout:60000});await p.evaluate(()=>document.fonts.ready);
let n=0;for(const it of list.split(/,(?=[a-z]+[:,]|[a-z]+$)/)){const k=it.indexOf(':'),id=k<0?it:it.slice(0,k),js=k<0?'':it.slice(k+1);
  if(id==='all')await p.evaluate(()=>DIA.index());else await p.evaluate(id=>DIA.open(id),id);await p.waitForTimeout(id==='all'?6000:/nudge|spread|first/.test(id)?1600:250);if(js){const r=await p.evaluate(`(()=>{const D=DIA.cur;${js};D&&D.redraw();})()`);if(r!==undefined)console.log(r);await p.waitForTimeout(150)}
  const o=await p.evaluate(()=>{const w=document.querySelector('#dia .dw'),s=document.querySelector('#dia .dv svg');return {over:w.scrollHeight-w.clientHeight,side:w.scrollWidth-w.clientWidth,svg:s.getAttribute('viewBox')}});
  const f=`/home/user/tw/shots/d/${tag}${id}${n++?n:''}.png`;await p.screenshot({path:f});console.log(f.split('/').pop(),JSON.stringify(o))}
await b.close();
