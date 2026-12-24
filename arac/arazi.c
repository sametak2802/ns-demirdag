// arazi.c: tek açık dünya. gcc -O3 -march=native -ffast-math -fopenmp arazi.c -o arazi -lm
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define N 1024
#define C 1.5f
typedef float F;
static F H[N*N], St[N*N], Fl[N*N], Rd[N*N], AO[N*N], W[5][N*N], Riv[N*N], Tmp[N*N];
static inline F cl(F x,F a,F b){return x<a?a:x>b?b:x;}
static inline F sm(F a,F b,F x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline F mx(F a,F b,F t){return a+(b-a)*t;}
static inline unsigned hs(int x,int y,int s){unsigned h=x*374761393u+y*668265263u+s*2147483647u*3u+s*69069u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline F gr(int x,int y,int s,F dx,F dy){unsigned h=hs(x,y,s);F a=(h&4095)*(6.2831853f/4096);return cosf(a)*dx+sinf(a)*dy;}
static F pn(F x,F y,int s){int xi=floorf(x),yi=floorf(y);F fx=x-xi,fy=y-yi,u=fx*fx*fx*(fx*(fx*6-15)+10),v=fy*fy*fy*(fy*(fy*6-15)+10);return 1.5f*mx(mx(gr(xi,yi,s,fx,fy),gr(xi+1,yi,s,fx-1,fy),u),mx(gr(xi,yi+1,s,fx,fy-1),gr(xi+1,yi+1,s,fx-1,fy-1),u),v);}
static F fbm(F x,F y,int o,int s){F a=0,w=.5f;for(int i=0;i<o;i++){a+=w*pn(x,y,s+i);x=x*2.03f+13.7f;y=y*2.03f-7.1f;w*=.5f;}return a;}
static F rdg(F x,F y,int o,int s){F a=0,w=.5f,p=1;for(int i=0;i<o;i++){F n=1-fabsf(pn(x,y,s+i));n*=n;a+=w*n*p;p=n;x=x*2.05f+5.3f;y=y*2.05f+9.1f;w*=.5f;}return a;}
static F segd(F px,F pz,const F*p,int n,F*tt){F b=1e9;for(int i=0;i<n-1;i++){F ax=p[i*2],az=p[i*2+1],bx=p[i*2+2]-ax,bz=p[i*2+3]-az,t=cl(((px-ax)*bx+(pz-az)*bz)/(bx*bx+bz*bz),0,1),dx=px-ax-bx*t,dz=pz-az-bz*t,d=dx*dx+dz*dz;if(d<b){b=d;if(tt)*tt=i+t;}}return sqrtf(b);}
// Catmull-Rom ile yumuşat
static int spl(const F*p,int n,F*o,int k){int c=0;for(int i=0;i<n-1;i++)for(int j=0;j<k;j++){F t=(F)j/k;for(int a=0;a<2;a++){F p0=p[(i>0?i-1:0)*2+a],p1=p[i*2+a],p2=p[(i+1)*2+a],p3=p[(i+2<n?i+2:n-1)*2+a];o[c*2+a]=.5f*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t);}c++;}o[c*2]=p[(n-1)*2];o[c*2+1]=p[(n-1)*2+1];return c+1;}
static F oy(F x,F z,const F*nv,int nn,F*hp,int k){F h=*hp;F dr=segd(x,z,nv,nn,0),bd=pn(x*.05f,z*.05f,91)*3; F dl=sqrtf((x-196)*(x-196)*.72f+(z-505)*(z-505))+bd*2.2f-70,dg=sqrtf((x+110)*(x+110)+(z+232)*(z+232)*1.25f)+bd*2-50;F dw=fminf(dr+bd-8.5f,fminf(dl,dg));
    F bank=sm(0,k?26:62,dw);h=mx(fminf(h,1.0f+dw*(k?.16f:.10f)),h,bank); if(dw<4)h=fminf(h,mx(-2.9f,1.0f,sm(-9,4,dw))); if(dl<0)h=fminf(h,-2.2f-4*sm(0,-38,dl)); *hp=h;return dw;}
static const F nehir[]={-110,-215,-104,-150,-88,-95,-104,-20,-128,60,-132,140,-112,215,-116,290,-100,365,-55,438,30,478,115,492,190,500};
// yollar
static const F Y1[]={0,268,8,190,36,100,30,10,8,-80,-8,-165,4,-250,-6,-340,0,-430,0,-505};      // kuzey
static const F Y2[]={-62,330,-116,316,-200,268,-318,196,-420,150,-500,96,-560,40};                // orman
static const F Y3[]={62,330,150,296,250,226,350,164,455,140,540,110,600,170,632,232};             // çöl
static const F Y4[]={-6,-330,-90,-372,-180,-404,-262,-436};                                       // kule
static const F Y5[]={20,388,70,424,112,446};                                                      // göl
static const F Y6[]={-420,150,-450,230,-430,300};                                                 // örümcek
static const F LAV1[]={-14,-606,-34,-578,-62,-545,-84,-505,-108,-470,-150,-440,-190,-428};static const F LAV2[]={18,-604,44,-574,70,-540,84,-500,112,-462,150,-436,196,-420};static const F LAV3[]={0,-608,3,-585,-2,-566};
typedef struct{F x,z,r,h;}Duz; // düzlük: merkez, yarıçap, kot (0: yerel ortalama)
static Duz D[]={{0,330,64,9.0f},{0,-505,50,64.f},{0,-418,15,50.f},{-562,36,30,0},{-428,306,26,0},{540,104,34,0},{636,238,36,0},{-262,-438,32,58.f},{112,452,12,2.6f}};
static inline F at(const F*h,F x,F z){F u=cl(x/C+511.5f,0,N-1.001f),v=cl(z/C+511.5f,0,N-1.001f);int i=u,j=v;F a=u-i,b=v-j;return mx(mx(h[j*N+i],h[j*N+i+1],a),mx(h[(j+1)*N+i],h[(j+1)*N+i+1],a),b);}
static unsigned rs=12345;static inline F rf(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs&0xffffff)/16777216.f;}
static void erode(int drops){
  static F bw[49];static int bo[49];int bn=0;F s=0;for(int y=-3;y<=3;y++)for(int x=-3;x<=3;x++){F d=sqrtf(x*x+y*y);if(d<3){bo[bn]=y*N+x;bw[bn]=1-d/3;s+=bw[bn++];}}for(int i=0;i<bn;i++)bw[i]/=s;
  for(int k=0;k<drops;k++){F x=rf()*(N-10)+5,y=rf()*(N-10)+5;int c0=(int)y*N+(int)x;if(St[c0]<.03f)continue;F dx=0,dy=0,sp=1,w=1,sd=0;
    for(int l=0;l<64;l++){int i=x,j=y,c=j*N+i;F u=x-i,v=y-j,a=H[c],b=H[c+1],d=H[c+N],e=H[c+N+1],gx=(b-a)*(1-v)+(e-d)*v,gy=(d-a)*(1-u)+(e-b)*u,h=a*(1-u)*(1-v)+b*u*(1-v)+d*(1-u)*v+e*u*v;
      dx=dx*.06f-gx*.94f;dy=dy*.06f-gy*.94f;F L=sqrtf(dx*dx+dy*dy);if(L<1e-5f){F q=rf()*6.283f;dx=cosf(q);dy=sinf(q);L=1;}dx/=L;dy/=L;F nx=x+dx,ny=y+dy;if(nx<5||ny<5||nx>N-6||ny>N-6)break;
      int i2=nx,j2=ny,c2=j2*N+i2;F u2=nx-i2,v2=ny-j2,nh=H[c2]*(1-u2)*(1-v2)+H[c2+1]*u2*(1-v2)+H[c2+N]*(1-u2)*v2+H[c2+N+1]*u2*v2,dh=nh-h,st=St[c];Fl[c]+=w*.01f;
      F cap=fmaxf(-dh*sp*w*4.f,.012f);
      if(sd>cap||dh>0){F q=dh>0?fminf(dh,sd):(sd-cap)*.3f;sd-=q;q*=1;H[c]+=q*(1-u)*(1-v);H[c+1]+=q*u*(1-v);H[c+N]+=q*(1-u)*v;H[c+N+1]+=q*u*v;}
      else{F q=fminf((cap-sd)*.3f,-dh)*st;for(int m=0;m<bn;m++)H[c+bo[m]]-=q*bw[m];sd+=q;}
      sp=sqrtf(fmaxf(sp*sp-dh*4,0));w*=.985f;x=nx;y=ny;}}
}
static void yol(const F*p,int n,F w,int k0){F S[2000];int m=spl(p,n,S,24);F*hh=malloc(m*4),*t2=malloc(m*4);for(int i=0;i<m;i++)hh[i]=fmaxf(at(H,S[i*2],S[i*2+1]),1.6f);for(int it=0;it<40;it++){for(int i=0;i<m;i++){int a=i>0?i-1:0,b=i<m-1?i+1:m-1;t2[i]=(i<2||i>m-3)?hh[i]:.25f*hh[a]+.5f*hh[i]+.25f*hh[b];}memcpy(hh,t2,m*4);}
  #pragma omp parallel for schedule(dynamic,16)
  for(int j=0;j<N;j++)for(int i=0;i<N;i++){F x=(i-511.5f)*C,z=(j-511.5f)*C,t,d=segd(x,z,S,m,&t);if(d>26)continue;int a=t;F f=t-a,h=mx(hh[a],hh[a+1<m?a+1:a],f),q=1-sm(w,w+15,d);q*=1-Riv[j*N+i];H[j*N+i]=mx(H[j*N+i],h,q);F e=1-sm(w*.45f,w*1.1f,d+1.1f*pn(x*.12f,z*.12f,77));if(e>Rd[j*N+i])Rd[j*N+i]=e;}
  free(hh);free(t2);}
