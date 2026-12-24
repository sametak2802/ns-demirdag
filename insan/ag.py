# ag.py: örgü kabı + kesme, kalınlık, süpürme, plaka, kürk; hepsi köşe başına tam kemik ağırlığı taşır
import sys; sys.path.insert(0,'/home/claude/oyun/insan'); from giysi import *
EK=['burul_l','burul_r','cene','kapak','goz_l','goz_r']+[f'etek_{a}{i}' for a in('fl','dl','l','bl','br','r','dr','fr') for i in(1,2)]+['sac1','sac2','sac3']; KEM=sirali+EK; NK=len(KEM); KI={k:i for i,k in enumerate(KEM)}
MAL=[]; MI={}
def mal(ad,renk,kat='duz',pur=.8,met=0.,boya=0,isi=0.,olc=1.): # renk: '#rrggbb'
    if ad not in MI: MI[ad]=len(MAL); MAL.append(dict(ad=ad,renk=renk,kat=kat,pur=pur,met=met,boya=boya,isi=isi,olc=olc))
    return MI[ad]
def genis(W,ad): # game_engine sütunları -> KEM
    M=np.zeros((len(W),NK)); [M.__setitem__((slice(None),KI[k]),W[:,j]) for j,k in enumerate(ad)]; return M
def tek(k,n): M=np.zeros((n,NK)); M[:,KI[k]]=1; return M
class Ag:
    def __init__(o,P,F,W,m=0,ao=None,N=None): o.P=np.asarray(P,float).reshape(-1,3); o.F=dik(np.asarray(F,int)) if len(F) else np.zeros((0,3),int); o.W=W; o.m=np.full(len(o.F),m) if np.isscalar(m) else np.asarray(m); o.a=np.ones(len(o.P)) if ao is None else ao; o.N=N
    def __add__(o,b):
        if o is None: return b
        if b is None: return o
        n=len(o.P); N=np.concatenate([o.nor(),b.nor()]); return Ag(np.concatenate([o.P,b.P]),np.concatenate([o.F,b.F+n]),np.concatenate([o.W,b.W]),np.concatenate([o.m,b.m]),np.concatenate([o.a,b.a]),N)
    __radd__=lambda o,b:o
    def nor(o): return normaller(o.P,o.F) if o.N is None else o.N
    def sec(o,k): # yüz seç
        u,inv=np.unique(o.F[k],return_inverse=True); return Ag(o.P[u],inv.reshape(-1,3),o.W[u],o.m[k],o.a[u],None if o.N is None else o.N[u])
    def kopya(o): return Ag(o.P.copy(),o.F.copy(),o.W.copy(),o.m.copy(),o.a.copy(),None if o.N is None else o.N.copy())
    def kes(o,s): # s=0 eğrisi boyunca böl; (yeni ağ, yeni s)
        s=np.where(abs(s)<1e-6,1e-6,s); F=o.F; a=s[F]>0; n=a.sum(1); t=(n==0)|(n==3); X=F[~t]; q=a[~t]; k=np.where((n[~t]==1)[:,None],q,~q).argmax(1); r=np.arange(len(X)); i0,i1,i2=X[r,k],X[r,(k+1)%3],X[r,(k+2)%3]
        E=np.sort(np.concatenate([np.stack([i0,i1],1),np.stack([i0,i2],1)]),1)
        if not len(E): return o,s
        u,inv=np.unique(E,axis=0,return_inverse=True); inv=inv.ravel()+len(o.P); w=(s[u[:,0]]/(s[u[:,0]]-s[u[:,1]]))[:,None]; f=lambda A:np.concatenate([A,A[u[:,0]]*(1-w.reshape((-1,)+(1,)*(A.ndim-1)))+A[u[:,1]]*w.reshape((-1,)+(1,)*(A.ndim-1))]); e1,e2=inv[:len(X)],inv[len(X):]
        G=np.concatenate([F[t],np.stack([i0,e1,e2],1),np.stack([e1,i1,i2],1),np.stack([e1,i2,e2],1)]); m=np.concatenate([o.m[t],o.m[~t],o.m[~t],o.m[~t]]); y=Ag(f(o.P),G,f(o.W),m,f(o.a),None if o.N is None else f(o.N)); s2=np.concatenate([s,np.zeros(len(u))]); return y,s2
    def at(o,s,kalan=-1): # s>0 kısmını at (kalan=1: s<0 kısmını at)
        y,s2=o.kes(s*-kalan); c=s2[y.F].sum(1); return y.sec(c<0)
    def boya(o,s,m): y,s2=o.kes(s); c=s2[y.F].sum(1)>0; y.m=np.where(c,m,y.m); return y
    def kenar(o): # açık kenar halkaları (yönlü)
        e=np.concatenate([o.F[:,[0,1]],o.F[:,[1,2]],o.F[:,[2,0]]]); k=np.sort(e,1); u,inv,c=np.unique(k,axis=0,return_inverse=True,return_counts=True); return e[c[inv.ravel()]==1]
    def kalin(o,d=.004,iç=.012,sec=None,m=None): # açık kenarı içe kıvır
        P,F=kaynasik(o.P,o.F); q=Ag(P[0],F,o.W[P[1]],o.m,o.a[P[1]]); N=q.nor(); e=q.kenar(); 
        if sec is not None: e=e[sec(q.P[e].mean(1))]
        if not len(e): return o
        # kenarda yüzeyin içine doğru yön
        T=np.zeros_like(q.P); C=q.P[q.F].mean(1); D=np.zeros_like(q.P); k=np.zeros(len(q.P)); 
        for j in range(3): np.add.at(D,q.F[:,j],C); np.add.at(k,q.F[:,j],1)
        D=D/np.maximum(k,1)[:,None]-q.P; D-=N*(D*N).sum(1,keepdims=True); D/=np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1e-9); u,inv=np.unique(e,return_inverse=True); inv=inv.reshape(-1,2); A=q.P[u]; n1=N[u]; dn=D[u]; R1=A-n1*d*.5-dn*d*.35; R2=A-n1*d; R3=A-n1*d*1.1+dn*iç; nk=len(u); V=np.concatenate([A,R1,R2,R3]); NN=np.concatenate([nzl(n1*.6-dn),nzl(-dn),nzl(-n1-dn*.6),-n1]); G=[]
        for r in range(3): a,b=inv[:,0]+r*nk,inv[:,1]+r*nk; G+= [np.stack([b,a,a+nk],1),np.stack([b,a+nk,b+nk],1)]
        fm=np.concatenate([q.m]) ; km=np.zeros(len(q.P),int); 
        for j in range(3): km[q.F[:,j]]=q.m
        mm=np.tile(km[u][inv[:,0]],6) if m is None else m; ao=np.concatenate([q.a[u],q.a[u]*.85,q.a[u]*.6,q.a[u]*.3]); return o+Ag(V,np.concatenate(G),np.tile(q.W[u],(4,1)),mm,ao,NN)
    def kay(o,d): o=o.kopya(); o.P=o.P+o.nor()*(d if np.isscalar(d) else np.asarray(d)[:,None]); return o
    def yum(o,tur=4,l=.5,tut=None): o=o.kopya(); o.P=yumusat(o.P,o.F,tur,l,tut); o.N=None; return o
