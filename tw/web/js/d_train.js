// d_train.js: diagrams about the training: the loss as a landscape, the nudges, perplexity, what is learned first, and where a fact is kept
import {OFF,Trainer,POS} from './net.js';
import {V,clamp,mix,sm,nounOf,adjOf,wish,pct,num,n0,lo,w,P,L,R,C,T,G,poly,head,arrow,gauge,tri,tile,wordW,textW,flow,dotsAt,nameOf,lamps,argmax,factCtl,plural,grad,kindOf,KIND,KSAY} from './dkit.js';
const {W1,b:B0,W2,c:C0}=OFF,r1=x=>Math.round(x*10)/10;
const cap=s=>s.replace(/^./,c=>c.toUpperCase());
// round steps for the scale of an axis
const ticks=(a,b,n)=>{const d=(b-a)/n,p=10**Math.floor(Math.log10(d)),s=[1,2,5,10].map(k=>k*p).find(k=>k>=d),o=[];for(let x=Math.ceil(a/s-1e-9)*s;x<=b+1e-9;x+=s)o.push(+x.toFixed(10));o.step=s;return o};
// two losses, with as many digits as it takes to tell them apart
const two=(a,b)=>{let d=2;while(d<4&&a.toFixed(d)===b.toFixed(d))d++;return [a.toFixed(d),b.toFixed(d)]};
const dec=s=>s>=1?0:s>=.1?1:s>=.01?2:3;

