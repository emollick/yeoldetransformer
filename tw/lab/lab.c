#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include "tr.h"
static const char*VOC[]={"IS","THE","?","GREAT","QUESTION","!",".","NOT","PERHAPS","TEA","CAT","MOON","TRAIN","QUEEN","CHEESE","GHOST","EGG","HOT","LATE","ASLEEP","ROUND","REAL","HUNGRY","MINE"};
static char FX[8][8]={"YPNNYNN","PNYPYYN","NNPYYNP","PYNNPNN","PNPNYNN","NNNYPNY","NYNNPPN","YPNPYNY"};
static Ex D[MAXB];static int ND;static int QA[56][15],QL[56];
static void data(void){int k=0;ND=0;for(int n=0;n<8;n++)for(int a=0;a<7;a++){int s[16],l=0;s[l++]=0;s[l++]=1;s[l++]=9+n;s[l++]=17+a;s[l++]=2;s[l++]=3;s[l++]=4;s[l++]=5;s[l++]=1;s[l++]=9+n;s[l++]=0;char c=FX[n][a];if(c=='N')s[l++]=7;if(c=='P')s[l++]=8;s[l++]=17+a;s[l++]=6;QL[k]=l;memcpy(QA[k],s,sizeof(int)*l);k++;
  for(int m=5;m<l;m++){Ex*e=D+ND++;e->n=m;for(int j=0;j<m;j++)e->ctx[j]=s[j];e->t=s[m];}}}
static unsigned long long rs;static double rnd(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (rs>>11)*(1.0/9007199254740992.0);}
static double gauss(void){double a=rnd(),b=rnd();if(a<1e-300)a=1e-300;return sqrt(-2*log(a))*cos(6.283185307179586*b);}
static void init(Par*p,int seed,double s1,double s2,double eb){rs=0x9E3779B97F4A7C15ULL*(seed+1)^0xD1B54A32D192ED03ULL;for(int i=0;i<20;i++)rnd();f*K=&p->K[0][0];int n=NV*13;for(int i=0;i<n;i++)K[i]=(f)(rnd()*2*eb-eb);for(int i=0;i<NH*8;i++)(&p->W1[0][0])[i]=cl1(gauss()*s1);for(int i=0;i<NH;i++)p->b[i]=rnd()*.5;for(int i=0;i<NV*NH;i++)(&p->W2[0][0])[i]=cl1(gauss()*s2);for(int i=0;i<NV;i++)p->c[i]=0;}
// greedy answers to all 56 questions
static int facts(const Par*p,int*gq){int ok=0,g=0;Ex x;for(int k=0;k<56;k++){x.n=5;memcpy(x.ctx,QA[k],5*sizeof(int));x.t=0;int out[12],m=0;while(x.n<15){forward(p,&x,1);int b=0;for(int v=1;v<NV;v++)if(W.L[v][0]>W.L[b][0])b=v;out[m++]=b;x.ctx[x.n++]=b;if(b==6)break;}
  int L=QL[k]-5;if(m==L&&!memcmp(out,QA[k]+5,L*sizeof(int)))ok++;if(m>=3&&out[0]==3&&out[1]==4&&out[2]==5)g++;}if(gq)*gq=g;return ok;}
