// app.js: puts it together: loading, the loop, the desk, following the cause.
import * as THREE from 'three';
import {fetchStation} from './engine.js';
import {Stage} from './stage.js';
import {Sim,VOC,NOUNS,ADJS,ix,TMAX,NMAX,NCOPY} from './sim.js';
import {Rig} from './rig.js';
import {Sound} from './audio.js';
import {Hands} from './hands.js';
import {VIEWS,ORDER,viewNow,followAt,caption,moral} from './story.js';
import {NOTES,train} from './notes.js';
import {stations} from '../kin/index.js';

const $=s=>document.querySelector(s),root=document.documentElement,app=$('#app'),canvas=$('#gl');
const Qp=new URLSearchParams(location.search);
const reduce=matchMedia('(prefers-reduced-motion: reduce)'),coarse=matchMedia('(pointer: coarse)').matches,mqDark=matchMedia('(prefers-color-scheme: dark)');
const dark=()=>{const t=root.dataset.theme;return t==='dark'||(t!=='light'&&mqDark.matches)};
const store={get(k){try{return localStorage.getItem(k)}catch(_){return null}},set(k,v){try{localStorage.setItem(k,v)}catch(_){}}};
const MSG={A:'Setting the carousel on its axis',B:'Adjusting the attention unit',C:'Hanging the first wall',D:'Hanging the second wall',E:'Filling the magazines',F:'Winding the weight',G:'Opening the shutters'};
const sound=new Sound();
let stage,W,sim,rig,hands,S,prev=null,free={l:0,t:0,r:1,b:1},cur='whole',follow=!reduce.matches,since=0,night=null,started=false,rate=0,air=0,needPlace=true,shake=0,clock=1e4;

/* ------------------------------------------------------------------ loading */
async function boot(){
  const [man,model]=await Promise.all([fetch('data/manifest.json').then(r=>r.json()),fetch('kin/model.json').then(r=>r.json())]);
  globalThis.AM_MODEL=model;
  const small=Math.min(innerWidth,innerHeight)<600;const q=Qp.has('q')?+Qp.get('q'):(coarse||small?1:2);
  stage=new Stage(canvas,{quality:q});stage.first=true;stage.max=coarse||small?2:3;stage.fixed=Qp.has('q');W=stage.init(man.mats);
  const total=man.files.reduce((a,f)=>a+f.bytes,0);let got=0,made=0;const bar=$('#prog i'),draw=()=>{bar.style.width=Math.min(100,got/total*66+made*32)+'%'},prog=n=>{got+=n;draw()};
  const shaders=stage.prepare(dark(),k=>{made=k;draw()});
  sim=new Sim(model);S=sim.state();const pose=new Map();for(const k in stations)try{stations[k].place(S,{node:(n,p,q)=>pose.set(n,[p[0],p[1],p[2],...(q||[0,0,0,1])]),cord(){}},sim.M)}catch(e){console.error(k,e)}
  const poseOf=(n,c)=>{const a=pose.get(n);if(!a)return null;const [x,y,z,i,j,k,w]=a,tx=2*(j*c[2]-k*c[1]),ty=2*(k*c[0]-i*c[2]),tz=2*(i*c[1]-j*c[0]);return [x+c[0]+w*tx+j*tz-k*ty,y+c[1]+w*ty+k*tx-i*tz,z+c[2]+w*tz+i*ty-j*tx]};
  const jobs=man.files.map(f=>({f,p:fetchStation(f.file+'?v='+f.h,prog)}));
  for(const {f,p} of jobs){$('#vmsg').textContent=MSG[f.st]||'Unpacking';const D=await p;W.addStation(D,{cast:f.st!=='G',order:f.st==='G'?3:0,special:n=>n.startsWith('G.steam'),apart:n=>n==='G.flame',pose:poseOf});await new Promise(r=>setTimeout(r))}
  stage.dressSteam(W.specials);
  rig=new Rig(stage.camera,canvas);
  $('#wmsg').textContent=TUNE;if(coarse)$('#hint').textContent='Drag to look round. Pinch to come closer.';
  buildViews();buildWords();buildDesk();
  S=sim.state();hands=new Hands({canvas,stage,rig,sim,world:W,sound,over:$('#over'),tag:$('#tag'),state:()=>S,place,onGesture:()=>{if(started)gesture()},onWeight:weightMoved,onCrank:crankMoved,onRatchet:ratchet,onNear:comeClose});
  rig.onUser=()=>{$('#hint').classList.add('off');if(cur!=='free'){cur='free';hereV=''}setFollow(false)};
  theme();mqDark.addEventListener('change',theme);new MutationObserver(theme).observe(root,{attributes:true,attributeFilter:['data-theme']});
  layout();const ro=new ResizeObserver(layout);for(const s of['#app','#top','#views','#label','#desk'])ro.observe($(s));
  placeAll();stage.newStation=true;rig.jump(goal(home()));rig.lim.d[1]=24;
  if(!reduce.matches&&!stage.fixed){const g=goal(home());rig.jump({...g,a:g.a-.3,e:g.e+.05,d:g.d*.9})} // the first look: step in from the left
  $('#vmsg').textContent='Polishing the brass';await shaders; // the parts are here, but the graphics driver may still be at work
  frame(performance.now());bar.style.width='100%';$('#veil').classList.add('off');
  if(!reduce.matches&&!stage.fixed){cur=home();rig.to(()=>goal(cur),{ms:3400})}
  setTimeout(()=>{$('#veil').hidden=true;$('#veil').classList.add('dip')},800);
  $('#hint').classList.remove('off');setTimeout(()=>$('#hint').classList.add('off'),9000);
  window.READY=1;window.AM={stage,W,sim,rig,hands,sound,get S(){return S},go:goView,frame,placeAll,THREE,skip(sec,dt=1/30){for(let t=0;t<sec;t+=dt)advance(dt,0);paint(0)},until(f,max=400,dt=1/30,dry=false){let t=0;while(t<max&&!f()){advance(dt,0);t+=dt}if(!dry)paint(0);return t},set follow(v){setFollow(v)},get cur(){return cur}};
}
function theme(){const n=dark();if(n===night)return;night=n;if(!window.READY)stage.setTheme(n);else stage.prepare(n).then(()=>{if(night===n)stage.setTheme(n)})} // day and night have different shader programs: the picture changes over once they are made

