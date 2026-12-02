import {createRequire} from 'module';const require=createRequire('/opt/node-tools/');const {chromium}=require('/opt/node-tools/node_modules/playwright');
import http from 'http';import fs from 'fs';import path from 'path';
const W='/home/user/w/site',T={'.html':'text/html','.js':'text/javascript','.json':'application/json','.wasm':'application/wasm','.css':'text/css','.png':'image/png','.jpg':'image/jpeg','.svg':'image/svg+xml'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p==='/')p='/index.html';const f=path.join(W,p);if(!f.startsWith(W)||!fs.existsSync(f)){r.writeHead(404);return r.end('no')}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8141);
const base=process.argv[2]||'http://localhost:8141/';
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for(const o of [{w:1440,h:900},{w:390,h:844,m:1,s:'dark'}]){
 const ctx=await b.newContext({viewport:{width:o.w,height:o.h},colorScheme:o.s||'light',hasTouch:!!o.m,isMobile:!!o.m});const p=await ctx.newPage();const errs=[],reqs=[];
 p.on('console',m=>{if(m.type()==='error'&&!/GPU stall|GL Driver/.test(m.text()))errs.push(m.text())});p.on('pageerror',e=>errs.push(e.message));p.on('request',r=>{if(!r.url().startsWith(base)&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))reqs.push(r.url())});p.on('response',r=>{if(r.status()>=400)errs.push(r.status()+' '+r.url())});
 await p.goto(base);await p.waitForFunction('window.READY',null,{timeout:120000});await p.waitForTimeout(1200);
 await p.evaluate(()=>document.querySelector('#go').click());await p.evaluate(()=>{AM.until(()=>AM.sim.cyc===5&&AM.sim.t>14,400,1/30,true);AM.skip(.3)});await p.waitForTimeout(600);await p.screenshot({path:'/home/user/w/pgfix/out/'+(process.env.OUTP||'')+'site_'+o.w+'.png'});
 await p.evaluate(()=>{AM.until(()=>AM.sim.done,400,1/30,true);AM.skip(4)});
 console.log(o.w,'title',await p.title(),'| label',(await p.evaluate(()=>document.querySelector('#label').innerText)).replace(/\n+/g,' | ').slice(0,120),'| errors',errs.length,errs.slice(0,3),'| outside requests',reqs.length,reqs.slice(0,3));await ctx.close()}
await b.close();srv.close();
