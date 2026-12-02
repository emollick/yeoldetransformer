// draw.cpp : a software renderer that draws the machine as a hand-coloured engineer's drawing.
// Reads jobs on stdin (see sheet.py), writes RGB8 frames (and, if asked, instance ids) on stdout.
//   g++ -O3 -march=native -ffast-math -fopenmp -o draw draw.cpp
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <cmath>
#include <vector>
#include <algorithm>
#include <string>
typedef uint32_t u32;typedef uint16_t u16;typedef uint8_t u8;
struct V3{float x,y,z;};
static inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V3 operator*(V3 a,float k){return{a.x*k,a.y*k,a.z*k};}
static inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline V3 norm(V3 a){float l=std::sqrt(dot(a,a));return l>1e-20f?a*(1/l):V3{0,0,1};}
static inline float clamp(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float sst(float a,float b,float x){x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x);}
struct Mesh{u32 vo,nv,io,ni,nc;float lo[3],hi[3];};
static std::vector<Mesh> mesh;static std::vector<float> P,N;static std::vector<u16> MT,CP;static std::vector<u8> FL;static std::vector<u32> IX;
static bool rd(void*p,size_t n){return fread(p,1,n,stdin)==n;}
static void load(const char*fn){FILE*f=fopen(fn,"rb");if(!f){fprintf(stderr,"no %s\n",fn);exit(1);}u32 h[4];if(fread(h,4,4,f)!=4)exit(1);
  mesh.resize(h[1]);if(fread(mesh.data(),sizeof(Mesh),h[1],f)!=h[1])exit(1);size_t nv=h[2],ni=h[3];
  P.resize(nv*3);N.resize(nv*3);MT.resize(nv+2);CP.resize(nv+2);FL.resize(nv+4);IX.resize(ni);
  auto R=[&](void*p,size_t n){size_t m=(n+3)/4*4;std::vector<char> t(m);if(fread(t.data(),1,m,f)!=m){fprintf(stderr,"short\n");exit(1);}memcpy(p,t.data(),n);};
  R(P.data(),nv*12);R(N.data(),nv*12);R(MT.data(),nv*2);R(CP.data(),nv*2);R(FL.data(),nv);R(IX.data(),ni*4);fclose(f);}
#pragma pack(push,1)
struct Head{u32 magic;int W,H,SS,proj,flags;float eye[3],R[9],scale,znear,sx,sy;float L[3];int shadow;float sc[3],sr;float cut[4];int cutOn;
  float ink[3],inkA,lineW,washG,aoR,aoA,shA,gran,hatch,ghostInk,ghostWash,ghostFront;float revdir[3];u32 seed;u32 nmat,ninst,ncord;};
struct MatP{float col[3],dens,metal,emit;};       // pigment colour (paper seen through one full wash), density, metal 0..1
struct Inst{u32 mesh,id;u8 layer,cut,tmode,pad;float ink,wash,rev,revw,rlo,rhi;float tint[3],tintA;float M[12];};
struct Cord{u32 np,id;u8 layer,cut,tmode,pad;u16 mat,pad2;float ink,wash,rev,revw,r;float tint[3],tintA;};
#pragma pack(pop)
static Head H;static std::vector<MatP> mats;static std::vector<Inst> inst;
static int W,HH; // super-sampled size
struct Layer{std::vector<float> z;std::vector<u32> id,cm,nr;void init(size_t n){z.assign(n,-1e30f);id.assign(n,0);cm.assign(n,0);nr.resize(n);}};
static Layer LA[2];
static inline u32 packn(V3 n){float s=std::fabs(n.x)+std::fabs(n.y)+std::fabs(n.z);if(s<1e-12f)return 0x7fff7fff;float x=n.x/s,y=n.y/s;if(n.z<0){float a=(1-std::fabs(y))*(x<0?-1:1),b=(1-std::fabs(x))*(y<0?-1:1);x=a;y=b;}
  u32 a=(u32)(clamp(x*.5f+.5f,0,1)*65535.f+.5f),b=(u32)(clamp(y*.5f+.5f,0,1)*65535.f+.5f);return a<<16|b;}
static inline V3 unpackn(u32 v){float x=((v>>16)&65535)/65535.f*2-1,y=(v&65535)/65535.f*2-1;V3 n{x,y,1-std::fabs(x)-std::fabs(y)};if(n.z<0){float a=(1-std::fabs(n.y))*(n.x<0?-1:1),b=(1-std::fabs(n.x))*(n.y<0?-1:1);n.x=a;n.y=b;}return norm(n);}
static V3 RX,RY,RZ,EY; // right, up, toward viewer; eye
static float fx,fy,cx,cy; // screen mapping
struct SV{float x,y,d;V3 n;float s;V3 v;};
static inline bool project(V3 v,SV&o){ // v in view space (x right, y up, z = depth in front)
  if(H.proj==0){o.x=cx+v.x*fx;o.y=cy-v.y*fy;o.d=-v.z;return true;}
  if(v.z<H.znear)return false;float i=1/v.z;o.x=cx+v.x*i*fx;o.y=cy-v.y*i*fy;o.d=i;return true;}
