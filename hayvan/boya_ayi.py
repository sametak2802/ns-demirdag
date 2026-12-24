from paket import *; import ayi as K
def yap():
    P,F,W=K.yukle_ayi(); T=K.TA; N=normal(P,F); x,y,z=P.T; ax=np.abs(x); w=lambda *a: sum(W[:,IX[k]] for k in a); n1=gurultu(P,9); n2=gurultu(P,28,1); gv=w('bel','gogus','boyun'); kf=w('kafa'); cn=w('cene'); on0,on1,on2=[w(k+'l',k+'r') for k in('o0','o1','o2')]; ar0,ar1,ar2=[w(k+'l',k+'r') for k in('a0','a1','a2')]; ny=N[:,1]
    m=kf>.6; ib=np.argmax(np.where(m,z,-9)); bur=P[ib]*[0,1,1]; print('burun',bur.round(3)); kul=np.zeros(len(P)); kul[5559:]=1. # eklenen kulaklar
    # göz yeri: kurdun göz köşesine en yakın noktalar taşındı
    import kurt; P0,_,_=kurt.yukle(); g0=np.array([.056,.942,.672]); d0=np.linalg.norm(np.stack([np.abs(P0[:,0]),P0[:,1],P0[:,2]],1)-g0,axis=1); k=np.r_[d0<.016,np.zeros(len(P)-len(d0),bool)]; gz=np.array([ax[k].mean(),y[k].mean(),z[k].mean()]); print('göz',gz.round(3)); dg=np.sqrt((ax-gz[0])**2+(y-gz[1])**2+(z-gz[2])**2); db=np.linalg.norm(P-bur,axis=1)
    L=gv*(.070+.022*np.exp(-((z-.30)/.25)**2)*S(.7,1.1,y)+.010*S(.4,-.5,ny))+kf*(.046-.036*S(.80,.92,z))+cn*.016+w('kuy0','kuy1','kuy2')*.050+on0*.066+on1*.056+on2*.024+ar0*.068+ar1*.060+ar2*.028; L+=kf*S(.09,.15,ax)*S(.86,.76,z)*.022; L=np.where(kul>.5,np.where(N[:,2]>.35,.010,.026),L); L*=1-.9*S(.034,.018,dg); L*=1-.98*S(.050,.034,db); L=np.maximum(L,.002); L*=.82+.36*n1
    Dn=dict(kafa=lambda q:q-(bur+[0,-.02,.05]),cene=[0,-.4,-1],boyun=[0,-.75,-1],gogus=[0,-.80,-.8],bel=[0,-.75,-.9],kuy0=[0,-1,-.5],kuy1=[0,-1,-.4],kuy2=[0,-1,-.3],o0=[0,-1,-.35],o1=[0,-1,-.1],o2=[0,-1,.35],a0=[0,-1,-.35],a1=[0,-1,-.45],a2=[0,-1,.3])
    f=yon(P,N,W,T,Dn); f=np.where(kul[:,None]>.5,nr(np.stack([np.sign(x)*.5,np.ones(len(P)),-.2*np.ones(len(P))],1)-N*0),f); f=nr(f+(np.stack([gurultu(P,7,k)-.5 for k in(5,6,7)],1))*.5)
    ust=.95*on1+on2+.95*ar1+ar2+.6*on0*S(.75,.45,y)+.6*ar0*S(.75,.45,y)+gv*S(.0,-.7,ny)*.45+(kul>.5)*np.where(N[:,2]>.35,.9,.35)+S(.055,.02,dg)*.5+.25*n1*gv
    acik=gv*S(-.1,.75,ny)*(.30+.55*n1)*S(.75,1.05,y)+gv*np.exp(-((z-.35)/.22)**2)*S(.2,.8,ny)*.30+kf*S(.80,.93,z)*.62+cn*.5+kf*S(.5,.95,ny)*.25
    kiz=.55*gv*n2+.35*kf+.3*on0+.3*ar0
    mm=lambda a,b=.35: np.clip(a+(n2-.5)*b*np.clip(a*3,0,1),0,1); ao=kapama(P,N,F); tp=np.clip(kf*S(1.02,1.07,y)*S(.58,.64,z)*(kul<.5)*1.6,0,1); ao=np.maximum(ao,tp*.95); L=np.maximum(L,tp*.046); f=np.where((tp>.3)[:,None],nr(np.stack([np.sign(x)*.15,.45*np.ones(len(P)),-np.ones(len(P))],1)),f); ust=ust*(1-tp); C=np.stack([mm(ust),mm(acik),mm(kiz),.35+.65*ao],1)
    D=np.zeros((len(P),4)); D[:,:3]=np.sqrt(np.array([.014,.011,.010])); agz=bur[1]-.035-(z-bur[2])*.30; D[:,3]=np.clip(S(.046,.032,db)+S(.031,.021,dg)+S(.012,.003,np.abs(y-agz))*S(.90,.94,z)*(kf+cn)*.8,0,1)
    ic=((cn>.5)&(ny>.35)&(ax<.045)&(z>.86))|((kf>.5)&(ny<-.55)&(ax<.045)&(z>.90)&(z<bur[2]-.05)); D[ic,:3]=np.sqrt(np.array([.18,.045,.045])); D[ic,3]=1; L[ic]=.0005
    P=buz(P,N,L,.35); S_=Sert()
    for s in(-1,1): goz(S_,[s*(gz[0]-.010),gz[1]-.002,gz[2]-.010],[s*.55,.05,1],.0122,iris='#3a2210',ic='#241408',bebek=.60,irisr=1.05)
    for bn,t3 in(('o2','o3'),('a2','a3')):
        for s,t in((1,'l'),(-1,'r')):
            c=np.array(T[t3+t]); 
            for i in range(5):
                dx=(i-2)*.030; a=np.array([c[0]+dx,.050,c[2]-.006-abs(i-2)*.007]); u=1. if bn=='o2' else .62; b,fb=boru([a,a+[dx*.06,.006*u,.028*u],a+[dx*.10,-.010*u,.056*u],a+[dx*.12,-.034*u,.072*u]],[.0105,.0095,.0068,.0014],8); S_.ek(b,fb,bn+t,'#3a2e22',.34)
    L=np.minimum(L,UZK); E=np.concatenate([f,(L/UZK)[:,None]],1); yaz('ayi',P,F,W,T,C,E,D,S_)
if __name__=='__main__': yap()
