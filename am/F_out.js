// F_out.js : outlines (tooth profiles, mutilated wheels, locking discs, cams) used by F_gen.mjs (-> Blender) and F_test.mjs. Local frames: wheel axis = z.
import * as K from './F_kin.js';
const {PI,TAU,LAY:L}=K;
const inv=a=>Math.tan(a)-a;
// true involute outline, tooth 0 on +x. tips: {k: addendum factor}, skip: Set of missing teeth, int: hole outline of a ring gear
export function gearOutline({T,mod,pa=20,add=1,ded=1.25,thick=.965,nf=4,tips={},skip=null,int=0}){
 const p=pa*PI/180,rp=mod*T/2,rb=rp*Math.cos(p);if(int){const a=add;add=1.25;ded=1.0;thick=2-thick;}
 const rf=rp-ded*mod,ha=PI/(2*T)*thick+inv(p),psi=r=>ha-inv(Math.acos(Math.min(1,rb/r)));const pts=[];
 const P=(r,a)=>pts.push([r*Math.cos(a),r*Math.sin(a)]);
 for(let k=0;k<T;k++){const c=TAU*k/T;
  if(skip&&skip.has(k)){for(let q=0;q<4;q++)P(rf,c-PI/T+TAU/T*(q+.5)/4);continue;}
  const ra=rp+mod*(tips[k]??add),fl=[];const r0=Math.max(rb,rf+(int?0:.25*mod)),r1=Math.max(ra,r0+.02*mod);
  for(let i=0;i<nf;i++){const r=r0+(r1-r0)*Math.pow(i/(nf-1),.8);fl.push([r,psi(r)]);}
  const lo=[];const g=.22*mod/rf;
  if(int)lo.push();else{if(rb>rf+.26*mod){lo.push([rf,psi(rb)+g],[rf+.25*mod,psi(rb)]);}else lo.push([rf,fl[0][1]+g]);}
  for(const [r,h] of lo)P(r,c-h);for(const [r,h] of fl)P(r,c-h);
  for(let i=fl.length-1;i>=0;i--)P(fl[i][0],c+fl[i][1]);for(let i=lo.length-1;i>=0;i--)P(lo[i][0],c+lo[i][1]);}
 return pts;}
// mutilated wheel: involute teeth only at the listed angles (u.ang, S1 frame), end teeth topped (u.tips), blank arcs at the root circle
export function mutOutline(name,blank=0){const g=K.GEAR[name],u=K.MUT[name],p=20*PI/180,mod=g.mod,rp=mod*g.T/2,rb=rp*Math.cos(p),rf=rp-1.25*mod,ha=PI/(2*g.T)*.965+inv(p),psi=r=>ha-inv(Math.acos(Math.min(1,rb/r)));
 const list=u.ang.map((a,k)=>({a:K.mod1(a,TAU),k})).sort((x,y)=>x.a-y.a),pts=[],nf=3,pit=TAU/g.T;
 list.forEach(({a,k},i)=>{const ra=rp+mod*(u.tips[k]??1),fl=[],r0=Math.max(rb,rf+.25*mod),r1=Math.max(ra,r0+.02*mod);for(let j=0;j<nf;j++){const r=r0+(r1-r0)*Math.pow(j/(nf-1),.8);fl.push([r,psi(r)]);}
  const gg=.22*mod/rf,lo=rb>rf+.26*mod?[[rf,psi(rb)+gg],[rf+.25*mod,psi(rb)]]:[[rf,fl[0][1]+gg]];
  const s=[...lo,...fl];for(const [r,h] of s)pts.push([r*Math.cos(a-h),r*Math.sin(a-h)]);for(const [r,h] of s.slice().reverse())pts.push([r*Math.cos(a+h),r*Math.sin(a+h)]);
  const nx=list[(i+1)%list.length].a+(i==list.length-1?TAU:0);if(nx-a>1.5*pit){const e0=a+lo[0][1],e1=nx-lo[0][1],n=Math.ceil((e1-e0)/.03),rr=rf;for(let q=1;q<n;q++){const b=e0+(e1-e0)*q/n;pts.push([rr*Math.cos(b),rr*Math.sin(b)]);}}});
 return {pts,n:list.length};}
