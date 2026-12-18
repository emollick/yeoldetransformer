// st_M.js: motion of the setting benches and of the crane.
// S.asm = {b:[C,D] benches {on, x: place of the bridge (machine's x), q: 0..1 how far the lifting bar has come down, v: the 12 (13) numbers of the plate under the pins or null, off:[dx,dy] shift of the bench, park:[x of the pulleys that the trapdoors have to pass]},
//  rack:{dy,dz} shift of the tablet rack from its place, crane:0/1}
import {BENCH as B,CRANE as K,CUT,RISE,qx,qy,qz,qm,clamp} from './W_geo.js';
const PI=Math.PI,I0=[0,0,0,1],{sin,cos,acos,atan2,hypot,sqrt}=Math;
// how far a pin may come down while the lifting bar stands at q, in units of a number
export const barAt=(W,q)=>W.up-(W.up+1.22)*q;
// the number at which finger h of bench W stands
export const fingerAt=(b,W,h)=>{const t=barAt(W,b.q);return b.v?Math.max(t,Math.min(W.up,b.v[h])):Math.max(t,W.up)};
// trapdoor of the first bench: the angle by which it hangs back while it passes a saddle (half width .047, top .150 over the row) whose middle is at distance d to the right of the trapdoor's hinge
const HW=.047,TOP=.1505,FL=B.walls[0].fl,DZ=B.walls[0].piv-TOP,RM=sqrt(FL*FL-DZ*DZ),AM=acos(DZ/FL);
export const trap=d=>{const a=-d+HW;/* past the left corner */if(a<=0||a>=2*HW+RM)return 0;return a<RM?Math.atan2(a,DZ):AM};
const P=[0,0,0];
export function place(S,o){
  const A=S.asm;if(!A)return;
  B.walls.forEach((W,k)=>{const b=A.b[k];if(!b||!b.on)return;const I='M.'+W.id+'.',ox=b.off[0],oy=b.off[1],X=b.x+ox,C=k===0;
    o.node(I+'bed',[ox,oy,0]);o.node(I+'br',[X,oy,0]);
    const t0=barAt(W,b.q);o.node(I+'lb',[X,oy,B.zt+CUT*Math.max(t0,-1.22)+B.col-.0006]);
    for(let h=0;h<W.rows;h++){const t=fingerAt(b,W,h),x=X+W.x0+W.dx*h,tip=B.zt+CUT*t,zp=W.zp[h],r=W.r[h];
      o.node(I+'p.'+h,[x,oy+B.yt,tip]);
      let an;
      if(C){const xr=X+W.fx+2*B.rd*r/B.rd/2/r*0+(CUT/B.rd)*r*t;an=PI/2-(xr-(x-B.rd))/r;P[0]=xr;P[1]=oy;P[2]=zp-r;o.node(I+'r.'+h,P);
        let f=0;if(b.park)for(const s of b.park){const e=trap(s[h]+ox-xr);if(e>f)f=e}o.node(I+'f.'+h,[xr,oy,W.zf[h]+W.piv],qy(f))}
      else{const zb=W.zf[h]+(CUT/B.rd)*r*t;an=-(zb-zp)/r;o.node(I+'r.'+h,[X,oy,zb]);o.node(I+'k.'+h,[x-B.rd+r,oy,zb])}
      o.node(I+'g.'+h,[x-B.rd,oy,zp],qy(an));
      // wire: from the pin straight up, then round the drum
      const L=[[x,oy+B.yt,tip+B.pin-.002],[x,oy+B.yt,zp]],w=PI*1.1+(CUT/B.rd)*(1.4-t)*0;for(let i=1;i<=8;i++){const a=w*i/8;L.push([x-B.rd+(B.rd+.0006)*cos(a),oy+B.yt,zp+(B.rd+.0006)*sin(a)])}o.cord(I+'c.'+h,L,.0011,'steel')}
  });
  if(A.crane){const dy=A.rack.dy,dz=A.rack.dz;let n=0;
    for(let i=0;i<2;i++){const x=K.x[i],y=K.y+dy,ze=K.eye-.012+dz-.004;o.node('M.tr.'+i,[x,y,0]);o.node('M.cf.'+i,[x,dy,dz]);o.node('M.hb.'+i,[x,y,ze]);
      const zb=ze+K.block,run=2*(K.zt-zb),an=dz/.05;o.node('M.hw.'+i,[x,y+K.hand,K.zh],qx(an*9));
      // load chain: four falls of links between the sheaves, hanging at -+.053 (y) and turned alternately
      for(const s of[-1,1]){const y0=y+s*.0505,y1=y+s*.0355,N=Math.floor((K.zt-zb)/K.link);for(let j=0;j<N&&n<160;j++){const f=(j+.5+((s>0?1:-1)*dz/K.link%1+1)%1-.5)/N,z=zb+(K.zt-zb)*Math.min(1,Math.max(0,f));o.node('M.ln.'+n++,[x,y0*(f)+y1*(1-f),z],j&1?qz(PI/2):I0)}}
      const yh=y+K.hand,R=K.hr,L=[];for(let j=0;j<=10;j++){const a=PI*j/10;L.push([x,yh+R*cos(a),K.zh+R*sin(a)])}for(let j=0;j<=10;j++){const a=PI+PI*j/10;L.push([x,yh+R*.8*cos(a),K.zl+R*.8*sin(a)])}L.push(L[0].slice());o.cord('M.hc.'+i,L,.0048,'steel')}
    for(;n<160;n++)o.node('M.ln.'+n,[0,0,-9])}
}
