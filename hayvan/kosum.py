# at koşumu: keçe örtü, eyer, kolan, üzengi, göğüslük, kuskun, başlık, dizgin (hepsi atın gövdesine ışınla oturur)
from paket import *
KAT={'duz':-1,'kece':0,'keten':1,'kaba':2,'brokar':3,'deri':4,'deri2':5,'deri3':6,'zincir':7,'celik':8,'pas':9,'dovme':10,'cizik':11,'ince':12,'ahsap':13,'kurk':14}
class Kosum:
    def __init__(s,P,F,W): s.Y=Yuzey(P,F); s.W=W; s.F=F; s.P=[];s.N=[];s.w=[];s.f=[];s.C=[];s.R=[];s.D=[];s.n=0; s.Pg=P
    def agir(s,Q): # en yakın gövde üçgeninden ağırlık
        o=[]; 
        for q in Q: p,n,i=s.Y.yakin(q); f=s.F[i]; d=1/(np.linalg.norm(s.Pg[f]-p,axis=1)+1e-3); d/=d.sum(); o.append(d@s.W[f])
        return np.array(o)
    def ek(s,P,F,m,W=None,kem=None,N=None): # m: (renk, kat, pürüz, metal)
        P=np.asarray(P,float); N=normal(P,F) if N is None else N; n=len(P)
        if kem: W=np.zeros((n,len(AD))); W[:,IX[kem]]=1
        if W is None: W=s.agir(P)
        rk,kt,pu,me=m; s.P.append(P); s.N.append(N); s.w.append(W); s.f.append(np.asarray(F)+s.n); s.n+=n; c=renk(rk)**2.2; s.C.append(np.concatenate([np.tile(np.sqrt(c),(n,1)),np.zeros((n,1))],1)); s.R.append(np.tile([pu,me,0,(KAT[kt]+1)*12/255],(n,1)))
def izg(nu,nv,ters=False):
    F=[]
    for j in range(nv-1):
        for i in range(nu-1): a=j*nu+i; F+=[[a,a+nu,a+1],[a+1,a+nu,a+nu+1]] if not ters else [[a,a+1,a+nu],[a+1,a+nu+1,a+nu]]
    return np.array(F)
def dogru(P,F,N0): # yüzler dışa baksın
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); m=(n*N0[F].mean(1)).sum()
    return F if m>0 else F[:,[0,2,1]]
def serit(K,yol,en,ofs,m,kal=.0035,kapali=False,yapis=True,W=None,kem=None,cift=True): # gövdeye yapışan kayış; yol: (n,3) yüzey noktaları
    yol=np.array(yol,float); n=len(yol); T=np.roll(yol,-1,0)-np.roll(yol,1,0) if kapali else np.gradient(yol,axis=0); T=nr(T); P=[];NN=[]
    for i,p in enumerate(yol):
        q,nn,_=K.Y.yakin(p); nn=nr(nn) if yapis else nr(p-q); b=nr(np.cross(T[i],nn)); 
        for k,(u,h) in enumerate(((-1,0),(-.92,1),(-.5,1),(0,1),(.5,1),(.92,1),(1,0))):
            r=p+b*u*en/2; r2,n2,_=K.Y.yakin(r); r2,n2=(r2,nr(n2)) if yapis else (r,nn); P.append((r2 if yapis else r)+n2*(ofs+(kal if h else -kal*.6))); NN.append(nr(n2+b*(u*.9 if abs(u)>.9 else 0)))
    P=np.array(P); NN=np.array(NN); F=[]
    for i in range(n if kapali else n-1):
        for j in range(6): a=i*7+j; b=((i+1)%n)*7+j; F+=[[a,b,a+1],[a+1,b,b+1]]
    F=dogru(P,np.array(F),NN); K.ek(P,F,m,W=W,kem=kem,N=NN)
