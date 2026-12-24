import sys; sys.path.insert(0,'blender')
from texlib import *
O='dag/assets/'; N=512; SS=2; M=N*SS
def strokes(n,draw,seed): # döşenebilir fırça: draw(img,rng,ox,oy)
    r=np.random.default_rng(seed); P=[r.integers(1<<30) for _ in range(n)]; return P
def wrapdraw(im,fn_,ext):
    for ox in(-M,0,M):
        for oy in(-M,0,M):
            fn_(im,ox,oy)
def grass(seed,cols,n,L,w,soil,curl=.5):
    r=np.random.default_rng(seed); im=np.zeros((M,M,3),np.float32)+np.array(soil,np.float32); h=np.zeros((M,M),np.float32); im8=(im*255).astype(np.uint8).copy(); h8=np.zeros((M,M),np.uint8)
    for i in range(n):
        x,y=r.uniform(0,M,2); a=r.uniform(0,6.283); l=L*r.uniform(.5,1.2); c=np.array(cols[r.integers(len(cols))])*r.uniform(.65,1.25)*(.55+.55*i/n); b=r.uniform(-curl,curl); pts=[]; px,py=x,y
        for k in range(5): pts.append((px,py)); px+=np.cos(a)*l/4; py+=np.sin(a)*l/4; a+=b/4
        P=np.array(pts); hh=int(60+190*i/n)
        for ox in(-M,0,M):
            for oy in(-M,0,M):
                Q=P+[ox,oy]
                if Q.max(0).min()<-9 or Q[:,0].max()<0 or Q[:,1].max()<0 or Q[:,0].min()>M or Q[:,1].min()>M: continue
                q=(Q*16).astype(np.int32)
                for k in range(4):
                    t=max(1,int(round(w*(1-k*.22)))); cc=tuple(float(v) for v in np.clip(c*(1+.10*k),0,1)*255); cv2.line(im8,tuple(int(v) for v in q[k]),tuple(int(v) for v in q[k+1]),cc,t,cv2.LINE_AA,4); cv2.line(h8,tuple(int(v) for v in q[k]),tuple(int(v) for v in q[k+1]),hh,t,cv2.LINE_AA,4)
    return im8.astype(np.float32)/255,h8.astype(np.float32)/255
