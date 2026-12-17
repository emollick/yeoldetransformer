// each station alone: node shot_st.mjs
import {createRequire} from 'module';const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:1280,height:720},reducedMotion:'reduce'});const p=await ctx.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://127.0.0.1:8201/?q=1');await p.waitForFunction('window.READY',null,{timeout:300000});
await p.evaluate(()=>{document.querySelector('#hud').style.display='none';const W=AM.W;window.all=[];for(const g of W.groups)for(const m of [...g.lod,g.sh])if(m)all.push([g.st,m,m.parent]);for(const s of W.statics)for(const m of [s.mesh,s.sh])if(m)all.push([s.st,m,m.parent]);for(const s of W.dyn)for(const m of [s.mesh,s.sh])if(m)all.push([s.st,m,m.parent]);
 window.only=L=>{for(const [st,m,par] of all){if(L.includes(st)||st==='G'){if(!m.parent)par.add(m)}else if(m.parent)m.parent.remove(m)}AM.stage.dirty=true}});
const V=process.argv[2]?JSON.parse(process.argv[2]):[['stA','A'],['stB','B'],['stC','C'],['stD','D'],['stE','E'],['stF','F']];
for(const [n,L,g] of V){await p.evaluate(([L,g])=>{only(L);AM.rig.lim.d[1]=40;AM.rig.s={...AM.rig.s,x:.15,y:0,z:2.6,d:15.5,a:-.35,e:.12,...(g||{})};AM.rig.fly=null;AM.rig.goal=null},[L,g]);await p.waitForTimeout(1200);await p.screenshot({path:`shots/${n}.png`});console.log(n)}
await b.close();
