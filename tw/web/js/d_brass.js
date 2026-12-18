// d_brass.js: diagrams about the numbers in brass
import {OFF} from './net.js';
import {takeup} from '../kin/core.js';
import {V,clamp,mix,sm,nounOf,adjOf,wish,pct,num,n0,lo,MARK,w,P,L,R,C,T,G,poly,head,arrow,gauge,tri,tile,wordW,textW,flow,dotsAt,ROWOF,COLOF,BANKOF,nameOf,steps,tabletPath,stepPath,screw,rod,lamps,machine,MW,MH,MM,TH_,argmax,factCtl,plural,grad,lev1,lev2,kindOf,KIND,KSAY} from './dkit.js';
const cap=s=>s.replace(/^./,c=>c.toUpperCase());
/* ------------------------------------------------------------------ screws, plate, place in the machine */
const GRP=[{t:'24 tablets',n:24,rows:13,b:0,on:{carousel:'on',head:'on',rack:'on'}},{t:'first wall',n:9,rows:12,b:1,on:{wall1:'on'}},{t:'second wall',n:24,rows:13,b:2,on:{wall2:'on',rods:'on'}}];
export const plates={tv:[660,470,0,14,644,460],id:'plates',g:'brass',n:'Where the 732 numbers go',q:'Where do the 732 numbers go?',view:{m:'bench',v:'bank'},th:430,
  lead:'Plain screws are for steps on the tablets, blue caps for pulleys, and white caps for dials and rods. Each column gets copied into one brass plate. Tap a column or choose a group to see where its numbers go.',
  h1(W){return 500},
  init(){const s=this.s;if(s.g==null){s.g=0;s.c=nounOf(this.E.fact||0)-0}},
  ctl(){const s=this.s;return [{t:'seg',l:'Group',opts:GRP.map((g,i)=>[i,cap(g.t)]),get:()=>s.g,set:v=>{v=+v;if(v===s.g)return;s.c=v===1?2:s.g===1?nounOf(this.E.fact||0):s.c;s.g=v}},{t:'rng',l:'Column',get:()=>s.c/(GRP[s.g].n-1),set:v=>{s.c=Math.round(v*(GRP[s.g].n-1))},key:d=>{s.c=clamp(s.c+Math.sign(d),0,GRP[s.g].n-1)},out:()=>`${s.c+1} of ${GRP[s.g].n}`}]},
  geo(){const {W,H}=this,ph=W<480,q=ph?W/41.2:Math.min(12.6,(H-40)/41),f=dotsAt(q,ph);return {ph,q,f,my:ph?20:26,x0:ph?0:f.w+48,y1:ph?20+f.h+26:26,y2:ph?20+f.h+170:H-196}},
  near(x,y){const g=this.geo();if(x<-6||x>g.f.w+6||y<g.my-6||y>g.my+g.f.h+6)return null;const i=g.f.at(x,y-g.my,40);return i<0?null:'c'+BANKOF[i]+'.'+COLOF[i]},
  grab(h,x,y){this.drag(h,x,y)},drag(h,x,y){const n=this.near(x,y);if(!n)return;const [b,c]=n.slice(1).split('.').map(Number);this.s.g=b;this.s.c=c},free(){return false},
  draw(){const {W,H,s}=this,g=this.geo(),{ph,q,f,my,x0,y1,y2}=g,p=this.E.p,B=GRP[s.g];let a=T(0,ph?11:15,ph?'1  on the bench: 732 screws':'1  on the bench: 732 screws from above','ti'+(ph?' xs':'')),lo=[1e9,1e9],hi=[-1e9,-1e9];
    for(let i=0;i<732;i++){const [x,y]=f(i),on=BANKOF[i]===s.g,me=on&&COLOF[i]===s.c;if(me){lo=[Math.min(lo[0],x),Math.min(lo[1],y)];hi=[Math.max(hi[0],x),Math.max(hi[1],y)]}a+=C(x,my+y,q*(me?.42:on?.30:.17),!on?'no':i<OFF.W1?'dt0':i<OFF.b||i>=OFF.W2&&i<OFF.c?'bu':'dn_')}
    a+=R(lo[0]-q*.75,my+lo[1]-q*.75,hi[0]-lo[0]+q*1.5,hi[1]-lo[1]+q*1.5,'out',4);
    // the plate
    let b=T(x0,y1-(ph?6:11),s.g?'2  cut in brass: a pulley plate':'2  cut in brass: a tablet','ti'+(ph?' xs':'')),pw=W-x0,ph_=ph?134:y2-y1-40;const cx=x0+pw/2,cy=y1+ph_/2+(ph?2:6);
    if(s.g===0){const k=Math.min((ph_-8)/.262,pw*.8/.21),t=steps(p,s.c);b+=P(tabletPath(cx,cy,k,t.top,t.bot),'bp')+C(cx,cy-.045*k,.012*k,'hole')+tile(cx,cy+.012*k,s.c,ph?15:21,{a:'m'});if(!ph)b+=L(cx-.105*k-16,cy-TH_/2*k,cx+.105*k+16,cy-TH_/2*k,'dr')+L(cx-.105*k-16,cy+TH_/2*k,cx+.105*k+16,cy+TH_/2*k,'dr')}
    else{const n=B.rows,v=s.g===1?(s.c<8?[...Array(12)].map((_,h)=>p[OFF.W1+h*8+s.c]):[...Array(12)].map((_,h)=>p[OFF.b+h])):[...Array(12)].map((_,h)=>p[OFF.W2+s.c*12+h]).concat(p[OFF.c+s.c]),dx=Math.min((pw-30)/n,ph?22:26),u=ph?26:Math.min(52,ph_*.2),X=cx-dx*n/2,y0=cy-(ph?18:ph_*.12),yb=cy+ph_*.42;b+=P(stepPath(v,X,dx,y0,yb,u),'bp')+L(X-12,y0,X+dx*n+12,y0,'dr');v.forEach((e,i)=>{if(dx>19)b+=T(X+(i+.5)*dx,yb-(ph?9:14),i===12?'rod':i+1,'bk xs','m')});if(!ph)b+=T(X+dx*6,yb-32,s.g===1&&s.c===8?'one step for the dial of each row':s.g===1?'one step for each row of the first wall':'one step for each row, the last for the rod','bk xs','m')}
    // the machine
    const k=Math.min(pw/12.95,(H-y2-6)/5.55),mx=x0+(pw-12.9*k)/2,my2=y2+(ph?4:8),A=machine.at(mx,my2,k);b+=T(x0,y2-(ph?5:8),'3  in the machine','ti'+(ph?' xs':''))+machine(mx,my2,k,B.on);
    if(s.g===1){const X=s.c<8?-2.84+.297*s.c:-.52,[u,v]=A(X,4.2),[,w]=A(X,.6);b+=R(u-.14*k,v,.28*k,w-v,'out',3)}if(s.g===2){const [u,v]=A(-.05+.22*s.c,4.55),[,w]=A(0,.6);b+=R(u-.115*k,v,.23*k,w-v,'out',3)}
    return [a,b]},
  say(){const s=this.s;if(s.g===0)return `<p>These 13 screws are for the 13 steps on the tablet of ${w(s.c)}. The cutters make twelve copies, because a word can come up several times in one text.</p><p>The tablets go into the machine. Whenever ${w(s.c)} comes up in the text, one of its tablets goes into the carousel, where the reading head feels its steps.</p>`;
    if(s.g===1)return `<p>${s.c<8?`These twelve screws are for pulleys, so they have blue caps. Steel rod ${s.c+1} of the first wall has one pulley in each of the twelve rows, and these are the ones.`:'These twelve screws are for dials, so they have white caps. The first wall has a dial beside each of its twelve rows, and these are the ones.'} The cutters turn the column into a pulley plate with twelve steps.</p><p>The plate itself doesn’t go into the machine. Pins come down on its steps and push the ${s.c<8?'pulleys to the right spots':'dials to the right settings'}, and after that nobody needs it any more.</p>`;
    return `<p>These screws are for the column of ${w(s.c)} on the second wall. The twelve with blue caps are for its pulleys, one in each row, and the one with a white cap sets how high the rod of ${w(s.c)} stands before anything moves it.</p><p>The pulley plate cut from them doesn’t go into the machine. It’s used just once, to push the pulleys to the right spots.</p>`},
  note:'Of the 732 numbers, 312 set the heights of steps, 384 set how far out the pulleys sit, 12 set the dials, and 24 set how high the rods stand before anything moves them.'};

