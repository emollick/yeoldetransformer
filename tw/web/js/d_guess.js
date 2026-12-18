// d_guess.js: diagrams about the task, one guess, and the loss
import {OFF} from './net.js';
import {takeup} from '../kin/core.js';
import {V,clamp,mix,sm,nounOf,adjOf,wish,pct,num,n0,lo,MARK,w,P,L,R,C,T,G,poly,head,arrow,gauge,tri,tile,wordW,textW,flow,dotsAt,ROWOF,COLOF,BANKOF,nameOf,steps,tabletPath,stepPath,screw,rod,lamps,machine,MW,MH,MM,TH_,argmax,factCtl,plural,grad,lev1,lev2,kindOf,KIND,KSAY} from './dkit.js';
const MAXN=15;

/* ------------------------------------------------------------------ one word at a time */
export const loop={tv:[520,470,0,0,520,372],id:'loop',g:'task',n:'One word at a time',q:'How does it write a whole answer?',view:null,
  lead:'All a language model ever does is guess the next word of a text. To write a whole answer, it adds that word to the text and guesses again. You can also pick a different word from the list and see how it goes on from there.',
  note:'Chat programs write their answers like this too, one word (or piece of a word) at a time.',
  h1(W){return 388},
  init(){const s=this.s;if(s.k==null)s.k=this.E.fact||0;s.ctx=wish(s.k,0).slice(0,5);s.odd=null;s.g=1;s.fly=null;this.think()},
  think(){const s=this.s;s.r=this.E.read(s.ctx,-1);s.top=s.r.chance.map((x,i)=>[x,i]).sort((a,b)=>b[0]-a[0]).slice(0,5);s.end=s.ctx.length>5&&s.ctx[s.ctx.length-1]===6||s.ctx.length>=MAXN},
  add(i,fast){const s=this.s;if(s.end)return;s.odd=i===s.top[0][1]?null:i;const row=s.top.findIndex(t=>t[1]===i);s.fly={i,row,u:0};this.anim(fast?.45:1.1,k=>{if(k<.58){s.fly={i,row,u:sm(k/.58)};s.g=1-.75*sm(k/.58)}else{if(s.fly){s.ctx.push(i);s.fly=null;this.think()}s.g=.25+.75*sm((k-.58)/.42)}},()=>{if(s.fly){s.ctx.push(i);s.fly=null;this.think()}s.g=1;if(s.all&&!s.end&&!this.ui.reduce)this.add(s.top[0][1],true);else if(s.all){while(!s.end){s.ctx.push(s.top[0][1]);this.think()}s.all=false}})},
  ctl(){const s=this.s;return [factCtl(this),s.end?{t:'btn',l:'Start again',main:1,fn:()=>this.init()}:{t:'btn',l:'Add the next word',main:1,fn:()=>{s.all=false;this.add(s.top[0][1])}},s.end?null:{t:'btn',l:'To the end',fn:()=>{s.all=true;this.add(s.top[0][1],true)}},s.ctx.length>5&&!s.end?{t:'link',l:'Start again',fn:()=>this.init()}:null]},
  grab(h){if(h[0]==='w'){this.s.all=false;this.add(+h.slice(1))}return false},
  draw(){const {W,H,s}=this,ph=W<480,q=ph?12.5:16,pad=ph?9:16,F=flow([...s.ctx,...(s.fly?[s.fly.i]:[])],W-2*pad-(ph?14:30),q,ph?4:7,q*1.72+(ph?6:9),pad,ph?30:32),ah=ph?106:118;let o='';
    const z=ph?0:clamp((H-470)/6,0,22),bw=ph?170:236,bh=ph?50:70,by=ah+(ph?34:46+z*.8),bx=(W-bw)/2-(ph?8:16),cy=by+bh+(ph?50:64+z),rh=ph?30:37+z*.45,X1=W-(ph?9:16),lx=ph?76:108,xe=X1-(ph?24:44);
    o+=R(.6,.6,W-1.2,ah,'box',5)+T(pad,19,'the text so far','ti');
    // the way round
    o+=arrow(bx+bw/2,ah+2,bx+bw/2,by-2)+arrow(bx+bw/2,by+bh+2,bx+bw/2,cy-24)+P(`M${xe+6} ${cy+(s.fly?s.fly.row:0)*rh}H${X1-7}Q${X1} ${cy+(s.fly?s.fly.row:0)*rh} ${X1} ${cy+(s.fly?s.fly.row:0)*rh-7}V${ah+10}`,s.end?'ds':'ar')+(s.end?'':head(X1,ah+3,-Math.PI/2));
    o+=R(bx,by,bw,bh,'bp',6)+T(bx+bw/2,by+bh/2-(ph?2:3),'the model','bk '+(ph?'b':'lg b'),'m')+T(bx+bw/2,by+bh/2+(ph?14:17),'732 numbers','bk','m');
    o+=T(0,cy-(ph?22:27),s.end?'':'chances for the next word','ti');
    const tiles=F.filter((f,k)=>!(s.fly&&k===s.ctx.length)).map((f,k)=>tile(f.x,f.y,f.i,q,{c:k<5?'dim':k===s.ctx.length-1&&!s.fly?'gd':''})).join('');
    if(!s.end||s.fly)s.top.forEach(([c,i],k)=>{const y=cy+k*rh,x=lx,wd=(xe-lx-(ph?44:58));o+=G(R(0,y-rh/2,xe,rh,'pt','',`opacity="0"`)+(s.fly&&s.fly.i===i?'':tile(lx-10,y,i,q*.94,{a:'e'}))+R(x,y-6,wd,12,'wl',2)+R(x,y-6,wd*c*s.g,12,k?'dt0':'gn',2)+T(x+wd+8,y+5,pct(c),''),`data-h="w${i}"`)});
    else o+=T(W/2,cy+8,'The full stop ends the answer.','ti','m');
    let f='';if(s.fly){const a=[lx-10-wordW(s.fly.i,q*.94),cy+s.fly.row*rh],b=F[F.length-1],u=s.fly.u,x=u<.4?mix(a[0],X1-wordW(s.fly.i,q),sm(u/.4)):mix(X1-wordW(s.fly.i,q),b.x,sm((u-.4)/.6)),y=u<.15?a[1]:mix(a[1],b.y,sm((u-.15)/.85));f=tile(x,y,s.fly.i,q,{c:'gd'})}
    return [o,tiles,f]},
  say(){const s=this.s,n=s.ctx.length,b=s.top[0],W_=s.ctx.slice(5);if(s.end){const ok=W_.join()===wish(s.k,this.E.facts[s.k]).slice(5).join(),f=['YES','NO','PERHAPS'][this.E.facts[s.k]];return `<p>That answer took ${W_.length} guesses. ${ok?`It’s right, because the board says <b class="w">${f}</b> for this fact.`:`It’s wrong, because the board says <b class="w">${f}</b> for this fact.`}</p>`}
    if(n===5)return `<p>So far the text is just the question. The model’s best guess for the next word is ${w(b[1])}, with a chance of ${pct(b[0])}.</p>`;
    return `<p>${s.odd!=null?`You added ${w(s.odd)}. The model can’t take a word back, so it has to carry on from there.`:`${w(s.ctx[n-1]).replace(/^t/,'T')} is part of the text now, so the model reads all ${n} words again.`} Its best guess for the next word is ${w(b[1])}, with a chance of ${pct(b[0])}.</p>`}};

