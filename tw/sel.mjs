// does dragging on the picture select the text of the page? node sel.mjs url
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const url=process.argv[2];const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await (await b.newContext({viewport:{width:960,height:540}})).newPage();p.setDefaultTimeout(120000);await p.goto(url);await p.waitForFunction('window.READY');await p.waitForTimeout(1500);
const sel=()=>p.evaluate(()=>getSelection().toString().replace(/\s+/g,' ').slice(0,80)),clr=()=>p.evaluate(()=>getSelection().removeAllRanges());
const drag=async(x0,y0,x1,y1,n)=>{await p.mouse.move(x0,y0);await p.mouse.down();for(let i=1;i<=12;i++)await p.mouse.move(x0+(x1-x0)*i/12,y0+(y1-y0)*i/12);await p.mouse.up();const s=await sel();console.log(n.padEnd(34),s?'SELECTED: '+s:'nothing selected');await clr()};
await drag(600,300,700,320,'short drag');await drag(600,300,150,420,'drag over the plate');await drag(600,300,500,10,'drag over the top');await drag(600,300,940,530,'drag to the corner');
await p.mouse.dblclick(600,300);let s=await sel();console.log('double click'.padEnd(34),s?'SELECTED: '+s:'nothing selected');await clr();
await p.mouse.move(600,300);await p.mouse.down({clickCount:2});await p.mouse.move(650,320,{steps:5});await p.mouse.up({clickCount:2});s=await sel();console.log('second press of a double click'.padEnd(34),s?'SELECTED: '+s:'nothing selected');await clr();
await p.mouse.click(600,300,{clickCount:3});s=await sel();console.log('triple click'.padEnd(34),s?'SELECTED: '+s:'nothing selected');
await b.close();
