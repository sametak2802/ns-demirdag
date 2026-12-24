from paket import *; import kurt as K
def yap():
    P,F,W=K.yukle(); T=K.T0; N=normal(P,F); x,y,z=P.T; ax=np.abs(x); w=lambda *a: sum(W[:,IX[k]] for k in a); n1=gurultu(P,14); n2=gurultu(P,38,1); gv=w('bel','gogus','boyun'); kf=w('kafa'); cn=w('cene'); kuy=w('kuy0','kuy1','kuy2'); on0,on1,on2=[w(k+'l',k+'r') for k in('o0','o1','o2')]; ar0,ar1,ar2=[w(k+'l',k+'r') for k in('a0','a1','a2')]; ny=N[:,1]
    # göz, burun, ağız yerleri
    bur=np.array([0,.853,.802]); gz=np.array([.056,.942,.672]); dg=np.sqrt((ax-gz[0])**2+(y-gz[1])**2+(z-gz[2])**2); db=np.linalg.norm(P-bur,axis=1); kul=S(1.03,1.05,y)*S(.50,.53,z)*S(.045,.06,ax)
    agz=.862-(z-.655)*.42; da=y-agz # ağız çizgisine uzaklık
    # kıl boyu (m)
    L=gv*(.050+.022*S(.10,.42,z)*S(.62,.86,y)+.012*S(.0,.8,ny)-.014*S(.3,-.6,ny))+kf*(.030-.022*S(.60,.70,z)-.004*S(.72,.8,z))+cn*.008+kuy*(.074-.012*S(.6,.0,w('kuy1','kuy2')))+on0*.042+on1*.018+on2*.007+ar0*.046+ar1*.026+ar2*.008
    yan=kf*S(.045,.09,ax)*S(.66,.58,z)*S(1.02,.92,y); L+=yan*.022; L=np.where(kul>.5,.010,L); L*=1-.9*S(.022,.012,dg); L*=1-.98*S(.026,.018,db); L=np.maximum(L,.0022); L*=.86+.28*n1
    # yatış yönü
    Dn=dict(kafa=lambda q: q-(bur+[0,-.02,.03]), cene=[0,-.3,-1], boyun=[0,-.55,-1], gogus=[0,-.42,-1], bel=[0,-.30,-1], kuy0=[0,-.75,-.65], kuy1=[0,-.7,-.7], kuy2=[0,.02,-1], o0=[0,-1,-.45], o1=[0,-1,-.12], o2=[0,-1,.10], a0=[0,-1,-.30], a1=[0,-1,-.75], a2=[0,-1,.12])
    f=yon(P,N,W,T,Dn); f=np.where(kul[:,None]>.5,nr(np.array([0,1.,0])-N*ny[:,None]),f); f=nr(f+(np.stack([gurultu(P,9,k)-.5 for k in(5,6,7)],1))*.35)
    # örtü: ust koyu, açık, kızıl
    sirt=gv*S(-.05,.62,ny+(n1-.5)*.8)*S(.66,.82,y); ust=.98*sirt+.55*gv*S(-.35,.35,ny)*S(.56,.76,y)*(.35+.9*n1)+.45*w('boyun')*S(.80,.95,y)-.35*gv*np.exp(-((z-.13)/.07)**2)*S(.9,.3,ny)+w('kuy0','kuy1','kuy2')*(.62*S(-.2,.7,ny))+S(-.70,-.78,z)*.95+kf*S(.965,1.03,y)*S(.06,.03,ax)*.75+kf*S(.985,1.04,y)*.35+kf*S(.35,.9,ny)*S(.70,.60,z)*.30+on0*S(0,.8,ny)*.4+ar0*.15*n1
    ust+=kf*S(.03,.012,np.abs(ax-.030))*S(.62,.68,z)*S(.80,.72,z)*.25 # göz altından burna koyu çizgi
    ust+=(kul>.5)*.35*S(1.06,1.115,y)
    acik=gv*S(-.05,-.75,ny)*.95+S(.40,.52,z)*S(.80,.66,y)*gv*.55+cn*.85+kf*S(.010,-.006,da)*0+kf*S(.035,.004,np.abs(da-.012))*S(.66,.70,z)*.9+on1*.62+on2*.75+ar2*.72+ar1*.35+on0*S(.03,-.6,N[:,0]*np.sign(x))*.6+ar0*S(.03,-.6,N[:,0]*np.sign(x))*.7
    acik+=kf*S(.050,.085,ax)*S(.985,.935,y)*S(.69,.63,z)*1.0+w('kafa','boyun')*S(.09,.13,ax)*S(1.0,.93,y)*S(.50,.56,z)*.7+kf*np.exp(-(((ax-.040)/.015)**2+((y-.975)/.014)**2+((z-.655)/.03)**2))*.9+kuy*S(-.2,-.8,ny)*.6
    kiz=.55*(kul>.5)*S(.2,-.5,N[:,2])+on1*.42*S(.2,.8,N[:,0]*np.sign(x))+ar1*.40*S(.1,.7,N[:,0]*np.sign(x))+kf*S(.30,.9,ny)*S(.66,.74,z)*.55+kf*S(1.0,1.03,y)*.35+gv*S(.35,.0,np.abs(ny))*.30*n2
    m=lambda a,b=.28: np.clip(a+(n2-.5)*b*np.clip(a*3,0,1),0,1)
    ao=kapama(P,N,F); C=np.stack([m(ust),m(acik),m(kiz),.35+.65*ao],1)
    # doğrudan renkli yerler: burun, dudak, göz kenarı, ağız içi, taban
    D=np.zeros((len(P),4)); siyah=np.array([.10,.085,.08]); D[:,:3]=siyah**.5*1.0; D[:,:3]=np.sqrt(np.array([.012,.010,.010])); D[:,3]=np.clip(S(.030,.021,db)+np.maximum(S(.0085,.002,np.abs(da+.004))*S(.672,.70,z),S(.77,.785,z)*S(.845,.835,y)*S(.80,.815,y))*(kf+cn)*.9+S(.0225,.0165,dg),0,1)
    ic=(kf+cn>.5)&(((cn>.5)&(ny>.35)&(ax<.036)&(z>.66))|((kf>.5)&(ny<-.55)&(ax<.036)&(z>.66)&(z<.765)&(y>.83))); D[ic,:3]=np.sqrt(np.array([.20,.045,.045])); D[ic,3]=1; L[ic]=.0005
    P=buz(P,N,L); S_=Sert()
    for s in(-1,1): goz(S_,[s*.0505,.9415,.6625],[s*.72,.06,1],.0150,iris='#b9842c',ic='#80501a',bebek=.40,irisr=1.32)
    for bn,px,pz in(('o2',.125,.425),('a2',.112,-.352)):
        for s,t in((1,'l'),(-1,'r')):
            for i,dx in enumerate((-.026,-.009,.009,.026)):
                a=np.array([s*px+dx,.022,pz+(.006 if i in(1,2) else -.006)]); b,fb=boru([a,a+[dx*.08,-.002,.013],a+[dx*.12,-.013,.022]],[.0055,.0042,.0012],6); S_.ek(b,fb,bn+t,'#1c1714',.38)
    for s in(-1,1): # köpek dişleri
        for a,b,kem in(([s*.0190,.838,.757],[s*.0185,.823,.760],'kafa'),([s*.0150,.803,.748],[s*.0150,.816,.752],'cene')): q,fq=boru([a,(np.array(a)+b)/2+[0,0,.003],b],[.0040,.0030,.0007],7); S_.ek(q,fq,kem,'#d9ccaa',.28)
    L=np.minimum(L,UZK); E=np.concatenate([f,(L/UZK)[:,None]],1); yaz('kurt',P,F,W,T,C,E,D,S_)
if __name__=='__main__': yap()
