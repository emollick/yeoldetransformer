// node H_shot.mjs out.png "query" [WxH] [--dev]: one headless screenshot of the dev page
import {createRequire} from 'module';const require=createRequire('/opt/node-tools/');const {chromium}=require('/opt/node-tools/node_modules/playwright');
const [,,out,qs='',res='960x540']=process.argv;const [w,h]=res.split('x').map(Number);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:w,height:h}});p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log('>',t.slice(0,1500))});p.on('pageerror',e=>console.log('PAGE ERROR',e.name,e.message,String(e.stack).slice(0,1500)));p.on('requestfailed',r=>console.log('failed',r.url(),r.failure()?.errorText));
import('fs').then(()=>0);const fs=require('fs');const LOCAL=process.env.THREE_DIR||'/tmp/claude-0/-home-user/575a41f9-c0f5-54f6-a051-db6949cb814a/scratchpad/h/npm/node_modules/three';
if(fs.existsSync(LOCAL))await p.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**',r=>r.fulfill({path:LOCAL+'/'+r.request().url().split('three@0.170.0/')[1],contentType:'text/javascript',headers:{'access-control-allow-origin':'*'}}));
await p.goto(`http://localhost:${process.env.PORT||8123}/?${qs}`);await p.waitForFunction('window.READY',null,{timeout:180000});await p.waitForTimeout(300);await p.screenshot({path:out});await b.close();