/* ------------------------------------------------------------------ the machine */
const out={node:(n,p,q)=>W.node(n,p,q),cord:(n,p,r,m)=>stage.cords.add(p,r,m)};
function place(St,o,only){for(const k in stations)if(!only||k===only)stations[k].place(St,o,sim.M)}
const stale={};
function wanted(k){return k==='E'&&(S.t>17.6||cur==='ride'||cur==='gate')||W.near(k,stage.shC,stage.shH)} // in the picture, or able to throw a shadow into it
let lastP=null;
function placeAll(){S=sim.state();S.wall=air;if(S.P!==lastP)stacks();stage.cords.begin();for(const k in stations){stale[k]=stage.frameN>2&&!wanted(k);if(!stale[k])stations[k].place(S,out,sim.M)}stage.cords.end();sim.dirty=false}
function missing(){for(const k in stale)if(stale[k]&&wanted(k))return true;return false}
// tablets that stand behind the first one in a magazine show only their edges: no need for the engraving
function stacks(){lastP=S.P;for(let v=0;v<24;v++){const u=S.P.used[v]||0;for(let k=0;k<12;k++)W.coarse(`E.tab.${v}.${k}`,k>u?3:0)}}

/* ------------------------------------------------------------------ views */
const fit=V=>{const kp=stage.h/(2*Math.tan(stage.camera.fov*Math.PI/360));return Math.max(V.w/Math.max(80,free.r-free.l-12),V.h/Math.max(80,free.b-free.t-8))*kp+(V.dd||0)},FAR=19;
const home=()=>fit(VIEWS.whole)>FAR+.4?'tall':'whole'; // from inside the room an upright picture cannot take in the whole length: stand at the end and look along it
function layout(){ // the part of the picture that no plate covers
  const w=app.clientWidth,h=app.clientHeight;if(stage&&(stage.w!==w||stage.h!==h||stage.dprq!==stage.q)){stage.dprq=stage.q;fovFor(w,h);stage.resize(w,h)}
  const R=s=>{const e=$(s);if(!e||e.hidden||!e.offsetParent)return null;const r=e.getBoundingClientRect(),a=app.getBoundingClientRect();return {l:r.left-a.left,t:r.top-a.top,r:r.right-a.left,b:r.bottom-a.top}};
  const bare=app.classList.contains('bare'),top=R('#top'),desk=R('#desk'),lab=R('#label'),views=R('#views');const f={l:0,t:0,r:w,b:h};
  if(!bare){const L=getComputedStyle($('#hud')).getPropertyValue('--layout').trim();if(top)f.t=top.b+4;
    if(L==='wide'){if(desk)f.b=desk.t-4;if(views)f.r=views.l-4}
    else if(L==='medium'){if(views)f.b=views.t-4;f.t=top?(top.t+Math.min(top.b-top.t,58)):f.t}
    else if(L==='low'){if(desk)f.r=desk.l-6;if(views)f.b=views.t-4}
    else{const ys=[desk,lab,views].filter(Boolean).map(r=>r.t);f.b=Math.min(h,...ys)-4}}
  if(f.r-f.l<60||f.b-f.t<60){f.l=0;f.r=w;f.t=0;f.b=h}
  const dw=Math.abs(w-size[0])+Math.abs(h-size[1])>1,df=Math.abs(f.l-free.l)+Math.abs(f.r-free.r)+Math.abs(f.t-free.t)+Math.abs(f.b-free.b)>2;size=[w,h];
  free=f;if(stage)stage.dirty=true;
  if(rig&&VIEWS[cur]&&(dw||df&&!started)){if(cur==='tall'||cur==='whole')cur=home();if(!window.READY)rig.jump(goal(cur));else if(!rig.ride){const c=cur;rig.to(()=>goal(c),{ms:reduce.matches?1:rig.fly?Math.max(300,(rig.fly.T-rig.fly.t)*1000):420})}}
}
let size=[0,0],hereV=''; // hereV: the view the camera stands in when it has been moved by hand
function fovFor(w,h){ // wide enough to take in the whole machine from inside the room
  const asp=w/h,t=asp<1.15?Math.tan(15*Math.PI/180)*1.15/asp:Math.max(Math.tan(15*Math.PI/180),Math.min(Math.tan(20*Math.PI/180),VIEWS.whole.w/Math.max(200,w-190)*h/(2*16.6)));stage.camera.fov=2*Math.atan(t)*180/Math.PI}
