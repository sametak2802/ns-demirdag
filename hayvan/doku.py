# kürk kılı dokusu (döşenir): R kıl boyu, G kıl tonu, B tutam -> dag/assets/kurk.webp ; at yelesi kartı -> yele.webp
import numpy as np,cv2; from scipy.spatial import cKDTree
g=np.random.default_rng(7); N=512; MM=240 # 24 cm
def dagit(ara,j=.9): # sarsılmış ızgara
    k=int(MM/ara); u,v=np.meshgrid(np.arange(k),np.arange(k)); return (np.stack([u,v],-1).reshape(-1,2)+.5+(g.random((k*k,2))-.5)*j)/k*MM
kl=dagit(2.5); tt=dagit(8.5,1.0); bb=dagit(30,1.0); Bk=cKDTree(bb%MM,boxsize=MM); T=cKDTree(tt%MM,boxsize=MM); d,i=T.query(kl%MM); tr=g.random(len(tt)); db,ib=Bk.query(kl%MM); boy=(.34+.66*g.random(len(kl))**.9)*(1-.34*np.clip(d/6.5,0,1)**1.5)*(.72+.28*tr[i])*(1-.12*np.clip(db/20,0,1)); ton=.5*g.random(len(kl))+.5*tr[i]
K=cKDTree(kl%MM,boxsize=MM); y,x=np.mgrid[0:N,0:N]; p=np.stack([(x+.5)/N*MM,(y+.5)/N*MM],-1).reshape(-1,2); D,I=K.query(p,k=5); r=1.55; h=boy[I]*np.clip(1-(D/r)**2,0,1)**.55; b=h.argmax(1); R=h.max(1).reshape(N,N); G=ton[I[np.arange(len(I)),b]].reshape(N,N); dd,ii=T.query(p); B=((1-np.clip(dd/6.8,0,1)**1.2)*(.55+.45*tr[ii])).reshape(N,N)
im=np.stack([B,G,R],-1); im=(np.clip(im,0,1)*255).astype(np.uint8); cv2.imwrite('/home/claude/oyun/dag/assets/kurk.webp',im,[cv2.IMWRITE_WEBP_QUALITY,88]); cv2.imwrite('/tmp/hy/kurk.png',im)
# yele kartı: 256x512, yukarıdan aşağı kıllar (R ton, A saydamlık)
W,H=256,512; ton=np.zeros((H,W),np.float32); a=np.zeros((H,W),np.float32)
for s in range(210):
    x0=g.uniform(8,W-8); uc=x0+g.normal(0,16)*(1 if g.random()<.8 else 2.2); L=H*(.40+.60*g.random()**.8); t=np.linspace(0,1,40); f=g.uniform(.5,2.2); xs=x0+(uc-x0)*t**1.5+np.sin(t*np.pi*f+g.uniform(0,6))*3.5*t; ys=t*L; pts=np.stack([xs,ys],1); c=float(g.uniform(.30,1)); m=np.zeros((H,W),np.float32); w=g.choice([1,2,2,3]); cv2.polylines(m,[np.round(pts*8).astype(np.int32)],False,1.,w,cv2.LINE_AA,3); inc=np.clip((ys[-1]-np.arange(H))/(.28*L),0,1)[:,None]; m=m*np.sqrt(inc); ton=ton*(1-m)+c*m; a=np.maximum(a,m)
im=np.stack([ton/np.maximum(a,.05)]*3+[a],-1); im=np.clip(im,0,1); 
# saydam yerlere en yakın ton yayılsın
b=cv2.blur(ton,(31,31))/np.maximum(cv2.blur(a,(31,31)),.02); 
for k in range(3): im[...,k]=np.where(a>.25,im[...,k],np.clip(b,0,1))
cv2.imwrite('/home/claude/oyun/dag/assets/yele.webp',(im*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]); print('tamam')
v=np.hstack([cv2.resize(cv2.imread('/tmp/hy/kurk.png'),(768,768),interpolation=cv2.INTER_CUBIC),cv2.resize((im[...,:3]*im[...,3:]*255).astype(np.uint8),(384,768))]); cv2.imwrite('/tmp/hy/dk.jpg',v,[1,88])
