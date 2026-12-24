# yaprak2.py: gerçek yaprak ve ladin dalı fotoğraflarından (Poly Haven, CC0) dal kümeleri -> yaprak.webp, cam.webp, kabuk.jpg
import cv2,numpy as np,os
A='/home/claude/ext2/ph/agac/'; CK='/home/claude/oyun/dag/assets/'; r=np.random.default_rng(4)
def yukle(a,d,al): c=cv2.imread(f'{A}{a}__{d}.jpg').astype(np.float32); m=cv2.imread(f'{A}{a}__{al}.png',0); m=cv2.resize(m,(c.shape[1],c.shape[0])).astype(np.float32); return np.dstack([c,m])
def parcalar(I,enaz=2500,encok=2e5,sec=None): # bağlı parçaları kes (sapı altta varsay)
    n,l,s,_=cv2.connectedComponentsWithStats((I[:,:,3]>127).astype(np.uint8)); o=[]
    for i in range(1,n):
        x,y,w,h,a=s[i]
        if a<enaz or a>encok or w>I.shape[1]*.6 or (sec and not sec(x/I.shape[1],y/I.shape[0],w,h,a)): continue
        p=I[y:y+h,x:x+w].copy(); p[:,:,3]*=(l[y:y+h,x:x+w]==i); o.append(p)
    return o
def bas(T,P,x,y,aci,boy,renk=(1,1,1),ayna=False,sap=(.5,1.0)): # P'yi T üstüne: sap noktası (x,y), aci derece (0 yukarı), boy piksel
    h,w=P.shape[:2]; s=boy/h; M=cv2.getRotationMatrix2D((w*sap[0],h*sap[1]),-aci,s); M[0,2]+=x-w*sap[0]; M[1,2]+=y-h*sap[1]; Q=P[:,::-1] if ayna else P; k=max(1,int(1/s/1.5)); 
    if k>1: Q=cv2.GaussianBlur(Q,(0,0),k*.45)
    H,W=T.shape[:2]; pm=Q.copy(); pm[:,:,:3]*=pm[:,:,3:4]/255; X=cv2.warpAffine(pm,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR); a=X[:,:,3:4]/255; T[:,:,:3]=T[:,:,:3]*(1-a)+X[:,:,:3]*np.array(renk[::-1],np.float32); T[:,:,3:4]=T[:,:,3:4]*(1-a)+a*255
def dal(T,x0,y0,x1,y1,w,c=(62,50,38)): B=np.zeros(T.shape[:2],np.uint8); cv2.line(B,(int(x0*16),int(y0*16)),(int(x1*16),int(y1*16)),255,max(1,int(w)),cv2.LINE_AA,4); a=B[:,:,None]/255.; T[:,:,:3]=T[:,:,:3]*(1-a)+np.array(c[::-1],np.float32)*a; T[:,:,3:4]=np.maximum(T[:,:,3:4],a*255)
def kume(P,n,boy,W=1024,R=.44,ton=((1,1,1),),dalsay=9,aciklik=1.0): # yuvarlak yaprak kümesi: ince dallar + üstüne yapraklar
    T=np.zeros((W,W,4),np.float32); uc=[]; c=W/2
    for i in range(dalsay):
        a=i/dalsay*2*np.pi+r.uniform(-.25,.25); o_=W*.20*np.sqrt(r.random()) if i%2 else 0; b_=r.uniform(0,6.28); x,y,l=c+np.sin(b_)*o_,c*1.02-np.cos(b_)*o_,W*R*r.uniform(.70,1.02)*(.62 if i%2 else 1); d=a; st=9; px,py=x,y
        for k in range(st):
            d+=r.normal(0,.13); q=l/st; nx,ny=px+np.sin(d)*q,py-np.cos(d)*q; dal(T,px,py,nx,ny,(1-k/st)*W*.0085+1); uc.append((nx,ny,d,k/st)); 
            if k>1 and r.random()<.75: 
                e=d+r.choice([-1,1])*r.uniform(.5,1.0); m=q*r.uniform(1.,2.2); ex,ey=nx+np.sin(e)*m,ny-np.cos(e)*m; dal(T,nx,ny,ex,ey,W*.003+1); uc.append((ex,ey,e,k/st)); uc.append(((nx+ex)/2,(ny+ey)/2,e,k/st))
            px,py=nx,ny
    L=[]
    for i in range(n): x,y,d,k=uc[r.integers(len(uc))]; L.append((r.random(),x+r.normal(0,W*.012),y+r.normal(0,W*.012),d+r.choice([-1,1])*r.uniform(.2,1.35)))
    L.sort()
    for i,(z,x,y,d) in enumerate(L):
        t=np.array(ton[r.integers(len(ton))])*(.62+.50*(i/len(L)))*r.uniform(.85,1.12); s=boy*W*r.uniform(.7,1.25); q=P[r.integers(len(P))]; bas(T,q,x,y,np.degrees(d),s,t,r.random()<.5)
    return T