/* ------------------------------------------------------------------ one number, all others held */
const NS_=81;
export const slope={tv:[600,440,0,14,588,420],id:'slope',g:'train',n:'What one screw does to the loss',q:'What does one screw do to the loss?',env:'now',view:{m:'bench',v:'bank'},
  lead:'The curve shows what would happen to the loss if you turned one screw all the way from −1 to +1 and left the others alone. Tap another dot in the plan to pick a different screw.',
  h1(W){return 452},
  init(){const s=this.s;s.all=s.all||0;s.g={};this.gr();if(s.i==null)s.i=this.most();this.pick(s.i)},
  gr(){const s=this.s,E=this.E;return s.g[s.all]||(s.g[s.all]=s.all?grad(E.T):Float32Array.from(E.T.pull(E.card.ctx,E.card.t)))},
  most(){const g=this.gr();let b=OFF.W1;for(let i=OFF.W1;i<OFF.c;i++)if(Math.abs(this.E.p[i])<.8&&(Math.abs(g[i])>Math.abs(g[b])||Math.abs(this.E.p[b])>=.8))b=i;return b},
  pick(i){const s=this.s,E=this.E;s.i=i;s.x0=s.x=E.p[i];s.c=E.probe(p=>{const o=[];for(let k=0;k<NS_;k++){p[i]=-1+2*k/(NS_-1);o.push(s.all?E.T.measure():E.T.read(E.card.ctx,E.card.t,p).loss)}return o});const a=Math.min(...s.c),b=Math.max(...s.c),d=Math.max(b-a,.02);s.lo=Math.max(0,a-d*.12);s.hi=b+d*.08;s.ar=0},
  at(x){const c=this.s.c,q=clamp((x+1)/2*(NS_-1),0,NS_-1.0001),k=q|0;return mix(c[k],c[k+1],q-k)},
  d(x){return (this.at(Math.min(1,x+.03))-this.at(Math.max(-1,x-.03)))/(Math.min(1,x+.03)-Math.max(-1,x-.03))},
  ctl(){const s=this.s;return [{t:'seg',l:'Loss of',opts:[[0,'This card'],[1,'All 489 cards']],get:()=>s.all,set:v=>{s.all=+v;this.pick(s.i)}},{t:'rng',l:'Screw',say:'Height of the screw',get:()=>(s.x+1)/2,set:v=>{s.x=v*2-1},key:d=>{s.x=clamp(s.x+d*.02,-1,1)},out:()=>num(s.x)},{t:'btn',l:'To the lowest point',fn:()=>{const a=s.x,b=-1+2*argmax(s.c.map(v=>-v))/(NS_-1);this.anim(.8,k=>{s.x=mix(a,b,sm(k))})}},{t:'btn',l:'Another screw',fn:()=>{const g=this.gr(),o=[...g.keys()].sort((a,b)=>Math.abs(g[b])-Math.abs(g[a])).slice(0,60);let i;do i=o[Math.random()*o.length|0];while(i===s.i);this.pick(i)}}]},
  geo(){const {W,H}=this,ph=W<480,q=ph?W/41.2:Math.min(12.6,(H-58)/41),f=dotsAt(q,ph),mx=0,my=ph?20:26,x0=ph?34:f.w+74,x1=W-(ph?6:10),y0=ph?f.h+58:40,y1=H-(ph?38:46),s=this.s;return {ph,q,f,mx,my,x0,x1,y0,y1,x:v=>mix(x0,x1,(v+1)/2),y:l=>mix(y1,y0,(l-s.lo)/(s.hi-s.lo))}},
  near(x,y,far){const g=this.geo();if(x>g.mx-4&&x<g.mx+g.f.w+4&&y>g.my-4&&y<g.my+g.f.h+4){const i=g.f.at(x-g.mx,y-g.my,g.q*1.2);return i<0?null:'n'+i}return x>g.x0-10&&x<g.x1+14&&y>g.y0-20&&y<g.y1+20?'p':null},
  free(x,y){const g=this.geo();return Math.hypot(x-g.x(this.s.x),y-g.y(this.at(this.s.x)))<48},
  grab(h,x,y){if(h[0]==='n'){this.pick(+h.slice(1));return false}this.drag(h,x,y)},
  drag(h,x){const g=this.geo();this.s.x=clamp((x-g.x0)/(g.x1-g.x0)*2-1,-1,1)},
  hover(h){this.s.ov=h&&h[0]==='n'?+h.slice(1):-1},
  draw(){const {W,H,s}=this,g=this.geo(),{ph,q,f,mx,my}=g,G_=this.gr(),m=Math.max(1e-12,...G_.map(Math.abs));let a=T(mx,ph?11:15,ph?'the 732 screws, red: raise, white: lower':'the 732 screws from above','ti'+(ph?' xs':'')),b='';
    for(let i=0;i<732;i++){const [x,y]=f(i),e=Math.pow(Math.abs(G_[i])/m,.42);a+=e<.07?C(mx+x,my+y,q*.13,'no'):C(mx+x,my+y,q*(.16+.30*e),G_[i]<0?'up':'dn_')}
    if(!ph){a+=tri(mx+6,my+f.h+17,-1,.5)+T(mx+17,my+f.h+22,'raise','t2 xs')+tri(mx+66,my+f.h+15,1,.5)+T(mx+77,my+f.h+22,'lower','t2 xs')+C(mx+131,my+f.h+17,2,'no')+T(mx+140,my+f.h+22,'no part in this guess','t2 xs')}
    const [X,Y]=f(s.i);let d=C(mx+X,my+Y,q*.72,'pk');if(s.ov>=0&&s.ov!==s.i){const [x,y]=f(s.ov);d+=C(mx+x,my+y,q*.62,'out')}
    // the curve
    const tk=ticks(s.lo,s.hi,ph?3:5);for(const t of tk){const y=g.y(t);if(y<g.y0-8)continue;b+=L(g.x0,y,g.x1,y,'l2')+T(g.x0-6,y+4.5,t.toFixed(dec(tk.step)),'t2'+(ph?' xs':''),'e')}
    b+=L(g.x0,g.y1,g.x1,g.y1,'ax')+T(g.x0-(ph?30:38),g.y0-(ph?9:16),s.all?'average loss of all 489 cards':'loss of this card','ti'+(ph?' xs':''));for(const v of [-1,-.5,0,.5,1])b+=L(g.x(v),g.y1,g.x(v),g.y1+5,'ax')+T(clamp(g.x(v),0,W-12),g.y1+18,v===0?'0':num(v,Math.abs(v)===.5?1:0),'t2'+(ph?' xs':''),'m');b+=T((g.x0+g.x1)/2,g.y1+(ph?33:38),'height of the screw','ti'+(ph?' xs':''),'m');
    b+=P(poly(s.c.map((l,k)=>[g.x(-1+2*k/(NS_-1)),g.y(l)])),'cv');
    const px=g.x(s.x),py=g.y(this.at(s.x)),k=this.d(s.x),ux=(g.x1-g.x0)/2,uy=(g.y1-g.y0)/(s.hi-s.lo),an=Math.atan2(k*uy,ux),t=ph?38:62,c=Math.cos(an),n=Math.sin(an);
    if(Math.abs(s.x-s.x0)>.01){const x=g.x(s.x0),y=g.y(this.at(s.x0));d+=C(x,y,5,'out')+T(clamp(x,g.x0+30,g.x1-30),y-12,'now','t2 xs','m')}
    d+=L(px-t*c,py+t*n,px+t*c,py-t*n,'ln')+L(px,py,px,g.y1,'dr');
    // the way down
    {const e=k>0?-1:1,y=g.y1-(ph?13:18),x=clamp(px+e*(ph?34:52),g.x0,g.x1);if(Math.abs(k*uy/ux)>.02&&Math.abs(x-px)>14)d+=arrow(px,y,x,y,'arr','hdr',10)}
    d+=C(px,py,8.5,'brn','class="gr"');return [a,b,d]},
  say(){const s=this.s,k=this.d(s.x),nm=nameOf(s.i),l=this.at(s.x),b=argmax(s.c.map(v=>-v)),x=-1+2*b/(NS_-1),dl=k*.1,T_=s.all?'the average loss':'the loss',a=Math.abs(dl);
    return `<p>This screw sets ${nm.say}. It’s at ${num(s.x)}, where ${T_} is ${l.toFixed(a<.005?3:2)}.</p><p>${a<.0004?`The curve is level here, so a small turn wouldn’t change anything.`:(dl>0?s.x<=-.995:s.x>=.995)?`${dl>0?'Lowering':'Raising'} it would bring ${T_} down further, but it’s already as far as it goes.`:`If you ${dl>0?'lowered':'raised'} it by 0.1, ${T_} would go down by about ${a<.00095?a.toFixed(4):a<.0095?a.toFixed(3):a.toFixed(2)}, so the training ${dl>0?'lowers':'raises'} it.`} How steep the curve is at this point is called the gradient.</p>`},
  note(){return this.s.all?'This is the loss the training uses, averaged over all the cards. A correction that helps one card but hurts many others gets cancelled out.':'The lowest point is only the best height as long as the other screws stay put. They all move too, so each nudge is kept small.'}};

/* ------------------------------------------------------------------ two numbers: a landscape */
const NM=37,SZ=360,COL=[[14,66,52],[78,118,78],[183,160,92],[232,211,160],[250,244,226]];
// the pair of screws for which the landscape is easiest to read: a pulley of the first wall and one of the second that hangs on the same row. Neither may stand near a stop.
// In a trained model no screw has a slope left, so there it counts how much the loss grows when a screw is moved a good way off
const pairs=E=>{const p=E.p,ok=i=>Math.abs(p[i])<.82,flat=E.ripe,g=flat?null:grad(E.T),l0=E.T.measure(),o=[],big=[...Array(12).keys()].map(h=>{let m=0;for(let v=0;v<24;v++)m+=Math.abs(p[W2+v*12+h]);return [m,h]}).sort((a,b)=>b[0]-a[0]).slice(0,flat?6:12).map(e=>e[1]),
    cost=i=>!ok(i)?-1:flat?E.probe(q=>{q[i]=p[i]+(p[i]>0?-.4:.4);return E.T.measure()-l0}):Math.abs(g[i]),best=a=>a.map(i=>[cost(i),i]).sort((a,b)=>b[0]-a[0])[0];
  for(const h of big){const a=best([...Array(8).keys()].map(k=>W1+h*8+k)),b=best([...Array(24).keys()].map(k=>W2+k*12+h));if(a[0]>0&&b[0]>0)o.push([a[1],b[1],a[0]*b[0]])}return (o.length?o:[[W1,W2,0]]).sort((a,b)=>b[2]-a[2]).slice(0,6)};
