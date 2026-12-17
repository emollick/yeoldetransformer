// the links on the "How it works" pages, at phone and desktop sizes: node --import ./disk.mjs lnk_check.mjs
// each version names the other one at the end of its first page, and "How it answers" and "What is real here" link to the machine on its own
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const HOME='the-answering-machine.netlify.app',WANT={'':{what:'ask-and-train-'+HOME,answer:HOME,made:HOME},'2':{what:'train-'+HOME,answer:HOME,made:HOME}};
let bad=0;
for(const two of ['','2'])for(const [W,H,t] of [[320,568,1],[360,740,1],[390,844,1],[844,390,1],[1440,810,0]]){
  const ctx=await b.newContext({viewport:{width:W,height:H},colorScheme:'light',reducedMotion:'reduce',hasTouch:!!t,isMobile:!!t});
  const p=await ctx.newPage();p.setDefaultTimeout(120000);const errs=[];
  p.on('pageerror',e=>errs.push('PAGEERR '+e.message));
  p.on('console',m=>{if(m.type()==='error')errs.push('CONSOLE '+m.text().slice(0,160))});
  await p.goto('http://127.0.0.1:8202/index'+two+'.html?q=0');
  try{await p.waitForFunction('window.READY',null,{timeout:120000})}catch(e){console.log('index'+two,W+'x'+H,'NOT READY',errs.slice(0,3));bad++;await ctx.close();continue}
  await p.click('#info');
  for(const id of await p.evaluate(()=>[...document.querySelectorAll('#about [data-n]')].map(x=>x.dataset.n))){
    await p.click(`#about [data-n="${id}"]`);await p.waitForTimeout(150);
    const r=await p.evaluate(()=>{const nb=document.querySelector('#about .nb'),a=[...nb.querySelectorAll('a')];
      const wide=[...nb.querySelectorAll('p,li,dd,h3,a')].filter(e=>e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline').map(e=>e.textContent.slice(0,40));
      return {over:nb.scrollWidth-nb.clientWidth,to:a.map(x=>new URL(x.href).hostname),tab:a.every(x=>x.target==='_blank'&&x.rel==='noopener'),wide,off:a.filter(x=>{const r=x.getBoundingClientRect();return r.right>innerWidth+1||r.left<-1}).map(x=>x.textContent.slice(0,40))}});
    const want=WANT[two][id]?[WANT[two][id]]:[],ok=r.over<=1&&!r.wide.length&&!r.off.length&&r.tab&&r.to.join()===want.join();
    if(!ok){bad++;console.log('BAD index'+two+'.html',W+'x'+H,id,JSON.stringify(r),'wanted',want.join())}}
  if(errs.length){bad++;console.log('BAD index'+two,W+'x'+H,errs.slice(0,3))}else console.log('done index'+two+'.html',W+'x'+H);
  if(W===390||W===1440){await p.click('#about [data-n="what"]');await p.waitForTimeout(150);await p.evaluate(()=>{const e=document.querySelector('#about .nb');e.scrollTop=1e5});await p.waitForTimeout(150);await p.screenshot({path:`shots/lnk${two||1}_${W}.png`})}
  await ctx.close()}
console.log(bad?bad+' BAD':'all pages and sizes good');
await b.close();process.exit(bad?1:0);
