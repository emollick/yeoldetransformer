// loading time with a slow connection: node load.mjs mbps rtt
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [mb='20',rtt='60',url='http://127.0.0.1:8202/index.html?q=2']=process.argv.slice(2);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:1280,height:720}});const p=await ctx.newPage();p.setDefaultTimeout(300000);const c=await ctx.newCDPSession(p);await c.send('Network.enable');await c.send('Network.emulateNetworkConditions',{offline:false,latency:+rtt,downloadThroughput:+mb*125000,uploadThroughput:1e6});
const t0=Date.now(),log=[];c.on('Network.requestWillBeSent',e=>log.push([Date.now()-t0,e.request.url.replace(/^.*8202\//,''),e.requestId]));const end={};c.on('Network.loadingFinished',e=>end[e.requestId]=[Date.now()-t0,e.encodedDataLength]);
await p.goto(url,{waitUntil:'commit'});await p.waitForFunction('window.READY',null,{timeout:300000});console.log('ready',Date.now()-t0,'ms');const r=Date.now()-t0;let sum=0;
for(const [t,u,id] of log){const e=end[id];if(t<r){sum+=e?e[1]:0;console.log(String(t).padStart(6),String(e?e[0]:'-').padStart(6),String(e?Math.round(e[1]/1024):'').padStart(6)+' KB',u)}}
console.log('before start',Math.round(sum/1024),'KB');const t1=Date.now();await p.waitForFunction(()=>window.AM.visit.machine.ready,null,{timeout:300000,polling:500});console.log('machine ready',Date.now()-t0,'ms');await b.close();
