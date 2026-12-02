// small math helpers for station kinematics. Quaternions are [x,y,z,w]. World z up.
export const qa=(ax,a)=>{const n=Math.hypot(...ax)||1,s=Math.sin(a/2)/n;return [ax[0]*s,ax[1]*s,ax[2]*s,Math.cos(a/2)]};
export const qm=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
export const X=a=>qa([1,0,0],a),Y=a=>qa([0,1,0],a),Z=a=>qa([0,0,1],a),I=[0,0,0,1];
export const rot=(q,v)=>{const [x,y,z,w]=q,[a,b,c]=v;const tx=2*(y*c-z*b),ty=2*(z*a-x*c),tz=2*(x*b-y*a);return [a+w*tx+y*tz-z*ty,b+w*ty+z*tx-x*tz,c+w*tz+x*ty-y*tx]};
export const add=(a,b)=>a.map((e,i)=>e+b[i]),sub=(a,b)=>a.map((e,i)=>e-b[i]),mul=(a,k)=>a.map(e=>e*k);
// axis orientation: rotation taking local z axis onto world x / y (same as lib.py ZtoX / ZtoY)
export const ZtoX=Y(Math.PI/2),ZtoY=X(-Math.PI/2);
// aim local +x from p to q (keeps roll about x minimal)
export function aimX(p,q){const d=sub(q,p),n=Math.hypot(...d);const u=mul(d,1/n);const c=u[0];if(c<-.99999)return Z(Math.PI);const ax=[0,-u[2],u[1]];const k=[ax[0],ax[1],ax[2],1+c];const m=Math.hypot(...k);return k.map(e=>e/m);}
// planar cord path: items are [u,v] points (ends) or [u,v,r,dir] circles; dir=+1 the cord runs counter-clockwise round the circle, -1 clockwise.
// returns {pts:[[u,v]..],len}
export function cordPath(it,seg=.35){const P=it.map(e=>({u:e[0],v:e[1],r:e[2]||0,d:e[3]||1}));const T=[];
 for(let i=0;i<P.length-1;i++){const a=P[i],b=P[i+1];const ra=a.r*a.d,rb=b.r*b.d; const dx=b.u-a.u,dy=b.v-a.v,D=Math.hypot(dx,dy);const base=Math.atan2(dy,dx);
  // tangent direction angle th with signed offset: travelling along direction th, circle with ccw motion has centre on the left
  const s=Math.max(-1,Math.min(1,(rb-ra)/D));const th=base-Math.asin(s)*-1; // left offset of centre relative to line
  const th2=base-Math.asin(s);const t=th2; const nx=Math.sin(t),ny=-Math.cos(t);
  T.push([[a.u+nx*ra,a.v+ny*ra],[b.u+nx*rb,b.v+ny*rb]]);}
 const pts=[];let len=0;const push=p=>{if(pts.length){const l=pts[pts.length-1];len+=Math.hypot(p[0]-l[0],p[1]-l[1]);}pts.push(p)};
 push(T[0][0]);push(T[0][1]);
 for(let i=1;i<P.length-1;i++){const c=P[i];const a0=Math.atan2(T[i-1][1][1]-c.v,T[i-1][1][0]-c.u),a1=Math.atan2(T[i][0][1]-c.v,T[i][0][0]-c.u);
  let da=(a1-a0)*c.d;da=((da%(2*Math.PI))+2*Math.PI)%(2*Math.PI);if(da>6.0)da-=2*Math.PI;const n=Math.max(1,Math.ceil(Math.abs(da)/seg));
  if(c.r)for(let k=1;k<=n;k++){const a=a0+c.d*da*k/n;push([c.u+c.r*Math.cos(a),c.v+c.r*Math.sin(a)]);}
  push(T[i][1]);}
 return {pts,len};}
