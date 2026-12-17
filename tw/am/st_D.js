// st_D.js : WALL 2 (output layer), LOGIT RODS, NOISE, BAIL. 288 levers with moving pulleys on 12 bars crossed by 24 cords; the cord drawn is the cord that computes.
// Weights are read live (S.P.W2, else the model). Numbers shared with Blender: D_geom.js. Meshes are modelled in world orientation, so every node needs only its own motion.
import {C,takeup,XV,ramp} from './core.js';
import {X,Y,Z,I,qm,cordPath} from './u.js';
import {G,ZH,ZPV,XC,crankQ} from './D_geom.js';
export {G};
const PI=Math.PI,cl=(x,a,b)=>Math.min(b,Math.max(a,x));
export const teaT=S=>S.T!=null?S.T:S.P.T;                    // core may supply an eased temperature; S.rod is built with P.T
// ---------------------------------------------------------------- one column: every pulley position and the cord travel past it
export function column(v,S,M){const W=(S.P&&S.P.W2)||M.m.W2,xv=XV(v),gx=xv-G.FALL,a=C.GUM*teaT(S)*S.g[v],cr=[];let cum=a;
 for(let h=0;h<G.NH;h++){const s=C.U*S.y[h],sp=s/G.ARM,cp=Math.sqrt(1-sp*sp),w=W[v][h],zp=ZPV(h),tk=takeup(w,s,G.ARM,G.FALL);
  cr.push({w,phi:Math.asin(sp),px:xv+w*G.ARM*sp,pz:zp+w*G.ARM*cp,zp,zc:zp+w*G.ARM,c0:cum,tk,c1:cum+tk});cum+=tk;}
 return {v,xv,gx,xc:gx-G.RG,cr,a,cum,zA:G.ZO-a};}            // cum = all the cord that has gone into the wall = travel of the logit rod
// the cord in the wall plane (u=x, v=z): anchor eye, 12 falls, top tangent
export function wallItems(c){const it=[[c.xc,c.zA+G.EYE]];for(const q of c.cr)it.push([c.gx,q.zc-G.OG,G.RG,-1],[q.px,q.pz,G.RHO,1],[c.gx,q.zc+G.OG,G.RG,-1]);it.push([c.xc,G.ZTP]);return it;}
export const rodEnd=(v,S)=>G.ZROD+S.rod[v]-G.LR;             // height of the cord's end in the spring cup of rod v
export function cordOf(c,S,seg=.36){const p=cordPath(wallItems(c),seg),o=p.pts.map(e=>[e[0],G.YC,e[1]]),cx=c.xv+G.TPX,ux=Math.cos(G.TPA),uy=Math.sin(G.TPA),n=Math.ceil(PI/seg),ze=rodEnd(c.v,S);
 for(let k=1;k<=n;k++){const b=PI-PI*k/n,r=G.RTP*Math.cos(b);o.push([cx+ux*r,G.TPY+uy*r,G.ZTP+G.RTP*Math.sin(b)]);}
 o.push([c.xv+G.XD,G.YD,ze]);return {pts:o,len:p.len+PI*G.RTP+G.ZTP-ze};}
// a coil spring between two points of one axis ('x' or 'z')
function helix(ax,c,a,b,r,turns,per=11){const o=[],n=Math.round(turns*per);for(let k=0;k<=n;k++){const q=2*PI*turns*k/n,u=a+(b-a)*k/n;o.push(ax=='x'?[u,c[0]+r*Math.cos(q),c[1]+r*Math.sin(q)]:[c[0]+r*Math.cos(q),c[1]+r*Math.sin(q),u]);}return o;}
// gear train phases (y,z plane; tooth 0 of every mesh at +y)
const d12=Math.atan2(G.LZ-G.GZ,G.LY-G.GY),d23=Math.atan2(G.ZS-G.LZ,G.YS-G.LY);
export const train=gd=>{const t2=d12+PI-PI/68+22/68*(d12-gd),t3=d23+PI-PI/68+20/68*(d23-t2);return [gd,t2,t3]};
// ---------------------------------------------------------------- the bail's trip motion, all from S.bailCam and S.trig
// (S.trig is the time law of the trip shaft: the carrier's tappets load their springs against the horn, the dashpot lets the shaft follow in .2 tick ; D_test checks that the tappet bears on the horn all the way)
export function bailState(S){const tr=S.forced?0:S.trig,cam=S.bailCam,a=(2*tr-1)*G.TRB,ty=G.TRY+G.TRC*Math.sin(a),tz=-G.TRC*Math.cos(a);
 const eta=Math.asin((ty+.009-G.YFH)/G.FLR),pad=G.PADZ+cam,hy=G.TRY-G.HRN*Math.cos(a),hz=G.TRZ-G.HRN*Math.sin(a);
 const t1=Math.max(pad+G.T1N,hz+G.HRT),t2=Math.min(pad+G.T2N,hz-G.HRT);
 return {tr,cam,a,ty,tz,eta,pad,hy,hz,t1,t2,zb:G.ZROD+S.bail,gap:S.bail-cam};}
