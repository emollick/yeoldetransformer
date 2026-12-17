// train.c: the trainer of the page, compiled to WebAssembly (build.sh). Full batch: every step reads all examples.
#define __builtin_log(x) flog_(x)
typedef double dd;
static inline double flog_(double x){union{double v;unsigned long long i;}u;u.v=x;int e=(int)((u.i>>52)&2047)-1023;u.i=(u.i&0xFFFFFFFFFFFFFULL)|0x3FF0000000000000ULL;double m=u.v;if(m>1.41421356){m*=.5;e++;}double t=(m-1)/(m+1),s=t*t;return e*.6931471805599453+2*t*(1+s*(1./3+s*(1./5+s*(1./7+s*(1./9+s*(1./11+s/13))))));}
void*memset(void*d,int c,unsigned long n){unsigned char*p=d;while(n--)*p++=(unsigned char)c;return d;}
void*memcpy(void*d,const void*s,unsigned long n){unsigned char*p=d;const unsigned char*q=s;while(n--)*p++=*q++;return d;}
#include "tr.h"
#define EX(n) __attribute__((export_name(#n)))
static Par P,G,M;static Ex D[MAXB];static int ND;static int OK[MAXB];
EX(params) f*params(void){return (f*)&P;}
EX(moment) f*moment(void){return (f*)&M;}
EX(grad) f*grad(void){return (f*)&G;}
EX(examples) int*examples(void){return (int*)D;}        // 18 ints each: n, 16 words, next word
EX(right) int*right(void){return OK;}
EX(begin) void begin(int n){initpos();ND=n;f*m=(f*)&M;for(int i=0;i<(int)NP;i++)m[i]=0;}
static Lc o={6,.3f,.6f,1,1,1,2.5f,1.f/24};
EX(measure) f measure(void){int k;f g;forward(&P,D,ND);f l=lossgrad(D,ND,&o,&k,&g);for(int e=0;e<ND;e++)OK[e]=W.best[e]==D[e].t;return l;}
// one step: read every example, find the corrections, turn every number a little. Returns the mean loss before the step
EX(step) f step(f lr,f mom,f gain,f decay){int k;f mg;f*g=(f*)&G,*m=(f*)&M,*p=(f*)&P;for(int i=0;i<(int)NP;i++)g[i]=0;forward(&P,D,ND);f l=lossgrad(D,ND,&o,&k,&mg);for(int e=0;e<ND;e++)OK[e]=W.best[e]==D[e].t;backward(&P,D,ND,&o,&G);
  for(int i=0;i<(int)NP;i++){m[i]=mom*m[i]+(1-mom)*g[i];p[i]=cl1(p[i]-lr*(cl1(gain*m[i])+decay*p[i]));}return l;} // no screw, pulley or rod can stand beyond -1 or +1; decay: each number is also drawn back towards 0
