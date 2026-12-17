// walks through the page with real pointer events. node act.mjs W H prefix address   PX=1: through the proxy, for the published address
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const W=+(process.argv[2]||1280),H=+(process.argv[3]||720),pre=process.argv[4]||'x',url=process.argv[5]||'http://127.0.0.1:8202/index.html?q=0';
const b=await chromium.launch({...(process.env.PX?{proxy:{server:process.env.HTTPS_PROXY}}:{}),args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:W,height:H},colorScheme:'light',reducedMotion:process.env.RM?'reduce':'no-preference'});const p=await ctx.newPage();p.setDefaultTimeout(120000);
let errs=0;p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t)){console.log('>',m.type(),t.slice(0,400));if(m.type()==='error')errs++}});p.on('pageerror',e=>{errs++;console.log('ERR',e.message,e.stack?.split('\n').slice(0,5).join(' | '))});
const ev=(f,a)=>p.evaluate(f,a),shot=n=>p.screenshot({path:`/home/user/tw/shots/${pre}_${n}.png`});
const btn=async t=>{await p.locator('#gb button',{hasText:t}).first().click();await p.waitForTimeout(60)};
const st=()=>ev(()=>({id:AM.visit.id,ph:AM.visit.ph,n:AM.visit.nudges,known:AM.visit.T.known,title:document.querySelector('#gt').textContent,btn:[...document.querySelectorAll('#gb button')].map(b=>b.textContent+(b.disabled?' (off)':'')).join(' / ')}));
const say=async n=>console.log(n,JSON.stringify(await st()));
const ok=(c,n)=>console.log(c?'  ok  ':'  BAD ',n);
async function load(){await p.goto(url);await p.waitForFunction('window.READY',null,{timeout:300000})}
export {b,ctx,p,ev,shot,btn,st,say,ok,load,W,H};export const errors=()=>errs;
