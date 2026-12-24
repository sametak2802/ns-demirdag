# geo.py: ağ parçalarını sıkıştırıp yazar; ağırlık (en çok 4 kemik), ön kol burulması, düz normal
import sys,json,zlib,base64; sys.path.insert(0,'/home/claude/oyun/insan'); from iskelet import *
sirali=[b for b in B if not b[:5] in('thumb','index','middl','ring_','pinky')]+[b for b in B if b[:5] in('thumb','index','middl','ring_','pinky')]; NB=len(sirali)
def normaller(P,F):
    F=np.asarray(F); n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P); [np.add.at(N,F[:,k],n) for k in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def agir(M,P,isk): # M: (n, NK) tam sütunlar (iskelet + burulma + ek kemikler) -> (idx,w) 4'lü
    M=M.copy()
    for t,s in enumerate('lr'):
        a=isk['J'][f'lowerarm_{s}'];b=isk['J'][f'hand_{s}']; d=b-a; u=((P-a)@d)/(d@d); sh=np.clip((u-.12)/.80,0,1); sh=sh*sh*(3-2*sh); i=sirali.index(f'lowerarm_{s}'); M[:,NB+t]+=M[:,i]*sh; M[:,i]*=1-sh
    o=np.argsort(-M,1,kind='stable')[:,:4]; w=np.take_along_axis(M,o,1); s=w.sum(1,keepdims=True); w=np.where(s>0,w/np.maximum(s,1e-9),[1,0,0,0]); q=np.round(w*255).astype(int); q[:,0]+=255-q.sum(1); o=np.where(q>0,o,0); return o.astype(np.uint8),np.clip(q,0,255).astype(np.uint8)
ISK=[None]
def parca(P,F,UV=None,N=None,W=None,isk=None,renk=None,ek=None):
    """P (n,3) m; F: üçgenler [(v,vt)*3]; UV (m,2). Aynı (v,vt) tek köşe olur."""
    F=np.asarray(F).reshape(-1,3,2); N=normaller(P,F[:,:,0]) if N is None else N; c=F.reshape(-1,2); u,inv=np.unique(c,axis=0,return_inverse=True); inv=inv.reshape(-1,3); d=dict(P=P[u[:,0]],N=N[u[:,0]],I=inv)
    if UV is not None and len(UV): d['U']=UV[u[:,1]]
    if W is not None: d['si'],d['sw']=agir(W[u[:,0]],d['P'],isk or ISK[0])
    if renk is not None: d['C']=renk[u[:,0]]
    if ek is not None: d['E']=ek[u[:,0]]
    return d
def yaz(yol,isk,L,ust={}):
    ham=[];H=[];o=0
    def ek(a): nonlocal o; b=a.tobytes(); b+=b'\0'*(-len(b)%4); ham.append(b); r=o; o+=len(b); return r
    for ad,d in L:
        mn,mx=d['P'].min(0),d['P'].max(0); s=np.maximum(mx-mn,1e-6); h=dict(ad=ad,n=len(d['P']),i=int(d['I'].size),mn=mn.round(6).tolist(),s=s.round(6).tolist()); q=np.round((d['P']-mn)/s*65535).astype('<u2'); h['P']=ek(q); h['N']=ek(np.round(d['N']*127).astype(np.int8)); 
        if 'U' in d: um=d['U'].min(0);us=np.maximum(d['U'].max(0)-um,1e-6); h['um']=um.round(6).tolist();h['us']=us.round(6).tolist();h['U']=ek(np.round((d['U']-um)/us*65535).astype('<u2'))
        for k in('si','sw','C','E'):
            if k in d: h[k]=ek(np.asarray(d[k],np.uint8)); h[k+'n']=int(d[k].shape[1])
        I=d['I'].reshape(-1); h['I']=ek(I.astype('<u2' if len(d['P'])<65536 else '<u4')); h['I4']=int(len(d['P'])>=65536); h['L']=[[ek(l.reshape(-1).astype('<u2' if len(d['P'])<65536 else '<u4')),int(l.size)] for l in d.get('LI',[])]; H.append(h)
    z=base64.b64encode(zlib.compress(b''.join(ham),9)).decode(); j=dict(H=H,z=z,**ust)
    if isk: j['tur']=dict(oran=round(float(isk['oran']),5),J={k:isk['J'][k].round(5).tolist() for k in sirali},T={k:isk['T'][k].round(5).tolist() for k in sirali},R={k:isk['R'][k].round(6).tolist() for k in sirali})
    if isk and 'JE' in j: j['tur']['JE']=j.pop('JE')
    json.dump(j,open(yol,'w'),separators=(',',':')); print(yol.split('/')[-1],[(h['ad'],h['n'],h['i']//3) for h in H],len(z)//1024,'KB')
