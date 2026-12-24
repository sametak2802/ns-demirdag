import sys; from yap import *; import gor,cv2
def goster(L,dos='/tmp/hy/gor.jpg',S=330): # L: [(P,F,T,W|None)]
    R=[]
    for P,F,T,W in L:
        y=P[:,1].max()+.12; z=max(abs(P[:,2]).max()+.08,.8); A=gor.ciz(P,F,(2,1,0,(1,1)),T,S=S,sin=(-z,z,-.05,y)); B=gor.ciz(P,F,(0,1,2,(-1,1)),None,S=S,sin=(-.55,.55,-.05,y)); C=[A,B]
        if W is not None: # ağırlık renkleri
            g=np.random.default_rng(4); K=(g.random((len(AD),3))*200+55); c=W@K; im=np.full_like(A,60); X=(P[:,2]+z)*S; Y=(y-P[:,1])*S; o=np.argsort(P[F].mean(1)[:,0])
            for f in o: cv2.fillConvexPoly(im,np.stack([X[F[f]],Y[F[f]]],1).round().astype(np.int32),c[F[f]].mean(0).tolist())
            C.append(im)
        R.append(np.hstack(C))
    w=max(r.shape[1] for r in R); cv2.imwrite(dos,np.vstack([np.hstack([r,np.zeros((r.shape[0],w-r.shape[1],3),np.uint8)]) for r in R]),[1,88])
