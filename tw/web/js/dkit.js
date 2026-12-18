// dkit.js: what the diagrams are drawn with. Everything is SVG text at the real size in pixels, so lines stay thin and words stay legible at every width.
// Colours come from the page (index.html, "diagrams"): c = class names.
import {WORDS as V,BANK,TW,TH,CUT} from '../kin/W_geo.js';
import {OFF} from './net.js';
import {takeup} from '../kin/core.js';
export {V};
const r1=x=>Math.round(x*10)/10;
export const clamp=(x,a,b)=>x<a?a:x>b?b:x,mix=(a,b,t)=>a+(b-a)*t,sm=t=>{t=clamp(t,0,1);return t*t*(3-2*t)};
export const nounOf=k=>9+(k/7|0),adjOf=k=>17+k%7;
// a fact written out: question and answer. f: 0 YES, 1 NO, 2 PERHAPS
export const wish=(k,f)=>[0,1,nounOf(k),adjOf(k),2,3,4,5,1,nounOf(k),0,...(f===1?[7]:f===2?[8]:[]),adjOf(k),6];
export const pct=x=>x<.0005?'0%':x<.095?(x*100).toFixed(1)+'%':x>.9995?'100%':x>.995?'over 99%':Math.round(x*100)+'%';
export const num=(x,d=2)=>(x<-.5*10**-d?'−':x>.5*10**-d?'+':'')+Math.abs(x).toFixed(d); // always with its sign
export const n0=x=>Math.round(x).toLocaleString('en-US'),lo=x=>x<.0095?x.toFixed(3):x<.0995?x.toFixed(2):x.toFixed(x<9.95?1:0);
export const MARK={2:'question mark',5:'exclamation mark',6:'full stop'};
export const w=i=>MARK[i]?`the ${MARK[i]}`:`<b class="w">${V[i]}</b>`;
/* ------------------------------------------------------------------ shapes */
export const P=(d,c='ln',x='')=>`<path d="${d}" class="${c}" ${x}/>`;
export const L=(x,y,X,Y,c='ln',o='')=>`<line x1="${r1(x)}" y1="${r1(y)}" x2="${r1(X)}" y2="${r1(Y)}" class="${c}" ${o}/>`;
export const R=(x,y,W,H,c='',q=0,o='')=>`<rect x="${r1(x)}" y="${r1(y)}" width="${r1(Math.max(0,W))}" height="${r1(Math.max(0,H))}" class="${c}"${q?` rx="${q}"`:''} ${o}/>`;
export const C=(x,y,q,c='',o='')=>`<circle cx="${r1(x)}" cy="${r1(y)}" r="${r1(q)}" class="${c}" ${o}/>`;
// text. a: s start, m middle, e end
const AN={m:' text-anchor="middle"',e:' text-anchor="end"'};
export const T=(x,y,s,c='',a='s',o='')=>`<text x="${r1(x)}" y="${r1(y)}" class="${c}"${AN[a]||''} ${o}>${s}</text>`;
export const G=(s,o='')=>`<g ${o}>${s}</g>`;
export const poly=p=>p.map((q,i)=>(i?'L':'M')+r1(q[0])+' '+r1(q[1])).join('');
// an arrow head at (x,y) that points in direction a (radians)
export const head=(x,y,a,c='hd',q=8)=>P(`M${r1(x)} ${r1(y)}L${r1(x-q*Math.cos(a-.42))} ${r1(y-q*Math.sin(a-.42))}L${r1(x-q*Math.cos(a+.42))} ${r1(y-q*Math.sin(a+.42))}Z`,c);
export const arrow=(x,y,X,Y,c='ar',h='hd',q=8)=>{const a=Math.atan2(Y-y,X-x);return L(x,y,X-q*.8*Math.cos(a),Y-q*.8*Math.sin(a),c)+head(X,Y,a,h,q)};
// a measure between two points on a vertical line, with small end strokes
export const gauge=(x,y0,y1,c='ms')=>L(x,y0,x,y1,c)+L(x-4,y0,x+4,y0,c)+L(x-4,y1,x+4,y1,c);
export const DEFS=`<defs>
<linearGradient id="dbr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ecd598"/><stop offset=".5" stop-color="#cfa957"/><stop offset="1" stop-color="#a37c35"/></linearGradient>
<linearGradient id="dbh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8f6a28"/><stop offset=".35" stop-color="#f0d794"/><stop offset=".7" stop-color="#b98d3e"/><stop offset="1" stop-color="#7a5a1e"/></linearGradient>
<linearGradient id="dbv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f6a28"/><stop offset=".35" stop-color="#f0d794"/><stop offset=".7" stop-color="#b98d3e"/><stop offset="1" stop-color="#7a5a1e"/></linearGradient>
<linearGradient id="dst" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#59636b"/><stop offset=".35" stop-color="#e4e9ec"/><stop offset=".7" stop-color="#98a3ab"/><stop offset="1" stop-color="#4a545c"/></linearGradient>
<linearGradient id="dky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbf8ee"/><stop offset="1" stop-color="#e6dcc0"/></linearGradient>
<radialGradient id="dkn" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#fbe9b8"/><stop offset="1" stop-color="#a37a30"/></radialGradient>
<radialGradient id="dlp" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#fff3c4"/><stop offset=".6" stop-color="#eaa63a"/><stop offset="1" stop-color="#a8641a"/></radialGradient>
</defs>`;
/* ------------------------------------------------------------------ words */
let cx=null;const memo=new Map();
// width of a text in the page's lettering. f: css font
export function tw(s,f){const k=f+'|'+s;let v=memo.get(k);if(v==null){cx=cx||document.createElement('canvas').getContext('2d');cx.font=f;v=cx.measureText(s).width;memo.set(k,v)}return v}
export const forget=()=>memo.clear(); // when the lettering has arrived, everything is measured again
const OLD='"AM Old Standard","Old Standard TT",Georgia,serif';
export const textW=(s,q=14,b=400)=>tw(s,`${b} ${q}px ${OLD}`);
export const wordW=(i,q=14)=>textW(V[i],q,700)+V[i].length*q*.035+q*(V[i].length<2?1.15:.95);
// a word on an enamel tile. (x,y): left edge and middle. o.c: class (dim, hi, cov, gone), o.a: 'm' or 'e' to place it by its middle or right edge, o.w: width, o.s: other text
export function tile(x,y,i,q=14,o={}){const W=o.w||wordW(i,q),h=q*1.72,X=o.a==='m'?x-W/2:o.a==='e'?x-W:x;
  return `<g class="tl ${o.c||''}"${o.h?` data-h="${o.h}"`:''}${o.o!=null?` opacity="${o.o}"`:''}>${R(X,y-h/2,W,h,'tb',3)}${T(X+W/2,y+q*.345,o.s??V[i],'tw','m',`style="font-size:${q}px"`)}</g>`}
