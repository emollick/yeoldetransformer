// endlink.mjs: the line "You can train the machine yourself." under the finished answer. It must come with the answer, go with the next question,
// be readable at every window size without scrolling, and open the training page in a tab of its own. PORT=8131 node endlink.mjs [WxH,WxH]
import {browser,open} from './lib.mjs';
const TO='https://train-the-answering-machine.netlify.app/',only=process.argv[2]?.split(',');
const SZ=[[1440,900,0,'light'],[1280,720,0,'dark'],[1180,820,0,'light'],[768,1024,1,'light'],[390,844,1,'dark'],[375,553,1,'light'],[844,390,1,'light'],[740,360,1,'dark']].filter(s=>!only||only.includes(s[0]+'x'+s[1]));
const b=await browser();let bad=0;const ok=(t,v,x='')=>{if(!v)bad++;console.log(v?'  ok ':'  BAD',t,x)};
for(const [w,h,touch,scheme] of SZ){const H=await open(b,{w,h,scheme,q:0,touch:!!touch,mobile:!!touch,reduce:false}),{p,ctx}=H;
  await ctx.route(TO+'**',r=>r.fulfill({status:200,contentType:'text/html',body:'<title>training</title>'})); // the test does not visit the real page
  const st=()=>p.evaluate(()=>{const a=document.querySelector('#also'),l=document.querySelector('#label');return {on:!!a.offsetParent,title:l.querySelector('h2').textContent}});
  const finish=async()=>{await p.evaluate(()=>{AM.until(()=>AM.sim.done&&!AM.sim.rew,1200,1/30,true);AM.skip(4)});await p.waitForTimeout(300)};
  let s=await st();ok('before the first question: no line',!s.on);
  await p.evaluate(()=>document.querySelector('#go').click());await p.waitForTimeout(200);let n=0,on=0;for(let i=0;i<12;i++){await p.evaluate(()=>AM.skip(3));if(await p.evaluate(()=>AM.sim.done))break;n++;if((await st()).on)on++}ok('while the machine works: no line',n>5&&!on,`${n} looks`);
  await finish();s=await st();ok('with the finished answer: the line',s.on,s.title);
  const r=await p.evaluate(()=>{const l=document.querySelector('#label'),a=document.querySelector('#also a'),q=a.getBoundingClientRect(),L=l.getBoundingClientRect(),t=L.top+l.clientTop,e=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);return {inside:q.top>=t-.5&&q.bottom<=t+l.clientHeight+.5,lines:a.getClientRects().length,free:e===a,wide:document.documentElement.scrollWidth-innerWidth}});
  ok('all of it in sight, on one line, nothing over it',r.inside&&r.lines===1&&r.free&&r.wide<=0,JSON.stringify(r));
  const [t]=await Promise.all([ctx.waitForEvent('page',{timeout:20000}),touch?p.locator('#also a').tap():p.locator('#also a').click()]);await t.waitForLoadState();ok('it opens the training page in a tab of its own',t.url()===TO&&await t.evaluate(()=>window.opener===null),t.url());await t.close();
  await p.evaluate(()=>document.querySelector('#go').click());await p.waitForTimeout(150);await p.evaluate(()=>AM.skip(.3));s=await st();ok('winding back: no line',!s.on,s.title);
  await p.evaluate(()=>AM.until(()=>!AM.sim.rew,60,1/30,true));await p.evaluate(()=>AM.skip(1));await p.waitForTimeout(150);s=await st();ok('next question: no line',!s.on,s.title);
  ok('no errors',!H.errs.length,H.errs.slice(0,2).join(' | '));await H.close()}
console.log('bad',bad);await b.close();process.exit(bad?1:0);