export const nudge={slow:1,tv:[560,420,105,20,420,300],small(){const s=this.s;s.at=[.75,-.7];s.tr=[s.at.slice()];for(let i=0;i<12;i++)this.step()},id:'nudge',g:'train',n:'Downhill in small steps',q:'What does one nudge do?',env:'now',view:{m:'bench',v:'bank'},
  lead:'This map shows the loss for all the heights two screws can have, while the other 730 stay put. The darker the spot, the lower the loss. The ball shows where the two screws are now. Tap the map to put them somewhere else.',
  h1(W){return Math.min(W-46,326)+46},
  init(){const s=this.s;if(!s.ps){s.ps=pairs(this.E);s.k=0;s.size=.45}this.pair(s.k)},
  enter(){if(this.s.done<NM&&!this.new)this.pair(this.s.k)},
  pair(k){const s=this.s,E=this.E,[a,b]=s.ps[k];s.k=k;s.a=a;s.b=b;s.m=new Float32Array(NM*NM);s.done=0;s.url=null;s.no=0;s.at=[E.p[a],E.p[b]];s.tr=[s.at.slice()];
    const job=s.job={},line=j=>E.probe(p=>{p[b]=-1+2*j/(NM-1);for(let i=0;i<NM;i++){p[a]=-1+2*i/(NM-1);s.m[j*NM+i]=E.T.measure()}});
    const run=()=>{if(s.job!==job||this.ui.cur&&this.ui.cur!==this)return;const t=performance.now();do{line(s.done++)}while(s.done<NM&&(this.thumb||performance.now()-t<12));if(s.done<NM&&!this.thumb){if(s.done%6===0){this.paintMap();this.redraw()}setTimeout(run,0);return}this.start();this.paintMap();this.redraw()};run()},
  // a start on high ground, so that there is a way to go
  start(){const s=this.s;let hi=-1;for(const v of s.m)hi=Math.max(hi,v);s.hi=hi;s.lo=Math.min(...s.m)},
  loss(x,y){const s=this.s,E=this.E;return E.probe(p=>{p[s.a]=x;p[s.b]=y;return E.T.measure()})},
  slope(x,y){const e=.01,f=(a,b)=>this.loss(clamp(a,-1,1),clamp(b,-1,1));return [(f(x+e,y)-f(x-e,y))/(2*e),(f(x,y+e)-f(x,y-e))/(2*e)]},
  paintMap(){const s=this.s,n=s.done;if(typeof document==='undefined'||n<2)return;const c=this.cv||(this.cv=document.createElement('canvas'));c.width=c.height=SZ;const x=c.getContext('2d'),I=x.createImageData(SZ,SZ),d=I.data;let a=1e9,b=-1e9;for(let i=0;i<n*NM;i++){a=Math.min(a,s.m[i]);b=Math.max(b,s.m[i])}const bands=14,H_=(t,k)=>{const q=t*(COL.length-1),i=Math.min(COL.length-2,q|0);return mix(COL[i][k],COL[i+1][k],q-i)};
    const cr=(p0,p1,p2,p3,t)=>p1+.5*t*(p2-p0+t*(2*p0-5*p1+4*p2-p3+t*(3*(p1-p2)+p3-p0))),M=(i,j)=>s.m[clamp(j,0,n-1)*NM+clamp(i,0,NM-1)],val=new Float32Array(SZ*SZ);
    for(let py=0;py<SZ;py++){const v=(SZ-1-py)/(SZ-1)*(NM-1),j=Math.min(NM-2,v|0),fy=v-j;for(let px=0;px<SZ;px++){if(v>n-1){val[py*SZ+px]=NaN;continue}const u=px/(SZ-1)*(NM-1),i=Math.min(NM-2,u|0),fx=u-i,r=k=>cr(M(i-1,j+k),M(i,j+k),M(i+1,j+k),M(i+2,j+k),fx);val[py*SZ+px]=Math.pow(clamp((cr(r(-1),r(0),r(1),r(2),fy)-a)/(b-a||1),0,1),.6)*bands}}
    for(let i=0;i<SZ*SZ;i++){const v=val[i];if(v!==v){d[i*4+3]=0;continue}const X=i%SZ,u=val[X<SZ-1?i+1:i-1],o=val[i+SZ<SZ*SZ?i+SZ:i-SZ],gr=Math.max(1e-4,Math.hypot(u-v,(o===o?o:v)-v)),q=Math.round(v),ln=q>0&&q<bands?clamp(1.1-Math.abs(v-q)/gr,0,1)*Math.min(1,.5+.5/(1+gr*6)):0,t=clamp((Math.floor(v)+.35*(v%1))/bands,0,1);for(let k=0;k<3;k++)d[i*4+k]=H_(t,k)*(1-.3*ln);d[i*4+3]=255}
    x.putImageData(I,0,0);s.url=c.toDataURL()},
  step(then){const s=this.s,g=this.slope(...s.at),u=Math.min(1,1.6*this.ref()/(this.eta()*Math.hypot(...g)||1e-9))*this.eta()/this.ref(),a=s.at.slice(),b=[clamp(a[0]-g[0]*u,-1,1),clamp(a[1]-g[1]*u,-1,1)];s.no++;s.tr.push(a.slice());if(s.tr.length>60)s.tr.shift();s.last=[this.loss(...a),this.loss(...b)];this.anim(.35,k=>{const t=sm(k);s.at=[mix(a[0],b[0],t),mix(a[1],b[1],t)];s.tr[s.tr.length-1]=s.at.slice()},then)},
  // the steepest slope on this map
  ref(){const s=this.s;if(s._r&&s._rk===s.k)return s._r;let m=0;for(const [i,j] of [[-.8,-.8],[.8,-.8],[-.8,.8],[.8,.8],[0,0],[.5,0],[-.5,0],[0,.5],[0,-.5]])m=Math.max(m,Math.hypot(...this.slope(i,j)));s._rk=s.k;return s._r=m||1e-6},
  // length of a step where the ground is steepest; elsewhere it is shorter in proportion to the slope
  eta(){return .06*Math.exp(this.s.size*3.9)},
  ctl(){const s=this.s,busy=s.done<NM;return [{t:'btn',l:'One nudge',main:1,dis:busy,fn:()=>this.step()},{t:'btn',l:'Ten nudges',dis:busy,fn:()=>{let n=10;const go=()=>{if(--n>0)this.step(go)};if(this.ui.reduce){while(n-->0)this.step()}else this.step(go)}},{t:'rng',l:'Size of a nudge',get:()=>s.size,set:v=>{s.size=Math.max(.03,v)},out:()=>s.size<.3?'small':s.size<.7?'medium':'large'},{t:'link',l:'Two other screws',fn:()=>this.pair((s.k+1)%s.ps.length)},{t:'link',l:'Back to where they were',dis:busy,fn:()=>{s.at=[this.E.p[s.a],this.E.p[s.b]];s.tr=[s.at.slice()];s.no=0;s.last=null}}]},
  geo(){const {W,H}=this,ph=W<480,n=Math.min(W-(ph?46:60),H-(ph?44:52)),x0=(ph?34:Math.max(48,(W-n)/2-10)),y0=ph?6:8;return {ph,n,x0,y0,x:v=>x0+(v+1)/2*n,y:v=>y0+n-(v+1)/2*n}},
  near(x,y){const g=this.geo();return x>g.x0&&x<g.x0+g.n&&y>g.y0&&y<g.y0+g.n?'m':null},
  free(x,y){const g=this.geo(),a=this.s.at;return Math.hypot(x-g.x(a[0]),y-g.y(a[1]))<42},
  grab(h,x,y){this.drag(h,x,y)},
  drag(h,x,y){const g=this.geo(),s=this.s;s.at=[clamp((x-g.x0)/g.n*2-1,-1,1),clamp(1-(y-g.y0)/g.n*2,-1,1)];s.tr=[s.at.slice()];s.no=0;s.last=null},
  draw(){const {W,H,s}=this,g=this.geo(),{ph,n,x0,y0}=g;
    const img=s.url?`<image x="${x0}" y="${y0}" width="${n}" height="${n}" href="${s.url}" preserveAspectRatio="none"/>`:'';let a=R(x0,y0,n,n,'ax');
    for(const v of [-1,0,1])a+=L(g.x(v),y0+n,g.x(v),y0+n+5,'ax')+T(g.x(v),y0+n+18,num(v,0),'t2 xs','m')+L(x0-5,g.y(v),x0,g.y(v),'ax')+T(x0-8,g.y(v)+4.5,num(v,0),'t2 xs','e');
    a+=T(x0+n/2,y0+n+(ph?33:36),nameOf(s.a).say.replace(/^a /,''),'ti'+(ph?' xs':''),'m')+T(0,0,nameOf(s.b).say.replace(/<\/?b[^>]*>/g,'').replace(/^a /,''),'ti'+(ph?' xs':''),'m',`transform="translate(${x0-(ph?22:30)} ${y0+n/2}) rotate(-90)"`);
    let d='';if(s.done>=NM){d+=P(poly(s.tr.map(p=>[g.x(p[0]),g.y(p[1])])),'trl0')+P(poly(s.tr.map(p=>[g.x(p[0]),g.y(p[1])])),'trl');for(const p of s.tr.slice(0,-1))d+=C(g.x(p[0]),g.y(p[1]),3.2,'brn');const q=this.slope(...s.at),l=Math.hypot(...q)||1e-9,X=g.x(s.at[0]),Y=g.y(s.at[1]),t=Math.min(1,l/(.3*this.ref()))*(ph?34:46);if(t>9&&!this.ui.an)d+=arrow(X,Y,X-q[0]/l*t,Y+q[1]/l*t,'arr','hdr',9);d+=C(X,Y,ph?8:9.5,'brn','style="stroke-width:1.8"')}else d+=T(x0+n/2,y0+n*(1-s.done/NM)/2+4,'working out the map','ti','m');
    return [img,a,d]},
  say(){const s=this.s;if(s.done<NM)return `<p>To draw this map, the page works out the loss of all 489 cards ${n0(NM*NM)} times.</p>`;const l=this.loss(...s.at),q=Math.hypot(...this.slope(...s.at)),flat=q<.02*this.ref();let t='';
    if(s.last){const [a,b]=s.last,[A,B]=two(a,b);t=b>a*1.01?`That last nudge was too big. The ball went right across the valley, and the loss rose from ${A} to ${B}. Try a smaller size.`:flat?`The ground is nearly level here, so another small nudge of these two screws won’t lower the loss any further.`:A===B?'The last nudge hardly changed anything.':`The last nudge brought the loss down from ${A} to ${B}.`}
    else t=flat?'The ground is nearly level here. Tap a lighter spot on the map and let the ball run down from there.':'The arrow points the way the loss falls fastest, and one nudge moves the ball a little in that direction.';
    return `<p>The loss at this spot is <b>${l.toFixed(2)}</b>${s.no?` after ${plural(s.no,'nudge')}`:''}. ${t}</p>`},
  note:'The real training does this with all 732 numbers at once. Nobody can draw a map of that, but it works the same way. Find out which way is down, move a little, and look again. The method is called gradient descent.'};

