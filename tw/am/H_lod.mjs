// H_lod.mjs: keeps flat faces flat in the simplified levels. The levels share the vertices of the full mesh, and where a bevel has been
// simplified away the corner of a flat face keeps the bevel's slanting normal, which smears over the whole face. Here each suspicious
// corner is looked up on the full surface, three quarters of the way out to it: flat there means the corner should be flat as well, and it
// gets a vertex with that normal (an existing one at that place if there is one). Round things keep their round normals.
class Bvh{ // nearest triangle
 constructor(p,I){const n=this.n=I.length/3;this.p=p;this.I=I;const c=new Float32Array(n*3);this.b=new Float32Array(n*6);for(let t=0;t<n;t++)for(let k=0;k<3;k++){const a=p[I[t*3]*3+k],b=p[I[t*3+1]*3+k],d=p[I[t*3+2]*3+k];const lo=Math.min(a,b,d),hi=Math.max(a,b,d);this.b[t*6+k]=lo;this.b[t*6+3+k]=hi;c[t*3+k]=(lo+hi)/2}
  this.o=new Uint32Array(n);for(let i=0;i<n;i++)this.o[i]=i;this.nodes=[];this.build(0,n,c);const N=this.nodes;this.lo=new Float32Array(N.length*3);this.hi=new Float32Array(N.length*3);this.s=new Int32Array(N.length);this.e=new Int32Array(N.length);this.r=new Int32Array(N.length);N.forEach((d,i)=>{this.lo.set(d.lo,i*3);this.hi.set(d.hi,i*3);this.s[i]=d.s;this.e[i]=d.e;this.r[i]=d.r});this.nodes=null;this.stack=new Int32Array(128)}
 build(s,e,c){const id=this.nodes.length,lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9],B=this.b,o=this.o;for(let i=s;i<e;i++){const t=o[i]*6;for(let k=0;k<3;k++){if(B[t+k]<lo[k])lo[k]=B[t+k];if(B[t+3+k]>hi[k])hi[k]=B[t+3+k]}}
  const nd={lo,hi,s,e,r:-1};this.nodes.push(nd);if(e-s>6){let ax=0;for(let k=1;k<3;k++)if(hi[k]-lo[k]>hi[ax]-lo[ax])ax=k;o.subarray(s,e).sort((a,b)=>c[a*3+ax]-c[b*3+ax]);const m=(s+e)>>1;this.build(s,m,c);nd.r=this.nodes.length;this.build(m,e,c)}return id}
 box(i,x,y,z){const L=this.lo,H=this.hi,j=i*3;const dx=Math.max(L[j]-x,0,x-H[j]),dy=Math.max(L[j+1]-y,0,y-H[j+1]),dz=Math.max(L[j+2]-z,0,z-H[j+2]);return dx*dx+dy*dy+dz*dz}
 nearest(x,y,z,max,ok){let best=max*max,hit=-1,sp=0;const st=this.stack;st[sp++]=0;while(sp){const i=st[--sp];if(this.box(i,x,y,z)>=best)continue;if(this.r[i]<0){for(let k=this.s[i];k<this.e[i];k++){const t=this.o[k];if(!ok(t))continue;const d=this.tri(t,x,y,z);if(d<best){best=d;hit=t;this.hu=this.tu;this.hv=this.tv}}}else{const a=i+1,b=this.r[i],da=this.box(a,x,y,z),db=this.box(b,x,y,z);if(da<db){st[sp++]=b;st[sp++]=a}else{st[sp++]=a;st[sp++]=b}}}return hit}
 tri(t,x,y,z){const p=this.p,I=this.I,A=I[t*3]*3,B=I[t*3+1]*3,C=I[t*3+2]*3;const ax=p[A],ay=p[A+1],az=p[A+2],abx=p[B]-ax,aby=p[B+1]-ay,abz=p[B+2]-az,acx=p[C]-ax,acy=p[C+1]-ay,acz=p[C+2]-az;let px=x-ax,py=y-ay,pz=z-az;const d1=abx*px+aby*py+abz*pz,d2=acx*px+acy*py+acz*pz;let u=0,v=0;
  if(d1<=0&&d2<=0){}else{const bx=x-p[B],by=y-p[B+1],bz=z-p[B+2],d3=abx*bx+aby*by+abz*bz,d4=acx*bx+acy*by+acz*bz;if(d3>=0&&d4<=d3)u=1;else{const vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0)u=d1/(d1-d3||1);else{const cx=x-p[C],cy=y-p[C+1],cz=z-p[C+2],d5=abx*cx+aby*cy+abz*cz,d6=acx*cx+acy*cy+acz*cz;if(d6>=0&&d5<=d6)v=1;else{const vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0)v=d2/(d2-d6||1);else{const va=d3*d6-d5*d4;if(va<=0&&d4-d3>=0&&d5-d6>=0){const w=(d4-d3)/((d4-d3)+(d5-d6)||1);u=1-w;v=w}else{const k=1/(va+vb+vc||1);u=vb*k;v=vc*k}}}}}}
  this.tu=u;this.tv=v;const dx=px-abx*u-acx*v,dy=py-aby*u-acy*v,dz=pz-abz*u-acz*v;return dx*dx+dy*dy+dz*dz}
}
// p,n: positions and normals of the U0 vertices; mm,ff: a number that has to stay the same. lods[l]: index lists, changed in place. New vertices are
// numbered from base on: src[i] is the vertex they copy, nn[i] their normal
export function flatten(p,n,mm,ff,U0,lods,err,base){
 const I=lods[0],nt=I.length/3;let bvh=null,fn=null;const src=[],nn=[];let at=null;
 const normal=v=>v<U0?[n[v*3],n[v*3+1],n[v*3+2]]:nn[v-base];
 const keyOf=v=>p[v*3]+','+p[v*3+1]+','+p[v*3+2];
 const start=()=>{bvh=new Bvh(p,I);fn=new Float32Array(nt*3);for(let t=0;t<nt;t++){const A=I[t*3]*3,B=I[t*3+1]*3,C=I[t*3+2]*3,ux=p[B]-p[A],uy=p[B+1]-p[A+1],uz=p[B+2]-p[A+2],vx=p[C]-p[A],vy=p[C+1]-p[A+1],vz=p[C+2]-p[A+2];let x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;const l=Math.hypot(x,y,z)||1;fn[t*3]=x/l;fn[t*3+1]=y/l;fn[t*3+2]=z/l}at=new Map();for(let v=0;v<U0;v++){const k=keyOf(v);const a=at.get(k);if(a)a.push(v);else at.set(k,[v])}};
 for(let l=1;l<lods.length;l++){const L=lods[l];if(!L)continue;const e=err[l-1],reach=e*1.7+2e-5;
  for(let t=0;t<L.length;t+=3){const A=L[t]*3,B=L[t+1]*3,C=L[t+2]*3;const ux=p[B]-p[A],uy=p[B+1]-p[A+1],uz=p[B+2]-p[A+2],vx=p[C]-p[A],vy=p[C+1]-p[A+1],vz=p[C+2]-p[A+2];let fx=uy*vz-uz*vy,fy=uz*vx-ux*vz,fz=ux*vy-uy*vx;const al=Math.hypot(fx,fy,fz);if(al<1e-14)continue;fx/=al;fy/=al;fz/=al;
   const mx=(p[A]+p[B]+p[C])/3,my=(p[A+1]+p[B+1]+p[C+1])/3,mz=(p[A+2]+p[B+2]+p[C+2])/3;
   for(let k=0;k<3;k++){const v=L[t+k];const d=n[v*3]*fx+n[v*3+1]*fy+n[v*3+2]*fz;if(d>.9992)continue;if(!bvh)start();
    const sx=mx*.25+p[v*3]*.75,sy=my*.25+p[v*3+1]*.75,sz=mz*.25+p[v*3+2]*.75;const q=bvh.nearest(sx,sy,sz,reach,t=>fn[t*3]*fx+fn[t*3+1]*fy+fn[t*3+2]*fz>.1);let N;
    if(q<0){if(d>.75)continue;N=[fx,fy,fz]}else{const a=I[q*3]*3,b=I[q*3+1]*3,c=I[q*3+2]*3,w1=bvh.hu,w2=bvh.hv,w0=1-w1-w2;let x=n[a]*w0+n[b]*w1+n[c]*w2,y=n[a+1]*w0+n[b+1]*w1+n[c+1]*w2,z=n[a+2]*w0+n[b+2]*w1+n[c+2]*w2;const l=Math.hypot(x,y,z)||1;x/=l;y/=l;z/=l;
     const ds=x*fx+y*fy+z*fz;if(Math.acos(Math.min(1,ds))>.4*Math.acos(Math.max(-1,Math.min(1,d))))continue;N=[x,y,z]}
    const key=keyOf(v);const list=at.get(key);let w=-1,bd=.9985;for(const c of list){const s=c<U0?c:src[c-base];if(mm[s]!==mm[v]||ff[s]!==ff[v])continue;const m=normal(c),dd=m[0]*N[0]+m[1]*N[1]+m[2]*N[2];if(dd>bd){bd=dd;w=c}}
    if(w<0){w=base+src.length;src.push(v);nn.push(N);list.push(w)}
    L[t+k]=w}}
 }
 return {src,nn}}
