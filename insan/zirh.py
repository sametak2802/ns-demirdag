# zirh.py: deri, pul, levha zırhlar, bileklik, omuzluk, tolga, börk, maske, kürk yaka
import sys; sys.path.insert(0,'/home/claude/oyun/insan'); from kiyafet import *
PUL=mal('pul','#9aa0a6','celik',.36,1.); PUL2=mal('pul_koyu','#5c6066','dovme',.42,1.); AYZ=mal('ayaz','#8fb0c8','celik',.26,1.); AYZ2=mal('ayaz_koyu','#4f7089','cizik',.34,1.); KORC=mal('korcelik','#2a2526','dovme',.44,.9); KORI=mal('kor','#ff4a0c','duz',.5,0.,0,7.); BUZ=mal('buzisik','#3aa6ff','duz',.3,0.,0,5.); MAIL=mal('zincir','#8b8f94','zincir',.42,1.); KURK=mal('kurk','#7d6a55','kurk',.95); KURKA=mal('kurk_ak','#cdd3d6','kurk',.95); IP=mal('ip','#b99a6a','kaba',.9); PIR=mal('pirinc','#c08f3a','celik',.32,1.); TUG=mal('tug','#8e1a14','kurk',.8); BOY=mal('boynuz','#2c2119','ahsap',.45); KEM2=mal('kemik','#cbbd9c','tas',.6); KEC=mal('kece','#6d5f4b','kece',.95); GUM=mal('gumus','#c9ced4','celik',.26,1.)
class Yuz: # eksen a->b etrafında dış yüzey: konum(θ,t)
    def __init__(o,P,W,a,b,ref,k=9,ust=.62): o.a=np.asarray(a,float); o.b=np.asarray(b,float); o.L=np.linalg.norm(o.b-o.a); o.e=(o.b-o.a)/o.L; o.x=nz(np.asarray(ref,float)-o.e*np.dot(ref,o.e)); o.y=np.cross(o.e,o.x); d=P-o.a; o.t_=d@o.e; q=d-o.t_[:,None]*o.e; o.r_=np.linalg.norm(q,axis=1); th=np.arctan2(q@o.y,q@o.x); rm=np.median(o.r_); o.rm=rm; X=np.concatenate([np.stack([(th+k_*2*math.pi)*rm,o.t_],1) for k_ in(-1,0,1)]); o.kd=cKDTree(X); o.n=len(P); o.P=P; o.W=W; o.k=k; o.ust=ust; o.kp=cKDTree(P)
    def r(o,th,t):
        th,t=np.broadcast_arrays(np.asarray(th,float),np.asarray(t,float)); th=(th+math.pi)%(2*math.pi)-math.pi; d,i=o.kd.query(np.stack([th.ravel()*o.rm,t.ravel()*o.L],1),k=o.k); v=np.sort(o.r_[i%o.n],1); return v[:,int(o.k*o.ust):].mean(1).reshape(th.shape)
    def p(o,th,t,ofs=0): r=o.r(th,t)+ofs; th=np.asarray(th,float); return o.a+o.e*(np.asarray(t,float)*o.L)[...,None]+(o.x*np.cos(th)[...,None]+o.y*np.sin(th)[...,None])*r[...,None]
    def cer(o,th,t,ofs=0,dt=.06): # konum, teğet(θ), aşağı(t), normal
        h=.12; p=o.p(np.array(th),np.array(t),ofs); a=nz(o.p(np.array(th+h),np.array(t),ofs)-o.p(np.array(th-h),np.array(t),ofs)); b=nz(o.p(np.array(th),np.array(t+dt),ofs)-o.p(np.array(th),np.array(t-dt),ofs)); n=nz(np.cross(a,b)); d=o.x*math.cos(th)+o.y*math.sin(th); n=n if n@d>0 else -n; return p,a,b,n
    def w(o,p): return o.W[o.kp.query(p)[1]]
    def kabuk(o,th0,th1,t0,t1,ofs,nu,nv,m,kal=.004,yum=2,kapali=False,ek=None): # yüzeye oturan levha/kabuk
        u=np.linspace(th0,th1,nu,endpoint=not kapali); v=np.linspace(t0,t1,nv); U,V_=np.meshgrid(u,v); of=ofs if ek is None else ofs+ek(U,V_); P=o.p(U,V_,of)
        for _ in range(yum): Q=P.copy(); Q[1:-1]=(P[:-2]+P[1:-1]*2+P[2:])/4; P=Q; Q=P.copy(); (Q.__setitem__((slice(None),slice(1,-1)),(P[:,:-2]+P[:,1:-1]*2+P[:,2:])/4) if not kapali else None); P=Q if not kapali else (np.roll(P,1,1)+2*P+np.roll(P,-1,1))/4
        F=izgara(nu,nv,kapali); P=P.reshape(-1,3); g=Ag(P,F,o.W[o.kp.query(P)[1]],m); d=g.nor(); c=P-(o.a+((P-o.a)@o.e)[:,None]*o.e); 
        if (d*c).sum()<0: g.F=g.F[:,::-1]
        return g.kalin(kal,kal*1.6) if kal else g
