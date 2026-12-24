# yandan, önden, üstten ızgaralı görünüş + iskelet: python3 gor.py ad [json eklem]
import sys,json,numpy as np,cv2
def ciz(P,F,ek,T=None,S=420,sin=(-1.35,1.35,-.05,2.2)):
    u0,u1,v0,v1=sin; W=int((u1-u0)*S); H=int((v1-v0)*S); im=np.full((H,W,3),70,np.uint8); a,b,d,sg=ek; X=((P[:,a]*sg[0]-u0)*S); Y=(v1-P[:,b])*S; Z=P[:,d]*sg[1]; n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; l=np.clip(.35+.65*np.abs(n[:,d])*.6+.3*n[:,1],.1,1); o=np.argsort(Z[F].mean(1)); 
    for f in o: 
        if n[f,d]*sg[1]<0: continue
        c=int(230*l[f]); cv2.fillConvexPoly(im,np.stack([X[F[f]],Y[F[f]]],1).round().astype(np.int32),(c,c,c))
    for i in range(int(u0*10),int(u1*10)+1): x=int((i/10-u0)*S); cv2.line(im,(x,0),(x,H),(110,90,60) if i%5 else (200,140,60),1); (i%5==0) and cv2.putText(im,f'{i/10*sg[0]:.1f}',(x+2,H-4),0,.42,(0,255,255),1)
    for i in range(int(v0*10),int(v1*10)+1): y=int((v1-i/10)*S); cv2.line(im,(0,y),(W,y),(110,90,60) if i%5 else (200,140,60),1); (i%5==0) and cv2.putText(im,f'{i/10:.1f}',(2,y-2),0,.42,(0,255,255),1)
    if T:
        Z_=[('bel','gogus'),('gogus','boyun'),('boyun','kafa'),('kafa','cene'),('bel','kuy0'),('kuy0','kuy1'),('kuy1','kuy2'),('kuy2','kuy3')]+[(k+str(i)+s,k+str(i+1)+s) for k in 'oa' for i in range(3) for s in 'lr']
        q=lambda k:(int((T[k][a]*sg[0]-u0)*S),int((v1-T[k][b])*S))
        for x,y in Z_: 
            if x in T and y in T: cv2.line(im,q(x),q(y),(60,60,255) if not x.endswith('r') else (255,120,60),2); cv2.circle(im,q(x),4,(0,255,0),-1); cv2.circle(im,q(y),4,(0,255,0),-1)
    return im
if __name__=='__main__':
    R=[]
    for ad in sys.argv[1].split(','):
        d=np.load(f'/tmp/hy/{ad}.npz'); P,F=d['P'],d['F']; T=json.load(open(sys.argv[2]))[ad] if len(sys.argv)>2 else None; y=P[:,1].max()+.12; z=max(abs(P[:,2]).max()+.1,.8)
        A=ciz(P,F,(2,1,0,(1,1)),T,sin=(-z,z,-.05,y)); B=ciz(P,F,(0,1,2,(-1,1)),T,sin=(-.6,.6,-.05,y)); h=A.shape[0]; R.append(np.hstack([A,B]))
    w=max(r.shape[1] for r in R); cv2.imwrite('/tmp/hy/gor.jpg',np.vstack([np.hstack([r,np.zeros((r.shape[0],w-r.shape[1],3),np.uint8)]) for r in R]),[1,88])
