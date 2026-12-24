# yuz.py: baş + eller + göz + saç/sakal/kaş/kirpik; deri atlası (jpg) ve kıl atlası (webp); çene, kapak, göz ve saç zinciri kemikleri
import sys; sys.path.insert(0,'/home/claude/oyun/insan'); from kiyafet import *; import cv2
CK='/home/claude/oyun/dag/assets/'; D2=mh.AC
_wd=None
def yuzW(ad,W): # KEM ağırlığı: çene + üst kapak
    global _wd
    if _wd is None:
        w=json.load(open(mh.RG+'weights.default.json'))['weights']; n=len(mh.taban()['V']); f=lambda L:sum((lambda a:(np.add.at(a,[i for i,_ in w[k]],[q for _,q in w[k]]),a)[1])(np.zeros(n)) if False else _top(n,w[k]) for k in L); _wd=(np.clip(f(['jaw','oris05'])+.55*f(['oris07.L','oris07.R'])+sum(_top(n,w[k]) for k in w if k.startswith('tongue')),0,1),np.clip(f(['orbicularis03.L','orbicularis03.R']),0,1))
    M=genis(W,ad); c,k=_wd; h=M[:,KI['head']]; M=M*(1-(c+k)*(h>.3))[:,None]; M[:,KI['cene']]+=c*(h>.3); M[:,KI['kapak']]+=k*(h>.3); return M
