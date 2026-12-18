// the pages of "How it works", one picture for each screenful: node --import ./disk.mjs notes.mjs [page ids] [2 = second page] [W H theme]
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [ids='',two='',W='1440',H='810',theme='light']=process.argv.slice(2);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const ctx=await b.newContext({viewport:{width:+W,height:+H},colorScheme:theme,reducedMotion:'reduce'});const p=await ctx.newPage();p.setDefaultTimeout(600000);p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://127.0.0.1:8202/index'+(two==='2'?'2':'')+'.html?q=0');await p.waitForFunction('window.READY',null,{timeout:300000});await p.click('#info');
const all=await p.evaluate(()=>[...document.querySelectorAll('#about [data-n]')].map(b=>b.dataset.n));console.log(all.join(' '));
for(const id of ids?ids.split(','):all){await p.click(`#about [data-n="${id}"]`);await p.waitForTimeout(150);const n=await p.evaluate(()=>{const e=document.querySelector('#about .nb');return Math.ceil(e.scrollHeight/(e.clientHeight-40))});for(let i=0;i<n;i++){await p.evaluate(i=>{const e=document.querySelector('#about .nb');e.scrollTop=i*(e.clientHeight-40)},i);await p.waitForTimeout(80);await p.screenshot({path:`shots/n${two}_${id}_${i}.png`})}console.log(id,n)}
await b.close();
