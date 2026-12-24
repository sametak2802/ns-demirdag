# zemin2.py: fotoğraf taraması zeminler (Poly Haven, ambientCG; CC0) -> zemin_c.webp (2x4 x 1024) + zemin_n.jpg (2x4 x 512: normal.xy, yükseklik)
import cv2,numpy as np,glob,os
Z='/home/claude/ext2/ph/zem/'; CK='/home/claude/oyun/dag/assets/'
def ph(a): return [f'{Z}{a}_{k}.jpg' for k in('diff','nor_gl','disp','ao')]
def ac(a): g=lambda k:(glob.glob(f'{Z}{a}/*{k}*.jpg')+[None])[0]; return [g('Color'),g('NormalGL'),g('Displacement'),g('AmbientOcclusion')]
# (kaynak, hedef ortalama renk sRGB ya da None, doygunluk, karşıtlık)
L=[(ac('Ground037'),(112,108,62),.92,1.0),(ph('brown_mud_leaves_01'),(84,74,52),.95,1.0),(ac('Ground080'),(196,164,118),.9,.95),(ac('Snow006'),(224,230,238),.6,1.0),(ph('dark_rock'),(54,50,50),.8,1.05),(ac('Rock030'),(124,118,110),.75,1.05),(ph('brown_mud_dry'),(122,101,76),.85,.95),(ph('cliff_side'),(160,112,80),.85,1.0)]
C=np.zeros((4096,2048,3),np.uint8); N=np.zeros((2048,1024,3),np.uint8)
for i,(p,ort,sat,kon) in enumerate(L):
    c=cv2.resize(cv2.imread(p[0]),(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32); ao=cv2.resize(cv2.imread(p[3],0),(1024,1024)).astype(np.float32)/255 if p[3] and os.path.exists(p[3]) else 1
    if not np.isscalar(ao): c*=(.55+.45*ao)[:,:,None]
    # geniş alan ışık farkını düzle (tekrar belli olmasın)
    lo=np.stack([cv2.resize(cv2.GaussianBlur(cv2.copyMakeBorder(cv2.resize(c[:,:,k],(128,128),interpolation=cv2.INTER_AREA),64,64,64,64,cv2.BORDER_WRAP),(0,0),13)[64:-64,64:-64],(1024,1024),interpolation=cv2.INTER_CUBIC) for k in range(3)],2); m=c.reshape(-1,3).mean(0); c=c-(lo-m)*.7
    l=c.mean(2,keepdims=True); c=l+(c-l)*sat; m=c.reshape(-1,3).mean(0); t=np.array(ort[::-1],np.float32); c=t+(c-m)*kon*(t.mean()/m.mean())**.8; y,x=i//2*1024,i%2*1024; C[y:y+1024,x:x+1024]=np.clip(c,0,255)
    n=cv2.resize(cv2.imread(p[1]),(512,512),interpolation=cv2.INTER_AREA); h=cv2.resize(cv2.imread(p[2],0) if p[2] else cv2.cvtColor(n,cv2.COLOR_BGR2GRAY),(512,512),interpolation=cv2.INTER_AREA).astype(np.float32); h=(h-np.percentile(h,2))/max(np.percentile(h,98)-np.percentile(h,2),1); y,x=i//2*512,i%2*512; N[y:y+512,x:x+512]=np.dstack([np.clip(h*255,0,255),n[:,:,1],n[:,:,2]]) # B=yükseklik, G=ny, R=nx
cv2.imwrite(CK+'zemin_c.webp',C,[cv2.IMWRITE_WEBP_QUALITY,80]); cv2.imwrite(CK+'zemin_n.jpg',N,[1,86,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); print([os.path.getsize(CK+f)//1024 for f in('zemin_c.webp','zemin_n.jpg')],'KB'); cv2.imwrite('/tmp/zem2.jpg',cv2.resize(np.hstack([C[(i//2)*1024:(i//2+1)*1024,(i%2)*1024:(i%2+1)*1024] for i in range(8)]),(2000,250),interpolation=cv2.INTER_AREA))
