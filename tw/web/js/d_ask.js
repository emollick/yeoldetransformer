// d_ask.js: diagrams about the finished machine: tablet, attention, the two walls, the tea
import {OFF,POS} from './net.js';
import {V,clamp,mix,sm,nounOf,adjOf,wish,pct,num,n0,w,P,L,R,C,T,G,poly,head,arrow,gauge,tile,wordW,textW,flow,steps,tabletPath,rod,machine,MW,MH,MM,TH_,argmax,factCtl,plural,lev1,lev2} from './dkit.js';
import {forward} from './d_net.js';
const r1=x=>Math.round(x*10)/10,cap=s=>s.replace(/^./,c=>c.toUpperCase());
// the place in the machine, as a small drawing in a corner
const where=(x,y,k,on,ph)=>machine(x,y,k,on)+(ph?'':T(x,y-5,'in the machine','ti xs'));
// the text up to the word IS: the moment at which a fact has to be known
const upTo=(k,m=11)=>wish(k,0).slice(0,m);

/* ------------------------------------------------------------------ a word in brass */
const PART=[['key',0,2,0],['value',2,6,0],['query',0,3,1],['direct value',3,7,1]];
export const tablet={tv:[560,520,60,90,392,280],id:'tablet',g:'machine',n:'The 13 steps of a tablet',q:'What are the steps of a tablet for?',env:'best',view:{m:'machine',v:'head'},
  lead(){return this.s.map?'On this map, the two key numbers of a word say where it goes. Words that are used in the same spot in a sentence have ended up close together, although nobody told the model which words are alike.':'The machine recognises each word by the 13 steps on its brass tablet. They’re in four groups, and what each group does was decided when the machine was designed. Only the heights came out of the training. Tap a group to see what it’s for.'},
  h1(W){return this.s&&this.s.map?W+4:430},
  init(){const s=this.s;if(s.v==null){s.v=nounOf(this.E.fact||0);s.p=0;s.map=0;s.o=-1}},
  ctl(){const s=this.s;return [{t:'seg',l:'View',opts:[[0,'One tablet'],[1,'All 24 words']],get:()=>s.map,set:v=>{s.map=+v;this.ui.relead();this.ui.size()}},s.map?null:{t:'sel',l:'Tablet of',opts:V.map((t,i)=>[i,t]),get:()=>s.v,set:v=>{s.v=+v}},s.map?null:{t:'sel',l:'Compare with',opts:[[-1,'none'],...V.map((t,i)=>[i,t])],get:()=>s.o,set:v=>{s.o=+v}}]},
  geo(){const {W,H}=this,ph=W<480,k=ph?Math.min(W*.66,232)/.21:Math.min(342,(H-210)*.84)/.21;return {ph,k,cx:ph?W/2:W*.44,cy:ph?H*.5+4:H*.5,K:k*.025}},
  near(x,y){const s=this.s,g=this.geo();if(s.map){let b=null,d=26;for(const q of this.pts||[]){const e=Math.min(Math.hypot(q.x-x,q.y-y),Math.hypot(clamp(x,q.X-q.w/2,q.X+q.w/2)-x,q.Y-y));if(e<d){d=e;b='v'+q.v}}return b}
    const u=(x-g.cx)/g.k+.105;if(u<0||u>.21)return null;if(y<g.cy-.04*g.k)return u<.07?'p0':'p1';if(y>g.cy+.04*g.k)return u<.09?'p2':'p3';return null},
  grab(h){const s=this.s;if(h[0]==='v'){s.v=+h.slice(1)}else s.p=+h.slice(1);return false},
  draw(){return this.s.map?this.all():this.one()},
  one(){const {W,H,s}=this,g=this.geo(),{ph,k,cx,cy,K}=g,t=steps(this.E.p,s.v),[nm,i0,i1,lowr]=PART[s.p],tl=ph?' xs':'';let a='',b='';a+=P(tabletPath(cx,cy,k,t.top,t.bot),'bp')+C(cx,cy-.045*k,.012*k,'hole')+tile(cx,cy+.012*k,s.v,ph?15:22,{a:'m'});
    const z=lw=>cy-(lw?-1:1)*TH_/2*k,dx=lw=>(lw?.03:.035)*k,x0=cx-.105*k;for(const lw of [0,1])a+=L(x0-(ph?8:16),z(lw),x0+.21*k+(ph?8:16),z(lw),'dr');
    if(s.o>=0){const u=steps(this.E.p,s.o);b+=P(tabletPath(cx,cy,k,u.top,u.bot),'tru')}
    // the steps of the chosen group, with their feelers
    const E_=lowr?t.bot:t.top,sg=lowr?1:-1;for(let i=i0;i<i1;i++){const x=x0+(i+.5)*dx(lowr),y=z(lowr)-E_[i]*K;b+=R(x0+i*dx(lowr),lowr?y-(ph?22:30):y,dx(lowr),ph?22:30,'grp')+T(x,y+(lowr?(ph?-7:-10):(ph?14:20)),num(E_[i]).replace(/^([+−])0/,'$1'),'bk b'+(ph?' xs':''),'m')+L(x,y+sg*8,x,y+sg*(ph?34:46),'sl')+L(x,y+sg*8,x,y+sg*(ph?34:46),'sli')+C(x,y+sg*5.5,5,'brn')}
    // the names of the four groups
    PART.forEach(([n,a0,a1,lw],j)=>{const X=x0+a0*dx(lw)+3,X1=x0+a1*dx(lw)-3,y=lw?cy+TH_/2*k+K+(ph?42:56):cy-TH_/2*k-K-(ph?42:56),on=j===s.p,d=lw?-1:1;b+=`<g data-h="p${j}">${P(`M${r1(X)} ${r1(y+d*7)}V${r1(y)}H${r1(X1)}V${r1(y+d*7)}`,on?'ms':'ax')}${T((X+X1)/2,y+(lw?(ph?16:20):-7),n,(on?'ru b':'t2')+(ph?'':' lg'),'m')}</g>`});
    if(!ph)b+=where(W-152,H-74,11.6,lowr||s.p<2?{head:'on',carousel:'on'}:{head:'on'});return [a,b]},
  all(){const {W,H,s}=this,ph=W<480,n=Math.min(W-(ph?34:60),H-(ph?44:50)),x0=ph?34:(W-n)/2+14,y0=8,X=v=>x0+(v+1)/2*n,Y=v=>y0+n-(v+1)/2*n,p=this.E.p,q=ph?10:13;let a=R(x0,y0,n,n,'box');for(const v of [-1,-.5,0,.5,1]){a+=L(X(v),y0,X(v),y0+n,'l2')+L(x0,Y(v),x0+n,Y(v),'l2');if(Number.isInteger(v))a+=T(clamp(X(v),0,W-10),y0+n+17,num(v,0),'t2 xs','m')+T(x0-7,Y(v)+4.5,num(v,0),'t2 xs','e')}
    a+=T(x0+n/2,y0+n+(ph?31:34),'first step of the key','ti'+(ph?' xs':''),'m')+T(0,0,'second step of the key','ti'+(ph?' xs':''),'m',`transform="translate(${x0-(ph?22:32)} ${y0+n/2}) rotate(-90)"`);
    const sig=[W,H,this.E.own].join();if(this.lsig!==sig){this.lsig=sig;const h=q*1.72,lh=h+(ph?3:5),o=V.map((t,v)=>({v,x:X(p[OFF.K+v*2]),y:Y(p[OFF.K+v*2+1]),w:wordW(v,q)})),grp=[...o.keys()],find=i=>grp[i]===i?i:grp[i]=find(grp[i]),done=[],R0=ph?30:46;
      // words whose points lie close together share one block of names on the left and one on the right of them
      for(let i=0;i<24;i++)for(let j=0;j<i;j++)if(Math.hypot(o[i].x-o[j].x,o[i].y-o[j].y)<R0)grp[find(i)]=find(j);const G_={};o.forEach((e,i)=>(G_[find(i)]=G_[find(i)]||[]).push(e));
      const hit=(x,y,w)=>done.some(d=>Math.abs(d.X-x)<(d.w+w)/2+3&&Math.abs(d.Y-y)<h+2);
      for(const g of Object.values(G_).sort((a,b)=>b.length-a.length)){const xs=g.map(e=>e.x),ys=g.map(e=>e.y),l=Math.min(...xs),r=Math.max(...xs),cy=(Math.min(...ys)+Math.max(...ys))/2,mw=Math.max(...g.map(e=>e.w));
        if(g.length<3){for(const e of g){const c=[[e.x,e.y-h*.5-8],[e.x,e.y+h*.5+8],[e.x+e.w/2+10,e.y],[e.x-e.w/2-10,e.y],[e.x,e.y-h*1.6-8],[e.x,e.y+h*1.6+8]].map(([x,y])=>[clamp(x,x0+e.w/2+2,x0+n-e.w/2-2),clamp(y,y0+h/2+2,y0+n-h/2-2)]);const f=c.find(([x,y])=>!hit(x,y,e.w)&&!o.some(d=>Math.abs(d.x-x)<e.w/2+5&&Math.abs(d.y-y)<h/2+5))||c.find(([x,y])=>!hit(x,y,e.w))||c[0];e.X=f[0];e.Y=f[1];e.ax=e.X;done.push(e)}continue}
        const rl=l-x0>mw+26,rr=x0+n-r>mw+26,srt=g.slice().sort((a,b)=>a.x-b.x),half=rl&&rr?Math.ceil(g.length/2):rl?g.length:0;[srt.slice(0,half),srt.slice(half)].forEach((c,side)=>{c.sort((a,b)=>a.y-b.y);if(!c.length)return;const t=clamp(cy-(c.length-1)*lh/2,y0+h/2+3,y0+n-(c.length-1)*lh-h/2-3),lay=(d,up)=>{const xx=side?Math.min(r+(ph?18:34)+d,x0+n-mw-3):Math.max(l-(ph?18:34)-d,x0+mw+3);return c.map((e,i)=>({X:side?xx+e.w/2:xx-e.w/2,Y:clamp(t+up,y0+h/2+3,y0+n-(c.length-1)*lh-h/2-3)+i*lh,ax:xx,w:e.w}))},bad=P_=>P_.filter(e=>hit(e.X,e.Y,e.w)||o.some(d=>Math.abs(d.x-e.X)<e.w/2+5&&Math.abs(d.y-e.Y)<h/2+4)).length;let best=null,bb=1e9;for(let d=0;d<(ph?140:260)&&bb>0;d+=10)for(const up of [0,-lh/2,lh/2,-lh*2,lh*2]){const P_=lay(d,up),k=bad(P_)+d*.002+Math.abs(up)*.001;if(k<bb-(bb<1?0:1e-9)){if(bb>=1||k<bb){best=P_;bb=k}}if(bb<1)break}
          c.forEach((e,i)=>{Object.assign(e,{X:best[i].X,Y:best[i].Y,ax:best[i].ax});done.push(e)})})}
      this.pts=o}
    let b='',c='';for(const e of this.pts){const kd=e.v>8&&e.v<17?'bu':e.v>16?'ru':'dt0';b+=L(e.x,e.y,e.ax,e.Y,'l1','style="opacity:.7"');c+=C(e.x,e.y,ph?4:5.5,kd,'style="stroke:var(--plate);stroke-width:1.2"')+tile(e.X,e.Y,e.v,q,{a:'m',c:e.v===s.v?'hi':''})}
    return [a,b,c]},
  say(){const s=this.s,t=s.v;if(s.map)return `<p class="ky"><svg width="12" height="12"><circle cx="6" cy="6" r="5" class="bu"/></svg> things <svg width="12" height="12"><circle cx="6" cy="6" r="5" class="ru"/></svg> descriptions <svg width="12" height="12"><circle cx="6" cy="6" r="5" class="dt0"/></svg> all others</p><p>Words with nearly the same key get nearly the same attention, so some of what the model learns about one of them also works for the others.</p>`;
    return '<p>'+[`<b>Key.</b> These two steps get compared with the query of the newest word. The smaller the difference, the more ${w(t)} matters. Every tablet in the carousel gets compared like this.`,
      `<b>Value.</b> These four numbers are what ${w(t)} contributes. They’re multiplied by the weight that came out of the comparison and added up on the first four steel rods, together with the values of the other words.`,
      `<b>Query.</b> These three steps are only read when ${w(t)} is the newest word. The first two get compared with the key of every word in the text, and the third with where that word is in the text.`,
      `<b>Direct value.</b> These four steps are only read when ${w(t)} is the newest word. They don’t get compared with anything and go straight to the other four steel rods.`][s.p]+(s.o>=0?` The dashed line is the tablet of ${w(s.o)}.`:'')+'</p>'},
  note(){return this.s.map?'Chat programs have thousands of numbers for each word, and there too, words that are used in similar ways end up with similar numbers.':'Key, query and value are the usual technical terms, in chat programs too. What’s called the direct value here is known as a residual connection.'}};