def _top(n,L): a=np.zeros(n); [a.__setitem__(i,a[i]+q) for i,q in L]; return a
# atlas düzeni: (kaynak uv kutusu) -> (hedef kutu, 0..1, sol üst köşe). Kaynak v aşağı.
ATL=dict(bas=((.636,.176,.997,.858),(0,0,.633,1)),boyun=((.195,.020,.580,.245),(.640,0,.998,.176)),agiz=((.752,.858,.928,.990),(.640,.182,.880,.330)),kulak=((.008,.362,.156,.456),(.640,.336,.900,.472)),el=((.355,.798,.562,.992),(.640,.480,.998,.756)),bilek=((.004,.140,.030,.205),(.905,.182,.998,.330)),goz=(None,(.640,.762,.998,1)))
def atlas(yol,goz,G,H,ten=(1,1,1),isle=None,gozr=None):
    s=cv2.imread(yol); h,w=s.shape[:2]; A=np.zeros((H,G,3),np.uint8)+np.array([120,140,175],np.uint8)
    if isle is not None: s=isle(s)
    s=np.clip(s.astype(np.float32)*np.array(ten[::-1],np.float32),0,255).astype(np.uint8)
    for k,(q,d) in ATL.items():
        x0,y0,x1,y1=[int(round(v*m)) for v,m in zip(d,(G,H,G,H))]
        if k=='goz': e=cv2.imread(goz,-1); e=e[:,:,:3]; e=cv2.resize(e,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); A[y0:y1,x0:x1]=e if gozr is None else np.clip(e*np.array(gozr[::-1]),0,255).astype(np.uint8); continue
        c=s[int(q[1]*h):int(q[3]*h),int(q[0]*w):int(q[2]*w)]; A[y0:y1,x0:x1]=cv2.resize(c,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    return A
def tasi(uv): # mh uv (v yukarı) -> atlas uv (v aşağı -> three için 1-v)
    x,y=uv[:,0],1-uv[:,1]; o=np.full_like(uv,np.nan)
    for k in('bas','boyun','agiz','kulak','el','bilek'):
        q,d=ATL[k]; m=(x>=q[0]-.004)&(x<=q[2]+.004)&(y>=q[1]-.004)&(y<=q[3]+.004)&np.isnan(o[:,0]); o[m,0]=d[0]+(np.clip(x[m],q[0],q[2])-q[0])/(q[2]-q[0])*(d[2]-d[0]); o[m,1]=1-(d[1]+(np.clip(y[m],q[1],q[3])-q[1])/(q[3]-q[1])*(d[3]-d[1]))
    return o
def yuz(ad,V,ten,goz='brown',sac=None,sakal=None,biyik=None,kas='eyebrow006',kirpik='eyelashes01',G=1152,H=1400,tint=(1,1,1),isle=None,kilH=1.0,q=88,sacR=(.16,.11,.08),kasR=None,sakR=None,lod=(9000,3200,1100),kod=(4600,1500,500),kod2=(3000,900,260),gozr=None,kilG=768,sacW=None,onizle=None):
    isk=bagla(V); ISK[0]=isk; b=mh.taban(); T=b['T'].copy(); m=(V-[0,isk['yer'],0])*.1; J=isk['J']; adw,W=mh.agirlik(); M=yuzW(adw,W); by=J['neck_01'][1]/1.555
    bf=[f for f,g in zip(b['F'],b['G']) if g=='body']; c=np.array([m[[i for i,_ in f]].mean(0) for f in bf]); el=np.zeros(len(bf),bool); sag=np.zeros(len(bf),bool)
    for s in 'lr': a,h=J['lowerarm_'+s],J['hand_'+s]; u=((c-a)@(h-a))/((h-a)@(h-a)); e=(u>.84)&(np.sign(c[:,0])==np.sign(a[0]))&(abs(c[:,0])>.3); el|=e; sag|=e&(s=='r')
    ba=(c[:,1]>1.40*by)&(abs(c[:,0])<.10)&((c[:,2]>-.02)|(c[:,1]>1.52*by)); F=[]; 
    U=T.copy(); # sağ el, sol elin dokusunu kullanır (aynalı yerleşim)
    uv=[]; vi=[]
    for f,k,sg in zip(bf,ba|el,sag):
        if not k: continue
        for t in range(1,len(f)-1): vi.append([f[0][0],f[t][0],f[t+1][0]]); q3=np.array([T[f[0][1]],T[f[t][1]],T[f[t+1][1]]]); q3=np.where(sg,1,0)*0+q3; uv.append(q3)
    uv=np.array(uv); vi=np.array(vi); x=uv.reshape(-1,2).copy(); r=np.repeat((m[vi].mean(1)[:,0]<0)&(abs(m[vi].mean(1)[:,0])>.3),3); # sağ el uv'si: x -> aynala
    xe=x[r]; mir=.3885*2*1.0
    # sol/sağ el bölgeleri: sol .355-.562, sağ .568-.765  (simetri ekseni ~ .5735)
    k=xe[:,1]<.25; xe[k,0]=1.1470-xe[k,0]; k2=~k; xe[k2,0]=.7776-xe[k2,0]; x[r]=xe
    k=(x[:,1]<.25)&(x[:,0]>.5735)&(x[:,0]<.77); x[k,0]=1.1470-x[k,0]; k=(x[:,1]>.7)&(x[:,0]>.74)&(x[:,0]<.78)&np.repeat(abs(m[vi].mean(1)[:,0])>.3,3); x[k,0]=.7776-x[k,0]
    o=tasi(x); bad=np.isnan(o[:,0]).reshape(-1,3).any(1); 
    if bad.any(): print('uv dışı',bad.sum()); vi=vi[~bad]; o=o.reshape(-1,3,2)[~bad].reshape(-1,2)
    # köşe birleştir (konum+uv)
    key=np.round(np.concatenate([vi.reshape(-1,1),o*8192],1)).astype(np.int64); u,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); P=m[u[:,0]]; Uv=o[ix]; F=inv.ravel().reshape(-1,3); N0=normaller(m,np.array([[f[0][0],f[k][0],f[k+1][0]] for f in bf for k in range(1,len(f)-1)])); g=Ag(P,F,M[u[:,0]],0,None,N0[u[:,0]]); g.U=Uv
    e=mh.giysi(glob.glob(D2+'makehuman_system_assets_cc0/eyes/low-poly/*.mhclo')[0],V); Pe=(e['V']-[0,isk['yer'],0])*.1; f=mh.ucgen(e['F']); key=np.array([(a,t) for z in f for a,t in z]); u,inv=np.unique(key,axis=0,return_inverse=True); d=ATL['goz'][1]; eu=e['T'][u[:,1]]; eu=np.stack([d[0]+eu[:,0]*(d[2]-d[0]),1-(d[1]+(1-eu[:,1])*(d[3]-d[1]))],1); We=np.zeros((len(u),NK)); lx=Pe[u[:,0],0]>0; We[lx,KI['goz_l']]=1; We[~lx,KI['goz_r']]=1; ge=Ag(Pe[u[:,0]],inv.ravel().reshape(-1,3),We,1); ge.U=eu; ge.N=normaller(Pe,np.array([[a for a,_ in z] for z in f]))[u[:,0]]
    t=g+ge; t.U=np.concatenate([g.U,ge.U]); gn=len(g.P); t0=Ag(g.P,g.F,g.W,0,None,g.N); t0=aopis(t0,n=36,L=.10); t.a=np.concatenate([t0.a,np.full(len(ge.P),.92)])
    je={}; E=lambda k:(V[b['jo'][k]].mean(0)-[0,isk['yer'],0])*.1; je['cene']=E('joint-mouth') if 'joint-mouth' in b['jo'] else J['head']; je['cene']=np.array([0,je['cene'][1]+.015,J['head'][2]+.012]); el_=E('joint-l-eye'); er=E('joint-r-eye'); je['goz_l']=el_; je['goz_r']=er; je['kapak']=(el_+er)/2
    # saç zinciri
    hy=J['head'][1]; ens=je['kapak'][1]; J0=np.array([0,J['neck_01'][1]+.055*1,J['head'][2]-.085]); je['sac1']=J0; je['sac2']=J0+[0,-.10,-.022]; je['sac3']=J0+[0,-.21,-.030]; je['sac4']=J0+[0,-.33,-.034]
    # kıllar
    K={}; UK={}; yer=[]; im=np.zeros((kilG,kilG,4),np.uint8)
    def kil(yol,kutu_,renk,zincir=0,mt=0,olc=1.0,dok=None,alfa=1.0,gr='kil',it=0.):
        p=sorted(glob.glob(D2+yol)); 
        if not p: print('YOK',yol); return
        q=mh.giysi(p[0],V); Pq=(q['V']-[0,isk['yer'],0])*.1; f=mh.ucgen(q['F']); key=np.array([(a,t) for z in f for a,t in z]); u,inv=np.unique(key,axis=0,return_inverse=True); F=inv.ravel().reshape(-1,3); src=mh_agirlik(p[0],M); w=src[u[:,0]]; Pq2=Pq[u[:,0]]
        if zincir: # aşağı sarkan kısım zincire
            y=Pq2[:,1]; z=Pq2[:,2]; s0=S(J0[1]+.015,J0[1]-.05,y); s1=S(J0[1]-.05,J0[1]-.15,y); s2=S(J0[1]-.15,J0[1]-.26,y); w=np.zeros((len(u),NK)); w[:,KI['head']]=1-s0; w[:,KI['sac1']]=s0*(1-s1); w[:,KI['sac2']]=s0*s1*(1-s2); w[:,KI['sac3']]=s0*s1*s2
        tx=q['T'][u[:,1]].copy(); tm=dok or q['mat'].get('diffuseTexture'); r=cv2.imread(tm,-1); r=r if r.shape[2]==4 else np.dstack([r,np.full(r.shape[:2],255,np.uint8)]); tb0=np.floor(tx.min(0)+1e-4); tx=tx-tb0; mn=np.maximum(tx.min(0)-.004,0); mx=np.minimum(tx.max(0)+.004,1); hh,ww=r.shape[:2]; r=r[int((1-mx[1])*hh):max(int((1-mn[1])*hh),1),int(mn[0]*ww):int(mx[0]*ww)]; x0,y0,x1,y1=[int(v*kilG) for v in kutu_]; x0+=2;y0+=2;x1-=2;y1-=2; al=r[:,:,3:4].astype(np.float32)/255; l=cv2.cvtColor(r[:,:,:3],cv2.COLOR_BGR2GRAY).astype(np.float32); ag=(l*al[:,:,0]).sum()/max(al.sum(),1); l=np.clip(110*(l/max(ag,1))**.85,0,255); 
        lo=cv2.resize(l*al[:,:,0],(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); ao_=cv2.resize(al[:,:,0],(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); L=np.where(ao_>.01,lo/np.maximum(ao_,.01),105); im[y0:y1,x0:x1]=np.dstack([np.clip(L,0,255)]*3+[np.clip(ao_*255*alfa,0,255)]).astype(np.uint8)
        tx=(tx-mn)/(mx-mn); tx=np.stack([(x0+tx[:,0]*(x1-x0))/kilG,1-(y0+(1-tx[:,1])*(y1-y0))/kilG],1); N=normaller(Pq,np.array([[a for a,_ in z] for z in f]))[u[:,0]]; ci=np.array([0,hy+.09,J['head'][2]+.012]); N=nzl(N*.75+nzl(Pq2-ci)*.45); a=Ag(Pq2,F,w,mal(f'kil{len(MAL)}','#%02x%02x%02x'%tuple(int(255*min(1,v)) for v in renk)),None,N); a.P=a.P+N*it; K[gr]=K[gr]+a if gr in K else a; UK.setdefault(gr,[]).append(tx)
    sr=sacR; kr=kasR or tuple(v*.8 for v in sr); skr=sakR or sr
    if sac: kil(sac,(0,0,.66,1) if sakal or biyik else (0,0,.80,1),sr,1 if sacW is None else sacW,gr='sac')
    if sakal: kil(sakal,(.66,0,1,.52),skr)
    if biyik: kil(biyik,(.66,.52,1,.74),skr)
    if kas: kil('makehuman_system_assets_cc0/eyebrows/'+kas+'/*.mhclo',(.66,.75,1,.86) if (sakal or biyik) else (.80,0,1,.2),kr,it=.0012)
    if kirpik: kil('makehuman_system_assets_cc0/eyelashes/'+kirpik+'/*.mhclo',(.66,.87,1,1) if (sakal or biyik) else (.80,.2,1,.4),(.03,.025,.02))
    return dict(ad=ad,isk=isk,t=t,K=K,UK={k:np.concatenate(v) for k,v in UK.items()},im=im,je=je,atl=atlas(D2+ten,D2+f'makehuman_system_assets_cc0/eyes/materials/{goz}_eye.png',G,H,tint,isle,gozr),lod=lod,kod=kod,kod2=kod2,q=q)
def mh_agirlik(p,M): # mhclo eşlemesiyle KEM ağırlığı
    I=[];B=[];ok=0
    for s in open(p,errors='ignore'):
        a=s.split('#')[0].split()
        if not a: continue
        if a[0]=='verts': ok=1; continue
        if a[0]=='delete_verts': ok=0; continue
        if not a[0].lstrip('-').isdigit(): continue
        if ok:
            try:
                if len(a)==1: I.append([int(a[0])]*3); B.append([1,0,0])
                elif len(a)>=6: I.append([int(x) for x in a[:3]]); B.append([float(x) for x in a[3:6]])
                else: ok=0
            except ValueError: ok=0
    I=np.array(I); B=np.array(B); w=(M[I]*B[:,:,None]).sum(1); w=np.clip(w,0,None); return w/np.maximum(w.sum(1,keepdims=True),1e-9)
def dolgu(im): # saydam yerleri komşu renkle doldur (mip kenarı kararmasın)
    a=im[:,:,3]; rgb=im[:,:,:3].copy(); m=(a<12).astype(np.uint8); return np.dstack([cv2.inpaint(rgb,cv2.erode(m,np.ones((3,3))),3,cv2.INPAINT_TELEA) if False else np.where(m[:,:,None]>0,cv2.blur((rgb*(1-m[:,:,None])).astype(np.float32),(25,25))/np.maximum(cv2.blur((1-m).astype(np.float32),(25,25)),.02)[:,:,None],rgb).clip(0,255).astype(np.uint8),a])
def lodla(P,N,m,F,hd,U,w=.3): # uv dikişlerini koruyan azaltmalar (aynı köşe dizisi)
    o=[]; g=Ag(P,F,np.zeros((len(P),1)),0,None,N); k=np.zeros(len(P)); 
    import subprocess; at=np.concatenate([N*w,U*2.2],1).astype('<f4'); open('/tmp/in_p.bin','wb').write(P.astype('<f4').tobytes()); open('/tmp/in_a.bin','wb').write(at.tobytes()); open('/tmp/in_i.bin','wb').write(F.astype('<u4').tobytes())
    for h in hd:
        if h>=len(F): o.append(F); continue
        r=subprocess.run(['node','/home/claude/oyun/insan/incelt5.mjs',str(int(h)*3),'.2'],capture_output=True,text=True); 
        if r.returncode: print(r.stderr[-300:])
        o.append(np.fromfile('/tmp/in_o.bin','<u4').reshape(-1,3).astype(int))
    return o
def yaz_yuz(y,klasor=CK):
    t=y['t']; L=lodla(t.P,t.nor(),t.m,t.F,y['lod'],t.U); km=np.zeros(len(t.P),int); [km.__setitem__(t.F[:,j],t.m) for j in range(3)]; ISK[0]=y['isk']
    C=np.stack([np.clip(t.a*255,0,255),km*255],1).astype(np.uint8); d=dict(P=t.P,N=t.nor(),U=t.U,I=L[0],C=C); d['si'],d['sw']=agir(t.W,t.P,y['isk']); P=[('ten',d,L)]
    for gr,k in y['K'].items():
        UK=y['UK'][gr]; LK=lodla(k.P,k.nor(),k.m,k.F,y['kod'] if gr=='sac' else y['kod2'],UK,.15); km=np.zeros(len(k.P),int); [km.__setitem__(k.F[:,j],k.m) for j in range(3)]; c=np.array([[int(MAL[i]['renk'][q:q+2],16) for q in(1,3,5)] for i in range(len(MAL))])[km]; d=dict(P=k.P,N=k.nor(),U=UK,I=LK[0],C=c.astype(np.uint8)); d['si'],d['sw']=agir(k.W,k.P,y['isk']); P.append((gr,d,LK))
    if y['K']: cv2.imwrite(klasor+f"kil_{y['ad']}.webp",dolgu(y['im']),[cv2.IMWRITE_WEBP_QUALITY,78])
    cv2.imwrite(klasor+f"yuz_{y['ad']}.jpg",y['atl'],[1,y['q']]); yazL(klasor+f"yuz_{y['ad']}.json",P,dict(je={k:np.asarray(v).round(5).tolist() for k,v in y['je'].items()})); print(y['ad'],[os.path.getsize(klasor+f)//1024 for f in(f"yuz_{y['ad']}.jpg",f"yuz_{y['ad']}.json")]+([os.path.getsize(klasor+f"kil_{y['ad']}.webp")//1024] if y['K'] else []),'KB')
def yazL(yol,P,ust={}): # LOD dizinleriyle yaz: parçanın Ik listesi
    kull=[]
    for ad,d,L in P: # hiç kullanılmayan köşeleri at
        u=np.unique(np.concatenate([l.ravel() for l in L])); mp=np.zeros(len(d['P']),int); mp[u]=np.arange(len(u)); 
        # önbellek dostu sıra: ilk kullanım sırası
        s=L[0].ravel(); _,ilk=np.unique(s,return_index=True); sr=s[np.sort(ilk)]; ka=np.setdiff1d(u,sr); sr=np.concatenate([sr,ka]); mp[sr]=np.arange(len(sr)); q={k:(np.asarray(v)[sr] if k!='I' else mp[L[0]]) for k,v in d.items()}; q['LI']=[mp[l] for l in L[1:]]; kull.append((ad,q))
    yaz(yol,None,kull,ust)
