// d_net.js: the whole calculation as a network of lines. Forwards: from the words on the card to the chances. Backwards: from the loss to the corrections of all 732 numbers.
import {OFF} from './net.js';
import {V,clamp,mix,sm,wish,pct,num,n0,w,P,L,R,C,T,G,head,tri,tile,wordW,textW,argmax,plural,lev1,lev2} from './dkit.js';
const {Q,V:V0,R:R0,W1,b:B0,W2,c:C0}=OFF,r1=x=>Math.round(x*10)/10;
// everything the model works out for one card, and every single product on the way
export function forward(E,ctx){const r=E.read(ctx,-1),p=E.p,n=ctx.length,l=ctx[n-1];
  const A=ctx.map((v,j)=>[0,1,2,3].map(i=>r.a[j]*p[V0+v*4+i])),B=[...Array(12)].map((_,h)=>r.u.map((u,i)=>lev1(p[W1+h*8+i],u))),S=B.map((a,h)=>a.reduce((x,y)=>x+y,0)+p[B0+h]),D=[...Array(24)].map((_,v)=>r.y.map((y,h)=>lev2(p[W2+v*12+h],y)));
  return {...r,ctx,n,l,A,B,S,D,bias:h=>p[B0+h],rest:v=>p[C0+v]}}
// places of all nodes. k: 0 words, 1 steel rods, 2 rows, 3 words again
export function places(W,H,n,foot=0,bars=1){const ph=W<480,top=ph?20:30,h=H-top-foot,q=ph?10:14,qr=ph?9.5:12.5,xw=ph?68:106,bw=ph?20:48,d0=Math.min(ph?27:34,h/n),y0=top+(h-d0*n)/2,x1=W*(ph?.43:.42),x2=W*(ph?.60:.61),x3=W*(ph?.745:.765),g=ph?12:22,d1=Math.min((h-g)/8,ph?36:50),yy=top+(h-d1*8-g)/2,d2=h/12,d3=h/24;
  return {ph,top,h,q,qr,xw,bw,xs:xw+(ph?5:8),xo:bars?xw+bw+(ph?10:16):xw+(ph?10:14),x1,x2,x3,w:j=>y0+(j+.5)*d0,u:i=>yy+(i+.5)*d1+(i>3?g:0),r:k=>top+(k+.5)*d2,v:k=>top+(k+.5)*d3,d0,d1,d2,d3,R1:ph?6.5:10,R2:ph?6:8.5,xl:W}}
// a bundle of lines. list: [x,y,X,Y,value], k: pixels of width per unit, g: how far they have grown
const bundle=(list,k,g,cl,max=6)=>{let a='';for(const [x,y,X,Y,v,c] of list){const t=Math.min(max,Math.abs(v)*k);if(t<.12)continue;a+=`<path d="M${r1(x)} ${r1(y)}L${r1(mix(x,X,g))} ${r1(mix(y,Y,g))}" class="${c||(v>0?cl[0]:cl[1])}" stroke-width="${t.toFixed(1)}"/>`}return a};
const CARD=E=>{const X=E.T.E,e=X[Math.random()*X.length|0];return {ctx:e.ctx,t:e.t}};