nzl=lambda v:v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-9)
def kaynasik(P,F,t=1e-5): # aynı yerdeki köşeleri birleştir -> ((P, ilk), F)
    k=np.round(P/t).astype(np.int64); u,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); return (P[i],i),inv.ravel()[F]
def izgara(nu,nv,kapali=False): # (nu x nv) köşe -> dörtgen (u sağa, v aşağı), dış yüz
    a=np.arange(nu*nv).reshape(nv,nu); r=np.roll(a,-1,1); b=a[:-1],r[:-1],r[1:],a[1:]
    q=np.stack(b,-1); q=q if kapali else q[:,:-1]; return q.reshape(-1,4)
def supur(yol,profil,W,kapali=False,yukari=None,m=0,kapak=True,olc=None): # yol (n,3), profil [(yan,dış)] kapalı çevrim; yukari: her noktada 'dış' yönü
    yol=np.asarray(yol,float); n=len(yol); T=np.roll(yol,-1,0)-np.roll(yol,1,0) if kapali else np.gradient(yol,axis=0); T=nzl(T); D=np.broadcast_to(np.asarray(yukari,float),(n,3)); D=nzl(D-T*(D*T).sum(1,keepdims=True)); Y=np.cross(D,T); pr=np.asarray(profil,float); k=len(pr); s=np.ones(n) if olc is None else np.asarray(olc); P=yol[:,None]+(Y[:,None]*pr[None,:,:1]+D[:,None]*pr[None,:,1:])*s[:,None,None]; P=P.reshape(-1,3); F=[]
    for i in range(n if kapali else n-1):
        j=(i+1)%n
        for a in range(k): b=(a+1)%k; F.append([i*k+a,i*k+b,j*k+b,j*k+a])
    F=np.array(F); T3=dik(F)
    if kapak and not kapali: T3=np.concatenate([T3,[[0,a+1,a] for a in range(1,k-1)],[[(n-1)*k,(n-1)*k+a,(n-1)*k+a+1] for a in range(1,k-1)]])
    W=np.asarray(W); W=np.repeat(W,k,0) if W.ndim==2 and len(W)==n else np.tile(W,(n*k,1)); g=Ag(P,T3,W,m); 
    if hacim(g)<0: g.F=g.F[:,::-1]
    return kir(g)
