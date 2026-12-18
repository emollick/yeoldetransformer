// net.js: the machine's own arithmetic (cord take-up over levers that swing in arcs) and its exact gradient, for training. Same numbers as lab/tr.h, which is the version that runs as WebAssembly.
// The 732 numbers lie in one array: K 24x2, Q 24x3, V 24x4, R 24x4, W1 12x8, b 12, W2 24x12, c 24.
export const NP=732,OFF={K:0,Q:48,V:120,R:216,W1:312,b:408,W2:420,c:708};
const NV=24,NH=12,{K,Q,V,R,W1,b:B0_,W2,c:C0_}=OFF;
export const POS=[...Array(16).keys()].map(j=>.5*Math.sin(2*Math.PI*3*j/16));
const A=[.999969,.000136,-1.6e-5,-.000382,2.2e-5,.000414],A1=[.010402,-.003326,.00107,-.000549],A2=[4.4e-5,1.7e-5];
const D=[.999988,6.4e-5,-2.7e-5,-.000315,4e-6,.000981],D1=[.013892,-.005913,.002183,-.001616],D2=[.000456,-6.9e-5];
const RR1=81,RR2=72.25,KU1=.04/.09,KU2=.04/.085,LC={beta:6,mg:.3,mgw:.6,xlim:1,llim:2.5,lw:1/24};
const cl1=x=>x<-1?-1:x>1?1:x;
export class Net{
  constructor(max=1){const n=this.max=max,f=k=>new Float32Array(k*n);this.u=f(8);this.P=f(8);this.dP=f(8);this.z=f(NH);this.y=f(NH);this.Py=f(NH);this.dPy=f(NH);this.L=f(NV);this.gu=f(8);this.gy=f(NH);this.gL=f(NV);this.gz=f(1);this.a=f(16);this.sm=f(1);this.mx=f(1);this.best=new Int32Array(n)}
  forward(p,E){const B=E.length,n=this.max,{u,P,dP,z,y,Py,dPy,L}=this;
    for(let e=0;e<B;e++){const c=E[e].ctx,l=c[c.length-1],q0=p[Q+l*3],q1=p[Q+l*3+1],q2=p[Q+l*3+2];let s0=0,s1=0,s2=0,s3=0;
      for(let j=0;j<c.length;j++){const w=c[j],a=Math.exp(-2.5*(Math.abs(q0-p[K+w*2])+Math.abs(q1-p[K+w*2+1])+Math.abs(q2-POS[j])));this.a[e*16+j]=a;const v=V+w*4;s0+=a*p[v];s1+=a*p[v+1];s2+=a*p[v+2];s3+=a*p[v+3]}
      u[e]=Math.max(-2.18,Math.min(2.18,s0));u[n+e]=Math.max(-2.18,Math.min(2.18,s1));u[2*n+e]=Math.max(-2.18,Math.min(2.18,s2));u[3*n+e]=Math.max(-2.18,Math.min(2.18,s3));for(let i=0;i<4;i++)u[(4+i)*n+e]=p[R+l*4+i]}
    for(let i=0;i<8;i++)for(let e=0;e<B;e++){const o=i*n+e,sp=Math.max(-.97,Math.min(.97,KU1*u[o])),cp=Math.sqrt(1-sp*sp);P[o]=RR1*(1-cp)*(1-cp);dP[o]=RR1*2*(1-cp)*KU1*sp/cp}
    for(let h=0;h<NH;h++){const o=h*n;for(let e=0;e<B;e++)z[o+e]=p[B0_+h];
      for(let i=0;i<8;i++){const w=p[W1+h*8+i],w2=w*w,q=i*n;for(let e=0;e<B;e++){const a=w*u[q+e],b=w2*P[q+e];z[o+e]+=a*(A[0]+a*(A[1]+a*(A[2]+a*(A[3]+a*(A[4]+a*A[5])))))+b*(A1[0]+a*(A1[1]+a*(A1[2]+a*A1[3])))+b*b*(A2[0]+a*A2[1])}}
      for(let e=0;e<B;e++){const v=Math.max(0,Math.min(1.1,z[o+e]*.5)),sp=KU2*v,cp=Math.sqrt(1-sp*sp);y[o+e]=v;Py[o+e]=RR2*(1-cp)*(1-cp);dPy[o+e]=RR2*2*(1-cp)*KU2*sp/cp}}
    for(let v=0;v<NV;v++){const o=v*n;for(let e=0;e<B;e++)L[o+e]=p[C0_+v];
      for(let h=0;h<NH;h++){const w=p[W2+v*12+h],w2=w*w,q=h*n;for(let e=0;e<B;e++){const a=w*y[q+e],b=w2*Py[q+e];L[o+e]+=a*(D[0]+a*(D[1]+a*(D[2]+a*(D[3]+a*(D[4]+a*D[5])))))+b*(D1[0]+a*(D1[1]+a*(D1[2]+a*D1[3])))+b*b*(D2[0]+a*D2[1])}}}}
  // loss and its slope at the rods; returns the mean loss (cross entropy)
  loss(E,right){const B=E.length,n=this.max,{L,gL,mx,sm}=this,iB=1/B;let ls=0;
    for(let e=0;e<B;e++){let m=-1e9;for(let v=0;v<NV;v++)m=Math.max(m,L[v*n+e]);mx[e]=m;let s=0;for(let v=0;v<NV;v++){const q=Math.exp(LC.beta*(L[v*n+e]-m));gL[v*n+e]=q;s+=q}sm[e]=s;const t=E[e].t,lt=L[t*n+e];for(let v=0;v<NV;v++)gL[v*n+e]*=LC.beta*iB/s;
      ls+=Math.log(s)-LC.beta*(lt-m);gL[t*n+e]-=LC.beta*iB;let b=-1e9,bi=-1;for(let v=0;v<NV;v++)if(v!==t&&L[v*n+e]>b){b=L[v*n+e];bi=v}
      if(right)right[e]=lt>b?1:0;if(lt-b<LC.mg){gL[t*n+e]-=LC.mgw*iB;gL[bi*n+e]+=LC.mgw*iB}
      for(let v=0;v<NV;v++){const x=L[v*n+e];gL[v*n+e]+=x>LC.llim?LC.lw*iB:x<-LC.llim?-LC.lw*iB:0}}
    return ls*iB}
  backward(p,E,g){const B=E.length,n=this.max,{u,P,dP,z,y,Py,dPy,gu,gy,gL,gz}=this,iB=1/B;gy.fill(0);gu.fill(0);
    for(let v=0;v<NV;v++){const o=v*n;let s=0;for(let e=0;e<B;e++)s+=gL[o+e];g[C0_+v]+=s;
      for(let h=0;h<NH;h++){const w=p[W2+v*12+h],w2=w*w,q=h*n;let gw=0;for(let e=0;e<B;e++){const Y=y[q+e],a=w*Y,b=w2*Py[q+e],k=gL[o+e];
        const fa=D[0]+a*(2*D[1]+a*(3*D[2]+a*(4*D[3]+a*(5*D[4]+a*6*D[5]))))+b*(D1[1]+a*(2*D1[2]+a*3*D1[3]))+b*b*D2[1],fb=D1[0]+a*(D1[1]+a*(D1[2]+a*D1[3]))+2*b*(D2[0]+a*D2[1]);
        gw+=k*(fa*Y+fb*2*w*Py[q+e]);gy[q+e]+=k*(fa*w+fb*w2*dPy[q+e])}g[W2+v*12+h]+=gw}}
    for(let h=0;h<NH;h++){const o=h*n;let s=0;for(let e=0;e<B;e++){const v=z[o+e]*.5,t=gy[o+e]+(v>1?iB:0);gz[e]=v<=0?0:v>=1.1?(t>0?t*.5:0):t*.5;s+=gz[e]}g[B0_+h]+=s;
      for(let i=0;i<8;i++){const w=p[W1+h*8+i],w2=w*w,q=i*n;let gw=0;for(let e=0;e<B;e++){const U=u[q+e],a=w*U,b=w2*P[q+e],k=gz[e];
        const fa=A[0]+a*(2*A[1]+a*(3*A[2]+a*(4*A[3]+a*(5*A[4]+a*6*A[5]))))+b*(A1[1]+a*(2*A1[2]+a*3*A1[3]))+b*b*A2[1],fb=A1[0]+a*(A1[1]+a*(A1[2]+a*A1[3]))+2*b*(A2[0]+a*A2[1]);
        gw+=k*(fa*U+fb*2*w*P[q+e]);gu[q+e]+=k*(fa*w+fb*w2*dP[q+e])}g[W1+h*8+i]+=gw}}
    const gx=[0,0,0,0];for(let e=0;e<B;e++){const c=E[e].ctx,l=c[c.length-1];for(let i=0;i<4;i++){const v=u[i*n+e];gx[i]=gu[i*n+e]+(v>LC.xlim?iB:v<-LC.xlim?-iB:0);g[R+l*4+i]+=gu[(4+i)*n+e]}
      const q0=p[Q+l*3],q1=p[Q+l*3+1],q2=p[Q+l*3+2];let g0=0,g1=0,g2=0;
      for(let j=0;j<c.length;j++){const w=c[j],a=this.a[e*16+j];let s=0;for(let i=0;i<4;i++){g[V+w*4+i]+=a*gx[i];s+=gx[i]*p[V+w*4+i]}const gd=-2.5*a*s,s0=Math.sign(q0-p[K+w*2]),s1=Math.sign(q1-p[K+w*2+1]),s2=Math.sign(q2-POS[j]);g0+=gd*s0;g1+=gd*s1;g2+=gd*s2;g[K+w*2]-=gd*s0;g[K+w*2+1]-=gd*s1}
      g[Q+l*3]+=g0;g[Q+l*3+1]+=g1;g[Q+l*3+2]+=g2}}
}
// the rule by which the screws are turned: a running average of the pull, limited to one turn's worth, and a slight pull back to the middle (weight decay)
export function turn(p,m,g,lr,mom,gain,decay){for(let i=0;i<NP;i++){m[i]=mom*m[i]+(1-mom)*g[i];p[i]=cl1(p[i]-lr*(cl1(gain*m[i])+decay*p[i]))}} // no screw can stand beyond -1 or +1

