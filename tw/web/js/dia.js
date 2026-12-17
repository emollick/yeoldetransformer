// dia.js: the panel with the interactive diagrams. It holds one diagram at a time (dias.js), gives it room, controls and the numbers of the model, and passes the pointer on.
// While it is open, the bench or the machine behind it waits.
import {Trainer,OFF} from './net.js';
import {DEFS,V,forget,nounOf,adjOf,wish} from './dkit.js';
import {DIAS,GROUPS} from './dias.js';
const NS='http://www.w3.org/2000/svg',el=(t,c,h='')=>{const e=document.createElement(t);if(c)e.className=c;e.innerHTML=h;return e};
const CHEV={l:'<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M8 1.500L3.500 6 8 10.500"/></svg>',r:'<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M4 1.500L8.500 6 4 10.500"/></svg>'};
export class Dia{
  /* o: {root, visit, makers: numbers of the first machine, board: its facts, fact() -> the fact in question, hold(on), reduce, can(view) -> is this part in the hall now, see(view)} */
  constructor(o){Object.assign(this,o);this.cur=null;this.kept={};const r=this.root;
    r.innerHTML=`<div class="dp plate"><div class="dw"><div class="da"><p class="dg sc"></p><h2 tabindex="-1"></h2><div class="dl"></div></div><div class="dv"></div><div class="db"><div class="dc"></div><div class="dt" aria-live="polite"></div><p class="dn"></p><p class="dq"></p></div><div class="di" hidden></div></div><div class="df"><button class="link pv"></button><button class="btn al">All diagrams</button><button class="link nx"></button></div><button class="btn dx">Close</button></div>`;
    const q=s=>r.querySelector(s);this.e={w:q('.dw'),a:q('.da'),g:q('.dg'),h:q('h2'),l:q('.dl'),v:q('.dv'),b:q('.db'),c:q('.dc'),t:q('.dt'),n:q('.dn'),q:q('.dq'),i:q('.di'),pv:q('.pv'),nx:q('.nx'),al:q('.al'),x:q('.dx'),f:q('.df')};
    const D=document.createElementNS(NS,'svg');D.setAttribute('class','defs');D.setAttribute('aria-hidden','true');D.innerHTML=DEFS;r.appendChild(D);const s=this.svg=document.createElementNS(NS,'svg');s.setAttribute('role','img');this.e.v.appendChild(s);this.lay=[];
    this.e.x.onclick=()=>this.close();this.e.al.onclick=()=>this.index();this.e.pv.onclick=()=>this.go(-1);this.e.nx.onclick=()=>this.go(1);
    r.addEventListener('click',e=>{if(e.target===r)this.close();const b=e.target.closest('[data-dia]');if(b)this.open(b.dataset.dia);const v=e.target.closest('[data-see]');if(v){const n=this.cur.view;this.close();this.see(n)}});
    r.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();this.close();return}if(e.key!=='Tab')return;const f=[...r.querySelectorAll('button,input,select')].filter(x=>!x.disabled&&x.offsetParent);if(!f.length)return;const a=f[0],z=f[f.length-1],t=document.activeElement;if(e.shiftKey&&(t===a||!f.includes(t))){e.preventDefault();z.focus()}else if(!e.shiftKey&&t===z){e.preventDefault();a.focus()}});
    this.pointer();const low=matchMedia('(max-height:520px) and (min-aspect-ratio:1/1)'),put=()=>{const f=this.e.f;low.matches?this.e.w.appendChild(f):r.firstChild.insertBefore(f,this.e.x)};put();low.addEventListener('change',put);
    this.ro=new ResizeObserver(()=>this.cur&&this.size());this.ro.observe(this.e.v);this.ro.observe(this.e.w);
    document.fonts&&document.fonts.ready.then(()=>{forget();this.redraw()})}
  get shown(){return !this.root.hidden}
  /* ---------------------------------------------------------------- the numbers */
  // now: the numbers as the screws stand at this moment. best: a trained set, the visitor's own if there is one, else that of the first machine
  async numbers(kind){if(!this.T)this.T=await Trainer.load('data/trainer.wasm');const v=this.visit,T=this.T,own=kind==='now'||v.ripe,p=own?v.T.p:this.makers,facts=own?v.facts:this.board,f=facts.join('');
    const k=this.fact();if(this.k0!==k){this.k0=k;this.kept={}} // another question: the diagrams start with it
    if(this.fk!==f){this.fk=f;T.data(facts)}let same=!!this.was&&this.was.f===f&&this.was.own===own;if(same)for(let i=0;i<732;i++)if(this.was.p[i]!==p[i]){same=false;break}
    if(!same){T.p.set(p);T.begin();this.was={f,own,p:Float32Array.from(p)};this.kept={}}else T.p.set(this.was.p);
    const p0=this.was.p,E={T,p:p0,facts:Array.from(facts),own,ripe:!!v.ripe,visit:v,n:T.E.length,card:v.card||v.first(),fact:k,
      read:(ctx,t,q)=>T.read(ctx,t,q||p0),answer:(q,n)=>T.answer(q,n||p0),loss:()=>T.measure(),
      // a look at what happens with other values: f may change T.p; afterwards everything is as it was
      probe:f=>{const r=f(T.p);T.p.set(p0);return r}};
    return E}
  /* ---------------------------------------------------------------- open, close, next */
  async open(id,from){const d=DIAS.find(x=>x.id===id);if(!d)return;if(!this.shown){this.back=document.activeElement;this.root.hidden=false;this.hold(true)}const my=this.turn=(this.turn||0)+1;this.stop();
    const E=await this.numbers(d.env||'best');if(my!==this.turn)return;const z=this.cur=Object.create(d);z.ui=this;z.E=E;z.s=this.kept[id]||(this.kept[id]={});z.redraw=()=>this.redraw();z.anim=(T,f,then)=>this.anim(T,f,then);z.new=!z.s.ready;
    this.e.i.hidden=true;for(const k of['a','v','b'])this.e[k].hidden=false;this.root.classList.remove('all');this.root.dataset.id=id;this.size(true);if(z.new){z.init&&z.init();z.s.ready=true}
    const i=DIAS.indexOf(d),n=DIAS.length,P=DIAS[(i+n-1)%n],N=DIAS[(i+1)%n];this.e.g.textContent=`Diagram ${i+1} of ${n}`;this.e.h.textContent=d.n;this.e.l.innerHTML=`<p>${typeof d.lead==='function'?z.lead():d.lead}</p>`;
    this.e.pv.innerHTML=CHEV.l+`<span>${P.n}</span>`;this.e.nx.innerHTML=`<span>${N.n}</span>`+CHEV.r;this.e.pv.setAttribute('aria-label','Previous diagram: '+P.n);this.e.nx.setAttribute('aria-label','Next diagram: '+N.n);
    this.svg.setAttribute('aria-label',d.n);for(const l of this.lay)l.remove();this.lay=[];this.sig='';this.txt={};this.e.w.scrollTop=0;z.enter&&z.enter();this.paint();if(!from)this.e.h.focus({preventScroll:true})}
  relead(){const z=this.cur;if(z)this.e.l.innerHTML=`<p>${typeof z.lead==='function'?z.lead():z.lead}</p>`}
  go(k){const i=DIAS.findIndex(d=>this.cur&&d.id===this.cur.id),n=DIAS.length;this.open(DIAS[((i<0?0:i+k)+n)%n].id)}
  close(){if(!this.shown)return;this.turn++;this.stop();this.root.hidden=true;this.cur=null;this.hold(false);const b=this.back;b&&b.isConnected&&b.focus&&b.focus({preventScroll:true})}
  // the list of all diagrams, each with a small picture of itself. tv: [width, height drawn, x, y, width, height shown]
  async index(){this.turn=(this.turn||0)+1;const my=this.turn;this.stop();if(!this.shown){this.back=document.activeElement;this.root.hidden=false;this.hold(true)}this.cur=null;for(const k of['a','v','b'])this.e[k].hidden=true;this.root.classList.add('all');const e=this.e.i;e.hidden=false;this.root.dataset.id='all';
    const tv=d=>d.tv||[560,400,0,0,560,400];e.innerHTML=`<h2 tabindex="-1">All diagrams</h2>`+GROUPS.map(([g,n])=>`<h3>${n}</h3><ul>${DIAS.filter(d=>d.g===g).map(d=>`<li><button data-dia="${d.id}"><svg viewBox="${tv(d).slice(2).join(' ')}" data-t="${d.id}" aria-hidden="true"></svg><span>${d.n}</span></button></li>`).join('')}</ul>`).join('');this.e.w.scrollTop=0;e.querySelector('h2').focus({preventScroll:true});
    for(const d of [...DIAS].sort((a,b)=>(a.slow||0)-(b.slow||0))){await new Promise(r=>setTimeout(r,0));if(my!==this.turn)return;const E=await this.numbers(d.env||'best'),z=Object.create(d);z.ui={phone:false};z.E=E;z.s={};[z.W,z.H]=tv(d);z.thumb=true;z.redraw=()=>{};z.anim=(T,f,then)=>{f(1);then&&then()};
      try{z.init&&z.init();if(z.wait)await z.wait;if(my!==this.turn)return;z.small&&z.small();const o=[].concat(z.draw()),s=e.querySelector(`[data-t="${d.id}"]`);if(s)s.innerHTML=o.join('')}catch(x){console.warn(d.id,x.message)}}}
  /* ---------------------------------------------------------------- size */
  // A drawing is laid out in real pixels. Where there is less room than it needs (hm: height of the wide form), it is laid out at that size and scaled down a little;
  // where that would make it too small, it takes the upright form that phones get. h1(W): height of the upright form
  size(first){const z=this.cur;if(!z)return;const v=this.e.v,w=this.e.w,one=getComputedStyle(w).display!=='grid',a=Math.floor(v.clientWidth);let W=a,H,k=1;if(a<60)return;
    if(one){if(a<480){if(a<340){k=a/340;W=340}H=z.h1(W)}else H=Math.round(Math.min(620,Math.max(500,a*.84)))}
    else{const h=Math.floor(w.clientHeight-8-parseFloat(getComputedStyle(v).paddingTop||0)),m=z.hm||500;H=h;if(h<m){if(h/m>.83&&a*m/h>=500){k=h/m;W=Math.round(a/k);H=m}else{W=360;H=z.h1(W);k=Math.min(1.2,h/H,a/W)}}}
    if(z.W===W&&z.H===H&&z.k===k)return;z.W=W;z.H=H;z.k=k;const s=this.svg;s.setAttribute('viewBox',`0 0 ${W} ${H}`);s.setAttribute('width',Math.round(W*k));s.setAttribute('height',Math.round(H*k));if(!first){z.fit&&z.fit();this.redraw()}}
  /* ---------------------------------------------------------------- drawing */
  redraw(){if(this.raf||!this.cur)return;this.raf=requestAnimationFrame(()=>{this.raf=0;this.paint()})}
  paint(){const z=this.cur;if(!z||!z.W)return;const o=[].concat(z.draw());for(let i=0;i<Math.max(o.length,this.lay.length);i++){let g=this.lay[i];if(!g){g=document.createElementNS(NS,'g');this.svg.appendChild(g);this.lay[i]=g;g._s=null}const s=o[i]||'';if(g._s!==s){g._s=s;g.innerHTML=s}}
    this.controls(z);const put=(k,h)=>{h=h.replace(/GPT-3/g,'<span class="nb">GPT-3</span>');if(this.txt[k]!==h){this.txt[k]=h;this.e[k].innerHTML=h;this.e[k].hidden=!h}};put('t',z.say?z.say():'');put('n',z.note?(typeof z.note==='function'?z.note():z.note):'');
    const E=z.E,bk=E.visit.back,src=z.src===false?'':z.src?z.src():!E.own?`Your model isn’t trained yet, so this diagram uses the numbers ${bk?'the machine had at the beginning':'of the first Answering Machine'}.`:E.ripe?bk&&E.visit.held==='first'?'These are the machine’s own numbers.':'These are the numbers you trained.':'These are your model’s numbers at this moment.',see=z.view&&this.can(z.view)?` <button class="see" data-see>Show me the real part</button>`:'';put('q',src+see)}
  // T seconds, f(0..1); one movement at a time
  anim(T,f,then){this.stop();if(this.reduce){f(1);then&&then();this.redraw();return}const t0=performance.now(),z=this.cur,go=t=>{if(this.cur!==z)return;const k=Math.min(1,(t-t0)/T/1000);f(Math.max(0,k));this.paint();if(k<1)this.an=requestAnimationFrame(go);else{this.an=0;if(then){then();this.redraw()}}};this.end=()=>{f(1);then&&then()};this.an=requestAnimationFrame(go)}
  stop(){if(this.an){cancelAnimationFrame(this.an);this.an=0;const e=this.end;this.end=null;e&&e()}}
  /* ---------------------------------------------------------------- controls: {t: rng | btn | link | sel | fact | seg} */
  controls(z){const a=(z.ctl?z.ctl():[]).filter(Boolean),C=this.e.c,sig=a.map(c=>[c.t,c.l,c.main?1:0,c.dis?1:0,c.opts?c.opts.length:'',c.k||''].join(':')).join('|');this.ct=a;
    if(sig!==this.sig){const f=document.activeElement,at=C.contains(f)?+f.closest('[data-c]')?.dataset.c:-1,sub=at>=0?f.dataset.k:null;this.sig=sig;C.innerHTML=a.map((c,i)=>{const d=`data-c="${i}"`;
        if(c.t==='rng')return `<label class="scale" ${d}><span>${c.l}</span><input type="range" min="0" max="1000" step="1"${c.say?` aria-label="${c.say}"`:''}><output></output></label>`;
        if(c.t==='btn')return `<button class="btn${c.main?' main':''}" ${d}${c.dis?' disabled':''}>${c.l}</button>`;
        if(c.t==='link')return `<button class="link" ${d}${c.dis?' disabled':''}>${c.l}</button>`;
        if(c.t==='fact')return `<span class="fx" ${d}><b class="w">IS THE</b><select data-k="n" aria-label="Thing">${[...Array(8).keys()].map(n=>`<option value="${n}">${V[9+n]}</option>`).join('')}</select><select data-k="a" aria-label="Description">${[...Array(7).keys()].map(n=>`<option value="${n}">${V[17+n]}</option>`).join('')}</select><b class="w">?</b></span>`;
        if(c.t==='sel')return `<label class="sl" ${d}><span>${c.l}</span><select>${c.opts.map(([v,t])=>`<option value="${v}">${t}</option>`).join('')}</select></label>`;
        if(c.t==='seg')return `<span class="sg" role="group" aria-label="${c.l}" ${d}>${c.opts.map(([v,t])=>`<button data-k="${v}">${t}</button>`).join('')}</span>`;return ''}).join('');C.hidden=!a.length;
      if(at>=0){const n=C.querySelector(`[data-c="${at}"]`),g=n&&(sub!=null&&n.querySelector(`[data-k="${sub}"]`)||(n.matches('button')?n:n.querySelector('input,select,button')));(g&&!g.disabled?g:C.querySelector('button:not(:disabled),input,select'))?.focus({preventScroll:true})}}
    a.forEach((c,i)=>{const n=C.children[i];if(c.t==='rng'){const e=n.children[1],v=String(Math.round(c.get()*1000)),o=c.out();if(e.value!==v)e.value=v;if(n.children[2].textContent!==o){n.children[2].innerHTML=o;e.setAttribute('aria-valuetext',n.children[2].textContent)}}
      else if(c.t==='fact'){const k=c.get();n.children[1].value=k/7|0;n.children[2].value=k%7}else if(c.t==='sel')n.children[1].value=c.get();else if(c.t==='seg')[...n.children].forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===String(c.get())))})}
  wire(){const C=this.e.c,of=e=>{const n=e.target.closest('[data-c]');return n&&this.ct[+n.dataset.c]};
    C.addEventListener('click',e=>{const c=of(e);if(!c)return;if(c.t==='btn'||c.t==='link'){this.stop();c.fn();this.redraw()}else if(c.t==='seg'){const b=e.target.closest('[data-k]');if(b){this.stop();c.set(b.dataset.k);this.redraw()}}});
    C.addEventListener('input',e=>{const c=of(e);if(!c)return;this.stop();if(c.t==='rng')c.set(e.target.value/1000);else if(c.t==='sel')c.set(e.target.value);else if(c.t==='fact'){const n=e.target.closest('[data-c]');c.set(+n.children[1].value*7+ +n.children[2].value)}this.redraw()});
    // fine steps with the arrow keys where a diagram asks for them
    C.addEventListener('keydown',e=>{const c=of(e),d={ArrowRight:1,ArrowUp:1,ArrowLeft:-1,ArrowDown:-1,PageUp:8,PageDown:-8}[e.key];if(c&&c.t==='rng'&&c.key&&d){e.preventDefault();this.stop();c.key(d);this.redraw()}})}
  /* ---------------------------------------------------------------- pointer */
  pointer(){this.wire();const s=this.svg,at=e=>{const r=s.getBoundingClientRect(),z=this.cur;return [(e.clientX-r.left)*(z.W/r.width),(e.clientY-r.top)*(z.H/r.height)]};
    const under=(e,x,y)=>{const z=this.cur,n=e.target.closest&&e.target.closest('[data-h]');return n?n.dataset.h:z.near?z.near(x,y,e.pointerType==='touch'?30:16):null};
    s.addEventListener('pointerdown',e=>{const z=this.cur;if(!z||e.button||this.hd)return;const [x,y]=at(e),h=under(e,x,y);if(h==null)return;this.stop();if(z.grab&&z.grab(h,x,y)===false){this.redraw();return}this.hd={id:e.pointerId,h};try{s.setPointerCapture(e.pointerId)}catch(_){}s.classList.add('held');this.redraw()});
    s.addEventListener('pointermove',e=>{const z=this.cur;if(!z)return;const [x,y]=at(e);if(this.hd){if(e.pointerId!==this.hd.id)return;if(z.drag){z.drag(this.hd.h,x,y);this.redraw()}return}if(e.pointerType==='touch')return;const h=under(e,x,y);if(h!==this.ov){this.ov=h;s.classList.toggle('over',h!=null);if(z.hover){z.hover(h);this.redraw()}}});
    const up=e=>{if(!this.hd||e.pointerId!==this.hd.id)return;const z=this.cur,h=this.hd.h;this.hd=null;s.classList.remove('held');if(z&&z.drop){z.drop(h);this.redraw()}};s.addEventListener('pointerup',up);s.addEventListener('pointercancel',up);
    s.addEventListener('pointerleave',()=>{if(this.hd||this.ov==null)return;this.ov=null;s.classList.remove('over');const z=this.cur;if(z&&z.hover){z.hover(null);this.redraw()}});
    // a finger on a handle moves the handle; anywhere else it scrolls the panel
    s.addEventListener('touchstart',e=>{const z=this.cur;if(!z||!z.drag)return;const t=e.changedTouches[0],r=s.getBoundingClientRect(),x=(t.clientX-r.left)*(z.W/r.width),y=(t.clientY-r.top)*(z.H/r.height);if(under({target:e.target,pointerType:'touch'},x,y)!=null&&(!z.free||z.free(x,y)))e.preventDefault()},{passive:false})}
}
