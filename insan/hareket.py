# hareket.py: m2m klipleri -> dag/assets/hareket.json (oyunun klip adlarıyla, vuruş anları eski sürelerle hizalı)
import sys,json,zlib,base64; sys.path.insert(0,'/home/claude/oyun/insan'); from iskelet import *
K=Kaynak('/tmp/k_hepsi.json'); HZ=30; SB=['pelvis','spine_01','spine_02','spine_03','neck_01','head']
sirali=[b for b in B if not b[:5] in('thumb','index','middl','ring_','pinky')]+[b for b in B if b[:5] in('thumb','index','middl','ring_','pinky')]
ix={b:i for i,b in enumerate(sirali)}; UST=[-1 if ebeveyn(b) is None else ix[ebeveyn(b)] for b in sirali]; assert all(u<i for i,u in enumerate(UST))
def kare(n): # (N,nb,4) yerel dördeyler, (N,3) kalça
    k=K.k[n]; N=k['N']; q=np.zeros((N,len(sirali),4)); rt=np.array(k['r'].get('root',K.n['root']['r']*N)).reshape(-1,4); rt=rt if len(rt)==N else np.repeat(rt[:1],N,0)
    for b,i in ix.items(): q[:,i]=np.array(k['r'][b]).reshape(-1,4) if b in k['r'] else np.array(K.n[b]['r'])
    q[:,0]=qm(rt,q[:,0]); p=np.array(k['t']['pelvis']).reshape(-1,3) if 'pelvis' in k['t'] else np.repeat(np.array(K.n['pelvis']['t'])[None],N,0); rp=np.array(k['t'].get('root',[0,0,0]*N)).reshape(-1,3); rp=rp if len(rp)==N else np.zeros((N,3)); p=qv(rt,p)+rp
    return q,p,k['sure']
def orn(q,p,f): # f: kaynak kare konumları
    a=np.clip(np.floor(f).astype(int),0,len(q)-1); b=np.minimum(a+1,len(q)-1); t=(f-a)[:,None,None]; qa,qb=q[a],q[b]; d=(qa*qb).sum(-1,keepdims=True); r=qa+(np.where(d<0,-qb,qb)-qa)*t; r/=np.linalg.norm(r,axis=-1,keepdims=True); return r,p[a]+(p[b]-p[a])*t[:,:,0]
def al(n,sure=None,vur=None,tepe=None,t0=0,t1=None,ek=None):
    """n: klip ya da [klip,...] ard arda; sure: yeni süre; vur: yeni vuruş anı; tepe: kaynaktaki vuruş anı"""
    if isinstance(n,(list,tuple)):
        Q=[];P=[];S=0
        for a in n: q,p,s=kare(a); k=1 if Q else 0; Q.append(q[k:]);P.append(p[k:]);S+=s
        q,p=np.concatenate(Q),np.concatenate(P); s=(len(q)-1)/HZ
    else: q,p,s=kare(n)
    t1=t1 or s; sure=sure or (t1-t0); N=int(round(sure*HZ))+1; t=np.linspace(0,sure,N)
    if vur: # tepe anı vuruş anına gelsin, hız geçişi yumuşak
        x=np.interp(t,[0,vur*.55,vur,sure],[t0,t0+(tepe-t0)*.62,tepe,t1]); 
        for _ in range(2): x[1:-1]=(x[:-2]+x[1:-1]*2+x[2:])/4
    else: x=t0+t/sure*(t1-t0)
    r,pp=orn(q,p,x/s*(len(q)-1)); 
    if ek: r,pp=ek(r,pp,t/sure)
    return r,pp,sure
def dongu(r,p,k=6): # sonu başına yumuşak bağla
    n=len(r)
    for i in range(k):
        w=(i+1)/k*.5; j=n-k+i; d=(r[j]*r[0]).sum(-1,keepdims=True); 
    r[-1]=r[0]; p[-1]=p[0]; return r,p
def yaw(q,a): h=a/2; return qm(np.stack([0*h,np.sin(h),0*h,np.cos(h)],-1),q)
def firil(tur,sal='two-handed-horizontal-swing',an=.50): # gövdesiyle dönerek savurma
    def f(r,p,u):
        q,pp,s=kare(sal); r1,p1=orn(q,pp,np.full(len(u),an/s*(len(q)-1))); y,py,ys=kare('strafe-left'); r2,p2=orn(y,py,(u*tur*1.0%1)*(len(y)-1))
        for b in sirali:
            if b.startswith(('thigh','calf','foot','ball')): r1[:,ix[b]]=r2[:,ix[b]]
        r1[:,0]=yaw(r1[:,0],u*tur*2*np.pi); return r1,p1
    return f