dn=lambda a:cv2.resize(a,(N,N),interpolation=cv2.INTER_AREA)
C=[];H=[];K=[]
def add(c,h,k=1.0): C.append(np.clip(c,0,1)); H.append((h-h.min())/(h.max()-h.min()+1e-6)); K.append(k)
nz=lambda s,b=1.3,**k:fn(N,b,s,**k)
# 0 çimen
c,h=grass(1,[(.42,.50,.20),(.50,.57,.25),(.36,.45,.18),(.56,.58,.28),(.45,.53,.22)],15000,62,5,(.20,.20,.09)); c=dn(c); h=dn(h); m=S(.9,1.9,nz(5,1.6)); c=mix(c,c*np.array([1.25,1.12,.75]),m); add(c*(1+.05*nz(6,1.2))[...,None],h,3.0)
# 1 orman tabanı: iğne, yosun, yaprak
c,h=grass(2,[(.46,.34,.21),(.39,.28,.17),(.54,.41,.26),(.33,.25,.16),(.43,.36,.22)],14000,44,4,(.17,.13,.09),.2); c=dn(c); h=dn(h); mo,mh=grass(3,[(.32,.42,.16),(.38,.48,.20),(.27,.37,.14)],16000,16,4,(.17,.22,.08)); mo=dn(mo); mh=dn(mh); m=S(-.15,.65,nz(7,1.8)+.25*nz(8,1.0)); add(mix(c,mo,m),h*(1-m)+m*(mh*.7+.45),2.6)
# 2 kum
y,x=np.mgrid[0:N,0:N]/N; wr=nz(9,2.0)*.030; rp=np.sin((y*17+x*3+wr*20)*2*np.pi); rp=(rp*.5+.5)**1.4; h=rp*.55+.18*nz(10,1.7)+.05*nz(11,.3,lo=60); v=.86+.10*(rp-.5)+.030*nz(12,.2,lo=50)+.035*nz(10,1.7); add(np.dstack([v*.90,v*.725,v*.485]),h,2.2)
# 3 kar
h=nz(13,2.0)*.8+.16*nz(14,1.0,lo=10)+.05*nz(15,.2,lo=80); v=.93+.022*nz(13,2.0)+.012*nz(15,.2,lo=80); add(np.dstack([v*.965,v*.985,v*1.02]),h,2.0)
# 4 kül ve bazalt
f1,f2,i=cells(N,11,16); g1,g2,j=cells(N,34,17); cr=S(.02,.16,f2-f1); h=cr*.75+.10*S(.0,.25,g2-g1)+.16*nz(18,1.6)+.05*nz(19,.5,lo=30); rr=np.random.default_rng(3).random(i.max()+1)[i]; v=(.13+.07*rr+.018*nz(19,.5,lo=30))*(.40+.60*cr); add(np.dstack([v*1.04,v*.97,v*.95]),h,4.5)
# 5 boz kaya
f1,f2,i=cells(N,5,20); g1,g2,_=cells(N,13,21); h=.8*(f2-f1)+.30*(g2-g1)+.32*nz(22,1.9)-.10*np.abs(nz(23,1.4))+.05*nz(24,.8,lo=30); q=(h-h.mean())/h.std(); v=.40+.070*q+.030*nz(25,.9,lo=20); m=S(.5,1.6,nz(26,1.6)); c=np.dstack([v,v*.985,v*.965]); c=mix(c,np.dstack([v*.98,v*.88,v*.74]),m*.6); add(c,h,7.0)
# 6 toprak yol
h=.45*nz(27,1.7)+.14*nz(28,.8,lo=20); c=np.dstack([.50+.035*nz(29,1.4),.415+.030*nz(29,1.4),.315+.024*nz(29,1.4)]); r=np.random.default_rng(6)
pb=np.zeros((N,N),np.float32); pc=c.copy()
for k in range(620):
    px,py=r.uniform(0,N,2); s=r.uniform(1.4,5.5); a=r.uniform(0,180); t=r.uniform(.8,1.5); col=np.array([.50,.45,.39])*t
    for ox in(-N,0,N):
        for oy in(-N,0,N):
            if -9<px+ox<N+9 and -9<py+oy<N+9: cv2.ellipse(pb,(int((px+ox)*16),int((py+oy)*16)),(int(s*16),int(s*.7*16)),a,0,360,float(.5+.5*r.random()),-1,cv2.LINE_AA,4); cv2.ellipse(pc,(int((px+ox)*16),int((py+oy)*16)),(int(s*16),int(s*.7*16)),a,0,360,tuple(float(v) for v in col),-1,cv2.LINE_AA,4)
pb=blur(pb,.8); add(pc*(1+.05*nz(28,.8,lo=20))[...,None],h*.35+pb*.9,2.6)
# 7 kızıl kaya: yatay katman
w=nz(30,2.0)*.035; ly=sum(np.sin((y*k+w*k+p)*2*np.pi)*a for k,p,a in((5,.2,.5),(11,.6,.35),(23,.1,.22))); f1,f2,_=cells(N,6,31); h=.55*ly+.35*(f2-f1)+.22*nz(32,1.6)+.05*nz(33,.6,lo=30); q=(h-h.mean())/h.std(); v=.62+.075*q+.03*nz(33,.6,lo=30); t=S(-.5,.8,ly)[...,None]; c=np.dstack([v*1.0,v*.60,v*.385])*(1-t)+np.dstack([v*1.12,v*.79,v*.56])*t; add(c,h,6.0)
save(O+'zemin_c.jpg',np.vstack(C),86)
nn=[]
for h,k in zip(H,K): q=normal(h,k*2.2); nn.append(np.dstack([q[...,0],q[...,1],h]))
save(O+'zemin_n.jpg',np.vstack(nn),86); save('test/zemin.jpg',np.hstack([np.vstack([np.hstack(C[:4]),np.hstack(C[4:])])]),85)
# ---- yaprak atlası: 4 hücre ----
Q=1024
def leafcluster(seed,kind):
    r=np.random.default_rng(seed); im=np.zeros((Q,Q,4),np.uint8); cx,cy=Q/2,Q*.98
    def leaf(x,y,a,L,W,col):
        t=np.linspace(0,1,9); s=np.sin(np.pi*t**.75)*W; s=s*(1+(.22*np.sin(t*18) if kind=='mese' else 0)); up=np.stack([x+np.cos(a)*L*t-np.sin(a)*s,y+np.sin(a)*L*t+np.cos(a)*s],1); dnn=np.stack([x+np.cos(a)*L*t+np.sin(a)*s,y+np.sin(a)*L*t-np.cos(a)*s],1); P=np.concatenate([up,dnn[::-1]]); cv2.fillPoly(im,[(P*16).astype(np.int32)],tuple(int(v) for v in np.clip(col,0,255))+(255,),cv2.LINE_AA,4); cv2.line(im,(int(x),int(y)),(int(x+np.cos(a)*L*.9),int(y+np.sin(a)*L*.9)),tuple(int(v) for v in np.clip(np.array(col)*1.25+8,0,255))+(255,),2,cv2.LINE_AA)
    n,L,W,base,rad=dict(mese=(330,78,25,(74,104,34),430),hus=(420,52,18,(118,140,46),440),cali=(520,58,15,(82,108,42),450))[kind]
    for i in range(9):
        a=-np.pi/2+r.uniform(-1.25,1.25); l=r.uniform(.5,.95)*Q*.55; cv2.line(im,(int(cx),int(Q*.62)),(int(cx+np.cos(a)*l),int(Q*.55+np.sin(a)*l*.8)),(64,48,34,255),6,cv2.LINE_AA)
    for i in range(n):
        q=i/n; a=r.uniform(0,6.283); d=rad*np.sqrt(r.random())*(1.02-.28*q); x=cx+np.cos(a)*d; y=Q*.5+np.sin(a)*d; an=np.arctan2(y-Q*.5,x-cx)+r.normal(0,.9); k=(.45+.75*q)*r.uniform(.78,1.2); leaf(x,y,an,L*r.uniform(.7,1.15),W*r.uniform(.8,1.1),np.array(base)*k+np.array([18,10,0])*r.random())
    return im