def hacim(g): a,b,c=(g.P[g.F[:,k]] for k in range(3)); return (np.cross(a,b)*c).sum()/6
def kir(g,aci=38): # sert kenarlarda köşeleri ayır (düz gölge kırığı)
    (P,ilk),F=kaynasik(g.P,g.F); W=g.W[ilk]; a0=g.a[ilk]; n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); al=np.linalg.norm(n,axis=1); fn=n/np.maximum(al,1e-12)[:,None]; c=math.cos(math.radians(aci)); of=np.argsort(F.ravel(),kind='stable'); vs=F.ravel()[of]; fs=of//3; ks=of%3; bas=np.searchsorted(vs,np.arange(len(P)+1)); NP=[];NN=[];G=np.zeros_like(F);src=[]
    for v in range(len(P)):
        L=fs[bas[v]:bas[v+1]]; K=ks[bas[v]:bas[v+1]]; gr=[]
        for f,k in zip(L,K):
            for q in gr:
                if fn[f]@q[0]>c*np.linalg.norm(q[0]) : q[0]+=fn[f]*max(al[f],1e-12)/max(al[L].max(),1e-12); q[1].append((f,k)); break
            else: gr.append([fn[f]*max(al[f],1e-12)/max(al[L].max(),1e-12)+0,[(f,k)]])
        for q in gr:
            i=len(NP); NP.append(v); NN.append(q[0])
            for f,k in q[1]: G[f,k]=i
    NP=np.array(NP,int); return Ag(P[NP],G,W[NP],g.m,a0[NP],nzl(np.array(NN).reshape(-1,3)))
def kutu(o,x,y,z,W,m=0,pah=.0015): # pahlı küçük kutu: o merkez, x,y,z yarım eksen vektörleri
    x,y,z=map(lambda v:np.asarray(v,float),(x,y,z)); q=[]; 
    lx,ly,lz=(max(np.linalg.norm(v),1e-6) for v in(x,y,z)); p=lambda l:1-min(pah/l,.45)
    pr=[(-p(lx),-1),(p(lx),-1),(1,-p(ly)),(1,p(ly)),(p(lx),1),(-p(lx),1),(-1,p(ly)),(-1,-p(ly))]; V=[]
    for t,s in((-1,1),(p(lz),1),(1,None)):
        for a,b in pr: 
            if s is None: a*=1-min(pah/lx,.4); b*=1-min(pah/ly,.4)
            V.append(np.asarray(o)+x*a+y*b+z*t)
    F=[]
    for r in range(2):
        for a in range(8): b=(a+1)%8; F+=[[r*8+a,r*8+b,r*8+8+b],[r*8+a,r*8+8+b,r*8+8+a]]
    F+=[[16,16+a,17+a] for a in range(1,7)]; g=Ag(V,F,np.tile(W,(len(V),1)),m); 
    if np.linalg.det(np.stack([x,y,z]))<0: g.F=g.F[:,::-1]
    return kir(g,30)
