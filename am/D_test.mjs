// D_test.mjs : exactness checks of station D.   node D_test.mjs [seg]
import {Machine,C,XV,takeup} from './core.js';import {VOC,model} from './frame.mjs';import * as D from './st_D.js';import {G,ZH,ZPV,pitch} from './D_geom.js';import {cordPath} from './u.js';
const V=VOC,m=model(),M=new Machine(m,V),ids=s=>s.split(' ').map(x=>V.indexOf(x));
let bad=0;const chk=(n,v,lim,u='mm')=>{const ok=v<=lim;if(!ok)bad++;console.log((ok?'ok   ':'FAIL ')+n.padEnd(64),v.toFixed(4),u,'(limit',lim+')');};
// 1) the cord: developed length (exact tangents and arcs, fine polyline) must be constant while everything moves
const T=.6,Q=['IS THE TEA HOT ?','IS THE GHOST MINE ?','IS THE CHEESE LATE ?'];
function lens(Ps,M,label,step){const lo=Array(24).fill(9),hi=Array(24).fill(-9);let tkerr=0,n=0,amp=0;
 for(const P of Ps)for(let t=0;t<24;t+=step){const S=M.state(P,t);S.M=M;n++;
  for(let v=0;v<24;v++){const c=D.column(v,S,M),L=D.cordOf(c,S,.03).len;lo[v]=Math.min(lo[v],L);hi[v]=Math.max(hi[v],L);
   tkerr=Math.max(tkerr,Math.abs((c.cum+.08*m.c[v])-(S.rod[v])));amp=Math.max(amp,Math.abs(S.rod[v]-.08*m.c[v]));}}
 chk(label+' cord length spread, worst of 24 columns ('+n+' frames)',1000*Math.max(...hi.map((e,i)=>e-lo[i])),.5);
 chk(label+' core S.rod vs (sum of take-ups + anchor + .08c)',1000*tkerr,1e-6);return amp;}
for(const q of Q){const a=lens(M.session(ids(q),{T}),M,q,.173);console.log('      largest rod travel',a.toFixed(3),'m');}
lens(M.session(ids(Q[0]),{T:2}),M,'T=2',.31);
lens(M.session(ids(Q[0]),{Tfn:i=>[.2,1.5,.6,2,0][i%5]}),M,'changing T',.11);
// live weight edits: random W2
{const rnd=(s=>()=>(s=(s*16807)%2147483647)/2147483647)(12345);const W2=m.W2.map(r=>r.map(()=>2*rnd()-1));lens(M.session(ids(Q[0]),{T,W2}),M,'random W2',.31);}
// single crossing: cordPath against core.takeup, guide radius .018 (spec) and .012 (built)
for(const rg of [.018,G.RG]){let e=0;const len=(w,s)=>{const r=G.ARM,ph=Math.asin(s/r),gx=-G.FALL,o=G.RHO+rg,zc=w*r;return cordPath([[gx-rg,-.3],[gx,zc-o,rg,-1],[w*r*Math.sin(ph),w*r*Math.cos(ph),G.RHO,1],[gx,zc+o,rg,-1],[gx-rg,.4]],.004).len};
 for(let w=-1;w<=1;w+=.1)for(let s=.004;s<=.0441;s+=.004)e=Math.max(e,Math.abs(len(w,s)-len(w,0)-takeup(w,s,G.ARM,G.FALL)));chk('one fall: cordPath - core.takeup, guide r='+rg,1000*e,.02);}
// 2) clearances in the wall plane for every pair of neighbouring pulleys (rim radii: moving .0212, guides .0152)
{let g1=9,g2=9,g3=9;const Rm=.0212,Rg=.0152;for(const w0 of [-1,-.5,0,.5,1])for(const w1 of [-1,-.5,0,.5,1])for(const s0 of [0,.02,.044])for(const s1 of [0,.02,.044]){const pos=(w,s,z)=>[w*s,z+w*G.ARM*Math.sqrt(1-(s/G.ARM)**2)];
  const A=pos(w0,s0,0),Bm=pos(w1,s1,.27),gu=[-.09,w0*G.ARM+G.OG],gl=[-.09,w0*G.ARM-G.OG],gl1=[-.09,.27+w1*G.ARM-G.OG];const d=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1]);
  g1=Math.min(g1,d(gu,gl1)-2*Rg);g2=Math.min(g2,d(A,gu)-Rm-Rg,d(A,gl)-Rm-Rg,d(A,gl1)-Rm-Rg);g3=Math.min(g3,d(A,Bm)-2*Rm);}
 console.log('      wall gaps: guide/guide of next row',(g1*1000).toFixed(1),'mm, moving/guide',(g2*1000).toFixed(1),'mm, moving/moving',(g3*1000).toFixed(1),'mm');if(Math.min(g1,g2,g3)<.002)bad++;}
