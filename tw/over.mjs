// does every text fit its plate? Goes through the scenes of page 1 (or, with Q2=1, of page 2) at many window sizes and prints where text has to be scrolled, where the page is too wide and which labels leave the window.
// node over.mjs [sizes, e.g. 390x844t,1280x720] [scenes]   (t after a size: touch)   UPTO=trained in front: only from the facts to the end of the training
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const [sz='390x844t,360x740t,320x568t,414x896t,430x932t,844x390t,740x360t,667x375t,568x320t,768x1024t,820x1180t,1024x768,960x540,1280x720,1440x810,1920x1080,2560x1080',only='']=process.argv.slice(2),O=only?only.split(','):null;
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});let bad=0,seen=0;
for(const s of sz.split(',')){const touch=s.endsWith('t'),[W,H]=s.replace('t','').split('x').map(Number);
  const ctx=await b.newContext({viewport:{width:W,height:H},colorScheme:'light',reducedMotion:'reduce',hasTouch:touch,isMobile:touch});const p=await ctx.newPage();p.setDefaultTimeout(600000);
  p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log('>',t.slice(0,300))});p.on('pageerror',e=>{bad++;console.log('ERR',e.message,e.stack?.split('\n').slice(0,4).join(' | '))});
  await p.goto('http://127.0.0.1:8202/'+(process.env.Q2?'index2.html':'index.html')+'?q=0');await p.waitForFunction('window.READY&&AM.visit.machine.ready',null,{timeout:300000});
  await p.evaluate(()=>{AM.visit.seed0=4242;AM.visit.fresh()});
  const look=async(n)=>{if(O&&!O.some(o=>n.startsWith(o)))return;await p.waitForTimeout(60);await p.evaluate(()=>AM.skip(.2));await p.waitForTimeout(40);
    const r=await p.evaluate(()=>{const g=document.querySelector('#gs'),vis=e=>{const r=e.getBoundingClientRect(),c=getComputedStyle(e);return r.width>0&&c.visibility!=='hidden'&&+c.opacity>.05&&!e.closest('[hidden]')},out=[];
      for(const e of document.querySelectorAll('.lab,#labs2 *,#pcap *,#tag,#tag2')){if(!vis(e))continue;const r=e.getBoundingClientRect();if(r.left<-1||r.right>innerWidth+1||r.top<-1||r.bottom>innerHeight+1)out.push(e.textContent.slice(0,30)+'@'+[r.left,r.top,r.right,r.bottom].map(Math.round))}
      const cut=[...document.querySelectorAll('#gb button,#gt,#gr *')].filter(e=>vis(e)&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline').map(e=>e.textContent.slice(0,30));
      return {id:AM.visit.id,ph:AM.visit.ph,over:g.scrollHeight-g.clientHeight,side:document.documentElement.scrollWidth-innerWidth,out,cut}});seen++;
    if(r.over>1||r.side>0||r.out.length||r.cut.length){bad++;console.log(s.padEnd(10),n.padEnd(12),JSON.stringify(r))}};
  const go=(id,t=1.2)=>p.evaluate(([id,t])=>{AM.visit.go(id);AM.skip(t)},[id,t]),act=(i=0,t=1.2)=>p.evaluate(([i,t])=>{AM.visit.acts[i].fn();AM.skip(t)},[i,t]),until=(f,m=90)=>p.evaluate(([f,m])=>AM.until(new Function('return '+f),m,1/20,true),[f,m]),key=k=>p.evaluate(k=>{const v=AM.visit;if(v.sc.rng)v.sc.rng.set.call(v,k)},k);
  const press=(...L)=>p.evaluate(L=>{const B=[...document.querySelectorAll('#gb button,#lb button')].filter(b=>b.offsetParent);for(const t of L){const b=B.find(b=>b.textContent.startsWith(t));if(b){b.click();return}}throw Error('no button '+L+' in '+B.map(b=>b.textContent))},L),skip=t=>p.evaluate(t=>AM.skip(t,1/20),t);
  if(process.env.Q2){ // the way back from the finished machine to the bench
    await p.waitForFunction('AM.visit.hall.ready',null,{timeout:400000});await press('See how');await p.waitForFunction('AM.mode==="works"');await p.waitForTimeout(700);await skip(2);await look('parts');
    await press('Take');await until('AM.visit.ph===1');await skip(1);await look('out');await press('Go to the training');await until('AM.visit.ph===1');await skip(1);await look('then');
    await press('Follow one');await until('AM.visit.ph===2');await skip(1);await look('trace');await press('What the blue','The blue');await skip(3);await look('caps0');for(const k of[1,2,3]){await press('Show another screw','Another screw');await skip(2.5);await look('caps'+k)}
    await press('Undo the training');await skip(2);await look('blank0');await press('Turn the screws');await skip(1);await look('blank1');await until('AM.visit.ph===2');await skip(1);await look('blank2');
    await press('Turn one');await skip(2.5);await look('tab1');await key(.9);await look('tab1b');await press('Choose');await skip(2);await look('facts');await go('cards',3);await press('Skip the lesson');await until('AM.visit.ph===1');await skip(1);await look('meter');await press('And the');await skip(2);await look('meter2');
  }else{
    if(!process.env.UPTO){await go('intro');await look('intro');await go('tabs');await look('tabs');
    for(const t of[35,0]){await p.evaluate(t=>{AM.visit.fk=t;AM.visit.cw=null},t);await go('tab1',2.5);await look('tab1:'+t);await key(.9);await look('tab1b:'+t);await key(.1);await look('tab1c:'+t)}
    await go('caps',3);await look('caps0');for(let i=1;i<4;i++){const k=await p.evaluate(()=>AM.visit.acts.findIndex(a=>/another/i.test(a.t)));if(k<0)throw Error('no other screw');await act(k,3);await look('caps'+i)}
    await go('tab1',2.5);await look('tab1d')}
    await go('facts');await look('facts');await go('cards',3);await look('cards');await go('own',3);await look('own');await act(0,2);await look('own2');await go('guess',9);await look('guess');await go('loss',7);await look('loss');await go('one',4);await look('one');await key(.8);await look('one2');
    await go('corr',4);await look('corr');await go('turn',6);await look('turn');await go('meter',4);await look('meter');await act(0,3);await look('meter2');
    await go('run',2);await look('run0');await until('AM.visit.halt');await look('run1');await act(0,4);await look('run2');await until('AM.visit.halt');await look('run3');await act(0,4);await look('run4');
    await p.evaluate(()=>{AM.visit.speed=4});await until("AM.visit.halt||AM.visit.id==='trained'");if(await p.evaluate(()=>AM.visit.id!=='trained')){await look('run5');await act(0,1);await until("AM.visit.id==='trained'")}await p.evaluate(()=>{AM.visit.speed=1;AM.skip(3)});await look('trained');await key(.3);await look('trained2');await p.evaluate(()=>AM.visit.lookAt(AM.visit.endK));
    if(process.env.UPTO==='trained'){await ctx.close();console.log(s,'done',seen,'looks');continue}
    await go('cut1',2);await look('cut1a');await act(0,2);await look('cut1b');await until('AM.visit.ph===2');await look('cut1c');await act(1,1);await look('cut1d');await go('cut2',2);await look('cut2a');await act(0,4);await look('cut2b');await until('AM.visit.ph===1');await look('cut2c');
    await press('Open');await skip(12);await look('curtain');await press('Put');await skip(2.5);await look('rack');await press('Lower');await until('AM.visit.id==="rackt"');await skip(1.5);await look('rackt0');await until('AM.visit.ph===1');await skip(1);await look('rackt1');
    await press('Continue');await skip(2);await look('set1a');await press('Set the first');await until('AM.visit.ph===1');await skip(1);await look('set1b');await press('Set the rest');await until('AM.visit.id==="push1"');await skip(1.5);await look('push1');await press('Push');await until('AM.visit.id==="wall1t"');await skip(3.5);await look('wall1t0');await until('AM.visit.ph===1&&!AM.visit.busy');await look('wall1t1');
    await press('Continue');await skip(2.5);await look('set2');await press('Set');await until('AM.visit.id==="push2"');await skip(1.5);await look('push2');await press('Push');await until('AM.visit.id==="wall2t"');await skip(3.4);await look('wall2t0');await until('AM.visit.ph===1');await skip(1);await look('wall2t1');
    await press('Continue');await skip(2);await look('keys');await press('Push');await until('AM.visit.id==="ready"');await skip(3);await look('ready');
  }
  await ctx.close();console.log(s,'done',seen,'looks')}
console.log('bad',bad,'of',seen);await b.close();
