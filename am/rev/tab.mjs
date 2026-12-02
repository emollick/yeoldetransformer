import {imp,core,Machine,C,VOC,model,TF,ids,pose,qang} from './h.mjs';
const E=await imp('st_E.js'),BG=await imp('B_geo.js'),A=await imp('st_A.js');
const M=new Machine(model(),VOC),Ps=M.session(ids('IS THE TEA HOT ?'),{Tfn:i=>TF[Math.min(i,12)],psi0:.4});
for(const c of [5,8,12]){const P=Ps[c],S0=M.state(P,19),td=S0.arrive;const z=t=>E.delivered(M.state(P,t)).p[2];const v=(t,h=1e-4)=>(z(t+h)-z(t-h))/(2*h);
 console.log('cycle',c,VOC[P.choice],'td',td.toFixed(4),'z',z(td).toFixed(3),'speed just before',((z(td-1e-4)-z(td-2e-4))/1e-4).toFixed(2),'just after',((z(td+2e-4)-z(td+1e-4))/1e-4).toFixed(2),'m/tick; landing speed',((z(td+.22-1e-4)-z(td+.22-2e-4))/1e-4).toFixed(2));
 const fg=E.fingerAt;let t0=td-.2;for(let t=td-.2;t<td;t+=.002){const s=E.sX(core.XV(P.choice))+M.state(P,t).chain;if(fg(s)>.35){t0=t;break;}}console.log('   finger fully open (>.35 rad) at t',t0.toFixed(3),'tablet z',z(t0).toFixed(3),'-> carried by nothing for',((td-t0)).toFixed(3),'ticks,',(z(t0)-z(td)).toFixed(3),'m at constant chain speed; brakes at z 1.83/1.84, tablet top at td',(z(td)+.1).toFixed(3));
 console.log('   hook fall: speed at 18.40',v(18.40).toFixed(2),'18.525',v(18.525).toFixed(2),'18.60',v(18.60).toFixed(2),'18.68',v(18.68).toFixed(2));}
// heart reset lead
let w=0,at='';for(let c=1;c<Ps.length;c++){for(let t=0.002;t<.1;t+=.002){const S=M.state(Ps[c],t),R=BG.solve(S);for(let i=0;i<4;i++){const gap=BG.G.hrest-BG.heartR(2*S.x[i])-R.L;const moved=Math.abs(Ps[c].prev.x[i]-S.x[i])*.04;if(gap>1e-4&&moved>w){w=moved;at=`c${c} t${t.toFixed(3)} i${i} x0 ${Ps[c].prev.x[i].toFixed(2)} roller still ${(gap*1e3).toFixed(1)} mm off`;}}}}
console.log('heart reset: rack already moved',(w*1e3).toFixed(2),'mm before its roller touches:',at);
