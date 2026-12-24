# ot.py: gerçek ot yaprağı fotoğraflarından (Poly Haven grass_medium_02/01, CC0) öbekler -> ot.webp (4 göz: 2 uzun, 1 kısa sık, 1 başaklı/kuru)
import cv2,numpy as np,os,sys; sys.path.insert(0,'/home/claude/oyun/arac'); src=open('/home/claude/oyun/arac/yaprak2.py').read(); exec(src[:src.index("yp=lambda")])
r=np.random.default_rng(11)
def bicaklar(dry=0): # dik duran ot yaprakları
    I=yukle('grass_medium_02','dry_diff' if dry else 'Diffuse','Alpha'); o=[]
    for q in parcalar(I,1200,2e5):
        h,w=q.shape[:2]
        if w>h: q=np.rot90(q).copy(); h,w=q.shape[:2]
        if h<330: continue
        a=q[:,:,3]; w2=max(24,int(w*.62)); q=cv2.resize(q,(w2,h),interpolation=cv2.INTER_AREA); a=q[:,:,3]; xx=np.arange(w2)[None]; m=(a*xx).sum(1)/np.maximum(a.sum(1),1); m=cv2.GaussianBlur(m[:,None].astype(np.float32),(1,41),9)[:,0]; hw=np.array([np.count_nonzero(r_>127) for r_ in a])/2; k=np.clip(np.arange(h)/h/.62,0,1)**.75; hw=np.maximum(hw,1)*k+.6; q[:,:,3]=a*np.clip(hw[:,None]-np.abs(xx-m[:,None])+.5,0,1); o.append(q)
    return o
Y,K=bicaklar(0),bicaklar(1); print(len(Y),len(K),[q.shape[:2] for q in Y])
def obek(n,W,H,boy,yay,kuru,ton=(1,1,1),alt=.5): # alt ortadan yelpaze
    T=np.zeros((H,W,4),np.float32); L=[]
    for i in range(n): k=i/n; a=r.normal(0,1)*yay; L.append((r.random(),W/2+r.normal(0,W*.13)+a*.8,a,H*boy*r.uniform(.42,1.0)*(1-abs(a)/140)))
    L.sort()
    for i,(z,x,a,b) in enumerate(L):
        P=K if r.random()<kuru else Y; q=P[r.integers(len(P))]; d=.48+.62*i/n; c=np.array(ton)*d*r.uniform(.8,1.15); bas(T,q,np.clip(x,W*.12,W*.88),H-2,a,b,c,r.random()<.5,(.5,1.0))
    g=np.linspace(1,.0,H)[:,None,None]; T[:,:,:3]*=(.42+.58*np.clip(g*1.9,0,1)); return T
def basak(T,n): # tohumlu uzun saplar
    H,W=T.shape[:2]
    for i in range(n):
        x=W/2+r.normal(0,W*.12); a=r.normal(0,9); l=H*r.uniform(.75,.97); th=np.radians(a); x1,y1=x+np.sin(th)*l,H-np.cos(th)*l; dal(T,x,H,x1,y1,2.2,(150,134,84))
        for k in range(26): t=.72+.28*k/26; px,py=x+(x1-x)*t,H+(y1-H)*t; s=(1-abs(k/26-.45)*1.1)*9+3; e=th+(1 if k%2 else -1)*r.uniform(.3,.6); g_=r.uniform(.62,1.05); dal(T,px,py,px+np.sin(e)*s,py-np.cos(e)*s,2.0,(168*g_,146*g_,92*g_))
    return T
C=512; AT=np.zeros((512,2048,4),np.float32); AT[:,0:512]=obek(150,C,C,.98,15,.20,(.86,1.0,.70)); AT[:,512:1024]=obek(130,C,C,.96,21,.45,(.95,.98,.72)); AT[:,1024:1536]=obek(210,C,C,.56,25,.22,(.84,.98,.66)); AT[:,1536:]=basak(obek(110,C,C,.80,19,.80,(1.0,.96,.78)),9)
s0=src[src.index("def doldur"):src.index("for ad,I in(")]; exec(s0); o=doldur(AT); cv2.imwrite(CK+'ot.webp',o,[cv2.IMWRITE_WEBP_QUALITY,84]); print(os.path.getsize(CK+'ot.webp')//1024,'KB'); a=o[:,:,3:4]/255.; cv2.imwrite('/tmp/ot.jpg',(o[:,:,:3]*a+np.array([200,170,150])*(1-a)).astype(np.uint8))