function goal(name){const V=viewNow(name,S,n=>W.get(n));return {x:V.x,y:V.y,z:V.z,a:V.a,e:V.e,d:Math.min(V.dmax||FAR,fit(V))}}
function goView(name,{auto=false,ms=null}={}){if(name==='whole')name=home();cur=name;hereV='';since=clock;if(!auto){setFollow(false);sim.seen=sim.done}const ride=name==='ride';rig.to(()=>goal(name),{ms:reduce.matches?1:ms??(auto?1250:null),ride});markViews()}
function buildViews(){const ul=$('#views ul');ul.innerHTML=`<li><button id="follow" aria-pressed="false"><i></i>Follow the cause</button></li>`+ORDER.map(v=>v?`<li><button data-v="${v}">${VIEWS[v].n}</button></li>`:'<li class="sep" role="separator"></li>').join('');
  ul.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.id==='follow'){setFollow(!follow);if(follow&&!sim.running)goView(home(),{auto:true});return}goView(b.dataset.v)});setFollow(follow);markViews()}
function setFollow(v){follow=v;const b=$('#follow');if(b)b.setAttribute('aria-pressed',v);if(!v&&sim)sim.pace=1;markViews()}
const SHOW={tall:'whole',teaend:'tea',key1:'keys',under:'head',gate:'chain',ride:'chain',load:'carousel',bailat:'bail'};
function markViews(){const c=cur==='free'?hereV:SHOW[cur]||cur;document.querySelectorAll('#views [data-v]').forEach(b=>{const on=b.dataset.v===c;if((b.getAttribute('aria-current')==='true')!==on){b.setAttribute('aria-current',on);if(on&&$('#views').scrollWidth>$('#views').clientWidth+4){const n=$('#views');n.scrollTo({left:c==='whole'?0:b.offsetLeft-n.clientWidth/2+b.offsetWidth/2,behavior:'smooth'})}}})}
// which view is the camera in, when it has been moved by hand
function viewHere(){const s=rig.s;let best='whole',bw=1e9;for(const v of ORDER){if(!v||v==='whole')continue;const V=VIEWS[v],g=goal(v);if(Math.abs(s.x-V.x)<V.w*.55&&Math.abs(s.z-V.z)<V.h*.6&&s.d<g.d*1.7&&V.w*V.h<bw){best=v;bw=V.w*V.h}}return best}
function followStep(dt){
  if(!follow||sim.done||sim.rew||hands.drag||!(sim.running||sim.stepTo!=null||clock-turned<600&&!hands.hoverW)){sim.pace+=(1-sim.pace)*Math.min(1,dt*6);return}
  const f=followAt(S,sim,.5);let v=f.v;if(v==='whole'||sim.speed>5)v=home();
  const late=rig.fly&&!rig.ride?Math.max(.35,1-.65*(1-rig.fly.t/rig.fly.T)):1;sim.pace+=(f.pace*late-sim.pace)*(1-Math.exp(-dt*8));
  if(v!==cur&&clock-since>(v==='ride'||cur==='free'?200:900/Math.max(.6,Math.min(2,sim.speed/2))))goView(v,{auto:true,ms:Math.round((v==='ride'?800:1150)/Math.max(.7,Math.min(1.8,sim.speed/2)))})}

