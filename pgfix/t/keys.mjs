import {browser,open} from './lib.mjs';
const b=await browser();const H=await open(b,{w:1280,h:720,reduce:true,q:0}),{p}=H;
const st=()=>H.js(`({run:AM.sim.running,cyc:AM.sim.cyc,t:+AM.sim.t.toFixed(2),rew:!!AM.sim.rew,done:AM.sim.done,foc:document.activeElement.id||document.activeElement.tagName,about:!document.querySelector('#about').hidden,changed:AM.sim.changed(),fol:AM.follow})`);
const say=async n=>console.log(n,JSON.stringify(await st()));
await p.click('#go');await p.waitForTimeout(500);await say('after Set it going');
await H.js('AM.skip(4)');await p.keyboard.press('Space');await p.waitForTimeout(200);await say('Space: should pause');
await p.keyboard.press('Space');await p.waitForTimeout(200);await say('Space: should run');
await p.click('#views [data-v=tea]');await p.waitForTimeout(200);await p.keyboard.press('Space');await p.waitForTimeout(200);await say('view Tea then Space: should pause');
await p.click('#knock');await p.waitForTimeout(1200);await say('knock');await p.keyboard.press('Space');await p.waitForTimeout(300);await say('Space after knock: should run, changed same');
await p.click('#info');await p.waitForTimeout(200);await say('about open');await p.click('#aboutx');await p.waitForTimeout(200);await say('about closed');
await p.keyboard.press('Space');await p.waitForTimeout(200);await say('Space after About: should pause');
await p.keyboard.press('F');await p.waitForTimeout(200);await say('capital F');await p.keyboard.press('.');await p.waitForTimeout(1500);await say('. step');
await p.locator('#speed').click();await p.keyboard.press('Space');await p.waitForTimeout(200);await say('after slider Space: should run');
await p.keyboard.press('Space');await p.waitForTimeout(200);
// keyboard visitor
await p.locator('#tight').focus();await say('focus tighten');await p.keyboard.press('Space');await p.waitForTimeout(2500);await say('Space on Tighten (keyboard): changed 0');
await p.locator('#info').focus();await p.keyboard.press('Enter');await p.waitForTimeout(200);await say('Enter on ?');await p.keyboard.press('Escape');await p.waitForTimeout(200);await say('Escape: focus back on info');
await p.locator('#go').focus();await p.keyboard.press('Enter');await p.waitForTimeout(3000);await say('Enter on Ask this now');
console.log('errors',H.errs.length);await b.close();