int main(){
  F nv[4000];int nn=spl(nehir,sizeof(nehir)/8,nv,20);
  #pragma omp parallel for schedule(dynamic,16)
  for(int j=0;j<N;j++)for(int i=0;i<N;i++){int c=j*N+i;F x=(i-511.5f)*C,z=(j-511.5f)*C,wx=x+120*fbm(x*.0056f,z*.0056f,5,11)+26*fbm(x*.03f,z*.03f,3,15),wz=z+120*fbm(x*.0056f+40,z*.0056f,5,21)+26*fbm(x*.03f,z*.03f,3,25);
    static const F bx[5]={0,-500,500,0,0},bz[5]={345,150,150,-235,-640},br[5]={300,300,300,285,235};F w[5],s=0;for(int k=0;k<5;k++){F dx=(wx-bx[k])/br[k],dz=(wz-bz[k])/(br[k]*(k==3?.80f:k==0?1.05f:1.15f));w[k]=-(dx*dx+dz*dz)*5.4f;if(k==0||w[k]>s)s=w[k];}F s2=0;for(int k=0;k<5;k++){w[k]=expf(w[k]-s);s2+=w[k];}for(int k=0;k<5;k++)W[k][c]=w[k]/=s2;
    F h=0,e=0;
    F hv=7.5f+11*fbm(x*.0058f,z*.0058f,5,31)+2.2f*fbm(x*.022f,z*.022f,4,35)+13*sm(.30f,.75f,rdg(x*.0036f,z*.0036f,4,39));
    F hf=13+30*(rdg(x*.0050f,z*.0050f,5,41)-.35f)+9*fbm(x*.012f,z*.012f,4,45); hf=fmaxf(hf,4.5f);
    F dn=x*.030f+z*.012f+2.2f*fbm(x*.006f,z*.006f,3,51),fr=dn-floorf(dn),du=fr<.72f?fr/.72f:(1-fr)/.28f;du=du*du*(3-2*du);F ms=fbm(x*.0050f+3,z*.0050f,4,55),mz=sm(.03f,.075f,ms)*17+sm(.13f,.165f,ms)*15+sm(.22f,.25f,ms)*17;F hc=8+du*3.2f*(1-sm(.0f,.06f,ms))+6*fbm(x*.007f,z*.007f,3,58)+mz;hc=fmaxf(hc,3.2f);
    F ax=26*sinf(z*.013f),vd=fabsf(x-ax);F mn=rdg(x*.0042f,z*.0042f,6,61);F hs_=15+6*fbm(x*.010f,z*.010f,4,65)+sm(75,270,vd)*(30+175*mn*mn)+sm(40,140,vd)*9*fbm(x*.02f,z*.02f,4,69);
    F r=sqrtf(x*x+(z+655)*(z+655)),q=cl(1-r/350,0,1),kr=rdg(x*.0085f,z*.0085f,5,71);F hk=17+262*powf(q,1.9f)*(1+.22f*(kr-.5f))+10*fbm(x*.012f,z*.012f,4,75)+8*kr*sm(0,.3f,q); if(r<74){F cr=sm(74,40,r);hk=mx(hk,150,cr);} hk+=sm(150,420,fabsf(x))*(20+90*mn*mn);
    h=w[0]*hv+w[1]*hf+w[2]*hc+w[3]*hs_+w[4]*hk; e=w[0]*.35f+w[1]*.6f+w[2]*.30f+w[3]*1.f+w[4]*1.f;
    F ed=fmaxf(fabsf(x),fmaxf(z,-z-120)),eg=sm(585,768,ed+44*fbm(x*.007f,z*.007f,4,81));h+=eg*(52+105*rdg(x*.0050f,z*.0050f,4,85))*(1-w[4]*.6f); e=fmaxf(e,eg*.7f);
    F dw=oy(x,z,nv,nn,&h,0);Riv[c]=1-sm(-2,7,dw);H[c]=h;St[c]=e*sm(2,24,dw);}
  for(unsigned k=0;k<sizeof(D)/sizeof(D[0]);k++){F r=D[k].r*1.3f;for(int j=0;j<N;j++)for(int i=0;i<N;i++){F x=(i-511.5f)*C-D[k].x,z=(j-511.5f)*C-D[k].z,d=sqrtf(x*x+z*z);St[j*N+i]*=sm(r*.8f,r*1.5f,d);}}
  for(int i=0;i<N*N;i++)H[i]/=C; erode(900000); for(int i=0;i<N*N;i++)H[i]*=C;
  for(int j=0;j<N;j++)for(int i=0;i<N;i++){int c=j*N+i;if(i<8||j<8||i>N-9||j>N-9||H[c]<-12){int a=i<8?8:i>N-9?N-9:i,b=j<8?8:j>N-9?N-9:j;H[c]=fmaxf(H[b*N+a],1);}oy((i-511.5f)*C,(j-511.5f)*C,nv,nn,&H[c],1);}
  // düzlükler
  for(unsigned k=0;k<sizeof(D)/sizeof(D[0]);k++){F a=D[k].h;if(a==0){F s=0;int n=0;for(int j=-10;j<=10;j++)for(int i=-10;i<=10;i++){s+=at(H,D[k].x+i*D[k].r*.09f,D[k].z+j*D[k].r*.09f);n++;}a=fmaxf(s/n,3.2f);D[k].h=a;}
    F R=D[k].r;for(int j=0;j<N;j++)for(int i=0;i<N;i++){F x=(i-511.5f)*C,z=(j-511.5f)*C,d=sqrtf((x-D[k].x)*(x-D[k].x)+(z-D[k].z)*(z-D[k].z))+pn(x*.05f,z*.05f,95)*3;if(d>R*2.1f)continue;F q=1-sm(R,R*1.95f,d);H[j*N+i]=mx(H[j*N+i],a+.25f*pn(x*.09f,z*.09f,97),q*(1-Riv[j*N+i]));}}
  yol(Y1,sizeof(Y1)/8,3.6f,0);yol(Y2,sizeof(Y2)/8,3.4f,0);yol(Y3,sizeof(Y3)/8,3.4f,0);yol(Y4,sizeof(Y4)/8,2.8f,0);yol(Y5,sizeof(Y5)/8,2.6f,0);yol(Y6,sizeof(Y6)/8,2.4f,0);
  { F S[2000];const F*L[3]={LAV1,LAV2,LAV3};int nL[3]={7,7,3};for(int k=0;k<3;k++){int m=spl(L[k],nL[k],S,20);
    #pragma omp parallel for schedule(dynamic,16)
    for(int j=0;j<N;j++)for(int i=0;i<N;i++){F x=(i-511.5f)*C,z=(j-511.5f)*C,t,d=segd(x,z,S,m,&t)+1.6f*pn(x*.11f,z*.11f,93);F w=3.2f+3.f*t/m;if(d<w+8){F q=1-sm(w*.6f,w+5,d);H[j*N+i]-=2.6f*q;Fl[j*N+i]=fmaxf(Fl[j*N+i],3.2f*(1-sm(w*.55f,w+3,d)));}}}
    for(int j=0;j<N;j++)for(int i=0;i<N;i++){F x=(i-511.5f)*C,z=(j-511.5f)*C+655,d=sqrtf(x*x+z*z)+3*pn(x*.05f,z*.05f,94);F d2=sqrtf(x*x+z*z)+2.4f*pn(x*.09f,z*.09f,96),is=1-sm(31.5f,35.5f,d2);if(d<54){F q=1-sm(43,54,d);H[j*N+i]=mx(H[j*N+i],149.4f,q);H[j*N+i]=mx(H[j*N+i],152.3f+.35f*pn(x*.10f,z*.10f,92),is);Fl[j*N+i]=fmaxf(Fl[j*N+i]*(1-is),3.4f*q*(1-is));}}}
  { // köy meydanı
    for(int j=0;j<N;j++)for(int i=0;i<N;i++){F x=(i-511.5f)*C,z=(j-511.5f)*C-330,d=sqrtf(x*x+z*z)+3.2f*pn(x*.09f,z*.09f,99);F e=.92f*(1-sm(16,25,d));F ring=fabsf(d-40);e=fmaxf(e,.55f*(1-sm(1.5f,4,ring)));for(int k=0;k<4;k++){F a=k*1.5708f,cx=cosf(a),cz=sinf(a),u=x*cx+z*cz,v=fabsf(-x*cz+z*cx);if(u>0&&u<66)e=fmaxf(e,.9f*(1-sm(2.0f,3.8f,v+pn(x*.15f,z*.15f,98))));}if(e>Rd[j*N+i])Rd[j*N+i]=e;}}
  // gökyüzü görünürlüğü
  #pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<N;j++)for(int i=0;i<N;i++){F h=H[j*N+i]+.3f,s=0;for(int a=0;a<16;a++){F dx=cosf(a*.3927f+.1f),dz=sinf(a*.3927f+.1f),m=0;for(F t=1.2f;t<90;t*=1.22f){int u=i+dx*t,v=j+dz*t;if(u<0||v<0||u>=N||v>=N)break;F k=(H[v*N+u]-h)/(t*C);if(k>m)m=k;}F sn=m/sqrtf(1+m*m);s+=1-sn*sn*.55f-sn*.45f;}AO[j*N+i]=s/16;}
  F mxh=-1e9,mnh=1e9;for(int i=0;i<N*N;i++){mxh=fmaxf(mxh,H[i]);mnh=fminf(mnh,H[i]);}printf("yukseklik %.1f .. %.1f\n",mnh,mxh);for(unsigned k=0;k<sizeof(D)/sizeof(D[0]);k++)printf("duz %.0f %.0f r%.0f h%.1f\n",D[k].x,D[k].z,D[k].r,D[k].h);
  FILE*f=fopen("/tmp/arazi.bin","wb");fwrite(H,4,N*N,f);fwrite(AO,4,N*N,f);fwrite(Rd,4,N*N,f);fwrite(Fl,4,N*N,f);for(int k=0;k<5;k++)fwrite(W[k],4,N*N,f);fwrite(Riv,4,N*N,f);fclose(f);return 0;}
