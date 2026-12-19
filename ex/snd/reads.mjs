// For the sounds and the score: every turn of every question of the film. node reads.mjs > ../data/reads.json
// reads: [word or null, weight, slot] for the 16 stops of the ring; touch: tick at which the bar rests on a rod; arrive: tick at which the tablet reaches the ring; L: heights of the 24 rods (m); u, y: eight and twelve numbers
import {session,SES} from '../kin.mjs';import {VOC} from '../am/frame.mjs';
const o={voc:VOC};
for(const n in SES){const S=session(n);o[n]=S.Ps.map(P=>{const R=t=>{const s=S.M.state(P,t);s.M=S.M;return s};const e=R(18.3).bail;let touch=null,start=null;const b0=R(17).bail;for(let t=17;t<18.35;t+=.002){const b=R(t).bail;if(start==null&&Math.abs(b-b0)>1e-4)start=t;if(touch==null&&Math.abs(b-e)<2e-4)touch=t}
 const s=R(17);return {gap:!!P.gap,word:P.gap?null:VOC[P.choice],reads:P.reads.map(r=>[r.id==null?null:VOC[r.id],+r.a.toFixed(4),r.j]),start:start&&+start.toFixed(3),touch:touch&&+touch.toFixed(3),arrive:+S.M.state(P,5).arrive.toFixed(3),L:s.L.map(v=>+(v*.08).toFixed(4)),u:s.u.map(v=>+v.toFixed(3)),y:s.y.map(v=>+v.toFixed(3)),bar:+e.toFixed(4)}})}
process.stdout.write(JSON.stringify(o));