def plaka(o,x,y,z,W,m=0,bom=.25,uc=.0): # bombeli levha (dikdörtgen, alt ucu yuvarlak): x,y yarım, z dış (kalınlık)
    x,y,z=map(lambda v:np.asarray(v,float),(x,y,z)); u=np.array([-1,-.82,0,.82,1]); V=[]; R=[(1,0),(.92,.85),(.0,1),(-.80,.95),(-1,0)]
    for b,h in R:
        for a in u: k=0 if abs(a)>.9 else 1; yy=b-(uc*(abs(a)**2.2) if b<0 else 0)*-1*(1 if b<0 else 0); V.append(np.asarray(o)+x*a+y*yy+z*(h*(.35 if k==0 else 1)*(1+bom*(1-a*a))))
    F=izgara(5,5); g=Ag(V,F,np.tile(W,(25,1)),m); 
    if (np.cross(g.P[g.F[:,1]]-g.P[g.F[:,0]],g.P[g.F[:,2]]-g.P[g.F[:,0]])@z).sum()<0: g.F=g.F[:,::-1]
    return Ag(g.P,g.F,g.W,g.m,None,normaller(g.P,g.F))
def perc(o,n,r,W,m=0,h=.6): # perçin başı
    n=nz(np.asarray(n,float)); a=nz(np.cross(n,[.31,.87,.38])); b=np.cross(n,a); V=[np.asarray(o)+n*r*h]; 
    for k in range(6): t=k*math.pi/3; V.append(np.asarray(o)+(a*math.cos(t)+b*math.sin(t))*r)
    F=[[0,1+k,1+(k+1)%6] for k in range(6)]; N=np.array([n]+[nz(V[1+k]-np.asarray(o)+n*r*.6) for k in range(6)]); return Ag(V,F,np.tile(W,(7,1)),m,None,N)
def tuy(P,N,W,boy=.03,en=.007,yon=(0,-.6,0),m=0,sac=.35,seed=1,renk=None): # kürk tutamları: her noktada ince üçgen perçem
    r=np.random.default_rng(seed); n=len(P); N=nzl(N); D=nzl(N*.75+np.asarray(yon)+r.normal(0,sac,(n,3))); X=nzl(np.cross(D,N)+1e-6); L=boy*r.uniform(.65,1.3,n)[:,None]; e=en*r.uniform(.7,1.3,n)[:,None]; B=nzl(D+np.asarray(yon)*.8); a,b=P-X*e,P+X*e; c,d=P+D*L*.55-X*e*.75,P+D*L*.55+X*e*.75; u=P+D*L*.55+B*L*.45; V=np.stack([a,b,c,d,u],1).reshape(-1,3); i=np.arange(n)[:,None]*5; F=np.concatenate([i+[0,1,3],i+[0,3,2],i+[2,3,4]]); NN=nzl(N*1.0+D*.35); NN=np.repeat(NN,5,0); ao=np.tile([.45,.45,.85,.85,1.],n)*np.repeat(r.uniform(.8,1.0,n),5); q=Ag(V,F,np.repeat(W,5,0),m,ao,NN); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); t=(fn*NN[F[:,0]]).sum(1)<0; q.F[t]=q.F[t][:,::-1]; return q
def aopis(g,engel=(),n=40,L=.30,guc=1.0): # ortam gölgesi (BVH)
    from dik import ao; N=g.nor(); (P,ilk),F=kaynasik(g.P,g.F,2e-4); inv=cKDTree(P).query(g.P)[1]; a=ao(g.P,N,g.F,[(e.P,e.F) for e in engel],n=n,L=L); g.a=g.a*(1-guc+guc*a); return g
def incelt(g,hedef,w=.35,hata=.03): # köşe yerlerini koruyarak üçgen azalt (malzeme sınırları kopuk köşeden korunur)
    import subprocess; N=g.nor(); k=np.zeros(len(g.P)); 
    for j in range(3): k[g.F[:,j]]=g.m
    at=np.concatenate([N*w,(k*7.31)[:,None]],1).astype('<f4'); open('/tmp/in_p.bin','wb').write(g.P.astype('<f4').tobytes()); open('/tmp/in_a.bin','wb').write(at.tobytes()); open('/tmp/in_i.bin','wb').write(g.F.astype('<u4').tobytes()); r=subprocess.run(['node','/home/claude/oyun/insan/incelt.mjs','/tmp/in_p.bin','/tmp/in_a.bin','/tmp/in_i.bin','/tmp/in_o.bin',str(int(hedef)*3),str(hata)],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-500:]); return g.F
    return np.fromfile('/tmp/in_o.bin','<u4').reshape(-1,3).astype(int)
