from paket import *; import at as K, cv2, kosum
def yap():
    Q,F,W,uv,P0=K.yukle_at(); T=K.T1; P=Q.copy()
    # başı ve boynu ortaya al
    x,y,z=P.T; on=(z>.55)&(y>1.25); zs=np.linspace(.6,1.62,18); mer=[]
    for c in zs:
        m=on&(np.abs(z-c)<.05); q=x[m]; mer.append((np.percentile(q,3)+np.percentile(q,97))/2 if m.sum()>20 else 0)
    mer=np.convolve(np.r_[mer[0],mer[0],mer,mer[-1],mer[-1]],np.ones(5)/5,'valid'); print('boyun kayması',np.round(mer,3).tolist()); P[:,0]-=np.interp(z,zs,mer)*S(.55,.75,z)*S(1.15,1.35,y)
    N=normal(P,F); x,y,z=P.T; ax=np.abs(x); w=lambda *a: sum(W[:,IX[k]] for k in a); n1=gurultu(P,6); n2=gurultu(P,22,1); gv=w('bel','gogus'); by=w('boyun'); kf=w('kafa'); cn=w('cene'); kuy=w('kuy0','kuy1','kuy2'); on0,on1,on2=[w(k+'l',k+'r') for k in('o0','o1','o2')]; ar0,ar1,ar2=[w(k+'l',k+'r') for k in('a0','a1','a2')]; ny=N[:,1]
    tx=cv2.imread('/tmp/hy/a1_0.jpeg')[...,::-1].astype(np.float32)/255; h_,w_=tx.shape[:2]
    def oku(u): 
        a=np.clip((u[:,0]%1)*w_,0,w_-1).astype(int); b=np.clip((u[:,1]%1)*h_,0,h_-1).astype(int); return tx[b,a]
    kose=F.reshape(-1); uv=uv.reshape(-1,2)
    def koseden(u): c=oku(u); d=c.max(1)>.03; q=np.zeros((len(P),3)); k=np.zeros(len(P)); np.add.at(q,kose[d],c[d]); np.add.at(k,kose[d],1.); return q/np.maximum(k,1)[:,None],(c.max(1)<.02).mean()
    c1,s1=koseden(uv); c2,s2=koseden(np.stack([uv[:,0],1-uv[:,1]],1)); c=c1 if s1<s2 else c2; print('siyah payı',s1,s2)
    doy=(c.max(1)-c.min(1))/(c.max(1)+1e-3); par=c.mean(1); gri=(doy<.16)&(par<.42)&(par>.08); beyaz=(doy<.22)&(par>.55)
    u,inv=kaynak(P,F); A=komsu(inv[F],len(u))
    def yay(v,t=3):
        q=np.zeros(len(u)); k=np.zeros(len(u)); np.add.at(q,inv,v.astype(float)); np.add.at(k,inv,1.); q/=k
        for _ in range(t): q=.5*q+.5*(A@q)
        return q[inv]
    gr=yay(gri); bz=yay(beyaz,2); yele=np.clip(kuy*S(-.60,-.70,z)*1.4,0,1); yel=np.maximum(yele,S(.45,.8,gr)*((by+kf+w('gogus'))>.6)*(y>1.45)*S(.5,.62,z))
    sil=(z<-.60)&(ax<.16)&(gr>.35)&(y<1.40)&(y>.30)&~((on2+ar2)*(ax>.085)>.3); x0,y0,z0=P0.T; sil|=(np.abs(x0)<.074)&(y0>.28)&(((y0<.82)&(z0<-.53))|((y0<1.04)&(z0<-.62))); k=~sil[F].any(1); print('atılan kuyruk yüzü',(~k).sum()); F=F[k]
    from scipy.sparse.csgraph import connected_components; import scipy.sparse as sp; iF=inv[F]; nb=len(u); G_=sp.coo_matrix((np.ones(len(iF)*2),(np.r_[iF[:,0],iF[:,1]],np.r_[iF[:,1],iF[:,2]])),(nb,nb)); _,lb=connected_components(G_,False); sy=np.bincount(lb[iF[:,0]],minlength=lb.max()+1); k=sy[lb[iF[:,0]]]>150; print('küçük kopuk yüz',(~k).sum()); F=F[k]
    np.savez('/tmp/hy/at_y.npz',P=P,F=F,yel=yel,gr=gr,bz=bz,c=c)
    yel=np.maximum(yel,S(-.650,-.695,z)*S(.090,.055,ax)*S(1.12,1.28,y))
    L=np.full(len(P),.0025)+yel*.012+kf*(np.abs(P[:,2]-1.2)<0)*0; L+=on2*S(.22,.16,y)*S(.10,.13,y)*.03+ar2*S(.20,.14,y)*S(.08,.11,y)*.03
    Dn=dict(kafa=[0,.55,-1],cene=[0,.4,-1],boyun=[0,-.75,-.8],gogus=[0,-.45,-1],bel=[0,-.35,-1],kuy0=[0,-1,-.3],kuy1=[0,-1,0],kuy2=[0,-1,0],o0=[0,-1,-.25],o1=[0,-1,0],o2=[0,-1,0],a0=[0,-1,-.3],a1=[0,-1,-.4],a2=[0,-1,.1]); f=yon(P,N,W,T,Dn)
    ust=np.maximum(yel,0)+on1*S(.72,.50,y)*.95+on2*.95+ar1*S(.66,.52,y)*.6+ar2*S(.60,.45,y)*.95+cn*.55+kf*S(1.62,1.50,y)*S(1.30,1.45,z)*.80+kf*S(2.05,2.12,y)*.75+gv*S(.5,.97,ny)*S(.05,.0,ax)*.4+S(.030,.018,np.sqrt((ax-.115)**2+(y-1.822)**2+(z-1.375)**2))*.8
    acik=bz*((on2+ar2)*S(.40,.34,y)+kf*S(.075,.045,ax)*S(1.24,1.30,z))*1.2+.06*gv*S(0,-.8,ny); ust=ust*(1-np.clip(acik,0,1))
    kiz=gv*S(.1,-.6,ny)*.45+.55*gv*n1*S(.9,.2,ny)+.35*by*n1+.3*(on0+ar0)*S(.2,.9,np.abs(N[:,0]))
    m=lambda a,b=.22: np.clip(a+(n2-.5)*b*np.clip(a*3,0,1),0,1); ao=kapama(P,N,F); C=np.stack([m(ust),np.clip(acik,0,1),m(kiz),.35+.65*ao],1)
    D=np.zeros((len(P),4)); D[:,:3]=np.sqrt(np.array([.035,.030,.027])); toy=np.maximum((on2>.4)*S(.080,.066,y+(z-.66)*.25),(ar2>.4)*S(.080,.066,y+(z+.47)*.25)); D[:,3]=toy
    for s in(-1,1): 
        q=np.linalg.norm((P-np.array([s*.052,1.575,1.575]))*[1,1,1],axis=1); k=S(.026,.012,q); D[:,3]=np.maximum(D[:,3],k*.9); D[k>.05,:3]=np.sqrt(np.array([.012,.008,.008]))
    S_=Sert(); g0=[]
    for s in(-1,1):
        q=(np.sign(x)==s)&(np.sqrt((y-1.822)**2+(z-1.375)**2)<.022)&(ax>.07); c0=P[q].mean(0) if q.sum() else np.array([s*.115,1.822,1.375]); g0.append(c0); goz(S_,c0-np.array([s*.0125,0,.004]),[s*1,.05,.35],.0215,iris='#2e1a0c',ic='#1a0f08',bebek=.7,irisr=1.12)
    print('göz',np.round(g0,3).tolist())
    q,fq=boru([[0,1.455,-.66],[0,1.44,-.72],[0,1.36,-.765],[0,1.24,-.785],[0,1.10,-.795]],[.040,.040,.032,.024,.012],9); w0=np.zeros((len(q),len(AD))); t=S(1.40,1.22,q[:,1]); w0[:,IX['kuy0']]=1-t; w0[:,IX['kuy1']]=t; w0[q[:,2]>-.69,:]=0; w0[q[:,2]>-.69,IX['bel']]=1; S_.ek(q,fq,'kuy0',np.array([.10,.08,.07]),.7,W=w0)
    # yele, perçem, kuyruk kartları
    g=np.random.default_rng(9); YP=[];YN=[];YW=[];YF=[];YC=[];YU=[]; nn=0
    def serit(kok,yon0,boy,en,yan,kem,ust_,ton,seg=6,ucag=.0,dal=.0): # kok nokta, yön, yana genişlik; aşağı doğru yatar
        nonlocal nn; p=np.array(kok,float); d=nr(np.array(yon0,float)); yn=nr(np.array(yan,float)); pts=[p.copy()]; 
        for i in range(seg): d=nr(d*(1-ucag)+np.array([0,-1,0])*ucag+np.array([dal*np.sin(i*1.3+p[2]*20),0,dal*np.cos(i*1.7+p[2]*13)])); p=p+d*boy/seg; pts.append(p.copy())
        pts=np.array(pts); u0=g.integers(0,3)/4; 
        for i,q in enumerate(pts):
            t=i/seg; e=en*(1-.35*t); 
            for k in(-1,1): YP.append(q+yn*k*e/2); YU.append([u0+.02+(.23*(k+1)/2),.02+.96*t]); YC.append([ton*(.75+.25*min(1,t*2.5)),0,0,.45+.55*min(1,t*2+ust_)]); YN.append(nr(np.cross(yn,nr(pts[min(i+1,seg)]-pts[max(i-1,0)])))); W1=np.zeros(len(AD)); kem(W1,q,t); YW.append(W1/W1.sum())
        for i in range(seg): a=nn+i*2; YF.extend([[a,a+2,a+1],[a+1,a+2,a+3]])
        nn+=2*(seg+1)
    # sırt çizgisi boyunca boyun üstü
    zz=np.linspace(.62,1.24,40); kr=[]
    for q in zz: m=(np.abs(z-q)<.03)&(ax<.05)&(y>1.4)&(yel<2); kr.append([0,y[m].max(),q])
    kr=np.array(kr); kr[:,1]=np.convolve(np.pad(kr[:,1],2,'edge'),np.ones(5)/5,'valid')
    def kb(W1,q,t): 
        a=float(S(1.06,1.20,q[2])); b=float(S(.80,.66,q[2])); W1[IX['kafa']]=a; W1[IX['gogus']]=b*(1-a); W1[IX['boyun']]=max(0,1-a-b*(1-a))
    for i in range(150): # yele: iki yana, çoğu sola
        t=g.random(); q=np.array([np.interp(t,np.linspace(0,1,40),kr[:,k]) for k in range(3)]); s=1 if g.random()<.78 else -1; q[0]+=s*g.uniform(.0,.018); q[1]-=.012; e=np.array([s*(.62+.3*g.random()),.42*g.random(),-.25+.3*g.random()]); bo=g.uniform(.20,.42)*(1-.25*t); serit(q,e,bo,g.uniform(.035,.062),[0,.25,1],kb,.2,g.uniform(.6,1.15),6,.42,.09)
    for i in range(16): # perçem
        q=np.array([g.uniform(-.035,.035),2.005+g.uniform(-.01,.012),1.235+g.uniform(-.02,.03)]); serit(q,[g.uniform(-.25,.25),.12,1],g.uniform(.17,.26),g.uniform(.04,.06),[1,0,0],lambda W1,q,t: W1.__setitem__(IX['kafa'],1),.3,g.uniform(.75,1.1),6,.36,.04)
    def kk(W1,q,t):
        y_=q[1]; W1[IX['kuy0']]=float(S(1.02,1.24,y_)); W1[IX['kuy2']]=float(S(1.0,.76,y_)); W1[IX['kuy1']]=max(0,1-W1[IX['kuy0']]-W1[IX['kuy2']])+1e-3
    for i in range(74): # kuyruk
        a=g.uniform(0,2*np.pi); h=g.random()**1.5; q=np.array([np.cos(a)*.034,1.42-h*.34,-.735-h*.075+np.sin(a)*.030]); serit(q,[np.cos(a)*.22,-.7,-.55+.35*h+np.sin(a)*.12],g.uniform(.80,1.02)*(1-.30*h),g.uniform(.06,.10),[np.cos(a+1.57),0,np.sin(a+1.57)],kk,.1,g.uniform(.7,1.1),9,.30,.035)
    Y=dict(P=np.array(YP),N=np.array(YN),W=np.array(YW),F=np.array(YF),C=np.array(YC),U=np.array(YU))
    E=np.concatenate([f,(L/UZK)[:,None]],1); T['oturak']=[0,1.715,-.045]; T['uzengi']=[.40,.985,.06]; KS=kosum.yap(P,F,W,T); yaz('at',P,F,W,T,C,E,D,S_,Y,lod=(6500,1800),KS=KS)
if __name__=='__main__': yap()
