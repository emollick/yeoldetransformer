import {browser,open,OUT} from './lib.mjs';
const b=await browser();
const only=process.argv[2]?process.argv[2].split(','):null;
const SZ=[[844,390,1],[390,844,1],[390,664,1],[375,553,1],[320,568,1],[568,320,1],[667,375,1],[375,500,1],[412,480,1],[820,1180,1],[1024,768,1],[1440,900,0]];
for(const [w,h,touch] of SZ){const id=w+'x'+h;if(only&&!only.includes(id))continue;
  const H=await open(b,{w,h,touch:!!touch,mobile:!!touch,q:0}),{p}=H;
  await H.shot(id+'_home',1200);
  await p.evaluate(()=>{document.querySelector('#free').click()});await p.waitForTimeout(300);
  await p.evaluate(()=>{for(const v of [0,1,9,17,2,3,4,5,6,7,8,10,11,12]){const k=document.querySelector(`#words [data-k="${v}"]`);k&&k.click()}});await H.shot(id+'_free',500);
  const fit=await p.evaluate(()=>{const o={};for(const s of ['#go','#free','#back','#clear','#label','#views','#desk','#tape','#top']){const e=document.querySelector(s),r=e.getBoundingClientRect();o[s]=[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)]}return o});
  console.log(id,'free',JSON.stringify(fit),'page',h,'below:',['#go','#free','#back','#clear'].filter(k=>fit[k][3]>h).join(' ')||'none');
  await p.evaluate(()=>document.querySelector('#free').click());await p.waitForTimeout(200);
  await p.evaluate(()=>{document.querySelector('#go').click()});await p.waitForTimeout(300);
  await p.evaluate(()=>{AM.until(()=>AM.sim.cyc===5&&AM.sim.t>14.7,400,1/30,true);AM.sim.running=false;AM.placeAll()});
  for(const v of ['tea','integ','wall2','drive','head']){await p.evaluate(v=>{AM.go(v);AM.skip(2)},v);await H.shot(id+'_'+v,400);
    const c=await p.evaluate(()=>{const l=document.querySelector('#label'),pp=l.querySelector('p');return {clip:l.scrollHeight>l.clientHeight+1?l.scrollHeight-l.clientHeight:0,h:l.getBoundingClientRect().height|0}});if(c.clip)console.log(id,v,'label clipped',c)}
  console.log(id,'errors',H.errs.length,H.el());await H.close();}
await b.close();