export const calc={tv:[620,470,96,20,524,374],small(){this.s.st=4},id:'calc',g:'guess',n:'From the card to the scores',q:'How are the scores worked out?',env:'now',view:{m:'bench',v:'rods'},
  lead:'This is the whole calculation for one card, from left to right, and every line in it is one multiplication. Go through it step by step, or tap a circle or a word to see how it adds up.',
  h1(W){return 430},
  init(){const s=this.s;if(!s.card){s.card=this.E.card;s.st=0}s.F=forward(this.E,s.card.ctx);s.g=1;s.pick=null;s.big=[1,2,3,4].map(k=>this.max(k))},
  max(k){const F=this.s.F,m=k===2?F.A.flat():k===3?F.B.flat():k===4?F.D.flat():F.a;return Math.max(.05,...m.map(Math.abs))},
  to(n){const s=this.s;s.pick=null;if(n>s.st){s.st=n;this.anim(.9,k=>{s.g=sm(k)})}else{s.st=n;s.g=1}},
  ctl(){const s=this.s;return [s.st<4?{t:'btn',l:'Next step',main:1,fn:()=>this.to(s.st+1)}:{t:'btn',l:'Another card',main:1,fn:()=>{s.card=CARD(this.E);this.init();s.st=0;this.to(4)}},s.st>0?{t:'btn',l:'Back',fn:()=>this.to(s.st-1)}:{t:'btn',l:'Another card',fn:()=>{s.card=CARD(this.E);this.init()}},{t:'link',l:s.st<4?'All steps at once':'From the start',fn:()=>this.to(s.st<4?4:0)}]},
  near(x,y,far){const s=this.s,g=this.g;if(!g)return null;const f=Math.min(far,18);if(s.st>=2)for(let i=0;i<8;i++)if(Math.hypot(x-g.x1,y-g.u(i))<f)return 'u'+i;if(s.st>=3)for(let k=0;k<12;k++)if(Math.hypot(x-g.x2,y-g.r(k))<f)return 'r'+k;if(s.st>=4&&x>g.x3-8){const k=Math.floor((y-g.top)/g.d3);if(k>=0&&k<24)return 'v'+k}if(s.st>=1&&x<g.xo)for(let j=0;j<s.F.n;j++)if(Math.abs(y-g.w(j))<g.d0/2)return 'w'+j;return null},
  grab(h){const s=this.s;s.pick=s.pick===h?null:h;return false},
  draw(){const {W,H,s}=this,F=s.F,g=this.g=places(W,H,F.n),{ph}=g,st=s.st,now=k=>st===k?s.g:st>k?1:0,o=[],pk=s.pick;let a='',b='';
    const faint=k=>pk?.1:st===k?.85:.22,top=argmax(F.a),best=argmax(F.L);
    // captions
    const cap=(x,t,an,on)=>T(x,ph?11:14,t,(on?'ti':'ti')+(ph?' xs':''),an);a+=cap(0,'the card');if(st>1)a+=cap(g.x1,ph?'8 rods':'8 steel rods','m');if(st>2)a+=cap(g.x2,'12 rows','m');if(st>3)a+=cap(W,ph?'24 words':'the 24 words','e');
    // lines
    const K=ph?4:6;if(st>1){const A=[];F.A.forEach((r,j)=>r.forEach((v,i)=>A.push([g.xo,g.w(j),g.x1-g.R1,g.u(i),v])));for(let i=0;i<4;i++)A.push([g.xo,g.w(F.n-1),g.x1-g.R1,g.u(4+i),F.u[4+i]]);b+=G(bundle(A,K/s.big[1],now(2),['lp','lm']),`opacity="${faint(2)}"`)}
    if(st>2){const A=[];F.B.forEach((r,h)=>r.forEach((v,i)=>A.push([g.x1+g.R1,g.u(i),g.x2-g.R2,g.r(h),v])));b+=G(bundle(A,K/s.big[2],now(3),['lp','lm']),`opacity="${faint(3)}"`)}
    if(st>3){const A=[];F.D.forEach((r,v)=>r.forEach((x,h)=>A.push([g.x2+g.R2,g.r(h),g.x3-4,g.v(v),x])));b+=G(bundle(A,K*.5/s.big[3],now(4),['lp','lm']),`opacity="${pk?.07:.3}"`);if(!pk)b+=bundle(A.slice(best*12,best*12+12),K/s.big[3],now(4),['lp','lm'])}
    if(pk){const A=[],k=+pk.slice(1);if(pk[0]==='u'){if(k<4)F.A.forEach((r,j)=>A.push([g.xo,g.w(j),g.x1-g.R1,g.u(k),r[k]]));else A.push([g.xo,g.w(F.n-1),g.x1-g.R1,g.u(k),F.u[k]]);b+=bundle(A,K/s.big[1],1,['lp','lm'])}
      else if(pk[0]==='r'){F.B[k].forEach((v,i)=>A.push([g.x1+g.R1,g.u(i),g.x2-g.R2,g.r(k),v]));b+=bundle(A,K/s.big[2],1,['lp','lm'])}else if(pk[0]==='v'){F.D[k].forEach((v,h)=>A.push([g.x2+g.R2,g.r(h),g.x3-4,g.v(k),v]));b+=bundle(A,K/s.big[3],1,['lp','lm'])}
      else if(st>1){F.A[k].forEach((v,i)=>A.push([g.xo,g.w(k),g.x1-g.R1,g.u(i),v]));b+=bundle(A,K/s.big[1],1,['lp','lm'])}}
    // the words of the card with their weights
    let c='';F.ctx.forEach((v,j)=>{const y=g.w(j);c+=tile(g.xw,y,v,Math.min(g.q,g.d0*.52),{a:'e',c:j===F.n-1?'gd':'dim'});if(st>0)c+=R(g.xs,y-4,g.bw,8,'wl',1)+R(g.xs,y-4,g.bw*Math.min(1,F.a[j]/Math.max(1,s.big[0]))*now(1),8,j===top?'ru':'dt0',1)});
    // nodes: brass raised, blue lowered, the deeper the colour the larger the movement
    const node=(x,y,q,v,m,id)=>C(x,y,q,'nd0')+C(x,y,q-1.2,v>0?'ndp':'ndm',`opacity="${clamp(Math.abs(v)/m,0,1).toFixed(2)}"`)+(pk===id?C(x,y,q+3,'out','stroke-width="2"'):'');
    if(st>1){const e=now(2)>.8?1:0;for(let i=0;i<8;i++)c+=G(node(g.x1,g.u(i),g.R1,F.u[i],1.2,'u'+i)+(ph?'':T(g.x1,g.u(i)+g.R1+12.5,num(F.u[i]),'xs t2','m')),`opacity="${e}" data-h="u${i}"`);if(!ph&&st===2){const X=g.x1+40,br=(i,k)=>P(`M${g.x1+24} ${g.u(i)-6}h6V${g.u(k)+6}h-6`,'l1');c+=br(0,3)+br(4,7)+T(X,(g.u(0)+g.u(3))/2-4,'added up from all words,','ti')+T(X,(g.u(0)+g.u(3))/2+13,'each word times its weight','ti')+T(X,(g.u(4)+g.u(7))/2-4,'straight from','ti')+T(X,(g.u(4)+g.u(7))/2+13,'the newest word','ti')}}
    if(st>2){const e=now(3)>.8?1:0;for(let h=0;h<12;h++)c+=G(node(g.x2,g.r(h),g.R2,F.y[h],.8,'r'+h)+(ph||st>3?'':T(g.x2+g.R2+7,g.r(h)+4.5,F.y[h]<.005?'0':num(F.y[h]),F.y[h]<.005?'xs t2':'xs b')),`opacity="${e}" data-h="r${h}"`)}
    if(st>3){const e=now(4)>.8?1:0,wt=ph?56:80,X=g.x3+wt,ww=W-X-(ph?0:38);let d='';for(let v=0;v<24;v++){const y=g.v(v),on=v===best;d+=`<g data-h="v${v}">`+R(g.x3-4,y-g.d3/2,W-g.x3+4,g.d3,'pt','','opacity="0"')+T(g.x3,y+4.3,V[v],'nw'+(on?' gn':''),'s',`style="font-size:${g.qr}px"`)+R(X,y-3.5,ww,7,'wl',1)+R(X,y-3.5,ww*F.chance[v],7,on?'gn':'dt0',1)+(ph||F.chance[v]<.0995?'':T(W,y+4.3,pct(F.chance[v]),'xs b','e'))+(pk==='v'+v?R(g.x3-5,y-g.d3/2+.5,W-g.x3+5,g.d3-1,'out',2):'')+'</g>'}c+=G(d,`opacity="${e}"`)}
    // what the colours mean
    if(st>1&&st<4&&!ph)c+=L(W-118,H-30,W-94,H-30,'lp','stroke-width="3"')+T(W-88,H-26,'pushes up','t2 xs')+L(W-118,H-12,W-94,H-12,'lm','stroke-width="3"')+T(W-88,H-8,'lets down','t2 xs');
    return [a,b,c]},
  say(){const s=this.s,F=s.F,pk=s.pick,E=this.E;if(pk){const k=+pk.slice(1),sum=(a,nm)=>a.map((v,i)=>[v,i]).filter(e=>Math.abs(e[0])>=.005).sort((x,y)=>Math.abs(y[0])-Math.abs(x[0])).slice(0,3).map(e=>`${num(e[0])} ${nm(e[1])}`).join(', ');
      if(pk[0]==='w')return `<p>${w(F.ctx[k]).replace(/^t/,'T')} has a weight of ${F.a[k].toFixed(2)}. Its four numbers get multiplied by that before they’re added to the first four rods.</p>`;
      if(pk[0]==='u')return k<4?`<p>Rod ${k+1} adds up one number from each word, multiplied by that word’s weight. The biggest parts are ${sum(F.A.map(r=>r[k]),j=>'from '+w(F.ctx[j]))}. All together that makes <b>${num(F.u[k])}</b>.</p>`:`<p>Rod ${k+1} moves by one of the numbers of the newest word, ${w(F.l)}. That’s <b>${num(F.u[k])}</b>.</p>`;
      if(pk[0]==='r')return `<p>Row ${k+1} adds up eight products. The biggest are ${sum(F.B[k],i=>'from rod '+(i+1))}. With ${num(F.bias(k))} from its dial, that comes to ${num(F.S[k])}. ${F.y[k]>0?`Half of it, <b>${F.y[k].toFixed(2)}</b>, goes on to the next step.`:'That’s below zero, so the row passes nothing on.'}</p>`;
      return `<p>The score of ${w(k)} starts at ${num(F.rest(k))}, and twelve products get added to that. The biggest are ${sum(F.D[k],h=>'from row '+(h+1))}. That makes a score of <b>${num(F.L[k])}</b> and a chance of ${pct(F.chance[k])}.</p>`}
    const t=argmax(F.a),b=argmax(F.L);return '<p>'+[`The card has ${plural(F.n,'word')} on it, and the model has to find the one that comes next. The newest word is ${w(F.l)}.`,
      `First, the newest word (${w(F.l)}) gets compared with every word on the card. The longer the bar, the more that word matters. Here ${w(F.ctx[t])} matters most, with a weight of ${F.a[t].toFixed(2)}. This comparison is called attention.`,
      `Now eight steel rods move. The first four add up numbers from all the words on the card, each multiplied by its word’s weight. The other four get their numbers straight from the newest word.`,
      `Each of the twelve rows multiplies the eight movements by eight numbers of its own and adds up the results. If the sum is above zero, half of it goes on to the next step. If not, the row passes nothing on. Here ${F.y.filter(y=>y>0).length} of the 12 rows ${F.y.filter(y=>y>0).length===1?'has':'have'} something to pass on.`,
      `Each of the 24 words has twelve numbers of its own, one for each row. The rows get multiplied by those and added up, and that’s the word’s score. Here ${w(b)} has the highest score and gets a chance of ${pct(F.chance[b])}.`][s.st]+'</p>'},
  note(){return this.s.st===4?'GPT-3, a forerunner of ChatGPT, goes through steps like these 96 times for each word, with 175 billion numbers instead of 732.':''}};

