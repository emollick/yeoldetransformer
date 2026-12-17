// every card of the deck drawn by the page's own code: is the lettering inside its space, and does a sign stand alone on a line?   node cards2.mjs
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');import fs from 'fs';
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1000,height:640},colorScheme:'light'});p.setDefaultTimeout(600000);p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://127.0.0.1:8202/index.html?q=0');await p.waitForFunction('window.READY');
const r=await p.evaluate(()=>{const v=AM.visit;v.go('facts');v.go('cards');const S=v.signs,c=S.cards[0],g=c.g,E=v.T.E,N=E.length,o=[],im=[];let rows=[];const f=g.fillText.bind(g);g.fillText=(t,x,y)=>{if(g.textAlign==='left'&&g.fillStyle==='#17130d')rows.push([t,x,Math.round(y),g.measureText(t).width,parseFloat(g.font.match(/([\d.]+)px/)[1])]);f(t,x,y)};
  let lone=0,wide=0,small=999,lines={};const u0=.0;E.forEach((e,i)=>{rows=[];c.key='';S.setCard(0,e.ctx,e.t,i+1,N);const ys=[...new Set(rows.map(r=>r[2]))];lines[ys.length]=(lines[ys.length]||0)+1;small=Math.min(small,rows[0][4]);if(ys.slice(1).some(y=>rows.find(r=>r[2]===y)[0].length===1)){lone++;o.push([i+1,rows[0][4]])}for(const r of rows)if(r[1]+r[3]>(c.c.width*.755))wide++;if(i<9)im.push(c.c.toDataURL('image/jpeg',.8))});
  return {N,lone,wide,small,lines,o:o.slice(0,10),im}});
r.im.forEach((u,i)=>fs.writeFileSync(`/home/user/tw/shots/card_${i}.jpg`,Buffer.from(u.split(',')[1],'base64')));delete r.im;console.log(JSON.stringify(r));await b.close();