// words one after another in lines of at most W pixels. Returns [{x,y,w,i,k}] with the left edges and middles, and the height
export function flow(words,W,q=14,gap=5,lead=q*1.72+7,x0=0,y0=0){const o=[];let x=0,y=q*.86+1;words.forEach((i,k)=>{const b=wordW(i,q);if(x>0&&x+b>W){x=0;y+=lead}o.push({x:x0+x,y:y0+y,w:b,i,k});x+=b+gap});o.h=y+q*.86+1;return o}
/* ------------------------------------------------------------------ the 732 numbers as dots, in the order in which their screws stand on the bench */
// three banks: 24 columns of 13, 9 columns of 12, 24 columns of 13. flat: the banks lie side by side instead of behind one another
export const ROWOF=new Uint16Array(732),COLOF=new Uint16Array(732),BANKOF=new Uint8Array(732);
BANK.forEach((B,b)=>{for(let c=0;c<B.n;c++)for(let r=0;r<B.rows;r++){const i=B.par(c,r);BANKOF[i]=b;ROWOF[i]=r;COLOF[i]=c}});
export function dotsAt(q,flat){const gap=q*1.5,f=flat?i=>{const b=BANKOF[i],x=(b>0?13*q+gap:0)+(b>1?12*q+gap:0)+(ROWOF[i]+.5)*q,s=b===1?24/9:1;return [x,(COLOF[i]+.5)*q*s]}:i=>{const b=BANKOF[i],y=(b<1?13*q+gap:0)+(b<2?12*q+gap:0)+(12-ROWOF[i]-(b===1?1:0)+.5)*q-(b===1?0:0),s=b===1?24/9:1;return [(COLOF[i]+.5)*q*s,b===1?13*q+gap+(11-ROWOF[i]+.5)*q:b===2?(12-ROWOF[i]+.5)*q:25*q+2*gap+(12-ROWOF[i]+.5)*q]};
  f.w=flat?38*q+2*gap:24*q;f.h=flat?24*q:38*q+2*gap;f.q=q;
  // the number nearest to a place
  f.at=(x,y,far=q)=>{let b=-1,d=far*far;for(let i=0;i<732;i++){const p=f(i),e=(p[0]-x)**2+(p[1]-y)**2;if(e<d){d=e;b=i}}return b};return f}
