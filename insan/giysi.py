# giysi.py: gövde üstüne kesilen, C'de benzetilen (kumas.c) giysiler; örgü parçaları (kemer, pul, kabuk, börk, tolga)
import sys; sys.path.insert(0,'/home/claude/oyun/insan'); from geo import *; import ctypes,os,math; from scipy.spatial import cKDTree; import scipy.sparse as sp
if not os.path.exists('/tmp/kumas.so') or os.path.getmtime('/tmp/kumas.so')<os.path.getmtime('/home/claude/oyun/insan/kumas.c'): os.system('gcc -O3 -march=native -ffast-math -shared -fPIC /home/claude/oyun/insan/kumas.c -o /tmp/kumas.so -lm')
_K=ctypes.CDLL('/tmp/kumas.so')
S=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
rs=np.random.default_rng(7)
class Beden:
    def __init__(o,V):
        o.V=V; o.isk=bagla(V); ISK[0]=o.isk; o.b=mh.taban(); o.m=(V-[0,o.isk['yer'],0])*.1; o.J=o.isk['J']; o.ad,o.W=mh.agirlik(); b=o.b; o.bf=[f for f,g in zip(b['F'],b['G']) if g=='body']; o.bi=np.array(sorted({i for f in o.bf for i,_ in f})); q=np.array([[f[0][0],f[k][0],f[k+1][0]] for f in o.bf for k in range(1,len(f)-1)]); o.bt=q; o.N=normaller(o.m,q)
        # SDF: gövde köşeleri + yüz ortaları, en yakın noktanın normaliyle işaret
        P=np.concatenate([o.m[o.bi],o.m[q].mean(1)]); fn=np.cross(o.m[q[:,1]]-o.m[q[:,0]],o.m[q[:,2]]-o.m[q[:,0]]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12); N=np.concatenate([o.N[o.bi],fn]); o.kd=cKDTree(P); o.kP,o.kN=P,N; o.h=.0125; o.o=np.array([-.68,-.04,-.34]); n=(np.array([1.36,1.78,.80])/o.h).astype(int); g=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3)*o.h+o.o; d,i=o.kd.query(g,k=3,workers=2); v=g[:,None]-P[i]; w=1/(d+1e-3)**2; sg=((v*N[i]).sum(2)*w).sum(1)/w.sum(1); t=np.clip((abs(sg)-.02)/.03,0,1); o.sdf=(sg*(1-t)+np.where(sg<0,-1,1)*d[:,0]*t).astype('f4').reshape(n)
        kl=o.W[:,[o.ad.index(k_) for k_ in o.ad if k_.startswith(('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'))]].sum(1); kk=np.concatenate([kl[o.bi]<.5,kl[q].mean(1)<.5]); o.kdG=cKDTree(P[kk]); NG_=N[kk]; PG=P[kk]; d,i=o.kdG.query(g,k=3,workers=2); v=g[:,None]-PG[i]; w=1/(d+1e-3)**2; sg=((v*NG_[i]).sum(2)*w).sum(1)/w.sum(1); t=np.clip((abs(sg)-.02)/.03,0,1); o.sdfG=(sg*(1-t)+np.where(sg<0,-1,1)*d[:,0]*t).astype('f4').reshape(n)
    def uz(o,P,g=0): from scipy.ndimage import map_coordinates; return map_coordinates(o.sdfG if g else o.sdf,((P-o.o)/o.h).T,order=1,mode='nearest')
    def bol(o,ad,k): return o.W[:,[o.ad.index(q) for q in o.ad if q.startswith(k)]].sum(1)
def bol2(P,F,A): # dörtgen ağı ikiye böl (doğrusal) + A öznitelikleri
    F=np.asarray(F); n=len(P); e=np.sort(np.stack([F,np.roll(F,-1,1)],2).reshape(-1,2),1); u,inv=np.unique(e,axis=0,return_inverse=True); inv=inv.reshape(-1,4); m=n+len(u); c=m+np.arange(len(F)); f=lambda X:np.concatenate([X,X[u].mean(1),X[F].mean(1)]); Q=np.concatenate([np.stack([F[:,k],n+inv[:,k],c,n+inv[:,k-1]],1) for k in range(4)]); return f(P),Q,f(A)
def kenarlar(F): # dörtgen/üçgen -> tekil kenarlar, komşu matrisi
    F=np.asarray(F); e=np.sort(np.stack([F,np.roll(F,-1,1)],2).reshape(-1,2),1); e=e[e[:,0]!=e[:,1]]; u,c=np.unique(e,axis=0,return_counts=True); return u,c
def yumusat(P,F,tur=2,l=.5,tut=None):
    e,_=kenarlar(F); n=len(P); M=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); d=np.asarray(M.sum(1)).ravel(); M=sp.diags(1/np.maximum(d,1))@M; X=P.copy()
    for _ in range(tur): Y=X+l*(M@X-X); X=Y if tut is None else np.where(tut[:,None],X,Y)
    return X
def dik(F): # dörtgen -> üçgen
    F=np.asarray(F); return np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]) if F.shape[1]==4 else F
def ayikla(P,F,*A):
    F=np.asarray(F); u,inv=np.unique(F,return_inverse=True); return (P[u],inv.reshape(F.shape))+tuple(a[u] for a in A)