/* ------------------------------------------------------------------ the desk: asking */
let noun=ix('TEA'),adj=ix('HOT'),pickA=false,list=null; // list: free question, or null for IS THE x y ?
const question=()=>list?list.slice():[0,1,noun,adj,2];
const key=(v,on)=>`<button class="key" data-k="${v}" aria-pressed="${!!on}">${VOC[v]}</button>`;
function buildWords(){
  const el=$('#words');
  if(list)el.innerHTML=[VOC.slice(0,9),NOUNS,ADJS].map(r=>`<div>${r.map(w=>key(ix(w))).join('')}</div>`).join('');
  else el.innerHTML=`<div role="group" aria-label="${pickA?'How':'What'}">${(pickA?ADJS:NOUNS).map(w=>key(ix(w),ix(w)===(pickA?adj:noun))).join('')}</div>`;
  drawSlots()}
function drawSlots(){const q=question(),el=$('#slots');el.innerHTML=list?(q.length?q.map(v=>`<span>${VOC[v]}</span>`).join(''):'<span class="none">Press any words, in any order</span>'):`<span>IS</span><span>THE</span><button data-p="0" aria-pressed="${!pickA}">${VOC[noun]}</button><button data-p="1" aria-pressed="${pickA}">${VOC[adj]}</button><span>?</span>`;
  $('#back').hidden=$('#clear').hidden=!list;$('#desk').classList.toggle('free',!!list);el.classList.toggle('long',q.length>7);$('#free').textContent=list?'Ask a plain question':'Any words, any order';$('#go').disabled=list&&!q.length;
  if(list)document.querySelectorAll('#words .key').forEach(b=>{const v=+b.dataset.k;b.disabled=q.length>=NMAX-1||q.filter(x=>x===v).length>=NCOPY});drawTape(true)}