// Contact of the flap's pallet with one plunger, exact: the round nose (radius RN, NR from the hinge) on the flat face, then on the face's chamfered upper edge, then past it.
// d = height of the bail above the rod's top ; returns the travel of the plunger that this contact enforces (0: the nose passes over it)
const DE0=G.FLT-G.RFC,S45=Math.SQRT1_2,over=dz=>{const r=G.RN,c=G.CHF,s=r*S45;return dz<=0?0:dz<=s?r-Math.sqrt(r*r-dz*dz):dz<=s+c?r*(1-S45)+dz-s:dz<c+r?c+r-Math.sqrt(r*r-(dz-c)**2):1;};
export const push=(d,eta)=>Math.max(0,G.NR*(Math.sin(eta-G.NA)+Math.sin(G.NA))-G.GAP1-over(DE0+d-G.NR*Math.cos(eta-G.NA)));
// the rising bail takes the pallet off the plunger: plunger, lath, crank and wire then go home under their own springs in TAU ticks (camAt, trigAt: the bail and trip laws of core as functions of time)
export const TAU=.045,camAt=t=>.36-.75*ramp(t,17.15,18.1)*(1-ramp(t,18.4,19.1)),trigAt=t=>ramp(t,18,18.2)*(1-ramp(t,18.9,19.2));
const etaOf=tr=>{const a=(2*tr-1)*G.TRB;return Math.asin((G.TRY+G.TRC*Math.sin(a)+.009-G.YFH)/G.FLR);};
const TMID=(()=>{let lo=18,hi=18.2;for(let i=0;i<40;i++){const m=(lo+hi)/2;if(etaOf(trigAt(m))<G.NA)lo=m;else hi=m;}return hi;})();   // pallet vertical: its deepest reach
function letGo(v,S){let hm=-9;for(const r of S.rod)hm=Math.max(hm,r);const f=t=>{const b=Math.max(camAt(t),hm-.004);return push(b-Math.min(S.rod[v],b),etaOf(trigAt(t)));};
 if(f(TMID)<=0)return null;let lo=TMID,hi=19.3;for(let i=0;i<40;i++){const m=(lo+hi)/2;if(f(m)>0)lo=m;else hi=m;}return {t:hi,pl:f(lo)};}   // when it slips off, and from where (the rods stand still from 18 to 19.5)
export function trigger(v,S,B){let pl=push(S.bail-(S.rod[v]-S.press[v]),B.eta);
 if(!S.forced&&S.t>TMID&&S.t<19.5){const g=letGo(v,S);if(g&&S.t>=g.t)pl=Math.max(pl,g.pl*(1-ramp(S.t,g.t,g.t+TAU)));}
 const la=v===S.choice?Math.max(0,pl-G.GAP2):0,q=crankQ(la);return {pl,la,q,gw:G.BCB*Math.sin(q)};}   // interlock: the first wedge in is the winner's ; a near tie's lath stays, the spring in its plunger gives way