/* ------------------------------------------------------------------ one sentence, many cards */
const rowOfCard=(f,m)=>f===0?(m<=11?m-5:8):m-5; // rows: GREAT QUESTION ! THE thing IS after-IS description full stop
export const cards={tv:[640,420,150,96,392,280],id:'cards',g:'task',n:'One sentence makes many cards',q:'How do 56 facts make so many cards?',view:{m:'bench',v:'cards'},env:'now',src:false,
  lead:'Move the brass flap along the sentence. The card shows the words in front of the flap, and the word underneath is the one the model has to guess.',
  h1(W){return 334},
  init(){const s=this.s;if(s.k==null)s.k=this.E.fact||0;s.q=wish(s.k,this.E.facts[s.k]);s.m=Math.min(s.m||11,s.q.length-1)},
  ctl(){const s=this.s,n=s.q.length-5;return [factCtl(this),{t:'rng',l:'Flap',get:()=>(s.m-5)/(n-1),set:v=>{s.m=5+Math.round(v*(n-1))},key:d=>{s.m=clamp(s.m+Math.sign(d),5,s.q.length-1)},out:()=>`card ${s.m-4} of ${n}`}]},
  geo(){const {W}=this,ph=W<480,x0=ph?0:104,c=(W-x0)/56;return {ph,x0,c,rh:ph?11:clamp((this.H-196)/9,13,36),y0:ph?(this.F&&Math.max(...this.F.map(f=>f.y))>40?146:112):142}},
  near(x,y,far){const g=this.geo(),s=this.s,f=this.F;if(y>g.y0-4&&y<g.y0+9*g.rh+4&&x>g.x0){const k=clamp(Math.floor((x-g.x0)/g.c),0,55),r=clamp(Math.floor((y-g.y0)/g.rh),0,8);return 'c'+k+'.'+r}
    if(f){let b=null,d=34;for(const e of f)if(e.k>4){const q=Math.hypot(Math.max(0,e.x-x,x-e.x-e.w),y-e.y);if(q<d){d=q;b=e.k}}if(b!=null)return 'm'+b}return null},
  free(x,y){return y<this.geo().y0-20},
  grab(h,x,y){this.drag(h,x,y)},
  drag(h,x,y){const s=this.s,n=this.near(x,y,60);if(!n)return;if(n[0]==='m')s.m=+n.slice(1);else{const [k,r]=n.slice(1).split('.').map(Number),f=this.E.facts[k];if(h[0]!=='c')return;s.k=k;s.q=wish(k,f);s.m=f===0?(r<7?r+5:12):r+5;if(f===0&&r===7)s.m=11}},
  draw(){const {W,H,s}=this,ph=W<480,q=ph?13:[16,15,14,13.2].find(k=>s.q.reduce((a,i)=>a+wordW(i,k)+6,0)<W)||13.2,F=this.F=flow(s.q,W-2,q,ph?4:6,q*1.72+(ph?10:16),1,ph?26:32),{x0,c,rh,y0}=this.geo();let o=T(1,16,'the sentence made from this fact','ti');
    for(const f of F)o+=tile(f.x,f.y,f.i,q,f.k<s.m?{c:'dim'}:f.k===s.m?{c:'cov',s:'?'}:{c:'gone',o:.75});
    const fl=F[s.m],ly=Math.max(...F.map(f=>f.y))+q*1.5+(ph?4:8);
    o+=P(`M${fl.x+fl.w/2} ${fl.y-q*1.02}l5 -8h-10z`,'bkn');
    {let x=1;const it=ph?[['dim','on the card'],['cov','to guess'],['gone','not on it']]:[['dim','text on the card'],['cov','word to guess'],['gone','not on this card']];for(const [k,t] of it){o+=`<g class="tl ${k}">${R(x,ly,20,13,'tb',3)}</g>`+T(x+26,ly+11.5,t,ph?'t2 xs':'t2');x+=26+textW(t,ph?12.5:14)+(ph?12:22)}}
    // all cards of all facts
    let a=T(ph?1:x0,y0-(ph?9:12),`all ${this.E.n} cards, with a column for each of the 56 facts`,'ti'+(ph?' xs':''));const lab=['GREAT','QUESTION','!','THE','thing','IS','after IS','description','.'];
    if(!ph)lab.forEach((t,r)=>{a+=T(x0-9,y0+(r+.5)*rh+4.5,t,r===4||r===6||r===7?'ti xs':'nw xs','e')});
    let g='';for(let k=0;k<56;k++){const f=this.E.facts[k],n=f?14:13;for(let m=5;m<n;m++)g+=R(x0+k*c+.6,y0+rowOfCard(f,m)*rh+.7,c-1.2,rh-1.4,KIND[kindOf(f,m)],1.5)}
    const r=rowOfCard(this.E.facts[s.k],s.m);a+=g+R(x0+s.k*c-2,y0+r*rh-2,c+4,rh+4,'out',2,'style="stroke:var(--ink);stroke-width:2"');
    const cnt=[0,0,0];for(let k=0;k<56;k++){const f=this.E.facts[k];for(let m=5;m<(f?14:13);m++)cnt[kindOf(f,m)]++}const ky=y0+9*rh+(ph?20:26);let x=ph?1:Math.max(0,Math.min(x0,W-KSAY.reduce((a,t)=>a+textW(`${t}: 336`,14)+38,-18)));KSAY.forEach((t,i)=>{const l=`${t}: ${cnt[i]}`,dy=ph?i*19:0;a+=R(ph?1:x,ky-10+dy,12,12,KIND[i],2)+T((ph?1:x)+18,ky+1+dy,l,ph?'xs':'');x+=18+textW(l,14)+20});
    return [o,a]},
  say(){const s=this.s,f=this.E.facts[s.k],k=kindOf(f,s.m),n=s.q.length-5,i=s.q[s.m];const t=w(i);
    return `<p>On this card the model sees ${s.m} words and has to guess ${t}. ${k===0?`That’s the same in every answer, so all 56 facts help to teach it this word.`:k===1?`That word is already in the question, so the model has to learn to copy it from there.`:`This is the only card from this sentence where it has to know the fact.`}</p>`},
  note(){return `GPT-3, a forerunner of ChatGPT, was trained on the same guessing game, with about 300 billion words and pieces of words from web pages and books.`}};