C={}
def ekle(ad,*a,hiz=0,don=0,**k): r,p,s=al(*a,**k); C[ad]=(r,p,s,hiz)
D=dict
ekle('Idle','idle-a'); ekle('Idle_B','idle-subtle'); ekle('Unarmed_Idle','idle-subtle'); ekle('Idle_Combat','one-hand-weapon-idle'); ekle('2H_Melee_Idle','polearm-idle'); ekle('KilicDur','idle-sword')
ekle('Yuru','walk-relaxed',hiz=.90); ekle('Walking_A','walk-relaxed',hiz=.90); ekle('Kos','jog',hiz=0); ekle('Running_A','jog',hiz=0); ekle('Running_C','jog',hiz=0); ekle('Depar','sprint',hiz=0); ekle('Running_B','sprint',hiz=0)
ekle('KadinYuru','walk-female',hiz=1.0); ekle('KadinKos','run-female',hiz=0); ekle('YaraliYuru','walk-injured',hiz=.59); ekle('GeriYuru','walk-backwards',hiz=.77); ekle('SolYan','strafe-left',hiz=1); ekle('SagYan','strafe-right',hiz=1)
ekle('1H_Melee_Attack_Slice_Diagonal',['sword-regular-a','sword-regular-a-rec'],1.0,vur=.40,tepe=.23); ekle('1H_Melee_Attack_Slice_Horizontal',['sword-regular-b','sword-regular-b-rec'],1.067,vur=.29,tepe=.25); ekle('1H_Melee_Attack_Chop','sword-regular-c',1.067,vur=.57,tepe=.65,t0=.15)
ekle('1H_Melee_Attack_Jump_Chop','jump-attack',1.333,vur=.69,tepe=1.11,t0=.25,t1=2.0); ekle('2H_Melee_Attack_Chop','two-handed-overhead-slam',1.633,vur=.82,tepe=.70); ekle('2H_Melee_Attack_Slice','two-handed-horizontal-swing',1.1,vur=.40,tepe=.48,t0=.05,t1=1.35)
ekle('2H_Melee_Attack_Spinning','strafe-left',.667,ek=firil(1)); ekle('2H_Melee_Attack_Spin','strafe-left',2.4,ek=firil(2)); ekle('Dualwield_Melee_Attack_Slice','dual-wield-cross-slash',1.167,vur=.50,tepe=.45)
ekle('Unarmed_Melee_Attack_Punch_A','punch-cross',1.467,vur=.45,tepe=.25); ekle('Unarmed_Melee_Attack_Kick','kick-front',.933,vur=.32,tepe=.42)
ekle('Spellcast_Raise',['spell-simple-enter','two-hand-blast','spell-simple-exit'],2.1,vur=.9,tepe=.80); ekle('Spellcast_Shoot',['spell-simple-enter','spell-simple-shoot'],.933,vur=.40,tepe=.75); ekle('Spellcast_Summon','attack-ground-pound',4.3,vur=1.05,tepe=1.21)
ekle('2H_Ranged_Aiming','bow-pull-hold'); ekle('2H_Ranged_Shoot','bow-release'); ekle('Death_A','death-b',1.6); ekle('Death_B','death-c',2.3); ekle('Hit_A','hit-chest',.55); ekle('Hit_B','hit-knockback',.867)
ekle('Dodge_Forward','roll',.62,t0=.12,t1=1.45); ekle('Dodge_Backward','dodge-back',.5,t0=.05,t1=.8); ekle('Cheer','victory-fist-pump'); ekle('Interact','interact',1.9); ekle('Taunt','angry',1.4); ekle('Block','sword-block'); ekle('Sit_Floor_Idle','meditate')
for a,b in D(Konus='idle-talking',Dinle='idle-listening',KolKavus='idle-foldarms',Silkin='idle-shakeoff',Davul='drumming',Dua='pray',OltaAt='fishing-cast',OltaBekle='golf-idle',OltaCek='fishing-reel',OltaYakala='fishing-catch',Topla='pick-up',Selam='greeting',Usu='shiver',Yorgun='tired-hunched',Otur='sitting-idle',OturKonus='sitting-talking',AtUstu='mount-idle',Cekic='hammering',Yuz='swim-fwd',Uyu='sleeping',Kalk='laytoidle',Basla='head-nod',Throw='throw-ball',Odun='chop-wood',KilicCek='weapon-draw',Yarali='idle-hurt').items(): ekle(a,b)
# koşuda gövde dikleşir: kaynak klipler 22-36 derece öne eğik, gerçek koşucu 6-9
def dunya(r,p):
    T={b:np.array(K.n[b]['t']) for b in sirali}; N=len(r); W=np.zeros((N,len(sirali),4)); X=np.zeros((N,len(sirali),3))
    for i,b in enumerate(sirali):
        u=UST[i]
        if u<0: W[:,i]=r[:,i]; X[:,i]=p
        else: W[:,i]=qm(W[:,u],r[:,i]); X[:,i]=X[:,u]+qv(W[:,u],T[b][None])
    return W,X
