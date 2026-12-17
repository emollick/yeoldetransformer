// the first note on the sheet for many starts: lowest, middle and highest first loss.  node first.mjs
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1280,height:720},colorScheme:'light'});p.setDefaultTimeout(600000);p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://127.0.0.1:8202/index.html?q=0');await p.waitForFunction('window.READY');
const r=await p.evaluate(()=>{const v=AM.visit;v.go('facts');v.go('cards');v.fast(()=>v.run.finish('main'));const L=[];
  for(let s=1;s<=400;s++){v.T.seed(s);v.T.random();v.T.begin();L.push([s,+v.T.ce.toFixed(3)])}
  L.sort((a,b)=>a[1]-b[1]);const near=q=>L.reduce((a,b)=>Math.abs(b[1]-q)<Math.abs(a[1]-q)?b:a),pick=[3.3,3.5,3.7,4.3,4.44,4.5,4.6,4.7,4.84].map(near);const im=[];
  pick.push([0,5.3],[0,7.9]);for(const [s,l] of pick.slice(-3)){v.signs.path=[[0,l]];v.signs.xmax=0;v.signs.notes=[{k:0,l,head:'before the training',say:'GREAT QUESTION ASLEEP QUESTION ASLEEP …',ok:0}];v.signs.setChart(30);im.push(v.signs.chart.c.toDataURL('image/jpeg',.8))}
  return {pick,im}});
const fs=await import('fs');r.im.forEach((u,i)=>fs.writeFileSync(`/home/user/tw/shots/f_${i}.jpg`,Buffer.from(u.split(',')[1],'base64')));delete r.im;console.log(JSON.stringify(r));await b.close();