/* ------------------------------------------------------------------ the same lines from right to left */
export const back={tv:[620,540,96,20,524,374],small(){this.s.st=4},id:'back',g:'train',n:'Working backwards',q:'How does it find the corrections?',env:'now',view:{m:'bench',v:'bank'},
  lead:'After a guess, the corrections are worked out backwards, starting at the end of the calculation and ending up at the words on the card.',
  h1(W){return 456},
  init(){const s=this.s,E=this.E;if(!s.card){s.card=E.card;s.st=0}s.F=forward(E,s.card.ctx);s.G=E.T.pull(s.card.ctx,s.card.t);const N=E.T.single;s.L=Array.from(N.gL.subarray(0,24));s.y=Array.from(N.gy.subarray(0,12));s.u=Array.from(N.gu.subarray(0,8));s.g=1;s.loss=-Math.log(Math.max(1e-9,s.F.chance[s.card.t]))},
  to(n){const s=this.s;if(n>s.st){s.st=n;this.anim(.9,k=>{s.g=sm(k)})}else{s.st=n;s.g=1}},
  ctl(){const s=this.s,o=()=>{let c,k=0;do{c=CARD(this.E);k++}while(k<60&&this.E.read(c.ctx,c.t).loss<.05);s.card=c;this.init()};return [s.st<4?{t:'btn',l:'Next step',main:1,fn:()=>this.to(s.st+1)}:{t:'btn',l:'Another card',main:1,fn:()=>{o();s.st=0;this.to(4)}},s.st>0?{t:'btn',l:'Back',fn:()=>this.to(s.st-1)}:{t:'btn',l:'Another card',fn:o},{t:'link',l:s.st<4?'All steps at once':'From the start',fn:()=>this.to(s.st<4?4:0)}]},
  draw(){const {W,H,s}=this,F=s.F,ph=W<480,g=places(W,H,F.n,ph?50:58,0),{q}=g,st=s.st,now=k=>st===k?s.g:st>k?1:0,E=this.E,t=s.card.t;let a='',b='',c='';const mx=x=>Math.max(1e-9,...x.map(Math.abs)),mL=mx(s.L),my=mx(s.y),mu=mx(s.u),K=ph?4:6,faint=k=>st===k?.9:.3;
    const cap=(x,tx,an)=>T(x,ph?11:14,tx,'ti'+(ph?' xs':''),an);a+=cap(0,'the card')+cap(g.x1,ph?'8 rods':'8 steel rods','m')+cap(g.x2,'12 rows','m')+cap(W,ph?'24 words':'the 24 words','e');
    if(st>1){const A=[];for(let v=0;v<24;v++)for(let h=0;h<12;h++)A.push([g.x3-4,g.v(v),g.x2+g.R2,g.r(h),-s.G[W2+v*12+h]]);b+=G(bundle(A,K/mx(A.map(e=>e[4])),now(2),['cu','cw']),`opacity="${faint(2)}"`)}
    if(st>2){const A=[];for(let h=0;h<12;h++)for(let i=0;i<8;i++)A.push([g.x2-g.R2,g.r(h),g.x1+g.R1,g.u(i),-s.G[W1+h*8+i]]);b+=G(bundle(A,K/mx(A.map(e=>e[4])),now(3),['cu','cw']),`opacity="${faint(3)}"`)}
    if(st>3){const A=[];for(let j=0;j<F.n;j++)for(let i=0;i<4;i++)A.push([g.x1-g.R1,g.u(i),g.xo-6,g.w(j),-F.a[j]*s.u[i]]);for(let i=4;i<8;i++)A.push([g.x1-g.R1,g.u(i),g.xo-6,g.w(F.n-1),-s.u[i]]);b+=G(bundle(A,K/mx(A.map(e=>e[4])),now(4),['cu','cw']),`opacity="${faint(4)}"`)}
    // the words at the right: what the loss asks of each rod
    for(let v=0;v<24;v++){const y=g.v(v),on=v===t,x=g.x3+(ph?57:82);c+=T(g.x3,y+4.3,V[v],'nw'+(on?' ru':''),'s',`style="font-size:${g.qr}px"`);if(st>0)c+=tri(x+(ph?6:8),y,s.L[v],now(1)*Math.pow(Math.abs(s.L[v])/mL,.5),ph?6.5:9);if(!ph)c+=T(W,y+4.3,pct(F.chance[v]),F.chance[v]<.0995?'xs t2':'xs b','e')}
    for(let h=0;h<12;h++)c+=C(g.x2,g.r(h),g.R2,'nd0')+(st>1&&now(2)>.7?tri(g.x2,g.r(h),s.y[h],Math.pow(Math.abs(s.y[h])/my,.5),g.R2*.95):'');
    for(let i=0;i<8;i++)c+=C(g.x1,g.u(i),g.R1,'nd0')+(st>2&&now(3)>.7?tri(g.x1,g.u(i),s.u[i],Math.pow(Math.abs(s.u[i])/mu,.5),g.R1*.95):'');
    const part=new Set(F.ctx);F.ctx.forEach((v,j)=>{c+=tile(g.xw,g.w(j),v,Math.min(q,g.d0*.52),{a:'e',c:st>3&&now(4)>.7?'hi':j===F.n-1?'gd':'dim'})});
    // how many of the 732 numbers have their correction
    const by=H-(ph?24:26),bh=ph?9:11,k=W/732,done=[0,0,312,420,732][st],pr=st>1?mix([0,0,0,312,420][st],done,s.g):0;c+=R(0,by,W,bh,'wl',2)+R(0,by,pr*k,bh,'ru',2)+L(312*k,by-3,312*k,by+bh+3,'ax')+L(420*k,by-3,420*k,by+bh+3,'ax')+T(0,by-7,`${done} of 732 numbers have their correction`,'b'+(ph?' xs':''));
    if(!ph)c+=T(156*k,by+bh+14,'312 on the second wall','t2 xs','m')+T(366*k,by+bh+14,'108 on the first','t2 xs','m')+T(576*k,by+bh+14,'312 on the tablets','t2 xs','m');else c+=T(156*k,by+bh+13,'312','t2 xs','m')+T(366*k,by+bh+13,'108','t2 xs','m')+T(576*k,by+bh+13,'312','t2 xs','m');
    return [a,b,c]},
  say(){const s=this.s,F=s.F,t=s.card.t,key=`<p class="ky"><svg width="16" height="14" viewBox="0 0 16 14">${tri(8,8,-1,1,7)}</svg> raise <svg width="16" height="14" viewBox="0 0 16 14">${tri(8,6,1,1,7)}</svg> lower</p>`;return '<p>'+[`The model has read the card. The right word is ${w(t)}, and it got a chance of ${pct(F.chance[t])}, so the loss is ${s.loss.toFixed(1)}. Now the training has to find out which numbers to change, and which way.`,
    `At the end of the calculation that’s easy to see. The rod of ${w(t)} should have been higher and all the others lower, above all the ones whose words got a big chance by mistake.`,
    `Each rod hangs on twelve pulleys, one from each row. If a row moved a lot, its pulleys get a big correction, and if it didn’t move, they get none. Adding up all 24 rods also shows whether each row should have moved more or less.`,
    `Then the same thing again, one stage earlier. Once it’s clear which way each row should have moved, that gives the corrections for its eight pulleys and its dial. And all the rows together show which way each of the eight steel rods should have moved.`,
    `The last stage gives the corrections for the tablets of the words on the card. The other words had no part in this guess, so their tablets stay as they are.`][s.st]+'</p>'+(s.st?key:'')},
  note(){return this.s.st===4?'If the model tried out its numbers one at a time, it would have to make this guess again 732 times. Going backwards just once gives all the corrections. The method is called backpropagation, and chat programs are trained with it too.':''}};