/* ------------------------------------------------------------------ perplexity as a wheel */
export const wheel={tv:[560,470,100,0,360,257],small(){this.set(1.5)},id:'wheel',g:'train',n:'What perplexity means',q:'What does the perplexity mean?',env:'now',view:{m:'bench',v:'loss'},
  lead:'Think of a wheel of fortune with equal fields, one for each word that still has a chance. The red field is the right word. The model guesses about as well as this wheel.',
  h1(W){return 408},
  init(){const s=this.s;s.l0=Math.max(0,this.E.T.measure());if(s.l==null)s.l=clamp(s.l0,.02,3.9);s.a=s.a||-.35;s.n=0;s.hit=0;s.res=''},
  set(l){const s=this.s;s.l=l;s.n=0;s.hit=0;s.res=''},
  land(){const s=this.s,a=((-Math.PI/2-s.a)%(2*Math.PI)+2*Math.PI)%(2*Math.PI);return a<2*Math.PI/Math.exp(s.l)},
  spin(k,then){const s=this.s,a=s.a,b=a+Math.PI*2*(3+Math.random()*1.2+Math.random()),end=()=>{s.n++;const h=this.land();if(h)s.hit++;s.res=h?'hit':'miss';then&&then()};this.anim(k,t=>{s.a=mix(a,b,1-Math.pow(1-t,3))},end)},
  ctl(){const s=this.s;return [{t:'rng',l:'Loss',get:()=>s.l/4,set:v=>this.set(v*4),out:()=>s.l.toFixed(2)},{t:'btn',l:'Spin',main:1,fn:()=>this.spin(1.5)},{t:'btn',l:'Spin 100 times',fn:()=>{const p=1/Math.exp(s.l);let h=0;for(let i=0;i<100;i++)if(Math.random()<p)h++;const a=s.a;this.anim(1.2,t=>{s.a=a+20*(1-Math.pow(1-t,3))},()=>{s.n+=100;s.hit+=h;s.res='many'})}},{t:'btn',l:'Use this model’s loss',dis:Math.abs(s.l-clamp(s.l0,.02,3.9))<.006,fn:()=>{const a=s.l,b=clamp(s.l0,.02,3.9);this.anim(.8,k=>this.set(mix(a,b,sm(k))))}}]},
  geo(){const {W,H}=this,ph=W<480,q=ph?Math.min(W*.34,122):Math.min(W*.28,(H-196)/2),cx=ph?q+6:W*.5,cy=ph?q+26:q+30,y=H-(ph?62:66);return {ph,q,cx,cy,y,x0:ph?4:10,x1:W-(ph?8:14),X:l=>mix(ph?4:10,W-(ph?8:14),l/4)}},
  near(x,y){const g=this.geo();return y>g.y-28&&y<g.y+34?'p':Math.hypot(x-g.cx,y-g.cy)<g.q?'w':null},
  free(x,y){return y>this.geo().y-30},
  grab(h,x,y){if(h==='w'){this.spin(1.5);return false}this.drag(h,x,y)},
  drag(h,x){if(h!=='p')return;const g=this.geo();this.set(clamp((x-g.x0)/(g.x1-g.x0)*4,0,4))},
  draw(){const {W,H,s}=this,g=this.geo(),{ph,q,cx,cy}=g,n=Math.exp(s.l),f=2*Math.PI/n,sec=(a,b,c,o='')=>{if(b-a>2*Math.PI-1e-4)return C(cx,cy,q,c,o);const l=b-a>Math.PI?1:0;return P(`M${r1(cx)} ${r1(cy)}L${r1(cx+q*Math.cos(a))} ${r1(cy+q*Math.sin(a))}A${r1(q)} ${r1(q)} 0 ${l} 1 ${r1(cx+q*Math.cos(b))} ${r1(cy+q*Math.sin(b))}Z`,c,o)};let o=C(cx,cy,q+7,'bst','style="stroke-width:1.2"')+C(cx,cy,q,'wf0');
    const full=Math.floor(n+1e-6);for(let k=1;k<=full;k++){const a=s.a+k*f,b=Math.min(s.a+2*Math.PI,a+f);if(b-a>.004)o+=sec(a,b,k%2?'wf1':'wf0')}o+=sec(s.a,s.a+Math.min(f,2*Math.PI),'wfr');
    o+=C(cx,cy,ph?7:10,'brn')+P(`M${cx} ${cy-q+8}l-9 -22h18z`,'bkn');
    {const a=s.a+Math.min(f,2*Math.PI)/2,r=q*(n<1.3?.5:.66);if(q*r*f*.01>.3||n<9)o+=T(cx+r*Math.cos(a),cy+r*Math.sin(a)+5,n<4.5?'right word':'right','wh b'+(n>4.5?' xs':''),'m')}
    // what the wheel says
    if(ph)o+=T(cx+q+22,cy-34,'1 in','ti')+T(cx+q+22,cy+8,n<9.95?n.toFixed(1):n0(n),'xx')+T(cx+q+22,cy+32,'perplexity','ti')+(s.n?T(cx+q+22,cy+60,`${s.hit} of ${s.n} right`,'b'):'');
    else o+=T(cx+q+40,cy-18,'a chance of 1 in','ti')+T(cx+q+40,cy+26,n<9.95?n.toFixed(1):n0(n),'xx')+T(cx+q+40,cy+50,'perplexity','ti')+(s.n?T(cx-q-34,cy-4,`${s.hit} of ${s.n}`,'xl','e')+T(cx-q-34,cy+20,s.n===1?'spin hit the red field':'spins hit the red field','ti','e'):'');
    // two scales, one under the other
    const y=g.y;let b=L(g.x0,y,g.x1,y,'ax');for(let l=0;l<=4;l++)b+=L(g.X(l),y-6,g.X(l),y,'ax')+T(g.X(l),y-10,l,'t2','m');for(const k of ph?[1,2,5,10,24,50]:[1,2,3,5,10,20,24,50])b+=L(g.X(Math.log(k)),y,g.X(Math.log(k)),y+6,'ax')+T(g.X(Math.log(k)),y+20,k===20?'':k,k===24?'b':'t2','m');
    b+=T(ph?(s.l0<.7?g.X(.45):0):g.x1,y-(ph?27:30),'loss','ti',ph?'s':'e')+T(ph?0:g.x1,y+(ph?37:40),'perplexity','ti',ph?'s':'e')+T(g.X(Math.log(24)),y+(ph?37:40),W<680?'blind pick':'blind pick from 24 words','t2 xs','m');if(Math.abs(s.l0-s.l)>.05&&s.l0<4)b+=P(`M${g.X(s.l0)} ${y-1}l-5 -9h10z`,'hd')+T(g.X(s.l0),y-26,'now','t2 xs','m');
    const d=`<g class="gr">${L(g.X(s.l),y-18,g.X(s.l),y+12,'ms')}${C(g.X(s.l),y,8.5,'brn')}</g>`;return [o,b,d]},
  say(){const s=this.s,n=Math.exp(s.l),now=Math.abs(s.l-s.l0)<.02;return `<p>${now?`The average loss of this model is ${s.l.toFixed(2)}, which makes`:`A loss of ${s.l.toFixed(2)} makes`} a perplexity of ${n<9.95?n.toFixed(1):n0(n)}. ${n<1.06?'The right word gets nearly the whole wheel.':n>23.2&&n<25?'That’s no better than a blind pick from the machine’s 24 words.':n>25?'That’s worse than a blind pick from the 24 words. It happens when a model is often sure of a wrong word.':`On average, the right word gets a chance of about 1 in ${n<9.95?n.toFixed(1):n0(n)}.`}</p>${s.res==='hit'?'<p>The pointer stopped on the right word.</p>':s.res==='miss'?'<p>The pointer stopped on a wrong word.</p>':''}`},
  note:'To get the perplexity, you raise e (about 2.72) to the power of the loss. Add 0.7 to the loss, and the perplexity doubles. GPT-3 got to 20.5 on old newspaper articles, with 50,257 words and pieces of words to choose from.'};

