// A_tabs.mjs cycle t : positions of the tablets on / above the carousel (test stand-in for station E). prints [[word,x,y,z,yaw],...]
import {Machine} from './core.js';import {VOC,model} from './frame.mjs';import {pathToFileURL} from 'url';
export function tabs(S,P){const O=[-5.3,.15],out=[];const put=(v,j,z)=>{const a=S.slotAngle(j);out.push([v,O[0]+.785*Math.cos(a),O[1]+.785*Math.sin(a),z,a])};
 P.ctx.forEach((v,j)=>put(v,j,1.25));
 if(S.phase==='slot')put(P.choice,P.n,1.25);else if(S.phase==='drop')out.push([P.choice,-4.515,.15,1.65-.4*S.drop,0]);
 return out;}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){const [,,ci,t]=process.argv;const M=new Machine(model(),VOC);const Ps=M.session('IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x)),{T:.6});const P=Ps[+ci],S=M.state(P,+t);process.stdout.write(JSON.stringify(tabs(S,P)));}
