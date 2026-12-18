// node C_rand.mjs seed cyc t : frame of station C with random weights and strong channel values (tests extremes)
import {Machine} from './core.js';import {VOC,model,frame} from './frame.mjs';import * as CC from './st_C.js';
const [,,seed,ci,t]=process.argv;const M=new Machine(model(),VOC);const P=M.session('IS THE TEA HOT ?'.split(' ').map(x=>VOC.indexOf(x)),{T:.6})[+ci];
let s=+seed*7919+13;const r=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648};
const Q={...P,W1:P.W1.map(w=>w.map(()=>{const k=r();return k<.3?1:k<.6?-1:r()*2-1}))};const S=M.state(Q,+t);
S.u=S.u.map(()=>(r()<.5?-1:1)*(.85+.2*r()));const o=M.mlp(S.u.slice(0,4),S.u.slice(4),Q.W1,Q.W2);S.z=o.z;S.y=o.y;
process.stdout.write(JSON.stringify(frame(M,[CC],S)));