/* ------------------------------------------------------------------ habits first, facts last */
const LX=k=>Math.log1p(k/12);
export const first={slow:3,tv:[560,470,0,14,560,270],small(){this.s.u=.6;this.look()},id:'first',g:'train',n:'What it learns first',q:'What does it learn first?',env:'now',view:{m:'bench',v:'run'},src(){const v=this.E.visit;return this.s.own?'These are snapshots from your own training, one after every nudge.':this.E.ripe?`The snapshots from ${v.back&&v.held==='first'?'the machine’s own training weren’t kept':'your own training are gone'}, so this is a quick trial training with the same facts.`:'Your model isn’t trained yet, so this is a quick trial training with the facts on the board.'},
  lead:'The lines show how many cards of each kind the model gets right as the training goes on. Move the slider to any moment.',
  h1(W){return 436},
  async hist(){const s=this.s,E=this.E,h=E.visit.hist;if(E.ripe&&h&&h.length>50){s.h=h;s.k0=E.visit.k0||0;s.own=true;return}const U=await Trainer.load('data/trainer.wasm');U.data(E.facts);let i=0,c=E.card,r;do{U.seed(101*++i);U.random();r=U.read(c.ctx,c.t)}while(i<900&&!(r.loss>2.9&&r.loss<3.9&&U.ce>3.3&&U.ce<4.85));const H=[],snap=()=>{const q=new Int16Array(732);for(let i=0;i<732;i++)q[i]=Math.round(U.p[i]*32767);H.push(q)};snap();
    while(!U.done&&H.length<6000){const t=performance.now();do{U.step();snap()}while(!U.done&&H.length<6000&&performance.now()-t<14);await new Promise(r=>setTimeout(r,0))}s.h=H;s.k0=0;s.own=false},
  init(){const s=this.s;s.k=s.k??(this.E.fact||0);s.u=s.u??1;s.d=null;this.wait=this.hist().then(()=>{this.work();this.redraw()})},
  work(){const s=this.s,E=this.E,N=s.h.length-1;s.N=N;s.ks=[];let last=-1;for(let i=0;i<=150;i++){const k=Math.round(12*Math.expm1(i/150*LX(N)));if(k!==last&&k<=N){s.ks.push(k);last=k}}const kd=E.T.E.map(e=>{const m=e.ctx.length;return kindOf(E.facts[e.fact],m)}),tot=[0,0,0];kd.forEach(k=>tot[k]++);
    s.d=E.probe(p=>s.ks.map(k=>{const q=s.h[k];for(let i=0;i<732;i++)p[i]=q[i]/32767;const l=E.T.measure(),r=E.T.right,c=[0,0,0];for(let i=0;i<kd.length;i++)if(r[i])c[kd[i]]++;return [c[0]/tot[0],c[1]/tot[1],c[2]/tot[2],l]}));this.look()},
  look(){const s=this.s;if(!s.d)return;const k=s.now=clamp(Math.round(12*Math.expm1(s.u*LX(s.N))),0,s.N);let j=0;while(j<s.ks.length-1&&s.ks[j+1]<=k)j++;s.j=j;const q=s.h[k],p=new Float32Array(732);for(let i=0;i<732;i++)p[i]=q[i]/32767;s.ans=this.E.T.answer(wish(s.k,0).slice(0,5),p)},
  ctl(){const s=this.s,d=!s.d;return [{t:'rng',l:'After',get:()=>s.u,set:v=>{s.u=v;this.look()},key:e=>{const k=clamp((s.now||0)+e*Math.max(1,Math.round((s.now||0)*.04)),0,s.N);s.u=LX(k)/LX(s.N);this.look()},out:()=>d?'':plural(s.now+s.k0,'nudge')},factCtl(this,()=>this.look()),{t:'btn',l:'From the start',dis:d,fn:()=>{this.anim(7,k=>{s.u=k;this.look()})}}]},
  geo(){const {W,H}=this,ph=W<480,x0=ph?36:50,x1=W-(ph?8:14),y0=ph?22:30,y1=H-(ph?206:214);return {ph,x0,x1,y0,y1,x:k=>mix(x0,x1,LX(k)/LX(this.s.N||860)),y:v=>mix(y1,y0,v)}},
  near(x,y){const g=this.geo();return y>g.y0-16&&y<g.y1+30?'p':null},
  free(x,y){const g=this.geo();return this.s.d&&Math.abs(x-g.x(this.s.now))<40},
  grab(h,x){this.drag(h,x)},
  drag(h,x){const g=this.geo(),s=this.s;s.u=clamp((x-g.x0)/(g.x1-g.x0),0,1);this.look()},
  draw(){const {W,H,s}=this,g=this.geo(),{ph,x0,x1,y0,y1}=g;let a='',b='';for(const v of [0,.25,.5,.75,1])a+=L(x0,g.y(v),x1,g.y(v),v?'l2':'ax')+T(x0-7,g.y(v)+4.5,Math.round(v*100)+'%','t2'+(ph?' xs':''),'e');a+=T(0,ph?11:14,'cards guessed right','ti'+(ph?' xs':''));
    if(!s.d)return [a+T((x0+x1)/2,(y0+y1)/2,'the trial training is running','ti','m')];const k0=s.k0;for(const k of [0,10,30,100,300,1000,3000].filter(k=>k<=s.N))a+=L(g.x(k),y1,g.x(k),y1+5,'ax')+T(g.x(k),y1+19,n0(k),'t2'+(ph?' xs':''),'m');a+=T(x1,y1+(ph?34:37),'nudges','ti'+(ph?' xs':''),'e');
    const col=['cy','cb','cv'];for(const j of [0,1,2])a+=P(poly(s.ks.map((k,i)=>[g.x(k),g.y(s.d[i][j])])),col[j]);
    const X=g.x(s.now),d=s.d[s.j];b+=L(X,y0-8,X,y1,'dr');[0,1,2].forEach(j=>{b+=C(X,g.y(d[j]),5,KIND[j],'style="stroke:var(--plate);stroke-width:1.5"')});b+=`<g class="gr">${C(X,y1,8.5,'brn')}</g>`;
    // the three kinds with their shares
    const ky=y1+(ph?50:62),lh=ph?20:24;KSAY.forEach((t,j)=>{const y=ky+j*lh;b+=R(0,y-10,12,12,KIND[j],2)+T(19,y+1,['words that are the same in every answer','words that are already in the question','the word that depends on the fact'][j],ph?'xs':'')+T(W,y+1,Math.round(d[j]*100)+'%','b','e')});
    // the answer at this moment
    const q=ph?12.5:15,Y=ky+3*lh+(ph?4:8),ok=wish(s.k,this.E.facts[s.k]).slice(5),F=flow(s.ans,W-2,q,ph?4:6,q*1.72+5,1,Y+(ph?10:12));b+=T(0,Y,`its answer after ${plural(s.now+k0,'nudge')}`,'ti'+(ph?' xs':''));const bad=s.ans.findIndex((v,i)=>v!==ok[i]);F.slice(0,10).forEach((f,i)=>{b+=tile(f.x,f.y+(ph?3:5),f.i,q,{c:i===bad?'hi':''})});return [a,b]},
  say(){const s=this.s;if(!s.d)return '';const d=s.d[s.j],no=this.E.facts.filter(f=>f===1).length/56,ok=s.ans.join()===wish(s.k,this.E.facts[s.k]).slice(5).join();return `<p>${s.now===0?'The screws are still at random heights, so nearly every guess is wrong.':d[0]<.6?'The first words it gets right are the ones that every answer has in common.':d[0]>.9&&Math.abs(d[2]-no)<.06&&no>.3?`It sounds like an answer by now, but it says NOT about everything. On the board, ${n0(no*56)} of the 56 facts say NO, so it gets those right without knowing any of them.`:d[0]>.97&&d[2]<.7?'It sounds like an answer by now, and it repeats the words from the question. Most of the facts are still missing.':d[2]>.97?'Now it has the facts right too.':'Most of the common words are right, and the facts are coming in one by one.'} ${ok?'This answer is right.':'The red frame is around the first wrong word.'}</p>`},
  note:'A word that’s the same in every answer is on 56 cards, so it counts 56 times in every nudge. The fact itself is on just one card. Chat programs are also best at whatever their training text repeats most often.'};