/* ------------------------------------------------------------------ which words count */
export const attention={tv:[696,586,236,30,350,250],id:'attention',g:'machine',n:'Which words matter',q:'Which words matter, and how much?',env:'best',view:{m:'machine',v:'match'},
  lead:'Before each guess, the newest word gets compared with every word in the text, and that gives each of them a weight. Tap a word to see how it compares, or move along with the slider.',
  h1(W){return 478},
  init(){const s=this.s;if(s.k==null)s.k=this.E.fact||0;s.q=wish(s.k,this.E.facts[s.k]);s.m=clamp(s.m||11,1,s.q.length-1);this.calc(1)},
  calc(re){const s=this.s,p=this.E.p;s.ctx=s.q.slice(0,s.m);s.l=s.ctx[s.m-1];s.r=this.E.read(s.ctx,-1);if(re||s.j>=s.m||s.j==null)s.j=argmax(s.r.a);s.Q=[0,1,2].map(i=>p[OFF.Q+s.l*3+i])},
  key(j){const s=this.s,p=this.E.p,v=s.ctx[j];return [p[OFF.K+v*2],p[OFF.K+v*2+1],POS[j]]},
  ctl(){const s=this.s,n=s.q.length-1;return [factCtl(this),{t:'rng',l:'Newest word',get:()=>(s.m-1)/(n-1),set:v=>{s.m=1+Math.round(v*(n-1));this.calc(1)},key:d=>{s.m=clamp(s.m+Math.sign(d),1,n);this.calc(1)},out:()=>V[s.l]}]},
  near(x,y){for(const f of this.F||[])if(x>f.x-4&&x<f.x+f.w+4&&Math.abs(y-f.y)<(this.W<480?10:26)&&f.k<this.s.m)return 'w'+f.k;return null},
  grab(h){this.s.j=+h.slice(1);return false},
  draw(){const {W,H,s}=this,ph=W<480,A=s.r.a,mx=Math.max(1,...A),key=this.key(s.j),tl=ph?' xs':'';let a='',b='';
    let y0;if(ph){const rh=clamp(250/s.q.length,16,19.5),q=10.5;this.F=s.q.map((v,k)=>({x:0,w:W,y:20+(k+.5)*rh,k,i:v}));a+=T(0,11,'the text','ti xs')+T(112,11,'weight','ti xs');for(const f of this.F){const inn=f.k<s.m,c=f.k===s.m-1?'gd':f.k===s.j?'hi':inn?'':'gone';if(f.k===s.j)a+=R(0,f.y-rh/2,W,rh,'sel',3);b+=tile(98,f.y,f.i,Math.min(q,rh*.545),{a:'e',c});if(inn)b+=R(110,f.y-4,W-110-40,8,'wl',1)+R(110,f.y-4,(W-150)*A[f.k]/mx,8,f.k===s.j?'ru':'dt0',1)+T(W,f.y+4,A[f.k].toFixed(2),'xs'+(f.k===s.j?' b':' t2'),'e')}y0=20+s.q.length*rh+18}
    else{const q=[16,15,14,13.2].find(z=>s.q.reduce((t,i)=>t+wordW(i,z)+6,0)<W)||13,F=this.F=flow(s.q,W+9,q,6,30,0,176),N=F[s.m-1],nx=N.x+N.w/2,yt=F[0].y-q*.95;a+=T(0,15,`how much each word matters for the newest one, ${V[s.l]}`,'ti');
      for(const f of F){const inn=f.k<s.m,c=f.k===s.m-1?'gd':f.k===s.j?'hi':inn?'dim':'gone',x=f.x+f.w/2,v=inn?A[f.k]:0;b+=tile(f.x,f.y,f.i,q,{c});if(!inn)continue;const wd=Math.max(.5,v/mx*15);if(f.k!==s.m-1){const h=Math.min(128,26+Math.abs(nx-x)*.26);a+=`<path d="M${r1(nx)} ${r1(yt)}C${r1(nx)} ${r1(yt-h*1.3)} ${r1(x)} ${r1(yt-h*1.3)} ${r1(x)} ${r1(yt)}" class="${f.k===s.j?'cu':'lp'}" stroke-width="${r1(wd)}" opacity="${f.k===s.j?.95:.6}"/>`}else a+=`<path d="M${r1(x-7)} ${r1(yt)}c-9 -24 23 -24 14 0" class="${f.k===s.j?'cu':'lp'}" stroke-width="${r1(wd)}" opacity="${f.k===s.j?.95:.6}"/>`;
        b+=T(x,f.y+q*1.5+6,v.toFixed(2),(f.k===s.j?'ru b':'t2')+' xs','m')}y0=F[0].y+q*1.5+46}
    // the comparison
    const cw=ph?W:W*.55,D=s.Q.map((e,i)=>Math.abs(e-key[i])),S=D[0]+D[1]+D[2],rh=ph?46:Math.min(72,(H-y0-44)/3),sx0=ph?84:112,sx1=cw-(ph?44:60),X=v=>mix(sx0,sx1,(v+1)/2);a+=L(0,y0-(ph?12:20),W,y0-(ph?12:20),'l2');
    [['first step','of the key'],['second step','of the key'],['place','in the text']].forEach(([t,u],i)=>{const y=y0+(i+.5)*rh+(ph?4:10);b+=T(0,y-2,t,tl)+T(0,y+(ph?12:14),u,'t2'+tl)+L(sx0,y,sx1,y,'ax')+L(sx0,y-4,sx0,y+4,'ax')+L(sx1,y-4,sx1,y+4,'ax')+L(X(0),y-3,X(0),y+3,'ax')+L(X(s.Q[i]),y,X(key[i]),y,'cdf')+P(`M${r1(X(s.Q[i]))} ${r1(y-2)}l-6 -11h12z`,'gn')+C(X(key[i]),y,ph?5:6,'brn')+T(cw-(ph?0:6),y+5,D[i].toFixed(2),'ru b'+tl,'e')});
    const yk=y0+3*rh+(ph?16:24);b+=P(`M6 ${yk-1}l-6 -11h12z`,'gn')+T(17,yk,`query of ${V[s.l]}`,'t2 xs')+C((ph?108:130),yk-5,5,'brn')+T((ph?118:141),yk,`key of ${V[s.ctx[s.j]]}`,'t2 xs')+T(cw-(ph?0:6),yk,`${S.toFixed(2)} in all`,'ru b'+tl,'e');
    // from the difference to the weight
    if(!ph){const gx=cw+56,gy=y0+10,gw=W-gx-8,gh=H-gy-50,GX=d=>gx+Math.min(d,2.4)/2.4*gw,GY=v=>gy+gh*(1-v),pt=[];for(let i=0;i<=60;i++)pt.push([GX(i/25),GY(Math.exp(-i/10))]);a+=L(gx,gy,gx,gy+gh,'ax')+L(gx,gy+gh,gx+gw,gy+gh,'ax')+[0,.5,1].map(v=>L(gx,GY(v),gx+gw,GY(v),'l2')+T(gx-6,GY(v)+4.5,v,'t2 xs','e')).join('')+[0,1,2].map(d=>T(GX(d),gy+gh+17,d,'t2 xs','m')).join('')+T(gx+gw/2,gy+gh+34,'total difference','ti','m')+T(gx-18,gy-9,'weight','ti')+P(poly(pt),'cv');const v=Math.exp(-2.5*S);b+=L(GX(S),GY(v),GX(S),gy+gh,'dr')+L(gx,GY(v),GX(S),GY(v),'dr')+C(GX(S),GY(v),8,'brn')+T(GX(S)+12,GY(v)-8,v.toFixed(2),'ru b lg')}
    return [a,b]},
  say(){const s=this.s,v=s.ctx[s.j],a=s.r.a[s.j],k=this.key(s.j),D=s.Q.reduce((t,e,i)=>t+Math.abs(e-k[i]),0),b=argmax(s.r.a);return `<p>${s.m===1?`${cap(w(s.l))} is the only word so far.`:`The newest word is ${w(s.l)}.`} Its query and the key of ${w(v)} are ${D.toFixed(2)} apart, which gives ${w(v)} a weight of <b>${a.toFixed(2)}</b>. ${s.m===1?'':s.j===b?'No other word matters more.':`The word that matters most is ${w(s.ctx[b])}, with ${s.r.a[b].toFixed(2)}.`}</p><p>The four value numbers of each word are multiplied by its weight and added up. That’s how something from far back can reach the newest word.</p>`},
  note:'This is called attention. In the machine, three levers do the comparing and a curved cam turns the difference into a weight. GPT-3 has 96 of these side by side in each of its 96 layers.'};