// 3) lever pin stays in the bar's slot; bars on their rollers
{let lo=9,hi=-9;for(let s=0;s<=.0441;s+=.001){const z=G.ARM*Math.sqrt(1-(s/G.ARM)**2)-G.ARM;lo=Math.min(lo,z);hi=Math.max(hi,z);}console.log('      lever pin height in the slot',(lo*1000).toFixed(2),'..',(hi*1000).toFixed(2),'mm (slot -16.5+3.5 .. +4.2-3.5)');if(lo-.0035<-.0166||hi+.0035>.0043)bad++;}
// 4) noise: follower, rocker pin and slot, die: three points on one line; anchor = GUM*T*g ; die in all three slots
{let e=0,r=0;for(let T=0;T<=2;T+=.25)for(let g=-1.364;g<4.2;g+=.2){const th=Math.atan(G.KF*g/G.DF),a=C.GUM*T*g,y=G.YO-G.PT*T,z=G.ZO-a;const L=Math.hypot(G.YO-y,z-G.ZO);e=Math.max(e,Math.hypot(G.YO-L*Math.cos(th)-y,G.ZO-L*Math.sin(th)*1-z));r=Math.max(r,L);}
 chk('noise: die on the rocker centre line',1000*e,1e-6);console.log('      longest die radius on the rocker',r.toFixed(4));}
// 5) cams as drawn (the polygon that is built, camPoly): every one of the 24 rollers stands on it and never cuts it
{const {camPoly}=await import('./D_geom.js');const seg=(px,py,ax,ay,bx,by)=>{const dx=bx-ax,dy=by-ay,t=Math.max(0,Math.min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)));return Math.hypot(px-ax-t*dx,py-ay-t*dy)};let pen=0,gap=0,off=0,at='',N=1440;
 for(let v=0;v<24;v++){const p=camPoly(v);for(let k=0;k<N;k++){const a=k/N*2*Math.PI,R=pitch(v,a),x=R*Math.cos(a),y=R*Math.sin(a);let best=9;for(let i=0;i<p.length;i++){const A=p[i],B=p[(i+1)%p.length];if(Math.min(Math.hypot(A[0]-x,A[1]-y),Math.hypot(B[0]-x,B[1]-y))<.04)best=Math.min(best,seg(x,y,...A,...B));}
  pen=Math.max(pen,G.RF-best);if(best-G.RF>gap){gap=best-G.RF;at='v'+v+' psi '+a.toFixed(2);}if(best-G.RF>5e-5)off++;}}
 chk('cam as drawn cuts its roller',1000*pen,.03);chk('cam as drawn leaves its roller ('+at+': a corner of the clipped gumbel)',1000*gap,.35);chk('part of the turn with more than .05 mm there',off/24/N*100,.2,'%');}
// 6) bail: touches the tallest rod only ; trip: a tappet bears on the horn whenever the trip shaft moves, the flap holds the plunger, the wire goes home in TAU, a rival is never pulled further than the winner
{let e=0,tapmin=9,law=0,t1=9,t2=9,a1=0,a2=0,home=0,up=0,step=0,full=9,rest=0,hold=0,riv=0,rn=0,n=0,short=9,long=0;
 for(const q of Q)for(const P of M.session(ids(q),{T})){for(let t=0;t<24;t+=.04){const S=M.state(P,t),B=D.bailState(S);let top=-9;for(let v=0;v<24;v++)top=Math.max(top,S.rod[v]-S.press[v]);e=Math.max(e,top-S.bail);tapmin=Math.min(tapmin,B.gap);if(t<17.9||t>19.6)for(let v=0;v<24;v++)rest=Math.max(rest,D.trigger(v,S,B).gw);}
  if(P.forced!=null)continue;n++;let pr=0,fell=0,done=0;for(let t=17.9;t<19.6;t+=.001){const S=M.state(P,t),B=D.bailState(S),w=D.trigger(S.choice,S,B);law=Math.max(law,Math.abs(S.bailCam-D.camAt(t)),Math.abs(S.trig-D.trigAt(t)));
   const l1=B.hz+G.HRT-(B.pad+G.T1N),l2=B.pad+G.T2N-(B.hz-G.HRT);if(t>=18&&t<=18.2){t1=Math.min(t1,l1);}if(t>=18.9&&t<=19.2)t2=Math.min(t2,l2);if(Math.abs(t-18)<5e-4)a1=Math.max(a1,Math.abs(l1));if(Math.abs(t-18.9)<5e-4)a2=Math.max(a2,Math.abs(l2));
   if(t>18.2&&t<18.4){full=Math.min(full,w.gw);hold=Math.max(hold,Math.abs(D.push(0,B.eta)-w.pl));}
   if(t>18.4)up=Math.max(up,w.gw-pr);if(w.pl>1e-9)home=Math.max(home,t);if(t>18.2&&!fell&&w.gw<full-1e-6)fell=t;if(fell&&!done&&w.pl<=1e-9){done=1;short=Math.min(short,t-fell);long=Math.max(long,t-fell);}step=Math.max(step,Math.abs(w.gw-pr));pr=w.gw;
   for(let v=0;v<24;v++)if(v!==S.choice){const r=D.trigger(v,S,B);if(r.gw>1e-9)rn++;riv=Math.max(riv,r.gw-w.gw);}}}
 chk('a rod stands above the bail',1000*Math.max(0,e),1e-6);console.log('      bail lost motion >=',tapmin.toFixed(6));
 chk('bail and trip laws of st_D against core',law,1e-12,'');chk('trip: tappet 1 leaves the horn while the shaft turns',1000*Math.max(0,-t1),1e-9);chk('reset: tappet 2 leaves the horn while the shaft turns',1000*Math.max(0,-t2),1e-9);chk('tappet 1 meets the horn at 18.0, tappet 2 at 18.9',1000*Math.max(a1,a2),.5);
 chk('wire of the chosen rod at full trip against GW',1000*Math.abs(full-G.GW),1e-6);chk('plunger against the pallet of the flap while held',1000*hold,1e-9);chk('a wire is off home outside 17.9..19.6',1000*rest,1e-9);
 chk('wire going out again on its way home',1000*up,1e-9);console.log('      '+n+' answers: plunger home',short.toFixed(3),'..',long.toFixed(3),'ticks after the pallet starts to slip ; last one home at',home.toFixed(3),'; fastest wire',(1000*step).toFixed(2),'mm in .001 tick');if(home>=18.95||short<.044||long>.08)bad++;
 chk('a rival wire stands further out than the winner',1000*riv,1e-9);console.log('      rival wires moved in these answers (rod x time samples):',rn);}
