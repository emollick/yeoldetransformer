// draw calls, triangles and time per step of the bench: node perf2.mjs <url> [new]   (two versions of the page can be compared)
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [url,neu]=process.argv.slice(2);const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:1440,height:810},colorScheme:'light',reducedMotion:'no-preference'});const p=await ctx.newPage();p.setDefaultTimeout(600000);p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(url);await p.waitForFunction('window.READY&&AM.visit.machine.ready',null,{timeout:300000});const ev=(f,a)=>p.evaluate(f,a);
const rep=async n=>{const r=await ev(()=>{const st=AM.stage,N=60,t=performance.now();for(let i=0;i<N;i++)AM.visit.advance(1/60);const adv=(performance.now()-t)/N,R=st.renderer||st.r;R.info.autoReset=false;const o={};for(const [k,f] of [['shadow',true],['plain',false]]){R.info.reset();st.dirty=true;st.forceShadow=f;if(f&&st.two)st.two.fresh=true;AM.visit.need=true;AM.skip(0.001);o[k]=[R.info.render.calls,Math.round(R.info.render.triangles/1000)+'k']}R.info.autoReset=true;return {adv:+adv.toFixed(2),...o}});console.log(n.padEnd(20),JSON.stringify(r))};
const V=async(a,n)=>{await ev(a);await rep(n)};
await V(()=>AM.skip(5),'opening');
if(neu){await V(()=>{AM.visit.go('tabs');AM.skip(3)},'tablets');await V(()=>{AM.visit.go('tab1');AM.skip(3)},'screws + tablet');await V(()=>{AM.until(()=>!AM.visit.busy,20);AM.skip(1)},'  standing still');await V(()=>{AM.visit.go('caps');AM.skip(3)},'screw + pulley 1');await V(()=>{AM.visit.nextKind();AM.skip(3)},'screw + pulley 2')}
await V(()=>{AM.visit.go('facts');AM.skip(3)},'facts');await V(()=>{const v=AM.visit;v.go('cards');AM.skip(.2);v.go('guess');AM.skip(.2);v.go('loss');AM.skip(.2);v.go('corr');AM.skip(5)},'corrections');
await V(()=>{AM.visit.go('turn');AM.skip(2.2)},'nudge');await V(()=>{AM.visit.knows=true;AM.visit.go('run');AM.skip(8);AM.visit.look('bench');AM.skip(2)},'training, bench');
await b.close();