// what a number is, in words
export function nameOf(i){if(i<OFF.W1){const v=i<OFF.Q?i>>1:i<OFF.V?(i-OFF.Q)/3|0:i<OFF.R?(i-OFF.V)>>2:(i-OFF.R)>>2;return {part:'tablet',v,say:`a step on the tablet of ${w(v)}`}}
  if(i<OFF.b)return {part:'wall1',h:(i-OFF.W1)>>3,c:(i-OFF.W1)&7,say:`a pulley in row ${((i-OFF.W1)>>3)+1} of the first wall`};
  if(i<OFF.W2)return {part:'wall1',h:i-OFF.b,c:8,say:`the dial of row ${i-OFF.b+1} of the first wall`};
  if(i<OFF.c)return {part:'wall2',v:(i-OFF.W2)/12|0,h:(i-OFF.W2)%12,say:`a pulley for ${w((i-OFF.W2)/12|0)} on the second wall`};
  return {part:'wall2',v:i-OFF.c,h:12,say:`the starting height of the rod of ${w(i-OFF.c)}`}}
/* ------------------------------------------------------------------ brass */
// the 13 numbers of a word: [key 2, value 4] for the upper edge, [query 3, residual 4] for the lower
export const steps=(p,v)=>({top:[0,1,2,3,4,5].map(i=>p[i<2?OFF.K+v*2+i:OFF.V+v*4+i-2]),bot:[0,1,2,3,4,5,6].map(i=>p[i<3?OFF.Q+v*3+i:OFF.R+v*4+i-3])});
// outline of a tablet, k pixels per metre, its middle at (x,y). null: edge not cut yet. Measures as in plates.js
export function tabletPath(x,y,k,top,bot,BH=.25){const o=[],m=(a,b)=>o.push([x+a*k,y-b*k]);if(bot)bot.forEach((e,i)=>{const z=-TH/2+CUT*e;m(-.105+.03*i,z);m(-.075+.03*i,z)});else{m(-.105,-BH/2);m(.105,-BH/2)}
  if(top)for(let i=5;i>=0;i--){const z=TH/2+CUT*top[i];m(-.07+.035*i,z);m(-.105+.035*i,z)}else{m(.105,BH/2);m(-.105,BH/2)}return poly(o)+'Z'}
