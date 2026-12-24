// damla.c: yağmur damlası aşınması (oluklar, sırtlar, birikinti yelpazeleri). damla <N> <damla sayısı> <tohum>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
static uint32_t s=1; static float rn(){ s^=s<<13; s^=s>>17; s^=s<<5; return (s>>8)/16777216.f; }
int main(int c,char**v){ int N=atoi(v[1]); long D=atol(v[2]); s=atoi(v[3]); long M=(long)N*N; float*H=malloc(M*4),*K=malloc(M*4); FILE*f=fopen("/tmp/H2.bin","rb"); if(fread(H,4,M,f)!=M)return 1; fclose(f); f=fopen("/tmp/M.bin","rb"); if(fread(K,4,M,f)!=M)return 1; fclose(f);
 enum{R=3}; float br[(2*R+1)*(2*R+1)]; float T=0; for(int y=-R;y<=R;y++)for(int x=-R;x<=R;x++){ float w=fmaxf(0,R-sqrtf(x*x+y*y)); br[(y+R)*(2*R+1)+x+R]=w; T+=w; } for(int i=0;i<(2*R+1)*(2*R+1);i++)br[i]/=T; const float hc=1.5f;
 for(long d=0;d<D;d++){ float x=5+rn()*(N-11),y=5+rn()*(N-11); { long o=(long)y*N+(int)x; if(H[o]<18||K[o]<.3f)continue; } float dx=0,dy=0,vv=1,w=1,sd=0; for(int t=0;t<64;t++){ int i=x,j=y; float u=x-i,z=y-j; long o=(long)j*N+i; float a=H[o],b=H[o+1],e=H[o+N],g=H[o+N+1]; float gx=(b-a)*(1-z)+(g-e)*z,gy=(e-a)*(1-u)+(g-b)*u; dx=dx*.12f-gx*.88f; dy=dy*.12f-gy*.88f; float l=sqrtf(dx*dx+dy*dy); if(l<1e-6f)break; dx/=l;dy/=l; float h=a*(1-u)*(1-z)+b*u*(1-z)+e*(1-u)*z+g*u*z; float nx=x+dx,ny=y+dy; if(nx<4||ny<4||nx>N-6||ny>N-6)break; int p=nx,q=ny; float uu=nx-p,zz=ny-q; long o2=(long)q*N+p; float h2=H[o2]*(1-uu)*(1-zz)+H[o2+1]*uu*(1-zz)+H[o2+N]*(1-uu)*zz+H[o2+N+1]*uu*zz,dh=(h2-h)/hc; float cap=fmaxf(-dh,.02f)*vv*w*3.2f; if(sd>cap||dh>0){ float dep=dh>0?fminf(dh*hc,sd):(sd-cap)*.28f; sd-=dep; dep*=K[o]; H[o]+=dep*(1-u)*(1-z); H[o+1]+=dep*u*(1-z); H[o+N]+=dep*(1-u)*z; H[o+N+1]+=dep*u*z; } else { float er=fminf((cap-sd)*.26f,-dh*hc)*K[o]; for(int m=-R;m<=R;m++)for(int n=-R;n<=R;n++){ float k=br[(m+R)*(2*R+1)+n+R]*er; H[(long)(j+m)*N+i+n]-=k; } sd+=er; } vv=sqrtf(fmaxf(0,vv*vv-dh*3)); if(vv>6)vv=6; w*=.985f; x=nx;y=ny; } }
 f=fopen("/tmp/H2.bin","wb"); fwrite(H,4,M,f); fclose(f); return 0; }