function buildDesk(){
  $('#words').addEventListener('click',e=>{const b=e.target.closest('.key');if(!b)return;const v=+b.dataset.k;sound.on&&sound.tap();
    if(list){if(list.length<NMAX-1)list.push(v);drawSlots()}else{if(v<17){noun=v;pickA=true}else adj=v;buildWords();const f=$('#words [aria-pressed=true]');if(f&&e.detail===0)f.focus()}});
  $('#slots').addEventListener('click',e=>{const b=e.target.closest('[data-p]');if(!b)return;pickA=b.dataset.p==='1';buildWords()});
  $('#free').onclick=()=>{list=list?null:[];buildWords()};$('#back').onclick=()=>{list&&list.pop();drawSlots()};$('#clear').onclick=()=>{if(list)list=[];drawSlots()};
  $('#go').onclick=go;$('#run').onclick=()=>{if(!started){go();return}if(sim.done)return;sim.running=!sim.running;sim.stepTo=null;gesture()};
  $('#step').onclick=()=>{begin();gesture();sim.step()};
  const sp=$('#speed'),spo=$('#speedo');const setSp=()=>{const v=.1*Math.pow(200,sp.value/100);sim.speed=v;spo.textContent=(v<.95?v.toFixed(1):v<9.5?(Math.abs(v-Math.round(v))<.06?Math.round(v):v.toFixed(1)):Math.round(v))+'×';sp.setAttribute('aria-valuetext',spo.textContent)};sp.oninput=setSp;setSp();
  const tea=$('#tea');tea.max=TMAX;tea.oninput=()=>{sim.setT(+tea.value);held();drawTea()};$('#pour').onclick=()=>{gesture();sim.pour();if(!held())pouring=clock};
  $('#knock').onclick=()=>{gesture();const k=sim.knock();const at=k.w===1?[-2.84+.297*k.x,0,.85+.27*k.y]:[-.05+.22*k.x,0,.85+.27*k.y];sound.clang(at);shake=1;held()||tell(`The spanner hit the ${k.w===1?'first':'second'} wall. ${k.moved} pulley${k.moved===1?' has slipped along its lever':'s have slipped along their levers'}.`)};
  $('#tight').onclick=()=>{gesture();sim.tighten();sound.slide([0,0,2]);held()||tell('Every pulley goes back to where training left it.')};
  $('#snd').onclick=()=>{if(sound.on)sound.mute();else sound.unmute();drawSnd()};drawSnd();
  $('#bare').onclick=()=>{const on=app.classList.toggle('bare');$('#bare').setAttribute('aria-pressed',on);$('#bare').setAttribute('aria-label',on?'Show the controls':'Hide the controls');layout();if(VIEWS[cur]&&!rig.goal)rig.to(()=>goal(cur),{ms:700})};
  buildAbout();const ab=$('#about');
  $('#tabs').addEventListener('click',e=>{const b=e.target.closest('[data-bay]');if(b)tab(b.dataset.bay)});
  addEventListener('keydown',e=>{if(e.key==='Escape'&&!ab.hidden){about(false);return}if(!ab.hidden)return;if(e.target.closest('button:not(#crank),select,textarea,input:not([type=range])')&&e.key===' '||e.metaKey||e.ctrlKey||e.altKey)return;const k=e.key.toLowerCase();if(k===' '){e.preventDefault();if(!e.repeat)$('#run').click()}else if(k==='.')$('#step').click();else if(k==='f'&&!e.repeat)$('#follow').click()});
  app.addEventListener('click',e=>{const b=e.target.closest('button');if(b&&b.id!=='crank'&&e.detail>0)b.blur()}); // after a click the space bar is for the machine again; from the keyboard (detail 0) a button keeps its focus
  crank();document.addEventListener('visibilitychange',()=>{last=performance.now();if(document.hidden&&sound.ctx)sound.ctx.suspend();else if(sound.on)sound.ctx.resume()});
}
// how it works: pages of words behind the button; they leave the machine alone, except that "show me" closes them and goes to a view
let about=()=>{};
function buildAbout(){
  const ab=$('#about');ab.innerHTML=`<div class="nw plate"><nav aria-label="Pages"><ul>${NOTES.map(n=>`<li><button data-n="${n.id}" aria-current="false">${n.n}</button></li>`).join('')}</ul></nav><div class="nb" tabindex="-1"></div><button class="btn nx" id="aboutx">Close</button></div>`;
  const nb=ab.querySelector('.nb');let byKey=false,tw=null,pg='what';
  const page=id=>{pg=id;if(tw){tw.stop();tw=null}nb.innerHTML=NOTES.find(n=>n.id===id).h;nb.scrollTop=0;ab.querySelectorAll('[data-n]').forEach(b=>b.setAttribute('aria-current',b.dataset.n===id));
    if(id==='train')train(nb).then(t=>{if(pg==='train'&&!ab.hidden)tw=t;else t.stop()}).catch(()=>{const w=nb.querySelector('#tw');if(w)w.hidden=true})};
  about=v=>{ab.hidden=!v;$('#info').setAttribute('aria-expanded',v);if(v){page(pg);$('#aboutx').focus({preventScroll:true})}else{if(tw){tw.stop();tw=null}if(byKey)$('#info').focus();else document.activeElement&&document.activeElement.blur()}};
  $('#info').onclick=e=>{byKey=e.detail===0;about(ab.hidden)};$('#aboutx').onclick=()=>about(false);
  ab.querySelector('nav').addEventListener('click',e=>{const b=e.target.closest('[data-n]');if(b&&b.dataset.n!==pg)page(b.dataset.n)});
  nb.addEventListener('click',e=>{const b=e.target.closest('.see');if(b){byKey=false;about(false);goView(b.dataset.v)}});
  ab.addEventListener('click',e=>{if(e.target===ab)about(false)});
}
function tab(b){document.querySelectorAll('#tabs [data-bay]').forEach(t=>t.setAttribute('aria-selected',t.dataset.bay===b));document.querySelectorAll('.bay').forEach(x=>x.classList.toggle('show',x.id===b))}
function gesture(){$('#hint').classList.add('off');if(sound.want&&!sound.on){sound.start();drawSnd()}}
function drawSnd(){const b=$('#snd');b.setAttribute('aria-pressed',sound.on);b.setAttribute('aria-label',sound.on?'Sound is on':'Sound is off');b.title=sound.on?'Mute':'Sound';$('#sndw').style.display=sound.on?'':'none';$('#sndx').style.display=sound.on?'none':''}
function begin(){if(started)return;started=true;sim.ask(question());drawTape(true)}
async function go(){gesture();if(sim.rew)return;
  if(started&&(sim.turn>.001||sim.done)&&!reduce.matches){if(follow)goView(home(),{auto:true,ms:1000});await new Promise(r=>sim.unwind(question(),r));needPlace=true} // everything runs back to the beginning
  else if(started&&(sim.turn>.001||sim.done)){const v=$('#veil');$('#vmsg').textContent='The attendant puts the tablets back and winds the weight';$('#prog').hidden=true;v.hidden=false;v.offsetWidth;v.classList.remove('off');sim.running=false;await new Promise(r=>setTimeout(r,420));sim.ask(question());prev=null;needPlace=true;await new Promise(r=>setTimeout(r,620));v.classList.add('off');setTimeout(()=>v.hidden=true,300)}
  else sim.ask(question());
  started=true;prev=null;sim.running=true;since=0;drawTape(true);const k=document.activeElement===$('#go');if($('#tabs').offsetParent)tab('drive');if(k){const r=$('#run');r.disabled=false;r.focus({preventScroll:true})}}
