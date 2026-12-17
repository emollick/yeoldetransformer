// st_N.js: rings of the curtain. S.curt: 0 closed .. 1 open
import {CURT as C,qx} from './W_geo.js';
// place of ring i of a half (0 at the wall .. n in the middle) when the curtain is open by k
export const ringX=(side,i,k)=>{const a=side?C.x1-.02:C.x0+.02,m=C.xm+(side?.015:-.015),L=m-a,f=i/C.n,g=.155;/* the folds next to the middle are drawn together first */const w=1-(1-g)*k;return a+L*f*w};
export function place(S,o){const k=S.curt||0;for(let s=0;s<2;s++)for(let i=0;i<=C.n;i++)o.node('N.ring.'+(s*(C.n+1)+i),[ringX(s,i,k),C.y,C.z-.0128],qx(.12*Math.sin(i*2.3)))}
