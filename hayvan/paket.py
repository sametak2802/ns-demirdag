# hayvan paketleri: python3 paket.py kurt domuz ayi at -> dag/assets/hay_<ad>.json
from yap import *
import zlib, ag
UZK=.12 # en uzun kıl (m) = E.w 127
g=np.random.default_rng(5)
def gurultu(P,olc,tohum=0): # yumuşak 3B gürültü 0..1
    r=np.random.default_rng(100+tohum); A=r.random((32,32,32)); q=P*olc+50.; i=np.floor(q).astype(int); f=q-i; f=f*f*(3-2*f); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+A[(i[:,0]+a)%32,(i[:,1]+b)%32,(i[:,2]+c)%32]*np.abs(1-a-f[:,0])*np.abs(1-b-f[:,1])*np.abs(1-c-f[:,2])
    return o
def ilk4(W):
    i=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,i,1); w/=w.sum(1,keepdims=True); q=np.floor(w*255+.5).astype(int); q[:,0]+=255-q.sum(1); return i.astype(np.uint8),np.clip(q,0,255).astype(np.uint8)
def yon(P,N,W,T,D): # D: kemik -> yatış yönü (ya da işlev)
    d=np.zeros_like(P)
    for k in AD:
        b=k[:-1] if k[0] in 'oa' else k; v=D.get(k,D.get(b,[0,-.3,-1])); v=v(P) if callable(v) else np.array(v,float); d+=W[:,IX[k]][:,None]*nr(v)
    d=d-N*(d*N).sum(1,keepdims=True); return nr(d)
def renk(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in(0,2,4)],float)/255
class Sert: # göz, tırnak, diş, toynak, koşum: köşe renkli sert parçalar
    def __init__(s): s.P=[];s.N=[];s.F=[];s.B=[];s.C=[];s.R=[];s.n=0
    def ek(s,P,F,kem,rk,pur=.5,met=0,kat=255,N=None,W=None):
        N=normal(P,F) if N is None else N; n=len(P); s.P.append(P); s.N.append(N); s.F.append(F+s.n); s.n+=n; b=np.zeros((n,len(AD))); 
        if W is None: b[:,IX[kem]]=1
        else: b=W
        s.B.append(b); c=np.broadcast_to(renk(rk) if isinstance(rk,str) else rk,(n,3)); s.C.append(np.concatenate([c,np.zeros((n,1))],1)); s.R.append(np.stack([np.full(n,pur),np.full(n,met),np.full(n,kat/255.),np.ones(n)],1))
def kure(c,r,n=14,m=10): # göz küresi, +z öne
    t=np.linspace(0,np.pi,m); p=np.linspace(0,2*np.pi,n); T,H=np.meshgrid(t,p,indexing='ij'); q=np.stack([np.sin(T)*np.cos(H),np.sin(T)*np.sin(H),np.cos(T)],-1).reshape(-1,3); F=[]
    for i in range(m-1):
        for j in range(n-1): a=i*n+j; F+=[[a,a+n,a+1],[a+1,a+n,a+n+1]]
    return q,np.array(F)
def cevir(q,ileri,yukari=(0,1,0)):
    z=nr(np.array(ileri,float)); x=nr(np.cross(np.array(yukari,float),z)); y=np.cross(z,x); return q[:,:1]*x+q[:,1:2]*y+q[:,2:]*z
def goz(S,c,ileri,r,kem='kafa',iris='#a87a2c',ic='#5a3a14',bebek=.42,irisr=.86,yatay=0,kir='#2a1c12'): # c merkez, ileri bakış
    q,F=kure(0,1,18,13); a=np.arccos(np.clip(q[:,2],-1,1)); e=np.sqrt((q[:,0]*(1 if not yatay else .55))**2+(q[:,1]*(1 if not yatay else 1.5))**2); C=np.zeros((len(q),3)); I,J,K=renk(iris),renk(ic),renk(kir); t=np.clip((a-bebek)/(irisr-bebek),0,1)[:,None]; C[:]=J*(1-t)+I*t; ton=.8+.4*gurultu(q*np.array([1,1,0]),7,3)[:,None]; C*=ton; C[a>irisr]=K; C[(e<np.sin(bebek))&(q[:,2]>0)]=.012
    P=cevir(q,ileri)*r+np.array(c); S.ek(P,F,kem,C,.06,0,255,N=nr(cevir(q,ileri)))
