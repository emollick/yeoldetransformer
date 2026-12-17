// trainer core: the machine's own arithmetic (cord take-up over levers that swing in arcs) and its exact gradient.
// no libc: compiles to wasm as well. float32.
#define NV 24
#define NH 12
#define NS 16
#define MAXB 640
typedef float f;
typedef struct { f K[NV][2],Q[NV][3],V[NV][4],R[NV][4],W1[NH][8],b[NH],W2[NV][NH],c[NV]; } Par;
#define NP (sizeof(Par)/sizeof(f))
static inline f fexp(f x){ // exp, relative error about 2e-7; vectorises
  x=x<-87.f?-87.f:x>88.f?88.f:x; f z=x*1.44269504088896341f; f n=__builtin_floorf(z+.5f); f r=x-n*.693359375f+n*2.12194440e-4f;
  f p=1.9875691500E-4f; p=p*r+1.3981999507E-3f; p=p*r+8.3334519073E-3f; p=p*r+4.1665795894E-2f; p=p*r+1.6666665459E-1f; p=p*r+5.0000001201E-1f; p=p*r*r+r+1.f;
  union{int i;f v;}u; u.i=((int)n+127)<<23; return p*u.v; }
static inline f cl1(f x){return x<-1.f?-1.f:x>1.f?1.f:x;}
// polynomial of the exact take-up (fit.py): F=g0(a)+b*g1(a)+b*b*g2(a), a=w*u, b=w*w*P(u); error under .035 mm of rod
static const f A0[6]={0.999969f,0.000136f,-1.6e-05f,-0.000382f,2.2e-05f,0.000414f},A1[4]={0.010402f,-0.003326f,0.00107f,-0.000549f},A2[2]={4.4e-05f,1.7e-05f};
static const f B0[6]={0.999988f,6.4e-05f,-2.7e-05f,-0.000315f,4e-06f,0.000981f},B1[4]={0.013892f,-0.005913f,0.002183f,-0.001616f},B2[2]={0.000456f,-6.9e-05f};
typedef struct { int n,ctx[NS],t; } Ex;
typedef struct { // work space, structure of arrays
  f u[8][MAXB],P[8][MAXB],dP[8][MAXB],z[NH][MAXB],y[NH][MAXB],Py[NH][MAXB],dPy[NH][MAXB],L[NV][MAXB];
  f gu[8][MAXB],gy[NH][MAXB],gL[NV][MAXB],a[MAXB][NS],mx[MAXB],sum[MAXB],gap[MAXB]; int best[MAXB]; } Wk;