/* ------------------------------------------------------------------ one row of the first wall */
export const row={tv:[620,470,150,30,470,336],id:'row',g:'machine',n:'One row of the first wall',q:'What does one row of the wall do?',env:'best',view:{m:'machine',v:'wall1'},
  lead:'The eight levers in a row share one cord, which adds up whatever their pulleys pull. Drag a pulley along its lever and see what that does to the sum.',
  h1(W){return 430},
  init(){const s=this.s,p=this.E.p;if(s.k==null)s.k=this.E.fact||0;s.F=forward(this.E,upTo(s.k));if(s.h==null)s.h=argmax(s.F.y);this.take()},
  take(){const s=this.s,p=this.E.p;s.w=Array.from(p.subarray(OFF.W1+s.h*8,OFF.W1+s.h*8+8));s.b=p[OFF.b+s.h];s.w0=s.w.slice()},
  ctl(){const s=this.s,ch=s.w.some((e,i)=>Math.abs(e-s.w0[i])>.002);return [factCtl(this),{t:'rng',l:'Row',get:()=>s.h/11,set:v=>{s.h=Math.round(v*11);this.take()},key:d=>{s.h=clamp(s.h+Math.sign(d),0,11);this.take()},out:()=>`${s.h+1} of 12`},{t:'btn',l:'As it was trained',dis:!ch,fn:()=>{const a=s.w.slice();this.anim(.4,k=>{s.w=a.map((e,i)=>mix(e,s.w0[i],sm(k)))})}}]},
  geo(){const {W,H}=this,ph=W<480,c=W/(ph?9.1:9.35),A=c*.365;return {ph,c,A,x:i=>c*(i+.5)+(ph?0:4),ly:ph?62:86,y0:ph?150:196,y1:H-(ph?64:62)}},
  near(x,y){const g=this.geo(),i=Math.floor((x-(g.ph?0:4))/g.c);return i>=0&&i<8&&Math.abs(y-g.ly)<(g.ph?34:46)?'p'+i:null},
  grab(h,x){const s=this.s;this.k0=[x,s.w[+h.slice(1)]]},drag(h,x){const s=this.s,g=this.geo();s.w[+h.slice(1)]=clamp(this.k0[1]+(x-this.k0[0])/g.A,-1,1)},
  draw(){const {W,H,s}=this,g=this.geo(),{ph,c,A,x,ly,y0,y1}=g,u=s.F.u,m=s.w.map((e,i)=>lev1(e,u[i])),tl=ph?' xs':'';let a='',b='';const cum=[0];m.forEach(e=>cum.push(cum[cum.length-1]+e));cum.push(cum[8]+s.b);const hi=Math.max(1,...cum)+.15,lo=Math.min(-.6,...cum)-.15,Y=v=>mix(y1,y0,(v-lo)/(hi-lo));
    a+=T(0,ph?11:15,ph?'the eight levers, tilted by the rods':'the eight levers, tilted by the eight steel rods','ti'+tl);
    for(let i=0;i<8;i++){const X=x(i),sp=clamp(.04*u[i]/.09,-.97,.97),co=Math.sqrt(1-sp*sp),qx=X+s.w[i]*co*A,qy=ly-s.w[i]*sp*A;b+=`<g class="gr" data-h="p${i}">${R(X-c/2,ly-40,c,80,'pt','','opacity="0"')}${L(X-co*A,ly+sp*A,X+co*A,ly-sp*A,'lev0',ph?'style="stroke-width:4.5"':'')}${L(X-co*A,ly+sp*A,X+co*A,ly-sp*A,'lev1',ph?'style="stroke-width:1.4"':'')}${R(X+co*A-2,ly-sp*A-(ph?20:28),4,ph?20:28,'stl',1)}${C(X,ly,ph?2.5:3.5,'slt')}${C(qx,qy,ph?5:7.5,'brn')}${C(qx,qy,1.6,'slt')}</g>`;
      b+=T(X,ly+(ph?30:42),ph?num(s.w[i],1):num(s.w[i]),(Math.abs(s.w[i]-s.w0[i])>.002?'ru b':'')+' xs','m')+T(X,ly+(ph?45:60),(ph?'':'× ')+num(u[i],ph?1:2),'t2 xs','m')}
    b+=T(x(8),ly+(ph?30:42),num(s.b,ph?1:2),'xs','m')+T(x(8),ly+(ph?45:60),'dial','t2 xs','m')+C(x(8),ly,A*.62,'brn')+L(x(8),ly,x(8)+A*.5*Math.sin(s.b*2.2),ly-A*.5*Math.cos(s.b*2.2),'slw');
    if(!ph)a+=T(W,ly+42,'pulley','ti xs','e')+T(W,ly+60,'rod','ti xs','e');
    // the running sum
    a+=T(0,y0-(ph?10:14),'the sum on the cord, from left to right','ti'+tl)+L(0,Y(0),W,Y(0),'ax')+T(W,Y(0)-5,'0','t2 xs','e');const bw=c*(ph?.62:.56);for(let i=0;i<9;i++){const A0=cum[i],B0=cum[i+1],d=B0-A0,X=x(i);b+=R(X-bw/2,Y(Math.max(A0,B0)),bw,Math.max(1.2,Math.abs(Y(A0)-Y(B0))),d>0?'fp':'fm',1)+(i<8?L(X+bw/2,Y(B0),x(i+1)-bw/2,Y(B0),'l1'):'');const ty=d>0?Y(Math.max(A0,B0))-5:Y(Math.min(A0,B0))+13;b+=T(X,ty,num(d,ph?1:2),'xs','m')}
    const z=cum[9],y=clamp(z/2,0,1.1),X=x(8)+bw/2;b+=L(X,Y(z),W-2,Y(z),'ms');
    b+=T(0,H-(ph?30:26),`sum ${num(z)}`,'b'+(ph?'':' lg'))+arrow(ph?76:104,H-(ph?35:32),ph?98:138,H-(ph?35:32),'ar','hd',8)+T(ph?106:148,H-(ph?30:26),z>0?`half of it goes on: ${y.toFixed(2)}${z/2>1.1?', the limit':''}`:'below zero, so nothing goes on',(z>0?'gn ':'t2 ')+'b'+(ph?'':' lg'));
    if(!ph)b+=where(W-128,H-58,9.8,{wall1:'on'},1);
    return [a,b]},
  say(){const s=this.s,u=s.F.u,m=s.w.map((e,i)=>lev1(e,u[i])),z=m.reduce((x,y)=>x+y,0)+s.b,i=argmax(m.map(Math.abs));return `<p>The text ends with ${w(1)} ${w(nounOf(s.k))} ${w(0)}. In row ${s.h+1}, the strongest pull comes from lever ${i+1}. Its pulley sits at ${num(s.w[i])} and its rod moves by ${num(u[i])}, which makes ${num(m[i])}. With the other levers and the dial, the row comes to ${num(z)}.</p><p>${z>0?'That’s above zero, so the row moves and passes half of it on to the second wall.':'That’s below zero, and a stop keeps the row from moving that way, so it passes nothing on.'}</p>`},
  note:'It may look wasteful to drop everything below zero, but without that rule two walls couldn’t do any more than a single one. The rule is called ReLU, and chat programs use similar ones.'};

