# tolga.py: başlıklar (kurt börkü, çelik tolga, demir maske, ayaz, kor), buz ve kor zırhı, cüppe, boyunluk, köylü eşyası
import sys; sys.path.insert(0,'/home/claude/oyun/insan'); from zirh import *
def egri(P,n): # Catmull-Rom
    P=np.asarray(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for t in np.linspace(0,len(P)-1,n): i=min(int(t),len(P)-2); f=t-i; a,b,c,d=Q[i:i+4]; o.append(.5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3))
    return np.array(o)
class Tolga(Zirh):
    def basOlc(o):
        m=o.bd.m[o.bd.bi]; J=o.J; h=J['head']; k=(m[:,1]>h[1]+.02)&(abs(m[:,0])<.13); q=m[k]; o.tp=q[:,1].max(); gz=np.array([np.mean([(o.bd.V[i]-[0,o.bd.isk['yer'],0])*.1 for i in o.bd.b['jo'][j]],0) for j in('joint-l-eye','joint-r-eye')]).mean(0); o.gz=gz; o.ky=gz[1]+.040; s=q[(abs(q[:,1]-o.ky-.01)<.02)&(abs(q[:,0])<.085)]; ic=q[(abs(q[:,1]-o.ky-.03)<.03)]; o.ax=abs(ic[:,0]).max(); o.z0=(ic[:,2].min()+ic[:,2].max())/2; o.az=(ic[:,2].max()-ic[:,2].min())/2; o.H=Yuz(q,genis(o.bd.W[o.bd.bi][k],o.bd.ad),[0,h[1]-.06,o.z0],[0,o.tp,o.z0],[0,0,1],k=6,ust=.5); return o
    def torna(o,pr,m,ax=None,az=None,n=28,W=None,dal=0,dn=8,f0=0,f1=2*math.pi): # [(r,y)] profili, elips; dal: dilim kabarıklığı
        ax=o.ax if ax is None else ax; az=o.az if az is None else az; tam=abs(f1-f0-2*math.pi)<1e-6; f=np.linspace(f0,f1,n,endpoint=not tam); V=[]
        for r,y in pr: k=1+dal*np.abs(np.cos(f*dn/2))**.6 if dal else 1; V.append(np.stack([np.sin(f)*ax*r*k,np.full(n,y),o.z0+np.cos(f)*az*r*k],1))
        V=np.concatenate(V); F=izgara(n,len(pr),tam)[:,::-1]; g=Ag(V,F,tek('head',len(V)) if W is None else W(V),m); d=V-[0,0,o.z0]; d[:,1]=0
        if (g.nor()*d).sum()<0: g.F=g.F[:,::-1]
        return g
    def P_(o,f,r,y): return np.array([math.sin(f)*o.ax*r,y,o.z0+math.cos(f)*o.az*r]),nz(np.array([math.sin(f)/o.ax,0,math.cos(f)/o.az]))
    def percem(o,yol,kal,boy,n,m,yon,seed=1,W=None,sac=.25,en=.006): # eğri boyunca at kılı / kürk
        r=np.random.default_rng(seed); Y=egri(yol,60); i=r.integers(0,60,n); a=r.uniform(0,2*math.pi,n); d=np.stack([np.cos(a),np.sin(a)*.6,np.sin(a)],1); P=Y[i]+d*kal*np.sqrt(r.uniform(0,1,n))[:,None]; N=nzl(d+[0,.2,0]); return tuyY(P,N,tek('head',n) if W is None else W(P),boy,en,np.tile(np.asarray(yon,float),(n,1)),m,sac,seed)
    def boyunW(o,V,y0,y1): k=S(y0,y1,V[:,1])[:,None]; return tek('head',len(V))*(1-k)+(tek('neck_01',len(V))*.45+tek('spine_03',len(V))*.55)*k # y0 üst, y1 alt
    def perde(o,y0,y1,m,f0=1.05,f1=2*math.pi-1.05,r0=1.02,r1=1.30,n=26): # ense zırh örgüsü
        pr=[(r0+(r1-r0)*(t**1.4),y0+(y1-y0)*t) for t in np.linspace(0,1,8)]; g=o.torna(pr,m,ax=o.ax+.010,az=o.az+.010,n=n,W=lambda V:o.boyunW(V,y0-.02,y1),f0=f0,f1=f1); return g.kalin(.003,.004)
    def yanak(o,m,alt=.115,ofs=.013,f0=.92,f1=1.62): # yanak siperi
        g=None
        for s in(1,-1):
            H=o.H; t=lambda y:(y-H.a[1])/H.L; u=np.linspace(f0,f1,8); v=np.linspace(0,1,7); P=[]
            for q in v:
                for f in u: k=(f-(f0+f1)/2)/((f1-f0)/2); y=o.ky+.004-alt*q*(1-.35*max(0,k)*q); ff=f+.10*q*(1-k)*0; P.append(H.p(np.array(-ff*s if False else ff*s),np.array(t(y)),ofs+.004*q))
            P=np.array(P); 
            h=Ag(P,izgara(8,7),tek('head',len(P))*.75+tek('cene',len(P))*.25*0+tek('head',len(P))*.25,m); d=P-[0,0,o.z0]; d[:,1]=0
            if (h.nor()*d).sum()<0: h.F=h.F[:,::-1]
            h=h.yum(3,.5).kalin(.004,.006); g=h if g is None else g+h
        return g
    def kulah(o,m,m2,tk,yuk=.19,dal=.012,bant=.030,n=32,tepe=1,burun=1,per=18): # sivri tolga
        y=o.ky; A=.014; ax,az=o.ax+A,o.az+A; w=tek('head',1)[0]; th=max(o.tp-y,.10); pr=[(1.0,y),(1.0,y+.02),(.985,y+.05),(.93,y+.085),(.80,y+th*.86),(.60,y+th*1.10),(.38,y+th*1.30),(.18,y+th*1.46),(.055,y+th*1.58),(.0,y+th*1.62)]; g=o.torna(pr,m,ax,az,n,dal=dal); g=g.kalin(.004,.01)
        b=o.torna([(1.0,y-.012),(1.035,y-.010),(1.045,y+.006),(1.035,y+bant),(1.0,y+bant+.003)],m2,ax,az,n); g=g+b
        for k in range(per): f=2*math.pi*(k+.5)/per; p=np.array([math.sin(f)*ax*1.045,y+.010,o.z0+math.cos(f)*az*1.045]); g=g+perc(p,nz(np.array([math.sin(f)/ax,0,math.cos(f)/az])),.0062,w,tk)
        for k in range(8): # dilim çıtaları
            f=2*math.pi*k/8; q=np.array([[math.sin(f)*ax*(r*(1+dal)+.004),yy+.001,o.z0+math.cos(f)*az*(r*(1+dal)+.004)] for r,yy in pr[2:-1]]); d=np.array([math.sin(f),.25,math.cos(f)]); g=g+supur(q,[(-.0055,-.001),(-.003,.0032),(.003,.0032),(.0055,-.001)],np.tile(w,(len(q),1)),False,d,m2)
        if burun: p,d=o.P_(0,1,y); p=np.array([0,y,o.z0+az*1.03]); g=g+supur([p+[0,.012,.004],p+[0,-.02,.010],p+[0,-.048,.016],p+[0,-.066,.017]],[(-.010,0),(-.006,.005),(.006,.005),(.010,0),(.0,-.003)],np.tile(w,(4,1)),False,[0,.1,1],m2,olc=[1.15,.95,1.0,1.5])
        if tepe: yt=y+th*1.58; P=[(.16,yt-.02),(.20,yt-.008),(.12,yt+.004),(.07,yt+.03),(.09,yt+.04),(.05,yt+.05),(.02,yt+.095),(0,yt+.10)]; g=g+o.torna(P,tk,ax,az*ax/az,12)
        o.ty=y+th*1.60; return g
    def m1(o): # kurt börkü
        y=o.ky; ax,az=o.ax+.012,o.az+.014; th=o.tp-y; w=tek('head',1)[0]; pr=[(1.02,y-.016),(1.05,y+.02),(1.03,y+.06),(.93,y+th*.80),(.70,y+th*1.05),(.40,y+th*1.20),(.0,y+th*1.26)]; g=o.torna(pr,mal('kurt','#5f5a55','kurk',.95),ax,az,26); K=MI['kurt']; r=np.random.default_rng(3); n=1500; T=g; A=T.P[T.F]; ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1); i=r.choice(len(A),n,p=ar/ar.sum()); bc=r.dirichlet([1,1,1],n); P=(A[i]*bc[:,:,None]).sum(1); N=nzl(P-[0,o.ky-.01,o.z0]); yon=np.stack([P[:,0]*1.2,-.30-.4*S(y+th,y,P[:,1]),(P[:,2]-o.z0)*1.2-.45],1); g=g+tuyY(P,N,tek('head',n),.040,.0095,yon,K,.30,5)
        n=620; f=r.uniform(0,2*math.pi,n); yy=y+r.uniform(-.018,.030,n); P=np.stack([np.sin(f)*ax*1.05,yy,o.z0+np.cos(f)*az*1.05],1); N=nzl(np.stack([np.sin(f),0*f+.15,np.cos(f)],1)); g=g+tuyY(P,N,tek('head',n),.046,.010,np.tile([0,-.55,0],(n,1))+N*.2,mal('kurt_ak','#a39c92','kurk',.95),.35,6)
        for s in(1,-1): # kulaklar
            c=np.array([s*ax*.52,y+th*1.00,o.z0+az*.30]); V=[]; up=nz(np.array([s*.35,1,.05])); fr=nz(np.array([s*.35,-.1,1])); sd=np.cross(up,fr); 
            for t in np.linspace(0,1,5): rr=(1-t)**.8*.030+.001; V+=[c+up*t*.066+sd*math.cos(a)*rr+fr*math.sin(a)*rr*.45-fr*.010*(1-t)*0 for a in np.linspace(0,2*math.pi,8,endpoint=False)]
            q=Ag(V,izgara(8,5,True),np.tile(w,(40,1)),K); q.F=q.F if hacim(q)>0 else q.F[:,::-1]; g=g+q; nn=q.nor(); j=r.integers(0,40,150); g=g+tuyY(np.array(V)[j],nn[j],tek('head',150),.026,.006,np.tile(up,(150,1)),K,.22,7+s)
        # ense kürkü (kurt postu) ve yan kulaklıklar
        n=620; f=r.uniform(1.25,2*math.pi-1.25,n); t=r.uniform(0,1,n); rr=1.05+.22*t**1.3; P=np.stack([np.sin(f)*ax*rr,y-.012-.150*t,o.z0+np.cos(f)*az*rr-.012*t],1); N=nzl(np.stack([np.sin(f),0*f,np.cos(f)],1)); W=o.boyunW(P,y-.02,y-.17); alt=o.torna([(1.03+.20*q**1.3,y-.010-.150*q) for q in np.linspace(0,1,6)],K,ax,az,22,W=lambda V:o.boyunW(V,y-.02,y-.17),f0=1.25,f1=2*math.pi-1.25); return g+alt+tuyY(P,N,W,.046,.011,np.tile([0,-.9,0],(n,1)),K,.28,9)
    def m2(o): g=o.kulah(PUL,PIR,PIR)+o.yanak(PUL)+o.perde(o.ky+.002,o.ky-.175,MAIL); return g+o.percem([[0,o.ty+.045,o.z0],[0,o.ty+.075,o.z0-.02],[0,o.ty+.03,o.z0-.07],[0,o.ty-.05,o.z0-.115]],.010,.085,420,TUG,[0,-.8,-.5],W=None,en=.004)
    def yuzMaske(o,m,ofs=.010,seed=1): # demir yüz maskesi (yüz ağından)
        b=o.bd.b; mm=o.bd.m; F=np.array([[f[0][0],f[k][0],f[k+1][0]] for f in o.bd.bf for k in range(1,len(f)-1)]); c=mm[F].mean(1); gz=o.gz; ch=gz[1]-.115; k=(c[:,1]<o.ky+.012)&(c[:,1]>ch)&(c[:,2]>o.z0+.030)&(abs(c[:,0])<.085); P,F,W=ayikla(mm,F[k],o.bd.W); g=Ag(P,F,tek('head',len(P)),m)
        # yalnız dış yüzey: göz çukuru ve ağız içini düzle
        R=Yuz(P,W,[0,ch-.02,o.z0-.02],[0,o.ky+.02,o.z0-.02],[0,0,1],k=5,ust=.8); u=np.linspace(-1.22,1.22,27); v=np.linspace(0,1,24); q=[]
        for t in v:
            y=o.ky+.012+(ch-.004-o.ky-.012)*t
            for f in u: q.append(R.p(np.array(f*(1-.18*max(0,t-.6)/.4)),np.array((y-R.a[1])/R.L),ofs))
        g=Ag(np.array(q),izgara(27,24),tek('head',27*24),m); d=g.P-[0,0,o.z0]; d[:,1]=0
        if (g.nor()*d).sum()<0: g.F=g.F[:,::-1]
        g=g.yum(2,.5); x,y,z=g.P.T; s=-np.ones(len(x))*.05
        for sx in(1,-1): ex=sx*.0315; s=np.maximum(s,.0105-np.hypot((x-ex)*.50,(y-gz[1]+.001+sx*(x-ex)*-.18)))
        s=np.maximum(s,.0032-np.maximum(abs(y-(gz[1]-.074)),(abs(x)-.022)*.6)); g=g.at(s); g=g.kalin(.004,.007); w=tek('head',1)[0]
        # kaş, burun ve bıyık kabartması
        for sx in(1,-1):
            L=[R.p(np.array(a*sx),np.array((gz[1]+yy-R.a[1])/R.L),ofs+.001) for a,yy in((.10,.018),(.25,.026),(.42,.027),(.62,.018),(.78,.004))]; g=g+supur(egri(L,9),[(-.0045,0),(0,.0055),(.0045,0)],np.tile(w,(9,1)),False,[0,.1,1],PIR); L=[R.p(np.array(a*sx),np.array((gz[1]+yy-R.a[1])/R.L),ofs+.002) for a,yy in((.03,-.055),(.18,-.053),(.34,-.062),(.46,-.082),(.50,-.100))]; g=g+supur(egri(L,10),[(-.0065,0),(0,.0065),(.0065,0)],np.tile(w,(10,1)),False,[0,.1,1],PIR,olc=np.linspace(1.3,.35,10))
        return g
    def m3(o): g=o.kulah(PUL2,PIR,PIR,burun=0)+o.yuzMaske(mal('maske','#a7a49c','cizik',.34,1.))+o.perde(o.ky+.002,o.ky-.185,MAIL); return g+o.percem([[0,o.ty+.045,o.z0],[0,o.ty+.085,o.z0-.02],[0,o.ty+.04,o.z0-.08],[0,o.ty-.08,o.z0-.13]],.012,.10,460,BOY,[0,-.8,-.5],en=.0042)
    def m4(o): # ayaz miğferi: kürk kenar, mavi çelik, buz sorgucu
        g=o.kulah(AYZ,AYZ2,GUM,dal=.020)+o.yanak(AYZ2,.125)+o.perde(o.ky+.002,o.ky-.165,MAIL); r=np.random.default_rng(8); n=760; ax,az=o.ax+.016,o.az+.016; f=r.uniform(0,2*math.pi,n); P=np.stack([np.sin(f)*ax*1.03,o.ky-.006+r.uniform(-.010,.012,n),o.z0+np.cos(f)*az*1.03],1); N=nzl(np.stack([np.sin(f),0*f+.1,np.cos(f)],1)); g=g+tuyY(P,N,tek('head',n),.034,.009,np.tile([0,-.35,0],(n,1))+N*.4,KURKA,.38,3); w=tek('head',1)[0]
        for k,(h,x) in enumerate(((.10,0),(.075,.030),(.075,-.030),(.05,.055),(.05,-.055))): # alında buz dikenleri
            f=x/ax; p=np.array([math.sin(f)*ax*1.04,o.ky+.024,o.z0+math.cos(f)*az*1.04]); d=nz(np.array([x*3,1,.28])); s_=nz(np.cross(d,[0,0,1])); q=np.cross(d,s_); V=[p+s_*.0085,p+q*.0085,p-s_*.0085,p-q*.0085,p+d*h]; g=g+kir(Ag(V,[[0,1,4],[1,2,4],[2,3,4],[3,0,4]],np.tile(w,(5,1)),mal('buz','#a9dcf2','duz',.08,0,0,.35)),20)
        return g+o.percem([[0,o.ty+.045,o.z0],[0,o.ty+.09,o.z0-.02],[0,o.ty+.05,o.z0-.09],[0,o.ty-.08,o.z0-.15]],.013,.11,520,mal('mavitug','#2c6fa8','kurk',.7),[0,-.8,-.5],en=.0042)
    def m5(o): # kor miğferi: boynuzlar, kor yarıkları
        g=o.kulah(KORC,KORC,mal('koyudemir','#4a4244','dovme',.4,1.),dal=.022,tepe=0)+o.yanak(KORC,.135)+o.perde(o.ky+.002,o.ky-.165,mal('karazincir','#3b3a3c','zincir',.45,1.)); w=tek('head',1)[0]; ax,az=o.ax+.014,o.az+.014
        for s in(1,-1):
            L=egri([[s*ax*.92,o.ky+.045,o.z0+.01],[s*(ax+.045),o.ky+.060,o.z0+.02],[s*(ax+.085),o.ky+.105,o.z0+.035],[s*(ax+.080),o.ky+.170,o.z0+.055],[s*(ax+.050),o.ky+.215,o.z0+.075]],16); a=np.linspace(0,2*math.pi,8,endpoint=False); g=g+supur(L,[(math.cos(t)*.021,math.sin(t)*.021) for t in a],np.tile(w,(16,1)),False,[0,0,1],BOY,olc=np.linspace(1,.12,16)*(1+.06*np.sin(np.arange(16)*2.6))); g=g+supur(L[:2]+[[0,0,0],[s*.006,.001,0]],[(math.cos(t)*.025,math.sin(t)*.025) for t in a],np.tile(w,(2,1)),False,[0,0,1],MI['koyudemir'])
        th=o.tp-o.ky; pr=[(1.0,o.ky+.032),(.97,o.ky+.06),(.93,o.ky+.085),(.80,o.ky+th*.86),(.60,o.ky+th*1.10),(.38,o.ky+th*1.30)]
        for f in(0,.40,-.40): q=np.array([[math.sin(f)*ax*(r*1.02+.001),y,o.z0+math.cos(f)*az*(r*1.02+.001)] for r,y in pr[:5 if f==0 else 4]]); g=g+supur(q,[(-.0032,-.002),(0,.0032),(.0032,-.002)],np.tile(w,(len(q),1)),False,[math.sin(f),.2,math.cos(f)],KORI,olc=np.linspace(1.2,.4,len(q)))
        return g
    def pece(o,m): # haydut yüz örtüsü (burundan göğse)
        R=o.H; u=np.linspace(-math.pi,math.pi,30,endpoint=False); g=[]; y0=o.gz[1]-.022; W=[]
        L=[]
        for t in np.linspace(0,1,9):
            y=y0-.170*t
            for f in u: on=math.cos(f); yy=y-(.0 if on>0 else .012*(1-t))+.010*max(0,-on)*(1-t); r=o.ax*.96+.012; p=R.p(np.array(f),np.array((max(yy,R.a[1]+.012)-R.a[1])/R.L),.0085+.004*math.sin(f*7+t*9)*t); p[1]=yy; k=max(0,t-.55)/.45; d=np.array([math.sin(f),0,math.cos(f)]); p=p+d*(.030*k)*(1.3 if on>0 else .6); L.append(p)
        P=np.array(L); g=Ag(P,izgara(30,9,True),o.boyunW(P,y0-.07,y0-.17),m); d=P-[0,0,o.z0]; d[:,1]=0
        if (g.nor()*d).sum()<0: g.F=g.F[:,::-1]
        return g.yum(3,.5).kalin(.003,.005)
    def ayazZirh(o): # z4: örgü gömlek + ayna levhalar + buz omuzluk + ak kürk
        G=o.G; u=o.ust_; g=o.kabukGovde(.0060,kol=2.,on=1.44,arka=1.53,m=MAIL,kal=.003,yum=4) if False else None; g=Ag(u.P,u.F,u.W,MAIL); g.r=u.r; g=o.kes_(g,lambda r:r['kw']-.10); b=o.by; r=g.r; g=g.yum(3,.5).kay(.0045).kalin(.003,.006); w=None
        def ayna(p,n,R,m,m2,W,ic=1): # yuvarlak ayna levha
            n=nz(n); a=nz(np.cross([0,1,0],n)); c=np.cross(n,a); V=[];hv=((0,.020),(.35,.018),(.70,.011),(.80,.010),(.86,.014),(.96,.012),(1.0,.004),(1.0,-.002)); 
            for q,h in hv: V+=[p+(a*math.cos(t)+c*math.sin(t))*R*q+n*h for t in np.linspace(0,2*math.pi,24,endpoint=False)]
            h=Ag(np.array(V),izgara(24,len(hv),True),np.tile(W,(len(V),1)),m); h.F=h.F if (h.nor()@n).sum()>0 else h.F[:,::-1]; fm=h.P[h.F].mean(1)-p; rr=np.linalg.norm(fm-(fm@n)[:,None]*n,axis=1)/R; h.m=np.where(rr>.76,m2,m); o_=h
            for t in np.linspace(0,2*math.pi,10,endpoint=False): o_=o_+perc(p+(a*math.cos(t)+c*math.sin(t))*R*.90+n*.013,n,.0060,W,GUM)
            if ic: o_=o_+perc(p+n*.020,n,.016,W,BUZ,.7)
            return o_
        on,_,_,n1=G.cer(0,.46,.012); ar,_,_,n2=G.cer(math.pi,.52,.012); g=g+ayna(on,n1+[0,.02,0],.118,AYZ,AYZ2,G.w(on))+ayna(ar,n2,.125,AYZ,AYZ2,G.w(ar))
        for s in(1,-1): p,_,_,n=G.cer(s*1.45,.30,.010); g=g+ayna(p,n,.070,AYZ,AYZ2,G.w(p),0)
        for f in(.55,-.55,2.55,-2.55): # askı kayışları
            q=np.array([G.p(np.array(f*(1-.15*t)),np.array(.62+.34*t),.012) for t in np.linspace(0,1,6)]); g=g+supur(q,[(-.013,0),(-.013,.004),(.013,.004),(.013,0)],np.stack([G.w(x) for x in q]),False,q-[0,0,G.a[2]]-np.array([0,1,0])*q[:,1:2],DER2)
        for f in np.linspace(-math.pi,math.pi,14,endpoint=False): p=G.p(np.array(f+.2),np.array(.10),.012); 
        for s in 'lr': # üç katlı levha omuzluk
            Y=o.kolY(s)[0]
            for k in range(3): q=Y.kabuk(-1.42+.06*k,1.42-.06*k,-.22+k*.17,.07+k*.17,.021-.004*k,17,6,AYZ if k%2==0 else AYZ2,.0045,2,ek=lambda U,V_:.010*np.cos(U*1.05)); g=g+q
            for k in range(3):
                for th in(-1.1,1.1): p,_,_,n=Y.cer(th,.02+k*.17,.030-.004*k); g=g+perc(p,n,.0065,Y.w(p),GUM)
        g=g+o.etekPul(AYZ,DER2,GUM,3,.040,.060); return g+o.yakaKurk(KURKA,1500,.058,gen=.105,seed=6)
    def korZirh(o): # z5: kara levhalar, aralarından kor ışığı
        G=o.G; g=o.kabukGovde(.0050,kol=.20,on=1.455,arka=1.505,m=KORI,kal=.003); kd=cKDTree(o.ust_.P); kl=o.ust_.r['kol']; b=o.by; KD=mal('koyudemir','#4a4244','dovme',.4,1.)
        def sec(th,t): p=G.p(np.array(th),np.array(t),.004); i=kd.query(p)[1]; y=p[1]/b; x=abs(p[0]); on=abs(th)<1.45; ust=(1.436+max(0,x-.045)*2.3) if on else (1.49+max(0,x-.05)*1.3); return kl[i]<.165 and y<ust-.002 and p[1]>o.k+.030
        g=g+pullar(G,-math.pi,math.pi,.115,.97,19,7,.0545,.092,KORC,.0068,.0052,kay=.5,egim=.10,uc=.35,bag=None,sec=sec)
        # göğüs levhası + kor damga
        q=G.kabuk(-.62,.62,.50,.80,.020,13,8,KORC,.006,2,ek=lambda U,V_:.012*np.cos(U*1.6)); g=g+q; w=G.w(G.p(np.array(0.),np.array(.6)))
        for a_,b_ in(((-.30,.76),(0.,.55)),((.30,.76),(0.,.55)),((-.16,.75),(0.,.64)),((.16,.75),(0.,.64))): p=[G.p(np.array(a_[0]+(b_[0]-a_[0])*t),np.array(a_[1]+(b_[1]-a_[1])*t),.033+.004*math.cos((a_[0]+(b_[0]-a_[0])*t)*1.6)) for t in np.linspace(0,1,5)]; g=g+supur(p,[(-.0035,-.002),(0,.0032),(.0035,-.002)],np.tile(w,(5,1)),False,[0,0,1],KORI,olc=[.3,.9,1.1,1.1,.9])
        for s in 'lr': # dikenli omuzluk
            Y=o.kolY(s)[0]; g=g+Y.kabuk(-1.5,1.5,-.16,.52,.0075,15,7,KORI,.003,1)
            for k in range(3): g=g+Y.kabuk(-1.5+.05*k,1.5-.05*k,-.26+k*.215,.02+k*.215,.026-.0045*k,17,6,KORC,.006,2,ek=lambda U,V_:.014*np.cos(U*1.05))
            for k,th,h in((0,0,.105),(0,.62,.075),(0,-.62,.075),(1,.0,.070),(1,.5,.05),(1,-.5,.05)):
                p,a,b2,n=Y.cer(th,-.06+k*.215,.036-.004*k); W=Y.w(p); d=nz(n*.9+[0,.42,0]); L=egri([p-n*.006,p+d*h*.5,p+d*h+np.array([0,.022,0])],7); t=np.linspace(0,2*math.pi,6,endpoint=False); g=g+supur(L,[(math.cos(x)*.014,math.sin(x)*.014) for x in t],np.tile(W,(7,1)),False,a,KD,olc=np.linspace(1,.06,7))
        return g+o.etekPul(KORC,KORI,KD,3,.052,.074)
