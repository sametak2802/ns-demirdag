# kiyafet.py: kaftan, etek, şalvar, çizme, kemer
import sys; sys.path.insert(0,'/home/claude/oyun/insan'); from ag import *; import glob
def pol(x,y,L): # noktaların (x,y) çoklu çizgiye uzaklığı
    d=np.full(len(x),9.); 
    for (ax,ay),(bx,by) in zip(L[:-1],L[1:]): vx,vy=bx-ax,by-ay; t=np.clip(((x-ax)*vx+(y-ay)*vy)/(vx*vx+vy*vy),0,1); d=np.minimum(d,np.hypot(x-ax-t*vx,y-ay-t*vy))
    return d
class Dik: # bir beden için dikim masası
    def __init__(o,V,kemer=1.06): o.bd=Beden(V); o.J=o.bd.J; o.k=kemer; o.by=o.J['neck_01'][1]/1.555
    def ust(o,bol=1.0,kolbol=1.0,uzun=1.05,ger=1.03,yv=1.44,adim=300,seed=3,kolson=.985,agiz=0): # benzetilmiş gövde+kol (kesilmemiş)
        bd,J,b,k=o.bd,o.J,o.by,o.k; F=tayt(bd,lambda c,F:((c[:,1]>k-.06)|(abs(c[:,0])>.34))&(c[:,1]<1.60*b)); P,F,W=ayikla(bd.m,F,bd.W)
        for _ in range(2): P,F,W=bol2(P,F,W)
        P=yumusat(P,F,3); q=P[F].min(1)[:,1]>k-.012; q|=abs(P[F].mean(1)[:,0])>.34; P,F,W=ayikla(P,F[q],W); T=dik(F); N=normaller(P,T); g=lambda *a:W[:,[bd.ad.index(q) for q in bd.ad if q.startswith(a)]].sum(1); kol,alt=g('upperarm','lowerarm','hand'),g('lowerarm','hand'); kw=np.zeros(len(P))
        for s in 'lr': a,h=J['lowerarm_'+s],J['hand_'+s]; u=((P-a)@(h-a))/((h-a)@(h-a)); kw=np.maximum(kw,np.where((np.sign(P[:,0])==np.sign(a[0]))&(alt>.4),u,0))
        man=S(.80,.97,kw); by=S(.10,0,P[:,1]-k)*(kol<.5); kal=.0115*bol*(1-.25*by)*(1-kol)+(.015*kolbol*(1-man)+(.0065+agiz)*man)*kol; P0=P+N*(kal*1.15)[:,None]; w=1-kol; e,c=kenarlar(F); kn=np.zeros(len(P),bool); kn[e[c==1].ravel()]=1; pin=np.ones(len(P)); bel=(kol<.3)&(P[:,1]<k+.004); pin[bel]=0; cek=np.zeros(len(P)); cek[kn&~bel]=.35; cek=np.maximum(cek,S(1.50*b,1.55*b,P[:,1])*.25*(kol<.4)); cek[(kw>.9)&(agiz>0)]=.06; 
        s=1+(ger-1)*w+(uzun-1)*kol*(1-man); X=benzet(bd,P0,F,(P0,s),pin,kal=np.maximum(kal*.62,.0055),hedef=P0,cek=cek,adim=adim,iter=16,dt=1/200,bk=.16,sk=.35,surt=.4,g=-7); M=genis(W,bd.ad); g=Ag(X,F,M); g.r=dict(P0=P0,P=P,kol=kol,kw=kw); 
        g=o.kes_(g,lambda r:r['kw']-kolson); return g
    def kes_(o,g,f,tut=-1,boya=None): # alan fonksiyonuyla kes; r alanları taşınır
        r=g.r; K=list(r); s=f(r); X=np.concatenate([np.asarray(r[k]).reshape(len(g.P),-1) for k in K],1); W=g.W; g2=Ag(g.P,g.F,np.concatenate([W,X],1),g.m,g.a,g.N); y,s2=g2.kes(s*(1 if tut<0 else -1)); c=s2[y.F].sum(1)
        if boya is None: y=y.sec(c<0)
        else: y.m=np.where(c>0,boya,y.m)
        n=W.shape[1]; q=Ag(y.P,y.F,y.W[:,:n],y.m,y.a,y.N); q.r={}; j=n
        for k in K: w=np.asarray(r[k]).reshape(len(g.P),-1).shape[1]; v=y.W[:,j:j+w]; q.r[k]=v[:,0] if np.asarray(r[k]).ndim==1 else v; j+=w
        return q
    def yaka(o,r,yv=1.44,arka=1.556,en=.078): # yaka kesiği alanı: >0 atılır
        b=o.by; x,y,z=r['P'].T; y=y/b; on=S(-.035,.045,z); s_on=y-(yv+abs(x)*(arka-yv)/en); s_ar=y-arka; s=s_on*on+s_ar*(1-on); return np.where(abs(x)<.16,s,-.05)
    def kontur(o,y,kal,fi,rm=.32,mer=None): # y yüksekliğinde dış çizgi (fi: 0 ön, +90° sol(+x))
        bd=o.bd; c=o.mer(y) if mer is None else mer; R=np.arange(rm,.02,-.004); D=np.stack([np.sin(fi),np.zeros_like(fi),np.cos(fi)],1); Q=np.array([0,y,c])+D[:,None]*R[None,:,None]; s=bd.uz(Q.reshape(-1,3),1).reshape(len(fi),-1); k=(s<kal).argmax(1); return R[k]
    def mer(o,y): m=o.bd.m[o.bd.bi]; m=m[abs(m[:,1]-o.k)<.03]; m=m[abs(m[:,0])<.3]; return (m[:,2].min()+m[:,2].max())/2
    def etek(o,uc=.50,flare=.15,bolluk=1.0,nu=60,nv=34,ust=.010,ortu=.075,yirt=.86,arka=.84,kal=.017,adim=420,on_acik=1,seed=5,bk=.10): # iki yarım panel: ön kenardan arka ortaya
        k=o.k; ys=np.linspace(k+ust,uc,nv); c=o.mer(k); L=[]; n0=0
        for s in(1,-1): # sol panel (+x), sağ panel
            bas=-ortu/ .16 if (s==1 or not on_acik) else -ortu*.55/.16; bas=bas if on_acik else 0; f=np.linspace(bas,math.pi,nu); fi=f*s; R=np.stack([o.kontur(max(y,.30),.012,fi,mer=c) for y in ys]); R=np.maximum.accumulate(R,0); R=np.stack([np.convolve(np.r_[r[:1].repeat(3),r,r[-1:].repeat(3)],np.ones(7)/7,'valid') for r in R]); t=(k-ys)/(k-uc); R=R+flare*bolluk*np.clip(t,0,1)[:,None]**.9+.004+(.007 if s==1 else 0)*np.where(f[None]<ortu*1.5/.16,1,0)*S(-.02,.1,t)[:,None]
            P=np.stack([np.sin(fi)[None]*R,np.broadcast_to(ys[:,None],R.shape),c+np.cos(fi)[None]*R],-1).reshape(-1,3); F=izgara(nu,nv); F=F if s==-1 else F[:,::-1]; L.append((P,F+n0,np.broadcast_to(fi,R.shape).ravel(),np.broadcast_to(ys[:,None],R.shape).ravel(),np.full(P.shape[0],s))); n0+=len(P)
        P=np.concatenate([l[0] for l in L]); F=np.concatenate([l[1] for l in L]); fi=np.concatenate([l[2] for l in L]); y0=np.concatenate([l[3] for l in L]); s=np.concatenate([l[4] for l in L]); T=dik(F); 
        # arka ortada yırtmaca kadar birleşik
        id_=np.arange(len(P)); npn=nu*nv
        for j in range(nv):
            if ys[j]>arka: id_[npn+j*nu+nu-1]=j*nu+nu-1
        F=id_[F]; P1,F1,fi,y0,s=ayikla(P,F,fi,y0,s); pin=np.where(y0>k-.004,0,1.); X=benzet(o.bd,P1,F1,(P1,np.ones(len(P1))),pin,kal=np.full(len(P1),kal)*np.where(y0>k-.05,.5,1),hedef=P1,adim=adim,iter=14,dt=1/170,bk=bk,sk=.30,surt=.5,g=-9.8,oz=.0085,sonum=.012,kolsuz=1)
        g=Ag(X,F1,o.etekW(X,fi,y0,s)); g.r=dict(fi=fi,y0=y0,s=s.astype(float)); return g
    ZF=np.radians([24,62,105,152]); 
    def etekW(o,P,fi,y0,s,kok=None): # etek kemikleri ağırlığı
        n=len(P); W=np.zeros((n,NK)); k=o.k-.02; t=k-y0; a=np.abs(fi); Z=o.ZF; al=S(.0,.13,t); kk=S(.17,.36,t); nm={1:['fl','dl','l','bl'],-1:['fr','dr','r','br']}; q=[1-S(Z[0],Z[1],a),0,0,S(Z[2],Z[3],a)]; q[1]=(1-q[0])*(1-S(Z[1],Z[2],a)); q[2]=1-q[0]-q[1]-q[3]
        for sg in(1,-1):
            m=s==sg
            for w,ad in zip(q,nm[sg]): W[m,KI[f'etek_{ad}1']]+=(w*al*(1-kk))[m]; W[m,KI[f'etek_{ad}2']]+=(w*al*kk)[m]
        W[:,KI['pelvis']]=1-al; return W
    def etekJ(o,g=None,uc=.50): # zincir eklemleri: kök, orta, uç
        J={}; k=o.k-.02; c=o.mer(o.k); 
        for sg,ad in((1,['fl','dl','l','bl']),(-1,['fr','dr','r','br'])):
            for z,a in zip(o.ZF,ad):
                f=np.array([z*sg]); r0=o.kontur(k,.012,f,mer=c)[0]; r1=max(r0,o.kontur(k-.10,.012,f,mer=c)[0])+.02; ym=k-.26; r2=r1+.03; d=np.array([math.sin(z*sg),0,math.cos(z*sg)]); p=lambda r,y:np.array([0,y,c])+d*r; J[f'etek_{a}1']=p(r0,k); J[f'etek_{a}2']=p(r2,ym); J[f'etek_{a}3']=p(r2+.02,uc)
        return J
    def salvar(o,bol=1.0,alt=.36,adim=260,dar=1): # bol pantolon, çizmeye girer
        bd,J,k=o.bd,o.J,o.k; F=tayt(bd,lambda c,F:(c[:,1]<k+.03)&(c[:,1]>alt-.05)&(abs(c[:,0])<.34)); P,F,W=ayikla(bd.m,F,bd.W); P,F,W=bol2(P,F,W); P=yumusat(P,F,2); N=normaller(P,dik(F)); u=S(.50,.41,P[:,1])*S(alt,alt+.05,P[:,1]) if dar else S(k-.10,k-.30,P[:,1])*S(alt,alt+.10,P[:,1]); ic=S(.0,.05,abs(P[:,0])); kal=.006+.020*bol*u*(.35+.65*ic); P0=P+N*kal[:,None]; s=1+.10*u; pin=np.where((P[:,1]<alt+.004)|(P[:,1]>k-.01),0,1.); X=benzet(bd,P0,F,(P0,s),pin,kal=np.full(len(P),.006),hedef=P0,adim=adim,iter=14,dt=1/200,bk=.14,sk=.35,surt=.4,g=-9); g=Ag(X,F,genis(W,bd.ad)); g.P=g.P-(g.nor()*(.030*S(.45,.55,P[:,1])*S(k+.02,k-.05,P[:,1]))[:,None] if dar else 0); return g
    def giy(o,yol,sad=None): # MakeHuman giysisi -> Ag
        g=mh.giysi(sorted(glob.glob(mh.AC+yol))[0],o.bd.V); P=(g['V']-[0,o.bd.isk['yer'],0])*.1; F=np.array([[a for a,_ in t] for t in mh.ucgen(g['F'])]); r=Ag(P,F,genis(g['W'],o.bd.ad)); r.g=g; return r

