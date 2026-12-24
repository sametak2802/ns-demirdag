# malzeme_yap.py: ambientCG (CC0) malzemeleri -> 4x4'lük iki döşeme (kumas_c: ayrıntı rengi, kumas_n: normal.xy + pürüz)
import cv2,glob,numpy as np,sys
D='/home/claude/ext2/acg/'; N=512; CK='/home/claude/oyun/dag/assets/'
L=[('kece','Fabric034'),('keten','Fabric066'),('kaba','Fabric045'),('brokar','Fabric085'),('deri','Leather014'),('deri2','Leather033B'),('deri3','Leather030'),('zincir','Chainmail004'),('celik','Metal052C'),('pas','Metal041B'),('dovme','Metal038'),('cizik','Metal056A'),('ince','Fabric030'),('ahsap','PH:rough_wood'),('kurk',None),('tas','PH:rock_boulder_dry'),('kiremit','PH:roof_slates_02'),('siva','PH:clay_plaster'),('duvar','PH:rustic_stone_wall'),('saman','PH:reed_roof_04')]
PZ='/home/claude/ext2/ph/zem/'; PK=dict(Color='diff',NormalGL='nor_gl',AmbientOcclusion='ao',Roughness=None)
def oku(a,k): 
    if a.startswith('PH:'):
        if not PK.get(k): return np.full((N,N,3),190,np.uint8)
        i=cv2.imread(PZ+a[3:]+'_'+PK[k]+'.jpg'); i=i[int(i.shape[0]*.08):] if 'reed' in a else i; return cv2.resize(i,(N,N),interpolation=cv2.INTER_AREA)
    p=[q for q in glob.glob(D+a+'/**/*'+k+'*.jpg',recursive=True)]; return cv2.resize(cv2.imread(p[0]),(N,N),interpolation=cv2.INTER_AREA) if p else None
def gur(sc,seed,ax=1): # döşenen gürültü
    r=np.random.default_rng(seed); f=np.fft.fft2(r.normal(size=(N,N))); y,x=np.meshgrid(np.fft.fftfreq(N)*N,np.fft.fftfreq(N)*N,indexing='ij'); k=np.exp(-((x/sc[0])**2+(y/sc[1])**2)); q=np.fft.ifft2(f*k).real; return (q-q.mean())/q.std()
def nrm(h,g): dx=(np.roll(h,-1,1)-np.roll(h,1,1))*g; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*g; n=np.dstack([-dx,dy,np.ones_like(h)]); return n/np.linalg.norm(n,axis=2,keepdims=True)
R_=(len(L)+3)//4; C=np.zeros((R_*N,4*N,3),np.uint8); M=np.zeros((R_*N,4*N,3),np.uint8)
for i,(ad,k) in enumerate(L):
    y,x=i//4*N,i%4*N
    if k:
        c=oku(k,'Color').astype(np.float32); n=oku(k,'NormalGL'); r=oku(k,'Roughness'); o=oku(k,'AmbientOcclusion'); c=c if o is None else c*(o.astype(np.float32)/255*.7+.3)
    else:
        if ad=='ahsap': h=gur((90,5),3)*.6+gur((160,14),4)*.5; c=np.dstack([92+h*14,112+h*17,128+h*19]); n=nrm(h,.35)
        elif ad=='kurk': h=gur((60,9),5)*.8+gur((120,20),6)*.7+gur((12,8),7)*.4; c=np.dstack([115+h*26]*3); n=nrm(h,.55)
        else: h=gur((20,20),8)*.8+gur((70,70),9)*.45+gur((6,6),10)*.6; c=np.dstack([118+h*15]*3); n=nrm(h,.5)
        n=((n[:,:,::-1]*.5+.5)*255); r=np.full((N,N,3),{'ahsap':150,'kurk':225,'tas':205}[ad],np.uint8)+0
    m=c.reshape(-1,3).mean(0); g=.45 if ad in('kece','brokar','ince','keten','kaba') else .75; c=c/m; l=c.mean(2,keepdims=True); c=l+(c-l)*(g if ad not in('ahsap','tas','kiremit','duvar','saman') else .9); C[y:y+N,x:x+N]=np.clip(c*118,0,255); n=n.astype(np.float32); rr=r[:,:,0].astype(np.float32); M[y:y+N,x:x+N]=np.dstack([128+(rr-rr.mean())*.9,n[:,:,1],n[:,:,2]]).clip(0,255) # B=pürüz, G=ny, R=nx
cv2.imwrite(CK+'kumas_c.jpg',C,[1,84]); cv2.imwrite(CK+'kumas_n.jpg',M,[1,84,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); print([a for a,_ in L]); import os; print([os.path.getsize(CK+f)//1024 for f in('kumas_c.jpg','kumas_n.jpg')],'KB')