/* ------------------------------------------------------------------ where a fact is kept */
export const spread={slow:2,tv:[600,440,0,14,588,420],id:'spread',g:'train',n:'Where a fact is kept',q:'Where in the machine is a fact kept?',env:'best',view:{m:'bench',v:'bank'},
  lead:'Each dot is one of the 732 numbers. This answer can’t do without the red ones. Tap a dot to take its number out (set it to zero).',
  h1(W){return 420},
  init(again){const s=this.s,E=this.E;if(s.k==null)s.k=E.fact||0;if(!s.off)s.off=new Set();if(!s.need){s.need=new Uint8Array(732*56);s.done=0;const job=s.job={},run=()=>{if(s.job!==job)return;const t=performance.now();do{const i=s.done++;E.probe(p=>{p[i]=0;E.T.measure();E.T.count();for(let k=0;k<56;k++)s.need[i*56+k]=E.T.bad[k]})}while(s.done<732&&(this.thumb||performance.now()-t<12));if(s.done<732){this.redraw();setTimeout(run,0)}else{this.look();this.redraw()}};run()}else this.look()},
  look(){const s=this.s,E=this.E;E.probe(p=>{for(const i of s.off)p[i]=0;E.T.measure();s.known=E.T.count();s.bad=Uint8Array.from(E.T.bad);s.ans=E.T.answer(wish(s.k,0).slice(0,5),p)});s.mine=[];s.others=new Set();for(let i=0;i<732;i++)if(s.need[i*56+s.k]){s.mine.push(i);for(let k=0;k<56;k++)if(k!==s.k&&s.need[i*56+k])s.others.add(k)}},
  ctl(){const s=this.s,b=s.done<732;return [factCtl(this,()=>this.look()),{t:'btn',l:'Take out 10 at random',dis:b||s.off.size>700,fn:()=>{let n=0;while(n<10){const i=Math.random()*732|0;if(!s.off.has(i)){s.off.add(i);n++}}this.look()}},{t:'btn',l:'Put them all back',dis:!s.off.size,fn:()=>{s.off.clear();this.look()}}]},
  geo(){const {W,H}=this,ph=W<480,q=ph?W/41.2:Math.min(12.6,(H-58)/41),f=dotsAt(q,ph),lx=ph?58:f.w+(W-f.w-7*Math.min(30,(W-f.w-120)/7))/2+30,lq=ph?14.5:Math.min(30,(W-f.w-120)/7),ly=ph?f.h+74:104;return {ph,q,f,mx:0,my:ph?20:26,lx,ly,lq}},
  near(x,y){const g=this.geo();if(x>-4&&x<g.f.w+4&&y>g.my-4&&y<g.my+g.f.h+4){const i=g.f.at(x,y-g.my,g.q*1.2);return i<0?null:'n'+i}const c=Math.floor((x-g.lx)/g.lq),r=Math.floor((y-g.ly)/g.lq);return c>=0&&c<7&&r>=0&&r<8?'f'+(r*7+c):null},
  grab(h){const s=this.s,i=+h.slice(1);if(s.done<732)return false;if(h[0]==='f')s.k=i;else if(s.off.has(i))s.off.delete(i);else s.off.add(i);this.look();return false},
  draw(){const {W,H,s}=this,g=this.geo(),{ph,q,f,my,lx,ly,lq}=g,mine=new Set(s.mine||[]);let a=T(0,ph?11:15,ph?'the 732 numbers':'the 732 numbers, in the order of their screws','ti'+(ph?' xs':''));
    for(let i=0;i<732;i++){const [x,y]=f(i),m=mine.has(i);a+=s.off.has(i)?C(x,my+y,q*.36,m?'out':'of'):C(x,my+y,m?q*.42:q*.2,m?'up':'no')}
    if(s.done<732)return [a+T(ph?W/2:lx+3.5*lq,ly+40,'trying the numbers one by one','ti','m')];
    if(!ph)a+=C(6,my+f.h+17,5,'up')+T(17,my+f.h+22,'needed for this answer','t2 xs')+C(160,my+f.h+17,4.5,'of')+T(170,my+f.h+22,'taken out','t2 xs');
    let b=T(ph?lx+7*lq+26:lx-62,ph?f.h+38:26,`${s.known} of 56 answers are right`,ph?'b xs':'b lg')+lamps(lx,ly,lq,k=>s.bad[k]?0:1,{pick:s.k});const z=ph?10.5:13;for(let r=0;r<8;r++)b+=T(lx-6,ly+(r+.5)*lq+z*.33,V[9+r],'nw','e',`style="font-size:${z}px"`);for(let c=0;c<7;c++)b+=T(0,0,V[17+c],'nw','s',`style="font-size:${z}px" transform="translate(${lx+(c+.5)*lq+z*.33} ${ly-5}) rotate(${ph?-50:-50})"`);
    const ok=wish(s.k,this.E.facts[s.k]).slice(5),tq=ph?11.5:14,X=ph?lx+7*lq+26:lx-62,Y=ph?f.h+68:ly+8*lq+36,F=flow(s.ans,W-X,tq,ph?4:6,tq*1.72+(ph?4:6),X,Y+8);b+=T(X,Y,'the answer now','ti'+(ph?' xs':''));const bad=s.ans.findIndex((v,i)=>v!==ok[i]);F.forEach((e,i)=>{b+=tile(e.x,e.y+(ph?2:4),e.i,tq,{c:i===bad?'hi':''})});return [a,b]},
  say(){const s=this.s;if(s.done<732)return '';const n=s.mine.length,o=s.off.size,hit=s.mine.filter(i=>s.off.has(i)).length,ok=!s.bad[s.k];
    if(!o)return `<p>${n?`This answer needs ${n} of the 732 numbers. Take out any one of those, and at least one of its words comes out wrong.`:'You can take out any single number, and this answer still comes out right.'} ${s.others.size?`${cap(plural(s.others.size,'other answer'))} ${s.others.size===1?'needs':'need'} some of the same numbers.`:''}</p>`;
    return `<p>${cap(plural(o,'number'))} ${o===1?'is':'are'} out${hit?o===1?', and it’s a red one':`, and ${hit} of them ${hit===1?'is':'are'} red`:''}. This answer is ${ok?'still right':'wrong now'}, and ${s.known} of the 56 are right in all.</p>`},
  note:'You can’t point to one number and say that it holds this fact. Each fact is spread over a lot of numbers, and each number works for a lot of facts. Chat programs are the same, so nobody can simply look up what one of their numbers means.'};