static double arg(int c,char**v,const char*k,double d){for(int i=1;i<c-1;i++)if(!strcmp(v[i],k))return atof(v[i+1]);return d;}
int main(int argc,char**argv){
  initpos();data();
  int s0=arg(argc,argv,"-s0",0),sn=arg(argc,argv,"-sn",8),steps=arg(argc,argv,"-n",10000),B=arg(argc,argv,"-B",0),alg=arg(argc,argv,"-alg",0),verbose=arg(argc,argv,"-v",0);
  double lr=arg(argc,argv,"-lr",.012),lr1=arg(argc,argv,"-lr1",1e-4),mom=arg(argc,argv,"-mom",.9),s1=arg(argc,argv,"-s1",.4),s2=arg(argc,argv,"-s2",.3),eb=arg(argc,argv,"-eb",1),b2=arg(argc,argv,"-b2",.999),pw=arg(argc,argv,"-pw",1),noise=arg(argc,argv,"-noise",0),warm=arg(argc,argv,"-warm",0);
  f le=arg(argc,argv,"-le",1),l1=arg(argc,argv,"-l1",1),l2=arg(argc,argv,"-l2",1),lb=arg(argc,argv,"-lb",1);int rt=arg(argc,argv,"-rt",0);
  Lc o={arg(argc,argv,"-beta",6),arg(argc,argv,"-mg",.5),arg(argc,argv,"-mgw",.6),arg(argc,argv,"-xlim",1),arg(argc,argv,"-xw",1),arg(argc,argv,"-yw",1),arg(argc,argv,"-llim",2.5),arg(argc,argv,"-lw",1./24)};
  int fullb=(B==0||B>=ND);if(fullb)B=ND;
  int good=0;double tg=0;
  if(arg(argc,argv,"-check",0)){ // gradient check
    Par p,g;init(&p,3,s1,s2,.9);Lc q=o;q.mgw=0;q.lw=0;q.xw=0;q.yw=0;memset(&g,0,sizeof g);forward(&p,D,ND);f l0=lossgrad(D,ND,&q,0,0);backward(&p,D,ND,&q,&g);double worst=0;f*pp=(f*)&p,*gg=(f*)&g;
    for(int i=0;i<(int)NP;i+=7){f k=pp[i];double h=2e-3;pp[i]=k+h;forward(&p,D,ND);double a=lossgrad(D,ND,&q,0,0);pp[i]=k-h;forward(&p,D,ND);double b=lossgrad(D,ND,&q,0,0);pp[i]=k;double n=(a-b)/(2*h);if(fabs(n-gg[i])>.02*fmax(.05,fabs(n)))printf("i %d num %.5f ana %.5f\n",i,n,gg[i]);worst=fmax(worst,fabs(n-gg[i]));}printf("loss %f worst %g\n",l0,worst);return 0;}
  struct timespec ta,tb;
  for(int s=s0;s<s0+sn;s++){Par p,g,m,v;if(rt){rs=77777ULL*(s+1)+12345;for(int i=0;i<30;i++)rnd();for(int n=0;n<8;n++)for(int a=0;a<7;a++)FX[n][a]="YNP"[(int)(rnd()*3)];data();if(fullb)B=ND;}init(&p,s,s1,s2,eb);memset(&m,0,sizeof m);memset(&v,0,sizeof v);f*P=(f*)&p,*G=(f*)&g,*M=(f*)&m,*U=(f*)&v;int nc=NV*13+NH*8; // clamp ranges: tablets + W1, W2
    static Ex bx[MAXB];int perm[MAXB];for(int i=0;i<ND;i++)perm[i]=i;int at=ND;int first=-1,hold=-1;double lsum=0;clock_gettime(CLOCK_MONOTONIC,&ta);
    for(int st=0;st<steps;st++){
      const Ex*E=D;if(B<ND){for(int i=0;i<B;i++){if(at>=ND){for(int k=ND-1;k>0;k--){int j=rnd()*(k+1);int t=perm[k];perm[k]=perm[j];perm[j]=t;}at=0;}bx[i]=D[perm[at++]];}E=bx;}
      memset(&g,0,sizeof g);forward(&p,E,B);int ok;f mg;f ls=lossgrad(E,B,&o,&ok,&mg);backward(&p,E,B,&o,&g);lsum+=ls;
      double fr=(double)st/steps,L=lr1+(lr-lr1)*pow(1-fr,pw);if(warm>0&&st<warm)L*=(st+1)/warm;
      if(alg==0){double c1=1-pow(.9,st+1),c2=1-pow(b2,st+1);for(int i=0;i<(int)NP;i++){M[i]=.9f*M[i]+.1f*G[i];U[i]=b2*U[i]+(1-b2)*G[i]*G[i];P[i]-=L*(M[i]/c1)/(sqrtf(U[i]/c2)+1e-8f);}}
      else if(alg==1){int a=NV*13,b=a+NH*8,c=b+NH,d=c+NV*NH;for(int i=0;i<(int)NP;i++){f k=i<a?le:i<b?l1:i<c?lb:i<d?l2:lb;M[i]=mom*M[i]+G[i];P[i]-=L*k*M[i];}}
      else if(alg==2){f ga=arg(argc,argv,"-gain",30);int a=NV*13,b=a+NH*8,c=b+NH,d=c+NV*NH;for(int i=0;i<(int)NP;i++){f k=i<a?le:i<b?l1:i<c?lb:i<d?l2:lb;M[i]=mom*M[i]+(1-mom)*G[i];P[i]-=L*k*cl1(ga*M[i]);}}
      if(noise>0)for(int i=0;i<(int)NP;i++)P[i]+=noise*L*gauss();
      for(int i=0;i<nc;i++){f q=cl1(P[i]);if(q!=P[i]){P[i]=q;if(alg==1)M[i]=0;}}f*w2=&p.W2[0][0];for(int i=0;i<NV*NH;i++){f q=cl1(w2[i]);if(q!=w2[i]){w2[i]=q;if(alg==1)M[w2-P+i]=0;}}
      if((st+1)%(steps>=2000?50:10)==0||st==steps-1){int gq;int F=facts(&p,&gq);if(F==56){if(first<0)first=st+1;if(hold<0)hold=st+1;}else hold=-1;if(verbose&&(st+1)%(int)(verbose)==0)printf("  %6d loss %.4f facts %d gq %d ok %d/%d gap %.3f\n",st+1,lsum/((st+1)%(int)verbose?1:verbose),F,gq,ok,B,mg),lsum=0;}
    }
    clock_gettime(CLOCK_MONOTONIC,&tb);double sec=tb.tv_sec-ta.tv_sec+1e-9*(tb.tv_nsec-ta.tv_nsec);tg+=sec;
    forward(&p,D,ND);int ok;f mg;f ls=lossgrad(D,ND,&o,&ok,&mg);int gq,F=facts(&p,&gq);f xm=0,ym=0,lo=0,hi=0;for(int e=0;e<ND;e++){for(int i=0;i<4;i++)xm=fmaxf(xm,fabsf(W.u[i][e]));}forward(&p,D,ND);for(int e=0;e<ND;e++){for(int h=0;h<NH;h++)ym=fmaxf(ym,W.y[h][e]);for(int v=0;v<NV;v++){lo=fminf(lo,W.L[v][e]);hi=fmaxf(hi,W.L[v][e]);}}
    {const char*od=getenv("OUT");if(od){char fn[200];sprintf(fn,"%s/s%d.json",od,s);FILE*q=fopen(fn,"w");
#define DUMP(nm,a,r,cc) fprintf(q,"\"%s\":[",nm);for(int i=0;i<r;i++){fprintf(q,i?",[":"[");for(int j=0;j<cc;j++)fprintf(q,j?",%.7g":"%.7g",a[i][j]);fprintf(q,"]");}fprintf(q,"],");
      fprintf(q,"{");DUMP("K",p.K,NV,2)DUMP("Q",p.Q,NV,3)DUMP("V",p.V,NV,4)DUMP("R",p.R,NV,4)DUMP("W1",p.W1,NH,8)DUMP("W2",p.W2,NV,NH)
      fprintf(q,"\"b\":[");for(int i=0;i<NH;i++)fprintf(q,i?",%.7g":"%.7g",p.b[i]);fprintf(q,"],\"c\":[");for(int i=0;i<NV;i++)fprintf(q,i?",%.7g":"%.7g",p.c[i]);fprintf(q,"],\"gap\":%.4f}",mg);fclose(q);}}
    if(F==56)good++;printf("seed %d facts %d acc %.4f gap %.3f loss %.4f first56 %d hold %d x %.2f y %.2f L %.2f %.2f  %.2fs %.3f ms/step\n",s,F,(double)ok/ND,mg,ls,first,hold,xm,ym,lo,hi,sec,sec/steps*1e3);fflush(stdout);
  }
  printf("GOOD %d / %d  ND %d  mean %.2fs\n",good,sn,ND,tg/sn);
}