static inline float depthOf(float d){return H.proj==0?-d:1/d;} // linear depth in front of the eye
// ---------------------------------------------------------------- triangle filling
static void tri(Layer&L,const SV&a,const SV&b,const SV&c,u32 id,u32 cm,bool flat,bool flip){
  float minx=std::min(a.x,std::min(b.x,c.x)),maxx=std::max(a.x,std::max(b.x,c.x)),miny=std::min(a.y,std::min(b.y,c.y)),maxy=std::max(a.y,std::max(b.y,c.y));
  if(maxx<0||maxy<0||minx>=W||miny>=HH)return;
  int y0=std::max(0,(int)std::ceil(miny-.5f)),y1=std::min(HH-1,(int)std::floor(maxy-.5f));if(y0>y1)return;
  float ar=(b.x-a.x)*(c.y-a.y)-(c.x-a.x)*(b.y-a.y);if(std::fabs(ar)<1e-9f)return;float ia=1/ar;
  // barycentrics: w1 (for b) , w2 (for c) as affine functions
  float w1x=(c.y-a.y)*ia,w1y=-(c.x-a.x)*ia,w2x=-(b.y-a.y)*ia,w2y=(b.x-a.x)*ia;
  float ddx=w1x*(b.d-a.d)+w2x*(c.d-a.d),ddy=w1y*(b.d-a.d)+w2y*(c.d-a.d);
  const float sg=flip?-1.f:1.f;u32 nf=0;if(flat)nf=packn(a.n*sg);
  for(int y=y0;y<=y1;y++){float py=y+.5f-a.y;float lo=minx,hi=maxx;
    // w1>=0, w2>=0, 1-w1-w2>=0
    float k1=w1y*py,k2=w2y*py;
    auto lim=[&](float A,float B){ // A*x+B>=0 , x relative to a.x
      if(std::fabs(A)<1e-12f){if(B<-1e-6f){hi=lo-1;}return;}float q=-B/A+a.x;if(A>0){if(q>lo)lo=q;}else if(q<hi)hi=q;};
    lim(w1x,k1);lim(w2x,k2);lim(-w1x-w2x,1-k1-k2);
    int x0=std::max(0,(int)std::ceil(lo-.5f)),x1=std::min(W-1,(int)std::ceil(hi-.5f)-1);if(x0>x1)continue;
    float px=x0+.5f-a.x;float d=a.d+ddx*px+ddy*py;size_t o=(size_t)y*W+x0;
    for(int x=x0;x<=x1;x++,o++,d+=ddx){if(d>L.z[o]){L.z[o]=d;L.id[o]=id;L.cm[o]=cm;
        if(flat)L.nr[o]=nf;else{float qx=x+.5f-a.x;float w1=w1x*qx+k1,w2=w2x*qx+k2,w0=1-w1-w2;V3 n{a.n.x*w0+b.n.x*w1+c.n.x*w2,a.n.y*w0+b.n.y*w1+c.n.y*w2,a.n.z*w0+b.n.z*w1+c.n.z*w2};L.nr[o]=packn(n*sg);}}}}}
static inline SV mix(const SV&a,const SV&b,float t){SV o;o.v=a.v+(b.v-a.v)*t;o.n=a.n+(b.n-a.n)*t;o.s=a.s+(b.s-a.s)*t;return o;}
static void emit(Layer&L,SV*p,int n,u32 id,u32 cm,bool flat,bool facing){ // convex polygon in view space: near clip, project, fan
  SV q[12];int m=0;
  if(H.proj==1){for(int i=0;i<n;i++){const SV&a=p[i],&b=p[(i+1)%n];bool ia=a.v.z>=H.znear,ib=b.v.z>=H.znear;if(ia)q[m++]=a;if(ia!=ib){q[m++]=mix(a,b,(H.znear-a.v.z)/(b.v.z-a.v.z));q[m-1].v.z=H.znear;}}}
  else for(int i=0;i<n;i++)q[m++]=p[i];
  if(m<3)return;for(int i=0;i<m;i++)if(!project(q[i].v,q[i]))return;
  for(int i=1;i+1<m;i++)tri(L,q[0],q[i],q[i+1],id,cm,flat,!facing);}
static std::vector<SV> tv;
static void drawTris(Layer&L,const V3*wp,const V3*wn,const u16*mt,const u16*cp,const u32*ix,u32 ni,u32 nv,u32 idx,const Inst&in){
  if(tv.size()<nv)tv.resize(nv*1.3+64);bool cutting=H.cutOn&&in.cut;
  V3 cn{H.cut[0],H.cut[1],H.cut[2]};float minx=1e30f,maxx=-1e30f,miny=1e30f,maxy=-1e30f;bool near_=false;
  for(u32 i=0;i<nv;i++){V3 d=wp[i]-EY;SV&o=tv[i];o.v={dot(d,RX),dot(d,RY),-dot(d,RZ)};o.n=wn[i];o.s=cutting?dot(wp[i],cn)+H.cut[3]:-1;
    if(!project(o.v,o))near_=true;else{minx=std::min(minx,o.x);maxx=std::max(maxx,o.x);miny=std::min(miny,o.y);maxy=std::max(maxy,o.y);}}
  if(!near_&&(maxx<0||maxy<0||minx>=W||miny>=HH))return;
  for(u32 t=0;t<ni;t+=3){u32 a=ix[t],b=ix[t+1],c=ix[t+2];const SV&A=tv[a],&B=tv[b],&C=tv[c];
    if(cutting&&A.s>0&&B.s>0&&C.s>0)continue;
    bool flat=std::fabs(A.n.x-B.n.x)+std::fabs(A.n.y-B.n.y)+std::fabs(A.n.z-B.n.z)+std::fabs(A.n.x-C.n.x)+std::fabs(A.n.y-C.n.y)+std::fabs(A.n.z-C.n.z)<1e-3f;
    // facing: geometric normal against the line of sight
    V3 g=cross(B.v-A.v,C.v-A.v);V3 eyev=H.proj==0?V3{0,0,1}:A.v; // view space: +z away from the viewer; our view axes (x right,y up,z away) are left-handed
    float fc=dot(g,eyev);bool facing=fc>0; // sign fixed below
    u32 cm=((u32)(cp[a]&0x7fff)<<16)|((u32)mt[a]&0x3ff);
    if(cutting&&!facing)cm|=0x8000; // the inside of a solid, seen because its front was cut away
    if((cm&0x8000)&&in.cut==2)cm&=~0x8000u;
    if(cutting&&(A.s>0||B.s>0||C.s>0)){SV p[3]={A,B,C},q[5];int m=0;for(int i=0;i<3;i++){const SV&u=p[i],&v=p[(i+1)%3];bool iu=u.s<=0,iv=v.s<=0;if(iu)q[m++]=u;if(iu!=iv)q[m++]=mix(u,v,u.s/(u.s-v.s));}
      if(m>=3)emit(L,q,m,idx,cm,flat,facing);}
    else if(near_){SV p[3]={A,B,C};emit(L,p,3,idx,cm,flat,facing);}
    else tri(L,A,B,C,idx,cm,flat,!facing);}}