def ladin(P,W=512,H=1024,kar=0,seed=1): # ladin/göknar dalı: orta sap + iki yana sürgünler
    rr=np.random.default_rng(seed); T=np.zeros((H,W,4),np.float32); x=W/2; dal(T,x,H-4,x+rr.normal(0,6),H*.10,9,(58,46,36)); L=[]; n=22
    for i in range(n):
        t=i/(n-1); y=H*(.955-.80*t); l=W*(.66*(1-t)**.75+.22)*rr.uniform(.88,1.1)*(1 if t>.08 else .72); L.append((y,1,54-16*t+rr.normal(0,5),l)); L.append((y-H*.014,-1,54-16*t+rr.normal(0,5),l))
    L.append((H*.17,1,2,W*.40)); 
    for y,s,a,l in L: q=P[rr.integers(len(P))]; bas(T,q,x+rr.normal(0,3),y,a*s,l,np.array([1.0,1.0,1.0])*rr.uniform(.78,1.12),rr.random()<.5)
    if kar:
        f=cv2.GaussianBlur(rr.normal(size=(H,W)).astype(np.float32),(0,0),11); f=(f-f.mean())/f.std(); f2=cv2.GaussianBlur(rr.normal(size=(H,W)).astype(np.float32),(0,0),2.2); f2/=f2.std(); xx=np.abs(np.arange(W)/W-.5)*2; m=np.clip((f*.55+f2*.35+.55-.45*xx[None])*1.1,0,1)[:,:,None]; T[:,:,:3]=T[:,:,:3]*(1-m*.92)+np.array([244,238,230],np.float32)*(.86+.12*np.clip(f2,-1,1)[:,:,None])*m*.92
    return T
yp=lambda P:[q for q in P if q.shape[0]>40]
s1=parcalar(yukle('shrub_01','Diffuse','Alpha'),9000,12e4,lambda x,y,w,h,a:h>w*.9 and x+w/1024<.98 and y>.0 and a/(w*h)>.4 and x<.85); it=parcalar(yukle('island_tree_02','leaves_diff','leaves_alpha'),9000); s3=parcalar(yukle('shrub_03','Diffuse','Alpha'),6000,1e5,lambda x,y,w,h,a:a/(w*h)>.45 and x<.72 and y<.85); ts=[np.rot90(q).copy() for q in parcalar(yukle('tree_small_02','leaves_diff','leaves_alpha'),2500,2e4,lambda x,y,w,h,a:w>h and x<.36)]; fir=parcalar(yukle('fir_tree_01','twig_diff','twig_alpha'),6000,1e5,lambda x,y,w,h,a:x>.18 and y<.86 and h>150)
print(len(s1),len(it),len(s3),len(ts),len(fir),[q.shape[:2] for q in fir])
Y=np.zeros((1024,1024,4),np.float32); kc=lambda T,n:cv2.resize(T,(n,n),interpolation=cv2.INTER_AREA)
Y[:512,:512]=kc(kume(it,900,.058,ton=((.62,.78,.52),(.72,.86,.56),(.80,.88,.50),(.55,.70,.48)),dalsay=22,R=.46),512); Y[:512,512:]=kc(kume(s3,820,.043,ton=((.60,.80,.62),(.68,.86,.60),(.52,.74,.62)),R=.46,dalsay=22),512); Y[512:,512:]=kc(kume(it+ts,900,.050,ton=((.80,.88,.66),(.92,.95,.66),(.70,.80,.62)),R=.46,dalsay=24),512)
for i in(0,1): Y[512:,i*256:(i+1)*256]=cv2.resize(ladin(fir,512,1024,0,3+i),(256,512),interpolation=cv2.INTER_AREA)
K=np.zeros((1024,1024,4),np.float32)
for i in(0,1): K[:,i*512:(i+1)*512]=ladin(fir,512,1024,1,7+i)
def doldur(I): # saydam yerleri komşu renkle doldur
    c,a=I[:,:,:3],I[:,:,3]; m=(a>90).astype(np.float32); o=c*m[:,:,None]; w=m.copy(); X=np.where(m[:,:,None]>0,c,0)
    for s in(3,9,31,91): b=cv2.blur(o,(s,s)); d=cv2.blur(w,(s,s)); q=b/np.maximum(d,1e-4)[:,:,None]; bos=(X.sum(2)==0)&(d>.001); X[bos]=q[bos]
    return np.dstack([X,a]).clip(0,255).astype(np.uint8)
for ad,I in(('yaprak',Y),('cam',K)): o=doldur(I); cv2.imwrite(CK+ad+'.webp',o,[cv2.IMWRITE_WEBP_QUALITY,84]); print(ad,os.path.getsize(CK+ad+'.webp')//1024,'KB')
kb=cv2.imread(A+'island_tree_02__branches_diff.jpg'); kb=cv2.resize(kb,(512,512),interpolation=cv2.INTER_AREA); cv2.imwrite(CK+'kabuk.jpg',kb,[1,82]); L=[]
for f in('yaprak','cam'): i=cv2.imread(CK+f+'.webp',-1); a=i[:,:,3:4]/255.; L.append(cv2.resize((i[:,:,:3]*a+np.array([200,160,140])*(1-a)).astype(np.uint8),(800,800),interpolation=cv2.INTER_AREA))
cv2.imwrite('/tmp/yap2.jpg',np.hstack(L))
