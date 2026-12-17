// the caption at the machine on the second page, before the first question, at many sizes: is everything inside its frame? node cap.mjs [url]
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');const url=process.argv[2]||'http://127.0.0.1:8202/index2.html?q=0';
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for(const touch of [false,true]){const p=await (await b.newContext({viewport:{width:1440,height:810},reducedMotion:'reduce',hasTouch:touch})).newPage();p.setDefaultTimeout(600000);await p.goto(url);await p.waitForFunction('window.READY',null,{timeout:400000});
 for(const own of [0,1]){if(own)await p.evaluate(()=>{const v=AM.visit;v.sets.own={...v.sets.first,n:1234,k:56};v.use('own');document.querySelector('#sub').textContent=v.sub()});
 for(const [w,h] of touch?[[430,932],[412,915],[390,844],[375,812],[375,667],[360,740],[360,640],[320,568],[932,430],[844,390],[740,360],[667,375],[820,1180],[768,1024],[1024,768],[1180,820]]:[[1920,1080],[1600,900],[1536,730],[1440,810],[1366,768],[1366,650],[1280,720],[1280,600],[1200,700],[1100,700],[1024,768],[1024,640],[1000,600],[960,600],[900,700],[800,600],[720,900]]){await p.setViewportSize({width:w,height:h});await p.waitForTimeout(120);await p.evaluate(()=>AM.skip(.2));
  const r=await p.evaluate(()=>{const g=document.querySelector('#label'),r=g.getBoundingClientRect();return {over:g.scrollHeight-g.clientHeight,h:Math.round(r.height),out:Math.round(Math.max(0,r.bottom-innerHeight,r.right-innerWidth))}});if(r.over>2||r.out)console.log(touch?'touch':'mouse',own?'own':'first',w+'x'+h,JSON.stringify(r))}}
 await p.close()}
await b.close();console.log('done');