/* ------------------------------------------------------------------ heights become chances */
const CM=16,TEN=Math.log(10)/6*CM; // centimetres on the bench for a score of 1; difference in height that makes ten times the chance
export const softmax={tv:[560,430,0,24,476,340],id:'softmax',g:'guess',n:'From heights to chances',q:'How does a height become a chance?',view:{m:'bench',v:'rods'},env:'now',
  lead:'The height of each rod is the score of its word. Drag the rods up and down, and watch the chances change. They always add up to 100%.',
  h1(W){return 388},
  init(){const s=this.s,E=this.E,c=E.card;const r=E.read(c.ctx,c.t),o=r.L.map((x,i)=>[x,i]).sort((a,b)=>b[0]-a[0]);let p=o.slice(0,5).map(e=>e[1]);if(!p.includes(c.t))p[4]=c.t;s.ids=p;s.L0=r.L;s.t=c.t;this.back()},
  back(){const s=this.s;s.L=s.L0.slice()},
  level(){const s=this.s;for(const i of s.ids)s.L[i]=s.top},
  ch(){const L=this.s.L,m=Math.max(...L),q=L.map(x=>Math.exp(6*(x-m))),S=q.reduce((a,b)=>a+b,0);return q.map(x=>x/S)},
  geo(){const {W,H}=this,ph=W<480,top=ph?42:62,bot=H-(ph?92:104),s=this.s;const m=Math.max(...s.L0);s.top=m;const span=ph?30:34,u=(bot-top-30)/span,xr=ph?56:84;return {ph,top,bot,u,m,xr,y:l=>clamp(top+(m+.25-l)*CM*u,top-24,bot-24),l:y=>m+.25-(y-top)/CM/u,x:k=>(k+.5)*(W-xr)/5}},
  ctl(){const s=this.s,ch=s.L.some((x,i)=>Math.abs(x-s.L0[i])>1e-4);return [{t:'btn',l:'All the same height',fn:()=>this.level()},{t:'btn',l:'As on the bench',dis:!ch,fn:()=>this.back()},{t:'btn',l:'Raise '+V[s.t]+' by 6 cm',fn:()=>{const a=s.L[s.t],b=Math.min(s.top+.5,a+TEN/CM);this.anim(.5,k=>{s.L[s.t]=mix(a,b,sm(k))})}}]},
  near(x,y,far){const g=this.geo(),s=this.s;let b=null,d=(g.ph?30:46);s.ids.forEach((i,k)=>{const q=Math.abs(g.x(k)-x);if(q<d&&y>g.y(s.L[i])-26&&y<g.bot+6){d=q;b='r'+k}});return b},
  grab(h,x,y){const g=this.geo(),s=this.s,k=+h.slice(1);this.off=g.y(s.L[s.ids[k]])-y},
  drag(h,x,y){const g=this.geo(),s=this.s,k=+h.slice(1);s.L[s.ids[k]]=clamp(g.l(y+this.off),s.top-1.9,s.top+.5);s.last=k},
  draw(){const {W,H,s}=this,g=this.geo(),{ph,bot,u}=g,c=this.ch(),q=ph?11:14;let o='';const mx=Math.max(...s.L),yt=g.y(mx),rw=Math.min((W-g.xr)/5-6,ph?62:104);
    // the scale: every 6 cm below the tallest rod a tenth of its chance
    o+=ph?T(W,yt-13,'chance','ti xs','e'):T(W,yt-27,'chance compared with','ti xs','e')+T(W,yt-12,'the tallest rod','ti xs','e');
    for(let k=0;k<5;k++){const y=yt+k*TEN*u;if(y>bot-4)break;o+=L(0,y,W-g.xr+8,y,k?'l2':'ds')+T(W,y+4.5,['1','1/10','1/100','1/1,000','1/10,000'][k],ph?'xs':'','e')}
    {const a=yt,b=yt+TEN*u,x=W-g.xr+4;if(b<bot)o+=L(x,a,x,b,'ar')+head(x,a,-Math.PI/2)+head(x,b,Math.PI/2)+T(x+(ph?-6:6),(a+b)/2+5,'6 cm','t2 '+(ph?'xs':''),ph?'e':'s')}
    o+=R(0,bot,W-g.xr+4,7,'stl',2);
    let d='';s.ids.forEach((i,k)=>{d+=rod(g.x(k),g.y(s.L[i]),bot,i,q,{w:Math.max(rw,wordW(i,q)-(ph?4:0)),c:(i===s.t?'hi ':'')+'gr',h:'r'+k})+T(g.x(k),bot+(ph?27:31),pct(c[i]),(ph?'b':'lg b'),'m')});
    // one bar for all the chances
    const by=H-(ph?38:42),bh=ph?16:19;let x=0,e='';const part=(v,cl,t,sep)=>{if(v*W>.4)e+=R(x,by,v*W,bh,cl);const wt=textW(t,ph?11.5:12.5,700);if(v*W>wt+8)e+=T(x+v*W/2,by+bh*.72,t,'b '+sep,'m',`style="font-size:${ph?11.5:12.5}px"`);x+=v*W};
    s.ids.forEach((i,k)=>part(c[i],i===s.t?'ru':['sg0','sg1','sg2','sg3','sg4'][k],V[i],'wh'));const rest=1-s.ids.reduce((a,i)=>a+c[i],0);part(rest,'wl','the others','');o+=R(0,by,W,bh,'ax')+'';
    o+=T(0,by+bh+(ph?15:17),'0%','t2 xs')+T(W,by+bh+(ph?15:17),'100%','t2 xs','e')+T(W/2,by+bh+(ph?15:17),`the other 19 words together: ${pct(rest)}`,'t2 xs','m');
    return [o,e,d]},
  say(){const s=this.s,c=this.ch(),o=s.ids.slice().sort((a,b)=>s.L[b]-s.L[a]),a=o[0],b=o[1],d=(s.L[a]-s.L[b])*CM,x=c[a]/c[b];
    if(s.ids.every(i=>Math.abs(s.L[i]-s.L[a])<.004))return `<p>All five rods are the same height, so all five words get the same chance, ${pct(c[a])}.</p>`;
    return `<p>${w(a)} is ${d<9.5?d.toFixed(1).replace('.0',''):Math.round(d)}&nbsp;cm higher than ${w(b)}, which makes ${x<1.05?'them about equally likely':`it ${x<9.5?x.toFixed(1):n0(x)} times as likely`}. Every 6&nbsp;cm multiplies the chance by about ten.</p>${c[a]>.97?'':`<p>When one rod goes up, all the other words lose some of their chance.</p>`}`},
  note:'This rule is called softmax, and chat programs use it for every word they write.'};