const TUNE=(coarse?'Tap':'Click')+' a wall to come close, then drag any pulley along its lever.';
function comeClose(p,touch){const V=VIEWS['wall'+p.wall],kpx=canvas.clientHeight/(2*Math.tan(stage.camera.fov*Math.PI/360)),d=Math.min(4.5,hands.rp[p.wall-1]*kpx/(touch?7.5:6));setFollow(false);cur='free';$('#hint').classList.add('off');rig.to(()=>({x:p.L.x,y:p.L.y,z:p.L.z,d,a:V.a,e:V.e}),{ms:reduce.matches?1:null})}
function weightMoved(p,end){if(end&&!held()){const n=sim.changed();tell(n?`${n} of 384 pulleys ${n===1?'is':'are'} not where training left ${n===1?'it':'them'}.`:'Every pulley is where training left it.')}}
function held(){if(!sim.locked||sim.rew)return false;tell('The bail is holding the rods: this waits until it lifts.');return true}
function tell(s){const m=$('#wmsg'),h=$('#hint');m.textContent=s;wmsgT=clock;if(!m.offsetParent){h.textContent=s;h.classList.remove('off');clearTimeout(tell.t);tell.t=setTimeout(()=>h.classList.add('off'),3500)}} // where the desk does not show the line, it is said over the picture

/* ------------------------------------------------------------------ crank on the desk */
let cw=0;
function crank(){const el=$('#crank');let drag=null;const ang=e=>{const r=el.getBoundingClientRect();return Math.atan2(e.clientY-r.top-r.height/2,e.clientX-r.left-r.width/2)};
  el.addEventListener('pointerdown',e=>{e.preventDefault();begin();gesture();el.setPointerCapture(e.pointerId);drag={a:ang(e)};sim.hand=true;el.focus({preventScroll:true})});
  el.addEventListener('pointermove',e=>{if(!drag)return;let a=ang(e),d=a-drag.a;while(d>Math.PI)d-=2*Math.PI;while(d<-Math.PI)d+=2*Math.PI;drag.a=a;hands.turn(d/(2*Math.PI))});
  const up=()=>{if(drag){drag=null;sim.hand=false}};el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up);
  el.addEventListener('wheel',e=>{e.preventDefault();begin();gesture();hands.turn(Math.min(.5,Math.abs(e.deltaY)*(e.deltaMode===1?.02:.0016))*Math.sign(e.deltaY))},{passive:false});
  el.addEventListener('keydown',e=>{if(['ArrowRight','ArrowDown'].includes(e.key)){e.preventDefault();begin();gesture();hands.turn(.125)}else if(['ArrowLeft','ArrowUp'].includes(e.key)){e.preventDefault();hands.turn(-.1)}})}
let turned=-1e9;function crankMoved(d){if(d>0){begin();turned=clock}}
let wmsgT=0,pouring=-1e9;
function ratchet(){tell('A ratchet on the main shaft stops it going backwards.');kick=1}
let kick=0;

/* ------------------------------------------------------------------ reading matter, a few times a second */
let tapeV='',tapeW=0,capV='',said='';
function landed(){if(sim.rew)return S?[...S.P.ctx,...(S.phase==='slot'?[S.choice]:[])]:[];return sim.done?sim.ctx:[...sim.ctx,...(S&&S.phase==='slot'&&started?[S.choice]:[])]}
function drawTape(force){const ol=$('#tape ol'),q=started?sim.q:question(),L=started&&S?landed():[];const v=[started,q.join(),L.join()].join('|');
  if(v!==tapeV||force){const had=tapeV.split('|')[2]||'';tapeV=v;const n=Math.max(q.length,L.length);let h='';for(let j=0;j<n;j++){if(j===q.length)h+='<li class="tile gap" aria-hidden="true"></li>';const w=j<L.length?L[j]:q[j];h+=`<li class="tile${j>=L.length?' ghost':''}${j===L.length-1&&had.length<L.join().length?' new':''}" data-j="${j}"><b>${VOC[w]}</b><span class="bar"><i></i></span><small></small></li>`}
    ol.innerHTML=h;ol.classList.toggle('many',n>9);tapeW=0;const ans=L.slice(q.length).map(w=>VOC[w]).join(' ');if(ans!==said){said=ans;$('#say').textContent=ans}}
  if(ol.scrollWidth!==tapeW){tapeW=ol.scrollWidth;const li=ol.querySelector(`[data-j="${L.length-1}"]`);ol.scrollLeft=li?Math.max(0,li.offsetLeft-ol.offsetLeft+li.offsetWidth+6-ol.clientWidth):0} // the newest word is always whole
  if(!S||!started)return;const at=sim.attention(S),h=((Math.round(S.h)%16)+16)%16;ol.querySelectorAll('[data-j]').forEach(li=>{const j=+li.dataset.j,a=j<at.length?at[j]:0;li.querySelector('i').style.width=Math.min(100,a*100)+'%';li.classList.toggle('lit',a>=.005&&j<at.length);const t=a>=.005?a.toFixed(2):'';const s=li.querySelector('small');if(s.textContent!==t)s.textContent=t;li.classList.toggle('head',j===h&&j<S.P.n&&S.t>.9&&S.t<17.2)})}
