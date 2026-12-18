// the two stand-alone sites for Netlify, made from web/: net1/ starts with the training, net2/ with the machine. node mk2.mjs && node mknet.mjs
// The same files as the Artifacts; only the head of index.html differs (preview for shared links instead of the search text of the Artifact), and there are og.jpg and _headers. Pictures: og1.jpg, og2.jpg.
import fs from 'fs';import path from 'path';
const R='/home/user/tw/',OMIT=new Set(['index.html','index2.html','dev.html','dia_dev.html','dev_s0.json','js/dev.js']),SKIP=['fonts/'];
const SITES=[
 {dir:'net1',from:'index.html',og:'og1.jpg',url:'https://train-the-answering-machine.netlify.app/',title:'Train the Answering Machine',desc:'Choose some facts, teach them to a tiny language model made of brass, cut what it has learned into metal plates, put the machine together and ask it questions.',alt:'A bench with hundreds of brass screws on three slopes, a chart of the loss on one side and a board of facts on the other, in front of a blue curtain'},
 {dir:'net2',from:'index2.html',og:'og2.jpg',url:'https://ask-and-train-the-answering-machine.netlify.app/',title:'Ask and Train the Answering Machine',desc:'Ask a language model made of brass a question, then take it apart to see where its answers come from, and train it again yourself.',alt:'A bench with hundreds of brass screws in a gallery, and behind it a wall of rods, cords and pulleys that is a language model'}];
const list=(d,p='')=>fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?list(path.join(d,e.name),p+e.name+'/'):[p+e.name]);
const q=s=>s.replace(/&/g,'&amp;').replace(/"/g,'&quot;');
for(const s of SITES){const D=R+s.dir;fs.rmSync(D,{recursive:true,force:true});let n=0;
  for(const f of list(R+'web')){if(OMIT.has(f)||SKIP.some(x=>f.startsWith(x)))continue;fs.mkdirSync(path.dirname(`${D}/${f}`),{recursive:true});fs.copyFileSync(`${R}web/${f}`,`${D}/${f}`);n++}
  let h=fs.readFileSync(`${R}web/${s.from}`,'utf8');const cut=h.match(/<meta name="claude:search" content="[^"]*">\n/g);if(!cut||cut.length!==1)throw Error('claude:search');h=h.replace(cut[0],'');
  const t=h.match(/<title>([^<]*)<\/title>/)[1],d=h.match(/<meta name="description" content="([^"]*)">\n/);if(t!==s.title||d[1]!==s.desc)throw Error('title or description differ from the page: '+t+' | '+d[1]);
  h=h.replace(d[0],()=>d[0]+[['og:type','website'],['og:title',s.title],['og:description',s.desc],['og:url',s.url],['og:image',s.url+'og.jpg'],['og:image:width','1200'],['og:image:height','630'],['og:image:alt',s.alt]].map(([k,v])=>`<meta property="${k}" content="${q(v)}">\n`).join('')+`<meta name="twitter:card" content="summary_large_image">\n<link rel="canonical" href="${s.url}">\n`);
  fs.writeFileSync(D+'/index.html',h);fs.writeFileSync(D+'/_headers','/vendor/*\n  Cache-Control: public, max-age=31536000, immutable\n');
  if(fs.existsSync(R+s.og))fs.copyFileSync(R+s.og,D+'/og.jpg');else console.log('NO PICTURE',s.og);
  console.log(s.dir,n+1,'files of the page,',list(D).length,'in all');}
