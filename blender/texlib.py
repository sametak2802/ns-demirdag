import numpy as np, cv2
def fn(n,beta=1.8,seed=0,lo=1,hi=1e9,aniso=(1,1)):
    """döşenebilir gürültü (ortalama 0, sapma 1)"""
    r=np.random.default_rng(seed); f=np.fft.rfft2(r.standard_normal((n,n)).astype(np.float32)); ky=np.fft.fftfreq(n)[:,None]*n*aniso[1]; kx=np.fft.rfftfreq(n)[None]*n*aniso[0]; k=np.sqrt(kx*kx+ky*ky); k[0,0]=1
    a=k**(-beta); a[(k<lo)|(k>hi)]=0; a[0,0]=0; x=np.fft.irfft2(f*a,s=(n,n)); return ((x-x.mean())/x.std()).astype(np.float32)
def cells(n,c,seed=0,jit=.95):
    """döşenebilir hücre gürültüsü: F1, F2, kimlik"""
    from scipy.spatial import cKDTree
    r=np.random.default_rng(seed); g=np.stack(np.meshgrid(np.arange(c),np.arange(c)),-1).reshape(-1,2)+.5+(r.random((c*c,2))-.5)*jit; g/=c; ids=np.arange(len(g)); P=[];I=[]
    for dx in(-1,0,1):
        for dy in(-1,0,1): P.append(g+[dx,dy]); I.append(ids)
    P=np.concatenate(P); I=np.concatenate(I); y,x=np.mgrid[0:n,0:n]; q=np.stack([(x+.5)/n,(y+.5)/n],-1).reshape(-1,2); d,i=cKDTree(P).query(q,k=2,workers=-1); return (d[:,0].reshape(n,n)*c).astype(np.float32),(d[:,1].reshape(n,n)*c).astype(np.float32),I[i[:,0]].reshape(n,n)
def normal(h,k=1.0,mip=1):
    """yükseklikten normal; h piksel biriminde"""
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*k; z=np.ones_like(h); l=np.sqrt(dx*dx+dy*dy+1); return np.dstack([(-dx/l*.5+.5),(-dy/l*.5+.5) ,(z/l*.5+.5)])  # glTF: y yukarı, görüntü v aşağı
def S(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def blur(h,s): # döşenebilir bulanık
    p=int(s*3)+1; q=cv2.copyMakeBorder(h.astype(np.float32),p,p,p,p,cv2.BORDER_WRAP); return cv2.GaussianBlur(q,(0,0),s)[p:-p,p:-p]
def save(path,rgb,q=88):
    a=(np.clip(rgb,0,1)*255+.5).astype(np.uint8); a=a if a.ndim==2 else a[...,::-1]
    if path.endswith('.jpg'): cv2.imwrite(path,a,[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    elif path.endswith('.webp'): cv2.imwrite(path,a,[cv2.IMWRITE_WEBP_QUALITY,q])
    else: cv2.imwrite(path,a)
def mix(a,b,t): t=t[...,None] if np.ndim(t)==2 and np.ndim(a)!=2 else t; return a*(1-t)+b*t