static Wk W; static f POS[NS];
static void initpos(void){ static const f s[16]={0.f,.4619397663f,.3535533906f,-.1913417162f,-.5f,-.1913417162f,.3535533906f,.4619397663f,0.f,-.4619397663f,-.3535533906f,.1913417162f,.5f,.1913417162f,-.3535533906f,-.4619397663f};for(int i=0;i<16;i++)POS[i]=s[i]; }
#define RR1 (.09f*.09f/1e-4f)
#define RR2 (.085f*.085f/1e-4f)
#define KU1 (.04f/.09f)
#define KU2 (.04f/.085f)
static inline f fsq(f x){return __builtin_sqrtf(x);}
static inline f fab(f x){return __builtin_fabsf(x);}
static void forward(const Par*p,const Ex*E,int B){
  for(int e=0;e<B;e++){const Ex*x=E+e;int l=x->ctx[x->n-1];f s[4]={0,0,0,0};f q0=p->Q[l][0],q1=p->Q[l][1],q2=p->Q[l][2];
    for(int j=0;j<x->n;j++){int c=x->ctx[j];f D=fab(q0-p->K[c][0])+fab(q1-p->K[c][1])+fab(q2-POS[j]);f a=fexp(-2.5f*D);W.a[e][j]=a;for(int i=0;i<4;i++)s[i]+=a*p->V[c][i];}
    for(int i=0;i<4;i++){f v=s[i];W.u[i][e]=v<-2.18f?-2.18f:v>2.18f?2.18f:v;W.u[4+i][e]=p->R[l][i];}}
  for(int i=0;i<8;i++){f*u=W.u[i],*P=W.P[i],*dP=W.dP[i];for(int e=0;e<B;e++){f sp=KU1*u[e];sp=sp<-.97f?-.97f:sp>.97f?.97f:sp;f cp=fsq(1.f-sp*sp);P[e]=RR1*(1.f-cp)*(1.f-cp);dP[e]=RR1*2.f*(1.f-cp)*KU1*sp/cp;}}
  for(int h=0;h<NH;h++){f*z=W.z[h];f bb=p->b[h];for(int e=0;e<B;e++)z[e]=bb;
    for(int i=0;i<8;i++){f w=p->W1[h][i],w2=w*w;f*u=W.u[i],*P=W.P[i];for(int e=0;e<B;e++){f a=w*u[e],b=w2*P[e];
      z[e]+=a*(A0[0]+a*(A0[1]+a*(A0[2]+a*(A0[3]+a*(A0[4]+a*A0[5])))))+b*(A1[0]+a*(A1[1]+a*(A1[2]+a*A1[3])))+b*b*(A2[0]+a*A2[1]);}}
    f*y=W.y[h],*P=W.Py[h],*dP=W.dPy[h];for(int e=0;e<B;e++){f v=z[e]*.5f;v=v<0?0:v>1.1f?1.1f:v;y[e]=v;f sp=KU2*v,cp=fsq(1.f-sp*sp);P[e]=RR2*(1.f-cp)*(1.f-cp);dP[e]=RR2*2.f*(1.f-cp)*KU2*sp/cp;}}
  for(int v=0;v<NV;v++){f*L=W.L[v];f cc=p->c[v];for(int e=0;e<B;e++)L[e]=cc;
    for(int h=0;h<NH;h++){f w=p->W2[v][h],w2=w*w;f*y=W.y[h],*P=W.Py[h];for(int e=0;e<B;e++){f a=w*y[e],b=w2*P[e];
      L[e]+=a*(B0[0]+a*(B0[1]+a*(B0[2]+a*(B0[3]+a*(B0[4]+a*B0[5])))))+b*(B1[0]+a*(B1[1]+a*(B1[2]+a*B1[3])))+b*b*(B2[0]+a*B2[1]);}}}
}
typedef struct { f beta,mg,mgw,xlim,xw,yw,llim,lw; } Lc; // loss settings
// loss and its slope at the rods; returns mean cross entropy
static f lossgrad(const Ex*E,int B,const Lc*o,int*okp,f*mingap){
  f*mx=W.mx,*sm=W.sum;for(int e=0;e<B;e++){mx[e]=-1e9f;sm[e]=0;}
  for(int v=0;v<NV;v++){f*L=W.L[v];for(int e=0;e<B;e++)mx[e]=L[e]>mx[e]?L[e]:mx[e];}
  for(int v=0;v<NV;v++){f*L=W.L[v],*g=W.gL[v];for(int e=0;e<B;e++){f q=fexp(o->beta*(L[e]-mx[e]));g[e]=q;sm[e]+=q;}}
  f iB=1.f/B;double ls=0;int ok=0;f mg=1e9f;
  for(int v=0;v<NV;v++){f*g=W.gL[v];for(int e=0;e<B;e++)g[e]*=o->beta*iB/sm[e];}
  for(int e=0;e<B;e++){int t=E[e].t;f lt=W.L[t][e];ls+=__builtin_log((double)sm[e])-o->beta*(lt-mx[e]);W.gL[t][e]-=o->beta*iB;
    f b=-1e9f;int bi=-1;for(int v=0;v<NV;v++)if(v!=t&&W.L[v][e]>b){b=W.L[v][e];bi=v;}
    f gp=lt-b;W.gap[e]=gp;W.best[e]=gp>0?t:bi;if(gp>0)ok++;if(gp<mg)mg=gp;
    if(gp<o->mg){W.gL[t][e]-=o->mgw*iB;W.gL[bi][e]+=o->mgw*iB;}}
  if(o->lw>0)for(int v=0;v<NV;v++){f*L=W.L[v],*g=W.gL[v];for(int e=0;e<B;e++)g[e]+=L[e]>o->llim?o->lw*iB:L[e]<-o->llim?-o->lw*iB:0;}
  if(okp)*okp=ok;if(mingap)*mingap=mg;return (f)(ls*iB);}
