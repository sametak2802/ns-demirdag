# mh.py: MakeHuman gövdesi (CC0) -> numpy: şekil hedefleri, eklem yerleri, ağırlıklar, giysi oturtma
import numpy as np, json, os, glob, re
EX='/home/claude/ext2/'; MD=EX+'mh/makehuman/data/'; TG=MD+'targets/'; AC=EX+'mhp/ac/'; RG=EX+'mpfb/src/mpfb/data/rigs/standard/'
def obj_oku(p):
    V=[];T=[];F=[];g='';G=[]
    for s in open(p,errors='ignore'):
        if s.startswith('v '): V.append([float(x) for x in s.split()[1:4]])
        elif s.startswith('vt '): T.append([float(x) for x in s.split()[1:3]])
        elif s.startswith('g '): g=s.split()[1]
        elif s.startswith('f '):
            q=[]; 
            for w in s.split()[1:]:
                a=w.split('/'); q.append((int(a[0])-1,int(a[1])-1 if len(a)>1 and a[1] else -1))
            F.append(q); G.append(g)
    return np.array(V),np.array(T) if T else np.zeros((0,2)),F,G
_b=None
def taban():
    global _b
    if _b is None:
        V,T,F,G=obj_oku(MD+'3dobjs/base.obj'); jo={}
        for f,g in zip(F,G):
            if g.startswith('joint-'): jo.setdefault(g,set()).update(a for a,_ in f)
        _b=dict(V=V,T=T,F=F,G=G,jo={k:sorted(v) for k,v in jo.items()})
    return _b
_t={}
def hedef(ad):
    if ad not in _t:
        I=[];D=[]
        for s in open(TG+ad+'.target'):
            if s[0]=='#' or not s.strip(): continue
            a=s.split(); I.append(int(a[0])); D.append([float(x) for x in a[1:4]])
        _t[ad]=(np.array(I,int),np.array(D).reshape(-1,3))
    return _t[ad]
def govde(irk=dict(caucasian=.55,asian=.45),cins='male',yas='young',kas=.75,kilo=.5,boy=.5,oran=.6,ek={},yas2=None):
    """kas,kilo,boy,oran: 0..1 (.5 ortalama). yas: young/old ya da yas2=(old,.4) karışımı. ek: {'nose/nose-hump-incr':.4}"""
    b=taban(); V=b['V'].copy()
    def ek_(ad,w):
        if abs(w)<1e-4: return
        if not os.path.exists(TG+ad+'.target'): print('hedef yok',ad); return
        i,d=hedef(ad); V[i]+=d*w
    Y=[(yas,1.0)] if not yas2 else [(yas,1-yas2[1]),(yas2[0],yas2[1])]
    ara=lambda x,ad:[('min'+ad,max(0,1-2*x)),('average'+ad,1-abs(2*x-1)),('max'+ad,max(0,2*x-1))]
    for y,wy in Y:
        for r,w in irk.items(): ek_(f'macrodetails/{r}-{cins}-{y}',w*wy)
        for m,wm in ara(kas,'muscle'):
            for k,wk in ara(kilo,'weight'):
                ek_(f'macrodetails/universal-{cins}-{y}-{m}-{k}',wm*wk*wy)
                if boy!=.5: ek_(f'macrodetails/height/{cins}-{y}-{m}-{k}-'+('maxheight' if boy>.5 else 'minheight'),abs(2*boy-1)*wm*wk*wy)
                if oran!=.5: ek_(f'macrodetails/proportions/{cins}-{y}-{m}-{k}-'+('idealproportions' if oran>.5 else 'uncommonproportions'),abs(2*oran-1)*wm*wk*wy)
    for ad,w in ek.items():
        for a in ([ad.replace('{}',s) for s in 'lr'] if '{}' in ad else [ad]): ek_(a,w)
    return V
