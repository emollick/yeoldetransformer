import {createRequire} from 'module';const require=createRequire('/opt/node-tools/');const {chromium}=require('/opt/node-tools/node_modules/playwright');
import fs from 'fs';
const LOCAL=process.env.THREE_DIR||'';
export const OUT='/home/user/w/pgfix/out/';fs.mkdirSync(OUT,{recursive:true});
export async function browser(){return chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']})}
export async function open(b,{w=1280,h=720,scheme='light',qs='',q=1,reduce=true,touch=false,dpr=1,mobile=false}={}){
  const ctx=await b.newContext({viewport:{width:w,height:h},colorScheme:scheme,reducedMotion:reduce?'reduce':'no-preference',hasTouch:touch,isMobile:mobile,deviceScaleFactor:dpr});
  const p=await ctx.newPage();const errs=[];
  p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t)){console.log('> console',m.type(),t.slice(0,300));if(m.type()==='error')errs.push(t)}});
  p.on('pageerror',e=>{errs.push(e.message);console.log('PAGE ERROR',e.message,String(e.stack).slice(0,400))});
  if(LOCAL)await p.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**',r=>r.fulfill({path:LOCAL+'/'+r.request().url().split('three@0.170.0/')[1],contentType:'text/javascript',headers:{'access-control-allow-origin':'*'}}));
  const t0=Date.now();await p.goto(`http://localhost:${process.env.PORT||8130}/?${q==null?'':'q='+q}&${qs}`);await p.waitForFunction('window.READY',null,{timeout:300000});
  const H={b,ctx,p,errs,el(){return ((Date.now()-t0)/1000).toFixed(0)+'s'},js:c=>p.evaluate(c),
    async shot(name,wait=900){await p.waitForTimeout(wait);await p.screenshot({path:OUT+(process.env.OUTP||'')+name+'.png',timeout:180000})},async close(){await ctx.close()}};
  console.log('ready',w+'x'+h,H.el());return H}
