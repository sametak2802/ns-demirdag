# dik.py: benzetilmiş kumaşı gövdeye bağlar (ağırlık aktarımı + yumuşatma), azaltır, AO pişirir
import sys; sys.path.insert(0,'/home/claude/oyun/insan'); from geo import *; from scipy.spatial import cKDTree; import scipy.sparse as sp
def komsu(n,F): i=np.concatenate([F[:,0],F[:,1],F[:,2]]);j=np.concatenate([F[:,1],F[:,2],F[:,0]]); M=sp.coo_matrix((np.ones(len(i)),(i,j)),shape=(n,n)); M=((M+M.T)>0).astype(float).tocsr(); d=np.asarray(M.sum(1)).ravel(); return sp.diags(1/np.maximum(d,1))@M
def agirlik_al(P,F,V,isk,tur=30,etek=None,haric=()): # en yakın gövde köşelerinden ağırlık, sonra ağ üstünde yumuşat
    b=mh.taban(); m=(V-[0,isk['yer'],0])*.1; ad,W=mh.agirlik(); G=[g for g in('body','helper-skirt')]; bi=np.array(sorted({i for f,g in zip(b['F'],b['G']) if g=='body' for i,_ in f})); t=cKDTree(m[bi]); d,i=t.query(P,k=4); w=1/np.maximum(d,1e-4)**2; w/=w.sum(1,keepdims=True); R=(W[bi][i]*w[:,:,None]).sum(1)
    for k in haric: R[:,ad.index(k)]=0
    if etek is not None: # etek: kalça ile iki bacak arasında yumuşak geçiş
        j=isk['J']; hy=j['thigh_l'][1]; y=P[:,1]; k=np.clip((hy+.06-y)/(hy+.06-etek),0,1); th=.12+.62*k**.8; x=P[:,0]; sl=1/(1+np.exp(-x/.040)); E=np.zeros_like(R); E[:,ad.index('pelvis')]=1-th; E[:,ad.index('thigh_l')]=th*sl; E[:,ad.index('thigh_r')]=th*(1-sl); kol=R[:,[ad.index(q) for q in ad if q.startswith(('upperarm','lowerarm','hand','clav','spine_02','spine_03','thumb','index','middle','ring','pinky'))]].sum(1); g=np.clip((hy+.10-y)/.10,0,1)*(kol<.5); R=R*(1-g[:,None])+E*g[:,None]
    A=komsu(len(P),F)
    for _ in range(tur): R=.5*R+.5*(A@R)
    s=R.sum(1,keepdims=True); return ad,R/np.maximum(s,1e-9)
def ao(P,N,F,engel=(),n=48,L=.35,seed=3): # köşe başına göğe açıklık (trimesh/embree yoksa bpy BVH)
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    VV=[tuple(p) for p in P]; FF=[tuple(int(x) for x in f) for f in F]; o=len(VV)
    for p,f in engel: VV+=[tuple(q) for q in p]; FF+=[tuple(int(x)+o for x in t) for t in f]; o=len(VV)
    T=BVHTree.FromPolygons(VV,FF); r=np.random.default_rng(seed); g=(1+5**.5)/2; i=np.arange(n)+.5; ph=np.arccos(1-i/n); th=2*np.pi*i/g; D=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1); out=np.zeros(len(P))
    for k in range(len(P)):
        nn=N[k]; t=nz(np.cross(nn,[.3,1,.2])); bb=np.cross(nn,t); Q=D[:,0:1]*t+D[:,1:2]*bb+D[:,2:3]*nn; s=Vector(P[k]+nn*.0025); c=0;top=0
        for q,z in zip(Q,D[:,2]):
            h=T.ray_cast(s,Vector(q),L); w=z*(1.25 if q[1]>0 else .75); top+=w; c+=w*(1 if h[0] is None else min(1,(h[3]/L)**.7))
        out[k]=c/top
    return out
def azalt(P,F,hedef,sabit=None): # meshopt sadeleştirme (node), kenarları korur
    import subprocess,os; F=np.asarray(F); open('/tmp/az_p.bin','wb').write(P.astype('<f4').tobytes()); open('/tmp/az_i.bin','wb').write(F.astype('<u4').tobytes()); r=subprocess.run(['node','/home/claude/oyun/insan/azalt.mjs','/tmp/az_p.bin','/tmp/az_i.bin','/tmp/az_o.bin',str(int(hedef*3))],capture_output=True,text=True); 
    if r.returncode: print(r.stderr[-400:])
    I=np.fromfile('/tmp/az_o.bin','<u4').reshape(-1,3); u,inv=np.unique(I,return_inverse=True); return u,inv.reshape(-1,3)
