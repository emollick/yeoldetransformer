// END TO END : the choice recomputed from what is drawn (node poses, cam outlines, cord paths), read by read, compared with core.
import {imp,core,Machine,C,VOC,model,TF,ids,pose,Wp,Lp,dist,qang,rng,sdf,u} from './h.mjs';
const A=await imp('st_A.js'),B=await imp('st_B.js'),BG=await imp('B_geo.js'),Cs=await imp('st_C.js'),D=await imp('st_D.js'),DG=await imp('D_geom.js'),E=await imp('st_E.js');
const {cordPath,rot}=u,{G}=BG,{snail}=BG.outlines(),dg=DG.G,U=C.U,TAU=2*Math.PI;
const cams=[...Array(24).keys()].map(v=>{const r=DG.camOutline(v,128),n=r.length;return [...r.keys()].map(i=>[r[i]*Math.sin(TAU*i/n),r[i]*Math.cos(TAU*i/n)])}); // (y,z) as D_low.py camshaft builds it
const L0=(()=>{const it=[[G.xA,G.zg-G.rp]];for(const i of [2,1,0]){const x=G.xd[i];it.push([x+G.gx,G.zg,G.rp,-1],[x,G.zm+G.pz,G.rp,1],[x-G.gx,G.zg,G.rp,-1]);}it.push([G.cpx,G.zg,G.rp,-1]);return cordPath([...it,[G.xc,G.zc,G.Rd,-1]],.01).len})();
const bis=(f,a,b,n=60)=>{const s=f(a)>0;for(let i=0;i<n;i++){const m=(a+b)/2;if((f(m)>0)===s)a=m;else b=m;}return (a+b)/2};
function snailOffset(Dd){const Dc=Math.min(Dd,G.Dmax),c=Math.cos(-Dc),s=Math.sin(-Dc);const g=f=>{const x=G.Px-G.L1*Math.cos(f)-G.xc,z=G.zP-G.L1*Math.sin(f)-G.zc;return sdf(snail,x*c-z*s,x*s+z*c)-G.rho};
 // beam lies on the cam : start from carriage low (roller high) and come down
 let f0=Math.asin((-.004-.05)/G.L2),f1=Math.asin((.104-.05)/G.L2);return .05+G.L2*Math.sin(bis(g,f0,f1));}
