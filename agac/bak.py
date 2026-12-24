import sys,numpy as np,cv2
D=sys.argv[1]; a=np.fromfile(D+'/renk.bin',np.float32); S=int((a.size/4)**.5); a=a.reshape(S,S,4); n=np.fromfile(D+'/nor.bin',np.float32).reshape(S,S,4)
bg=np.array([.35,.38,.42],np.float32); c=a[...,:3]*a[...,3:]+bg*(1-a[...,3:]); c=np.clip(c*1.6,0,1)**(1/2.2)*255; cv2.imwrite('/tmp/c.jpg',cv2.resize(c[...,::-1].astype(np.uint8),(1400,1400),interpolation=cv2.INTER_AREA),[1,85])
m=n[...,3:]; m=np.repeat(m,3,2)*255; cv2.imwrite('/tmp/c2.jpg',cv2.resize(m.astype(np.uint8),(700,700),interpolation=cv2.INTER_AREA)); print(np.percentile(n[...,3][a[...,3]>.3],[5,25,50,75,95]), 'dolu',(a[...,3]>.3).mean())
