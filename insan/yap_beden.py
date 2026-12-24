# yap_beden.py: iki beden için bütün giysi parçaları -> dag/assets/insan_e.json, insan_k.json
import sys,time; t0=time.time(); from tolga import *; from yuz import yazL
CK='/home/claude/oyun/dag/assets/'; KL=sys.argv[2] if len(sys.argv)>2 else CK; T=lambda a:print(a,round(time.time()-t0,1),flush=True)
E=dict(kas=.72,kilo=.5,boy=.58,oran=.65); KD=dict(cins='female',kas=.42,kilo=.50,boy=.50,oran=.75)
def paket(g,L,isk):
    km=np.zeros(len(g.P),int); [km.__setitem__(g.F[:,j],g.m) for j in range(3)]; e=np.zeros(len(g.P)); C=np.stack([np.clip(g.a*255,0,255),e,km],1).astype(np.uint8); q=dict(P=g.P,N=g.nor(),I=L[0],C=C); q['si'],q['sw']=agir(g.W,g.P,isk); return q
def yazBeden(yol,d,R,B,JEek={}):
    isk=d.bd.isk; P=[]
    for a,q in R.items():
        b=B.get(a,(3000,1000,300)); L=[]; F=q.F
        for i,h in enumerate(b): L.append(incelt(q,h,hata=(.03,.08,.2)[i],w=(.35,.3,.2)[i]) if h<len(F) else F)
        P.append((a,paket(q,L,isk),L)); print(' ',a,len(F),[len(l) for l in L])
    yazL(yol,P,dict(MAL=MAL,tur=dict(oran=round(float(isk['oran']),5),J={k:isk['J'][k].round(5).tolist() for k in sirali},T={k:isk['T'][k].round(5).tolist() for k in sirali},R={k:isk['R'][k].round(6).tolist() for k in sirali},JE={k:v.round(5).tolist() for k,v in d.etekJ().items()}),JEek={a:{k:v.round(5).tolist() for k,v in j.items()} for a,j in JEek.items()}))