def eklem(V): # kemik başı/sonu
    b=taban(); R=json.load(open(RG+'rig.game_engine.json')); R=R.get('bones',R); J={}
    def yer(q):
        if q['strategy']=='CUBE': return V[b['jo'][q['cube_name']]].mean(0)
        if q['strategy']=='VERTEX': return V[q['vertex_index']]
        if q['strategy']=='MEAN': return V[q['vertex_indices']].mean(0)
        raise Exception(q)
    for k,r in R.items(): J[k]=(yer(r['head']),yer(r['tail']),r['parent'])
    return J
_w=None
def agirlik():
    global _w
    if _w is None:
        W=json.load(open(RG+'weights.game_engine.json'))['weights']; ad=[k for k in W if k!='Root']; M=np.zeros((len(taban()['V']),len(ad)))
        for j,k in enumerate(ad):
            for i,w in W[k]: M[i,j]=w
        s=M.sum(1,keepdims=True); M=np.divide(M,s,out=np.zeros_like(M),where=s>0); _w=(ad,M)
    return _w
def giysi(p,V):
    """.mhclo dosyasını V gövdesine oturtur -> dict(V,T,F,W,sil,mat)"""
    d=os.path.dirname(p); sc={}; I=[];B=[];O=[]; oku=0; sil=[]; ob=mat=None; zd=0
    for s in open(p,errors='ignore'):
        a=s.split('#')[0].split()
        if not a: continue
        if a[0] in('x_scale','y_scale','z_scale'): sc[a[0][0]]=(int(a[1]),int(a[2]),float(a[3])); continue
        if a[0]=='obj_file': ob=a[1]; continue
        if a[0]=='material': mat=a[1]; continue
        if a[0]=='z_depth': zd=int(a[1]); continue
        if a[0]=='verts': oku=1; continue
        if a[0]=='delete_verts': oku=2; a=a[1:]
        if oku==2:
            q=' '.join(a).replace('-',' - ').split(); i=0
            while i<len(q):
                if not q[i].isdigit(): oku=0; break
                if i+2<len(q) and q[i+1]=='-': sil+=list(range(int(q[i]),int(q[i+2])+1)); i+=3
                else: sil.append(int(q[i])); i+=1
            continue
        if oku==1:
            try:
                if len(a)==1: I.append([int(a[0])]*3); B.append([1,0,0]); O.append([0,0,0])
                elif len(a)>=6: I.append([int(x) for x in a[:3]]); B.append([float(x) for x in a[3:6]]); O.append([float(x) for x in a[6:9]] if len(a)>=9 else [0,0,0])
                else: oku=0
            except ValueError: oku=0
    I=np.array(I);B=np.array(B);O=np.array(O); S=np.ones(3)
    for k,ax in (('x',0),('y',1),('z',2)):
        if k in sc: a,b_,dn=sc[k]; S[ax]=abs(V[a][ax]-V[b_][ax])/dn
    P=(V[I]*B[:,:,None]).sum(1)+O*S
    vo,T,F,_=obj_oku(d+'/'+ob); ad,W=agirlik(); w=(W[I]*B[:,:,None]).sum(1); w=np.clip(w,0,None); s=w.sum(1,keepdims=True); w=np.divide(w,s,out=w,where=s>0)
    m={}
    if mat and os.path.exists(d+'/'+mat):
        for s in open(d+'/'+mat,errors='ignore'):
            a=s.split()
            if len(a)>1 and a[0].endswith('Texture'): m[a[0]]=os.path.normpath(d+'/'+a[1])
            elif a and a[0] in('diffuseColor','transparent','backfaceCull'): m[a[0]]=a[1:]
    return dict(V=P,T=T,F=F,W=w,sil=sorted(set(sil)),mat=m,zd=zd,ad=os.path.basename(p))
def ucgen(F): # çokgen -> üçgen (köşe,uv)
    o=[]
    for f in F:
        for k in range(1,len(f)-1): o.append((f[0],f[k],f[k+1]))
    return o
