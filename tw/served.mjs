// every file of a site as it is served, compared with the folder it was made from: node served.mjs <folder> <address>
import fs from 'fs';import path from 'path';import {execFile} from 'child_process';import {createHash} from 'crypto';
const [D,U]=process.argv.slice(2),list=(d,p='')=>fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?list(path.join(d,e.name),p+e.name+'/'):[p+e.name]),sha=b=>createHash('sha256').update(b).digest('hex');
const get=u=>new Promise((y,n)=>execFile('curl',['-sS','--fail','--compressed','--retry','3',u],{encoding:'buffer',maxBuffer:1<<27},(e,o)=>e?n(e):y(o)));
const L=list(D).filter(f=>f!=='_headers');let bad=0,n=0;const work=async()=>{for(let f;(f=L.shift());){try{const b=await get(U+'/'+(f==='index.html'?'':f)+'?t='+Date.now());n++;if(sha(b)!==sha(fs.readFileSync(path.join(D,f)))){bad++;console.log('DIFFERENT',f,b.length)}}catch(e){bad++;console.log('MISSING',f,String(e).slice(0,120))}}};
await Promise.all([...Array(8)].map(work));console.log(U,n,'files served,',bad,'different or missing');