def cubuk(a,b,r,W,m,n=6): a,b=np.asarray(a,float),np.asarray(b,float); t=np.linspace(0,2*math.pi,n,endpoint=False); return supur([a,(a+b)/2,b],[(math.cos(x)*r,math.sin(x)*r) for x in t],np.tile(W,(3,1)),False,[.3,.2,1],m)
class Terzi(Tolga):
    def temel(o): # kahraman kaftanı
        k=o.kaftan(); u=o.uz; et=o.et; i=o.ickap(); s=o.salvar(); s.m[:]=SALV; c=o.cizme(); o.E_=kap_yuzey(o.et_,c=o.mer(o.k)); o.E=lambda f,y:float(o.E_(f if f<=math.pi else f-2*math.pi,y)); g=o.kemer_(o.ust_,ekr=o.E); o.govdeY(); o.basOlc(); return u,i,et,s,c,g
    def muska(o): # kam: kemik, ayna ve tüylü boyunluk
        G=o.G; g=None; r=np.random.default_rng(11)
        for (t0_,sark,m,n,rr) in((.93,.20,KEM2,17,.0075),(.93,.31,mal('boncuk','#2f7f93','duz',.3),23,.0058)):
            q=[]; 
            for u in np.linspace(-1,1,n): f=u*1.02; t=t0_-sark*(1-abs(u)**2.1); q.append((f,t))
            ip=np.array([G.p(np.array(f),np.array(t),.013) for f,t in q]); W=np.stack([G.w(p) for p in ip]); h=supur(ip,[(-.0014,0),(0,.0016),(.0014,0)],W,False,[0,.2,1],IP); g=h if g is None else g+h
            for k,(f,t) in enumerate(q[1:-1]): p=ip[k+1]; d=nz(ip[min(k+2,n-1)]-ip[k]); g=g+cubuk(p-d*rr*.9,p+d*rr*.9,rr*.72,W[k+1],m)
            p=ip[n//2]; w=W[n//2]; nn=nz(G.cer(0,q[n//2][1],.013)[3])
            if m==KEM2: # bronz ayna
                V=[];a=np.array([1.,0,0]); c=nz(np.cross(nn,a)); hv=((0,.006),(.6,.005),(.8,.004),(.88,.007),(1,.005),(1,-.001)); 
                for q_,hh in hv: V+=[p-c*0+np.array([0,-.042,0])+(a*math.cos(x)+c*math.sin(x))*.036*q_+nn*(hh+.004) for x in np.linspace(0,2*math.pi,18,endpoint=False)]
                z=Ag(np.array(V),izgara(18,6,True),np.tile(w,(len(V),1)),PIR); z.F=z.F if (z.nor()@nn).sum()>0 else z.F[:,::-1]; g=g+z
            else:
                for x,l,mm in((-.030,.075,mal('tuy_ak','#d8d2c4','kurk',.8)),(-.012,.095,mal('tuy_koyu','#3a2c22','kurk',.8)),(.012,.090,MI['tuy_koyu']),(.030,.075,MI['tuy_ak'])): b=p+np.array([x,-.006,.006]); L=[b,b+np.array([x*.2,-l*.5,.006]),b+np.array([x*.5,-l,.002])]; g=g+supur(egri(L,6),[(-.0075,0),(0,.0016),(.0075,0),(0,-.0012)],np.tile(w,(6,1)),False,[0,.1,1],mm,olc=[.25,.85,1.05,1.0,.75,.12])
        return g
    def cuppe(o): # kam cüppesi: bol kollu, bileğe kadar
        C1=mal('cuppe','#33414f','kaba',.95,0,1); C2=mal('cuppe_serit','#8f6b3a','brokar',.75); k=o.kaftan(uc=.20,flare=.20,yv=1.42,yun=C1,ser=C2,bol=1.35,kolbol=2.6,uzun=1.03,agiz=.026,ek=dict(nv=46,adim=520)); i=o.ickap(yv=1.42); s=o.salvar(dar=1); s.m[:]=SALV; c=o.cizme(); E_=kap_yuzey(o.et_,c=o.mer(o.k)); o.E=lambda f,y:float(E_(f if f<=math.pi else f-2*math.pi,y)); g=o.kemer_(o.ust_,gen=.075,kal=.007,mt=mal('kusak','#7b2f22','kaba',.92),plaka_=0,sarkit=0,kese=1,bicak=0,ofs=.003); JE=o.etekJ(uc=.22)
        # kuşak uçları
        for f,L_ in((.35,.34),(.47,.28)):
            q=[];wl=[]; d=np.array([math.sin(f),0,math.cos(f)])
            for t in np.linspace(0,1,8): y=o.k-.02-L_*t; q.append(np.array([0,y,o.mer(o.k)])+d*(max(o.E(f,y),o.kR(f))+.010)); wl.append(o.etekW(np.zeros((1,3)),np.array([f]),np.array([y]),np.array([1.]))[0])
            g=g+supur(q,[(-.026,0),(-.012,.004),(.010,.002),(.026,.004),(.026,0),(0,-.002)],np.array(wl),False,d,MI['kusak'],olc=[.55,.8,.95,1,1,1,1.02,1.04])
        return k+i+s+c+g,JE
    def sade(o,uc=.66,flare=.085,m=None,ser=0,yv=1.475,ip=1,**k): # köylü mintanı
        M_=mal('mintan','#6f6350','kece',.95,0,1) if m is None else m; q=o.kaftan(uc=uc,flare=flare,yun=M_,ser=mal('mintan_serit','#3f2c20','deri',.8),serit=ser,yv=yv,ek=dict(nv=22,adim=300,ortu=.05,kal=.014),**k); i=o.ickap(yv=yv); s=o.salvar(bol=1.15,dar=1); s.m[:]=mal('koylu_salvar','#4c4335','kaba',.95); c=o.cizme(mal('koylu_cizme','#3b2a1d','deri2',.75)); E_=kap_yuzey(o.et_,c=o.mer(o.k)); o.E=lambda f,y:float(E_(f if f<=math.pi else f-2*math.pi,y)); g=o.kemer_(o.ust_,gen=.060,kal=.006,mt=mal('koylu_kusak','#5d2a20','kaba',.95),plaka_=0,sarkit=0,kese=1,bicak=1,ofs=.002); o.govdeY(); return q+i+s+c+g
    def yelek(o,m,m2,ac=.030,kurk=0): # önü açık yelek
        u=o.ust_; g=o.kabukGovde(.0075,kol=.24,on=1.50,arka=1.535,m=m,kal=.004,yum=8) if False else None; g=Ag(u.P,u.F,u.W,m); g.r=u.r; g=o.kes_(g,lambda r:r['kol']-.24); b=o.by; g=o.kes_(g,lambda r:(lambda x,y,z:np.where(abs(x)<.17,np.where(z>.02,y-(1.50+np.maximum(0,abs(x)-.045)*1.6),y-(1.535+np.maximum(0,abs(x)-.05)*1.0)),-.05))(r['P'][:,0],r['P'][:,1]/b,r['P'][:,2])); g=o.kes_(g,lambda r:np.where(r['P'][:,2]>.02,ac+.045*S(1.2*b,1.5*b,r['P'][:,1])-abs(r['P'][:,0]),-.05)); r=g.r; h=g.yum(7,.5).kay(.0125); h.r=r; y=o.kes_(h,lambda r:np.maximum(np.where(r['P'][:,2]>.02,ac+.045*S(1.2*b,1.5*b,r['P'][:,1])+.016-abs(r['P'][:,0]),-.05),(r['kol']-.17)*.16),boya=m2); return y.kalin(.004,.010)
    def kece_kulah(o,m,yuk=.12): # keçe takke
        y=o.ky+.010; ax,az=o.ax+.008,o.az+.008; th=o.tp-y; return o.torna([(1.0,y-.004),(1.02,y+.004),(1.01,y+.03),(.96,y+.055),(.82,y+th*.84),(.55,y+th*1.05),(.25,y+th*1.14),(0,y+th*1.16)],m,ax,az,24).kalin(.004,.008)
    def bork(o,m,mk): # keçe börk: kürk kenarlı, sivri
        y=o.ky+.012; ax,az=o.ax+.012,o.az+.012; th=o.tp-y; g=o.torna([(1.0,y),(1.02,y+.03),(.98,y+.06),(.86,y+th*.86),(.62,y+th*1.12),(.36,y+th*1.38),(.14,y+th*1.56),(0,y+th*1.62)],m,ax,az,24,dal=.012,dn=4); r=np.random.default_rng(4); n=620; f=r.uniform(0,2*math.pi,n); yy=y+r.uniform(-.004,.036,n); P=np.stack([np.sin(f)*ax*1.04,yy,o.z0+np.cos(f)*az*1.04],1); N=nzl(np.stack([np.sin(f),0*f+.12,np.cos(f)],1)); b=o.torna([(1.01,y-.008),(1.05,y),(1.06,y+.02),(1.03,y+.040)],mk,ax,az,24); return g+b+tuyY(P,N,tek('head',n),.030,.0085,np.tile([0,-.35,0],(n,1))+N*.4,mk,.42,5)
    def sarik(o,m): # sarık: üst üste dolanan kumaş
        y=o.ky+.016; ax,az=o.ax+.010,o.az+.010; g=o.torna([(1.0,y),(1.0,y+.03),(.97,y+.06),(.84,y+.09),(.55,y+.112),(.25,y+.122),(0,y+.125)],mal('sarik_ic','#6a2a20','kece',.9),ax,az,24); r=np.random.default_rng(2)
        for k in range(7):
            n=40; f=np.linspace(0,2*math.pi,n,endpoint=False); eg=(.018 if k%2 else -.018)*(1+.3*k/7); yy=y+.004+.0085*k+eg*np.cos(f+k*.9); R=1.035+.055*math.sin(math.pi*(k+.6)/8)-.10*max(0,k-4)/3; P=np.stack([np.sin(f)*ax*R,yy,o.z0+np.cos(f)*az*R],1); d=nzl(np.stack([np.sin(f),0*f+(.5*(k/7)-.1),np.cos(f)],1)); t=np.linspace(0,2*math.pi,7,endpoint=False); g=g+supur(P,[(math.cos(x)*.019,math.sin(x)*.0125) for x in t],np.tile(tek('head',1),(n,1)),True,d,m,olc=1+.10*np.sin(f*5+k*2))
        return g
    def kapson(o,m): # başlık (omuza inen kukuleta)
        return o.ortu(m,ac=(.086,.118),ofs=.020,sivri=.030,alt=1.40)
    def ortu(o,m,ac=(.066,.100),ofs=.013,sivri=0,alt=1.42,mk=None): # başörtüsü/kukuleta: baştan omuza
        R=o.H; b=o.by; nu,nv=52,30; u=np.linspace(-math.pi,math.pi,nu,endpoint=False); L=[]; ytop=o.tp+ofs; yb=alt*b; cen=np.array([0,0,o.z0]); G=o.G
        for j in range(nv):
            t=j/(nv-1)
            for f in u:
                if t<.30: q=t/.30; a=q*math.pi/2; y=ytop-(ytop-(o.ky+.02))*(1-math.cos(a)); rr=math.sin(a); r=float(R.r(np.array(f),np.array((o.ky+.02-R.a[1])/R.L)))+ofs; d=np.array([math.sin(f),0,math.cos(f)]); p=np.array([0,y,o.z0])+d*r*rr; p[2]-=sivri*(1-rr)*0+sivri*max(0,-math.cos(f))*rr*(1-q)
                else:
                    q=(t-.30)/.70; y=(o.ky+.02)+(yb-(o.ky+.02))*q; d=np.array([math.sin(f),0,math.cos(f)]); yh=max(y,o.J['neck_01'][1]+.045); r=float(R.r(np.array(f),np.array((yh-R.a[1])/R.L)))+ofs; on=max(0,math.cos(f)); r=max(r,(o.az if abs(math.cos(f))>.7 else o.ax)*(.86 if q<.75 else .8)); w=float(S(.34,1.,q)); sh=.155+.020*abs(math.sin(f)) if True else 0; r=r*(1-w)+(.142+.090*abs(math.sin(f))**1.4)*w; r+=.0035*math.sin(f*9+q*5)*float(S(.2,.8,q)); p=np.array([0,y,o.z0*(1-w)+o.mer(o.k)*w*.6])+d*r
                L.append(p)
        P=np.array(L); F=izgara(nu,nv,True); g=Ag(P,F,np.zeros((len(P),NK)),m); d=P-[0,o.ky-.05,o.z0]
        if (g.nor()*d).sum()<0: g.F=g.F[:,::-1]
        g=g.yum(3,.5); X=benzet(o.bd,g.P,g.F,(g.P,np.full(len(g.P),1.02)),S(ytop-.01,ytop-.05,g.P[:,1])+.02,kal=np.maximum(max(.007,ofs*.65),.026*S(1.60*b,1.50*b,g.P[:,1])),adim=90,iter=12,dt=1/200,bk=.10,sk=.3,surt=.6,g=-6); g.P=X; y=X[:,1]; kk=S(o.J['neck_01'][1]+.05,o.J['neck_01'][1]-.06,y)[:,None]; g.W=tek('head',len(X))*(1-kk)+(tek('neck_01',len(X))*.30+tek('spine_03',len(X))*.70)*kk
        cy=o.gz[1]-.012; s=np.where(X[:,2]>o.z0-.01,1-np.hypot(X[:,0]/ac[0],np.where(X[:,1]>cy,(X[:,1]-cy)/(ac[1]*.72),(X[:,1]-cy)/ac[1])),-.5)*.08; g=g.at(s); return g.kalin(.004,.010)
    def onluk(o,m,ust=1,uc=.44): # önlük (demirci / kadın)
        E=o.E; c=o.mer(o.k); f=np.linspace(-.80,.80,15); ys=np.linspace(o.k+.012,uc,16); R=np.array([[max(E(a,y),o.kR(a))+.007 for a in f] for y in ys]); R=np.maximum.accumulate(R,0); U,Y=np.meshgrid(f,ys); P=np.stack([np.sin(U)*R,Y,c+np.cos(U)*R],-1).reshape(-1,3); W=o.etekW(P,U.ravel(),Y.ravel(),np.where(U.ravel()>=0,1.,-1.)); 
        k=np.abs(U.ravel())<.22; mid=.5+.5*np.sin(np.clip(U.ravel()/.22,-1,1)*math.pi/2); W2=o.etekW(P,np.abs(U.ravel()),Y.ravel(),np.ones(U.size)); W3=o.etekW(P,-np.abs(U.ravel()),Y.ravel(),-np.ones(U.size)); W[k]=(W2*mid[:,None]+W3*(1-mid)[:,None])[k]; g=Ag(P,izgara(15,16),W,m); d=P-[0,0,c]; d[:,1]=0
        if (g.nor()*d).sum()<0: g.F=g.F[:,::-1]
        g=g.yum(2,.5).kalin(.004,.008)
        if ust:
            G=o.G; q=G.kabuk(-.62,.62,.03,.66,.011,13,10,m,.004,2); g=g+q
            for s in(1,-1): q=np.array([G.p(np.array(s*(.52-.05*t)),np.array(.64+.33*t),.013) for t in np.linspace(0,1,6)]); g=g+supur(q,[(-.010,0),(-.010,.003),(.010,.003),(.010,0)],np.stack([G.w(x) for x in q]),False,q-[0,0,G.a[2]]-np.array([0,1,0])*q[:,1:2],DER2)
        return g
def golge(q,engel,guc=.85,n=28,L=.28): return aopis(q,engel,n=n,L=L,guc=guc)
def erkek():
    d=Terzi(mh.govde(**E)); T('beden'); u,i,et,s,c,g=d.temel(); T('kaftan'); tm=u+i+et+s+c+g; R={}; JE={}
    tam=golge(tm,()); n1=len(u.P)+len(i.P); A=tam; k=np.arange(len(A.F)); ui=A.F.max(1)<n1; R['ust']=A.sec(ui); R['alt']=A.sec(~ui); 
    u4=d.kes_(d.ust_,lambda r:.055-r['kw']); u4=u4.kalin(.003,.006)+i; R['ust4']=golge(u4,[tm]); T('ao')
    zz=dict(z2=d.deriZirh(),z3=d.pulZirh(),z4=d.ayazZirh(),z5=d.korZirh()); T('zırh')
    for a,q in zz.items(): R[a]=golge(q,[tm]) if a!='z4' else golge(q,[et+s+g])
    R['b1']=golge(d.bilek(),[u]); R['b3']=golge(d.bilek(levha=1),[u]); R['b4']=golge(d.bilek(DER2,DER2,1,AYZ),[u]); R['b5']=golge(d.bilek(DER2,DER2,1,KORC),[u]); R['kurkomuz']=golge(d.yakaKurk(KURK,1100,.052,gen=.085),[u],.6); T('omuz')
    d.ky+=.008
    for q in('m1','m2','m3','m4','m5'): R[q]=golge(getattr(d,q)(),[u],.8,24,.12)
    R['muska']=golge(d.muska(),[u],.6); T('tolga')
    d.ky-=.008; R['pece']=golge(d.pece(mal('pece','#2b2a2c','keten',.9)),[]); R['takke']=golge(d.kece_kulah(mal('takke','#5a4a38','kece',.95)),[]); R['bork']=golge(d.bork(mal('bork','#7a2f22','kece',.95),mal('bork_kurk','#6e5a45','kurk',.95)),[],.7); R['sarik']=golge(d.sarik(mal('sarik','#c9bfa6','keten',.92)),[]); R['kapson']=golge(d.kapson(mal('kapson','#3a3f35','kece',.95)),[u],.8); T('başlık')
    c_,j=d.cuppe(); R['cuppe']=golge(c_,()); JE['cuppe']=j; T('cüppe')
    t=d.sade(); R['tunik']=golge(t,()); R['yelek']=golge(d.yelek(mal('yelek','#5b4a36','deri3',.85),mal('yelek_kenar','#8d7a5c','kurk',.95)),[t]); R['onluk']=golge(d.onluk(mal('onluk','#5a3d28','deri2',.75)),[t]); T('köylü')
    B=dict(ust=(6500,2100,700),alt=(9500,3000,900),ust4=(4200,1400,450),z2=(9500,3000,900),z3=(15000,4600,1300),z4=(16000,4800,1300),z5=(14000,4300,1200),b1=(2200,700,220),b3=(2400,800,240),b4=(2400,800,240),b5=(2400,800,240),kurkomuz=(3300,1300,420),m1=(6500,2200,700),m2=(4200,1300,400),m3=(5200,1600,480),m4=(5200,1700,500),m5=(3400,1200,380),muska=(3000,900,220),pece=(840,360,140),takke=(700,300,120),bork=(2500,900,300),sarik=(1500,600,220),kapson=(1500,600,220),cuppe=(11000,3400,1000),tunik=(9000,2900,850),yelek=(2000,700,240),onluk=(1000,420,150)); yazBeden(KL+'insan_e.json',d,R,B,JE); T('yazıldı')
def kadin():
    d=Terzi(mh.govde(**KD),kemer=1.045); T('beden k'); M1=mal('elbise','#7a3b36','kaba',.95,0,1); M2=mal('elbise_serit','#c4a15a','brokar',.7); R={}; JE={}
    k=d.kaftan(uc=.10,flare=.20,yv=1.43,yun=M1,ser=M2,ger=1.02,ek=dict(nv=46,adim=520,on_acik=1,ortu=.09)); i=d.ickap(yv=1.43); s=d.salvar(dar=1); s.m[:]=mal('kadin_salvar','#8b7a5e','keten',.95); c=d.cizme(mal('kadin_cizme','#4a2f22','deri2',.7)); E_=kap_yuzey(d.et_,c=d.mer(d.k)); d.E=lambda f,y:float(E_(f if f<=math.pi else f-2*math.pi,y)); g=d.kemer_(d.ust_,gen=.055,kal=.005,mt=mal('kadin_kusak','#2f4a5a','brokar',.85),plaka_=0,sarkit=0,kese=0,bicak=0,ofs=.002); d.govdeY(); d.basOlc(); T('elbise'); el=k+i+s+c+g; R['elbise']=golge(el,())
    R['cepken']=golge(d.yelek(mal('cepken','#3d2a4a','kece',.9),mal('cepken_kenar','#c9a04c','brokar',.6),ac=.035),[el]); R['onluk']=golge(d.onluk(mal('onluk_k','#b9a888','keten',.95),0,.30),[el]); R['ortu']=golge(d.ortu(mal('ortu','#b8ab90','keten',.95)),[k],.8); JE['elbise']=d.etekJ(uc=.14); B=dict(elbise=(11000,3400,1000),cepken=(2000,700,240),onluk=(1000,420,150),ortu=(1500,600,220)); yazBeden(KL+'insan_k.json',d,R,B,JE); T('yazıldı k')
if __name__=='__main__':
    w=sys.argv[1] if len(sys.argv)>1 else 'ek'
    if 'e' in w: erkek()
    if 'k' in w: MAL.clear() if 'e' not in w else None; kadin()