def pullar(Y,th0,th1,t0,t1,nu,nv,en,boy,m,ofs=.003,kal=.0035,kay=.5,egim=.10,uc=.18,bag=None,katı=True,seed=1,sec=None,duz=0): # üst üste binen levhacıklar (alttan yukarı)
    g=None; r=np.random.default_rng(seed)
    for j in range(nv):
        t=t0+(t1-t0)*(j+.5)/nv
        for i in range(nu):
            th=th0+(th1-th0)*(i+.5+(kay if j%2 else 0)*(1 if duz==0 else 0))/nu
            if sec is not None and not sec(th,t): continue
            p,a,b,n=Y.cer(th,t,ofs+.0022*((j%2))); b2=nz(b+n*egim); n2=nz(np.cross(a,b2)); n2=n2 if n2@n>0 else -n2; w=Y.w(p); g=(g or None)+0 if False else g; q=plaka(p+n*(kal*.4),a*en*.5,-b2*boy*.5,n2*kal,w,m,.55,uc)
            g=q if g is None else g+q
            if bag is not None and (i+j)%1==0: g=g+perc(p-b2*boy*.30+n2*kal*1.5,n2,.0036,w,bag,.7)
    return g
class Zirh(Dik2):
    def govdeY(o): # göğüs/sırt dış yüzeyi: benzetilmiş kaftanın düzleştirilmişi
        u=o.ust_; s=u.r['kol']<.42; k=np.nonzero(s[u.F].all(1))[0]; g=u.sec(k); g=g.yum(14,.6); c=o.mer(o.k); i=np.unique(u.F[k]); o.GP=g.P; o.GW=g.W; o.G=Yuz(g.P,g.W,[0,o.k-.02,c+.004],[0,1.56*o.by,c+.004],[0,0,1],k=9,ust=.6); return o.G # θ=0 ön, +: y=e×x
    def kolY(o,s): # üst kol ve ön kol yüzeyi
        J=o.J; u=o.ust_; k=(np.sign(u.P[:,0])==np.sign(J['upperarm_'+s][0]))&(u.r['kol']>.55); a,b,h=J['upperarm_'+s],J['lowerarm_'+s],J['hand_'+s]; sg=1 if s=='l' else -1; out=np.array([sg*1.,.55,0]); return Yuz(u.P[k],u.W[k],a,b,out,k=7,ust=.55),Yuz(u.P[k&(u.r['kw']>.02)],u.W[k&(u.r['kw']>.02)],b,h,np.array([sg*.9,.2,.15]),k=7,ust=.5)
    def bilek(o,m=None,m2=None,levha=0,mt=None,ofs=.0035): # ön kol koruması
        m=DER if m is None else m; m2=DER2 if m2 is None else m2; mt=DEM if mt is None else mt; g=None
        for s in 'lr':
            Y=o.kolY(s)[1]; k=Y.kabuk(-math.pi,math.pi,.30,.90,ofs,22,9,m,.0035,2,True); g=k if g is None else g+k
            for t in(.31,.89): g=g+Y.kabuk(-math.pi,math.pi,t-.028,t+.028,ofs+.0032,22,3,m2,.002,0,True)
            for t in(.45,.60,.75): p=Y.p(np.linspace(-math.pi,math.pi,18,endpoint=False),np.full(18,t),ofs+.003); g=g+supur(p,[(-.006,0),(-.006,.0025),(.006,.0025),(.006,0)],np.stack([Y.w(q) for q in p]),True,p-(Y.a+((p-Y.a)@Y.e)[:,None]*Y.e),m2); q,a,b,n=Y.cer(2.6,t,ofs+.005); g=g+kutu(q,a*.009,b*.009,n*.0022,Y.w(q),TOK)
            if levha:
                for i in range(6): th=(i-2.5)*.42; g=g+plakaY(Y,th,.60,.030,.150,mt,ofs+.006,.0045)
        return g
    def deriZirh(o): # z2: kaynatılmış deri göğüslük, omuz bantları, etek dilimleri
        G=o.G; u=o.ust_; b=o.by; g=None; nk=lambda U,V_:0
        q=o.kabukGovde(.0085,kol=.20,on=1.452,arka=1.50,m=DER,kal=.006); g=q
        for y in(o.k+.055,1.215*b,1.315*b): # kabartma kuşaklar
            f=np.linspace(-math.pi,math.pi,60,endpoint=False); t=(y-G.a[1])/G.L; p=G.p(f,np.full(60,t),.0155); g=g+supur(p,[(-.009,0),(-.007,.0035),(.007,.0035),(.009,0)],np.stack([G.w(q_) for q_ in p]),True,p-np.array([0,1,0])*p[:,1:2]-np.array([0,0,G.a[2]]),DER2)
            for i in range(0,60,3): g=g+perc(p[i]+nz(p[i]*[1,0,1]-[0,0,G.a[2]])*.0036,nz(p[i]*[1,0,1]-[0,0,G.a[2]]),.0055,G.w(p[i]),TOK)
        for k in range(7): # önde çapraz bağ
            t=.20+k*.098; 
            for sg in(1,-1): a_=G.p(np.array(.13*sg),np.array(t),.0165); b_=G.p(np.array(-.13*sg),np.array(t+.085),.0165); mm=G.p(np.array(0.),np.array(t+.042),.0185); g=g+supur([a_,mm,b_],[(-.0028,0),(0,.0035),(.0028,0),(0,-.002)],np.stack([G.w(a_)]*3),False,[0,0,1],IP); g=g+perc(a_,[.0,.0,1],.0065,G.w(a_),TOK)
        for s in 'lr': # omuzda üç kat deri bant
            Y=o.kolY(s)[0]
            for k in range(4): g=g+Y.kabuk(-1.35,1.35,-.10+k*.135,.10+k*.135,.012-.001*k,15,4,DER if k%2==0 else DER2,.0042,1); 
            for k in range(4):
                for th in(-1.05,-.35,.35,1.05): p,a,b_,n=Y.cer(th,.07+k*.135,.0165-.001*k); g=g+perc(p,n,.0048,Y.w(p),TOK)
        return g+o.dilim(DER,DER2,TOK)
    def dilim(o,m,m2,mt,boy=.235,en=.056,n=15,ofs=.016,kat=1): # kemerden sarkan deri dilimler
        E=o.E; g=None; c=o.mer(o.k)
        for i in range(n):
            f=(-math.pi+.34)+(2*math.pi-.68)*(i+.5)/n+math.pi; f=(f+math.pi)%(2*math.pi)-math.pi
            if abs(f)<.10: continue
            P=[];W=[]
            for k in range(6): y=o.k-.012-boy*k/5; r=max(E(f,y),o.kR(f))+ofs; P.append([math.sin(f)*r,y,c+math.cos(f)*r]); W.append(o.etekW(np.zeros((1,3)),np.array([f]),np.array([y]),np.array([1. if f>0 else -1.]))[0])
            d=np.array([math.sin(f),0,math.cos(f)]); q=supur(P,[(-en/2,0),(-en/2,.0045),(en/2,.0045),(en/2,0)],np.array(W),False,d,m,olc=[1,1,1,1,1,.72]); g=q if g is None else g+q; t=np.array([math.cos(f),0,-math.sin(f)])
            for k,x in((1,0),(3,0),(4,.35),(4,-.35)): g=g+perc(np.array(P[k])+d*.0045+t*x*en,d,.006,W[k],mt)
        return g
    def kabukGovde(o,ofs,kol=.24,on=1.46,arka=1.52,m=0,kal=.005,alt=None,yan=.105,yum=16,zinc=0): # düz göğüs kabuğu (kol evi, yaka kesik)
        u=o.ust_; g=Ag(u.P,u.F,u.W,m); g.r=u.r; g=o.kes_(g,lambda r:r['kol']-kol); b=o.by; g=o.kes_(g,lambda r:(lambda x,y,z:np.where(abs(x)<.17,np.where(z>.02,y-(on+np.maximum(0,abs(x)-.045)*2.3),y-(arka+np.maximum(0,abs(x)-.05)*1.3)),-.05))(r['P'][:,0],r['P'][:,1]/b,r['P'][:,2])); r=g.r; h=g.yum(yum,.6); h=h.kay(ofs); h.m[:]=m; h.r=r
        if alt: h=o.kes_(h,lambda r:alt-r['P0'][:,1])
        return h.kalin(kal,.010)
    def pulZirh(o,m=None,m2=None,bag=None,altm=None,sira=11,kol=5,etek=3,buyuk=1.0,yk=None): # z3: pullu göğüslük + omuz + etek
        m=PUL if m is None else m; m2=DER2 if altm is None else altm; bag=IP if bag is None else bag; G=o.G; b=o.by; g=o.kabukGovde(.0060,kol=.20,on=1.455,arka=1.505,m=m2,kal=.004); en=.036*buyuk; boy=.058*buyuk; 
        kd=cKDTree(o.ust_.P); kl=o.ust_.r['kol']; 
        def sec(th,t):
            p=G.p(np.array(th),np.array(t),.004); i=kd.query(p)[1]; y=p[1]/b; x=abs(p[0]); on=abs(th)<1.45; ust=(1.436+max(0,x-.045)*2.3) if on else (1.49+max(0,x-.05)*1.3); return kl[i]<.155 and y<ust-.022 and p[1]>o.k+.030
        g=g+pullar(G,-math.pi,math.pi,.115,.97,int(29/buyuk),int(sira/buyuk),en,boy,m,.0062,.0034,bag=bag,sec=sec)
        for s in 'lr': # omuzluk
            Y=o.kolY(s)[0]; g=g+Y.kabuk(-1.75,1.75,-.14,.66,.0075,17,7,m2,.004,1); g=g+pullar(Y,-1.62,1.62,-.10,.66,int(9/buyuk),kol,en*.98,boy,m,.010,.0034,bag=bag); g=g+Y.kabuk(-1.75,1.75,.63,.70,.0105,17,3,m2,.003,1)
        g=g+o.etekPul(m,m2,bag,etek,en,boy); return g
    def etekPul(o,m,m2,bag,sira,en,boy): # kalçadan sarkan dört pullu panel
        E=o.E; c=o.mer(o.k); g=None
        class EY: pass
        for f0,f1 in((.16,1.02),(1.14,2.10),(-1.02,-.16),(-2.10,-1.14)):
            nu=7; u=np.linspace(f0,f1,nu); ys=o.k-.010-np.linspace(0,.060*sira+.075,6); U,Yy=np.meshgrid(u,ys); R=np.array([[max(E(f,y),o.kR(f)) for f in u] for y in ys]); R=np.maximum.accumulate(R,0)+.011; P=np.stack([np.sin(U)*R,Yy,c+np.cos(U)*R],-1); W=o.etekW(np.zeros((U.size,3)),U.ravel(),Yy.ravel(),np.sign(U.ravel())); h=Ag(P.reshape(-1,3),izgara(nu,6),W,m2); d=P.reshape(-1,3)-[0,0,c]; d[:,1]=0
            if (h.nor()*d).sum()<0: h.F=h.F[:,::-1]
            h=h.kalin(.0045,.006); g=h if g is None else g+h; n=int(round((f1-f0)*np.median(R)/(en*.93)))
            for j in range(sira):
                y=o.k-.052-j*.056
                for i in range(n):
                    f=f0+(f1-f0)*(i+.5)/n; r=float(np.interp(-y,-ys,R[:,np.abs(u-f).argmin()]))+.004+.002*(j%2); d=np.array([math.sin(f),0,math.cos(f)]); t=np.array([math.cos(f),0,-math.sin(f)]); r2=float(np.interp(-(y-.03),-ys,R[:,np.abs(u-f).argmin()]))+.004; dn=nz(np.array([0,-.03,0])+d*(r2-r+.004)); n_=nz(np.cross(t,dn)); n_=n_ if n_@d>0 else -n_; p=np.array([0,y,c])+d*r; w=o.etekW(np.zeros((1,3)),np.array([f]),np.array([y]),np.array([np.sign(f)]))[0]; g=g+plaka(p,t*en*.5,-dn*boy*.5,n_*.0034,w,m,.55,.18)+perc(p-dn*boy*.3+n_*.005,n_,.0034,w,bag,.7)
        return g
    def yakaKurk(o,m=None,n=900,boy=.050,seed=4,gen=.075,ust=1.0): # omuzlara oturan kürk yaka
        m=KURK if m is None else m; b=o.by; u=o.ust_; x,y,z=u.r['P'].T; r=np.random.default_rng(seed); A=u.P[u.F]; ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1); c=A.mean(1); y0=y[u.F].mean(1)/b; x0=x[u.F].mean(1); z0=z[u.F].mean(1); on=S(-.03,.05,z0); ys=(1.44+abs(x0)*1.45)*on+1.553*(1-on); d=(ys-y0); k=(d>-.03)&(d<gen*(1+.5*on))&(abs(x0)<.19); p=ar*k; p/=p.sum(); i=r.choice(len(c),n,p=p); bc=r.dirichlet([1,1,1],n); P=(A[i]*bc[:,:,None]).sum(1); N=u.nor()[u.F[i]].mean(1); W=u.W[u.F[i,0]]; h=(1-np.clip(d[i]/(gen*1.5),0,1)); P=P+nzl(N)*(.004+.024*np.sin(np.clip(h,0,1)*math.pi)**.6)[:,None]; dis=np.stack([P[:,0]*4,np.full(n,-.75),(P[:,2]-.0)*3],1); return tuyY(P,nzl(N),W,boy,.0085,dis,m,.32,seed)