def eks(a): h=np.asarray(a)/2; return np.stack([np.sin(h),0*h,0*h,np.cos(h)],-1)
ters=lambda q:q*np.array([-1,-1,-1,1])
def dik(ad,hedef,zip_=1.,bas=.06):
    r,p,s,hz=C[ad]; r=r.copy(); p=p.copy(); W,X=dunya(r,p); I=ix; e=lambda X:np.arctan2(X[:,I['neck_01'],2]-X[:,I['pelvis'],2],X[:,I['neck_01'],1]-X[:,I['pelvis'],1])
    a=e(X).mean()-np.radians(hedef); f0=X[:,[I['foot_l'],I['foot_r']]].copy()
    for _ in range(3): # birkaç turda hedefe otur
        pay=dict(pelvis=.42,spine_01=.72,spine_02=.92,spine_03=1.) ; W2=W.copy(); q={b:eks(np.full(len(r),-a*k)) for b,k in pay.items()}
        for b,k in pay.items(): W2[:,I[b]]=qm(q[b],W[:,I[b]])
        # yerel karşılıklar: bacaklar dünya yönünü korur, kollar ve boyun gövdeyle döner
        r2=r.copy()
        for i,b in enumerate(sirali):
            u=UST[i]
            if u<0: r2[:,i]=W2[:,i]
            elif b in pay: r2[:,i]=qm(ters(W2[:,u]),W2[:,i])
            elif b.startswith('thigh'): r2[:,i]=qm(ters(W2[:,u]),W[:,i])
        # baş: ileri bakar
        W3,X3=dunya(r2,p); h=I['head']; n=I['neck_01']; R0=np.array(kaynak().poz('rest-pose',0)[0]['head']); D_=qm(W3[:,h],ters(R0)[None].repeat(len(r),0)); z=qv(D_,np.array([[0,0,1.]]).repeat(len(r),0)); pt=-np.arcsin(np.clip(z[:,1],-1,1)); d=bas-(pt.mean()*.8+pt*.2)
        nW=qm(eks(d*.5),W3[:,n]); r2[:,n]=qm(ters(W3[:,UST[n]]),nW); hW=qm(eks(d),W3[:,h]); r2[:,h]=qm(ters(nW),hW); _,X4=dunya(r2,p); a+=e(X4).mean()-np.radians(hedef)
    y=p[:,1]; m=y.min(); p[:,1]=m+(y-m)*zip_; _,X5=dunya(r2,p); C[ad]=(r2,p,s,hz); fy=X5[:,[I['ball_l'],I['ball_r']],1].min(); fy0=X[:,[I['ball_l'],I['ball_r']],1].min(); print(ad,'eğim',round(float(np.degrees(e(X).mean())),1),'->',round(float(np.degrees(e(X5).mean())),1),'ayak ucu en alt',round(float(fy0),3),'->',round(float(fy),3),'kalça oynama',round(float(np.ptp(y)),3),'->',round(float(np.ptp(p[:,1])),3))