def benzet(bd,P,F,R,pin,kal=.010,adim=260,iter=14,dt=1/90,g=-9.8,sonum=.02,surt=.6,oz=.0,bk=.10,sk=.25,hedef=None,cek=None,sicrama=.0015,kolsuz=0):
    """P başlangıç, R dinlenme biçimi (kenar boyları buradan), pin: ters kütle (0 sabit)"""
    e,_=kenarlar(F); n=len(P); F=np.asarray(F)
    # bükülme: iki komşuluk uzaklığı
    M=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); M2=(M@M).tocoo(); k=(M2.row<M2.col)&(M2.data>=1); b=np.stack([M2.row[k],M2.col[k]],1); Eset=set(map(tuple,e)); b=np.array([q for q in b.tolist() if (q[0],q[1]) not in Eset]); 
    X=(P+rs.normal(0,sicrama,P.shape)*(np.asarray(pin)[:,None]>0)).astype('f4').copy(order='C'); f=lambda a,t='f4':np.ascontiguousarray(a,dtype=t); p=lambda a:a.ctypes.data_as(ctypes.c_void_p); W=f(pin); E=f(rs.permutation(e),'i4'); L=f(boy_(R,E[:,0],E[:,1])); B=f(rs.permutation(b),'i4'); LB=f(boy_(R,B[:,0],B[:,1])); kl=f(np.broadcast_to(kal,(n,))); ce=f(np.full(len(E),sk)); cb=f(np.full(len(B),bk)); hd=f(R[0] if isinstance(R,tuple) and hedef is None else (R if hedef is None else hedef)); ck=f(cek) if cek is not None else None; o=f(bd.o); q=ctypes.c_float; s=f(bd.sdfG if kolsuz else bd.sdf)
    _K.benzet(n,p(X),p(W),len(E),p(E),p(L),p(ce),len(B),p(B),p(LB),p(cb),*[int(x) for x in s.shape],p(s),p(o),q(bd.h),p(kl),q(surt),adim,iter,q(dt),q(g),q(sonum),q(oz),p(hd),p(ck) if ck is not None else None); return X.astype(float)
def tayt(bd,sec): # helper-tights yüzleri
    b=bd.b; F=[[i for i,_ in f] for f,g in zip(b['F'],b['G']) if g=='helper-tights']; F=np.array([f for f in F if len(f)==4]); c=bd.m[F].mean(1); return F[sec(c,F)]
def ust(bd,kemer=1.06,bol=1.0,kolbol=1.0,yakaon=1.475,yakaarka=1.560,uzun=1.10,kolson=1.0,seed=3): # gövde + kollar
    J=bd.J; F=tayt(bd,lambda c,F:(c[:,1]>kemer-.06)|(abs(c[:,0])>.34)); P,F,W=ayikla(bd.m,F,bd.W); 
    for _ in range(2): P,F,W=bol2(P,F,W)
    P=yumusat(P,F,3); k=P[F].min(1)[:,1]>kemer-.012; k|=abs(P[F].mean(1)[:,0])>.34
    ny=P[F].mean(1); on=S(-.02,.10,ny[:,2]); yk=yakaarka+(yakaon+abs(ny[:,0])*1.35-yakaarka)*on; k&=~((ny[:,1]>yk)&(abs(ny[:,0])<.13)); P,F,W=ayikla(P,F[k],W); T=dik(F); N=normaller(P,T); kol=W[:,[bd.ad.index(q) for q in bd.ad if q.startswith(('upperarm','lowerarm','hand'))]].sum(1); alt=W[:,[bd.ad.index(q) for q in bd.ad if q.startswith(('lowerarm','hand'))]].sum(1)
    kw=np.zeros(len(P)); 
    for s in 'lr': a,h=J['lowerarm_'+s],J['hand_'+s]; u=((P-a)@(h-a))/((h-a)@(h-a)); kw=np.maximum(kw,np.where(np.sign(P[:,0])==np.sign(a[0]),u,0)*(alt>.4))
    man=S(.80,.97,kw); by=S(.10,0,P[:,1]-kemer)*(kol<.5); kal=.011*bol*(1-.35*by)*(1-kol)+(.015*kolbol*(1-man)+.006*man)*kol; P0=P+N*(kal*1.15)[:,None]
    # dinlenme biçimi: kol ve gövde boyuna uzun, enine bol
    R=P0.copy(); w=1-kol; R[:,1]=np.where(kol<.5,kemer+(P0[:,1]-kemer)*(1+.05*w),P0[:,1]); 
    e,c=kenarlar(F); kn=np.zeros(len(P),bool); kn[e[c==1].ravel()]=1; pin=np.ones(len(P)); bel=(kol<.3)&(P[:,1]<kemer+.004); pin[bel]=0; cek=np.zeros(len(P)); cek[kn&~bel]=.35; mans=kn&(kw>.9); cek[mans]=.5
    # kenar boyu çarpanı: R'yi köşe köşe değil kenarda büyütmek yerine ölçekli kopya
    s=1+.07*w+(uzun-1)*kol*(1-man); X=benzet(bd,P0,F,(R,s),pin,kal=np.maximum(kal*.62,.0055),hedef=P0,cek=cek,adim=300,iter=16,dt=1/200,bk=.16,sk=.35,surt=.4,g=-7); return dict(P=X,F=F,W=W,P0=P0,kol=kol,kw=kw,kn=kn,man=man)
def boy_(R,a,b): # R: noktalar ya da (noktalar, köşe çarpanı)
    if isinstance(R,tuple): return np.linalg.norm(R[0][a]-R[0][b],axis=1)*(R[1][a]+R[1][b])*.5
    return np.linalg.norm(R[a]-R[b],axis=1)
