// kumas.c: XPBD kumaş benzetimi (uzama, bükülme, beden SDF çarpışması, sürtünme, kendi kendine çarpışma)
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f; 
static inline f orn(const f*s,int nx,int ny,int nz,f x,f y,f z,f*g){ // üç yönlü ara değer + eğim (ızgara birimi)
  if(x<0||y<0||z<0||x>nx-1.001f||y>ny-1.001f||z>nz-1.001f){g[0]=g[1]=0;g[2]=1;return 9;}
  int i=x,j=y,k=z;f a=x-i,b=y-j,c=z-k;const f*p=s+((size_t)i*ny+j)*nz+k;size_t X=(size_t)ny*nz,Y=nz;
  f v000=p[0],v001=p[1],v010=p[Y],v011=p[Y+1],v100=p[X],v101=p[X+1],v110=p[X+Y],v111=p[X+Y+1];
  f c00=v000+(v001-v000)*c,c01=v010+(v011-v010)*c,c10=v100+(v101-v100)*c,c11=v110+(v111-v110)*c; f d0=c00+(c01-c00)*b,d1=c10+(c11-c10)*b;
  g[0]=d1-d0; g[1]=(c01-c00)*(1-a)+(c11-c10)*a; f e0=v000+(v010-v000)*b,e1=v001+(v011-v001)*b,e2=v100+(v110-v100)*b,e3=v101+(v111-v101)*b; g[2]=(e1-e0)*(1-a)+(e3-e2)*a; return d0+(d1-d0)*a;
}
void benzet(int n,f*X,const f*w,int ne,const int*E,const f*L,const f*ce,int nb,const int*B,const f*LB,const f*cb,int nx,int ny,int nz,const f*sdf,const f*o,f h,const f*kal,f surt,int adim,int iter,f dt,f gy,f sonum,f oz_r,const f*hedef,const f*cek){
  f*P=malloc(12*n),*V=calloc(3*n,4); const int HS=1<<16; int*bas=malloc(4*HS),*son=malloc(4*n);
  for(int s=0;s<adim;s++){ f sn=1-sonum;
    for(int i=0;i<n;i++){ f*v=V+3*i,*x=X+3*i,*p=P+3*i; p[0]=x[0];p[1]=x[1];p[2]=x[2]; if(w[i]<=0)continue; v[1]+=gy*dt; for(int c=0;c<3;c++){v[c]*=sn; x[c]+=v[c]*dt;} }
    for(int it=0;it<iter;it++){
      for(int e=0;e<ne;e++){int a=E[2*e],b=E[2*e+1];f wa=w[a],wb=w[b],ws=wa+wb;if(ws<=0)continue;f*p=X+3*a,*q=X+3*b,dx=q[0]-p[0],dy=q[1]-p[1],dz=q[2]-p[2],l=sqrtf(dx*dx+dy*dy+dz*dz)+1e-9f,C=l-L[e],k=C>0?1.f:ce[e]; f t=k*C/(l*ws); p[0]+=dx*t*wa;p[1]+=dy*t*wa;p[2]+=dz*t*wa;q[0]-=dx*t*wb;q[1]-=dy*t*wb;q[2]-=dz*t*wb;}
      for(int e=0;e<nb;e++){int a=B[2*e],b=B[2*e+1];f wa=w[a],wb=w[b],ws=wa+wb;if(ws<=0)continue;f*p=X+3*a,*q=X+3*b,dx=q[0]-p[0],dy=q[1]-p[1],dz=q[2]-p[2],l=sqrtf(dx*dx+dy*dy+dz*dz)+1e-9f,C=l-LB[e]; if(C>0)continue; f t=cb[e]*C/(l*ws); p[0]+=dx*t*wa;p[1]+=dy*t*wa;p[2]+=dz*t*wa;q[0]-=dx*t*wb;q[1]-=dy*t*wb;q[2]-=dz*t*wb;}
      if(cek)for(int i=0;i<n;i++)if(cek[i]>0&&w[i]>0){f*x=X+3*i;const f*t=hedef+3*i;for(int c=0;c<3;c++)x[c]+=(t[c]-x[c])*cek[i];}
      if(it%3==2||it==iter-1)for(int i=0;i<n;i++){ if(w[i]<=0)continue; f*x=X+3*i,g[3]; f d=orn(sdf,nx,ny,nz,(x[0]-o[0])/h,(x[1]-o[1])/h,(x[2]-o[2])/h,g); if(d<kal[i]){f gl=sqrtf(g[0]*g[0]+g[1]*g[1]+g[2]*g[2])+1e-9f,m=(kal[i]-d); if(m>.02f)m=.02f; for(int c=0;c<3;c++)x[c]+=g[c]/gl*m; f*p=P+3*i,t[3],nn=0; for(int c=0;c<3;c++){t[c]=x[c]-p[c]; nn+=t[c]*g[c]/gl;} for(int c=0;c<3;c++){t[c]-=nn*g[c]/gl;} f tl=sqrtf(t[0]*t[0]+t[1]*t[1]+t[2]*t[2]),mx=surt*m; f k=tl>1e-9f?fminf(1.f,mx/tl):0; for(int c=0;c<3;c++)x[c]-=t[c]*k; } }
    }
    if(oz_r>0&&s%2==0){ f ih=1/oz_r; memset(bas,255,4*HS); 
      #define KEY(a,b,c) ((((unsigned)(a)*73856093u)^((unsigned)(b)*19349663u)^((unsigned)(c)*83492791u))&(HS-1))
      for(int i=0;i<n;i++){int a=floorf(X[3*i]*ih),b=floorf(X[3*i+1]*ih),c=floorf(X[3*i+2]*ih),k=KEY(a,b,c);son[i]=bas[k];bas[k]=i;}
      for(int i=0;i<n;i++){f*x=X+3*i;int a=floorf(x[0]*ih),b=floorf(x[1]*ih),c=floorf(x[2]*ih); for(int da=-1;da<=1;da++)for(int db=-1;db<=1;db++)for(int dc=-1;dc<=1;dc++)for(int j=bas[KEY(a+da,b+db,c+dc)];j>=0;j=son[j]){if(j<=i)continue;f*y=X+3*j,dx=y[0]-x[0],dy=y[1]-x[1],dz=y[2]-x[2],l2=dx*dx+dy*dy+dz*dz; if(l2>=oz_r*oz_r||l2<1e-12f)continue; const f*hx=hedef+3*i,*hy=hedef+3*j;f r2=0;for(int q=0;q<3;q++){f t=hx[q]-hy[q];r2+=t*t;} if(r2<oz_r*oz_r*2.2f)continue; f ws=w[i]+w[j];if(ws<=0)continue;f l=sqrtf(l2),t=(oz_r-l)/(l*ws)*.5f; x[0]-=dx*t*w[i];x[1]-=dy*t*w[i];x[2]-=dz*t*w[i];y[0]+=dx*t*w[j];y[1]+=dy*t*w[j];y[2]+=dz*t*w[j];}}
    }
    for(int i=0;i<3*n;i++){f v=(X[i]-P[i])/dt; if(v>3)v=3; if(v<-3)v=-3; V[i]=v;}
  }
  free(P);free(V);free(bas);free(son);
}
