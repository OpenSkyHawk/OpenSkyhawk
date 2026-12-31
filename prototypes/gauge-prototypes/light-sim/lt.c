#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <pthread.h>
#include <stdint.h>
typedef float F; typedef struct{double x,y,z;}V;
static V v(double a,double b,double c){V r={a,b,c};return r;} 
#define ADD(a,b) v((a).x+(b).x,(a).y+(b).y,(a).z+(b).z)
#define MUL(a,s) v((a).x*(s),(a).y*(s),(a).z*(s))
#define DOT(a,b) ((a).x*(b).x+(a).y*(b).y+(a).z*(b).z)
static V X(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
int nt,nb,ng;int*med;F*cen,*T,*R;int*A;
typedef struct{F lo[3],hi[3];int l,r,s,n;}N; typedef struct{N*n;int nn;int*ix;}B; B glob,*per;
static F ctr(int t,int a){return T[9*t+a]+T[9*t+3+a]+T[9*t+6+a];}
static int ax;static int cmp(const void*a,const void*b){F x=ctr(*(int*)a,ax),y=ctr(*(int*)b,ax);return x<y?-1:x>y;}
static int build(B*b,int s,int n){int me=b->nn++;N*q=b->n+me;for(int a=0;a<3;a++){q->lo[a]=1e9;q->hi[a]=-1e9;}
 F cl[3]={1e9,1e9,1e9},ch[3]={-1e9,-1e9,-1e9};
 for(int i=s;i<s+n;i++)for(int a=0;a<3;a++){for(int k=0;k<3;k++){F x=T[9*b->ix[i]+3*k+a];if(x<q->lo[a])q->lo[a]=x;if(x>q->hi[a])q->hi[a]=x;}F c=ctr(b->ix[i],a);if(c<cl[a])cl[a]=c;if(c>ch[a])ch[a]=c;}
 for(int a=0;a<3;a++){q->lo[a]-=1e-4;q->hi[a]+=1e-4;}
 q->s=s;q->n=n;q->l=-1;if(n<=4)return me;ax=0;for(int a=1;a<3;a++)if(ch[a]-cl[a]>ch[ax]-cl[ax])ax=a;
 qsort(b->ix+s,n,4,cmp);int h=n/2;int l=build(b,s,h);int r=build(b,s+h,n-h);b->n[me].l=l;b->n[me].r=r;b->n[me].n=0;return me;}
/* side: +1 only faces met from outside, -1 only from inside */
static int hit(B*b,V o,V d,double*tm,int side){double ix=1/d.x,iy=1/d.y,iz=1/d.z;int st[64],sp=0,best=-1;st[sp++]=0;
 while(sp){N*q=b->n+st[--sp];double a=(q->lo[0]-o.x)*ix,c=(q->hi[0]-o.x)*ix,t0=fmin(a,c),t1=fmax(a,c);a=(q->lo[1]-o.y)*iy;c=(q->hi[1]-o.y)*iy;t0=fmax(t0,fmin(a,c));t1=fmin(t1,fmax(a,c));a=(q->lo[2]-o.z)*iz;c=(q->hi[2]-o.z)*iz;t0=fmax(t0,fmin(a,c));t1=fmin(t1,fmax(a,c));
  if(t1<fmax(t0,0)||t0>*tm)continue;if(q->l>=0){st[sp++]=q->l;st[sp++]=q->r;continue;}
  for(int i=q->s;i<q->s+q->n;i++){int t=b->ix[i];F*p=T+9*t;V e1=v(p[3]-p[0],p[4]-p[1],p[5]-p[2]),e2=v(p[6]-p[0],p[7]-p[1],p[8]-p[2]);V h=X(d,e2);double det=DOT(e1,h);if(det*side<1e-14)continue;double f=1/det;V s=v(o.x-p[0],o.y-p[1],o.z-p[2]);double u=f*DOT(s,h);if(u<0||u>1)continue;V k=X(s,e1);double w=f*DOT(d,k);if(w<0||u+w>1)continue;double tt=f*DOT(e2,k);if(tt>1e-9&&tt<*tm){*tm=tt;best=t;}}}
 return best;}
static uint64_t nx(uint64_t*s){uint64_t x=*s;x^=x>>12;x^=x<<25;x^=x>>27;*s=x;return x*2685821657736338717ULL;}
#define U ((nx(s)>>11)*0x1.0p-53)
static V norm(V a){return MUL(a,1/sqrt(DOT(a,a)));}
static V nrm(int t){F*p=T+9*t;return norm(X(v(p[3]-p[0],p[4]-p[1],p[5]-p[2]),v(p[6]-p[0],p[7]-p[1],p[8]-p[2])));}
static V lamb(V n,uint64_t*s){double z=2*U-1,a=2*M_PI*U,r=sqrt(1-z*z);return norm(ADD(n,v(r*cos(a)*.999999,r*sin(a)*.999999,z*.999999)));}
static V iso(uint64_t*s){double z=2*U-1,a=2*M_PI*U,r=sqrt(1-z*z);return v(r*cos(a),r*sin(a),z);}
static double fres(double c,double n1,double n2,double*ct){double k=n1/n2,s2=k*k*(1-c*c);if(s2>=1)return 1;*ct=sqrt(1-s2);double a=(n1*c-n2**ct)/(n1*c+n2**ct),b=(n1**ct-n2*c)/(n1**ct+n2*c);return(a*a+b*b)/2;}
double ms[8],ma[8];
#define PX 680
#define PY 640
#define SC 5.0
enum{EDGE_IN,EDGE_OUT,DIAL,LABEL,RING,OTHERF,BACK,LOST,NQ};
typedef struct{uint64_t seed;long n;int g;double q[8];double ang[72];double dang[72];float*img;float*glow;double*abs;}J;
int nled[4];int*led[4];double*lar[4];int dif=-1,facei=-1;int*isdial,*isring;double ZF;
static void*run(void*p){J*j=p;uint64_t S=j->seed,*s=&S;int g=j->g;double cx=cen[3*g],cy=cen[3*g+1];
 for(long i=0;i<j->n;i++){double u=U*lar[g][nled[g]-1];int lo=0,hi=nled[g]-1;while(lo<hi){int m=(lo+hi)/2;if(lar[g][m]<u)lo=m+1;else hi=m;}int t=led[g][lo];F*q=T+9*t;double a=sqrt(U),b=U;
  V o=v(q[0]*(1-a)+q[3]*a*(1-b)+q[6]*a*b,q[1]*(1-a)+q[4]*a*(1-b)+q[7]*a*b,q[2]*(1-a)+q[5]*a*(1-b)+q[8]*a*b),n=nrm(t),d=lamb(n,s);double w=1;int in=-1,last=-1;V ls=o;
  for(int bc=0;bc<20000;bc++){
   if(w<.02){if(U<.2)w*=5;else break;}
   V oo=ADD(o,MUL(d,-2e-4));double tm=1e9;
   if(in>=0){int m=med[in];double sc=ms[m]>0?-log(1-U)/ms[m]:1e9;tm=sc+2e-4;int h=hit(per+in,oo,d,&tm,-1);double L=tm-2e-4;if(L<0)L=0;double w2=w*exp(-ma[m]*L);
     if(in==dif){double x=o.x+d.x*L/2,y=o.y+d.y*L/2;int ix=(x+68)*SC,iy=(y+64)*SC;if(ix>=0&&ix<PX&&iy>=0&&iy<PY)j->glow[iy*PX+ix]+=w*L;}
     j->abs[in]+=w-w2;w=w2;o=ADD(oo,MUL(d,tm));
     if(h<0){if(sc>1e8)break;d=iso(s);continue;}
     V n=nrm(h);if(A[3*h+2]==1){j->abs[in]+=w;break;}
     double c=DOT(d,n),ct;double r=fres(c,1.49,1,&ct);if(U<r){d=norm(ADD(d,MUL(n,-2*c)));o=ADD(o,MUL(n,-1e-6));continue;}
     if(in==dif&&fabs(n.z)<.5&&hypot(o.x-cx,o.y-cy)<28)j->q[EDGE_OUT]+=w;
     d=norm(ADD(MUL(d,1.49),MUL(n,ct-1.49*c)));last=in;ls=o;in=-1;continue;}
   int h=hit(&glob,oo,d,&tm,1);
   if(h<0){int k=d.z<0?BACK:last<0?OTHERF:isdial[last]==1?DIAL:last==facei?LABEL:isring[last]?RING:OTHERF;
     if(d.z>0&&o.z<ZF-9)k=LOST; j->q[k]+=w;
     if(k==DIAL&&hypot(o.x-cx,o.y-cy)<25){double an=atan2(o.y-cy,o.x-cx)*180/M_PI;if(an<0)an+=360;j->dang[((int)(an/5))%72]+=w;}
     if(d.z>.8){int ix=(ls.x+68)*SC,iy=(ls.y+64)*SC;if(ix>=0&&ix<PX&&iy>=0&&iy<PY)j->img[iy*PX+ix]+=w;}break;}
   o=ADD(oo,MUL(d,tm));int bd=A[3*h];V n=nrm(h);double c=-DOT(d,n),ct;
   if(med[bd]==0||A[3*h+2]==1){double r=A[3*h+2]==1?.04:R[h];j->abs[bd]+=w*(1-r);w*=r;d=lamb(n,s);o=ADD(o,MUL(n,3e-4));last=bd;ls=o;continue;}
   double r=fres(c,1,1.49,&ct);if(U<r){d=norm(ADD(d,MUL(n,2*c)));o=ADD(o,MUL(n,3e-4));if(isdial[bd]!=2){last=bd;ls=o;}continue;}
   if(bd==dif&&fabs(n.z)<.5&&hypot(o.x-cx,o.y-cy)<28){j->q[EDGE_IN]+=w;double an=atan2(o.y-cy,o.x-cx)*180/M_PI;if(an<0)an+=360;j->ang[((int)(an/5))%72]+=w;}
   d=norm(ADD(MUL(d,1/1.49),MUL(n,c/1.49-ct)));int keep=last;in=bd;if(isdial[bd]==2){/* window: pass, remember what is behind */ 
     double t2=1e9;V o2=ADD(o,MUL(d,-2e-4));int h2=hit(per+bd,o2,d,&t2,-1);if(h2<0){in=-1;last=keep;continue;}V n2=nrm(h2);o=ADD(o2,MUL(d,t2));double c2=DOT(d,n2),ct2;double r2=fres(c2,1.49,1,&ct2);in=-1;if(r2>=1){j->abs[bd]+=w;break;}w*=1-r2;d=norm(ADD(MUL(d,1.49),MUL(n2,ct2-1.49*c2)));last=keep;}
  }}
 return 0;}
static void slab(double mus,double mua,double th,double*T_,double*R_){uint64_t S=88172645463325252ULL,*s=&S;int n=200000;double t=0,r=0;for(int i=0;i<n;i++){double z=0,c=1,w=1,ct;if(U<fres(1,1,1.49,&ct)){r++;continue;}for(;;){double L=-log(1-U)/mus,zz=z+c*L;if(zz>0&&zz<th){z=zz;w*=exp(-mua*L);c=2*U-1;}else{double e=(zz<=0?-z:th-z)/c;w*=exp(-mua*e);z=zz<=0?0:th;if(U<fres(fabs(c),1.49,1,&ct))c=-c;else{if(z>0)t+=w;else r+=w;break;}}if(w<1e-3)break;}}*T_=t/n;*R_=r/n;}
int main(int c,char**a){
 double aw=atof(a[4]),Ttarget=.5,lo=.05,hi=10,t,r;ma[2]=ma[3]=aw;for(int i=0;i<16;i++){double m=sqrt(lo*hi);slab(m,aw,3.175,&t,&r);if(t>Ttarget)lo=m;else hi=m;}ms[2]=ms[3]=lo*(1);fprintf(stderr,"2447: mus' %.3f/mm mua %.4f -> T %.2f R %.2f\n",lo,aw,t,r);
 ms[3]=lo*atof(a[5]);slab(ms[3],aw,1.5875,&t,&r);fprintf(stderr,"1/16 white core: T %.2f R %.2f\n",t,r);
 ms[4]=atof(a[6]);ma[4]=.02;slab(ms[4],ma[4],1.5,&t,&r);fprintf(stderr,"white PETG 1.5 mm: T %.2f R %.2f\n",t,r);
 ms[1]=atof(a[7]);ma[1]=.005;
 FILE*f=fopen(a[1],"rb");int h[3];fread(h,4,3,f);nt=h[0];nb=h[1];ng=h[2];med=malloc(4*nb);cen=malloc(12*ng);T=malloc(36L*nt);A=malloc(12L*nt);R=malloc(4L*nt);fread(med,4,nb,f);fread(cen,12,ng,f);fread(T,36,nt,f);fread(A,12,nt,f);fread(R,4,nt,f);fclose(f);
 char(*nm)[64]=calloc(nb,64);f=fopen(a[2],"r");for(int i=0;i<nb;i++)fscanf(f,"%63s",nm[i]);fclose(f);isdial=calloc(nb,4);isring=calloc(nb,4);
 for(int i=0;i<nb;i++){if(!strcmp(nm[i],"diffuser"))dif=i;if(!strcmp(nm[i],"face"))facei=i;if(strstr(nm[i],".dial"))isdial[i]=1;if(strstr(nm[i],".window"))isdial[i]=2;if(strstr(nm[i],"front_ring"))isring[i]=1;}
 ZF=-1e9;for(int i=0;i<nt*3;i++)if(T[3*i+2]>ZF)ZF=T[3*i+2];
 int*al=malloc(4*nt);for(int i=0;i<nt;i++)al[i]=i;glob.ix=al;glob.n=malloc(sizeof(N)*(2L*nt+2));build(&glob,0,nt);per=calloc(nb,sizeof(B));
 for(int b=0;b<nb;b++)if(med[b]){int k=0;for(int i=0;i<nt;i++)k+=A[3*i]==b;per[b].ix=malloc(4*k);per[b].n=malloc(sizeof(N)*(2*k+2));k=0;for(int i=0;i<nt;i++)if(A[3*i]==b)per[b].ix[k++]=i;build(per+b,0,k);}
 long NP=atof(a[3]);
 for(int g=0;g<ng;g++){int k=0;for(int i=0;i<nt;i++)k+=A[3*i+1]==g&&A[3*i+2]==2;nled[g]=k;led[g]=malloc(4*k+4);lar[g]=malloc(8*k+8);k=0;double s=0;for(int i=0;i<nt;i++)if(A[3*i+1]==g&&A[3*i+2]==2){F*p=T+9*i;V x=X(v(p[3]-p[0],p[4]-p[1],p[5]-p[2]),v(p[6]-p[0],p[7]-p[1],p[8]-p[2]));s+=sqrt(DOT(x,x));led[g][k]=i;lar[g][k++]=s;}}
 FILE*im=fopen(a[8],"wb");
 for(int g=0;g<ng;g++){if(!nled[g])continue;enum{TH=8};J j[TH];pthread_t th[TH];for(int i=0;i<TH;i++){memset(j+i,0,sizeof(J));j[i].seed=1234567+g*1000003+i*7919;j[i].seed*=0x9E3779B97F4A7C15ULL;j[i].n=NP/TH;j[i].g=g;j[i].img=calloc(PX*PY,4);j[i].glow=calloc(PX*PY,4);j[i].abs=calloc(nb,8);pthread_create(th+i,0,run,j+i);}
  for(int i=0;i<TH;i++){pthread_join(th[i],0);if(i){for(int k=0;k<NQ;k++)j[0].q[k]+=j[i].q[k];for(int k=0;k<72;k++){j[0].ang[k]+=j[i].ang[k];j[0].dang[k]+=j[i].dang[k];}for(int k=0;k<PX*PY;k++){j[0].img[k]+=j[i].img[k];j[0].glow[k]+=j[i].glow[k];}for(int k=0;k<nb;k++)j[0].abs[k]+=j[i].abs[k];}}
  double n=(NP/TH)*TH;printf("{\"g\":%d,\"q\":[",g);for(int k=0;k<NQ;k++)printf("%s%.6f",k?",":"",j[0].q[k]/n);printf("],\"ang\":[");for(int k=0;k<72;k++)printf("%s%.7f",k?",":"",j[0].ang[k]/n);printf("],\"dang\":[");for(int k=0;k<72;k++)printf("%s%.7f",k?",":"",j[0].dang[k]/n);printf("],\"abs\":{");int fst=1;for(int k=0;k<nb;k++)if(j[0].abs[k]/n>.002){printf("%s\"%s\":%.4f",fst?"":",",nm[k],j[0].abs[k]/n);fst=0;}printf("}}\n");fflush(stdout);
  for(int k=0;k<PX*PY;k++){j[0].img[k]/=n;j[0].glow[k]/=n;}fwrite(j[0].img,4,PX*PY,im);fwrite(j[0].glow,4,PX*PY,im);}
 fclose(im);}