/* ------------------------------------------------------------------ a number becomes a step */
export const step={tv:[620,470,96,4,524,374],id:'step',g:'brass',n:'A number becomes a step',q:'How does a number become a step?',view:{m:'bench',v:'cutters'},th:420,
  lead:'Each screw sets the height of one cutter, which leaves a step in the edge of a brass plate. Drag the screw up or down.',
  h1(W){return 400},
  init(){const s=this.s;if(s.v==null){s.v=nounOf(this.E.fact||0);s.i=3}this.take()},
  take(){const s=this.s;s.t=steps(this.E.p,s.v);s.x0=s.t.top[s.i]},
  get x(){return this.s.t.top[this.s.i]},
  set x(v){this.s.t.top[this.s.i]=clamp(v,-1,1)},
  ctl(){const s=this.s;return [{t:'rng',l:'Screw',say:'Height of the screw',get:()=>(this.x+1)/2,set:v=>{this.x=v*2-1},key:d=>{this.x+=d*.02},out:()=>num(this.x)},{t:'sel',l:'Tablet of',opts:V.map((t,i)=>[i,t]),get:()=>s.v,set:v=>{s.v=+v;this.take()}},{t:'btn',l:'As it was trained',dis:Math.abs(this.x-s.x0)<.002,fn:()=>{const a=this.x;this.anim(.4,k=>{this.x=mix(a,s.x0,sm(k))})}}]},
  geo(){const {W,H}=this,ph=W<480,u=ph?30:clamp(H*.098,34,58),ay=ph?82:H*.225,sx=ph?46:W*.14,px=W-(ph?16:40),cx=px-(px-sx)*MM/70,k=(ph?262:Math.min(480,W*.7))/.21,K=k*.025,by=ph?H-66:H-Math.max(72,K*1.22);return {ph,u,ay,sx,px,cx,k,by,bx:W-(ph?134:k*.105+62),f:MM/70}},
  near(x,y){const g=this.geo();if(Math.abs(x-g.sx)<34&&Math.abs(y-(g.ay-this.x*g.u))<40)return 's';const K=g.k,j=Math.floor((x-g.bx+.105*K)/(.035*K));if(j>=0&&j<6&&y>g.by-.1*K&&y<g.by+.03*K)return 'p'+j;return null},
  grab(h,x,y){const s=this.s;if(h[0]==='p'){s.i=+h.slice(1);s.x0=steps(this.E.p,s.v).top[s.i];const g=this.geo();this.k0=[y,this.x,-1/(g.k*.025)]}else{const g=this.geo();this.k0=[y,this.x,-1/g.u]}},
  drag(h,x,y){const [a,b,k]=this.k0;this.x=b+(y-a)*k},
  draw(){const {W,H,s}=this,g=this.geo(),{ph,u,ay,sx,px,cx,k,by,bx}=g,x=this.x,K=k*.025,v=s.t.top;let o='';const scx=sx-(ph?24:34);
    o+=T(0,ph?14:16,'On the training bench','ti');
    // the screw with its scale
    for(const e of [-1,0,1])o+=L(scx-4,ay-e*u,scx+4,ay-e*u,'ax')+T(scx-8,ay-e*u+4.5,num(e,0),'t2'+(ph?' xs':''),'e');o+=L(scx,ay-u,scx,ay+u,'ax');
    const yh=ay-x*u,yr=yh-16,yp=ay-16,yc=yp+(yr-yp)*g.f; // the arm turns about its right end, so the cutter moves a third as far as the feeler, in the same direction
    const pl=ph?70:132,ph_=ph?40:clamp(H*.14,52,84),uy=u*g.f,y0=yp+(ph?30:46); // y0: zero line of the plate under the cutter
    o+=T(sx,ay+u+(ph?40:46),'screw','t2','m')+T(cx,y0+ph_+(ph?18:22),'brass plate','t2','m');
    let d='';const stp=pl/6,now=v.map((e,i)=>i===s.i?x:e);const X0=cx-stp*(s.i+.5);
    d+=P(stepPath(now,X0,stp,y0,y0+ph_,uy),'bp');
    d+=screw(sx,ay,x,u,ph?.95:1.2,'gr');
    const ycut=y0-x*uy,R_=ph?10:15;d+=L(sx,yr,px,yp,'sl')+L(sx,yr,px,yp,'sli')+C(sx,yh-8,7,'brn')+L(cx,yc,cx,ycut-R_,'sl')+C(px,yp,6,'brn')+P(`M${px-9} ${yp+16}L${px} ${yp}L${px+9} ${yp+16}Z`,'bkn');
    {let t='';for(let i=0;i<14;i++){const a=i/14*Math.PI*2;t+=L(cx+(R_-3)*Math.cos(a),ycut-R_+(R_-3)*Math.sin(a),cx+(R_+1)*Math.cos(a+.22),ycut-R_+(R_+1)*Math.sin(a+.22),'l1')}d+=C(cx,ycut-R_,R_-2,'stl')+t+C(cx,ycut-R_,2.5,'slt')}
    d+=T(sx+(ph?12:16),yr-(ph?11:13),num(x),'ru b lg')+L(cx+R_+3,ycut-R_-3,X0+6*stp+(ph?4:8),y0-(ph?14:20),'l1')+T(X0+6*stp+(ph?7:12),y0-(ph?10:16),'cutter','t2'+(ph?' xs':''))+(ph?'':T((sx+cx)/2+20,(yr+yc)/2-13,'feeler arm','t2','m'));
    // the finished tablet, with the feelers that read it
    const fl=ph?42:54,top=by-K-fl-8;d+=L(0,top-(ph?26:30),W,top-(ph?26:30),'l2')+T(0,top-(ph?7:6),'In the machine','ti');
    const y=e=>by-K*e,tx=bx;d+=`<clipPath id="dcl"><rect x="0" y="0" width="${W}" height="${H-2}"/></clipPath>`+P(tabletPath(tx,by+(TH_/2)*k,k,now,null,.25),'bp',`clip-path="url(#dcl)"`);
    const gx=tx-.105*k-(ph?16:34),gy=by-fl;d+=L(tx-.105*k-8,by,tx+.105*k+6,by,'dr');if(!ph)d+=T(tx+.105*k+10,by+4,'zero line','ti xs');
    for(let i=0;i<6;i++){const fx=tx+(-.105+.035*(i+.5))*k,fy=y(now[i]),on=i===s.i;d+=L(fx,fy-8,fx,fy-fl,'sl')+L(fx,fy-8,fx,fy-fl,'sli')+C(fx,fy-5.5,5.5,on?'ru':'brn');if(on)d+=L(fx,fy-fl,gx+3,fy-fl,'ms')}
    // the scale beside the marked feeler
    for(const e of[-1,0,1])d+=L(gx-12,gy-K*e,gx-4,gy-K*e,'ax')+(Math.abs(e-x)<(ph?.45:.3)?'':T(gx-16,gy-K*e+4.5,num(e,0),'t2'+(ph?' xs':''),'e'));d+=L(gx-8,gy-K,gx-8,gy+K,'ax')+head(gx-3,gy-K*x,Math.PI,'hdr',9)+T(gx-16,gy-K*x+6,num(x),'ru b lg','e');
    const ix=tx+(-.105+.035*(s.i+.5))*k,iw=.035*k;if(Math.abs(x)>.08)d+=gauge(ix+iw*.32,by,y(x));d+=T(ix,Math.max(by,y(x))+(ph?20:24),`${Math.abs(x*MM).toFixed(1)} mm`,'bk b','m');
    d+=T(tx,H-(ph?8:12),`tablet of ${V[s.v]}`,'bk b','m');
    return [o,d]},
  say(){const x=this.x,m=Math.abs(x*MM);return `<p>The screw is at ${num(x)}. A number of 1 means 25 mm, so this step is ${m.toFixed(1)}&nbsp;mm ${x<-.002?'below':'above'} the zero line.</p><p>In the machine, a feeler comes down on the step and stops at that height. Now the number is a distance that a metal rod has moved, and levers can calculate with distances.</p>`},
  note:'Chat programs get copied too, only without the brass. After training, their numbers go to the computers that do the answering.'};