/* ------------------------------------------------------------------ twelve pulls make a score */
export const score={tv:[600,430,0,16,560,400],id:'score',g:'machine',n:'Twelve pulls make a score',q:'How does a word get its score?',env:'best',view:{m:'machine',v:'wall2'},
  lead:'On the second wall, twelve pulleys pull on each word’s rod, one per row. The lines show how high the rods are after each row.',
  h1(W){return 410},
  init(){const s=this.s;if(s.k==null)s.k=this.E.fact||0;s.ctx=upTo(s.k);s.F=forward(this.E,s.ctx);s.C=[...Array(24)].map((_,v)=>{const o=[s.F.rest(v)];s.F.D[v].forEach(e=>o.push(o[o.length-1]+e));return o});s.ord=[...Array(24).keys()].sort((a,b)=>s.F.L[b]-s.F.L[a]);s.win=s.ord[0];s.r=s.r??12;s.v=s.ord[1]},
  ctl(){const s=this.s;return [factCtl(this),{t:'rng',l:'Rows added',get:()=>s.r/12,set:v=>{s.r=Math.round(v*12)},key:d=>{s.r=clamp(Math.round(s.r)+Math.sign(d),0,12)},out:()=>n0(s.r)},{t:'btn',l:'Row by row',fn:()=>{this.anim(6,k=>{s.r=12*k},()=>{s.r=12})}},{t:'sel',l:'Compare with',opts:V.map((t,i)=>[i,t]),get:()=>s.v,set:v=>{s.v=+v}}]},
  geo(){const {W,H,s}=this,ph=W<480,all=s.C.flat(),hi=Math.max(...all),lo=Math.max(-2.2,Math.min(...all)),x0=ph?8:14,x1=W-(ph?113:176),y0=ph?24:30,y1=H-(ph?40:48);return {ph,x0,x1,y0,y1,X:r=>mix(x0,x1,r/12),Y:v=>clamp(mix(y1,y0,(v-lo)/(hi-lo)),y0-6,y1+6)}},
  near(x,y){const g=this.geo(),s=this.s;for(const e of this.lab||[])if(x>e.x-4&&Math.abs(y-e.y)<9)return 'v'+e.v;if(x<g.x0||x>g.x1)return null;const r=(x-g.x0)/(g.x1-g.x0)*12,i=Math.min(11,r|0);let b=null,d=12;for(let v=0;v<24;v++){const e=Math.abs(g.Y(mix(s.C[v][i],s.C[v][i+1],r-i))-y);if(e<d){d=e;b=v}}return b==null?null:'v'+b},
  grab(h){const v=+h.slice(1);if(v!==this.s.win)this.s.v=v;return false},
  draw(){const {W,H,s}=this,g=this.geo(),{ph,x0,x1,y0,y1,X,Y}=g,R_=s.r,ri=Math.floor(R_),f=R_-ri,at=v=>ri>=12?s.C[v][12]:mix(s.C[v][ri],s.C[v][ri+1],f),path=v=>{const o=[];for(let i=0;i<=ri;i++)o.push([X(i),Y(s.C[v][i])]);if(f>0)o.push([X(R_),Y(at(v))]);return poly(o)},tl=ph?' xs':'';let a='',b='';
    a+=T(0,ph?11:14,'height of the rods','ti'+tl);for(let i=0;i<=12;i++)a+=L(X(i),y0,X(i),y1,s.F.y[i-1]>.005||!i?'l2':'l2','style="opacity:.8"')+T(X(i),y1+(ph?16:18),i?i:'',(i&&s.F.y[i-1]>.005?'b':'t2')+' xs','m');a+=T(x0-(ph?8:14),y1+(ph?31:38),'start','ti'+tl)+T((x0+x1)/2,y1+(ph?31:38),'rows of the second wall','ti'+tl,'m');
    for(let v=0;v<24;v++)if(v!==s.win&&v!==s.v)a+=P(path(v),'cf');b+=P(path(s.v),'cb')+P(path(s.win),'cv')+C(X(R_),Y(at(s.v)),4.5,'bu')+C(X(R_),Y(at(s.win)),4.5,'ru');
    // names at the right, as many as fit
    const o=[...Array(24).keys()].sort((p,q)=>at(q)-at(p)),lh=ph?14.5:18,lab=this.lab=[];const ch=R_>=12?s.F.chance:null;let last=-1e9;const pick=o.filter((v,i)=>i<(ph?7:9)||v===s.v||v===s.win);for(const v of pick){let y=Math.max(Y(at(v)),last+lh);lab.push({v,y,x:x1+(ph?16:24)});last=y}let over=last-(y1+4);for(let i=lab.length-1;i>=0&&over>0;i--){lab[i].y-=over;if(i&&lab[i].y-lab[i-1].y<lh)over=lh-(lab[i].y-lab[i-1].y);else over=0}
    for(const e of lab){const c=e.v===s.win?'ru':e.v===s.v?'bu':'';b+=L(X(R_)+5,Y(at(e.v)),e.x-4,e.y,'l1','style="opacity:.6"')+T(e.x,e.y+4.5,V[e.v],'nw '+c,'s',`style="font-size:${ph?11:14}px"`)+(ch?T(W,e.y+4.5,pct(ch[e.v]),(c||'t2')+' xs b','e'):'')}
    if(ch)a+=T(W,ph?11:14,'chance','ti'+tl,'e');return [a,b]},
  say(){const s=this.s,D=s.F.D[s.win],E_=s.F.D[s.v],df=D.map((e,i)=>e-E_[i]),b=argmax(df),c=argmax(df.map(e=>-e)),g=s.F.L[s.win]-s.F.L[s.v],rs=s.F.rest(s.win)-s.F.rest(s.v);if(s.r<.5)return '<p>Before any row moves, each rod already stands at a height of its own. That’s the last of the 13 numbers each word has on this wall.</p>';return `<p>After all twelve rows, ${w(s.win)} has the tallest rod, with ${w(s.v)} ${Math.abs(g*8).toFixed(1)}&nbsp;cm below it.${df[b]>.02?` Row ${b+1} does the most to lift ${w(s.win)} above ${w(s.v)}${df[c]<-.05?`, and row ${c+1} works the other way`:''}.`:df[c]<-.05?` Row ${c+1} works the other way.`:''}</p><p>Only rows with a bold number move. The others pass nothing on, so the lines stay level there.</p>`},
  note:'The machine does this for all 24 words at once, and the tallest rod wins. GPT-3 works out 50,257 scores like these for every word.'};

