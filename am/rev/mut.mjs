// mutilated 22-tooth wheel (5 teeth left) driving the 44-tooth wheel of D0 : does a tooth really touch all the way ?
import {imp,core,Machine,VOC,model,TF,ids,pose,sdf} from './h.mjs';
const B=await imp('st_B.js'),BG=await imp('B_geo.js'),{G}=BG,TAU=2*Math.PI,{sin,cos,hypot,PI,tan,acos,min,max}=Math;
// outlines exactly as lib.gear builds them (copied from B_test.mjs / lib.py)
const inv=a=>tan(a)-a;
function gear(mo,T,teeth){const rp=mo*T/2,pa=20*PI/180,rb=rp*cos(pa),ra=rp+mo,rf=max(rp-1.25*mo,.009),ha=PI/(2*T)*.97+inv(pa),o=[];
 for(let k=0;k<T;k++){const c=TAU*k/T;if(teeth!=null&&k>=teeth){for(let q=0;q<6;q++)o.push([rf,c-PI/T+TAU/T*(q+.5)/6]);continue;}
  const fl=[];for(let i=0;i<=24;i++){const r=max(rb,rf)+(ra-max(rb,rf))*i/24;fl.push([r,ha-inv(acos(min(1,rb/r)))]);}
  o.push([rf,c-PI/T*.999]);for(const [r,h] of fl)o.push([r,c-h]);for(const [r,h] of fl.slice().reverse())o.push([r,c+h]);o.push([rf,c+PI/T*.999]);}
 return o.map(([r,a])=>[r*cos(a),r*sin(a)]);}
const A=gear(G.mM,22,5),Bq=gear(G.mM,44);
const M=new Machine(model(),VOC),Ps=M.session(ids('IS THE TEA HOT ?'),{Tfn:i=>TF[Math.min(i,12)],psi0:.4});
const cx=G.xm-G.xD;
// signed play : how far D0 could be turned back (toward the driver) / on before its teeth touch those of the driver
function play(th,td){const a2=A.map(([x,y])=>[cx+x*cos(th)-y*sin(th),x*sin(th)+y*cos(th)]);
 const hit=d=>{const b2=Bq.map(([x,y])=>[x*cos(td+d)-y*sin(td+d),x*sin(td+d)+y*cos(td+d)]);for(const p of b2)if(hypot(p[0]-cx,p[1])<.056&&sdf(a2,p[0],p[1])<-2e-6)return true;for(const p of a2)if(hypot(p[0],p[1])<.1045&&sdf(b2,p[0],p[1])<-2e-6)return true;return false;};
 const lim=sg=>{for(let k=1;k<=200;k++){const d=sg*k*TAU/44/200;if(hit(d))return (k-1)/200;}return 1;};return [lim(-1),lim(1),hit(0)];}
let lst='';
for(const [c,k] of [[6,3]])for(let f=.50;f<.95;f+=.0125){const S=M.state(Ps[c],k+f),R=BG.solve(S);const [bk,fw,h]=play(R.mg,R.d0);
 console.log('f',f.toFixed(4),'D0 turned',((R.d0-BG.solve(M.state(Ps[c],k+.5)).d0)/(TAU/44)).toFixed(3),'pitches ; free play back',bk.toFixed(3),'on',fw.toFixed(3),'pitch (backlash of meshing teeth .03)',h?'OVERLAP':'' ,(bk<.06&&fw<.06)?'in mesh':(bk<.06||fw<.06)?'one flank':'NO TOOTH IN CONTACT');}