def boru(yol,yar,k=8,uc=True): # yarıçapı değişen boru
    yol=np.array(yol,float); yar=np.array(yar,float); n=len(yol); T=nr(np.gradient(yol,axis=0)); u=np.array([1.,0,0]) if abs(T[0][0])<.9 else np.array([0,1.,0]); P=[]; X=nr(np.cross(T[0],u))
    for i in range(n): X=nr(X-T[i]*(X@T[i])); Y=np.cross(T[i],X); a=np.arange(k)/k*2*np.pi; P.append(yol[i]+yar[i]*(np.cos(a)[:,None]*X+np.sin(a)[:,None]*Y))
    P=np.concatenate(P); F=[]
    for i in range(n-1):
        for j in range(k): a=i*k+j; b=i*k+(j+1)%k; F+=[[a,b,a+k],[b,b+k,a+k]]
    if uc: P=np.vstack([P,yol[-1]+T[-1]*yar[-1]*.4]); F+=[[(n-1)*k+j,(n-1)*k+(j+1)%k,len(P)-1] for j in range(k)]
    return P,np.array(F)
def yaz(ad,P,F,W,T,C,E,D,S=None,Y=None,lod=(4200,1300),ust=None,KS=None):
    N=normal(P,F); H=[];pk=Paket()
    def parca(nm,P,N,W,F,ek,lodlar):
        mn,mx=P.min(0),P.max(0); s=np.maximum(mx-mn,1e-6); h=dict(ad=nm,n=len(P),mn=mn.round(6).tolist(),s=s.round(6).tolist()); h['P']=pk.koy(np.round((P-mn)/s*65535).astype('<u2')); h['N']=pk.koy(np.round(N*127).astype(np.int8)); i,w=ilk4(W); h['si']=pk.koy(i); h['sw']=pk.koy(w)
        for k,a in ek.items(): h[k]=pk.koy(a)
        L=[F]+lodlar; h['L']=[[pk.koy(l.reshape(-1).astype('<u2')),int(l.size)] for l in L]; H.append(h); return [len(l) for l in L]
    class G: pass
    q=G(); q.P=P; q.F=F; q.m=np.zeros(len(F)); q.nor=lambda: N
    bL=[ag.incelt(q,h,w=.25,hata=.05) for h in lod]; u8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8); s8=lambda a:np.round(np.clip(a,-1,1)*127).astype(np.int8)
    r=[parca('govde',P,N,W,F,dict(C=u8(C),E=s8(E),D=u8(D)),bL)]
    if S and S.n: r.append(parca('sert',np.concatenate(S.P),np.concatenate(S.N),np.concatenate(S.B),np.concatenate(S.F),dict(C=u8(np.concatenate(S.C)),R=u8(np.concatenate(S.R))),[]))
    if Y: r.append(parca('kil',Y['P'],Y['N'],Y['W'],Y['F'],dict(C=u8(Y['C']),U=np.round(np.clip(Y['U'],0,1)*65535).astype('<u2')),[]))
    if KS: k_=G(); k_.P=KS['P'];k_.F=KS['F'];k_.m=np.unique(np.round(KS['C'][KS['F'][:,0]]*50).astype(int),axis=0,return_inverse=True)[1].ravel().astype(float);k_.nor=lambda:KS['N']; kl=[ag.incelt(k_,h,w=.12,hata=.04) for h in(3600,1100)]
    if KS: r.append(parca('kosum',KS['P'],KS['N'],KS['W'],KS['F'],dict(C=u8(KS['C']),R=u8(KS['R']),D=u8(KS['D'])),kl))
    z=base64.b64encode(zlib.compress(pk.b,9)).decode(); json.dump(dict(H=H,z=z,T={k:np.round(v,4).tolist() for k,v in T.items() if k not in('kafa_uc','cene_uc')},**(ust or {})),open(D_+f'hay_{ad}.json','w'),separators=(',',':')); print(ad,'köşe',len(P),'yüz',r,len(z)//1024,'KB')
D_='/home/claude/oyun/dag/assets/'
class Yuzey:
    def __init__(s,P,F):
        import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector; s.V=Vector; s.t=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(int(i) for i in f) for f in F])
    def isin(s,o,d,L=3.): r=s.t.ray_cast(s.V(o),s.V(nr(np.array(d,float))),L); return (np.array(r[0]),np.array(r[1])) if r[0] is not None else (None,None)
    def yakin(s,p): r=s.t.find_nearest(s.V(p)); return np.array(r[0]),np.array(r[1]),r[2]
def kure2(c,r,n=18,m=12): # elipsoit
    q,F=kure(0,1,n,m); return q*np.array(r)+np.array(c),F
def buz(P,N,L,o=.40): return P-N*(np.minimum(L,.055)*o)[:,None] # modelde kürk payı zaten var: deriyi içeri çek
def sivri(P,F,N,c,r): return np.linalg.norm(P-np.array(c),axis=1)<r