const max0={};const err=(k,e,at)=>{const r=max0[k]??={e:0,at:'',n:0};r.n++;if(Math.abs(e)>r.e){r.e=Math.abs(e);r.at=at}};
let cyclesN=0,okN=0,bad=[],dbl=0;const gaps=[];
function session(name,q,opt){const m=model(),M=new Machine(m,VOC);const Ps=M.session(q,opt);let dblS=0;
 for(let c=0;c<Ps.length;c++){const P=Ps[c];const at=t=>{const S=M.state(P,t);S.M=M;return S};
  // ---- residual / query path, read at t=.7 (feelers up) and checked at 12
  const f=pose([A,B],at(.70),M),f2=pose([B],at(12.3),M);
  for(let j=0;j<7;j++){const tip=f.n['A.fl.'+j].p[2];const e=P.last==null?-1:(j<3?m.Q[P.last][j]:m.R[P.last][j-3]);err('lower feeler tip vs tablet edge [m]',tip-(1.15+C.CUT*e),name+c);
   err('lower rod butt -> B rod [m]',f.n['A.re.'+(7+j)].p[0]-f.n['B.qr.'+j].p[0],name+c);err('slide = - rod push [m]',f.n['B.sl.'+j].p[0]+(f.n['B.qr.'+j].p[0]-G.xin),name+c);err('slide held by the clamp 0.7 -> 12.3 [m]',f.n['B.sl.'+j].p[0]-f2.n['B.sl.'+j].p[0],name+c);}
  const qs=[0,1,2].map(j=>f2.n['B.sl.'+j].p[0]);
  // ---- 16 reads
  let x=[0,0,0,0];
  for(let k=1;k<=16;k++){const t=k+.70,S=at(t),h=pose([A,B,E],S,M),R=P.reads[k-1];
   // tablet under the head
   let tab=null;const a=-Math.PI/8,px=-5.3+.785*Math.cos(a),py=.15+.785*Math.sin(a);if(R.id!=null)for(const n in h.n)if(n.startsWith(`E.tab.${R.id}.`)&&Math.hypot(h.n[n].p[0]-px,h.n[n].p[1]-py)<1e-6)tab=h.n[n];
   if(R.id!=null){if(!tab)bad.push(`${name} c${c} k${k}: no tablet drawn under the head`);else for(let i=0;i<6;i++){const kk=i<2?i:i+1,val=i<2?m.K[R.id][i]:m.V[R.id][i-2];err('upper feeler tip vs tablet edge [m]',h.n['A.fu.'+kk].p[2]-(tab.p[2]+.1+C.CUT*val),name+c+'.'+k);}}
   for(let i=0;i<3;i++)err('upper rod butt -> B rod [m]',h.n['A.re.'+i].p[0]-h.n['B.slv.'+i].p[0],name+c);for(let i=0;i<4;i++)err('upper rod butt -> B rod [m]',h.n['A.re.'+(3+i)].p[0]-h.n['B.slv.'+(3+i)].p[0],name+c);
   // differential beams from the two racks, V guide, cord
   const it=[[G.xA,G.zg-G.rp]];for(const i of [2,1,0]){const xx=G.xd[i],x1=xx+h.n['B.k.'+i].p[0],x2=xx+h.n['B.sl.'+i].p[0],zc=G.zm+Math.abs((x1+x2)/2-xx)+G.pz;err('crosshead pulley height from the two pins [m]',h.n['B.mp.'+i].p[2]-zc,name+c);
    it.push([h.n['B.gr.'+i].p[0],h.n['B.gr.'+i].p[2],G.rp,-1],[h.n['B.mp.'+i].p[0],h.n['B.mp.'+i].p[2],G.rp,1],[h.n['B.gl.'+i].p[0],h.n['B.gl.'+i].p[2],G.rp,-1]);}
   it.push([h.n['B.cp'].p[0],h.n['B.cp'].p[2],G.rp,-1]);const Dd=(cordPath([...it,[G.xc,G.zc,G.Rd,-1]],.01).len-L0)/G.Rd;err('drum angle from cord length vs sum of |q-k|',Dd-S.D,name+c);
   const o=snailOffset(Dd);err('score wheel offset from the snail outline vs drawn carriage [m]',o-(h.n['B.sw'].p[2]-G.zD),name+c+'.'+k+' D'+Dd.toFixed(2));
   // D0 turn during the read, from the node
   const g0=pose([B],at(k+.5),M),g1=pose([B],at(k+.96),M);const ang=(a,b)=>{const xA=rot(a.q,[1,0,0]),yA=rot(a.q,[0,1,0]),xB=rot(b.q,[1,0,0]);return Math.atan2(xB[0]*yA[0]+xB[1]*yA[1]+xB[2]*yA[2],xB[0]*xA[0]+xB[1]*xA[1]+xB[2]*xA[2])};
   const d0=Math.abs(ang(g0.n['B.d0'],g1.n['B.d0']));const th=o*d0/G.rs;
   for(let i=0;i<4;i++){const off=h.n['B.push.'+i].p[2]-G.zd;x[i]+=off/G.rw*th*.02/2/U;}}
  const S=at(17.9),h=pose([B,Cs,D],S,M);
  for(let i=0;i<4;i++){err('x by integrating the drawn geometry vs core [units]',x[i]-S.x[i],name+c);err('bus rod vs core [m]',h.n['B.bus.'+i].p[0]-U*S.x[i],name+c);err('B bus rod vs C bus rod [m]',h.n['B.bus.'+i].p[0]-h.n['C.bus.'+i].p[0],name+c);}
  const r=[0,1,2,3].map(j=>h.n['B.bus.'+(4+j)].p[0]/U);for(let j=0;j<4;j++){err('r bus rod = the residual slide [m]',h.n['B.bus.'+(4+j)].p[0]+h.n['B.sl.'+(3+j)].p[0],name+c);err('B bus rod vs C bus rod [m]',h.n['B.bus.'+(4+j)].p[0]-h.n['C.bus.'+(4+j)].p[0],name+c);}
  // ---- wall 1 from x (integrated) and r, real cord lengths
  const uu=[...x,...r],W1=P.W1,W2=P.W2,y=[];
  for(let k=0;k<12;k++){const g=Cs.rowGeom(k,uu,W1),g0=Cs.rowGeom(k,uu.map(()=>0),W1),len=cordPath(g.items,.02).len-cordPath(g0.items,.02).len,z=len/.08;err('wall 1: z from the cord length vs core [units]',z-S.z[k],name+c);
   const fin=Math.max(0,Cs.AZ*(z+m.b[k])),pin=Math.min(fin,1.76);y.push(pin*.025/U);err('bar from drum, dog, finger, stop vs core y [units]',pin*.025/U-S.y[k],name+c);err('drawn bar vs pinion [m]',h.n['D.bar.'+k].p[0]-U*S.y[k],name+c);}
  // ---- wall 2
  const rods=[];for(let v=0;v<24;v++){const SS=Object.create(S);SS.y=y;const col=D.column(v,SS,M);
   // noise from the drawn cam outline
   const psi=S.psi,cp=Math.cos(psi),sp=Math.sin(psi);// node X(psi): y'=y c - z s , z'=y s + z c ; bring the roller centre (y=0,z=R) into the cam frame
   const zf=bis(R=>{const yy=0*cp+R*sp,zz=-0*sp+R*cp;return sdf(cams[v],yy,zz)-dg.RF},.06,.16)+dg.ZS;
   const tn=(zf-dg.ZO)/dg.DF,a=dg.PT*D.teaT(S)*tn;err('noise anchor from the drawn cam vs core [m]',a-C.GUM*S.T*S.g[v],name+c+' v'+v);
   const c2={...col,zA:dg.ZO-a};const len=cordPath(D.wallItems(c2),.02).len;
   const S0=Object.create(S);S0.y=y.map(()=>0);const c0=D.column(v,S0,M);const len0=cordPath(D.wallItems({...c0,zA:dg.ZO}),.02).len;
   const rod=(len-len0)+.08*m.c[v];rods.push(rod);err('logit rod from cord length + noise vs core [m]',rod-S.rod[v],name+c+' v'+v);
   err('drawn rod node vs core [m]',h.n['D.rod.'+v].p[2]-(dg.ZROD+S.rod[v]-S.press[v]),name+c);}
  if(P.forced==null){cyclesN++;let b=0;rods.forEach((e,i)=>{if(e>rods[b])b=i});const srt=rods.slice().sort((a,b)=>b-a);const gap=srt[0]-srt[1];gaps.push(gap);if(b===P.choice)okN++;else bad.push(`${name} c${c}: drawn choice ${VOC[b]} core ${VOC[P.choice]} gap ${(gap*1e3).toFixed(3)} mm`);
   // wires pulled at full trip
   const S3=at(18.3),BS=D.bailState(S3);let pulled=[];for(let v=0;v<24;v++){const t=D.trigger(v,S3,BS);if(t.gw>1e-4)pulled.push(VOC[v]+':'+(t.gw*1e3).toFixed(1));}if(pulled.length!==1){dbl++;dblS++;console.log(`   ${name} cycle ${c}: ${pulled.length} gate wires pulled (${pulled.join(' ')} mm), E drops only ${VOC[P.choice]}, gap of the rods ${(gap*1e3).toFixed(2)} mm`);}}
 }
 console.log(name.padEnd(10),Ps.map(p=>VOC[p.choice]).join(' '),'| unforced',Ps.filter(p=>p.forced==null).length,'double',dblS);}