YUN=mal('yun','#7a2f22','kece',.95,0,1); YUN2=mal('yun_ic','#5a2219','kece',.95,0,1); SERIT=mal('serit','#c79a4a','brokar',.7); GOM=mal('gomlek','#d8cbb0','keten',.9); SALV=mal('salvar','#4a4238','kaba',.95); CIZ=mal('cizme','#4a3020','deri2',.62); TAB=mal('taban','#1c1511','deri',.9); KEM_=mal('kemer','#3a2417','deri',.55); TOK=mal('toka','#b08a48','celik',.34,1.); DEM=mal('demir','#8a8d92','celik',.38,1.); DER=mal('deri','#6b4327','deri',.6); DER2=mal('deri_koyu','#3d2718','deri2',.6)
def kap_yuzey(g,fi_n=96,ys=None,c=0.,sec=None,rmax=.36,ofs=0.): # ağdan r(fi,y) tablosu (dış yüzey)
    P=g.P if sec is None else g.P[sec]; fi=np.arctan2(P[:,0],P[:,2]-c); r=np.hypot(P[:,0],P[:,2]-c); t=cKDTree(np.concatenate([np.stack([fi+k*2*math.pi,P[:,1]*3.2],1) for k in(-1,0,1)])); rr=np.tile(r,3); n=len(P)
    def f(a,y): # komşuların üst dilimi: dış kat
        a,y=np.broadcast_arrays(np.asarray(a,float),np.asarray(y,float)); d,i=t.query(np.stack([a.ravel(),y.ravel()*3.2],1),k=9); w=1/(d+.02)**2; v=rr[i]; m=np.sort(v,1)[:,4:].mean(1); q=(v*w).sum(1)/w.sum(1); return (np.maximum(m,q)+ofs).reshape(a.shape)
    return f