/* ------------------------------------------------------------------ from the chance to the loss */
export const loss={tv:[560,400,0,0,504,360],id:'loss',g:'guess',n:'From the chance to the loss',q:'How is the loss worked out?',view:{m:'bench',v:'rods'},env:'now',
  lead:'The loss only depends on the chance the right word got. Drag the point along the curve.',
  h1(W){return 356},
  init(){const s=this.s,E=this.E,r=E.read(E.card.ctx,E.card.t);s.c0=r.chance[E.card.t];s.t=E.card.t;if(s.c==null)s.c=s.c0},
  geo(){const {W,H}=this,ph=W<480,x0=ph?30:44,x1=W-(ph?92:176),y0=14,y1=H-(ph?44:52),top=5.4;return {ph,x0,x1,y0,y1,top,x:c=>x0+c*(x1-x0),y:l=>y1-Math.min(l,top+.1)/top*(y1-y0)}},
  ctl(){const s=this.s;return [{t:'rng',l:'Chance of '+V[s.t],get:()=>s.c,set:v=>{s.c=clamp(v,.005,1)},out:()=>pct(s.c)},{t:'btn',l:'Your card',fn:()=>{const a=s.c;this.anim(.6,k=>{s.c=mix(a,Math.max(.0046,s.c0),sm(k))})}},{t:'btn',l:'Halve the chance',dis:s.c<.0095,fn:()=>{const a=s.c,b=a/2;this.anim(.6,k=>{s.c=mix(a,b,sm(k))})}}]},
  near(x,y){const g=this.geo();return x>g.x0-14&&x<g.x1+16&&y<g.y1+16?'p':null},
  free(x,y){const g=this.geo(),s=this.s;return Math.hypot(x-g.x(s.c),y-g.y(-Math.log(s.c)))<44},
  grab(h,x,y){this.drag(h,x,y)},
  // the nearest place on the curve
  drag(h,x,y){const g=this.geo();let b=1e9,c=1;for(let i=0;i<=400;i++){const q=Math.exp(-g.top*Math.pow(1-i/400,1)),d=Math.hypot(g.x(q)-x,g.y(-Math.log(q))-y);if(d<b){b=d;c=q}}this.s.c=c},
  draw(){const {W,H,s}=this,g=this.geo(),{ph,x0,x1,y0,y1}=g,l=-Math.log(s.c);let o='';
    for(let k=0;k<=5;k++)o+=L(x0,g.y(k),x1,g.y(k),k?'l2':'ax')+T(x0-8,g.y(k)+4.5,k,'t2','e');for(const c of ph?[0,.5,1]:[0,.25,.5,.75,1])o+=L(g.x(c),y1,g.x(c),y1+5,'ax')+T(g.x(c),y1+19,Math.round(c*100)+'%','t2','m');
    o+=L(x0,y0-6,x0,y1,'ax')+T(x0+7,y0+2,'loss','ti')+T((x0+x1)/2,H-6,'chance of the right word','ti','m');
    const pt=[];for(let i=0;i<=160;i++){const q=Math.exp(-g.top*(1-i/160));pt.push([g.x(q),g.y(-Math.log(q))])}o+=P(poly(pt),'cv');
    // two places to compare with
    const mark=(c,t,dx,dy)=>{const X=g.x(c),Y=g.y(-Math.log(c));return C(X,Y,3.6,'ru')+L(X+4,Y-2,X+dx-4,Y+dy,'l1')+T(X+dx,Y+dy+4,t,'t2'+(ph?' xs':''))};
    if(Math.abs(s.c-1/24)>.02)o+=mark(1/24,ph?'blind pick from 24':'blind pick from 24 words: loss 3.2',ph?22:34,ph?-14:-16);if(Math.abs(s.c-s.c0)>.012)o+=mark(Math.max(.0047,s.c0),'your card',ph?26:36,ph?6:4);
    const X=g.x(s.c),Y=g.y(l);let d=L(X,Y,X,y1,'dr')+L(x0,Y,W-(ph?4:8),Y,'dr');
    // the same loss on the bench: the gap between the rod and the bar
    const rx=x1+(W-x1)/2+(ph?6:8),rw=ph?60:96;d+=R(rx-rw/2-4,Y-11,rw+8,11,'bst',2)+T(rx,Y-17,'bar','t2','m')+rod(rx,y1,H-2,s.t,ph?11:14,{w:rw,c:'hi'});if(y1-Y>10)d+=gauge(rx,Y+2,y1-6)+T(rx+8,(Y+y1)/2+5,`${l.toFixed(1)}`,'ru b lg');
    d+=`<g class="gr" data-h="p">${C(X,Y,17,'pt','opacity="0"')}${C(X,Y,8.5,'brn')}</g>`;return [o,d]},
  say(){const s=this.s,l=-Math.log(s.c),c=s.c;return c>.995?`<p>The model was certain of the right word, so the loss is 0 and there’s nothing to correct.</p>`:`<p>The model gave ${w(s.t)} a chance of ${pct(c)}${c>.55?'':` (that’s 1 in ${1/c<9.5?(1/c).toFixed(1).replace('.0',''):n0(1/c)})`}, so the loss is ${l.toFixed(1)}. With half that chance it would be ${(l+Math.LN2).toFixed(1)}. Every time the chance is halved, the loss goes up by 0.7.</p>${c<.02?'<p>The curve is steep here, so a model that was sure of a wrong word gets a big loss.</p>':''}`},
  note:'Chat programs are trained with this loss too. It’s called cross-entropy, and it’s minus the natural logarithm of the chance.'};

