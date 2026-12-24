import numpy as np, cv2, zlib, base64, json, sys
sys.path.insert(0,'/home/claude/oyun/blender'); from texlib import fn
N=1024; C=1.5; d=np.fromfile('/tmp/arazi.bin',np.float32).reshape(-1,N,N); H,AO,Rd,Fl,*R=d; W=np.stack(R[:5]); Riv=R[5]; O='/home/claude/oyun/dag/assets/'
q=np.clip((H+20)/320*65535,0,65535).astype(np.uint16); dl=np.diff(q.astype(np.int32),axis=1,prepend=0).astype(np.int32); dl[:,0]=np.diff(q[:,0].astype(np.int32),prepend=0); dl=(dl&0xffff).astype('<u2'); b=dl.tobytes(); hi=np.frombuffer(b,np.uint8).reshape(-1,2); z=zlib.compress(np.concatenate([hi[:,0],hi[:,1]]).tobytes(),9)
json.dump({'b':base64.b64encode(z).decode(),'n':N,'o':-20,'r':320},open(O+'yer.json','w')); print('yer',len(z)//1024,'KB')
gx=np.gradient(H,axis=1)/C; gz=np.gradient(H,axis=0)/C; sl=np.sqrt(gx*gx+gz*gz); r=np.random.default_rng(5)
# ---- bitki yerleşimi ----
def P(x,z): return np.clip(((np.asarray(x)/C+511.5)+.5).astype(int),0,N-1),np.clip(((np.asarray(z)/C+511.5)+.5).astype(int),0,N-1)
wn=[cv2.resize(fn(256,1.7,40+i),(N,N),interpolation=cv2.INTER_CUBIC) for i in range(8)]
grid={}; T=[]
CLEAR=[(0,330,58),(0,-505,54),(0,-418,16),(-562,36,27),(-428,306,18),(540,104,34),(636,238,38),(-262,-438,34),(112,452,14)]
def ok(x,z,rad,g=4.):
    cx,cz=int(x//g),int(z//g); k=int(rad//g)+1
    for i in range(cx-k,cx+k+1):
        for j in range(cz-k,cz+k+1):
            for (a,b,c) in grid.get((i,j),()):
                if (a-x)**2+(b-z)**2<(rad*.5+c*.5)**2: return False
    return True
def put(t,n,rad,dens,sc=(.8,1.25),maxs=.75,road=.12,clr=1.,riv=.25,hmin=.6):
    c=0; tr=0
    while c<n and tr<n*60:
        tr+=1; x,z=r.uniform(-742,742,2); i,j=P(x,z)
        if r.random()>dens[j,i] or sl[j,i]>maxs or Rd[j,i]>road or Riv[j,i]>riv or H[j,i]<hmin: continue
        if any((x-a)**2+(z-b)**2<(k*clr)**2 for a,b,k in CLEAR): continue
        if not ok(x,z,rad): continue
        s=r.uniform(*sc); grid.setdefault((int(x//4),int(z//4)),[]).append((x,z,rad)); T.append((t,x,z,s,r.random())); c+=1
    print('tür',t,c,'deneme',tr)
cl=lambda a:np.clip(a,0,1); sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(cl((x-a)/(b-a)))
near=cv2.GaussianBlur((Riv>.5).astype(np.float32),(0,0),14); w0,w1,w2,w3,w4=W
put(0,330,7.5,w0*sst(-.1,1.1,wn[0])*.9+w1*.03,(.85,1.35),.6)                 # meşe
put(1,300,4.2,cl(w0*(near*2.2+.06*sst(.6,1.4,wn[1]))+w1*.02),(.8,1.25),.6)     # huş
put(2,2350,4.6,cl(w1*(.25+.95*sst(-.9,.6,wn[2]))+w0*.16*sst(.8,1.6,wn[3])),(.75,1.45),.85) # çam
put(3,1050,4.8,cl(w3*(.12+1.0*sst(-.2,1.0,wn[4]))),(.75,1.4),.9)              # karlı çam
put(4,330,5.5,cl(w4*.5*sst(-.2,1,wn[5])+w2*.10+w3*.03),(.7,1.3),.8)            # kuru ağaç
put(5,120,6.0,cl(w2*(.04+.8*sst(-.3,1.2,wn[6]))),(.85,1.3),.4)                       # hurma
put(6,900,2.2,cl(w0*.5*sst(-.4,1,wn[7])+w1*.6+w2*.10*sst(.5,1.2,wn[1])),(.6,1.4),.8)  # çalı
sl2=sst(.35,.9,sl)
put(7,900,3.4,cl(.06+sl2*.8+w4*.3+w2*.12)*(1-w0*.55),(.5,2.4),1.6,clr=.98)       # kaya
put(8,1100,1.4,cl(.12+sl2*.5)*(1-w3*.3),(.4,1.3),1.6,clr=.9)                     # küçük kaya
T=np.array(T); print(len(T),'nesne'); T=T[np.argsort(T[:,0],kind='stable')]
a=np.stack([(T[:,1]+768)/1536*65535,(T[:,2]+768)/1536*65535,T[:,3]/3*65535,T[:,4]*65535],1).astype('<u2'); cnt=[int((T[:,0]==k).sum()) for k in range(9)]
json.dump({'n':cnt,'b':base64.b64encode(zlib.compress(a.tobytes(),9)).decode()},open(O+'bitki.json','w'))
# ağaç gölgesi
sh=np.zeros((N,N),np.float32)
for t,x,z,s,_ in T:
    if t in(0,1,2,3,5): i,j=P(x,z); sh[j,i]+=s*{0:26,1:9,2:15,3:15,5:5}[int(t)]
sh=1-np.clip(cv2.GaussianBlur(sh,(0,0),1.7),0,1.1)*.55
im=lambda *c:(np.clip(np.dstack(c),0,1)*255+.5).astype(np.uint8)[...,::-1]; jq=[cv2.IMWRITE_JPEG_QUALITY,90,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
fl=np.clip((cv2.GaussianBlur(Fl,(0,0),.8)-.35)/2.4,0,1)**.7
cv2.imwrite(O+'yer1.jpg',cv2.resize(im(w0,w1,w2),(512,512),interpolation=cv2.INTER_AREA),jq); cv2.imwrite(O+'yer2.jpg',im(Rd,AO,fl),jq); cv2.imwrite(O+'yer3.jpg',im(w3,Riv,sh),jq)
# ---- harita resmi ----
n=1/np.sqrt(1+sl*sl); L=np.clip((-gx*.55+gz*.55*-1+.75)*n,0,1.35); col=np.array([[.36,.47,.20],[.17,.29,.14],[.80,.64,.40],[.92,.95,1.0],[.21,.18,.18]]); c=np.tensordot(W.transpose(1,2,0),col,1); c*=(1+.06*wn[2]+.05*fn(N,1.0,77))[...,None]
s=np.clip((1-n)*4-.5,0,1)[...,None]; rk=np.where(w2[...,None]>.5,[.64,.41,.26],np.where(w3[...,None]>.5,[.50,.52,.58],[.40,.37,.34])); c=c*(1-s)+rk*s; c=c*(1-Rd[...,None]*.85)+np.array([.66,.54,.38])*Rd[...,None]*.85
wd=np.clip(-H/3,0,1)[...,None]; wc=(np.array([.22,.46,.54])*(1-wd)+np.array([.06,.20,.32])*wd)*(1-w3[...,None])+np.array([.72,.86,.95])*w3[...,None]; c=np.where((H<0)[...,None],wc,c); g=c*(L*AO*sh)[...,None]*1.25
lv=np.clip((fl-.18)*2.6,0,1)[...,None]*np.clip(w4*2-1,0,1)[...,None]; g=g*(1-lv)+np.array([1.7,.5,.10])*lv
g=np.clip(g,0,1)**(1/1.7); g8=(g[...,::-1]*255).astype(np.uint8).copy(); big=cv2.resize(g8,(2048,2048),interpolation=cv2.INTER_CUBIC)
for t,x,z,s,k in T:
    if t<6: i,j=(np.array([x,z])/C+512)*2; cc={0:(48,92,58),1:(70,130,96),2:(34,62,34),3:(190,196,186),4:(40,46,52),5:(60,128,104)}[int(t)]; cv2.circle(big,(int(i)+2,int(j)+3),int(5*s),(20,24,20),-1,cv2.LINE_AA) if t<4 else None; cv2.circle(big,(int(i),int(j)),max(2,int((5.5 if t==0 else 4)*s)),tuple(int(v*(.8+.4*k)) for v in cc),-1,cv2.LINE_AA)
cv2.imwrite(O+'harita.webp',cv2.resize(big,(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,82]); cv2.imwrite('/home/claude/oyun/test/harita.jpg',cv2.resize(big,(1024,1024),interpolation=cv2.INTER_AREA))
