from paket import *; import domuz as K
def yap():
    P,F,W,uv=K.yukle_domuz(); T=K.T1; N=normal(P,F); x,y,z=P.T; ax=np.abs(x); w=lambda *a: sum(W[:,IX[k]] for k in a); n1=gurultu(P,12); n2=gurultu(P,34,1); gv=w('bel','gogus','boyun'); kf=w('kafa'); cn=w('cene'); kuy=w('kuy0','kuy1','kuy2'); on0,on1,on2=[w(k+'l',k+'r') for k in('o0','o1','o2')]; ar0,ar1,ar2=[w(k+'l',k+'r') for k in('a0','a1','a2')]; ny=N[:,1]
    bc=np.array([0,.50,1.015]); db=np.linalg.norm(P-bc,axis=1); gz=np.array([.118,.788,.690]); dg=np.sqrt((ax-gz[0])**2+(y-gz[1])**2+(z-gz[2])**2); kul=S(.90,.93,y)*S(.085,.11,ax)*S(.38,.42,z)*S(.66,.60,z)
    sirt=S(.095,.02,ax)*S(.35,.85,ny)
    L=gv*(.026+.012*S(.1,.9,ny)+.045*sirt*S(-.45,-.1,z)+.022*S(.12,.42,z)*S(.45,.8,y))+kf*(.022-.016*S(.72,.90,z))+cn*.016+kuy*.020+on0*.026+on1*.012+on2*.005+ar0*.028+ar1*.013+ar2*.005; L+=kf*S(.5,.9,ny)*S(.70,.56,z)*.022+kf*S(.09,.14,ax)*S(.74,.64,y)*S(.74,.62,z)*.020; L=np.where(kul>.5,.013,L); L+=w('kuy2')*.05*S(.46,.40,y); L*=1-.9*S(.026,.015,dg); L*=1-.98*S(.075,.055,db); L=np.maximum(L,.002); L*=.82+.36*n1
    Dn=dict(kafa=lambda q:q-np.array([0,.55,1.05]),cene=[0,-.35,-1],boyun=[0,-.35,-1],gogus=[0,-.40,-1],bel=[0,-.35,-1],kuy0=[0,-1,-.3],kuy1=[0,-1,0],kuy2=[0,-1,0],o0=[0,-1,-.35],o1=[0,-1,-.1],o2=[0,-1,.2],a0=[0,-1,-.35],a1=[0,-1,-.5],a2=[0,-1,.1])
    f=yon(P,N,W,T,Dn); f=np.where(kul[:,None]>.5,nr(np.array([0,1.,-.3])-N*(ny-.3*N[:,2])[:,None]),f); f=nr(f+(np.stack([gurultu(P,8,k)-.5 for k in(5,6,7)],1))*.4); dk=(sirt*S(-.50,-.2,z)*(gv+.6*kf*S(.70,.6,z)))[:,None]; f=nr(f*(1-dk)+np.array([0,.95,-.42])*dk)
    ust=.62*gv*S(-.1,.8,ny)+.35*sirt*gv+.95*on1+on2+.95*ar1+ar2+.55*on0*S(.62,.40,y)+.5*ar0*S(.62,.42,y)+w('kuy2')*.9+(kul>.5)*.75+kf*S(.78,.9,z)*.55+kf*S(.05,.0,ax)*S(.4,.9,ny)*.4+S(.05,.02,dg)*.6
    acik=kf*S(.75,.60,y)*S(.62,.70,z)*S(.90,.80,z)*.75+cn*.55+gv*S(.3,-.4,ny)*.10+.30*n2*gv*S(.0,.6,1-np.abs(ny))+kf*S(.10,.13,ax)*.25
    kiz=.45*gv*S(-.2,.4,1-np.abs(ny))*n1+.4*kf*S(.6,.8,y)+.3*on0+.3*ar0
    m=lambda a,b=.35: np.clip(a+(n2-.5)*b*np.clip(a*3,0,1),0,1); ao=kapama(P,N,F); C=np.stack([m(ust),m(acik),m(kiz),.35+.65*ao],1)
    D=np.zeros((len(P),4)); D[:,:3]=np.sqrt(np.array([.085,.050,.042])); D[:,3]=np.clip(S(.082,.066,db)*S(.985,1.0,z+(y-.5)*.45),0,1); g_=S(.034,.020,dg); D[g_>.5,:3]=np.sqrt(np.array([.016,.012,.011])); D[:,3]=np.maximum(D[:,3],g_*.9)
    # burun delikleri, toynak, ağız içi
    for s in(-1,1): q=np.linalg.norm(P-np.array([s*.024,.497,1.028]),axis=1); k=S(.019,.010,q); D[:,:3]=D[:,:3]*(1-k[:,None])+np.sqrt(np.array([.010,.006,.006]))*k[:,None]; D[:,3]=np.maximum(D[:,3],k)
    ty=S(.062,.045,y); D[ty>0,:3]=np.sqrt(np.array([.030,.024,.020])); D[:,3]=np.maximum(D[:,3],ty); L=np.where(ty>.3,.001,L)
    ic=(cn>.5)&(ny>.55)&(ax<.06); D[ic,:3]=np.sqrt(np.array([.17,.05,.05])); D[ic,3]=1; L[ic]=.0005
    P=buz(P,N,L); S_=Sert()
    Y=Yuzey(P,F)
    for s in(-1,1):
        goz(S_,[s*.1075,.788,.690],[s*1,.12,.42],.0150,iris='#4a2c14',ic='#2a180c',bebek=.62,irisr=1.05)
        h,_=Y.isin([s*.4,.515,.835],[-s,0,0]); hx=abs(h[0]) if h is not None else .07; print('diş yanı',hx)
        y0=np.array([s*(hx-.016),.505,.830]); q,fq=boru([y0,y0+[s*.024,.008,.010],y0+[s*.040,.034,.010],y0+[s*.044,.066,-.004],y0+[s*.034,.094,-.024]],[.0130,.0125,.0102,.0066,.0012],9); S_.ek(q,fq,'cene','#e2d6b6',.24)
        h,_=Y.isin([s*.4,.560,.855],[-s,0,0]); hx=abs(h[0]) if h is not None else .07; y0=np.array([s*(hx-.014),.548,.858]); q,fq=boru([y0,y0+[s*.020,-.002,.006],y0+[s*.031,.016,.004],y0+[s*.030,.036,-.006]],[.0105,.0102,.0072,.0014],8); S_.ek(q,fq,'kafa','#d6c8a6',.28)
    L=np.minimum(L,UZK); E=np.concatenate([f,(L/UZK)[:,None]],1); yaz('domuz',P,F,W,T,C,E,D,S_,lod=(3400,1100))
if __name__=='__main__': yap()