/* ------------------------------------------------------------------ rounding */
export const round={tv:[600,430,0,20,364,260],small(){this.set(4)},id:'round',g:'brass',n:'How exact must the cuts be?',q:'How exact must the cuts be?',env:'best',view:{m:'bench',v:'cutters'},
  lead:'Suppose the cutters could only stop at certain heights. Use the slider to make the gaps between those heights bigger, and see how many answers still come out right.',
  h1(W){return 262},
  init(){const s=this.s;if(s.r==null){s.r=1;s.v=nounOf(this.E.fact||0)}this.work()},
  work(){const s=this.s,E=this.E,d=s.r/MM;E.probe(p=>{for(let i=0;i<732;i++)p[i]=clamp(Math.round(p[i]/d)*d,-1,1);E.T.measure();s.known=E.T.count();s.bad=Uint8Array.from(E.T.bad)})},
  set(r){this.s.r=r;this.work()},
  ctl(){const s=this.s,F=v=>.1*Math.pow(160,v),I=r=>Math.log(r/.1)/Math.log(160);return [{t:'rng',l:'Gap',get:()=>I(s.r),set:v=>{const r=F(v);this.set(r<1?Math.round(r*10)/10:Math.round(r*4)/4)},out:()=>`${+s.r.toFixed(2)} mm`},{t:'sel',l:'Tablet of',opts:V.map((t,i)=>[i,t]),get:()=>s.v,set:v=>{s.v=+v}}]},
  near(x,y){const g=this.g;if(!g)return null;const c=Math.floor((x-g.lx)/g.lq),r=Math.floor((y-g.ly)/g.lq);return c>=0&&c<7&&r>=0&&r<8?'f'+(r*7+c):null},
  grab(h){const k=+h.slice(1);this.s.v=nounOf(k);return false},
  draw(){const {W,H,s}=this,ph=W<480,d=s.r/MM,p=this.E.p,rd=x=>clamp(Math.round(x/d)*d,-1,1),t=steps(p,s.v),k=Math.min(ph?W*.415/.21:W*.5/.21,(H-(ph?70:120))/.262),cx=.105*k+(ph?12:26),cy=(ph?24:40)+.131*k,K=CUT_*k;let a=T(0,ph?11:15,'one tablet','ti'+(ph?' xs':'')),b='';
    // the heights at which the cutters can stop
    const n=Math.floor(1/d+1e-6);if(d*K>2.6)for(const z of [-1,1])for(let i=-n;i<=n;i++){const y=cy-z*TH_/2*k-i*d*K;a+=L(cx-.105*k-(ph?10:18),y,cx+.105*k+(ph?10:18),y,'l2')}
    a+=P(tabletPath(cx,cy,k,t.top.map(rd),t.bot.map(rd)),'bp')+P(tabletPath(cx,cy,k,t.top,t.bot),'tru')+C(cx,cy-.045*k,.012*k,'hole')+tile(cx,cy+.012*k,s.v,ph?13:20,{a:'m'});
    const fy=cy+.131*k+(ph?16:30);a+=L(cx-.105*k,fy,cx-.105*k+26,fy,'tru')+T(cx-.105*k+34,fy+4.5,'as trained','t2 xs');
    const lq=ph?14.2:Math.min(31,(W-cx-.105*k-150)/7),lx=W-7*lq-(ph?14:8),ly=ph?78:130,g=this.g={lx,ly,lq},z=ph?9.5:13;b+=T(ph?lx-46:lx-62,ph?14:40,`${s.known} of 56`,'b lg')+T(ph?lx-46:lx-62,ph?30:60,'answers are right','ti'+(ph?' xs':''))+lamps(lx,ly,lq,k=>s.bad[k]?0:1);for(let r=0;r<8;r++)b+=T(lx-5,ly+(r+.5)*lq+z*.33,V[9+r],'nw','e',`style="font-size:${z}px"`);for(let c=0;c<7;c++)b+=T(0,0,V[17+c],'nw','s',`style="font-size:${z}px" transform="translate(${lx+(c+.5)*lq+z*.33} ${ly-5}) rotate(-50)"`);
    if(!ph)b+=T(lx-62,ly+8*lq+34,`${2*n+1} possible heights for each step`,'');else b+=T(lx-46,ly+8*lq+22,`${2*n+1} possible heights`,'xs')+T(lx-46,ly+8*lq+38,'for each step','xs');return [a,b]},
  say(){const s=this.s,n=Math.floor(MM/s.r+1e-6);return `<p>With a gap of ${+s.r.toFixed(2)} mm, a number can only have ${2*n+1} different values. ${s.known===56?'All 56 answers still come out right.':s.known>=50?`${s.known} of the 56 answers still come out right.`:s.known>20?`Now just ${s.known} of the 56 answers come out right.`:!s.known?'Now all 56 answers come out wrong.':`Nearly everything is wrong now, and just ${s.known} of the 56 answers ${s.known===1?'comes':'come'} out right.`}</p><p>${s.known===56?'The model doesn’t need very exact numbers.':'Each number is only off by a little, but all those little errors add up.'}</p>`},
  note:'People do this to chat programs too. Their numbers are often rounded after the training so that they take up less memory, which is called quantization.'};

