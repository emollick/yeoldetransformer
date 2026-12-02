// D trigger release : instant, travel lost in one instant, how long E's link hangs away from D's eye
import {imp,core,Machine,C,VOC,model,TF,ids,pose} from './h.mjs';
const D=await imp('st_D.js'),DG=await imp('D_geom.js'),E=await imp('st_E.js'),g=DG.G;
const M=new Machine(model(),VOC),Ps=M.session(ids('IS THE TEA HOT ?'),{Tfn:i=>TF[Math.min(i,12)],psi0:.4});
for(let c=0;c<Ps.length;c++){const P=Ps[c];if(P.forced!=null)continue;const v=P.choice;let lo=18.4,hi=19.2;const on=t=>D.trigger(v,M.state(P,t),D.bailState(M.state(P,t))).gw>1e-5;for(let i=0;i<50;i++){const m=(lo+hi)/2;if(on(m))lo=m;else hi=m;}
 const A=M.state(P,lo-1e-9),B=D.bailState(A),T=D.trigger(v,A,B);let dmax=0,ta=0;for(let t=17.9;t<19.4;t+=.002){const S=M.state(P,t),f=pose([D,E],S,M),e=(f.n['D.gw.'+v].p[2]+4.66-g.BCZ)-f.n['E.tl.'+v].p[2];if(e>dmax){dmax=e;ta=t}}
 let tot=0;for(let t=17.9;t<19.4;t+=.002){const S=M.state(P,t),f=pose([D,E],S,M),e=Math.abs((f.n['D.gw.'+v].p[2]+4.66-g.BCZ)-f.n['E.tl.'+v].p[2]);if(e>.003)tot+=.002;}
 console.log('cycle',c,VOC[v].padEnd(9),'tallest rod',Math.max(...A.rod).toFixed(3),' released at t',lo.toFixed(3),' just before: plunger',(T.pl*1e3).toFixed(1),'lath',(T.la*1e3).toFixed(1),'crank',(T.q*57.3).toFixed(1)+'deg','wire',(T.gw*1e3).toFixed(1),'mm -> all 0 in zero time;  E link / D eye apart: max',(dmax*1e3).toFixed(1),'mm at',ta.toFixed(2),', more than 3 mm apart for',tot.toFixed(2),'ticks');}