export const mutPin=(name,t)=>K.mutPin(name,t); // pinion arbor angle (rest angle 0 before the first window)
export const pinPos=(name,ri,t)=>{const u=K.MUT[name],r=u.rollers[ri],a=u.beta+r.psi+TAU*(t-r.t)/24;return [r.q*Math.cos(a),r.q*Math.sin(a)];}; // roller centre about the wheel axis (arbor frame angles of S1 = 0 world)
// locking plate: signed distance (inside < 0) in the pinion arbor's frame (at rest)
export function plateSDF(name,clr=.00015){const u=K.MUT[name],c=u.c,n=u.lobes,E=[];for(let j=0;j<n;j++){const d=u.beta+PI+TAU*j/n;E.push([c*Math.cos(d),c*Math.sin(d)]);}
 const segs=[],R=u.Ro+.02,paths=[];const O=[c*Math.cos(u.beta),c*Math.sin(u.beta)];
 for(let k=0;k<u.slots;k++){const path=[],r=u.rollers[k];for(let t=r.t-2.2;t<=r.t+2.2;t+=.005){const p=pinPos(name,k,t),x=p[0]-O[0],y=p[1]-O[1],a=-u.law(name=='M3'&&t<12?t+24:t);path.push([x*Math.cos(a)-y*Math.sin(a),x*Math.sin(a)+y*Math.cos(a)]);}
  for(let i=0;i<path.length-1;i++)if(Math.hypot(...path[i])<R)segs.push([path[i],path[i+1]]);paths.push(path);}
 const body=(x,y)=>{let f=Math.hypot(x,y)-u.Ro;for(const e of E)f=Math.max(f,u.RL-Math.hypot(x-e[0],y-e[1]));return f;};
 const full=(x,y)=>{let f=body(x,y);for(let j=0;j<n;j++){const a=-TAU*j/n,k=Math.cos(a),s=Math.sin(a),X=x*k-y*s,Y=x*s+y*k;let d=1e9;for(const [p,q] of segs)d=Math.min(d,dseg([X,Y],p,q));f=Math.max(f,u.rho+clr-d);}return f;};
 return {body,full,paths};}
// marching squares: closed loops of the zero contour of f on [x0,x1]x[y0,y1]
export function contour(f,x0,x1,y0,y1,h){const nx=Math.ceil((x1-x0)/h)+1,ny=Math.ceil((y1-y0)/h)+1,V=new Float64Array(nx*ny);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)V[j*nx+i]=f(x0+i*h,y0+j*h)||1e-12;
 const next=new Map(),pt=new Map();const key=(i,j,d)=>(j*nx+i)*2+d; // d=0: edge to the right, 1: edge up
 const P=(i,j,d)=>{const k=key(i,j,d);if(!pt.has(k)){const a=V[j*nx+i],b=d?V[(j+1)*nx+i]:V[j*nx+i+1],t=a/(a-b);pt.set(k,d?[x0+i*h,y0+(j+t)*h]:[x0+(i+t)*h,y0+j*h]);}return k;};
 for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const a=V[j*nx+i]<0,b=V[j*nx+i+1]<0,c=V[(j+1)*nx+i+1]<0,d=V[(j+1)*nx+i]<0;const m=a|b<<1|c<<2|d<<3;if(m==0||m==15)continue;
  const B=()=>P(i,j,0),R=()=>P(i+1,j,1),T=()=>P(i,j+1,0),Lf=()=>P(i,j,1);const S=(p,q)=>next.set(p,q); // inside on the left
  switch(m){case 1:S(B(),Lf());break;case 2:S(R(),B());break;case 3:S(R(),Lf());break;case 4:S(T(),R());break;case 5:S(B(),R());S(T(),Lf());break;case 6:S(T(),B());break;case 7:S(T(),Lf());break;
   case 8:S(Lf(),T());break;case 9:S(B(),T());break;case 10:S(Lf(),B());S(R(),T());break;case 11:S(R(),T());break;case 12:S(Lf(),R());break;case 13:S(B(),R());break;case 14:S(Lf(),B());break;}}
 const loops=[];while(next.size){let [k]=next.keys();const L0=[];const s=k;while(next.has(k)){const n=next.get(k);next.delete(k);L0.push(pt.get(k));k=n;}loops.push(L0);}
 return loops;}
// Douglas-Peucker on a closed loop
export function simplify(l,eps){if(l.length<8)return l;let far=0,fd=0;for(let i=0;i<l.length;i++){const d=Math.hypot(l[i][0]-l[0][0],l[i][1]-l[0][1]);if(d>fd){fd=d;far=i;}}
 const rec=(a,b,out)=>{const A=l[a],B=l[b%l.length];let m=-1,md=eps;for(let i=a+1;i<b;i++){const d=dseg(l[i],A,B);if(d>md){md=d;m=i;}}if(m<0){out.push(A);return;}rec(a,m,out);rec(m,b,out);};
 const o=[];rec(0,far,o);rec(far,l.length,o);return o;}