const N=+(process.argv[2]||12);
session('film ',ids('IS THE TEA HOT ?'),{Tfn:i=>TF[Math.min(i,12)],psi0:.4});
for(let s=0;s<N;s++){const r=rng(1000+s),n=1+Math.floor(r()*6),q=[...Array(n)].map(()=>Math.floor(r()*24));const T=s%3==0?0:r()*2,opt={T,psi0:r()*6.28};const m=model();
 if(s%2){const W1=m.W1.map(a=>a.slice()),W2=m.W2.map(a=>a.slice());for(let k=0;k<14;k++)W1[Math.floor(r()*12)][Math.floor(r()*8)]=r()*2-1;for(let k=0;k<30;k++)W2[Math.floor(r()*24)][Math.floor(r()*12)]=r()*2-1;opt.W1=W1;opt.W2=W2;}
 session('s'+s+(opt.W1?'w':' ')+' T'+T.toFixed(2)+' ',q,opt);}
console.log(`\nchoices compared ${cyclesN}, equal ${okN}; cycles with more than one wire pulled ${dbl}; smallest rod gap ${(Math.min(...gaps)*1e3).toFixed(3)} mm`);
for(const b of bad)console.log('!!',b);
for(const [k,e] of Object.entries(max0))console.log(k.padEnd(72),e.e.toExponential(2),'at',e.at,'n',e.n);
