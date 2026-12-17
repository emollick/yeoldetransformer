// the preview pictures for shared links: a picture from the film's scene above, the title below, like the one of the first machine's page. node og.mjs <picture> <title> <line below> <out.jpg>
// og1.jpg: node og.mjs train_001.jpg "TRAIN THE ANSWERING MACHINE" "teach a language model made of brass, then ask it questions" og1.jpg
// og2.jpg: node og.mjs both_001.jpg "ASK AND TRAIN THE ANSWERING MACHINE" "ask a language model made of brass, then go back and train it yourself" og2.jpg
// The two pictures come from the film's scene (film-src.tgz). In a copy of the folder film/ add these shots to shots.mjs, before "the next morning":
//   shot('both',4,{mood:1.85,num:'old',mc:[[0,REST]],cam:[[0,at(8.35,-13.9,4.15,1.75,-3.0,2.2,23.5)]],start(D){done(D);D.S.curt=1;D.cur.k=1}});
//   shot('train',4,{mood:2,cam:[[0,at(-4.5,-16.9,3.3,.15,-6.2,2.13,24.4)]],start(D){done(D)}});
// then: node exp.mjs; python fw.py 0 1 out --only both:1,train:1 --res 2400x1004 --spp 64   (4 minutes)
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');import fs from 'fs';import path from 'path';
const [pic,title,sub,out]=process.argv.slice(2);const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:1200,height:630}})).newPage();
const css=fs.readFileSync('/home/user/tw/web/fonts.css','utf8'),img='data:image/'+(pic.endsWith('png')?'png':'jpeg')+';base64,'+fs.readFileSync(pic).toString('base64');
await p.setContent(`<!doctype html><style>${css}*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;background:#12211c;overflow:hidden;text-align:center}img{display:block;width:1200px;height:502px;object-fit:cover}div{border-top:4px solid #b08d4c;height:128px;padding-top:11px}h1{font:700 62px/58px 'AM Old Standard';letter-spacing:.045em;color:#f1cf8f;white-space:nowrap}h1 span{display:inline-block}p{font:700 25px/30px 'AM Old Standard';letter-spacing:.035em;color:#d2cbb3;margin-top:8px;white-space:nowrap}</style><img src="${img}"><div><h1><span>${title}</span></h1><p>${sub}</p></div>`);
await p.evaluate(async()=>{await document.fonts.ready;const h=document.querySelector('h1'),s=h.firstChild;let f=62;while(s.getBoundingClientRect().width>1090&&f>30){f-=1;h.style.fontSize=f+'px'}h.style.lineHeight='58px'});
await p.waitForTimeout(200);console.log(await p.evaluate(()=>[getComputedStyle(document.querySelector('h1')).fontSize,document.querySelector('h1 span').getBoundingClientRect().width,[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+f.weight+f.style).join()]));
await p.screenshot({path:out,type:'jpeg',quality:90});console.log(path.resolve(out),fs.statSync(out).size);await b.close();
