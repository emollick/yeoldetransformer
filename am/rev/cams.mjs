// the 24 noise cams as they are BUILT (camOutline(v,128), D_util.py:9) against the follower height that is drawn (pitch curve)
import {imp,sdf} from './h.mjs';
const DG=await imp('D_geom.js'),dg=DG.G,TAU=2*Math.PI;
const bis=(f,a,b,n=50)=>{const s=f(a)>0;for(let i=0;i<n;i++){const m=(a+b)/2;if((f(m)>0)===s)a=m;else b=m;}return (a+b)/2};
for(const N of [128,240,480]){let up=0,dn=0,au='',ad='',rms=0,n=0,big=0;for(let v=0;v<24;v++){const r=DG.camOutline(v,N),P=[...r.keys()].map(i=>[r[i]*Math.sin(TAU*i/N),r[i]*Math.cos(TAU*i/N)]);
 for(let k=0;k<720;k++){const psi=TAU*k/720,R=DG.pitch(v,psi),y=R*Math.sin(psi),z=R*Math.cos(psi);const g=sdf(P,y,z)-dg.RF;// + gap , - overlap, along the normal
  if(g>up){up=g;au=`v${v} psi${psi.toFixed(3)}`}if(g<dn){dn=g;ad=`v${v} psi${psi.toFixed(3)}`}rms+=g*g;n++;if(Math.abs(g)>2e-4)big++;}}
 console.log('cam outline with',N,'points: largest gap',(up*1e3).toFixed(3),'mm at',au,' largest overlap',(dn*1e3).toFixed(3),'mm at',ad,' rms',(1e3*Math.sqrt(rms/n)).toFixed(4),'mm, samples beyond .2 mm',(100*big/n).toFixed(2)+'%');
 // what it means for the anchor at T=1.27 : solve the resting height of the roller
 let w=0,at='';for(let v=0;v<24;v++){const r=DG.camOutline(v,N),P=[...r.keys()].map(i=>[r[i]*Math.sin(TAU*i/N),r[i]*Math.cos(TAU*i/N)]);for(let k=0;k<360;k++){const psi=TAU*k/360;const R=bis(R=>sdf(P,R*Math.sin(psi),R*Math.cos(psi))-dg.RF,.06,.16);const e=R-DG.pitch(v,psi);if(Math.abs(e)>Math.abs(w)){w=e;at=`v${v} psi ${psi.toFixed(2)}`}}}
 console.log('    vertical error of the follower: worst',(w*1e3).toFixed(3),'mm at',at,' -> anchor error per unit T',(w/dg.DF*dg.PT*1e3).toFixed(2),'mm =',(w/dg.DF*dg.PT/.08).toFixed(4),'logit');}
