// notes.mjs: the "How it works" pages. PORT=8131 OUTP=new_ node notes.mjs
import {browser,open,OUT} from './lib.mjs';
const b=await browser();const ids=['what','look','step','train','try','great','real','made','use'];
const check=async(p,tag)=>{const r=await p.evaluate(()=>{const a=document.querySelector('#about'),nb=a.querySelector('.nb'),nw=a.querySelector('.nw').getBoundingClientRect();
  return {open:!a.hidden,cur:[...a.querySelectorAll('[aria-current=true]')].map(x=>x.dataset.n).join(),over:nb.scrollWidth-nb.clientWidth,box:[nw.left|0,nw.top|0,nw.right|0,nw.bottom|0],vw:innerWidth,vh:innerHeight,foc:document.activeElement.id||document.activeElement.className||document.activeElement.tagName}});
  console.log(tag,JSON.stringify(r));if(r.over>1)console.log('  !! sideways overflow',r.over);if(r.box[2]>r.vw||r.box[3]>r.vh||r.box[0]<0||r.box[1]<0)console.log('  !! panel off screen')};
for(const o of [{w:1440,h:900,s:'light'},{w:1440,h:900,s:'dark',few:1},{w:390,h:844,s:'dark',m:1},{w:844,h:390,s:'light',m:1,few:1},{w:1024,h:768,s:'light',few:1}]){
  const H=await open(b,{w:o.w,h:o.h,scheme:o.s,touch:!!o.m,mobile:!!o.m,q:0}),{p}=H,id=`${o.w}x${o.h}_${o.s}`;
  await H.shot(id+'_home',600);
  await p.click('#info');await p.waitForTimeout(250);await check(p,id+' open');
  for(const n of o.few?['what','train','great']:ids){await p.click(`#about [data-n=${n}]`);if(n==='train'){await p.waitForFunction(()=>document.querySelector('#twa')&&document.querySelector('#twa').textContent.length>5,null,{timeout:20000})}
    await p.waitForTimeout(250);await check(p,id+' '+n);await H.shot(id+'_n_'+n,300);
    if(n==='train'&&!o.few){const a=await p.evaluate(()=>document.querySelector('#twa').textContent);await p.click('#twp');await p.waitForTimeout(1500);const b2=await p.evaluate(()=>[document.querySelector('#twa').textContent,document.querySelector('#twm').textContent,document.querySelector('#tws').value]);console.log('  play: before',a,'| after',JSON.stringify(b2));await H.shot(id+'_n_train_play',100);
      await p.click('#twp');await p.selectOption('#twq',{label:'IS THE MOON MINE ?'});await p.fill('#tws','40');await p.dispatchEvent('#tws','input');await p.waitForTimeout(200);console.log('  moon at 40:',await p.evaluate(()=>document.querySelector('#twa').textContent+' | '+document.querySelector('#twm').textContent));
      await p.fill('#tws','579');await p.dispatchEvent('#tws','input');await p.waitForTimeout(200);console.log('  moon at end:',await p.evaluate(()=>document.querySelector('#twa').textContent))}}
  // show me: closes the pages and goes to the view
  await p.click('#about [data-n=look]');await p.waitForTimeout(200);await p.click('#about .see[data-v=match]');await p.waitForTimeout(400);console.log(id,'show me match ->',JSON.stringify(await p.evaluate(()=>({open:!document.querySelector('#about').hidden,cur:AM.cur}))));
  // keyboard: Enter opens, Space does not run the machine while open, Escape closes and gives focus back
  await p.locator('#info').focus();await p.keyboard.press('Enter');await p.waitForTimeout(200);const r0=await p.evaluate(()=>AM.sim.running);await p.keyboard.press('Tab');await p.keyboard.press('Space');await p.waitForTimeout(200);
  console.log(id,'keyboard: open',await p.evaluate(()=>!document.querySelector('#about').hidden),'running before/after Space',r0,await p.evaluate(()=>AM.sim.running));
  await p.keyboard.press('Escape');await p.waitForTimeout(200);console.log(id,'Escape ->',JSON.stringify(await p.evaluate(()=>({open:!document.querySelector('#about').hidden,foc:document.activeElement.id}))));
  // backdrop click closes
  await p.click('#info');await p.waitForTimeout(200);await p.mouse.click(4,o.h-4);await p.waitForTimeout(200);console.log(id,'backdrop click -> open',await p.evaluate(()=>!document.querySelector('#about').hidden));
  console.log(id,'errors',H.errs.length,H.errs.slice(0,3),H.el());await H.close()}
await b.close();