static std::vector<V3> wpos,wnrm;
static void xform(const Mesh&m,const float*M){if(wpos.size()<m.nv){wpos.resize(m.nv*1.3+64);wnrm.resize(m.nv*1.3+64);}const float*p=&P[3*(size_t)m.vo],*n=&N[3*(size_t)m.vo];
  // normals: inverse transpose for uniform or diagonal scale (cofactor matrix)
  float c[9]={M[5]*M[10]-M[6]*M[9],M[6]*M[8]-M[4]*M[10],M[4]*M[9]-M[5]*M[8],M[2]*M[9]-M[1]*M[10],M[0]*M[10]-M[2]*M[8],M[1]*M[8]-M[0]*M[9],M[1]*M[6]-M[2]*M[5],M[2]*M[4]-M[0]*M[6],M[0]*M[5]-M[1]*M[4]};
  float det=M[0]*c[0]+M[1]*c[1]+M[2]*c[2];float sg=det<0?-1.f:1.f;
  for(u32 i=0;i<m.nv;i++,p+=3,n+=3){wpos[i]={M[0]*p[0]+M[1]*p[1]+M[2]*p[2]+M[3],M[4]*p[0]+M[5]*p[1]+M[6]*p[2]+M[7],M[8]*p[0]+M[9]*p[1]+M[10]*p[2]+M[11]};
    V3 q{c[0]*n[0]+c[1]*n[1]+c[2]*n[2],c[3]*n[0]+c[4]*n[1]+c[5]*n[2],c[6]*n[0]+c[7]*n[1]+c[8]*n[2]};wnrm[i]=norm(q)*sg;}}
// tubes
struct Tube{std::vector<V3> p,n;std::vector<u16> mt,cp;std::vector<u32> ix;};
static void tube(const V3*q,u32 np,float r,u16 mat,int seg,Tube&T){T.p.clear();T.n.clear();T.ix.clear();V3 up{0,0,0};V3 pu{0,0,0};
  for(u32 i=0;i<np;i++){V3 t=norm((i+1<np?q[i+1]:q[i])-(i?q[i-1]:q[i]));if(i==0){up=std::fabs(t.z)<.9f?V3{0,0,1}:V3{1,0,0};up=norm(up-t*dot(up,t));}else{up=up-t*dot(up,t);float l=std::sqrt(dot(up,up));if(l<1e-6f){up=std::fabs(t.z)<.9f?V3{0,0,1}:V3{1,0,0};up=norm(up-t*dot(up,t));}else up=up*(1/l);}
    V3 s=cross(t,up);for(int k=0;k<seg;k++){float a=6.2831853f*k/seg;V3 n=up*std::cos(a)+s*std::sin(a);T.p.push_back(q[i]+n*r);T.n.push_back(n);}}
  for(u32 i=0;i+1<np;i++)for(int k=0;k<seg;k++){u32 a=i*seg+k,b=i*seg+(k+1)%seg,c=a+seg,d=b+seg;T.ix.insert(T.ix.end(),{a,b,d,a,d,c});}
  T.mt.assign(T.p.size(),mat);T.cp.assign(T.p.size(),0);}