/* ------------------------------------------------------------------ the tea */
const gum=()=>-Math.log(-Math.log(Math.random()*.9999+.00005));
export const tea={tv:[560,470,10,36,420,300],small(){this.ctl()[3].fn()},id:'tea',g:'machine',n:'What the tea does',q:'What does the tea change?',env:'best',view:{m:'machine',v:'tea'},
  lead:'The tea sets how far the rods jog up and down before the tallest one gets picked. Choose a temperature and let the machine pick the next word again and again.',
  h1(W){return 420},
  init(){const s=this.s,E=this.E;if(s.k==null){s.k=E.fact||0;s.T=1}s.ctx=upTo(s.k);s.L=E.read(s.ctx,-1).L;s.ids=s.L.map((x,i)=>[x,i]).sort((a,b)=>b[0]-a[0]).slice(0,this.W<480?5:6).map(e=>e[1]);this.clear()},
  clear(){const s=this.s;s.n=0;s.cnt=new Array(24).fill(0);s.j=new Array(24).fill(0);s.pick=-1},
  ch(){const s=this.s,m=Math.max(...s.L);if(s.T<.004)return s.L.map((x,i)=>i===s.ids[0]?1:0);const q=s.L.map(x=>Math.exp(6*(x-m)/s.T)),S=q.reduce((a,b)=>a+b,0);return q.map(x=>x/S)},
  one(){const s=this.s,j=s.L.map(()=>s.T/6*gum());let b=0;s.L.forEach((x,i)=>{if(x+j[i]>s.L[b]+j[b])b=i});return {j,b}},
  ctl(){const s=this.s;return [factCtl(this),{t:'rng',l:'Tea',get:()=>s.T/2,set:v=>{s.T=v*2;this.clear()},out:()=>s.T<.005?'cold':s.T.toFixed(2)},{t:'btn',l:'Pick once',main:1,fn:()=>{const {j,b}=this.one(),a=s.j.slice();s.pick=-1;this.anim(.8,k=>{const z=(1-k)*2.2;s.j=j.map((e,i)=>mix(a[i],e,sm(k))+(k<1?Math.sin(k*26+i*1.7)*s.T/14*z:0))},()=>{s.j=j;s.pick=b;s.cnt[b]++;s.n++})}},{t:'btn',l:'Pick 100 times',fn:()=>{let k0=0;const go=k=>{const n=Math.round(k*100);while(k0<n){const {j,b}=this.one();s.j=j;s.cnt[b]++;s.n++;s.pick=b;k0++}};this.anim(2.4,go,()=>go(1))}}]},
  draw(){const {W,H,s}=this,ph=W<480,c=this.ch(),n=s.ids.length,x0=ph?4:30,cw=(W-x0*2)/n,top=ph?54:74,bot=ph?H*.56:H*.60,m=s.L[s.ids[0]],u=(bot-top-(ph?34:44))/2.0,q=ph?11:15,Y=v=>clamp(top+(m+.42-v)*u,top-30,bot-24),tl=ph?' xs':'';let a=T(0,ph?11:15,'the tallest rods','ti'+tl),b='';const cx=k=>x0+(k+.5)*cw,amp=s.T/6*1.8;
    // the room in which each rod jogs
    s.ids.forEach((i,k)=>{const X=cx(k);if(s.T>.01)a+=R(X-cw*.36,Y(s.L[i]+amp*1.5),cw*.72,Math.max(2,Y(s.L[i]-amp*.55)-Y(s.L[i]+amp*1.5)),'jog',3);b+=rod(X,Y(s.L[i]+s.j[i]),bot,i,q,{w:Math.min(cw-5,Math.max(wordW(i,q),cw*.66)),c:s.pick===i?'hi':''})});
    const hi=Math.max(...s.ids.map(i=>s.L[i]+s.j[i]));if(s.pick>=0&&s.ids.includes(s.pick))b+=R(x0-4,Y(hi)-(ph?10:13),W-2*x0+8,ph?7:9,'bst',2)+(ph?'':T(W,Y(hi)-20,'the bail stops on the tallest rod','ti xs','e'));
    a+=R(x0-4,bot,W-2*x0+8,6,'stl',2);
    // chance against count
    const y0=bot+(ph?46:54),y1=H-(ph?24:26),bw=cw*(ph?.26:.24),h=y1-y0,mx=1;s.ids.forEach((i,k)=>{const X=cx(k),v=c[i],z=s.n?s.cnt[i]/s.n:0;b+=T(X,bot+(ph?24:28),V[i],'nw','m',`style="font-size:${ph?11:14}px"`)+R(X-bw-2,y0,bw,h,'wl',1)+R(X-bw-2,y1-h*v,bw,h*v,'dt0',1)+R(X+2,y0,bw,h,'wl',1)+R(X+2,y1-h*z,bw,h*z,'ru',1)+T(X-bw/2-2,y1+(ph?14:16),pct(v),'t2 xs','m')+(s.n?T(X+bw/2+2,y1+(ph?14:16),n0(s.cnt[i]),'ru xs b','m'):'')});
    b+=R(ph?0:0,y0-(ph?14:16),10,10,'dt0',1)+T(14,y0-(ph?5:7),'chance','t2 xs')+R(ph?62:70,y0-(ph?14:16),10,10,'ru',1)+T(ph?76:84,y0-(ph?5:7),`picked${s.n?`, in ${plural(s.n,'try','tries')}`:''}`,'t2 xs');
    return [a,b]},
  say(){const s=this.s,c=this.ch(),b=s.ids[0],f=this.E.facts[s.k],ok=wish(s.k,f)[11];return `<p>The text ends with ${upTo(s.k).slice(8).map(w).join(' ')}, and the right word to follow is ${w(ok)}. ${s.T<.005?`The tea is cold, so the rods stand still and the tallest one, ${w(b)}, gets picked every time.`:s.T<.6?`The rods only jog a little, so ${w(b)} gets picked nearly every time.`:`At this temperature, ${w(b)} has a chance of ${pct(c[b])}. ${c[b]<.5?'More often than not, some other rod is on top when the bail comes down.':c[b]<.8?'Quite often, some other rod is on top when the bail comes down.':c[b]<.97?'Now and then some other rod is on top when the bail comes down.':'The other rods are too low to win very often.'}`}</p>${s.n>1?`<p>${w(b)} was picked in ${s.cnt[b]} of ${s.n} tries.</p>`:''}`},
  note:'Chat programs have this setting too, and there it’s also called the temperature. At 0 they give nearly the same answer every time. Turn it up, and you get more variety and more mistakes.'};
