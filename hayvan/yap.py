# gerçekçi hayvanlar: iskelet, ağırlık, duruş düzeltme, kürk boyu/yönü/rengi, uzak modeller -> dag/assets/hay_<ad>.json (+ doku)
# python3 yap.py kurt domuz ayi at     (önce hazirla: /tmp/hy/<ad>.npz)
import sys,json,os,math,base64,gzip,numpy as np; sys.path.insert(0,'/home/claude/oyun/hayvan'); sys.path.insert(0,'/home/claude/oyun/insan')
from scipy import sparse; from scipy.spatial import cKDTree
D='/home/claude/oyun/dag/assets/'
AD=['kok','bel','gogus','boyun','kafa','cene','kuy0','kuy1','kuy2']+[a+s for s in 'lr' for a in ('o0','o1','o2','a0','a1','a2')]; IX={k:i for i,k in enumerate(AD)}
UC={'bel':'gogus','gogus':'boyun','boyun':'kafa','kuy0':'kuy1','kuy1':'kuy2','kuy2':'kuy3','o0':'o1','o1':'o2','o2':'o3','a0':'a1','a1':'a2','a2':'a3'}
S=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
nr=lambda v: v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def iki(T): # sağ taraf ayna
    o=dict(T)
    for k in list(T):
        if k[0] in 'oa' and k[1:].isdigit(): x,y,z=T[k]; o[k+'l']=[x,y,z]; o[k+'r']=[-x,y,z]; del o[k]
    o['kok']=[0,(o['bel'][1]+o['gogus'][1])/2,(o['bel'][2]+o['gogus'][2])/2]; return o
def ucu(T,k):
    s=k[-1] if k[0] in 'oa' else ''; b=k[:-1] if s else k
    if b=='kafa': return np.array(T['kafa'])+np.array(T.get('kafa_uc',[0,-.02,.25]))
    if b=='cene': return np.array(T['cene'])+np.array(T.get('cene_uc',[0,-.02,.12]))
    return np.array(T[UC[b]+s])
def komsu(F,n):
    i=np.concatenate([F[:,0],F[:,1],F[:,2],F[:,1],F[:,2],F[:,0]]); j=np.concatenate([F[:,1],F[:,2],F[:,0],F[:,0],F[:,1],F[:,2]]); A=sparse.coo_matrix((np.ones(len(i)),(i,j)),(n,n)).tocsr(); A.data[:]=1; d=np.asarray(A.sum(1)).ravel(); return sparse.diags(1/np.maximum(d,1))@A
def kaynak(P,F): # UV dikişinde ayrılmış köşeleri tek say
    q=np.round(P*20000).astype(np.int64); _,u,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); return u,inv.ravel()
def normal(P,F):
    u,inv=kaynak(P,F); n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros((len(u),3)); 
    for c in range(3): np.add.at(N,inv[F[:,c]],n)
    return nr(N)[inv]
def agirlik(P,F,T,kural=None,sert=4.5,tur=10,kat={}): # kemik parçasına uzaklık + ağ üstünde yumuşatma
    n=len(P); W=np.zeros((n,len(AD))); x=P[:,0]
    for k in AD:
        if k in('kok','cene'): continue
        a=np.array(T[k],float); b=ucu(T,k); 
        if k=='bel': a=a-np.array([0,0,.15]); b=(np.array(T['bel'])+np.array(T['gogus']))/2
        if k=='gogus': a=(np.array(T['bel'])+np.array(T['gogus']))/2
        d=b-a; t=np.clip(((P-a)@d)/max(d@d,1e-9),0,1); r=np.linalg.norm(P-(a+t[:,None]*d),axis=1)*({'o0':1.12,'a0':1.10}.get(k[:-1],1) if k[0] in 'oa' else .80 if k in('bel','gogus') else 1)*kat.get(k[:-1] if k[0] in 'oa' else k,1)
        w=1/(r+.02)**sert
        if k[0] in 'oa': w=w*(S(-.02,.03,x) if k[-1]=='l' else S(-.02,.03,-x))
        W[:,IX[k]]=w
    if kural: kural(P,W)
    W/=W.sum(1,keepdims=True); u,inv=kaynak(P,F); A=komsu(inv[F],len(u)); w=W[u]
    for _ in range(tur): w=.45*w+.55*(A@w)
    W=w[inv]; return W/W.sum(1,keepdims=True)
def dondur(a,b): # a yönünü b yönüne çeviren en kısa dönüş
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c+1e-9)
def durus(P,W,T0,T1,kal={},boy={}): # yeni duruş: eklemler T0 -> T1, kal: kemik başına kalınlık
    Q=np.zeros_like(P)
    for k in AD:
        w=W[:,IX[k]]
        if w.max()<1e-4: continue
        a0=np.array(T0[k],float); a1=np.array(T1[k],float)
        if k in('kok',): R=np.eye(3); M=R
        else:
            d0=ucu(T0,k)-a0; d1=ucu(T1,k)-a1; l0,l1=np.linalg.norm(d0),np.linalg.norm(d1); R=dondur(d0,d1); y=d0/l0; b=k[:-1] if k[0] in 'oa' else k; q=kal.get(b,1); sx,sr=(q if isinstance(q,tuple) else (q,q)); L=boy.get(b,l1/l0); X=np.array([1.,0,0]); X=X-X@y*y; X/=np.linalg.norm(X); Z=np.cross(X,y); M=R@(L*np.outer(y,y)+sx*np.outer(X,X)+sr*np.outer(Z,Z))
        Q+=w[:,None]*((P-a0)@M.T+a1)
    return Q
def yumusat(P,F,m,n=6): # m: köşe başına yumuşatma payı
    u,inv=kaynak(P,F); A=komsu(inv[F],len(u)); p=P[u].copy(); mm=m[u][:,None]
    for i in range(n): p=p+mm*.5*(A@p-p); p=p-mm*.52*(A@p-p) if i%2 else p
    return p[inv]
def kapama(P,N,F,n=48,uzak=.35): # köşe başına kapalılık (AO), ışın atarak
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    t=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(int(i) for i in f) for f in F]); g=np.random.default_rng(3); i=np.arange(n)+.5; ph=np.arccos(1-1*i/n); th=np.pi*(1+5**.5)*i; H=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1); u,inv=kaynak(P,F); o=np.zeros(len(u))
    for a,j in enumerate(u):
        z=N[j]; x=np.cross(z,[0,1,.2]); x/=np.linalg.norm(x)+1e-9; y=np.cross(z,x); d=H[:,:1]*x+H[:,1:2]*y+H[:,2:]*z; s=0; b=Vector(P[j]+z*.006)
        for q in d:
            r=t.ray_cast(b,Vector(q),uzak); s+=1 if r[0] is None else r[3]/uzak*.7
        yer=np.clip(.55+.45*(d[:,1]>-P[j,1]/.8),0,1).mean(); o[a]=s/n*(.75+.25*yer)
    return o[inv]
class Paket:
    def __init__(s): s.b=b''; 
    def koy(s,a): 
        s.b+=b'\0'*((-len(s.b))%4); o=len(s.b); s.b+=a.tobytes(); return o
def sadeles(P,F,oran,koru=None): # aynı köşelerle daha az üçgen (uzak model)
    import ag; 
    if hasattr(ag,'incelt'): return ag.incelt(P,F,oran)