export function lockPlate(name,h=.0006){const u=K.MUT[name],{full}=plateSDF(name),R=u.Ro+.002;const l=contour(full,-R,R,-R,R,h).sort((a,b)=>b.length-a.length);return {pts:simplify(l[0],.00006),rc:u.Ro,extra:l.length-1};}
// locking disc of the wheel: everything inside RL that the plate never sweeps. polar outline in the S1 frame
export function lockDisc(name,N=1440,clr=.0005){const u=K.MUT[name],c=u.c,R=u.RL,{body}=plateSDF(name),r=new Float64Array(N).fill(R-.0002),reach=Math.acos(Math.min(1,(R*R+c*c-u.Ro*u.Ro)/(2*R*c)))*1.15;
 for(const [a,b] of u.win){const steps=Math.round((b-a)*160);for(let s=0;s<=steps;s++){const t=a+(b-a)*s/steps,al=TAU*t/24,th=u.law(t),cs=Math.cos(-th),sn=Math.sin(-th);
   const span=Math.ceil(N*reach/TAU),mid=Math.round((u.beta-al)/TAU*N),edge=s==0||s==steps;
   for(let k=-span;k<=span;k++){const i=K.mod1(mid+k,N),ph=i/N*TAU+al,ux=Math.cos(ph),uy=Math.sin(ph);const top=r[i];let hit=0;const cc=edge?-.0001:clr;
    const ins=q=>{const x=q*ux-c*Math.cos(u.beta),y=q*uy-c*Math.sin(u.beta);return body(x*cs-y*sn,x*sn+y*cs)<cc;};
    for(let q=c-u.Ro-.001;q<top;q+=.0006)if(ins(q)){hit=q;break;}
    if(hit){let l=hit-.0006,h=hit;for(let w=0;w<12;w++){const m=(l+h)/2;ins(m)?h=m:l=m;}r[i]=Math.min(r[i],l);}}}}
 const pts=[];for(let i=0;i<N;i++){const a=i/N*TAU;pts.push([r[i]*Math.cos(a),r[i]*Math.sin(a)]);}return {pts,r};}
// plate cam driven round by angle al(s): roller centre q(s) (world, relative to the cam axis, in the local angle convention of the arbor), roller radius rho
export function camOutline(path,rho,N=720){ // path: array of [x,y] roller centres already in the CAM frame, dense and closed over one revolution
 const r=new Float64Array(N).fill(1e9);
 for(const [x,y] of path){const q=Math.hypot(x,y),a=Math.atan2(y,x),w=Math.asin(Math.min(1,rho/q));const i0=Math.ceil((a-w)/TAU*N),i1=Math.floor((a+w)/TAU*N);
  for(let i=i0;i<=i1;i++){const d=i/N*TAU-a,s=rho*rho-(q*Math.sin(d))**2;if(s<0)continue;const v=q*Math.cos(d)-Math.sqrt(s);const j=K.mod1(i,N);if(v<r[j])r[j]=v;}}
 const pts=[];for(let i=0;i<N;i++){const a=i/N*TAU;pts.push([r[i]*Math.cos(a),r[i]*Math.sin(a)]);}return {pts,r};}
// -------------------------------------------------------------------- checks
export const rotPts=(pts,a,c=[0,0])=>{const k=Math.cos(a),s=Math.sin(a);return pts.map(([x,y])=>[x*k-y*s+c[0],x*s+y*k+c[1]]);};
export function pip(p,pts){let in_=false;for(let i=0,j=pts.length-1;i<pts.length;j=i++){const a=pts[i],b=pts[j];if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])in_=!in_;}return in_;}
export function dseg(p,a,b){const dx=b[0]-a[0],dy=b[1]-a[1],l=dx*dx+dy*dy,t=l?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l)):0;return Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy);}
export const dpoly=(p,pts)=>{let d=1e9;for(let i=0;i<pts.length;i++)d=Math.min(d,dseg(p,pts[i],pts[(i+1)%pts.length]));return d;};
// polygons as local windows: only the pieces within rad of point q
const near=(pts,q,rad)=>{const o=[];for(const p of pts)if(Math.abs(p[0]-q[0])<rad&&Math.abs(p[1]-q[1])<rad)o.push(p);return o;};
// deepest penetration of two outlines (vertex in polygon both ways); qc: centre of the zone, rad its size
export function penetration(A,B,q,rad){let d=0,at=null;for(const p of near(A,q,rad))if(pip(p,B)){const e=dpoly(p,B);if(e>d){d=e;at=p;}}for(const p of near(B,q,rad))if(pip(p,A)){const e=dpoly(p,A);if(e>d){d=e;at=p;}}return {d,at};}
// smallest gap between two outlines in the zone (0 if they touch or overlap)
export function gap(A,B,q,rad){let d=1e9;const a=near(A,q,rad),b=near(B,q,rad);for(const p of a){for(let i=0;i<b.length-1;i++)d=Math.min(d,dseg(p,b[i],b[i+1]));}for(const p of b){for(let i=0;i<a.length-1;i++)d=Math.min(d,dseg(p,a[i],a[i+1]));}return d;}
