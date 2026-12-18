// close-ups in the cutting part: node cut.mjs '<setup js>' '[[name,{x,y,z,d,a,e},js?],...]' W H q   (trained numbers are loaded, the works stand)
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [setup,list,W='1200',H='800',q='2']=process.argv.slice(2);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:+W,height:+H},colorScheme:'light',reducedMotion:'reduce'});const p=await ctx.newPage();p.setDefaultTimeout(600000);
p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log('>',t.slice(0,600))});p.on('pageerror',e=>console.log('ERR',e.message,e.stack?.split('\n').slice(0,5).join(' | ')));
await p.goto(`http://127.0.0.1:8202/index.html?q=${q}`);await p.waitForFunction('window.READY',null,{timeout:300000});
await p.evaluate(async()=>{const m=await fetch('dev_s0.json').then(r=>r.json()),n=await import('./js/net.js');const v=AM.visit;v.knows=v.ripe=true;v.T.data(v.facts);v.T.p.set(n.fromModel(m));v.T.begin();v.nudges=900;v.card=v.first();v.go('cut1')});
if(process.env.BARE!=='0')await p.evaluate(()=>document.querySelector('#app').classList.add('bare'));
if(setup)console.log(JSON.stringify(await p.evaluate(setup))?.slice(0,1500));
for(const [n,c,js] of JSON.parse(list)){if(js){const r=await p.evaluate(js);if(r!==undefined)console.log(n,JSON.stringify(r).slice(0,1500))}
  await p.evaluate(c=>{const v=AM.visit;v.need=true;v.bench.live=true;if(c){v.user=true;AM.rig.jump(c);AM.rig.goal=null}AM.skip(.05);if(c)AM.rig.jump(c);AM.skip(.04)},c);await p.waitForTimeout(150);await p.screenshot({path:`/home/user/tw/shots/n/${n}.png`});console.log(n)}
await b.close();