static void backward(const Par*p,const Ex*E,int B,const Lc*o,Par*g){
  f iB=1.f/B;
  for(int h=0;h<NH;h++)for(int e=0;e<B;e++)W.gy[h][e]=0;
  for(int v=0;v<NV;v++){f*gL=W.gL[v];f s=0;for(int e=0;e<B;e++)s+=gL[e];g->c[v]+=s;
    for(int h=0;h<NH;h++){f w=p->W2[v][h],w2=w*w,gw=0;f*y=W.y[h],*P=W.Py[h],*dP=W.dPy[h],*gy=W.gy[h];for(int e=0;e<B;e++){f a=w*y[e],b=w2*P[e];
      f fa=B0[0]+a*(2*B0[1]+a*(3*B0[2]+a*(4*B0[3]+a*(5*B0[4]+a*6*B0[5]))))+b*(B1[1]+a*(2*B1[2]+a*3*B1[3]))+b*b*B2[1];
      f fb=B1[0]+a*(B1[1]+a*(B1[2]+a*B1[3]))+2*b*(B2[0]+a*B2[1]);
      gw+=gL[e]*(fa*y[e]+fb*2*w*P[e]);gy[e]+=gL[e]*(fa*w+fb*w2*dP[e]);}
      g->W2[v][h]+=gw;}}
  for(int i=0;i<8;i++)for(int e=0;e<B;e++)W.gu[i][e]=0;
  for(int h=0;h<NH;h++){f*z=W.z[h],*gy=W.gy[h];f gz[MAXB];f s=0;for(int e=0;e<B;e++){f v=z[e]*.5f;f t=gy[e]+(v>1.f?o->yw*iB:0);gz[e]=v<=0?0:v>=1.1f?(t>0?t*.5f:0):t*.5f;s+=gz[e];}g->b[h]+=s;
    for(int i=0;i<8;i++){f w=p->W1[h][i],w2=w*w,gw=0;f*u=W.u[i],*P=W.P[i],*dP=W.dP[i],*gu=W.gu[i];for(int e=0;e<B;e++){f a=w*u[e],b=w2*P[e];
      f fa=A0[0]+a*(2*A0[1]+a*(3*A0[2]+a*(4*A0[3]+a*(5*A0[4]+a*6*A0[5]))))+b*(A1[1]+a*(2*A1[2]+a*3*A1[3]))+b*b*A2[1];
      f fb=A1[0]+a*(A1[1]+a*(A1[2]+a*A1[3]))+2*b*(A2[0]+a*A2[1]);
      gw+=gz[e]*(fa*u[e]+fb*2*w*P[e]);gu[e]+=gz[e]*(fa*w+fb*w2*dP[e]);}
      g->W1[h][i]+=gw;}}
  for(int e=0;e<B;e++){const Ex*x=E+e;int l=x->ctx[x->n-1];f gx[4];for(int i=0;i<4;i++){f v=W.u[i][e];gx[i]=W.gu[i][e]+(v>o->xlim?o->xw*iB:v<-o->xlim?-o->xw*iB:0);g->R[l][i]+=W.gu[4+i][e];}
    f q0=p->Q[l][0],q1=p->Q[l][1],q2=p->Q[l][2],g0=0,g1=0,g2=0;
    for(int j=0;j<x->n;j++){int c=x->ctx[j];f a=W.a[e][j],s=0;for(int i=0;i<4;i++){g->V[c][i]+=a*gx[i];s+=gx[i]*p->V[c][i];}
      f gd=-2.5f*a*s;f k0=p->K[c][0],k1=p->K[c][1];f s0=q0>k0?1.f:q0<k0?-1.f:0,s1=q1>k1?1.f:q1<k1?-1.f:0,s2=q2>POS[j]?1.f:q2<POS[j]?-1.f:0;
      g0+=gd*s0;g1+=gd*s1;g2+=gd*s2;g->K[c][0]-=gd*s0;g->K[c][1]-=gd*s1;}
    g->Q[l][0]+=g0;g->Q[l][1]+=g1;g->Q[l][2]+=g2;}
}
