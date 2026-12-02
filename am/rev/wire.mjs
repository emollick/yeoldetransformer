// D's gate wire eye against E's link, over the trip ; plus the flap, plunger, lath, crank contacts on the way
import {imp,core,Machine,C,VOC,model,TF,ids,pose,Wp} from './h.mjs';
const D=await imp('st_D.js'),DG=await imp('D_geom.js'),E=await imp('st_E.js'),g=DG.G;
const M=new Machine(model(),VOC),Ps=M.session(ids('IS THE TEA HOT ?'),{Tfn:i=>TF[Math.min(i,12)],psi0:.4});
for(const c of [5,9]){let worst=0,at=0,worst2=0,at2=0;console.log('cycle',c,'choice',VOC[Ps[c].choice]);
 for(let t=17.9;t<19.35;t+=.01){const S=M.state(Ps[c],t),f=pose([D,E],S,M),v=S.choice;const eyeD=f.n['D.gw.'+v].p[2]+4.66-g.BCZ,eyeE=f.n['E.tl.'+v].p[2];const d=eyeE-eyeD;if(d<worst){worst=d;at=t}if(d>worst2){worst2=d;at2=t}
  if(Math.abs((t*100)%5)<.5)console.log(t.toFixed(2),'trig',S.trig.toFixed(3),' D eye pulled',((4.66-eyeD)*1e3).toFixed(2),' E link at',((4.66-eyeE)*1e3).toFixed(2),'mm   E-D',((4.66-eyeE-(4.66-eyeD))*1e3).toFixed(2),'  eta',D.bailState(S).eta.toFixed(3),' plunger',(D.trigger(v,S,D.bailState(S)).pl*1e3).toFixed(2),'lath',(D.trigger(v,S,D.bailState(S)).la*1e3).toFixed(2),' cam',S.bailCam.toFixed(3),'bail',S.bail.toFixed(3));}
 console.log('  E link ahead of (below) the eye by at most',(-worst*1e3).toFixed(2),'mm at',at.toFixed(2),'; behind by',(worst2*1e3).toFixed(2),'at',at2.toFixed(2));}
