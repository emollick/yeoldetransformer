// a stand-alone site: does every file arrive, does the page start without errors, what does a shared link show? node netq.mjs <address> [picture.png]   PX=1: through the proxy
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [url,pic]=process.argv.slice(2);let err=0,n=0,bytes=0;
const b=await chromium.launch({...(process.env.PX?{proxy:{server:process.env.HTTPS_PROXY}}:{}),args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await (await b.newContext({viewport:{width:1440,height:810}})).newPage();p.setDefaultTimeout(400000);
p.on('console',m=>{if(m.type()==='error'){err++;console.log('>',m.text().slice(0,300))}});p.on('pageerror',e=>{err++;console.log('ERR',e.message)});p.on('requestfailed',r=>{err++;console.log('failed',r.url(),r.failure()?.errorText)});
p.on('response',async r=>{n++;if(r.status()>=400){err++;console.log(r.status(),r.url())}if(new URL(r.url()).origin!==new URL(url).origin&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))console.log('another host:',r.url())});
const t=Date.now();await p.goto(url);await p.waitForFunction('window.READY&&AM.visit.machine.ready&&(!AM.visit.hall||AM.visit.hall.ready)',null,{timeout:400000}).catch(e=>console.log(String(e).slice(0,200)));
console.log(await p.title(),'| ready after',((Date.now()-t)/1000).toFixed(1)+'s |',n,'answers | errors',err);
console.log(await p.evaluate(()=>[...document.querySelectorAll('meta[property],meta[name^=twitter],link[rel=canonical]')].map(e=>(e.getAttribute('property')||e.getAttribute('name')||e.rel)+': '+(e.content||e.href)).join('\n')));
if(pic){await p.waitForTimeout(1500);await p.screenshot({path:pic})}await b.close();process.exit(err?1:0);