function drawLabel(){const view=cur==='free'?viewHere():(SHOW[cur]==='whole'?'whole':cur);if(cur==='free')markHere(view);
  let c;if(sim.rew)c={title:'Winding back',sub:'before the next question',html:'The ratchet is lifted and everything runs back the way it came. Not the tea.'};else if(!started&&(view==='whole'))c={title:'Ask it something',sub:'a language model in brass',html:'This is the same kind of program that’s inside ChatGPT, but here you can watch it work. Choose a question and set it going.'};else c=caption(S,sim,view,rate);
  const f=c.fig,h=[c.title,c.sub,c.html,f?f.cls+f.html:'',c.end?1:''].join('|');if(h===capV)return;capV=h;const el=$('#label');el.querySelector('h2').textContent=c.title;el.querySelector('h3').textContent=c.sub;el.querySelector('p').innerHTML=c.html;const fe=el.querySelector('div');fe.hidden=!f;if(f){fe.className=f.cls;fe.innerHTML=f.html}else fe.innerHTML='';$('#also').hidden=!c.end}
function markHere(v){if(v===hereV)return;hereV=v;markViews()}
function drawTea(){const t=$('#tea'),T=sim.locked&&sim.Tgoal!=null?sim.Tgoal:sim.T;if(document.activeElement!==t||sim.Tgoal!=null||sim.running)t.value=T;$('#teao').textContent=T<.005?'cold':T.toFixed(2);t.setAttribute('aria-valuetext',T.toFixed(2))}
function drawDrive(){$('#drum i').style.left=Math.min(99.5,S.t/24*100)+'%';$('#tick').textContent=S.t.toFixed(1);const run=$('#run');const l=sim.done&&!sim.rew?'Finished':sim.running?'Pause':started?'Run':'Run';if(run.textContent!==l)run.textContent=l;run.disabled=sim.done;$('#step').disabled=sim.done;$('#tight').disabled=sim.changed()===0&&!sim.goal;
  const g=$('#go');const gl=!started?'Set it going':'Ask this now';if(g.textContent!==gl)g.textContent=gl;
  if(wmsgT&&clock-wmsgT>7000){wmsgT=0;const n=sim.changed();$('#wmsg').textContent=n?`${n} of 384 pulleys ${n===1?'has':'have'} been moved.`:TUNE}}