// ---------------------------------------------------------------- every frame
export function place(S,out,M){
 const N=(n,p,q)=>out.node('D.'+n,p,q||I),T=teaT(S);
 // bars
 for(let h=0;h<G.NH;h++){const d=C.U*S.y[h],z=ZH(h);N('bar.'+h,[d,0,z]);N('btag.'+h,[d,0,z]);
  const ql=Y(d/G.RR),qu=Y(-d/G.RR);[G.XG,...G.RS.map(XV)].forEach((x,k)=>{N(`rl.${h}.${k}`,[x,0,z+G.RZL],ql);N(`ru.${h}.${k}`,[x,0,z+G.RZU],qu);});
  N('ro.'+h,[G.RX0,0,z-.028],Y(d/G.RR0));
  out.cord('D.bs.'+h,helix('x',[0,z-.0065],G.BXR+.006+d,G.XRP-.013,.0100,8,10),.0011,'steel');}
 const B=bailState(S);let wc=99,ww=0;
 for(let v=0;v<G.NV;v++){const c=column(v,S,M),xv=c.xv;
  for(let h=0;h<G.NH;h++){const q=c.cr[h],k=`${v}.${h}`,r=Y(q.phi);
   N('lev.'+k,[xv,G.YL,q.zp],r);N('clp.'+k,[q.px,G.YL,q.pz],r);
   N('pul.'+k,[q.px,G.YC,q.pz],Y((q.c0+q.tk/2)/G.RHO));      // clockwise seen from the front when cord is drawn in
   N('car.'+k,[c.gx,0,q.zc]);
   N('gl.'+k,[c.gx,G.YC,q.zc-G.OG],Y(-q.c0/G.RG));N('gu.'+k,[c.gx,G.YC,q.zc+G.OG],Y(-q.c1/G.RG));}
  N('tp.'+v,[xv+G.TPX,G.TPY,G.ZTP],qm(Z(G.TPA),Y(-c.cum/G.RTP)));
  out.cord('D.cord.'+v,cordOf(c,S).pts,G.RC,'c'+v);
  // logit rod, label, trigger
  const zr=G.ZROD+S.rod[v]-S.press[v],t=trigger(v,S,B);
  N('rod.'+v,[xv,G.YR,zr]);N('lab.'+v,[xv,G.YR,zr]);N('plg.'+v,[xv+G.XPL,G.YR+t.pl,zr+G.ZPL]);N('plh.'+v,[xv+G.XPL,G.YR+Math.min(t.pl,G.GAP2+t.la),zr+G.ZPL]);if(t.la>0){wc=v;ww=G.SLT*t.la;}
  N('lath.'+v,[xv+G.XPL,G.YLA+t.la,0]);N('bcr.'+v,[xv+G.XPL,G.BCY,G.BCZ],X(-t.q));N('gw.'+v,[xv+G.XPL,G.BCY+G.BCB,G.BCZ-t.gw]);
  // noise: cam follower, rocker, floating die on the sliding fulcrum, slotted yoke with the cord anchor
  const g=S.g[v],th=Math.atan(G.KF*g/G.DF),zf=G.ZO+G.KF*g,yd=G.YO-G.PT*T;
  N('fol.'+v,[c.xc,G.YS,zf]);N('frl.'+v,[c.xc,G.YS,zf],X(-S.psi*(G.R0-G.RF)/G.RF));N('rkr.'+v,[c.xc,G.YO,G.ZO],X(th));
  N('die.'+v,[c.xc,yd,c.zA],X(th));N('anc.'+v,[c.xc,G.YC,c.zA]);N('fng.'+v,[c.xc,yd,0]);}
 // interlock: the wedge of the moving lath shifts every slug to its right against the end spring, up to the stop
 for(let v=0;v<G.NV;v++)N('slg.'+v,[XV(v)+(v>=wc?ww:0),0,0]);
 {const x=XV(G.NV-1)+G.XPL;out.cord('D.ils',helix('x',[G.SLY,G.SLZ],x+.0222+(wc<99?ww:0),x+.0399,.0037,6,10),.0005,'steel');}
 // noise shaft, gears from the read shaft, sliding fulcrum and the temperature link
 const [t1,t2,t3]=train(S.gd);N('cams',[0,G.YS,G.ZS],X(S.psi));N('g1',[G.XA,G.GY,G.GZ],X(t1));N('g2',[G.XA,G.LY,G.LZ],X(t2));N('g3',[G.XB,G.YS,G.ZS],X(t3));
 N('rake',[0,-G.PT*T,0]);N('tsh',[0,G.YT,G.ZT],X(G.PT*T/G.RT));N('tlink',[.02*T,0,0]);N('tarb',[G.TX,G.TY,0],Z(-.02*T/G.R1));
 // bail
 N('bail',[0,0,B.zb]);N('flap',[0,G.YFH,B.zb+G.ZFH],X(B.eta));N('lsh',[0,G.YLS,G.ZLS],X(-S.bail/G.RLS));
 N('carr',[0,0,B.cam]);N('xsh',[G.XX,0,G.ZX],Y(B.cam/G.RX2P));N('prk',[0,0,B.cam/5]);
 N('brl',[G.BRX,G.BRY,B.zb+G.BRZ],X(B.gap/G.BRR));out.cord('D.tape',[[G.BRX,G.BRY-G.BRR,B.zb+G.BRZ],[G.BRX,G.BRY-G.BRR,B.pad-.030]],.0018,'blued');
 N('tsh2',[G.TBX,G.TRY,G.TRZ],X(B.a));N('tcu',[G.TBX,G.TRY,G.TUZ],X(B.a));N('tb',[G.TBX,B.ty,B.tz]);
 N('tap1',[G.HX,0,B.t1]);N('tap2',[G.HX,0,B.t2]);
 const yh=G.TRY-G.HRN;out.cord('D.sp1',helix('z',[G.HX,yh],B.t1+.0112,B.pad+G.T1N+.0503,.0072,6,11),.0011,'steel');out.cord('D.sp2',helix('z',[G.HX,yh],B.pad+G.T2N-.2010,B.t2-.0112,.0072,14,11),.0011,'steel');
 N('dash',[G.TBX,G.TRY-.040,G.TRZ-.040*Math.tan(B.a)]);
}
