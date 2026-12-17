// st_R.js: motion of the setting tablets. S.p = the 732 numbers as they stand: each of the 13 steps of a tablet stands as high as its screw in the column above
import {BANK,RACK,CUT,colX,clamp} from './W_geo.js';
export const YR=-9.5135;                                       // middle of the steps
export const stepDX=i=>i<6?-.105+.035*(i+.5):-.105+.030*(12-i+.5); // place of step i (row i of the column) on the tablet: 1 to 6 along the upper edge, 7 to 13 back along the lower one
const C=[];for(let v=0;v<24;v++)for(let i=0;i<13;i++)C.push({n:`R.t.${v}.${i}`,x:colX(v)+stepDX(i),i:BANK[0].par(v,i)});
const P=[0,YR,0];
export function place(S,o){for(const c of C){P[0]=c.x;P[2]=RACK.z+CUT*clamp(S.p[c.i],-1.12,1.12);o.node(c.n,P)}}