def pine(seed):
    r=np.random.default_rng(seed); W_,H_=512,1024; im=np.zeros((H_,W_,4),np.uint8)
    def needles(x0,y0,x1,y1,L,den):
        n=int(np.hypot(x1-x0,y1-y0)/den); an=np.arctan2(y1-y0,x1-x0)
        for i in range(n):
            t=i/n; x=x0+(x1-x0)*t; y=y0+(y1-y0)*t
            for s in(-1,1): b=an+s*r.uniform(.4,.95); l=L*r.uniform(.6,1.1)*(1-.45*t); k=r.uniform(.55,1.5); col=np.clip(np.array([38,66,30])*k+np.array([14,16,4])*r.uniform(0,2),0,255); cv2.line(im,(int(x),int(y)),(int(x+np.cos(b)*l),int(y+np.sin(b)*l)),(int(col[0]),int(col[1]),int(col[2]),255),3,cv2.LINE_AA)
        cv2.line(im,(int(x0),int(y0)),(int(x1),int(y1)),(66,46,30,255),4,cv2.LINE_AA)
    needles(W_/2,H_-4,W_/2,34,48,4)
    for i in range(15):
        y=H_-60-i*61
        for s in(-1,1): L=(1-((H_-y)/H_)**1.4)*214+34; an=r.uniform(.55,.8); needles(W_/2,y+r.uniform(-9,9),W_/2+s*L*np.cos(an-.15),y-L*np.sin(an)*.75,38,4)
    return im
def fill(im): # kenarda siyah hale olmasın
    a=im[...,3].astype(np.float32)/255; c=im[...,:3].astype(np.float32)/255; f=c*a[...,None]; w=a.copy()
    for s in(2,5,12,30): f=f+cv2.GaussianBlur(c*a[...,None],(0,0),s)*(1-np.clip(w,0,1))[...,None]*.9; w=w+cv2.GaussianBlur(a,(0,0),s)*(1-np.clip(w,0,1))*.9
    return np.dstack([f/np.maximum(w,1e-3)[...,None],a])
A=np.vstack([np.hstack([fill(leafcluster(1,'mese')),fill(leafcluster(2,'hus'))]),np.hstack([fill(np.hstack([pine(3),pine(4)])),fill(leafcluster(5,'cali'))])]); A=cv2.resize(A,(1024,1024),interpolation=cv2.INTER_AREA); cv2.imwrite(O+'yaprak.webp',(np.clip(np.dstack([A[...,2::-1],A[...,3]]),0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])
bg=np.array([.45,.55,.7]); save('test/yaprak.jpg',A[...,:3]*A[...,3:]+bg*(1-A[...,3:]),85)