def adimkis(ad,k,ucus=.30): # uzun atlama gibi adım kısalır: uyluk salınımı k katı, ayak yüksekliği korunur
    r,p,s,hz=C[ad]; r=r.copy(); p=p.copy(); W,X=dunya(r,p); I=ix; en=lambda X:np.minimum(X[:,[I['ball_l'],I['ball_r']],1].min(1),X[:,[I['foot_l'],I['foot_r']],1].min(1)-.07); m0=en(X)
    for t in 'lr':
        a,b=I['thigh_'+t],I['calf_'+t]; d=X[:,b]-X[:,a]; ac=np.arctan2(d[:,2],-d[:,1]); o=ac[:-1].mean(); fark=(ac-o)*(1-k); nW=qm(eks(fark),W[:,a]); r[:,a]=qm(ters(W[:,UST[a]]),nW)
    _,X2=dunya(r,p); g0=np.percentile(m0,15); f=(g0+np.clip(m0-g0,0,1)*ucus-en(X2))[:-1]; y=p[:-1,1]+f; y0=y.copy()
    for _ in range(5): y=(np.roll(y,1)+2*y+np.roll(y,-1))/4
    y=y+max(0,(y0-y).max()-.012); p[:,1]=np.r_[y,y[0]]; C[ad]=(r,p,s,hz); _,X3=dunya(r,p); print(ad,'adım',round(float(np.ptp(X[:,I['foot_l'],2])),2),'->',round(float(np.ptp(X3[:,I['foot_l'],2])),2),'en alt',en(X3).min().round(3),'kalça',np.ptp(p[:,1]).round(3))
for a in('Kos','Running_A','Running_C'): dik(a,7,.62); adimkis(a,.82)
for a in('Depar','Running_B'): dik(a,11,.85)
dik('KadinKos',6,.9)
# koşu hızları: ayak yerdeyken geriye gidiş, en hızlı üçte bir atılır
def adim(ad):
    r,p,s,_=C[ad]; Rs,Ps,_=kaynak().poz('rest-pose',0); T={b:np.array(K.n[b]['t']) for b in sirali}; N=len(r); W=np.zeros((N,len(sirali),4)); X=np.zeros((N,len(sirali),3))
    for i,b in enumerate(sirali):
        u=UST[i]
        if u<0: W[:,i]=r[:,i]; X[:,i]=p
        else: W[:,i]=qm(W[:,u],r[:,i]); X[:,i]=X[:,u]+qv(W[:,u],T[b][None])
    dt=s/(N-1); v=[]
    for t in 'lr':
        f=np.minimum(X[:,ix['ball_'+t],1],X[:,ix['foot_'+t],1]-.07); z=X[:,ix['ball_'+t],2]; d=-(np.roll(z[:-1],-1)-z[:-1])/dt; m=f[:-1]<f.min()+.035; m&=d>0; v+=list(d[m])
    return float(np.median(v))
for a in C:
    if a in('Kos','Running_A','Running_C','Depar','Running_B','KadinKos'): h=adim(a); C[a]=(*C[a][:3],h)
print({a:round(C[a][3],2) for a in C if C[a][3]})
if __name__=='__main__':
    kl={};bas=0;ham=[]
    for a,(r,p,s,h) in C.items():
        r=r.copy()
        for f in range(1,len(r)): d=(r[f]*r[f-1]).sum(-1); r[f][d<0]*=-1
        A=np.concatenate([np.round(r*32000).astype(np.int32).reshape(len(r),-1),np.round(p*8192).astype(np.int32)],1); d=np.diff(A,axis=0,prepend=np.zeros((1,A.shape[1]),int)); ham.append(d.T.astype('<i2').tobytes()); kl[a]=[bas,len(r),round(s,4),round(h,3)]; bas+=len(r)
    Rs,Ps,_=kaynak().poz('rest-pose',0); RIG=json.load(open('/home/claude/oyun/blender/rig.json')); w={}
    for b in RIG: w[b['n']]=qm(w[b['p']],b['r']) if b['p'] else np.array(b['r'],float)
    ref={'head':Rs['head'],'hand_l':Rs['hand_l'],'hand_r':Rs['hand_r'],'slot_l':w['handslot.l'],'slot_r':w['handslot.r'],'avuc_l':[0,-1,0],'avuc_r':[0,-1,0]}; ref={k:[round(float(x),6) for x in v] for k,v in ref.items()}
    ham=b''.join(ham); z=base64.b64encode(zlib.compress(ham,9)).decode(); json.dump(dict(kem=sirali,ust=UST,kl=kl,ref=ref,z=z),open('/home/claude/oyun/dag/assets/hareket.json','w'),separators=(',',':')); print('kare',bas,'ham',len(ham)//1024,'KB ->',len(z)//1024,'KB',len(kl),'klip')
