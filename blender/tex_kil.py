import sys; sys.path.insert(0,'blender')
from texlib import *
r=np.random.default_rng(4); H,W=512,512; im=np.zeros((H,W,2),np.uint8)
for c in range(4):
    x0=c*128; n=120
    for i in range(n):
        x=x0+64+r.normal(0,1)*24; x=np.clip(x,x0+10,x0+118); L=H*r.uniform(.5,.98)*(1-.45*abs(x-x0-64)/60); b=r.normal(0,14)+(x-x0-64)*.25; pts=[]; w=r.uniform(4,8)
        for k in range(9): t=k/8; pts.append((x+b*t*t,-4+L*t))
        v=int(120+130*(i/n)*r.uniform(.6,1)); 
        for k in range(8): cv2.line(im,(int(pts[k][0]*8),int(pts[k][1]*8)),(int(pts[k+1][0]*8),int(pts[k+1][1]*8)),(v,255),max(1,int(w*(1-k/8.5))),cv2.LINE_AA,3)
a=im[...,1].astype(np.float32)/255; v=im[...,0].astype(np.float32)/255; f=v*a; w=a.copy()
for s in(2,6,16): f+=cv2.GaussianBlur(v*a,(0,0),s)*(1-np.clip(w,0,1)); w+=cv2.GaussianBlur(a,(0,0),s)*(1-np.clip(w,0,1))
v=f/np.maximum(w,1e-3); out=(np.clip(np.dstack([v,v,v,a]),0,1)*255).astype(np.uint8); out=cv2.resize(out,(256,256),interpolation=cv2.INTER_AREA); cv2.imwrite('dag/assets/kil.webp',out,[cv2.IMWRITE_WEBP_QUALITY,86])
N=512; h=fn(N,1.1,1,aniso=(.10,1.0),lo=3)*1.0+fn(N,.7,2,aniso=(.06,1.0),lo=10)*.7+fn(N,1.6,3)*.5; save('dag/assets/kurk_n.jpg',np.dstack([*np.moveaxis(normal(h,.62),2,0)[:2],S(-2,2,h)]),84)