// a plate with one step for each number along its upper edge: x, width of a step, y of the zero line, y of the lower edge, pixels per unit
export const stepPath=(v,x,dx,y0,yb,u)=>{const o=[[x,yb]];v.forEach((e,i)=>{o.push([x+i*dx,y0-e*u],[x+(i+1)*dx,y0-e*u])});o.push([x+v.length*dx,yb]);return poly(o)+'Z'};
// a screw seen from the side: its head stands at height v (-1..+1) above y0. u: pixels per unit
export function screw(x,y0,v,u,q=1,c=''){const y=y0-v*u,a=15*q,h=9*q,b=y0+u+12*q;let s=R(x-3.6*q,y,7.2*q,b-y+16*q,'bst');for(let k=0;y+3+k*4*q<b+14*q;k++)s+=L(x-4.4*q,y+5+k*4*q,x+4.4*q,y+2.6+k*4*q,'thr');
  return `<g class="${c}">${s}${P(`M${r1(x-a)} ${r1(y)}v${r1(-h*.55)}q0 ${r1(-h*.6)} ${r1(a*.5)} ${r1(-h*.6)}h${r1(a)}q${r1(a*.5)} 0 ${r1(a*.5)} ${r1(h*.6)}v${r1(h*.55)}z`,'bkn')}${R(x-2*q,y-h*1.15,4*q,h*.5,'slt')}</g>`}
// a rod that carries a word on its plate: foot at yb, top of the rod at y
export function rod(x,y,yb,i,q,o={}){const W=o.w||Math.max(44,wordW(i,q)),h=q*1.75;return `<g class="rd ${o.c||''}"${o.h?` data-h="${o.h}"`:''}>${R(x-5,y+h-2,10,yb-y-h+2,'stl')}${R(x-5,y-5,10,8,'stl',3)}${R(x-W/2,y,W,h,'tb',3)}${T(x,y+h/2+q*.345,V[i],'tw','m',`style="font-size:${q}px"`)}</g>`}
// a lamp board: 8 things by 7 descriptions. on(k): 1 lit, 0 dark, 2 marked
export function lamps(x,y,q,on,o={}){let s='';for(let k=0;k<56;k++){const X=x+(k%7+.5)*q,Y=y+((k/7|0)+.5)*q,a=on(k);s+=C(X,Y,q*.33,a===2?'lmx':a?'lm1':'lm0',o.h?`data-h="${o.h}${k}"`:'')+(o.pick===k?C(X,Y,q*.47,'pk'):'')}return s}
/* ------------------------------------------------------------------ the machine from the front, from its real measures (metres): x -6.45..6.35, z 0..5.45 */
export const MW=12.9,MH=5.5;
// x,y: upper left corner, k: pixels per metre, on: names of the parts that are shown in full
export function machine(x,y,k,on={},o={}){const X=a=>x+(a+6.5)*k,Y=z=>y+(MH-z)*k,c=n=>'m '+(on[n]||''),box=(a,b,z0,z1,cl,q=2)=>R(X(a),Y(z1),(b-a)*k,(z1-z0)*k,cl,q);let s='';const g=(n,t)=>{s+=`<g class="${c(n)}" data-h="m:${n}">${t}</g>`};
  s+=L(X(-6.5),Y(0),X(6.4),Y(0),'m0')+box(-3.12,-.36,.45,4.55,'m1')+box(-.30,5.28,.45,4.55,'m1')+L(X(5.45),Y(0),X(5.45),Y(4.7),'m0')+C(X(5.8),Y(1.35),.42*k,'m1')+C(X(5.8),Y(.72),.2*k,'m1');
  {let t='';for(let i=0;i<16;i++){const a=i/16*Math.PI*2,xx=-5.3+.82*Math.cos(a),zz=1.08+.22*Math.sin(a);t+=R(X(xx)-.07*k,Y(zz+.13),.14*k,.26*k,'mp')}g('carousel',`<ellipse cx="${r1(X(-5.3))}" cy="${r1(Y(.92))}" rx="${r1(.98*k)}" ry="${r1(.27*k)}" class="m1"/>`+t)}
  g('head',box(-4.75,-4.37,1.38,1.86,'mf')+[0,1,2,3,4,5].map(i=>L(X(-4.70+i*.056),Y(1.38),X(-4.70+i*.056),Y(1.22),'m0')).join(''));
  g('match',box(-3.98,-3.28,1.12,1.72,'mf')+box(-3.98,-3.28,.22,.82,'mf'));
  {let t='';for(let h=0;h<12;h++){t+=L(X(-3.0),Y(.85+.27*h),X(-.55),Y(.85+.27*h),'m0');for(let i=0;i<8;i++)t+=C(X(-2.84+.297*i+.045*Math.sin(h*2.3+i*1.7)),Y(.85+.27*h),Math.max(1.2,.045*k),'mp');t+=C(X(-.52),Y(.88+.27*h),Math.max(1.5,.085*k),'mp')}g('wall1',t)}
  {let t='';for(let v=0;v<24;v++){t+=L(X(-.05+.22*v),Y(.7),X(-.05+.22*v),Y(4.05),'m0');for(let h=0;h<12;h++)t+=C(X(-.05+.22*v+.02),Y(.80+.27*h+.04*Math.sin(h*1.9+v*2.1)),Math.max(1,.036*k),'mp')}g('wall2',t)}
  {let t='';for(let v=0;v<24;v++)t+=R(X(-.05+.22*v)-.085*k,Y(4.33+.05*Math.sin(v*2.7)),.17*k,.1*k,'mk');g('rods',t)}
  {let t=box(-.22,5.2,5.2,5.27,'m1');for(let v=0;v<24;v++)t+=R(X(-.05+.22*v)-.085*k,Y(5.08),.17*k,.22*k,'mp');g('rack',t)}
  g('chain',P(`M${r1(X(5.1))} ${r1(Y(4.68))}H${r1(X(-4.3))}Q${r1(X(-4.52))} ${r1(Y(4.68))} ${r1(X(-4.52))} ${r1(Y(4.46))}V${r1(Y(1.9))}`,'mc'));
  {let t=box(.0,4.96,.16,.58,'mf');for(let i=0;i<24;i++)t+=C(X(.42+(i%12)*.375),Y(i<12?.45:.28),Math.max(1.3,.06*k),'mk');g('keys',t)}
  return s+(o.over||'')}