/* ------------------------------------------------------------------ the loop */
let last=0,acc=0,slow=0,fastN=0,ft=16;
function frame(now){requestAnimationFrame(frame);let dt=(now-last)/1000;last=now;if(!(dt>0))dt=.016;advance(Math.min(.05,dt),now);paint(dt)}
let moved=false,wasDone=false;
function advance(dt,now){
  clock+=dt*1000;
  const ver=sim.version;const ticks=sim.update(dt);rate+=((ticks/dt)-rate)*(1-Math.exp(-dt*5));
  if(ticks>0||sim.dirty||needPlace||missing()){prev=S;placeAll();moved=true;if(needPlace||ver!==sim.version)prev=null;needPlace=false;if(prev&&ticks>0)sound.events(prev,S,rate)}
  if(sim.rew&&sound.on)sound.ratchet([5.7,.3,1.3]);
  if(sound.on){sound.listen(rig.s);const ch=prev?Math.abs(S.chain-prev.chain)/dt:0;sound.running(S,sim.rew?9:rate,ticks>0&&prev&&prev.cycle===S.cycle?ch:0,ticks>0&&prev?Math.abs(S.discTot-prev.discTot)/dt:0,clock-pouring<1300)}
  if(sim.done!==wasDone&&!sim.hand){wasDone=sim.done;if(wasDone){if(follow)goView(sim.ended==='stop'&&moral(sim)?'teaend':home(),{auto:true,ms:reduce.matches?1:2600});if($('#tabs').offsetParent&&$('#drive').classList.contains('show'))tab('ask')}} // the answer is given: step back, or go and see what has become of the tea
  followStep(dt);rig.update(dt);
  // the subject sits in the middle of the uncovered part of the picture
  const cam=stage.camera,tx=(free.l+free.r)/2-stage.w/2,ty=(free.t+free.b)/2-stage.h/2,ko=stage.first?1:1-Math.exp(-dt*6);rig.off[0]+=(tx-rig.off[0])*ko;rig.off[1]+=(ty-rig.off[1])*ko;if(Math.abs(tx-rig.off[0])<.3&&Math.abs(ty-rig.off[1])<.3){rig.off[0]=tx;rig.off[1]=ty}stage.first=false;
  let sx=0,sy=0;if(shake>.01){shake*=Math.exp(-dt*5);sx=Math.sin(clock*.11)*shake*7;sy=Math.cos(clock*.137)*shake*5}else shake=0;
  cam.setViewOffset(stage.w,stage.h,-Math.round(rig.off[0]*4)/4+sx,-Math.round(rig.off[1]*4)/4+sy,stage.w,stage.h);
  // steam rises by itself, in seconds, whether the machine runs or not
  if(!reduce.matches)air+=dt;
  if(stage.steamMat){stage.steamMat.uniforms.uT.value=sim.T;if(sim.T>.15&&!reduce.matches&&cam.position.distanceTo(tmp.set(-2.245,-1.63,.85))<4.5){stage.dirty=true;stations.G.place({...S,wall:air,T:sim.T},steamOut,sim.M)}}
  hands.update(S);
  // desk crank
  cw+=ticks*360;kick=kick>.01?kick*Math.exp(-dt*14):0;const cs=`rotate(${(cw%360-kick*4).toFixed(2)})`;if(cs!==cwS){$('#cw').setAttribute('transform',cs);cwS=cs}
  acc+=dt;if(acc>.1){acc=0;drawTape();drawLabel();drawTea();drawDrive()}
}
const steamOut={node:(n,p,q)=>{if(n.startsWith('G.steam'))W.node(n,p,q)},cord(){}};
function paint(real){
  const cam=stage.camera,sig=[cam.position.x.toFixed(5),cam.position.y.toFixed(5),cam.position.z.toFixed(5),rig.s.x.toFixed(4),rig.s.y.toFixed(4),rig.s.z.toFixed(4),rig.off[0].toFixed(1),rig.off[1].toFixed(1),shake.toFixed(2),stage.w,stage.h].join();
  if(moved||sig!==camSig||stage.dirty||stage.shPending){camSig=sig;stage.dirty=false;stage.render({target:tmp.set(rig.s.x,rig.s.y,rig.s.z),dist:rig.s.d,moved});moved=false;adapt(real)}
}
let cwS='',camSig='';const tmp=new THREE.Vector3();
// keep it smooth: lower the quality when frames take long, raise it again when there is room
let hitch=false; // one long wait between two short ones is a part on its way to the graphics card, not a slow computer: it does not count
function adapt(dt){if(stage.fixed||document.hidden)return;if(dt>1.5)return;const once=dt>.09&&!hitch;hitch=dt>.09;if(once)return;ft+=(Math.min(dt,.25)*1000-ft)*.06;
  if(ft>25){slow+=dt>.12?4:1;if(slow>30&&stage.q>0){tooMuch=Math.min(tooMuch,stage.q);stage.setQuality(stage.q-1);slow=0;fastN=-600;ft=16}}else slow=Math.max(0,slow-1);
  if(ft<17.6&&stage.q<stage.max&&stage.q+1<tooMuch&&++fastN>300){stage.setQuality(stage.q+1);fastN=-400}}
let tooMuch=9; // a quality that was too slow once is not tried again
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();const v=$('#veil');v.hidden=false;v.classList.remove('off');$('#prog').hidden=true;$('#vmsg').textContent='The picture was lost. Reload the page to see it again.'});
boot().catch(e=>{console.error(e);let gl=false;try{gl=!!document.createElement('canvas').getContext('webgl2')}catch(_){}$('#prog').hidden=true;$('#vmsg').textContent=gl?'The machine didn’t load. Reload the page to try again.':'The 3D picture needs WebGL 2, and this browser either doesn’t have it or has it turned off. You can still read how the machine works.';readOnly()});
// no picture: the pages about the machine can be read all the same
function readOnly(){if(!$('#about').firstChild)buildAbout();app.classList.add('nopic');const b=document.createElement('button');b.className='btn main';b.textContent='How it works';b.onclick=()=>about(true);$('#veil>div').append(b);addEventListener('keydown',e=>{if(e.key==='Escape')about(false)})}