// ---------------------------------------------------------------- noise
static inline u32 hsh(u32 x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline float h3(int x,int y,int z){return (hsh((u32)x*73856093u^(u32)y*19349663u^(u32)z*83492791u)&0xffff)/65535.f;}
static float vnoise(V3 p){int x=(int)std::floor(p.x),y=(int)std::floor(p.y),z=(int)std::floor(p.z);float a=p.x-x,b=p.y-y,c=p.z-z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
  auto L=[](float u,float v,float t){return u+(v-u)*t;};
  return L(L(L(h3(x,y,z),h3(x+1,y,z),a),L(h3(x,y+1,z),h3(x+1,y+1,z),a),b),L(L(h3(x,y,z+1),h3(x+1,y,z+1),a),L(h3(x,y+1,z+1),h3(x+1,y+1,z+1),a),b),c);}
static float n2(float x,float y,u32 s){int ix=(int)std::floor(x),iy=(int)std::floor(y);float a=x-ix,b=y-iy;a=a*a*(3-2*a);b=b*b*(3-2*b);auto g=[&](int i,int j){return (hsh((u32)(i*374761393)^(u32)(j*668265263)^s*2654435761u)&0xffff)/65535.f;};
  float p=g(ix,iy)+(g(ix+1,iy)-g(ix,iy))*a,q=g(ix,iy+1)+(g(ix+1,iy+1)-g(ix,iy+1))*a;return p+(q-p)*b;}
// tileable tables of paper tooth and blotches, so that shading stays cheap
static const int NT=512;static std::vector<float> tooth,blot;
static void mktables(){tooth.resize(NT*NT);blot.resize(NT*NT);for(int y=0;y<NT;y++)for(int x=0;x<NT;x++){float a=0,k=.5f,w=0;for(int o=0;o<4;o++){int m=(NT>>(6-o>0?6-o:0));(void)m;float s=(float)(1<<(o))*16.f/NT; // periodic by construction below
      float fx_=x*s,fy_=y*s;int per=(int)(NT*s+.5f);int ix=(int)fx_,iy=(int)fy_;float u=fx_-ix,v=fy_-iy;u=u*u*(3-2*u);v=v*v*(3-2*v);auto g=[&](int i,int j){return (hsh((u32)((i%per)*7919+(j%per)*104729+o*31337))&0xffff)/65535.f;};
      float p=g(ix,iy)+(g(ix+1,iy)-g(ix,iy))*u,q=g(ix,iy+1)+(g(ix+1,iy+1)-g(ix,iy+1))*u;a+=k*(p+(q-p)*v);w+=k;k*=.6f;}
    blot[y*NT+x]=a/w*2-1;
    float b=0;w=0;k=.6f;for(int o=0;o<3;o++){float s=(float)(1<<o)*64.f/NT;float fx_=x*s,fy_=y*s;int per=(int)(NT*s+.5f);int ix=(int)fx_,iy=(int)fy_;float u=fx_-ix,v=fy_-iy;u=u*u*(3-2*u);v=v*v*(3-2*v);auto g=[&](int i,int j){return (hsh((u32)((i%per)*15731+(j%per)*789221+o*1376312589u))&0xffff)/65535.f;};
      float p=g(ix,iy)+(g(ix+1,iy)-g(ix,iy))*u,q=g(ix,iy+1)+(g(ix+1,iy+1)-g(ix,iy+1))*u;b+=k*(p+(q-p)*v);w+=k;k*=.8f;}
    tooth[y*NT+x]=b/w*2-1;}}
static inline float tab(const std::vector<float>&t,float x,float y){int ix=(int)std::floor(x),iy=(int)std::floor(y);float u=x-ix,v=y-iy;ix&=NT-1;iy&=NT-1;int jx=(ix+1)&(NT-1),jy=(iy+1)&(NT-1);float p=t[iy*NT+ix]+(t[iy*NT+jx]-t[iy*NT+ix])*u,q=t[jy*NT+ix]+(t[jy*NT+jx]-t[jy*NT+ix])*u;return p+(q-p)*v;}
// ---------------------------------------------------------------- shadow map
static std::vector<float> SM;static int SN=0;static V3 sX,sY,sZ;static float sK;
static void shTri(float ax,float ay,float az,float bx,float by,float bz,float cx_,float cy_,float cz){
  float minx=std::min(ax,std::min(bx,cx_)),maxx=std::max(ax,std::max(bx,cx_)),miny=std::min(ay,std::min(by,cy_)),maxy=std::max(ay,std::max(by,cy_));if(maxx<0||maxy<0||minx>=SN||miny>=SN)return;
  int y0=std::max(0,(int)std::ceil(miny-.5f)),y1=std::min(SN-1,(int)std::floor(maxy-.5f));if(y0>y1)return;float ar=(bx-ax)*(cy_-ay)-(cx_-ax)*(by-ay);if(std::fabs(ar)<1e-9f)return;float ia=1/ar;
  float w1x=(cy_-ay)*ia,w1y=-(cx_-ax)*ia,w2x=-(by-ay)*ia,w2y=(bx-ax)*ia;float ddx=w1x*(bz-az)+w2x*(cz-az),ddy=w1y*(bz-az)+w2y*(cz-az);
  for(int y=y0;y<=y1;y++){float py=y+.5f-ay,lo=minx,hi=maxx,k1=w1y*py,k2=w2y*py;auto lim=[&](float A,float B){if(std::fabs(A)<1e-12f){if(B<-1e-6f)hi=lo-1;return;}float q=-B/A+ax;if(A>0){if(q>lo)lo=q;}else if(q<hi)hi=q;};
    lim(w1x,k1);lim(w2x,k2);lim(-w1x-w2x,1-k1-k2);int x0=std::max(0,(int)std::ceil(lo-.5f)),x1=std::min(SN-1,(int)std::ceil(hi-.5f)-1);if(x0>x1)continue;float d=az+ddx*(x0+.5f-ax)+ddy*py;float*r=&SM[(size_t)y*SN];for(int x=x0;x<=x1;x++,d+=ddx)if(d>r[x])r[x]=d;}}
static std::vector<V3> stv;
static void shMesh(const V3*wp,const u32*ix,u32 ni,u32 nv,bool cutting){if(stv.size()<nv)stv.resize(nv*1.3+64);float mn=1e30f,mx=-1e30f,my=1e30f,Mx=-1e30f;V3 c{H.sc[0],H.sc[1],H.sc[2]};V3 cn{H.cut[0],H.cut[1],H.cut[2]};static std::vector<u8> cutv;if(cutting&&cutv.size()<nv)cutv.resize(nv*1.3+64);
  for(u32 i=0;i<nv;i++){V3 d=wp[i]-c;stv[i]={SN*.5f+dot(d,sX)*sK,SN*.5f-dot(d,sY)*sK,dot(d,sZ)};mn=std::min(mn,stv[i].x);mx=std::max(mx,stv[i].x);my=std::min(my,stv[i].y);Mx=std::max(Mx,stv[i].y);if(cutting)cutv[i]=dot(wp[i],cn)+H.cut[3]>0;}
  if(mx<0||Mx<0||mn>=SN||my>=SN)return;for(u32 t=0;t<ni;t+=3){if(cutting&&cutv[ix[t]]&&cutv[ix[t+1]]&&cutv[ix[t+2]])continue;V3&a=stv[ix[t]],&b=stv[ix[t+1]],&d=stv[ix[t+2]];shTri(a.x,a.y,a.z,b.x,b.y,b.z,d.x,d.y,d.z);}}
static inline float shadowAt(V3 w,V3 n,float wpp){V3 c{H.sc[0],H.sc[1],H.sc[2]};V3 d=w+n*(1.2f/sK+wpp*.8f)-c;float x=SN*.5f+dot(d,sX)*sK,y=SN*.5f-dot(d,sY)*sK,z=dot(d,sZ)+.6f/sK;float s=0;
  for(int k=0;k<4;k++){int ix=(int)(x+(k&1?.5f:-.5f)),iy=(int)(y+(k&2?.5f:-.5f));if(ix<0||iy<0||ix>=SN||iy>=SN)continue;if(SM[(size_t)iy*SN+ix]>z)s+=.25f;}return s;}
// ---------------------------------------------------------------- one frame
struct Sty{float ink,wash,rev,revw,rlo,rhi;float tint[3],tintA;u8 layer,cut,tmode;};
int main(int argc,char**argv){
  load(argc>1?argv[1]:"/home/user/w/mk/geo.bin");mktables();setvbuf(stdout,0,_IOFBF,1<<22);
  std::vector<float> paper; // RGB float, set by 'PAPR' block
  int PW=0,PH=0;
  while(true){u32 mg;if(!rd(&mg,4))break;
    if(mg==0x52504150){ // paper texture: W,H, RGB8
      int wh[2];if(!rd(wh,8))break;PW=wh[0];PH=wh[1];std::vector<u8> t((size_t)PW*PH*3);if(!rd(t.data(),t.size()))break;paper.resize(t.size());for(size_t i=0;i<t.size();i++)paper[i]=t[i]/255.f;continue;}
    if(mg==0x4d4e5944){ // 'DYNM': meshes made by the scene, numbered after the fixed ones; each block replaces all earlier ones
      static size_t bm=mesh.size(),bv=P.size()/3,bi=IX.size();u32 n;if(!rd(&n,4))break;mesh.resize(bm);P.resize(bv*3);N.resize(bv*3);MT.resize(bv+2);CP.resize(bv+2);FL.resize(bv+4);IX.resize(bi);bool ok=true;size_t v=bv,ii=bi;
      for(u32 k=0;k<n&&ok;k++){u32 q[2];if(!rd(q,8)){ok=false;break;}Mesh m{};m.vo=v;m.nv=q[0];m.io=ii;m.ni=q[1];m.nc=1;P.resize((v+q[0])*3);N.resize((v+q[0])*3);MT.resize(v+q[0]+2);CP.resize(v+q[0]+2);IX.resize(ii+q[1]);
        ok=rd(&P[v*3],q[0]*12)&&rd(&N[v*3],q[0]*12)&&rd(&MT[v],q[0]*2)&&rd(&CP[v],q[0]*2)&&rd(&IX[ii],q[1]*4);for(int c=0;c<3;c++){m.lo[c]=1e9f;m.hi[c]=-1e9f;}for(u32 i=0;i<q[0]&&ok;i++)for(int c=0;c<3;c++){float f=P[(v+i)*3+c];m.lo[c]=std::min(m.lo[c],f);m.hi[c]=std::max(m.hi[c],f);}
        mesh.push_back(m);v+=q[0];ii+=q[1];}
      if(!ok)break;continue;}
    H.magic=mg;if(!rd((char*)&H+4,sizeof(Head)-4))break;
    mats.resize(H.nmat);if(!rd(mats.data(),H.nmat*sizeof(MatP)))break;inst.resize(H.ninst);if(H.ninst&&!rd(inst.data(),H.ninst*sizeof(Inst)))break;
    std::vector<Cord> cords(H.ncord);std::vector<std::vector<V3>> cpts(H.ncord);bool bad=false;for(u32 i=0;i<H.ncord;i++){if(!rd(&cords[i],sizeof(Cord))){bad=true;break;}cpts[i].resize(cords[i].np);if(!rd(cpts[i].data(),cords[i].np*12)){bad=true;break;}}if(bad)break;
    int SS=H.SS;W=H.W*SS;HH=H.H*SS;size_t NP=(size_t)W*HH;bool anyGhost=false;for(auto&i:inst)if(i.layer)anyGhost=true;for(auto&c:cords)if(c.layer)anyGhost=true;
    LA[0].init(NP);if(anyGhost)LA[1].init(NP);
    RX={H.R[0],H.R[1],H.R[2]};RY={H.R[3],H.R[4],H.R[5]};RZ={H.R[6],H.R[7],H.R[8]};EY={H.eye[0],H.eye[1],H.eye[2]};
    cx=W*.5f*(1+H.sx);cy=HH*.5f*(1-H.sy);fy=HH*.5f/H.scale;fx=fy;
    float wpp0=1.f/fy; // world units per sub-pixel (ortho), per unit depth (persp)
    if(H.shadow){SN=H.shadow;SM.assign((size_t)SN*SN,-1e30f);sZ=norm({H.L[0],H.L[1],H.L[2]});sX=norm(cross(std::fabs(sZ.z)<.9f?V3{0,0,1}:V3{0,1,0},sZ));sY=cross(sZ,sX);sK=SN*.5f/H.sr;}
    std::vector<Sty> sty(1+H.ninst+H.ncord);
    auto boxOut=[&](const Mesh&m,const float*M){ // frustum test on the transformed box
      bool l=true,r=true,t=true,b=true,nr=true;for(int k=0;k<8;k++){float p[3]={k&1?m.hi[0]:m.lo[0],k&2?m.hi[1]:m.lo[1],k&4?m.hi[2]:m.lo[2]};V3 w{M[0]*p[0]+M[1]*p[1]+M[2]*p[2]+M[3],M[4]*p[0]+M[5]*p[1]+M[6]*p[2]+M[7],M[8]*p[0]+M[9]*p[1]+M[10]*p[2]+M[11]};
        V3 d=w-EY;V3 v{dot(d,RX),dot(d,RY),-dot(d,RZ)};if(H.proj==0){float x=cx+v.x*fx,y=cy-v.y*fy;nr=false;l&=x<0;r&=x>=W;t&=y<0;b&=y>=HH;}
        else{if(v.z>=H.znear)nr=false;float z=std::max(v.z,H.znear);if(v.z<H.znear){l=r=t=b=false;continue;}float x=cx+v.x/z*fx,y=cy-v.y/z*fy;l&=x<0;r&=x>=W;t&=y<0;b&=y>=HH;}}
      return l||r||t||b||nr;};
    for(u32 k=0;k<H.ninst;k++){Inst&in=inst[k];Sty&s=sty[k+1];s={in.ink,in.wash,in.rev,in.revw,in.rlo,in.rhi,{in.tint[0],in.tint[1],in.tint[2]},in.tintA,in.layer,in.cut,in.tmode};const Mesh&m=mesh[in.mesh];
      bool vis=!boxOut(m,in.M);if(!vis&&!(H.shadow&&in.layer==0))continue;if(in.rev<=0&&in.revw<=0)continue;
      xform(m,in.M);const u32*ix=&IX[m.io];
      if(vis)drawTris(LA[in.layer?1:0],wpos.data(),wnrm.data(),&MT[m.vo],&CP[m.vo],ix,m.ni,m.nv,k+1,in);
      if(H.shadow&&in.layer==0&&in.revw>.5f&&in.wash>.02f)shMesh(wpos.data(),ix,m.ni,m.nv,H.cutOn&&in.cut);}
    Tube T;for(u32 k=0;k<H.ncord;k++){Cord&c=cords[k];Sty&s=sty[1+H.ninst+k];s={c.ink,c.wash,c.rev,c.revw,-1e9f,1e9f,{c.tint[0],c.tint[1],c.tint[2]},c.tintA,c.layer,c.cut,c.tmode};if(c.np<2||(c.rev<=0&&c.revw<=0))continue;
      // a cord may be drawn on along its length
      std::vector<V3>&q=cpts[k];u32 np=c.np;if(c.rev<1){float tot=0;for(u32 i=1;i<np;i++){V3 d=q[i]-q[i-1];tot+=std::sqrt(dot(d,d));}float lim=tot*c.rev,ac=0;for(u32 i=1;i<np;i++){V3 d=q[i]-q[i-1];float l=std::sqrt(dot(d,d));if(ac+l>=lim){q[i]=q[i-1]+d*(l>1e-9f?(lim-ac)/l:0);np=i+1;break;}ac+=l;}if(np<2)continue;}
      tube(q.data(),np,c.r,c.mat,7,T);Inst in{};in.layer=c.layer;in.cut=c.cut;drawTris(LA[c.layer?1:0],T.p.data(),T.n.data(),T.mt.data(),T.cp.data(),T.ix.data(),T.ix.size(),T.p.size(),1+H.ninst+k,in);
      if(H.shadow&&c.layer==0&&c.wash>.02f)shMesh(T.p.data(),T.ix.data(),T.ix.size(),T.p.size(),H.cutOn&&c.cut);}
    // ------------------------------------------------------------ edges
    std::vector<u8> E[2],Q[2]; // E: heavy outlines, Q: fine lines (weights 0..255 per sub-pixel)
    V3 revd{H.revdir[0],H.revdir[1],H.revdir[2]};
    auto worldAt=[&](int x,int y,float d){float z=depthOf(d);float vx=(x+.5f-cx)/fx,vy=(cy-(y+.5f))/fy;if(H.proj==1){vx*=z;vy*=z;}return EY+RX*vx+RY*vy-RZ*z;};
    for(int l=0;l<(anyGhost?2:1);l++){Layer&L=LA[l];E[l].assign(NP,0);Q[l].assign(NP,0);
      #pragma omp parallel for schedule(dynamic,32)
      for(int y=0;y<HH-1;y++)for(int x=0;x<W-1;x++){size_t o=(size_t)y*W+x;
        for(int dir=0;dir<2;dir++){size_t q=dir?o+W:o+1;u32 ia=L.id[o],ib=L.id[q];if(!ia&&!ib)continue;u32 ca=L.cm[o],cb=L.cm[q];
          float za=ia?depthOf(L.z[o]):1e9f,zb=ib?depthOf(L.z[q]):1e9f;float wpp=H.proj==0?wpp0:wpp0*std::min(za,zb);
          int w=0,hv=0;size_t at=o;
          if(ia!=ib||((ca^cb)&0xffff0000u)){bool nearA=za<=zb;float gap=std::fabs(za-zb);at=nearA?o:q; // the nearer part owns the line
            float f=sst(3.f,11.f,gap/wpp*SS*.5f); // how far behind the other part lies: touching parts get a fine line, a part standing clear a heavy one
            hv=(int)(255*f*(nearA?1.f:.80f)); // shade lines: the right and lower edges, away from the light, are heavier
            w=(int)(205*(1-f));}
          else{if(((ca^cb)&0x8000))hv=200;
            else if(ca&0x8000)w=0; // no creases inside a cut face
            else{V3 na=unpackn(L.nr[o]),nb=unpackn(L.nr[q]);float c=dot(na,nb);if(c<.82f)w=(int)(125*sst(.82f,.40f,c)+55);
              float nv=std::fabs(dot(na,RZ));float gap=std::fabs(za-zb);float tol=wpp*(3.f+3.5f/std::max(.06f,nv));if(gap>tol){hv=std::max(hv,(int)(200*sst(tol,tol*3,gap)+40));at=za<=zb?o:q;}
              else if((ca^cb)&0x3ff)w=std::max(w,85);}}
          if(!w&&!hv)continue;
          const Sty&s=sty[L.id[at]];if(s.rev<1){V3 p=worldAt(at%W,at/W,L.z[at]);float u=(dot(p,revd)-s.rlo)/std::max(1e-6f,s.rhi-s.rlo);float nz=tab(blot,x*.11f/SS*2,y*.11f/SS*2);if(u+.10f*nz>s.rev*1.12f-.04f)continue;}
          float ik=s.ink;w=(int)(w*ik);hv=(int)(hv*ik);
          if(E[l][at]<hv)E[l][at]=(u8)hv;if(Q[l][at]<w)Q[l][at]=(u8)w;}}}
    // lines are laid down with a soft round nib: each output pixel gathers the sub-pixel marks near it
    int ow=H.W,oh=H.H;std::vector<float> ink1[2];
    {float lw=H.lineW;const int R=std::max(2,(int)std::ceil(1.35f*SS*std::max(1.f,lw*.8f)));float sgH=.58f*SS*.5f*(1+.55f*lw)+.25f,sgQ=.40f*SS*.5f+.35f;int n=2*R+SS;std::vector<float> kh(n*n),kq(n*n),kw(n*n);float sgW=sgH+.55f*SS;
      for(int j=0;j<n;j++)for(int i=0;i<n;i++){float dx=i-(n-1)*.5f,dy=j-(n-1)*.5f,r2=dx*dx+dy*dy;kh[j*n+i]=std::exp(-r2/(2*sgH*sgH))/(2*3.14159f*sgH*sgH);kq[j*n+i]=std::exp(-r2/(2*sgQ*sgQ))/(2*3.14159f*sgQ*sgQ);kw[j*n+i]=std::exp(-r2/(2*sgW*sgW))/(2*3.14159f*sgW*sgW);}
      float gH=2.6f*sgH*(.55f+.45f*lw),gQ=2.05f*sgQ;
      for(int l=0;l<(anyGhost?2:1);l++){ink1[l].assign((size_t)ow*oh,0.f);
        #pragma omp parallel for schedule(dynamic,16)
        for(int y=0;y<oh;y++)for(int x=0;x<ow;x++){float a=0,b=0,wd=0;int bx=x*SS-R,by=y*SS-R;
          for(int j=0;j<n;j++){int Y=by+j;if(Y<0||Y>=HH)continue;const u8*e=&E[l][(size_t)Y*W],*q=&Q[l][(size_t)Y*W];for(int i=0;i<n;i++){int X=bx+i;if(X<0||X>=W)continue;u8 u=e[X],v=q[X];if(u){a+=u*kh[j*n+i];wd+=u*kw[j*n+i];}if(v)b+=v*kq[j*n+i];}}
          a*=gH/255;b*=gQ/255;wd*=2.2f*sgW/255;b*=1-.85f*clamp(wd,0,1);a=a>1?1:a;b=b>.92f?.92f:b;ink1[l][(size_t)y*ow+x]=1-(1-a)*(1-b*.85f);}}}
    // pooling mask at output size: how near a part's edge
    std::vector<float> pool((size_t)ow*oh,0.f),AO((size_t)ow*oh,0.f);
    {Layer&L=LA[0];std::vector<float> t((size_t)ow*oh,0.f);
      #pragma omp parallel for
      for(int y=0;y<oh;y++)for(int x=0;x<ow;x++){int m=0;for(int j=0;j<SS;j++)for(int i=0;i<SS;i++)m=std::max(m,std::max((int)E[0][((size_t)y*SS+j)*W+x*SS+i],(int)Q[0][((size_t)y*SS+j)*W+x*SS+i]));t[(size_t)y*ow+x]=m>120?1.f:0.f;}
      int r=3;std::vector<float> t2(t.size());
      #pragma omp parallel for
      for(int y=0;y<oh;y++)for(int x=0;x<ow;x++){float s=0,w=0;for(int k=-r;k<=r;k++){int q=x+k;if(q<0||q>=ow)continue;float g=1-std::fabs((float)k)/(r+1);s+=g*t[(size_t)y*ow+q];w+=g;}t2[(size_t)y*ow+x]=s/w;}
      #pragma omp parallel for
      for(int y=0;y<oh;y++)for(int x=0;x<ow;x++){float s=0,w=0;for(int k=-r;k<=r;k++){int q=y+k;if(q<0||q>=oh)continue;float g=1-std::fabs((float)k)/(r+1);s+=g*t2[(size_t)q*ow+x];w+=g;}pool[(size_t)y*ow+x]=s/w;}
      if(H.aoA>0){std::vector<float> a0((size_t)ow*oh,0.f);
        #pragma omp parallel for schedule(dynamic,16)
        for(int y=0;y<oh;y++)for(int x=0;x<ow;x++){size_t o=((size_t)y*SS+SS/2)*W+x*SS+SS/2;if(!L.id[o])continue;float z=depthOf(L.z[o]);float wpp=(H.proj==0?wpp0:wpp0*z)*SS;float rp=clamp(H.aoR/wpp,3,48);V3 n=unpackn(L.nr[o]);V3 p=worldAt(x*SS+SS/2,y*SS+SS/2,L.z[o]);float occ=0;float rot=(hsh(x*7919+y*104729)&255)/255.f*6.283f;const int K=14;
          for(int k=0;k<K;k++){float f=(k+.5f)/K;float a=rot+k*2.39996f;float R=rp*std::sqrt(f);int qx=x+(int)std::lround(R*std::cos(a)),qy=y+(int)std::lround(R*std::sin(a));if(qx<0||qy<0||qx>=ow||qy>=oh)continue;size_t q=((size_t)qy*SS+SS/2)*W+qx*SS+SS/2;if(!L.id[q])continue;V3 s=worldAt(qx*SS+SS/2,qy*SS+SS/2,L.z[q]);V3 v=s-p;float dd=std::sqrt(dot(v,v));if(dd<1e-9f)continue;float c=dot(v,n)/dd;if(c>.12f){float rw=H.aoR*1.6f;occ+=(c-.12f)/.88f*clamp(1.4f-dd/rw,0,1);}}
          a0[(size_t)y*ow+x]=clamp(occ/K*2.6f,0,1);}
        #pragma omp parallel for
        for(int y=0;y<oh;y++)for(int x=0;x<ow;x++){size_t o=((size_t)y*SS+SS/2)*W+x*SS+SS/2;u32 id=L.id[o];if(!id)continue;float s=0,w=0;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){int qx=x+i,qy=y+j;if(qx<0||qy<0||qx>=ow||qy>=oh)continue;size_t q=((size_t)qy*SS+SS/2)*W+qx*SS+SS/2;if(L.id[q]!=id)continue;s+=a0[(size_t)qy*ow+qx];w+=1;}AO[(size_t)y*ow+x]=w>0?s/w:0;}}}
    // ------------------------------------------------------------ wash and composite
    std::vector<u8> out((size_t)ow*oh*3);std::vector<float> acc((size_t)W*3);V3 Lw=norm({H.L[0],H.L[1],H.L[2]});V3 ink{H.ink[0],H.ink[1],H.ink[2]};
    auto absorb=[](float c){return -std::log(clamp(c,.004f,.999f));};
    std::vector<V3> Km(H.nmat);for(u32 i=0;i<H.nmat;i++)Km[i]={absorb(mats[i].col[0]),absorb(mats[i].col[1]),absorb(mats[i].col[2])};
    const V3 Kn={absorb(.52f),absorb(.53f),absorb(.60f)}; // neutral tint for shadows
    auto shadeWash=[&](Layer&L,size_t o,int x,int y,const Sty&s,float ao,float pl,bool ghost,float*dens)->V3{ // returns optical depth (per channel) of the wash
      u32 cm=L.cm[o];u32 m=cm&0x3ff;if(m>=H.nmat)m=0;V3 K=Km[m];float d0=mats[m].dens;
      if(s.tintA>0){V3 kt{absorb(s.tint[0]),absorb(s.tint[1]),absorb(s.tint[2])};K=K*(1-s.tintA)+kt*s.tintA;d0=d0*(1-s.tintA)+1.f*s.tintA;}
      V3 n=unpackn(L.nr[o]);V3 w=worldAt(x,y,L.z[o]);float z=depthOf(L.z[o]);float wpp=H.proj==0?wpp0:wpp0*z;
      if(s.revw<1){float u=(dot(w,revd)-s.rlo)/std::max(1e-6f,s.rhi-s.rlo);float nz=tab(blot,x*.05f/SS*2,y*.05f/SS*2)+.5f*tab(blot,x*.17f/SS*2,y*.17f/SS*2);float k=s.revw*1.35f-.15f-(u+.16f*nz);if(k<=0)return{0,0,0};d0*=sst(0,.12f,k)*(1+.5f*(1-sst(0,.05f,k)));}
      V3 vd=H.proj==0?RZ:norm(EY-w);float nl=dot(n,Lw),nvw=std::fabs(dot(n,vd));
      float metal=mats[m].metal;float tone=.5f-.5f*nl; // 0 facing the light .. 1 facing away
      float lit=clamp(nl,0,1);float d;
      V3 h=norm(Lw+vd);float nh=clamp(dot(n,h),0,1);
      if(cm&0x8000){d=1.15f;}
      else{float base=.42f+.95f*std::pow(tone,1.25f);float hi=sst(.80f,.985f,nh)*(.35f+.5f*metal);float refl=sst(.72f,1.f,tone)*.30f*(1-nvw);d=base*(1-hi)-refl*base;
        d=.62f*d+.38f*(d<.5f?.40f+.0f*d:d<.8f?.66f:.98f); // two or three laid washes
        d*=.80f+.35f*(1-nvw);}
      float sh=0;if(H.shadow&&nl>-.05f&&!(cm&0x8000)&&!ghost)sh=shadowAt(w,n,wpp)*sst(-.05f,.15f,nl);
      // granulation, fixed to the object
      float gs=1.f/(wpp*SS);float lv=std::floor(std::log2(std::max(1e-6f,gs)))-.5f;float fr=std::pow(2.f,lv);V3 a{std::fabs(n.x),std::fabs(n.y),std::fabs(n.z)};float u,v;if(a.x>a.y&&a.x>a.z){u=w.y;v=w.z;}else if(a.y>a.z){u=w.x;v=w.z;}else{u=w.x;v=w.y;}
      float g=tab(blot,u*fr*.35f+L.id[o]*17.3f,v*fr*.35f+L.id[o]*5.7f);float gt=tab(tooth,x*1.f/SS*1.7f,y*1.f/SS*1.7f);
      float gm=1+H.gran*(.55f*g+.45f*gt);gm=clamp(gm,.25f,2.f);
      d*=d0*gm*(1+.30f*pl);
      float dn=(H.shA*sh+H.aoA*ao)*(.85f+.3f*g*H.gran);
      *dens=d;return (K*d+Kn*dn)*(s.wash*H.washG);};
    for(int y=0;y<oh;y++){float*row=nullptr;(void)row;}
    #pragma omp parallel for schedule(dynamic,8)
    for(int y=0;y<oh;y++){for(int x=0;x<ow;x++){float r=0,g=0,b=0;float pl=pool[(size_t)y*ow+x],ao=AO[(size_t)y*ow+x];V3 pp{.95f,.92f,.86f};if(PW==ow&&PH==oh){size_t q=((size_t)y*ow+x)*3;pp={paper[q],paper[q+1],paper[q+2]};}
        float tt=tab(tooth,x*1.3f,y*1.3f),gk=0;
        for(int j=0;j<SS;j++)for(int i=0;i<SS;i++){int X=x*SS+i,Y=y*SS+j;size_t o=(size_t)Y*W+X;V3 c=pp;u32 id=LA[0].id[o];float den=0;
            if(id){const Sty&s=sty[id];V3 od=shadeWash(LA[0],o,X,Y,s,ao,pl,false,&den);
              c={c.x*std::exp(-od.x),c.y*std::exp(-od.y),c.z*std::exp(-od.z)};
              if(LA[0].cm[o]&0x8000&&H.hatch>0&&s.revw>.5f){float k=((X+((LA[0].cm[o]>>16)&1||(id&1)?1:-1)*Y)/(float)SS)/H.hatch;k-=std::floor(k);float hh=sst(.16f,.05f,std::fabs(k-.5f));c=c*(1-.5f*hh)+ink*(.5f*hh);}}
            if(anyGhost){u32 gi=LA[1].id[o];if(gi){bool front=!id||LA[1].z[o]>LA[0].z[o];if(front){const Sty&s=sty[gi];float k=id?H.ghostFront:1.f;gk+=k;
                  if(H.ghostWash>0&&s.wash>0){float dd;V3 od=shadeWash(LA[1],o,X,Y,s,0,0,true,&dd)*(H.ghostWash*k);c={c.x*std::exp(-od.x),c.y*std::exp(-od.y),c.z*std::exp(-od.z)};}}}}
            r+=c.x;g+=c.y;b+=c.z;}
        {float k2=1.f/(SS*SS);r*=k2;g*=k2;b*=k2;gk*=k2;
         if(anyGhost){float a=clamp(ink1[1][(size_t)y*ow+x]*H.ghostInk*gk*clamp(1+.35f*tt,0,1.4f),0,1);r=r*(1-a)+ink.x*a;g=g*(1-a)+ink.y*a;b=b*(1-a)+ink.z*a;}
         float a=clamp(ink1[0][(size_t)y*ow+x]*H.inkA*clamp(1+.20f*tt,0,1.25f),0,1);r=r*(1-a)+ink.x*a;g=g*(1-a)+ink.y*a;b=b*(1-a)+ink.z*a;}
        float k=255.f;size_t q=((size_t)y*ow+x)*3;out[q]=(u8)clamp(r*k+.5f,0,255);out[q+1]=(u8)clamp(g*k+.5f,0,255);out[q+2]=(u8)clamp(b*k+.5f,0,255);}}
    fwrite(out.data(),1,out.size(),stdout);
    if(H.flags&1){std::vector<u32> io_((size_t)ow*oh);for(int y=0;y<oh;y++)for(int x=0;x<ow;x++){size_t o=((size_t)y*SS+SS/2)*W+x*SS+SS/2;u32 a=LA[0].id[o];if(!a&&anyGhost)a=LA[1].id[o];io_[(size_t)y*ow+x]=a;}fwrite(io_.data(),4,io_.size(),stdout);}
    if(H.flags&2){std::vector<float> zo((size_t)ow*oh);for(int y=0;y<oh;y++)for(int x=0;x<ow;x++){size_t o=((size_t)y*SS+SS/2)*W+x*SS+SS/2;zo[(size_t)y*ow+x]=LA[0].id[o]?depthOf(LA[0].z[o]):1e9f;}fwrite(zo.data(),4,zo.size(),stdout);}
    fflush(stdout);}
}