// near ties: rods set by hand below the winner ; interlock: exactly one wire, its wedge takes up the whole slack of the slugs
{let o='',worst=0;for(const c of [.0005,.002,.0039,.0045,.0049,.0051,.0054,.0056,.006,.010]){const S={forced:false,choice:3,rod:Array(24).fill(-.2)};S.rod[3]=.2;S.rod[9]=.2-c;let r=0,p=0;for(let t=18;t<19.5;t+=.001){S.t=t;S.trig=D.trigAt(t);S.bailCam=D.camAt(t);S.bail=Math.max(S.bailCam,.196);S.press=S.rod.map(q=>Math.max(0,q-S.bail));const B=D.bailState(S),b=D.trigger(9,S,B);r=Math.max(r,b.pl);p=b.pl;worst=Math.max(worst,b.gw);}if(p>1e-9)bad++;o+=` ${(1000*c).toFixed(1)}:${(1000*r).toFixed(2)}`;}
 console.log('      rival lower by (mm) : travel of its plunger (mm), its lath is held by the interlock:'+o);chk('wire of a near tied rival',1000*worst,1e-9);}
{const rnd=(s=>()=>(s=(s*16807)%2147483647)/2147483647)(777);let n=0,multi=0,none=0,tie=0,ch=0,over=0,sl=0;for(let s=0;s<60;s++){const M2=new Machine(m,V),id=[...Array(4)].map(()=>Math.floor(rnd()*24));id[4]=V.indexOf('?');for(const P of M2.session(id,{T:[0,.3,.6,1,1.5,2][s%6],seed:Math.floor(rnd()*1e6)})){if(P.forced!=null)continue;n++;const mv=new Set(),tc=new Set();for(const t of [18.12,18.2,18.3,18.6]){const S=M2.state(P,t),B=D.bailState(S);let top=-9,ti=-1;for(let v=0;v<24;v++){const r=D.trigger(v,S,B);if(r.gw>1e-9){mv.add(v);sl=Math.max(sl,G.SLT*r.la-G.SLS);}if(r.pl>1e-9)tc.add(v);over=Math.max(over,r.gw-G.GW);if(S.rod[v]>top){top=S.rod[v];ti=v;}}if(ti!==S.choice)ch++;}
  if(mv.size>1)multi++;if(!mv.size)none++;if(tc.size>1)tie++;}}
 chk(n+' random answers: with more than one wire out, or none',multi+none,0,'');chk('the chosen rod is not the tallest one',ch,0,'');chk('wire beyond its stroke',1000*Math.max(0,over),1e-9);chk('wedge beyond the slack of the interlock',1000*Math.max(0,sl),1e-9);console.log('      near ties (a second plunger touched, its lath locked):',tie);}
// 7) gear phases
{const pd=2*Math.PI;let e=0;for(let k=0;k<200;k++){const gd=k*.37,[a,b,c]=D.train(gd);const f=(d,t,n)=>((d-t)/(pd/n));const d12=Math.atan2(G.LZ-G.GZ,G.LY-G.GY),d23=Math.atan2(G.ZS-G.LZ,G.YS-G.LY);const w=x=>Math.abs(((x%1)+1.5)%1-.5);e=Math.max(e,w(f(d12,a,22)+f(d12+Math.PI,b,68)-.5),w(f(d23,b,20)+f(d23+Math.PI,c,68)-.5));}
 chk('gear train phase error (pitches)',e,1e-6,'');const [,,c0]=D.train(0),[,,c1]=D.train(17*pd);chk('noise shaft turns per 17 read turns vs 55/34',Math.abs((c1-c0)/pd-55/34),1e-9,'rev');}
console.log(bad?bad+' FAILED':'all exact');process.exit(bad?1:0);