machine.at=(x,y,k)=>(a,z)=>[x+(a+6.5)*k,y+(MH-z)*k];
/* ------------------------------------------------------------------ what several diagrams share */
export const MM=25,TH_=TH; // millimetres of a step for a number of 1; height of a tablet between its two zero lines
export const argmax=a=>{let b=0;for(let i=1;i<a.length;i++)if(a[i]>a[b])b=i;return b};
export const factCtl=(z,f)=>({t:'fact',get:()=>z.s.k,set:k=>{z.s.k=k;f?f():z.init(1)}});
export const plural=(n,a,b=a+'s')=>`${n0(n)} ${n===1?a:b}`;
// a small triangle that points up (raise, red) or down (lower, white), as on the drums of the bench. m: size 0..1
export const tri=(x,y,g,m,q=9)=>{const k=q*(.35+.65*clamp(m,0,1)),u=g<0?1:-1;return P(`M${r1(x)} ${r1(y-k*u)}L${r1(x+k*.92)} ${r1(y+k*.72*u)}L${r1(x-k*.92)} ${r1(y+k*.72*u)}Z`,g<0?'up':'dn_')};
// the corrections for all cards together, in a trainer of our own
export function grad(Z){if(Z.X)Z.X.step(0,.9,1000,0);else{Z.g.fill(0);Z.net.forward(Z.p,Z.E);Z.net.loss(Z.E,Z.right);Z.net.backward(Z.p,Z.E,Z.g)}return Float32Array.from(Z.g)}
// what one lever of the first and of the second wall adds to its cord: about place of the pulley times movement of the rod
export const lev1=(w,u)=>takeup(w,.04*u,.09,.12)/.08,lev2=(w,y)=>takeup(w,.04*y,.085,.09)/.08;
// what it takes to guess word m of a fact's sentence: 0 habit, 1 copy, 2 the fact
export const KIND=['dt0','bu','ru'],KSAY=['the same in every answer','already in the question','depends on the fact'];
export const kindOf=(f,m)=>m===9?1:m===11?2:m===12&&f>0?1:0;
