# gok.py: gerçek gök fotoğraflarından (Poly Haven, CC0) bulut haritası -> bulut.jpg (R: küme bulut örtüsü, G: ışık-gölge, B: kapalı hava)
import cv2,numpy as np,os
Z='/home/claude/ext2/ph/gok/'; W,H=2048,512
def ust(a): i=cv2.imread(Z+a+'.jpg'); h,w=i.shape[:2]; i=i[:h//2]; return cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def ort(a):
    i=ust(a); b,g,r=i[:,:,0],i[:,:,1],i[:,:,2]; l=i.mean(2); s=(b-r)/np.maximum(b,.02); return i,s,l
i,s,l=ort('kloofendal_48d_partly_cloudy_puresky'); y=np.arange(H)/H
bg=np.zeros_like(s); 
for k in range(H): bg[k]=np.percentile(s[k],82)
bg=cv2.GaussianBlur(bg,(0,0),14); al=np.clip((bg-s)/np.maximum(bg*.72,.06)-.10,0,1); al=al**.85; al*=np.clip((1-y)*12,0,1)[:,None]*0+1
al*=np.clip((H-1-np.arange(H))/14,0,1)[:,None] # ufuk
lb=cv2.GaussianBlur(l,(0,0),60); sh=np.clip(l/np.maximum(lb,.05)*.62-.05,0,1); sh=np.where(al>.05,sh,.6)
o,_,lo=ort('overcast_soil_puresky'); lb=cv2.GaussianBlur(lo,(0,0),70); ov=np.clip(lo/np.maximum(lb,.03)*.5,0,1)
def dik(m,g=64): # yatay dikişi yumuşat
    k=(np.arange(g)/g)[None]; q=m.copy(); q[:,:g]=m[:,:g]*k+m[:,-g:][:,::-1]*(1-k)*0+ (m[:,:1]*.5+m[:,-1:]*.5)*(1-k)*1; q[:,-g:]=m[:,-g:]*(1-k)+(m[:,:1]*.5+m[:,-1:]*.5)*k; return q
al=np.clip((al-.34)/.60,0,1); sh=np.clip((sh-.48)*2.3+.30,0,1); ov=np.clip((ov-.5)*2.2+.5,0,1); R=np.dstack([ov,sh,al])
cv2.imwrite('/home/claude/oyun/dag/assets/bulut.jpg',(R*255).clip(0,255).astype(np.uint8),[1,86,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); print(os.path.getsize('/home/claude/oyun/dag/assets/bulut.jpg')//1024,'KB'); cv2.imwrite('/tmp/bl.jpg',np.vstack([(np.repeat(c[:,:,None],3,2)*255).astype(np.uint8) for c in(R[:,:,2],R[:,:,1],R[:,:,0])]),[1,80])