def tuyY(P,N,W,boy,en,yon,m,sac,seed): # yön alanlı tüy
    r=np.random.default_rng(seed); n=len(P); D=nzl(N*.62+nzl(yon)*.85+r.normal(0,sac,(n,3))); X=nzl(np.cross(D,N)+r.normal(0,.25,(n,3))); L=(boy*r.uniform(.6,1.3,n))[:,None]; e=(en*r.uniform(.7,1.3,n))[:,None]; u=P+D*L+nzl(yon)*L*.25; md=P+D*L*.5; V=np.stack([P-X*e*.7,P+X*e*.7,md-X*e,md+X*e,u],1).reshape(-1,3); i=np.arange(n)[:,None]*5; F=np.concatenate([i+[0,1,3],i+[0,3,2],i+[2,3,4]]); NN=np.repeat(nzl(N+D*.45),5,0); q=Ag(V,F,np.repeat(W,5,0),m,np.tile([.30,.30,.8,.8,1.],n)*np.repeat(r.uniform(.75,1.,n),5),NN); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); t=(fn*NN[F[:,0]]).sum(1)<0; q.F[t]=q.F[t][:,::-1]; return q
def plakaY(Y,th,t,en,boy,m,ofs,kal): p,a,b,n=Y.cer(th,t,ofs); return plaka(p,a*en*.5,-b*boy*.5,n*kal,Y.w(p),m,.5,.05)