def halka(K,mer,eks_a,eks_b,a0,a1,n,kay=None): # mer etrafında ışınla yüzey halkası (açı a0..a1)
    o=[]
    for a in np.linspace(a0,a1,n):
        d=nr(np.array(eks_a)*np.cos(a)+np.array(eks_b)*np.sin(a)); c=np.array(mer,float)+(np.array(kay(a)) if kay else 0); h,_=K.Y.isin(c+d*1.2,-d,1.6); 
        if h is not None: o.append(h)
    o=np.array(o); 
    for _ in range(3): o[1:-1]=.5*o[1:-1]+.25*(o[2:]+o[:-2])
    return o
def tunc(K,p,r,m=('#b98a3e','celik',.30,1.),kem=None,W=None): # küçük kabara
    q,n,_=K.Y.yakin(p); n=nr(n); x=nr(np.cross(n,[0,1,.1])); y=np.cross(n,x); P=[];N=[];k=8
    for rr,h in((1,0),(.72,.5),(0,.72)):
        for i in range(k if rr>0 else 1): a=i/k*2*np.pi; d=x*np.cos(a)+y*np.sin(a); P.append(np.array(p)+d*r*rr+n*h*r); N.append(nr(d*rr+n*(1.1-rr)))
    F=[[j*k+i,j*k+(i+1)%k,(j+1)*k+(i if j<1 else 0)] for j in range(2) for i in range(k)]+[[(i+1)%k,k+(i+1)%k,k+i] for i in range(k)]; P=np.array(P);N=np.array(N); K.ek(P,dogru(P,np.array(F),N),m,N=N,kem=kem,W=np.tile(W,(len(P),1)) if W is not None else None)
def puskul(K,p,boy,r,m,W): # püskül: aşağı sarkan ince koni demeti
    for i in range(7):
        a=i/7*2*np.pi; d=np.array([np.cos(a),0,np.sin(a)])*r; q=np.array(p); P,F=boru([q+d*.2,q+d*.8-[0,boy*.4,0],q+d*1.25-[0,boy,0]],[r*.42,r*.40,r*.12],5); K.ek(P,F,m,W=np.tile(W,(len(P),1)))
