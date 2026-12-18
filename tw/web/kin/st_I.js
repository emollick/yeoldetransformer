// st_I.js: motion of the score bench. S.sc = the 24 scores shown, S.bar = height of the weight bar in the same units (or null: parked), S.tro = {x (word index, may be between two), on 0..1}, S.loss = reading of the dial
import {SC,BAR,TROL,LOSSD,colX,qy,qx,qm,clamp,mix} from './W_geo.js';
const C=Math.SQRT1_2,FR=[C,0,0,C];                                                                       // faces the visitor
export const rodTop=L=>SC.z0+SC.u*clamp(L,-2.7,2.9);
const pts=[...Array(48)].map(()=>[0,0,0]);
export function place(S,o){
  for(let v=0;v<24;v++)o.node(`I.r.${v}`,[colX(v),SC.y,rodTop(S.sc[v])]);
  const zb=rodTop(0)+SC.u*S.bar+BAR.gap;o.node('I.bar',[0,SC.y,zb]);
  // the springs: conical, hung from the bar; each is squeezed by the rod below it as far as that rod reaches up
  for(let v=0;v<24;v++){const x=colX(v),L=clamp(zb-rodTop(S.sc[v]),.012,BAR.free),n=47;for(let i=0;i<=n;i++){const t=i/n,a=t*2*Math.PI*4.1,r=.028-.015*t;const p=pts[i];p[0]=x+r*Math.cos(a);p[1]=SC.y+r*Math.sin(a);p[2]=zb-.007-(L-.009)*t}o.cord(`I.sp.${v}`,pts,.0026,'steel')}
  const X=colX(S.tro.x),k=S.tro.on,v=clamp(Math.round(S.tro.x),0,23),up=TROL.z-.21,zt=mix(up,rodTop(S.sc[v]),k),run=zt-up,r=TROL.r,yc=SC.y+TROL.y+r,zc=TROL.z+TROL.dz,zw=TROL.z-1.28-run;
  o.node('I.tro',[X,SC.y,TROL.z]);o.node('I.clip',[X,SC.y,zt]);o.node('I.trp',[X,yc,zc],qx(-run/r));
  // cord: from the clip up over the pulley and down behind the rods to the weight
  const c=[[X,yc-r,zt+.050]];for(let i=0;i<=12;i++){const a=Math.PI*(1-i/12);c.push([X,yc+r*Math.cos(a),zc+r*Math.sin(a)])}c.push([X,yc+r,zw+.015]);
  o.cord('I.tc',c,.0030,'cream');o.node('I.wt',[X,yc+r,zw]);
  o.node('I.ld',[LOSSD.x,LOSSD.y,LOSSD.z],qm(FR,[0,0,Math.sin(a2(S.loss)/2),Math.cos(a2(S.loss)/2)]));
}
const a2=L=>(135-clamp(L,-.05,4.1)*67.5)*Math.PI/180;
