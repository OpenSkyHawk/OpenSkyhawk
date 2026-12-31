#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define N 500
#define NN (N*N)
#define G 0.1
#define O (-25.0)
#define CL 0.205
#define NC 6
static float VIA=14;static int CAP=8;static float HI=1.5;
static float WD[NC]={.2,.3,.5,1.0,.6,.8};
static float PEN[4]={1,1.25,1.6,2.1};
typedef struct{int l,net,t,n;float*p;}S; S*sh;int ns,nn; float*eg;int ne; int maxw[400];float vd[400];
static float *D1[2],*D2[2],*VP;static int*W1[2];static unsigned char*cnt[NC][2];static float*H[2];
static int*own; /* shape idx cells */
static double psd(float*p,int n,double x,double y){double m=1e9;int in=0;for(int i=0,j=n-1;i<n;j=i++){double ax=p[2*j],ay=p[2*j+1],bx=p[2*i],by=p[2*i+1],dx=bx-ax,dy=by-ay,t=((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy+1e-12);t=t<0?0:t>1?1:t;double d=hypot(x-ax-t*dx,y-ay-t*dy);if(d<m)m=d;if((ay>y)!=(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)in=!in;}return in?-m:m;}
static inline float fd(int l,int c,int net){return W1[l][c]!=net?D1[l][c]:D2[l][c];}
typedef struct{int c,l,w;}P; /* w class; */
typedef struct{int n,cap;P*p;}Path; /* sequence with breaks: w=-1 marks start */
typedef struct{int np;Path*ph;int nv;int*v;int ns;int*s;}Net; Net*net;
static unsigned*mark;static unsigned mk=0;
static void stamp(Net*q,int cls,int l,int c,double r){int R=(int)(r/G);int cx=c%N,cy=c/N;double r2=r*r/(G*G);for(int y=-R;y<=R;y++)for(int x=-R;x<=R;x++){if(x*x+y*y>=r2-1e-6)continue;int X=cx+x,Y=cy+y;if(X<0||Y<0||X>=N||Y>=N)continue;int k=(cls*2+l)*NN+Y*N+X;if(mark[k]==mk)continue;mark[k]=mk;cnt[cls][l][Y*N+X]++;if(q->ns%4096==0)q->s=realloc(q->s,4*(q->ns+4096));q->s[q->ns++]=k;}}
static void unstamp(Net*q){for(int i=0;i<q->ns;i++){int k=q->s[i];cnt[k/NN/2][(k/NN)%2][k%NN]--;}q->ns=0;}
static void restamp(int n){Net*q=net+n;mk++;q->ns=0;for(int i=0;i<q->np;i++)for(int j=0;j<q->ph[i].n;j++){P*p=q->ph[i].p+j;for(int c=0;c<NC;c++)stamp(q,c,p->l,p->c,(WD[p->w]+WD[c])/2+CL);}
 for(int i=0;i<q->nv;i++)for(int c=0;c<NC;c++)for(int l=0;l<2;l++)stamp(q,c,l,q->v[i],(vd[n]+WD[c])/2+CL);}
typedef struct{float d;int s;}Hh;static Hh*hp;static int hn;
static void push(float d,int s){int i=hn++;while(i&&hp[(i-1)/2].d>d){hp[i]=hp[(i-1)/2];i=(i-1)/2;}hp[i].d=d;hp[i].s=s;}
static Hh pop(){Hh r=hp[0],x=hp[--hn];int i=0;for(;;){int c=2*i+1;if(c>=hn)break;if(c+1<hn&&hp[c+1].d<hp[c].d)c++;if(hp[c].d>=x.d)break;hp[i]=hp[c];i=c;}hp[i]=x;return r;}
static float*ds;static int*pa;static signed char*wc;
static int DX[8]={1,1,0,-1,-1,-1,0,1},DY[8]={0,1,1,1,0,-1,-1,-1};
/* component label for pads of a net */
static int route(int n,float pf,unsigned*rs){Net*q=net+n;unstamp(q);for(int i=0;i<q->np;i++)free(q->ph[i].p);q->np=0;q->nv=0;
 int pi[400],np=0;for(int i=0;i<ns;i++)if(sh[i].net==n&&n>0)pi[np++]=i;if(np<2)return 0;
 int*tg=calloc(2*NN,4);int nc=0;int comp[400];for(int a=0;a<np;a++)comp[a]=a;
 /* join PTH layers & overlapping pads */
 for(int a=0;a<np;a++)for(int b=0;b<a;b++){S*A=sh+pi[a],*B=sh+pi[b];double ax=0,ay=0,bx=0,by=0;for(int k=0;k<A->n;k++){ax+=A->p[2*k]/A->n;ay+=A->p[2*k+1]/A->n;}for(int k=0;k<B->n;k++){bx+=B->p[2*k]/B->n;by+=B->p[2*k+1]/B->n;}
  int j=0;if(A->t&&B->t&&A->l!=B->l&&hypot(ax-bx,ay-by)<.02)j=1;if(A->l==B->l&&(psd(A->p,A->n,bx,by)<0||psd(B->p,B->n,ax,ay)<0))j=1;if(j){int o=comp[a],m=comp[b];for(int k=0;k<np;k++)if(comp[k]==o)comp[k]=m;}}
 int*cells[400];int cc[400];for(int a=0;a<np;a++){S*A=sh+pi[a];cells[a]=malloc(4*4000);cc[a]=0;double x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(int k=0;k<A->n;k++){double x=A->p[2*k],y=A->p[2*k+1];if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}
  double md=0;for(int Y=(y0-O)/G;Y<=(y1-O)/G+1;Y++)for(int X=(x0-O)/G;X<=(x1-O)/G+1;X++){double d=-psd(A->p,A->n,O+X*G,O+Y*G);if(d>md)md=d;}
  for(int Y=(y0-O)/G;Y<=(y1-O)/G+1;Y++)for(int X=(x0-O)/G;X<=(x1-O)/G+1;X++){double d=-psd(A->p,A->n,O+X*G,O+Y*G);if(d>=md*.55&&cc[a]<4000&&X>=0&&Y>=0&&X<N&&Y<N)cells[a][cc[a]++]=Y*N+X;}}
 for(int a=0;a<np;a++)for(int k=0;k<cc[a];k++)tg[sh[pi[a]].l*NN+cells[a][k]]=a+1;
 int cur=comp[(*rs=*rs*1103515245u+12345)/65536%np];int fail=0;int M=maxw[n]-1,Z=(M==1||fabs(vd[n]-.8)<.01&&M==2)?1:0;int vc=vd[n]>.7?5:4;
 int*in=calloc(np,4);for(int a=0;a<np;a++)in[a]=comp[a]==cur;
 for(;;){int left=0;for(int a=0;a<np;a++)left+=!in[a];if(!left)break;
  for(int i=0;i<2*NN;i++){ds[i]=1e18;pa[i]=-1;}memset(wc,-1,2*NN);hn=0;
  #define SRC(l,c) {int s_=(l)*NN+(c);if(ds[s_]>0){ds[s_]=0;push(0,s_);}}
  for(int a=0;a<np;a++)if(in[a])for(int k=0;k<cc[a];k++)SRC(sh[pi[a]].l,cells[a][k])
  for(int i=0;i<q->np;i++)for(int j=0;j<q->ph[i].n;j++)SRC(q->ph[i].p[j].l,q->ph[i].p[j].c)
  int hit=-1;while(hn){Hh h=pop();if(h.d>ds[h.s])continue;int l=h.s/NN,c=h.s%NN,x=c%N,y=c/N;int t=tg[h.s];if(t&&!in[t-1]){hit=h.s;break;}
   int pd=-1;if(pa[h.s]>=0&&pa[h.s]/NN==l){int p=pa[h.s]%NN;int dx=x-p%N,dy=y-p/N;for(int k=0;k<8;k++)if(DX[k]==dx&&DY[k]==dy)pd=k;}
   for(int k=0;k<8;k++){int X=x+DX[k],Y=y+DY[k];if(X<1||Y<1||X>=N-1||Y>=N-1)continue;int c2=Y*N+X,s2=l*NN+c2;if(ds[s2]<=h.d)continue;float f=fd(l,c2,n);int w=-1,cf=0;
     for(int m=M;m>=Z;m--)if(f>=WD[m]/2+CL&&!cnt[m][l][c2]){w=m;break;}
     if(w<0){if(f<WD[Z]/2+CL)continue;w=Z;cf=cnt[Z][l][c2];}
     float e=(k&1?1.4142f:1)*(PEN[M-w]+H[l][c2]+pf*cf);if(pd>=0){int b=abs(k-pd);if(b>4)b=8-b;if(b>2)continue;e+=b*.6f;}
     float d=h.d+e;if(d<ds[s2]){ds[s2]=d;pa[s2]=h.s;wc[s2]=w;push(d,s2);}}
   /* via */
   {int s2=(1-l)*NN+c;if(ds[s2]>h.d&&VP[c]>=vd[n]/2+.12){float f=fd(0,c,n),g=fd(1,c,n);if(g<f)f=g;if(f>=vd[n]/2+CL){int ok=1;for(int i=0;i<q->nv;i++)if(hypot(q->v[i]%N-x,q->v[i]/N-y)*G<1.0)ok=0;if(ok){int cf=cnt[vc][0][c]+cnt[vc][1][c];float d=h.d+VIA+H[0][c]+H[1][c]+pf*2*cf;if(d<ds[s2]){ds[s2]=d;pa[s2]=h.s;int w=Z;for(int m=M;m>=Z;m--)if(fd(1-l,c,n)>=WD[m]/2+CL&&!cnt[m][1-l][c]){w=m;break;}wc[s2]=w;push(d,s2);}}}}}
  }
  if(hit<0){fail++;int a=0;while(in[a])a++;if(getenv("DBG")){S*A=sh+pi[a];fprintf(stderr,"[FAIL net %d pad l%d %.2f,%.2f cells %d]",n,A->l,A->p[0],A->p[1],cc[a]);}for(int b=0;b<np;b++)if(comp[b]==comp[a])in[b]=1;continue;}
  int g=comp[tg[hit]-1];for(int b=0;b<np;b++)if(comp[b]==g)in[b]=1;
  int s=hit;Path p={0,0,0};q->ph=realloc(q->ph,sizeof(Path)*(q->np+4));
  while(s>=0){if(p.n==p.cap){p.cap=p.cap*2+64;p.p=realloc(p.p,sizeof(P)*p.cap);}int w=wc[s];if(w<0)w=Z;p.p[p.n++]=(P){s%NN,s/NN,w};int u=pa[s];if(u>=0&&u/NN!=s/NN){q->v=realloc(q->v,4*(q->nv+1));q->v[q->nv++]=s%NN;}s=u;}
  q->ph[q->np++]=p;}
 for(int a=0;a<np;a++)free(cells[a]);free(tg);free(in);restamp(n);return fail;}
static int conf(int n,float hi){Net*q=net+n;int vc=vd[n]>.7?5:4,k=0;for(int i=0;i<q->np;i++)for(int j=0;j<q->ph[i].n;j++){P*p=q->ph[i].p+j;if(cnt[p->w][p->l][p->c]>1){k++;H[p->l][p->c]+=hi;}}for(int i=0;i<q->nv;i++)for(int l=0;l<2;l++)if(cnt[vc][l][q->v[i]]>1){k++;H[l][q->v[i]]+=hi*3;}return k;}
int main(int c,char**a){FILE*f=fopen(a[1],"r");unsigned rs=atoi(a[3]);int IT=atoi(a[4]);if(c>6){CAP=atoi(a[5]);HI=atof(a[6]);}fscanf(f,"%d %d %d",&ne,&ns,&nn);eg=malloc(8*ne);for(int i=0;i<2*ne;i++)fscanf(f,"%f",eg+i);sh=malloc(sizeof(S)*ns);for(int i=0;i<ns;i++){fscanf(f,"%d %d %d %d",&sh[i].l,&sh[i].net,&sh[i].t,&sh[i].n);sh[i].p=malloc(8*sh[i].n);for(int k=0;k<2*sh[i].n;k++)fscanf(f,"%f",sh[i].p+k);}
 for(int i=0;i<nn;i++)fscanf(f,"%d %f",maxw+i,vd+i);fclose(f);
 for(int l=0;l<2;l++){D1[l]=malloc(4*NN);D2[l]=malloc(4*NN);W1[l]=malloc(4*NN);H[l]=calloc(NN,4);for(int k=0;k<NC;k++)cnt[k][l]=calloc(NN,1);for(int i=0;i<NN;i++){D1[l][i]=D2[l][i]=9;W1[l][i]=-9;}}
 VP=malloc(4*NN);mark=calloc(NC*2*NN,4);ds=malloc(8*NN);pa=malloc(8*NN);wc=malloc(2*NN);hp=malloc(sizeof(Hh)*20*NN);net=calloc(nn,sizeof(Net));
 for(int i=0;i<NN;i++){VP[i]=9;double x=O+(i%N)*G,y=O+(i/N)*G;float e=-psd(eg,ne,x,y)-.11;for(int l=0;l<2;l++){D1[l][i]=e;W1[l][i]=-1;D2[l][i]=e;}}
 for(int i=0;i<ns;i++){S*s=sh+i;double x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(int k=0;k<s->n;k++){double x=s->p[2*k],y=s->p[2*k+1];x0=fmin(x0,x);x1=fmax(x1,x);y0=fmin(y0,y);y1=fmax(y1,y);}
  for(int Y=fmax(0,(y0-1-O)/G);Y<N&&Y<=(y1+1-O)/G;Y++)for(int X=fmax(0,(x0-1-O)/G);X<N&&X<=(x1+1-O)/G;X++){int k=Y*N+X;float d=psd(s->p,s->n,O+X*G,O+Y*G);if(s->t!=2&&d<VP[k])VP[k]=d;else if(s->t==2&&d-.35<VP[k])VP[k]=d-.35;if(s->t==2)d-=.06;if(s->t==3)d-=.11;int l=s->l;if(s->net!=-1&&W1[l][k]==s->net){if(d<D1[l][k])D1[l][k]=d;}else if(d<D1[l][k]){D2[l][k]=D1[l][k];D1[l][k]=d;W1[l][k]=s->net;}else if(d<D2[l][k])D2[l][k]=d;}}
 int*od=malloc(4*nn);for(int i=0;i<nn;i++)od[i]=i;
 double len[400]={0};int fails=0,best=1<<30;
 for(int it=0;it<IT;it++){float pf=.5*pow(1.35,it<CAP?it:CAP);for(int i=nn-1;i>0;i--){rs=rs*1103515245u+12345;int j=(rs>>8)%(i+1);int t=od[i];od[i]=od[j];od[j]=t;}
  fails=0;int tot=0;for(int i=0;i<nn;i++){int n=od[i];if(it&&(it%6||it>13)&&!conf(n,0))continue;fails+=route(n,pf,&rs);}
  int bad=0;for(int n=0;n<nn;n++){int k=conf(n,HI);tot+=k;bad+=k>0;}
  fprintf(stderr,"%d:%d/%d/%d ",it,bad,tot,fails);if(!tot&&it>1)break;best=tot;if(it==IT-1||getenv("DBG")&&it==IT-1)for(int n=0;n<nn;n++){int k=conf(n,0);if(k){fprintf(stderr,"{net %d %d",n,k);int z=0;Net*q=net+n;for(int i=0;i<q->np&&z<2;i++)for(int j=0;j<q->ph[i].n&&z<2;j++){P*p=q->ph[i].p+j;if(cnt[p->w][p->l][p->c]>1){fprintf(stderr," l%d(%.1f,%.1f)",p->l,O+p->c%N*G,O+p->c/N*G);z++;j+=8;}}fprintf(stderr,"}");}}}
 fprintf(stderr,"\n");
 /* polish: reroute each with hard conflicts, no history */
 for(int l=0;l<2;l++)memset(H[l],0,4*NN);
 if(!best||1){int tot=0;for(int n=0;n<nn;n++)tot+=conf(n,0);if(!tot){VIA=45;fails=0;for(int r=0;r<14;r++){fails=0;for(int n=0;n<nn;n++)fails+=route((n*7+r*5)%nn,500,&rs);}fprintf(stderr,"polish fails %d\n",fails);}tot=0;double L=0;int V=0;for(int n=0;n<nn;n++){tot+=conf(n,0);V+=net[n].nv;for(int i=0;i<net[n].np;i++)L+=net[n].ph[i].n*G;}
  fprintf(stderr,"seed %s final conflicts %d length %.0f vias %d\n",a[3],tot,L,V);
  f=fopen(a[2],"w");fprintf(f,"# %d %.0f %d\n",tot,L,V);for(int n=0;n<nn;n++){for(int i=0;i<net[n].np;i++){fprintf(f,"P %d %d",n,net[n].ph[i].n);for(int j=0;j<net[n].ph[i].n;j++){P*p=net[n].ph[i].p+j;fprintf(f," %d %d %d",p->c,p->l,p->w);}fprintf(f,"\n");}for(int i=0;i<net[n].nv;i++)fprintf(f,"V %d %d %.2f\n",n,net[n].v[i],vd[n]);}fclose(f);}
}