def yap(P,F,W,T):
    K=Kosum(P,F,W); KIR='#6d1f1a'; LAC='#1f2a44'; DE=('#4a2e1c','deri',.55,0); DK=('#2c1b12','deri2',.52,0); TUN=('#b98a3e','celik',.30,1.); CEL=('#9aa0a6','celik',.32,1.); AL=('#8c1d18','kurk',.9,0)
    def sirt(z,y0=1.12): # z kesitinde sırttan iki yana ışın: açı -> nokta
        def f(a): d=np.array([np.sin(a),np.cos(a),0]); h,n=K.Y.isin(np.array([0,1.28,z])+d*1.0,-d,1.4); return h,n
        return f
    def ortu(z0,z1,am,nu,nv,ofs,m,kal,bom=0,yuv=.25,sark=.0): # sırt örtüsü
        Pp=[];Nn=[]
        for v in np.linspace(-1,1,nv):
            for u in np.linspace(0,1,nu):
                kos=max(0,abs(v)-(1-yuv))/yuv; ku=abs(u*2-1); daral=1-.10*kos**2; uu=.5+(u-.5)*daral; z=z0+(z1-z0)*uu; am_=am*(1-.06*max(0,ku-.8)/.2*kos); h,n=sirt(z)(v*am_); Pp.append(h+n*(ofs-(kal*.9 if (ku>.985 or abs(v)>.985) else 0)+bom*(1-ku**4)*(1-abs(v)**4))); Nn.append(n+ (np.array([0,0,1.])*np.sign(u-.5) if ku>.985 else 0)+(np.array([0,-1.,0]) if abs(v)>.985 else 0))
        Pp=np.array(Pp); Nn=nr(np.array(Nn)); 
        for _ in range(2): # hafif yumuşat
            G=Pp.reshape(nv,nu,3).copy(); H=G.copy(); H[1:-1,1:-1]=.6*G[1:-1,1:-1]+.1*(G[2:,1:-1]+G[:-2,1:-1]+G[1:-1,2:]+G[1:-1,:-2]); Pp=H.reshape(-1,3)
        return Pp,Nn
    # keçe örtü: kenar bandı + iç
    for (z0,z1,am,ofs,m) in((-.44,.33,1.52,.012,('#d8c9a6','kece',.95,0)),(-.415,.305,1.46,.017,(KIR,'kece',.95,0)),(-.375,.265,1.36,.0205,('#caa24a','brokar',.85,0)),(-.355,.245,1.32,.0235,(LAC,'kece',.95,0))):
        Pp,Nn=ortu(z0,z1,am,19,27,ofs,m,.012 if ofs<.013 else .004); Ff=izg(19,27); K.ek(Pp,dogru(Pp,Ff,Nn),m,N=Nn)
    # eyer: deri etek + ahşap/deri oturak
    Pp,Nn=ortu(-.23,.17,1.62,13,25,.034,DE,.010,.004,.35); K.ek(Pp,dogru(Pp,izg(13,25),Nn),DE,N=Nn)
    ust=lambda z: np.interp(z,[-.3,-.2,-.1,0,.1,.2,.3],[1.594,1.592,1.570,1.554,1.547,1.539,1.571])
    wg=np.zeros(len(AD)); wg[IX['gogus']]=.62; wg[IX['bel']]=.38; zs=np.linspace(-.27,.215,22); nv=23; Pp=[]
    for z in zs:
        t=(z+.27)/.485; arka=np.clip(1-t/.24,0,1); on=np.clip((t-.80)/.20,0,1); h=.062+.115*arka**1.6+.150*on**1.5; yar=.165-.055*S(.45,1.0,t)+.02*arka-.045*on**2
        for v in np.linspace(-1,1,nv):
            a=abs(v); yt=ust(z)+h*(1-a**(2.6+1.5*on))+.018; x=np.sign(v)*yar*np.sin(a*np.pi/2)**.9; hh,nn=sirt(z)(np.sign(v)*a*.62); y=max(yt-.10*a**3, hh[1]+.020 if a>.6 else -9); 
            if a>.985: y=hh[1]+.012
            Pp.append([x,y,z])
    Pp=np.array(Pp); Ff=izg(nv,len(zs)); Nn=normal(Pp,Ff); up=np.array([0,1.,0]); Ff=dogru(Pp,Ff,np.tile(up,(len(Pp),1))); K.ek(Pp,Ff,DK,W=np.tile(wg,(len(Pp),1)))
    # alt yüzler: ön ve arka kaşın kapağı
    G=Pp.reshape(len(zs),nv,3)
    for i,dz in((0,-1),(-1,1)):
        r=G[i]; al=r.copy(); al[:,1]=np.minimum(r[:,1],np.array([sirt(zs[i])(np.sign(q[0])*min(1,abs(q[0])/.165)*.62)[0][1]+.008 for q in r])); al[:,2]-=dz*.022; P2=np.concatenate([r+[0,0,dz*.004],al]); f2=izg(nv,2); K.ek(P2,dogru(P2,f2,np.tile([0,0,float(dz)],(len(P2),1))),('#3b2415','deri3',.5,0),W=np.tile(wg,(len(P2),1)))
        yol=r[2:-2]+np.array([0,.004,dz*.002]); b,fb=boru(yol,np.full(len(yol),.0062),7,False); K.ek(b,fb,TUN,W=np.tile(wg,(len(b),1)))
    # koyun postu minder
    zz=np.linspace(-.17,.12,13); Pp=[]
    for z in zz:
        t=(z+.27)/.485; arka=np.clip(1-t/.24,0,1); on=np.clip((t-.80)/.20,0,1); h=.062+.115*arka**1.6+.150*on**1.5; yar=.165-.055*S(.45,1.0,t)+.02*arka-.045*on**2; ku=abs((z+.025)/.145)
        for v in np.linspace(-.80,.80,13): a=abs(v); Pp.append([np.sign(v)*yar*np.sin(a*np.pi/2)**.9*1.03,ust(z)+h*(1-a**2.6)+.018-.10*a**3+.017*(1-ku**4)*(1-(a/.8)**6)+.002,z])
    Pp=np.array(Pp); Ff=izg(13,13); K.ek(Pp,dogru(Pp,Ff,np.tile(up,(len(Pp),1))),('#b7a48a','kurk',.95,0),W=np.tile(wg,(len(Pp),1)))
    # kolan
    yol=halka(K,[0,1.18,.10],[1,0,0],[0,-1,0],-.50,np.pi+.50,34); serit(K,yol,.075,.006,('#5b3a22','kaba',.9,0)); serit(K,yol[5:-5],.030,.010,DK)
    # üzengi kayışı ve üzengi
    ay=.40; wu=np.zeros(len(AD)); wu[IX['gogus']]=.75; wu[IX['bel']]=.25
    for s in(-1,1):
        u0=sirt(.045)(s*.60)[0]+[s*.030,.01,0]; u1=sirt(.05)(s*1.25)[0]+[s*.045,0,0]; u2=np.array([s*(ay-.005),1.12,.06]); u3=np.array([s*ay,1.035,.06]); yol=np.array([u0,(u0*.5+u1*.5)+[s*.02,.01,0],u1,(u1+u2)/2+[s*.008,0,0],u2,u3]); Pp=[];Nn=[]
        for q in yol:
            for k in(-1,1): Pp.append(q+[0,0,k*.014]); Nn.append([s,.2,0])
        for q in yol:
            for k in(-1,1): Pp.append(q+[-s*.004,0,k*.014]); Nn.append([-s,-.2,0])
        Pp=np.array(Pp);Nn=nr(np.array(Nn)); f1=izg(2,len(yol)); f1=dogru(Pp[:len(yol)*2],f1,Nn[:len(yol)*2]); f2=izg(2,len(yol)); f2=dogru(Pp[len(yol)*2:],f2,Nn[len(yol)*2:])+len(yol)*2; K.ek(Pp,np.concatenate([f1,f2]),DE,W=np.tile(wu,(len(Pp),1)),N=Nn)
        c=np.array([s*ay,.955,.06]); a=np.linspace(-.62,np.pi+.62,17); hy=np.stack([c[0]+np.cos(a)*.066,c[1]+np.sin(a)*.082,np.full(17,c[2])],1); b,fb=boru(hy,np.full(17,.0062),7); K.ek(b,fb,CEL,W=np.tile(wu,(len(b),1))); tb=[];ny=c[1]-.052
        q,fq=kure2([c[0],ny,c[2]],[.066,.0075,.040],14,8); K.ek(q,fq,CEL,W=np.tile(wu,(len(q),1)))
    # göğüslük
    yol=halka(K,[0,1.20,.42],[1,0,0],[0,0,1],-.52,np.pi+.52,41,kay=lambda a:[0,.055-.10*np.sin(np.clip(a,0,np.pi))+.17*max(0,-a,a-np.pi),0]); serit(K,yol,.048,.006,DE); serit(K,yol,.014,.0105,('#8c1d18','kece',.9,0))
    for i in range(5,len(yol)-5,3): q,n,_=K.Y.yakin(yol[i]); tunc(K,q+nr(n)*.013,.0125)
    i=len(yol)//2; q,n,_=K.Y.yakin(yol[i]); w0=K.agir([q])[0]; tunc(K,q+nr(n)*.012,.034); puskul(K,q+nr(n)*.030-[0,.02,0],.20,.022,AL,w0)
    for i in(12,len(yol)-13): q,n,_=K.Y.yakin(yol[i]); w0=K.agir([q])[0]; puskul(K,q+nr(n)*.022-[0,.012,0],.13,.014,AL,w0)
    # kuskun
    yol=halka(K,[0,1.30,-.38],[1,0,0],[0,0,-1],.05,np.pi-.05,31,kay=lambda a:[0,.055+.045*np.sin(a),0]); serit(K,yol,.040,.006,DE)
    for i in range(3,len(yol)-3,3): q,n,_=K.Y.yakin(yol[i]); tunc(K,q+nr(n)*.011,.0105)
    for i in(7,11,len(yol)-12,len(yol)-8): q,n,_=K.Y.yakin(yol[i]); w0=K.agir([q])[0]; puskul(K,q+nr(n)*.020-[0,.010,0],.11,.012,AL,w0)
    # başlık (hepsi kafa kemiğine)
    bas=lambda y0,z0,ex,a0,a1,n,kay=None: halka(K,[0,y0,z0],[1,0,0],ex,a0,a1,n,kay)
    ek=nr(np.array([0,.60,.80])); # baş ekseni: ense -> burun (0,-.75,.62)
    en=nr(np.array([0,-.62,.60])); dik=nr(np.array([0,.60,.62])) # dik: alından dışarı
    def yan(y,z,s): h,n=K.Y.isin([s*.5,y,z],[-s,0,0],.6); return h
    burun=bas(1.640,1.440,dik.tolist(),-.05,2*np.pi-.05,34); serit(K,burun[:-1],.026,.004,DE,kapali=True,kem='kafa')
    alin=bas(1.875,1.290,dik.tolist(),.02,np.pi-.02,19); serit(K,alin,.028,.004,DE,kem='kafa')
    ense=bas(1.90,1.215,nr(np.array([0,.95,-.25])).tolist(),.0,np.pi,19); serit(K,ense,.026,.005,DE,kem='kafa')
    for s in(-1,1):
        yol=np.array([yan(y,z,s) for y,z in zip(np.linspace(1.895,1.565,13),np.linspace(1.215,1.515,13)+.018*np.sin(np.linspace(0,np.pi,13)))]); serit(K,yol,.022,.004,DE,kem='kafa')
        q=yan(1.875,1.262,s); tunc(K,q+[s*.008,0,0],.019,kem='kafa'); wk=np.zeros(len(AD)); wk[IX['kafa']]=1; puskul(K,q+[s*.014,-.012,0],.11,.011,AL,wk)
        gm=yan(1.560,1.520,s)+[s*.012,0,0]; a=np.linspace(0,2*np.pi,13); hy=np.stack([np.full(13,gm[0]),gm[1]+np.cos(a)*.026,gm[2]+np.sin(a)*.026],1); b,fb=boru(hy,np.full(13,.0042),6,False); K.ek(b,fb,CEL,kem='kafa')
        # dizgin: gemden boynun yanından eyerin ön kaşına
        e=np.array([s*.035,1.735,.185]); p0=gm-[0,.01,.02]; w3=[]; yol=[]; m_=26
        for i in range(m_):
            t=i/(m_-1); q=p0*(1-t)+e*t; q[1]-=.17*np.sin(np.pi*t)**1.1*(1-.25*t); q[0]=p0[0]*(1-t)+e[0]*t+s*.145*np.sin(np.pi*min(1,t*1.02))**.8; h,n=K.Y.isin([s*.8,q[1],q[2]],[-s,0,0],.9); 
            if h is not None and abs(h[0])+.012>abs(q[0]): q[0]=h[0]+s*.012
            yol.append(q); w=np.zeros(len(AD)); kf=float(S(.30,.04,t)); gg=float(S(.55,.90,t)); w[IX['kafa']]=kf; w[IX['gogus']]=gg; w[IX['boyun']]=max(0,1-kf-gg); w3.append(w/w.sum())
        yol=np.array(yol); b,fb=boru(yol,np.full(m_,.0062),6); wb=np.concatenate([np.repeat(np.array(w3),6,0),np.array(w3)[-1:]]); K.ek(b,fb,DK,W=wb)
    P2=np.concatenate(K.P);N2=np.concatenate(K.N);F2=np.concatenate(K.f);W2=np.concatenate(K.w); ao=np.ones(len(P2)); D=np.stack([ao,np.full(len(P2),.45),np.full(len(P2),.5),ao],1)
    return dict(P=P2,N=N2,F=F2,W=W2,C=np.concatenate(K.C),R=np.concatenate(K.R),D=D)