class Dik2(Dik):
    def W_(o,p,n=1,g=None): # noktanın gövde ağırlığı (katı parça için)
        d,i=o.bd.kd.query(np.asarray(p)); i=i if i<len(o.bd.bi) else o.bd.kd.query(np.asarray(p),k=6)[1]; i=int(i) if np.isscalar(i) or np.ndim(i)==0 else int(min(i)); w=genis(o.bd.W[[o.bd.bi[i] if i<len(o.bd.bi) else o.bd.bt[i-len(o.bd.bi)][0]]],o.bd.ad)[0]; return w
    def kaftan(o,uc=.50,flare=.15,ek={},yv=1.44,serit=1,etek=1,yun=None,ser=None,**k): # -> parçalar: üst, etek
        yun=YUN if yun is None else yun; ser=SERIT if ser is None else ser; b=o.by; u=o.ust(yv=yv,**k); u.m[:]=yun; u=o.kes_(u,lambda r:o.yaka(r,yv)); o.ust_=u
        A=[(.082,1.565),(0,yv),(-.085,o.k/b+.01)]; B=[(-.082,1.565),(0,yv)]
        def bant(r): # yaka şeridi: ön çapraz + arka
            x,y,z=r['P'].T; y=y/b; on=np.minimum(pol(x,y,A),pol(x,y,B)); s=.036-on; s=np.where(z>.03,s,np.where((y>1.5)&(abs(x)<.12),.032-(1.556-y),-.05)); return np.where(r['kol']>.6,-.05,s)
        def cut(s): 
            y=o.kes_(o.ust_,s,boya=99); a=y.sec(y.m!=99); c=y.sec(y.m==99); c.m[:]=ser; return a,c
        L=[]
        if serit:
            f=lambda r:np.maximum(bant(r),(r['kw']-.80)*.24); a,c=cut(f); c=c.kay(.0035).kalin(.0035,.004); a=a.kalin(.003,.008); L=[a,c]
        else: L=[u.kalin(.004,.010)]
        R=L[0]; 
        for q in L[1:]: R=R+q
        o.uz=R; R=None; o.et=None
        if etek: 
            e=o.etek(uc=uc,flare=flare,**ek); e.m[:]=yun; o.et_=e
            if serit:
                y=o.kes_(e,lambda r:.045-(r['y0']-uc),boya=99); f0=(-(ek.get('ortu',.075))/.16); y2=o.kes_(y,lambda r:np.where(r['s']>0,(.034-(np.abs(r['fi'])*0+(r['fi']-f0))*.17),-.05),boya=99) ; a=y2.sec(y2.m!=99); c=y2.sec(y2.m==99); c.m[:]=ser; e2=a.kalin(.003,.012,m=yun)+c.kay(.0030).kalin(.0035,.006)
            else: e2=e.kalin(.004,.012)
            o.et=e2
        return o.uz+o.et if o.et is not None else o.uz
    def ickap(o,yv=1.44,yaka=1): # iç gömlek: yaka ve bilek ağzı
        bd,J,b=o.bd,o.J,o.by; F=tayt(bd,lambda c,F:((c[:,1]>1.36*b)&(abs(c[:,0])<.17))|(abs(c[:,0])>.40)); P,F,W=ayikla(bd.m,F,bd.W)
        for _ in range(2): P,F,W=bol2(P,F,W)
        P=yumusat(P,F,2); g=Ag(P,F,genis(W,bd.ad),GOM); g=g.kay(.0042); x,y,z=P.T; y=y/b; on=S(-.035,.045,z); s=np.where(abs(x)<.2,(y-(yv+.085+abs(x)*.62))*on+(y-1.572)*(1-on),-.05); 
        for q in 'lr': a,h=J['lowerarm_'+q],J['hand_'+q]; u=((P-a)@(h-a))/((h-a)@(h-a)); s=np.where(np.sign(x)==np.sign(a[0])*(abs(x)>.3),(u-1.03)*.24,s)
        r=g.at(s); x,y,z=r.P.T; y=y/b; kl=abs(x)>.30; u=np.zeros(len(x)); 
        for q in 'lr': a,h=J['lowerarm_'+q],J['hand_'+q]; u=np.where(np.sign(x)==np.sign(a[0]),((r.P-a)@(h-a))/((h-a)@(h-a)),u)
        on=S(-.035,.045,z); s2=np.where(kl,(.90-u)*.24,((yv-.035+abs(x)*(1.556-yv)/.078*.72)-y)*on+(1.535-y)*(1-on)); return r.at(s2).kalin(.0035,.006)
    def cizme(o,renk=None): g=o.giy('suits02_cc0/clothes/rehmanpolanski_viking_boots/*.mhclo'); g.m[:]=CIZ if renk is None else renk; g=g.boya(.022-g.P[:,1],TAB); return g
    def kemer_(o,ust,y=None,gen=.046,kal=.0055,mt=None,tk=None,plaka_=1,sarkit=1,kese=1,bicak=1,ofs=.004,ekr=None): # deri kemer, toka, levhalar, sarkan kayışlar
        y=o.k if y is None else y; mt=KEM_ if mt is None else mt; tk=TOK if tk is None else tk; c=o.mer(o.k); s=(abs(ust.P[:,1]-y)<.05)&(abs(ust.P[:,0])<.30); o.rk=kap_yuzey(ust,c=c,sec=s); n=72; fi=np.linspace(0,2*math.pi,n,endpoint=False); r=np.maximum(o.rk(fi,y-.012),o.rk(fi,y+.012)); 
        for _ in range(8): r=np.maximum(r,(np.roll(r,1)+np.roll(r,-1))/2*.5+r*.5)
        r=r+ofs; yol=np.stack([np.sin(fi)*r,np.full(n,y),c+np.cos(fi)*r],1); D=np.stack([np.sin(fi),0*fi,np.cos(fi)],1); h=gen/2; W=np.tile(tek('pelvis',1)*.6+tek('spine_01',1)*.4,(n,1)); g=supur(yol,[(-h,0),(-h*.92,kal),(0,kal*1.12),(h*.92,kal),(h,0)],W,True,D,mt); R=lambda f:np.interp(f%(2*math.pi),np.r_[fi,2*math.pi],np.r_[r,r[0]]); w=W[0]; o.kR=R
        def yer(f,dy=0,e=0): d=np.array([math.sin(f),0,math.cos(f)]); return np.array([0,y+dy,c])+d*(R(f)+e),d,np.array([math.cos(f),0,-math.sin(f)])
        if plaka_:
            for k in range(14):
                f=.42+k*(2*math.pi-.84)/13; p,d,t=yer(f,0,kal*1.05); g=g+kutu(p,t*.0125,[0,.0145,0],d*.0024,w,tk)+perc(p+d*.0024,d,.0052,w,tk)
        p,d,t=yer(0,0,kal+.002); 
        for a,b_ in(((t*.030,0),(0,.004)),((t*-.030,0),(0,.004))): g=g+kutu(p+a[0]+d*.002,t*.0042,[0,.031,0],d*.0040,w,tk)
        g=g+kutu(p+np.array([0,.029,0])+d*.002,t*.031,[0,.0042,0],d*.0040,w,tk)+kutu(p-np.array([0,.029,0])+d*.002,t*.031,[0,.0042,0],d*.0040,w,tk)+kutu(p+t*.004+d*.005,t*.027,[0,.0028,0],d*.0024,w,tk)
        et=lambda f,yy:o.etekW(np.zeros((1,3)),np.array([f if f<=math.pi else f-2*math.pi]),np.array([yy]),np.array([1. if (f%(2*math.pi))<math.pi else -1.]))[0]
        if sarkit: # yanlarda süslü sarkan kayışlar
            E=ekr if ekr is not None else (lambda f,yy:R(f)+.02)
            for f,L_ in((.62,.15),(.80,.19),(-.70,.17),(1.95,.14),(-2.0,.16)):
                f=f%(2*math.pi); d=np.array([math.sin(f),0,math.cos(f)]); t=np.array([math.cos(f),0,-math.sin(f)]); q=[];wl=[]
                for k in range(6): yy=y-.018-L_*k/5; q.append(np.array([0,yy,c])+d*(max(E(f,yy),R(f))+.007+.001*k)); wl.append(et(f,yy))
                g=g+supur(q,[(-.0085,0),(-.0085,.003),(.0085,.003),(.0085,0)],np.array(wl),False,d,mt)
                for k in(1,2.2,3.4): i=int(k); a=q[i]+(q[i+1]-q[i])*(k-i); g=g+kutu(a+d*.004,t*.0065,[0,.0085,0],d*.0016,wl[i],tk)
                g=g+kutu(q[-1]+d*.003-np.array([0,.006,0]),t*.0095,[0,.012,0],d*.0032,wl[-1],tk)
        if kese: # deri kese (sağ arka)
            f=(-1.28)%(2*math.pi); d=np.array([math.sin(f),0,math.cos(f)]); t=np.array([math.cos(f),0,-math.sin(f)]); w2=et(f,y-.07); a=np.linspace(0,2*math.pi,14,endpoint=False); V=[];
            E=ekr if ekr is not None else (lambda f,yy:R(f)+.02); rr=max(E(f,y-.08),R(f))+.030
            for v,(yy,sx,sz) in enumerate([(.012,.022,.010),(-.012,.030,.016),(-.045,.044,.024),(-.075,.046,.027),(-.098,.034,.020),(-.106,.010,.006)]): V+=[np.array([0,y-.01+yy,c])+d*(rr+math.sin(x)*sz)+t*math.cos(x)*sx for x in a]
            F=izgara(14,6,True); k=Ag(V,F,np.tile(w2,(len(V),1)),DER2); k.F=k.F if hacim(k)>0 else k.F[:,::-1]; g=g+k; pp=np.array([0,y-.03,c])+d*(rr+.022); g=g+plaka(pp-np.array([0,.012,0]),t*.036,[0,.030,0],d*.006,w2,DER2,.3)+perc(pp-np.array([0,.030,0])+d*.008,d,.007,w2,tk)
        if bicak: # arkada bıçak kını
            f=2.55; d=np.array([math.sin(f),0,math.cos(f)]); t=np.array([math.cos(f),0,-math.sin(f)]); ax=nz(np.array([0,-1,0])*.62+t*-.75); r0=np.array([0,y-.020,c])+d*(R(f)+.026); w2=et(f,y-.05); yn=nz(np.cross(d,ax)); g=g+supur([r0+ax*(-.02+.20*k/4) for k in range(5)],[(-.017,-.006),(.017,-.006),(.017,.006),(-.017,.006)],np.tile(w2,(5,1)),False,d,DER2,olc=[1,1,.95,.85,.5])+supur([r0+ax*(-.145+.125*k/3) for k in range(4)],[(-.011,-.007),(.011,-.007),(.011,.007),(-.011,.007)],np.tile(w2,(4,1)),False,d,mal('kabza','#5b3a22','ahsap',.5),olc=[1.25,.95,1.05,1])+kutu(r0+ax*-.018,ax*.006,yn*.021,d*.009,w2,tk)
        return g