/* ------------------------------------------------------------------ plate, pin, finger, pulley, lever */
export const pulley={tv:[640,520,130,116,476,340],id:'pulley',g:'brass',n:'How a pulley multiplies',q:'How does a pulley multiply?',env:'best',view:{m:'machine',v:'wall1'},
  lead:'A step in the pulley plate sets how far out one pulley sits on its lever. From then on, the lever multiplies by that number. Drag the step, and then move the steel rod.',
  h1(W){return 420},
  init(){const s=this.s;if(s.w==null){const p=this.E.p;s.h=0;s.i=argmax([...Array(8).keys()].map(i=>Math.abs(p[OFF.W1+i])<.85?Math.abs(p[OFF.W1+i]):0));s.w0=s.w=p[OFF.W1+s.i];s.u=.8}},
  ctl(){const s=this.s;return [{t:'rng',l:'Step in the plate',get:()=>(s.w+1)/2,set:v=>{s.w=v*2-1},key:d=>{s.w=clamp(s.w+d*.02,-1,1)},out:()=>num(s.w)},{t:'rng',l:'Steel rod',get:()=>(s.u+1.2)/2.4,set:v=>{s.u=v*2.4-1.2},key:d=>{s.u=clamp(s.u+d*.02,-1.2,1.2)},out:()=>num(s.u)},{t:'btn',l:'Move the rod up and down',fn:()=>{this.anim(3.2,k=>{s.u=1*Math.sin(k*Math.PI*2)},()=>{s.u=.8})}},{t:'link',l:'As it was trained',dis:Math.abs(s.w-s.w0)<.002,fn:()=>{s.w=s.w0}}]},
  geo(){const {W,H}=this,ph=W<480,A=ph?76:138,cx=ph?W*.60:W*.60,cy=ph?268:H*.68;return {ph,A,cx,cy,px:ph?58:104,py:ph?78:H*.17,su:ph?22:34}},
  near(x,y){const g=this.geo(),s=this.s;if(Math.abs(x-g.px)<(g.ph?44:70)&&y>g.py-60&&y<g.py+90)return 's';if(Math.abs(x-(g.cx+g.A))<30&&y>g.cy-110)return 'u';return Math.abs(x-g.cx)<g.A+14&&Math.abs(y-g.cy)<60?'w':null},
  grab(h,x,y){const s=this.s;this.k0=[x,y,s.w,s.u]},
  drag(h,x,y){const s=this.s,g=this.geo(),[a,b,c,d]=this.k0;if(h==='s')s.w=clamp(c-(y-b)/g.su,-1,1);else if(h==='u')s.u=clamp(d-(y-b)/(g.A*.4444),-1.2,1.2);else s.w=clamp(c+(x-a)/g.A,-1,1)},
  draw(){const {W,H,s}=this,g=this.geo(),{ph,A,cx,cy,px,py,su}=g,p=this.E.p,sp=clamp(.04*s.u/.09,-.97,.97),co=Math.sqrt(1-sp*sp),m=lev1(s.w,s.u);let a='',b='';const tl=ph?' xs':'';
    // the plate with its pin
    const n=ph?5:7,dx=ph?18:22,v=[...Array(n)].map((_,i)=>i===(n>>1)?s.w:p[OFF.W1+((i-(n>>1)+12)%12)*8+s.i]),X=px-dx*n/2,y0=py+(ph?8:14);a+=T(0,ph?11:15,'pulley plate','ti'+tl);b+=P(stepPath(v,X,dx,y0,y0+(ph?58:92),su),'bp')+L(X-8,y0,X+dx*n+8,y0,'dr');
    const pinY=y0-s.w*su,dr=[px,py-(ph?42:66)];b+=L(px,pinY-3,px,pinY-(ph?24:34),'sl')+L(px,pinY-3,px,pinY-(ph?24:34),'sli')+C(px,pinY-3,4,'ru');if(!ph)b+=T(px-10,pinY-20,'pin','t2 xs','e');
    // wire, drum with gear, bar with finger: the height of the pin becomes a place along the lever
    const gx=ph?W*.40:W*.345,gy=ph?30:44,gr=ph?13:19,wx=cx+A*s.w,by=gy+gr+4;b+=P(`M${px} ${pinY-(ph?24:34)}V${gy-gr+6}Q${px} ${gy-gr} ${px+6} ${gy-gr}H${gx}`,'cd');
    {let t='';const ro=-s.w*1.9;for(let i=0;i<16;i++){const q=ro+i/16*Math.PI*2;t+=L(gx+(gr-2)*Math.cos(q),gy+(gr-2)*Math.sin(q),gx+(gr+2.5)*Math.cos(q),gy+(gr+2.5)*Math.sin(q),'thr')}b+=C(gx,gy,gr,'brn')+t+L(gx,gy,gx+gr*.7*Math.cos(ro),gy+gr*.7*Math.sin(ro),'slw')+C(gx,gy,3,'slt')}
    const fy=cy-(ph?64:92);b+=R(gx-(ph?24:46),by,wx-gx+(ph?24:46)+6,ph?7:9,'bst',1)+R(wx-(ph?4:5),by,ph?8:10,fy-by,'bst',1)+P(`M${wx-(ph?9:12)} ${fy}h${ph?18:24}l${ph?-4:-5} ${ph?13:17}h${ph?-10:-14}z`,'bkn');b+=T(gx+gr+(ph?8:12),gy-(ph?2:4),'drum and gear','t2'+tl)+T(wx+(ph?8:13),(by+fy)/2+(ph?6:8),'finger','t2'+tl);
    // the lever
    const yl=x=>cy-x*sp*A,xl=x=>cx+x*co*A;for(const e of [-1,-.5,0,.5,1])a+=L(cx+e*A,cy+(ph?44:66),cx+e*A,cy+(ph?49:72),'ax')+(Math.abs(e)===.5?'':T(cx+e*A,cy+(ph?62:88),num(e,0),'t2'+tl,'m'));a+=L(cx-A,cy+(ph?44:66),cx+A,cy+(ph?44:66),'ax')+T(cx,cy+(ph?78:107),'position on the lever','ti'+tl,'m')+L(cx-A-6,cy,cx+A+6,cy,'ds');
    b+=L(wx,cy+(ph?40:60),wx,cy+(ph?44:66),'ms')+head(wx,cy+(ph?44:66),Math.PI/2,'hdr',7);
    b+=L(xl(-1.06),yl(-1.06),xl(1.06),yl(1.06),'lev0')+L(xl(-1.06),yl(-1.06),xl(1.06),yl(1.06),'lev1')+C(cx,cy,ph?4.5:6,'brn')+P(`M${cx-8} ${cy+(ph?18:22)}L${cx} ${cy+3}L${cx+8} ${cy+(ph?18:22)}Z`,'bkn');
    // steel rod at the end of the lever
    const rx=xl(1),ry=yl(1);b+=R(rx-4,ry-(ph?74:118),8,ph?74:118,'stl',2)+C(rx,ry,5,'stl');b+=T(rx+(ph?8:12),ry-(ph?58:96),ph?'rod':'steel rod','t2'+tl)+T(rx+(ph?8:12),ry-(ph?42:76),num(s.u),'b')+(Math.abs(s.u)>.12?arrow(rx+(ph?14:20),ry-(ph?18:30)+Math.sign(s.u)*(ph?12:18),rx+(ph?14:20),ry-(ph?18:30)-Math.sign(s.u)*(ph?12:18),'ar','hd',8):'');
    // the cord: over the moving pulley, under two fixed ones that came along with the finger
    const r=ph?7:10,qx=xl(s.w),qy=yl(s.w),f0=cy+(ph?22:34),x1=wx-2*r,x2=wx+2*r,xe=W-(ph?14:22)-(m)*(ph?22:40),yb=f0+r;b+=P(`M${ph?W*.2:W*.22} ${yb}H${x1}A${r} ${r} 0 0 0 ${x1+r} ${f0}L${qx-r} ${qy}A${r} ${r} 0 0 1 ${qx+r} ${qy}L${x2-r} ${f0}A${r} ${r} 0 0 0 ${x2} ${yb}H${xe}`,'cd')+C(x1,f0,r-1.5,'stl')+C(x2,f0,r-1.5,'stl')+C(qx,qy,r-1,'brn')+C(qx,qy,2,'slt');
    const sx=W-(ph?14:22),ss=ph?22:40;a+=L(sx-1.1*ss,yb+9,sx+.4*ss,yb+9,'ax');b+=head(xe,yb+9,Math.PI/2,'hdr',9)+L(xe,yb-4,xe,yb+4,'ms')+T(Math.min(W,xe+18),yb+(ph?25:28),num(m),'ru b '+(ph?'':'lg'),'e')+(ph?'':T(Math.min(W,xe+18),yb+44,'cord','t2 xs','e'));
    // the product in figures
    b+=T(ph?0:0,H-(ph?30:34),`${num(s.w)} × ${num(s.u)} = `,(ph?'b':'lg b'))+T((ph?0:0)+textW(`${num(s.w)} × ${num(s.u)} = `,ph?14:18,700)+3,H-(ph?30:34),num(m),'ru '+(ph?'b':'lg b'))+T(0,H-(ph?13:13),ph?'position × movement = pull on the cord':'position of the pulley × movement of the rod = pull on the cord','ti'+tl);
    return [a,b]},
  say(){const s=this.s,m=lev1(s.w,s.u);return `<p>The pin stands on the step. A wire, a small drum and a gear pass its height on to the finger, which pushes the pulley to ${num(s.w)} on the lever. That’s only done once, when the machine is put together.</p><p>${Math.abs(s.u)<.03?'As long as the steel rod isn’t moving, the pulley doesn’t pull any cord.':Math.abs(s.w)<.03?'A pulley in the middle of its lever doesn’t move, so the cord stays where it is.':`Now the steel rod tilts the lever by ${num(s.u)}. The further out the pulley sits, the more cord it pulls.${s.w<0?' (Left of the middle, it gives cord back instead.)':''}`}</p>`},
  note(){const s=this.s,m=lev1(s.w,s.u),e=s.w*s.u;return Math.abs(m-e)>.02?`The exact product would be ${num(e)}. The lever swings in an arc, so it’s slightly off, but the training allowed for that.`:'Most of what a language model does is multiply by trained numbers. GPT-3 does it about 175 billion times per word.'}};
const CUT_=.025;
