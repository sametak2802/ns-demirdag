# pul dokusu: R kenar koyuluğu, G hücre tonu, B yükseklik. Pullar -u yönüne bakar, 512x512 döşenir
import numpy as np, cv2
N=1024; NX=14; NY=8; r=np.random.default_rng(3); u,v=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N); H=np.zeros((N,N),np.float32); E=np.zeros_like(H); G=np.zeros_like(H); dn=np.zeros((N,N),bool); R=1/NX; L=R*2.15; W=1/NY; ton=r.random((NX,NY))
for i in range(NX*2+2,-4,-1):      # başa yakın pul üstte
    ur=i*R/1.0
    if ur>1+L+R or ur<-R: continue
    of=.5*(i%2); a=(ur-u)/L; c=np.floor(v/W-of+.5); dy=(v/W-of-c)*2 # -1..1
    lim=1-np.abs(dy)**2.3*.62; m=(a>=0)&(a<lim)&(~dn); e=np.clip((lim-a)/.16,0,1); cc=(c.astype(int))%NY
    h=.22+.55*np.clip(a,0,1)+.22*(1-dy**2)+.16*np.exp(-(dy/.16)**2)*np.clip(1.2-a,0,1); h*=.55+.45*np.sqrt(e)
    H[m]=h[m]; E[m]=e[m]; G[m]=ton[i%NX,cc][m]; dn|=m
print('örtülü',dn.mean()); im=np.stack([H/1.05,G,E],-1); im=cv2.copyMakeBorder(im,16,16,16,16,cv2.BORDER_WRAP); im=cv2.GaussianBlur(im,(0,0),1.1)[16:-16,16:-16]; im=cv2.resize(im,(512,512),interpolation=cv2.INTER_AREA); cv2.imwrite('/home/claude/oyun/dag/assets/pul_n.jpg',np.clip(im*255,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,86])
