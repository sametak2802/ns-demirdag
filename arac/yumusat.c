// yumusat.c: sarp dişleri doğal yamaca çevirir (ısıl aşınma). yumusat <N> <hücre m> <tan sınır> <tur>  (H.bin -> H2.bin, M.bin: dokunma maskesi 0..1)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(int c,char**v){ int N=atoi(v[1]); float hc=atof(v[2]),T=atof(v[3]); int tur=atoi(v[4]); long M=(long)N*N; float*H=malloc(M*4),*D=malloc(M*4),*K=malloc(M*4); FILE*f=fopen("/tmp/H.bin","rb"); if(fread(H,4,M,f)!=M)return 1; fclose(f); f=fopen("/tmp/M.bin","rb"); if(fread(K,4,M,f)!=M)return 1; fclose(f); int dx[8]={1,-1,0,0,1,1,-1,-1},dy[8]={0,0,1,-1,1,-1,1,-1};
 for(int t=0;t<tur;t++){ for(long i=0;i<M;i++)D[i]=0; for(int y=1;y<N-1;y++)for(int x=1;x<N-1;x++){ long o=(long)y*N+x; float h=H[o],m=0,s=0,e[8]; for(int k=0;k<8;k++){ float L=hc*(k<4?1:1.41421f),d=h-H[(y+dy[k])*(long)N+x+dx[k]]-T*L*(1+.18f*sinf(x*.07f+y*.05f)); e[k]=d>0?d:0; s+=e[k]; if(d>m)m=d; } if(m<=0)continue; float q=m*.45f*K[o]; D[o]-=q; for(int k=0;k<8;k++)if(e[k]>0)D[(y+dy[k])*(long)N+x+dx[k]]+=q*e[k]/s; } for(long i=0;i<M;i++)H[i]+=D[i]; } f=fopen("/tmp/H2.bin","wb"); fwrite(H,4,M,f); fclose(f); return 0; }