/* ------------------------------------------------------------------ data: sentences made from the facts, cut into "start of a sentence -> next word" */
export const answerWords=(n,a,f)=>[3,4,5,1,9+n,0,...(f===1?[7]:f===2?[8]:[]),17+a,6];       // f: 0 YES, 1 NO, 2 PERHAPS
export function makeExamples(facts){const E=[];for(let k=0;k<56;k++){const n=k/7|0,a=k%7,s=[0,1,9+n,17+a,2,...answerWords(n,a,facts[k])];for(let m=5;m<s.length;m++)E.push({ctx:s.slice(0,m),t:s[m],fact:k})}return E}

/* ------------------------------------------------------------------ the trainer */
export const RECIPE={lr:.02,end:.0001,mom:.9,gain:1000,decay:1,min:300,settle:500,stuck:250,from:500,kq:.4};
export class Trainer{
  // url: the WebAssembly version; without it the same arithmetic runs in JavaScript, more slowly
  static async load(url){const T=new Trainer();try{const b=await fetch(url).then(r=>{if(!r.ok)throw new Error(r.status);return r.arrayBuffer()});const {instance}=await WebAssembly.instantiate(b);T.X=instance.exports}catch(e){console.warn('trainer runs in JavaScript:',e.message);T.X=null}T.init();return T}
  init(){const X=this.X;if(X){const f=k=>new Float32Array(X.memory.buffer,X[k](),NP);this.p=f('params');this.m=f('moment');this.g=f('grad');this.right=new Int32Array(X.memory.buffer,X.right(),640)}
    else{this.p=new Float32Array(NP);this.m=new Float32Array(NP);this.g=new Float32Array(NP);this.right=new Int32Array(640)}
    this.rnd=Math.random;this.single=new Net(1);this.k=0}
  data(facts){this.facts=Array.from(facts);const E=this.E=makeExamples(facts);if(this.X){const I=new Int32Array(this.X.memory.buffer,this.X.examples(),E.length*18);I.fill(0);E.forEach((e,i)=>{I[i*18]=e.ctx.length;e.ctx.forEach((c,j)=>I[i*18+1+j]=c);I[i*18+17]=e.t})}else this.net=new Net(E.length)}
  seed(s){let t=s>>>0;this.rnd=()=>{t=(t+0x6D2B79F5)>>>0;let x=Math.imul(t^(t>>>15),1|t);x=(x+Math.imul(x^(x>>>7),61|x))^x;return((x^(x>>>14))>>>0)/4294967296}}
  random(){const p=this.p,r=this.rnd,ga=()=>Math.sqrt(-2*Math.log(r()+1e-12))*Math.cos(2*Math.PI*r());
    for(let i=0;i<V;i++)p[i]=(r()*2-1)*RECIPE.kq;for(let i=V;i<W1;i++)p[i]=r()*2-1;for(let i=W1;i<B0_;i++)p[i]=cl1(ga()*.4);for(let i=B0_;i<W2;i++)p[i]=r()*.5;for(let i=W2;i<C0_;i++)p[i]=cl1(ga()*.3);for(let i=C0_;i<NP;i++)p[i]=0;this.begin()}
  begin(){if(this.X)this.X.begin(this.E.length);else this.m.fill(0);this.k=0;this.t0=-1;this.best=0;this.bestAt=0;this.kicks=0;this.l0=RECIPE.lr;this.done=false;this.ce=this.measure();this.known=this.count()}
  measure(){if(this.X)return this.X.measure();this.net.forward(this.p,this.E);return this.net.loss(this.E,this.right)}
  // facts whose whole answer comes out right
  count(){const bad=new Uint8Array(56);for(let i=0;i<this.E.length;i++)if(!this.right[i])bad[this.E[i].fact]=1;this.bad=bad;let n=0;for(let k=0;k<56;k++)n+=1-bad[k];return n}
  get lr(){return this.t0<0?RECIPE.lr:RECIPE.lr+(RECIPE.end-RECIPE.lr)*Math.min(1,(this.k-this.t0)/RECIPE.settle)}
  step(){const R_=RECIPE;let l;if(this.X)l=this.X.step(this.lr,R_.mom,R_.gain,R_.decay);else{this.g.fill(0);this.net.forward(this.p,this.E);l=this.net.loss(this.E,this.right);this.net.backward(this.p,this.E,this.g);turn(this.p,this.m,this.g,this.lr,R_.mom,R_.gain,R_.decay)}
    this.ce=l;this.k++;this.known=this.count();
    if(this.k%10===0){if(this.known>this.best){this.best=this.known;this.bestAt=this.k}
      if(this.t0<0&&this.known===56&&this.k>=R_.min)this.t0=this.k;
      if(this.t0<0&&this.k>=R_.from&&this.k-this.bestAt>=R_.stuck){this.kicks++;this.bestAt=this.k;this.best=0;for(let i=0;i<V;i++)this.p[i]=this.p[i]*.3+(this.rnd()*2-1)*R_.kq}}
    if(this.t0>=0&&this.k-this.t0>=R_.settle){if(this.known===56)this.done=true;else{this.t0=-1;this.best=0;this.bestAt=this.k}}
    return l}
  // what one unfinished sentence does to the engine: pulls on the dials and rods, chances of the 24 words, loss
  read(ctx,t=-1,p=this.p){const N=this.single,E=[{ctx,t:Math.max(0,t)}];N.forward(p,E);const L=Array.from(N.L.subarray(0,24));const m=Math.max(...L),q=L.map(x=>Math.exp(LC.beta*(x-m))),s=q.reduce((a,x)=>a+x,0);return {a:Array.from(N.a.subarray(0,ctx.length)),u:Array.from(N.u.subarray(0,8)),y:Array.from(N.y.subarray(0,12)),L,chance:q.map(x=>x/s),top:m+Math.log(s)/LC.beta,loss:t<0?0:Math.log(s)-LC.beta*(L[t]-m)}}
  // the corrections for one card alone
  pull(ctx,t){const N=this.single,E=[{ctx,t}],g=new Float32Array(NP);N.forward(this.p,E);N.loss(E);N.backward(this.p,E,g);return g}
  answer(q,p=this.p){const s=q.slice();while(s.length<15){const r=this.read(s,-1,p).L;let b=0;for(let v=1;v<24;v++)if(r[v]>r[b])b=v;s.push(b);if(b===6)break}return s.slice(q.length)}
}
export function toModel(p){const a=(o,r,c)=>Array.from({length:r},(_,i)=>Array.from({length:c},(_,j)=>Math.fround(p[o+i*c+j])));return {K:a(K,24,2),Q:a(Q,24,3),V:a(V,24,4),R:a(R,24,4),W1:a(W1,12,8),b:Array.from(p.subarray(B0_,B0_+12)),W2:a(W2,24,12),c:Array.from(p.subarray(C0_,C0_+24))}}
export function fromModel(m){const p=new Float32Array(NP);p.set(m.K.flat(),K);p.set(m.Q.flat(),Q);p.set(m.V.flat(),V);p.set(m.R.flat(),R);p.set(m.W1.flat(),W1);p.set(m.b,B0_);p.set(m.W2.flat(),W2);p.set(m.c,C0_);return p}
